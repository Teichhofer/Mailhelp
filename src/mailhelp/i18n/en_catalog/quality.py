"""10.5 (Planung 10.5): AI quality – how fields are backed, steps, context and the evaluation of corrections."""
from __future__ import annotations

CATALOG: dict[str, str] = {
    # 10.5.0 (AP 29)
    "Beleglage": "Evidence",
    "✓ ausdrücklich genannt": "✓ stated explicitly",
    "≈ abgeleitet, nicht wörtlich im Text": "≈ derived, not literally in the text",
    "⚠ widersprüchlich": "⚠ contradictory",
    "– nicht genannt": "– not stated",
    "✎ von dir eingetragen": "✎ entered by you",
    "Quelle nicht mehr lesbar": "Source no longer readable",
    "⚠ {field} widersprüchlich": "⚠ {field} contradictory",
    "Textstelle zeigen": "Show passage",
    "{count} Textstellen zeigen": "Show {count} passages",
    # 10.5.1 (AP 26): steps from running text
    "Wird als Aufgabe mit {count} Unteraufgaben angelegt.": "Will be created as a task with {count} subtasks.",
    "Dieser Dienst kennt keine Unteraufgaben: Die Teilschritte stehen als Liste im Text der Aufgabe.":
        "This service has no subtasks: the steps appear as a list in the text of the task.",
    "Weitere {count} Teilschritte nicht übernommen (höchstens {limit}).":
        "{count} further steps not taken over (at most {limit}).",
    "Alle Teilschritte verwerfen": "Discard all steps",
}
