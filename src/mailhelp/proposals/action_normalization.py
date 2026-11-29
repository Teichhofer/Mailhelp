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
from dataclasses import replace
from datetime import UTC, date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from ..domain.extraction import ExtractedEvent, ExtractedTask
from ..domain.temporal import (
    TemporalFact,
    TemporalResolutionStatus,
    TimeRequirement,
)
from ..text.german_dates import (
    MONTH_PATTERN,
)
from .date_normalization import (
    _CONFLICTING_YEARS as _CONFLICTING_YEARS,
)
from .date_normalization import (
    _DATE_DE as _DATE_DE,
)
from .date_normalization import (
    _DATE_ISO as _DATE_ISO,
)
from .date_normalization import (
    _DATE_NAMED as _DATE_NAMED,
)
from .date_normalization import (
    _DATE_RANGE_MONTHS as _DATE_RANGE_MONTHS,
)
from .date_normalization import (
    _DATE_RANGE_NAMED as _DATE_RANGE_NAMED,
)
from .date_normalization import (
    _DATE_RANGE_NUMERIC as _DATE_RANGE_NUMERIC,
)
from .date_normalization import (
    _DATE_RANGE_SHORT as _DATE_RANGE_SHORT,
)
from .date_normalization import (
    _DATE_RANGE_STAY as _DATE_RANGE_STAY,
)
from .date_normalization import (
    _DATE_YEARLESS as _DATE_YEARLESS,
)
from .date_normalization import (
    _INVALID_DATE as _INVALID_DATE,
)
from .date_normalization import (
    _SEPARATOR as _SEPARATOR,
)
from .date_normalization import (
    _TIME as _TIME,
)
from .date_normalization import (
    _TIME_PREFIX as _TIME_PREFIX,
)
from .date_normalization import (
    _WEEKDAY as _WEEKDAY,
)
from .date_normalization import (
    _WEEKDAY_MISMATCH as _WEEKDAY_MISMATCH,
)
from .date_normalization import (
    MailDateContext as MailDateContext,
)
from .date_normalization import (
    NormalizationReason as NormalizationReason,
)
from .date_normalization import (
    NormalizationResult as NormalizationResult,
)
from .date_normalization import (
    TemporalValue as TemporalValue,
)
from .date_normalization import (
    _aware_timestamp as _aware_timestamp,
)
from .date_normalization import (
    _conflicting_years as _conflicting_years,
)
from .date_normalization import (
    _context_zone as _context_zone,
)
from .date_normalization import (
    _date_ranges as _date_ranges,
)
from .date_normalization import (
    _DateResult as _DateResult,
)
from .date_normalization import (
    _failure as _failure,
)
from .date_normalization import (
    _named_date as _named_date,
)
from .date_normalization import (
    _numeric_date as _numeric_date,
)
from .date_normalization import (
    _parse_date as _parse_date,
)
from .date_normalization import (
    _Range as _Range,
)
from .date_normalization import (
    _range as _range,
)
from .date_normalization import (
    _resolved as _resolved,
)
from .date_normalization import (
    _source_weekday as _source_weekday,
)
from .date_normalization import (
    _unambiguous_date_range as _unambiguous_date_range,
)
from .date_normalization import (
    _yearless_date as _yearless_date,
)
from .date_normalization import (
    _yearless_range as _yearless_range,
)
from .date_normalization import (
    evidence_date_matches as evidence_date_matches,
)
from .date_normalization import (
    resolve_day as resolve_day,
)


def _parse_time(raw: str, responsibility: str) -> time | NormalizationResult:
    match = _TIME.fullmatch(raw.strip())
    if match is None:
        return _failure(NormalizationReason.UNSUPPORTED_TIME, raw, responsibility,
                        "Bitte die Uhrzeit als HH:MM oder HH:MM:SS angeben.")
    try:
        hour = match.group(1) or match.group(4)
        minute = match.group(2) or match.group(5) or 0
        second = match.group(3) or match.group(6) or 0
        return time(int(hour), int(minute), int(second))
    except ValueError:
        return _failure(NormalizationReason.INVALID_TIME, raw, responsibility,
                        "Bitte eine gültige Uhrzeit angeben.")


def _localize(day: date, clock: time, zone: ZoneInfo, responsibility: str) -> datetime | NormalizationResult:
    naive = datetime.combine(day, clock)
    candidates: list[datetime] = []
    for fold in (0, 1):
        candidate = naive.replace(tzinfo=zone, fold=fold)
        if candidate.astimezone(UTC).astimezone(zone).replace(tzinfo=None) == naive:
            if not candidates or candidate.utcoffset() != candidates[0].utcoffset():
                candidates.append(candidate)
    if not candidates:
        return _failure(NormalizationReason.NONEXISTENT_LOCAL_TIME, clock.isoformat(), responsibility,
                        "Diese Ortszeit existiert wegen der Zeitumstellung nicht; welche Uhrzeit ist gemeint?")
    if len(candidates) > 1:
        return _failure(NormalizationReason.AMBIGUOUS_LOCAL_TIME, clock.isoformat(), responsibility,
                        "Welcher UTC-Offset gilt für diese doppelte Ortszeit?")
    return candidates[0]


def _explicit_offset(raw: str) -> timezone:
    """Convert the already schema-validated UTC offset into a fixed timezone."""
    sign = 1 if raw[3] == "+" else -1
    return timezone(sign * timedelta(hours=int(raw[4:6]), minutes=int(raw[7:9])))


_TIME_RANGE = re.compile(
    r"(?i)(?:von\s+)?(?P<start>.+?)\s*(?:-|\u2013|\u2014|\bbis\b)\s*(?P<end>.+)\Z")


def _zone_label_as_local_zone(offset: timezone, day: date, clock: time,
                              context: MailDateContext,
                              responsibility: str) -> timezone | ZoneInfo:
    """Treat a standard-offset zone label during daylight saving as local time.

    Calendar systems print zones as "(UTC+01:00) Amsterdam, Berlin, ..." with
    the standard offset, also while summer time applies.  If the extracted
    offset equals the user zone's standard offset but that zone observes
    daylight saving time on this date, the clock is local time in the user
    zone.  Any other explicit offset keeps its instant.
    """
    user_zone = _context_zone(context, responsibility)
    if isinstance(user_zone, NormalizationResult):
        return offset
    local = datetime.combine(day, clock, user_zone)
    daylight = local.dst()
    standard = local.utcoffset()
    assert daylight is not None and standard is not None
    if daylight and offset.utcoffset(None) == standard - daylight:
        return user_zone
    return offset


def split_time_range(event: ExtractedEvent) -> ExtractedEvent:
    """Split a verbatim clock range that was copied into ``time_text``.

    Both parts must be supported clock times.  A separately extracted end is
    only accepted when it names the same time; any other combination is
    returned unchanged so the regular clarification applies.
    """
    match = _TIME_RANGE.fullmatch((event.time_text or "").strip())
    if match is None:
        return event
    start, end = match.group("start"), match.group("end")
    start_clock, end_clock = _parse_time(start, event.responsibility), _parse_time(end, event.responsibility)
    if not (isinstance(start_clock, time) and isinstance(end_clock, time)):
        return event
    if event.end_time_text is not None and _parse_time(
            event.end_time_text, event.responsibility) != end_clock:
        return event
    return event.model_copy(update={"time_text": start.strip(),
                                    "end_time_text": event.end_time_text or end.strip()})


def _range_fact(date_range: _Range) -> TemporalFact:
    return TemporalFact(raw_text=date_range.text, normalized_date=date_range.start,
                        year_source=date_range.year_source, status=TemporalResolutionStatus.RESOLVED)


def _normalize_date_range(event: ExtractedEvent, context: MailDateContext,
                          date_range: _Range) -> NormalizationResult:
    """An explicit multi-day range without clock times is an all-day interval."""
    responsibility = event.responsibility
    raw_range, start_day, inclusive_end = date_range.text, date_range.start, date_range.end
    checked = _context_zone(context, responsibility)
    fact = _range_fact(date_range)
    if isinstance(checked, NormalizationResult):
        return replace(checked, temporal_fact=fact)
    return NormalizationResult(
        TemporalValue(start_day, inclusive_end + timedelta(days=1), True), None,
        raw_range, None, responsibility, temporal_fact=fact)


def _unresolved_event_day(event: ExtractedEvent, parsed_day: NormalizationResult) -> NormalizationResult:
    """The day needs a reply; an explicit clock is kept as a known fact."""
    # Date resolution and clock extraction are independent facts.  Do not
    # discard an explicit clock merely because the year/date needs a reply.
    if event.time_text is not None and event.time_requirement == TimeRequirement.TIMED:
        parsed_clock = _parse_time(event.time_text, event.responsibility)
        if isinstance(parsed_clock, time):
            return replace(parsed_day, known_start_time=parsed_clock)
    if parsed_day.temporal_fact is None:
        return replace(parsed_day, temporal_fact=TemporalFact(
            raw_text=event.date_text,
            status=("conflicting" if parsed_day.reason == NormalizationReason.CONFLICTING_CONTEXT
                    else "unresolved")))
    return parsed_day


def _normalize_all_day(event: ExtractedEvent, context: MailDateContext, day: date,
                       fact: TemporalFact) -> NormalizationResult:
    responsibility = event.responsibility
    if event.time_text is not None or event.end_time_text is not None:
        return replace(_failure(NormalizationReason.INVALID_TIME,
                       event.time_text or event.end_time_text, responsibility,
                       "Ein ausdrücklich ganztägiger Termin darf keine Uhrzeit enthalten."),
                       temporal_fact=fact)
    checked = _context_zone(context, responsibility)
    if isinstance(checked, NormalizationResult):
        return replace(checked, temporal_fact=fact)
    return NormalizationResult(TemporalValue(day, day + timedelta(days=1), True), None,
                               event.date_text, None, responsibility, temporal_fact=fact)


def _normalize_timed(event: ExtractedEvent, context: MailDateContext, day: date,
                     fact: TemporalFact, end_day: date | None = None) -> NormalizationResult:
    """Start on the event day, end on *end_day* (7.4: a multi-day range) or the same day.

    Missing parts become one concrete question; the known start stays a known fact.
    """
    last = end_day or day
    responsibility = event.responsibility
    if event.time_text is None:
        if event.end_time_text is not None:
            result = _failure(NormalizationReason.MISSING_TIME, event.end_time_text, responsibility,
                              "Wann beginnt der Termin?")
        else:
            result = _failure(NormalizationReason.MISSING_TIME, event.date_text, responsibility,
                              "Wann beginnt der Termin?")
        return replace(result, known_date=day, known_end_date=end_day, temporal_fact=fact)
    zone = (_explicit_offset(event.timezone_offset_text)
            if event.timezone_offset_text is not None
            else _context_zone(context, responsibility))
    if isinstance(zone, NormalizationResult):
        return replace(zone, temporal_fact=fact)
    start_clock = _parse_time(event.time_text, responsibility)
    if isinstance(start_clock, NormalizationResult):
        return replace(start_clock, temporal_fact=fact)
    if isinstance(zone, timezone):
        zone = _zone_label_as_local_zone(zone, day, start_clock, context, responsibility)
    start = (datetime.combine(day, start_clock, zone)
             if isinstance(zone, timezone) else _localize(day, start_clock, zone, responsibility))
    if isinstance(start, NormalizationResult):
        return replace(start, temporal_fact=fact)
    if event.end_time_text is None:
        if event.duration_minutes is not None and not event.duration_is_upper_bound:
            duration_end = start + timedelta(minutes=event.duration_minutes)
            return NormalizationResult(TemporalValue(start, duration_end, False), None,
                                       f"{event.date_text} {event.time_text}", None,
                                       responsibility, temporal_fact=fact)
        question = "Wann endet der Termin?" if last == day else f"Wann endet der Termin am {last:%d.%m.%Y}?"
        result = _failure(NormalizationReason.MISSING_END_TIME, event.time_text, responsibility, question)
        return replace(result, known_date=day, known_start=start, known_end_date=end_day, temporal_fact=fact)
    end_clock = _parse_time(event.end_time_text, responsibility)
    if isinstance(end_clock, NormalizationResult):
        return replace(end_clock, temporal_fact=fact)
    end = (datetime.combine(last, end_clock, zone)
           if isinstance(zone, timezone) else _localize(last, end_clock, zone, responsibility))
    if isinstance(end, NormalizationResult):
        return replace(end, temporal_fact=fact)
    if end <= start:
        return replace(_failure(NormalizationReason.END_NOT_AFTER_START,
                       f"{event.time_text}–{event.end_time_text}", responsibility,
                       "Liegt das Ende an einem anderen Tag oder ist eine Uhrzeit falsch?"),
                       temporal_fact=fact)
    return NormalizationResult(TemporalValue(start, end, False), None,
                               f"{event.date_text} {event.time_text}–{event.end_time_text}", None,
                               responsibility, temporal_fact=fact)


def normalize_event(event: ExtractedEvent, context: MailDateContext) -> NormalizationResult:
    """Normalize an event without making a responsibility decision."""
    event = split_time_range(event)
    date_range = _unambiguous_date_range(event)
    if date_range is None:
        inferred = _yearless_range(event, context)
        if isinstance(inferred, NormalizationResult):
            return inferred
        date_range = inferred
    if date_range is not None:
        if date_range.contradicted:
            return replace(_failure(NormalizationReason.INVALID_DATE, date_range.text, event.responsibility,
                                    _WEEKDAY_MISMATCH),
                           temporal_fact=TemporalFact(raw_text=date_range.text,
                                                      status=TemporalResolutionStatus.UNRESOLVED))
        for boundary in (date_range.start, date_range.end):
            if (conflict := _source_weekday(boundary, context, event.responsibility)) is not None:
                return conflict
        if event.time_requirement == TimeRequirement.ALL_DAY or (
                event.time_text is None and event.end_time_text is None):
            return _normalize_date_range(event, context, date_range)
        # 7.4: a timed multi-day event starts on the first and ends on the last day.
        return _normalize_timed(event, context, date_range.start, _range_fact(date_range), date_range.end)
    parsed_day = _parse_date(event.date_text, event.responsibility, context, event.evidence)
    if isinstance(parsed_day, NormalizationResult):
        return _unresolved_event_day(event, parsed_day)
    day, fact = parsed_day
    if (conflict := _source_weekday(day, context, event.responsibility)) is not None:
        return _unresolved_event_day(event, conflict)
    if event.time_requirement == TimeRequirement.ALL_DAY:
        return _normalize_all_day(event, context, day, fact)
    return _normalize_timed(event, context, day, fact)


# A verbatim deadline keeps its signal words ("bis 01.10.2026"). Only these
# inclusive signals and a trailing remark are removed; "vor" changes the meaning.
_DEADLINE_LEAD = re.compile(
    r"(?i)^(?:(?:bis|spätestens|spaetestens|zum|am|einschließlich|einschliesslich|den)\s+)+")
_DEADLINE_TAIL = re.compile(r"\s*(?:\([^()]*\))?\s*[.,;:]?\s*\Z")
DEADLINE_DATE_PATTERN = (r"\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4}|"
                  rf"\d{{1,2}}\.?\s+(?:{MONTH_PATTERN})\s+\d{{4}}")
_EVIDENCE_DEADLINE = re.compile(
    r"(?i)(?:\bbis(?:\s+(?:zum|spätestens|einschließlich))?|\bspätestens(?:\s+(?:am|zum|bis))?|"
    r"\bfrist\s*:?|\banmeldeschluss\s*:?)\s+(?:(?:den|am|zum)\s+)?"
    rf"({DEADLINE_DATE_PATTERN})(?![\d.-]\d)")


def deadline_core(raw: str) -> str:
    return _DEADLINE_TAIL.sub("", _DEADLINE_LEAD.sub("", raw.strip()))


def recover_task_due(task: ExtractedTask) -> ExtractedTask:
    """Take a missing deadline from the evidence only if it is unambiguous.

    The evidence is a verbatim quote of the mail.  Exactly one supported date
    behind an explicit deadline signal is accepted; several different dates,
    unsupported values or dates without such a signal leave the task unchanged.
    """
    if task.due_text is not None:
        return task
    found = {match.group(1) for match in _EVIDENCE_DEADLINE.finditer(task.evidence)}
    if len(found) != 1:
        return task
    return task.model_copy(update={"due_text": found.pop()})


def normalize_task_due(task: ExtractedTask, context: MailDateContext) -> NormalizationResult:
    """Normalize a date or an explicit local date and clock time without dropping the clock."""
    responsibility = task.responsibility
    if task.due_text is None:
        return _failure(NormalizationReason.MISSING_DATE, None, responsibility,
                        "Soll die Aufgabe eine Fälligkeit haben?")
    core = deadline_core(task.due_text)
    timed = re.fullmatch(r"(\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4})(?:[ T]| at | um )"
                         r"(\d{1,2}:\d{2}(?::\d{2})?)(?: Uhr)?", core, re.I)
    parsed = _parse_date(timed[1] if timed is not None else core, responsibility, context, task.evidence)
    if isinstance(parsed, NormalizationResult):
        # Questions and diagnostics always quote the unchanged extraction.
        parsed = _parse_date(task.due_text, responsibility, context, task.evidence)
    if isinstance(parsed, NormalizationResult):
        return parsed
    parsed_day, fact = parsed
    if (conflict := _source_weekday(parsed_day, context, responsibility)) is not None:
        return conflict
    fact = fact.model_copy(update={"raw_text": task.due_text})
    checked = _context_zone(context, responsibility)
    if isinstance(checked, NormalizationResult):
        return replace(checked, temporal_fact=fact)
    value: date | datetime = parsed_day
    if timed is not None:
        clock = _parse_time(timed[2], responsibility)
        if isinstance(clock, NormalizationResult):
            return replace(clock, raw_value=task.due_text, temporal_fact=fact)
        localized = _localize(parsed_day, clock, checked, responsibility)
        if isinstance(localized, NormalizationResult):
            return replace(localized, raw_value=task.due_text, temporal_fact=fact)
        value = localized
    return NormalizationResult(value, None, task.due_text, None, responsibility,
                               temporal_fact=fact)
