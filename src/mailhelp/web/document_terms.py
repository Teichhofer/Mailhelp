"""Only explicit, single-valued clauses give a local review date."""
from __future__ import annotations

import re
from calendar import monthrange
from datetime import date, datetime, timedelta

from ..i18n import tr
from .pages import e

CLAUSE = re.compile(
    r"(Vertragsbeginn|Laufzeit|Vertragsende|Verlängerung|Kündigung bis|Kündigungsfrist)\s*:\s*(.+)", re.I)


def day(raw: str) -> date:
    return datetime.strptime(raw, "%d.%m.%Y" if "." in raw else "%Y-%m-%d").date()


def shift(start: date, months: int) -> date:
    year, month = divmod(start.year * 12 + start.month - 1 + months, 12)
    return date(year, month + 1, min(start.day, monthrange(year, month + 1)[1]))


def calculate(values: dict[str, str]) -> str:
    if "kündigung bis" in values and "kündigungsfrist" not in values:
        return f'{e(tr("Fester Stichtag"))} → {day(values["kündigung bis"]).isoformat()}'
    notice = re.fullmatch(r"(\d{1,4}) (Tage?|Wochen?|Monate?) (?:vor|zum) (?:Vertragsende|Laufzeitende)",
                          values.get("kündigungsfrist", ""), re.I)
    if not notice or "kündigung bis" in values:
        return ""
    proof = ""
    if "vertragsende" in values:
        end = day(values["vertragsende"])
    else:
        length = re.fullmatch(r"(\d{1,3}) Monate?", values.get("laufzeit", ""), re.I)
        if not length:
            return ""
        start = day(values["vertragsbeginn"])
        end = shift(start, int(length[1])) - timedelta(days=1)
        proof = f'{start} + {e(length[0])} − 1 {e(tr("Tag"))} = '
    count, unit = int(notice[1]), notice[2].lower()
    result = (shift(end, -count) if unit.startswith("monat")
              else end - timedelta(days=count * (7 if unit.startswith("woche") else 1)))
    return f"{proof}{end} − {count} {e(notice[2])} = {result}"


def terms(text: str, resolved: bool) -> str:
    evidence = [line.strip() for line in text.splitlines()
                if re.search("Vertragsbeginn|Vertragsende|Laufzeit|Verlängerung|Kündig|Nachtrag", line, re.I)]
    if not evidence:
        return ""
    values: dict[str, str] = {}
    for line in evidence:
        match = CLAUSE.fullmatch(line)
        if not match or match[1].lower() in values:
            resolved = False
        else:
            values[match[1].lower()] = match[2]
    try:
        proof = calculate(values) if resolved else ""
    except (ValueError, KeyError, OverflowError):
        proof = ""
    label = tr("Fristvorschlag prüfen") if proof else tr("Angaben oder gültige Fassung klären")
    return (f'<h3>{e(label)}</h3><ul>' + "".join(f"<li>{e(line)}</li>" for line in evidence)
            + f'</ul><p>{proof}</p><p>{e(tr("Nur zur Prüfung. Kein Versand und kein Kalendereintrag."))}</p>')
