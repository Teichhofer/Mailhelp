"""Deterministic temporal normalization of validated action extractions.

Supported dates also include German month names with an optional weekday and
``den``; times may carry the German ``Uhr`` suffix. Relative or otherwise free-form values are deliberately retained as
unresolved input; this module never guesses a date, time, duration, or offset.

The prepared mail context is accepted only when ``date_context_status`` is
``valid``, both timestamps are offset-aware and no more than seven days apart,
and ``user_timezone`` names an available IANA zone.  The header timestamp is a
reference instant only; it is not used to turn relative language into a date.
An explicitly extracted ``UTC±HH:MM`` offset supplies a fixed-offset timezone
for local clock times.  Only when it is absent does the user zone supply the
timezone.  An offset equal to the user zone's standard offset on a date with
daylight saving time is a zone label such as "(UTC+01:00) Amsterdam, Berlin",
so the clock is then interpreted in the user zone.

Responsibility remains an independent fact on every result.  In particular, a
resolved temporal value with ``responsibility == "unclear"`` is not by itself
an action that may be offered for confirmation.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, time, timedelta
from enum import StrEnum
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from ..domain.extraction import ExtractedEvent
from ..domain.temporal import (
    WEEKDAY_MISMATCH_QUESTION,
    TemporalFact,
    TemporalResolutionStatus,
    YearSource,
)
from ..text.german_dates import (
    MONTH_PATTERN,
    MONTHS,
    WEEKDAY_OR_ABBREVIATION_PATTERN,
    WEEKDAY_PATTERN,
    explicit_years,
    weekday_contradicts,
)
from ..text.source_dates import weekday_conflict


class NormalizationReason(StrEnum):
    MISSING_DATE = "missing_date"
    MISSING_TIME = "missing_time"
    MISSING_END_TIME = "missing_end_time"
    UNSUPPORTED_DATE = "unsupported_date_format"
    UNSUPPORTED_TIME = "unsupported_time_format"
    INVALID_DATE = "invalid_date"
    INVALID_TIME = "invalid_time"
    INVALID_CONTEXT = "invalid_mail_date_context"
    CONFLICTING_CONTEXT = "conflicting_mail_date_context"
    MISSING_TIMEZONE = "missing_timezone_context"
    UNKNOWN_TIMEZONE = "unknown_timezone"
    AMBIGUOUS_LOCAL_TIME = "ambiguous_local_time"
    NONEXISTENT_LOCAL_TIME = "nonexistent_local_time"
    END_NOT_AFTER_START = "end_not_after_start"


@dataclass(frozen=True)
class MailDateContext:
    date_context_status: str
    date_header_parsed: str | None
    imap_received_at: str | None
    user_timezone: str | None
    # 8.9.3: the current part of the mail and its attachment texts (``source_dates.date_source``); a weekday
    # written there next to the extracted day is checked even when the extraction dropped it.
    source_text: str = ""


@dataclass(frozen=True)
class TemporalValue:
    start: date | datetime
    end: date | datetime
    all_day: bool


@dataclass(frozen=True)
class NormalizationResult:
    """Exactly one of ``value`` and ``reason`` is populated."""

    value: TemporalValue | date | datetime | None
    reason: NormalizationReason | None
    raw_value: str | None
    question: str | None
    responsibility: str
    known_date: date | None = None
    known_start: datetime | None = None
    known_start_time: time | None = None
    known_end_date: date | None = None
    temporal_fact: TemporalFact | None = None

    @property
    def resolved(self) -> bool:
        return self.value is not None

    @property
    def confirmation_ready(self) -> bool:
        """Temporal completeness does not override unclear responsibility."""
        return self.resolved and self.responsibility != "unclear"


_DATE_ISO = re.compile(r"\d{4}-\d{2}-\d{2}\Z")
_DATE_DE = re.compile(
    rf"(?i)(?:({WEEKDAY_OR_ABBREVIATION_PATTERN})(?:,\s*|\s+))?(?:den\s+)?(\d{{2}})\.(\d{{2}})\.(\d{{4}})\Z")
_DATE_YEARLESS = re.compile(rf"(?i)(\d{{1,2}})\.?\s+({MONTH_PATTERN})\Z")
_DATE_NAMED = re.compile(
    rf"(?i)(?:({WEEKDAY_PATTERN}),?\s+)?(?:den\s+)?(\d{{1,2}})\.?\s+({MONTH_PATTERN})\s+(\d{{4}})\Z")
# 7.4: date ranges with weekdays, across months and in short forms.
_SEPARATOR = r"\s*(?:-|\u2013|\u2014|/|\bbis\b|\bund\b)\s*"
_WEEKDAY = rf"(?:({WEEKDAY_OR_ABBREVIATION_PATTERN})\.?,?\s+)?"
# "Donnerstag 07. bis Freitag 08. Januar 2027", "7./8. Januar 2027", "vom 7. bis 8. Januar 2027"
_DATE_RANGE_NAMED = re.compile(
    rf"(?i)(?:vom\s+)?{_WEEKDAY}(\d{{1,2}})\.?{_SEPARATOR}{_WEEKDAY}(\d{{1,2}})\.?\s+({MONTH_PATTERN})\s+(\d{{4}})")
# "28. Januar bis 2. Februar 2027"; "28. Dezember bis 2. Januar 2027" starts in the year before.
_DATE_RANGE_MONTHS = re.compile(
    rf"(?i)(?:vom\s+)?{_WEEKDAY}(\d{{1,2}})\.?\s+({MONTH_PATTERN}){_SEPARATOR}"
    rf"{_WEEKDAY}(\d{{1,2}})\.?\s+({MONTH_PATTERN})\s+(\d{{4}})")
# "07.01.2027 \u2013 08.01.2027", "Do 07.01.2027 bis Fr 08.01.2027", "28.01. bis 02.02.2027"
_DATE_RANGE_NUMERIC = re.compile(
    rf"(?i)(?<![\d.]){_WEEKDAY}(\d{{1,2}})\.(\d{{1,2}})\.(\d{{4}})?{_SEPARATOR}"
    rf"{_WEEKDAY}(\d{{1,2}})\.(\d{{1,2}})\.(\d{{4}})(?!\d)")
# "07./08.01.2027", "07.-08.01.2027", "Do 07. \u2013 Fr 08.01.2027", "7./8.1.2027"
_DATE_RANGE_SHORT = re.compile(
    rf"(?i)(?<![\d.]){_WEEKDAY}(\d{{1,2}})\.{_SEPARATOR}{_WEEKDAY}(\d{{1,2}})\.(\d{{1,2}})\.(\d{{4}})(?!\d)")
# 8.9.5: a booking names its range by arrival and departure: "Anreise 14.05.2027, Abreise 17.05.2027".
_DATE_RANGE_STAY = re.compile(
    r"(?i)(?:\banreise\b:?\s*)?(?<![\d.])(\d{1,2})\.(\d{1,2})\.(\d{4})\s*[,;]?\s*\babreise\b:?\s*"
    r"(\d{1,2})\.(\d{1,2})\.(\d{4})(?!\d)")
# Approximate times ("ca. 15:30 Uhr") are taken at face value; a dot as the
# separator ("13.00 Uhr") is accepted only together with "Uhr", so that a date
# such as "07.10" in the time field is never read as a clock time.
_TIME_PREFIX = (r"(?:(?:ca\.|ca|circa|etwa|ungefähr|gegen|um|morgens|vormittags|mittags|"
                r"nachmittags|abends)\s*)*")
_TIME = re.compile(
    _TIME_PREFIX + r"(\d{1,2})(?:[:.](\d{2})(?::(\d{2}))?)?\s*Uhr\Z|"
    + _TIME_PREFIX + r"(\d{1,2}):(\d{2})(?::(\d{2}))?\Z", re.IGNORECASE)


def _failure(reason: NormalizationReason, raw: str | None, responsibility: str,
             question: str) -> NormalizationResult:
    return NormalizationResult(None, reason, raw, question, responsibility)


def evidence_date_matches(day: date, evidence: str, received: date) -> bool:
    """Reject dates contradicting explicit or relative dates in a quoted mail passage.

    Yearless dates constrain month/day, not a guessed year: reports include past
    events. Unknown wording remains for human review rather than being invented.
    """
    weekday = rf"(?:({WEEKDAY_PATTERN}),?\s+)?"
    pattern = re.compile(
        rf"(?<!\w){weekday}(?:den\s+)?(\d{{1,2}})\.?\s+({MONTH_PATTERN})(?:\s+(\d{{4}}))?(?!\w)"
        rf"|(?<!\d)(\d{{4}}-\d{{2}}-\d{{2}})(?!\d)"
        rf"|(?<!\d){weekday}(\d{{1,2}})\.(\d{{1,2}})\.(\d{{4}})?(?!\d)", re.IGNORECASE)
    matches = list(pattern.finditer(evidence))
    for match in matches:
        if match.group(5):
            raw = match.group(5)
        else:
            named = match.group(2) is not None
            number = int(match.group(2) if named else match.group(7))
            month = MONTHS[match.group(3).casefold()] if named else int(match.group(8))
            year = int((match.group(4) if named else match.group(9)) or day.year)
            label = match.group(1) if named else match.group(6)
            raw = f"{label + ' ' if label else ''}{number:02}.{month:02}.{year:04}"
        parsed = _parse_date(raw, "user")
        if isinstance(parsed, tuple) and parsed[0] == day:
            return True
    if matches:
        return False
    relative = {"vorgestern": -2, "gestern": -1, "heute": 0, "morgen": 1, "übermorgen": 2}
    words = re.findall(r"\b(?:vorgestern|gestern|heute|morgen|übermorgen)\b", evidence.casefold())
    return not words or any(day == received + timedelta(days=relative[word]) for word in words)


@dataclass(frozen=True)
class _Range:
    text: str
    start: date
    end: date
    # A named weekday contradicts its calendar day: the range needs a clarification.
    contradicted: bool
    year_source: YearSource = YearSource.EXPLICIT_MAIL


def _range(match: re.Match[str], start: tuple[int, int, int], end: tuple[int, int, int],
           weekdays: tuple[str | None, str | None]) -> _Range | None:
    try:
        first, last = date(*start), date(*end)
    except ValueError:
        return None
    return _Range(match.group(0), first, last,
                  weekday_contradicts(first, weekdays[0]) or weekday_contradicts(last, weekdays[1]))


def _date_ranges(raw: str) -> list[_Range]:
    """The distinct, explicit German date ranges contained in *raw*."""
    found: list[_Range | None] = []
    for match in _DATE_RANGE_NAMED.finditer(raw):
        month, year = MONTHS[match.group(5).casefold()], int(match.group(6))
        found.append(_range(match, (year, month, int(match.group(2))), (year, month, int(match.group(4))),
                            (match.group(1), match.group(3))))
    for match in _DATE_RANGE_MONTHS.finditer(raw):
        first, last, year = MONTHS[match.group(3).casefold()], MONTHS[match.group(6).casefold()], int(match.group(7))
        found.append(_range(match, (year if first <= last else year - 1, first, int(match.group(2))),
                            (year, last, int(match.group(5))), (match.group(1), match.group(4))))
    for match in _DATE_RANGE_NUMERIC.finditer(raw):
        last_year, first_month, last_month = int(match.group(8)), int(match.group(3)), int(match.group(7))
        first_year = int(match.group(4)) if match.group(4) else (
            last_year if first_month <= last_month else last_year - 1)
        found.append(_range(match, (first_year, first_month, int(match.group(2))),
                            (last_year, last_month, int(match.group(6))), (match.group(1), match.group(5))))
    for match in _DATE_RANGE_SHORT.finditer(raw):
        month, year = int(match.group(5)), int(match.group(6))
        found.append(_range(match, (year, month, int(match.group(2))), (year, month, int(match.group(4))),
                            (match.group(1), match.group(3))))
    for match in _DATE_RANGE_STAY.finditer(raw):
        found.append(_range(match, (int(match.group(3)), int(match.group(2)), int(match.group(1))),
                            (int(match.group(6)), int(match.group(5)), int(match.group(4))), (None, None)))
    # Repeated mentions are one range; overlapping patterns matching the same text agree.
    distinct = {(item.start, item.end): item for item in found if item is not None}
    return list(distinct.values())


def _unambiguous_date_range(event: ExtractedEvent) -> _Range | None:
    """Recover one explicit range from date_text, or defensively from evidence."""
    for raw in (event.date_text, event.evidence if event.date_text is None else None):
        if raw is None:
            continue
        ranges = _date_ranges(raw)
        if len(ranges) == 1 and ranges[0].end >= ranges[0].start:
            return ranges[0]
    return None


def _yearless_range(event: ExtractedEvent, context: MailDateContext) -> _Range | NormalizationResult | None:
    """Resolve a complete yearless range by the same policy as a yearless single day.

    A leap-year placeholder only recognizes the syntax. Its weekday and year are
    never accepted as facts; the actual range is rebuilt after resolving its start.
    """
    raw = event.date_text
    if raw is None:
        return None
    raw = raw.strip()
    for separator in (" ", "", "."):
        template = raw + separator + "2000"
        ranges = _date_ranges(template)
        if len(ranges) != 1 or ranges[0].text != template:
            continue
        shape = ranges[0]
        month = next(name for name, number in MONTHS.items() if number == shape.start.month)
        resolved = _parse_date(f"{shape.start.day}. {month}", event.responsibility, context, event.evidence)
        if isinstance(resolved, NormalizationResult):
            return replace(resolved, raw_value=raw)
        start, fact = resolved
        end_year = start.year + (shape.end.month < shape.start.month)
        rebuilt = _date_ranges(raw + separator + str(end_year))
        if not rebuilt or rebuilt[0].end < rebuilt[0].start:
            return _failure(NormalizationReason.INVALID_DATE, raw, event.responsibility, _INVALID_DATE)
        return replace(rebuilt[0], text=raw, year_source=fact.year_source)
    return None


_INVALID_DATE = "Bitte ein gültiges Kalenderdatum angeben."
_WEEKDAY_MISMATCH = WEEKDAY_MISMATCH_QUESTION
_CONFLICTING_YEARS = "Welche der widersprüchlichen Jahreszahlen gilt?"
_DateResult = tuple[date, TemporalFact] | NormalizationResult


def _source_weekday(day: date, context: MailDateContext, responsibility: str) -> NormalizationResult | None:
    """8.9.3: a passage of the source naming *day* with another weekday makes the day a question."""
    passage = weekday_conflict(day, context.source_text)
    if passage is None:
        return None
    return replace(_failure(NormalizationReason.INVALID_DATE, passage, responsibility, _WEEKDAY_MISMATCH),
                   temporal_fact=TemporalFact(raw_text=passage, status=TemporalResolutionStatus.UNRESOLVED))


def _resolved(raw: str, day: date, source: YearSource) -> tuple[date, TemporalFact]:
    return day, TemporalFact(raw_text=raw, normalized_date=day, year_source=source,
                             status=TemporalResolutionStatus.RESOLVED)


def _conflicting_years(raw: str, responsibility: str) -> NormalizationResult:
    return replace(_failure(NormalizationReason.CONFLICTING_CONTEXT, raw, responsibility, _CONFLICTING_YEARS),
                   temporal_fact=TemporalFact(raw_text=raw, status=TemporalResolutionStatus.CONFLICTING))


def _parse_date(raw: str | None, responsibility: str, context: MailDateContext | None = None,
                evidence: str = "") -> _DateResult:
    if raw is None:
        return _failure(NormalizationReason.MISSING_DATE, raw, responsibility,
                        "Welches Datum ist gemeint?")
    numeric = _DATE_DE.fullmatch(raw)
    if numeric is not None or _DATE_ISO.fullmatch(raw):
        return _numeric_date(raw, responsibility, numeric, evidence)
    named = _DATE_NAMED.fullmatch(raw.strip())
    if named is not None:
        return _named_date(raw, responsibility, named)
    yearless = _DATE_YEARLESS.fullmatch(raw.strip())
    if yearless is not None and context is not None:
        return _yearless_date(raw, responsibility, yearless, context, evidence)
    return _failure(NormalizationReason.UNSUPPORTED_DATE, raw, responsibility,
                    f"Welches konkrete Datum ist mit „{raw}“ gemeint?")


def resolve_day(raw: str | None, context: MailDateContext, evidence: str = "") -> date | None:
    """A verbatim date text as a calendar day by the same rules as an event date, else None.

    4.6: resolves the date an event had before a change; an unresolvable text simply
    leaves the earlier date unknown.
    """
    result = _parse_date(raw, "user", context, evidence)
    return result[0] if isinstance(result, tuple) else None


def _numeric_date(raw: str, responsibility: str, numeric: re.Match[str] | None, evidence: str) -> _DateResult:
    """``TT.MM.JJJJ`` with an optional weekday, or ISO ``JJJJ-MM-TT``."""
    try:
        if numeric is None:
            parsed = datetime.strptime(raw, "%Y-%m-%d").date()
        else:
            parsed = date(int(numeric.group(4)), int(numeric.group(3)), int(numeric.group(2)))
    except ValueError:
        return _failure(NormalizationReason.INVALID_DATE, raw, responsibility, _INVALID_DATE)
    if numeric is not None and weekday_contradicts(parsed, numeric.group(1)):
        return _failure(NormalizationReason.INVALID_DATE, raw, responsibility, _WEEKDAY_MISMATCH)
    if len(explicit_years(f"{raw} {evidence}")) > 1:
        return _conflicting_years(raw, responsibility)
    return _resolved(raw, parsed, YearSource.EXPLICIT_MAIL)


def _named_date(raw: str, responsibility: str, named: re.Match[str]) -> _DateResult:
    """``[Wochentag,] [den] 1. Oktober 2026``."""
    try:
        candidate = date(int(named.group(4)), MONTHS[named.group(3).casefold()], int(named.group(2)))
    except ValueError:
        return _failure(NormalizationReason.INVALID_DATE, raw, responsibility, _INVALID_DATE)
    if weekday_contradicts(candidate, named.group(1)):
        return _failure(NormalizationReason.INVALID_DATE, raw, responsibility, _WEEKDAY_MISMATCH)
    return _resolved(raw, candidate, YearSource.EXPLICIT_MAIL)


def _yearless_date(raw: str, responsibility: str, match: re.Match[str], context: MailDateContext,
                   evidence: str) -> _DateResult:
    """``1. Oktober``: the year written in the evidence, else the next such day after the mail."""
    checked = _context_zone(context, responsibility)
    if isinstance(checked, NormalizationResult):
        return replace(checked, raw_value=raw,
                       temporal_fact=TemporalFact(raw_text=raw, status=TemporalResolutionStatus.UNRESOLVED))
    header = _aware_timestamp(context.date_header_parsed)
    assert header is not None
    local_day = header.astimezone(checked).date()
    years = explicit_years(evidence)
    if len(years) > 1:
        return _conflicting_years(raw, responsibility)
    year = int(next(iter(years))) if years else local_day.year
    try:
        candidate = date(year, MONTHS[match.group(2).casefold()], int(match.group(1)))
        if not years and candidate < local_day:
            candidate = candidate.replace(year=year + 1)
    except ValueError:
        return _failure(NormalizationReason.INVALID_DATE, raw, responsibility, _INVALID_DATE)
    return _resolved(raw, candidate, YearSource.EXPLICIT_MAIL if years else YearSource.MAIL_CONTEXT)




def _aware_timestamp(raw: str | None) -> datetime | None:
    if raw is None:
        return None
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None and parsed.utcoffset() is not None else None


def _context_zone(context: MailDateContext, responsibility: str) -> ZoneInfo | NormalizationResult:
    if context.date_context_status == "conflicting":
        return _failure(NormalizationReason.CONFLICTING_CONTEXT, None, responsibility,
                        "Welcher Mail-Datumskontext soll verwendet werden?")
    if context.date_context_status != "valid":
        return _failure(NormalizationReason.INVALID_CONTEXT, None, responsibility,
                        "Welcher Mail-Datumskontext soll verwendet werden?")
    header, received = _aware_timestamp(context.date_header_parsed), _aware_timestamp(context.imap_received_at)
    if header is None or received is None:
        return _failure(NormalizationReason.INVALID_CONTEXT, None, responsibility,
                        "Welcher Mail-Datumskontext soll verwendet werden?")
    if abs((header.astimezone(UTC) - received.astimezone(UTC)).total_seconds()) > 7 * 86400:
        return _failure(NormalizationReason.CONFLICTING_CONTEXT, None, responsibility,
                        "Welcher Mail-Datumskontext soll verwendet werden?")
    if not context.user_timezone:
        return _failure(NormalizationReason.MISSING_TIMEZONE, None, responsibility,
                        "Welche Zeitzone soll verwendet werden?")
    try:
        return ZoneInfo(context.user_timezone)
    except (ZoneInfoNotFoundError, ValueError):
        return _failure(NormalizationReason.UNKNOWN_TIMEZONE, context.user_timezone, responsibility,
                        "Welche gültige IANA-Zeitzone soll verwendet werden?")


