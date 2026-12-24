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
}
