"""8.7: what a customer session may reach in customer mode – everything else is operator only.

The list is explicit and deny-by-default: a route that is not named here (including every route added
later) is refused for customers before its handler runs, for GET and POST alike. Operator functions
keep their routes; they are simply not reachable with a customer session. Fields inside the settings
forms are limited separately (``config.customer_fields``), and queued commands are checked again
when they run.
"""

from __future__ import annotations

import re

_ID = r"[a-f0-9]{24}"
_PROPOSAL = r"/vorschlag/" + _ID + r"/[A-Za-z0-9_-]{1,64}(?:/.*)?"
_REPORT = r"/berichte/[a-f0-9]{32}"

# (methods, path) – matched against the full request path.
CUSTOMER_ROUTES: tuple[tuple[frozenset[str], re.Pattern[str]], ...] = tuple(
    (frozenset(methods.split()), re.compile(path)) for methods, path in (
        # Own mails, proposals, decisions and their history
        ("GET", r"/|/offen|/probleme|/mails|/verlauf|/briefing|/api/stand|/suche|/dokumente"),
        ("GET POST", _PROPOSAL),
        ("GET", r"/mail/" + _ID + r"(?:/(?:anhang|original)/[0-9]{1,5})?"),
        ("POST", r"/mail/" + _ID + r"/(?:absender-ignorieren|absender-vip|absender-zulassen|domain-ignorieren"
                 r"|entwurf|nachanalyse(?:/[a-f0-9]{32}/(?:abbrechen|uebernehmen))?)"),
        ("GET POST", r"/mails/fehler/alle"),
        ("POST", r"/aktion"),
        ("GET", r"/(?:api/)?aktion/[a-f0-9]{32}"),
        ("POST", r"/aktion/[a-f0-9]{32}/gesehen"),
        ("GET", r"/status/(?:vorschlaege|relevanzfragen|web-aktionen)"),
        ("GET POST", r"/serie/.+"),
        # Topics and sender rules
        ("GET", r"/themen|/themen/(?:relevant|ausschluss)/[a-z0-9_-]{1,64}|/themen/entwurf/[a-f0-9]{64}"),
        # 8.7.7: activity reports of the instance's mailboxes, estimates in points only
        ("GET", r"/berichte|/berichte/neu|" + _REPORT + r"(?:/export\.xlsx)?"),
        ("POST", r"/berichte|" + _REPORT + r"/aktion"),
        ("GET POST", r"/berichte/absender-pdf(?:/[a-f0-9]{32})?"),
        ("GET", r"/berichte/absender-pdf/[a-f0-9]{32}/download\.pdf"),
        ("GET POST", _REPORT + r"/mail/[0-9]{1,6}"),
        ("POST", r"/themen/(?:pruefen|speichern)"),
        ("GET POST", r"/einstellungen/(?:absender|ignorierte-absender)(?:/.*)?"),
        # Notifications and push
        ("GET POST", r"/(?:einstellungen/)?benachrichtigungen|/push/kanaele"),
        ("GET POST", r"/api/push/(?:public-key|status|subscribe|unsubscribe|test)"),
        # Own mailboxes and targets, with their connection flows (no generic credential editor)
        ("GET POST", r"/einstellungen/postfaecher(?:/.*)?"),
        ("GET POST", r"/einstellungen/zielprofile(?:/.*)?"),
        # 9.11.3: personal instructions to the AI.
        ("GET POST", r"/einstellungen/ki-anweisungen(?:/.*)?"),
        # 8.8.4: read-only pass over the own mailboxes and targets (cooldown, time limits, no model call)
        ("POST", r"/einstellungen/verbindungen/pruefen"),
        # 9.10.1: the own connections on one page (state, target, scope and the flows that repair them)
        ("GET", r"/einstellungen/verbindungen"),
        ("GET POST", r"/auth/(?:google|microsoft|notion)(?:/.*)?"),
        ("GET POST", r"/einrichtung/(?:google|microsoft|notion)(?:/.*)?"),
        # 8.8.1: hosted sign-in through Inboxstride for own targets and mailboxes (each step needs session + CSRF)
        ("GET POST", r"/google/(?:verbinden|kalender(?:/wechseln)?)|/(?:microsoft|notion)/(?:verbinden|ziele)"),
        ("POST", r"/(?:google|microsoft|notion)/trennen"),
        ("GET POST", r"/postfach/oauth(?:/ordner)?"),
        ("POST", r"/postfach/oauth/trennen|/einrichtung/postfach/abschluss"),
        ("GET", r"/auth/status/[a-f0-9]{64}"),
        # 8.7.7 (operator decision 26.11.2026): Notion data source and property mapping of own profiles
        ("GET POST", r"/notion/(?:datenquelle|zuordnung)"),
        # Own devices, password and sign-out
        ("GET POST", r"/geraete(?:/.*)?|/einstellungen/web-passwort"),
        ("POST", r"/abmelden"),
        # Help: product documentation and the help chat (its calls count as usage)
        # 8.8.6: not the operator's guide to own Google client credentials (it names .env entries)
        ("GET POST", r"/hilfe(?:/(?!google-playground$).*)?"),
        ("GET", r"/api/hilfe/(?:fenster|auftrag/[a-f0-9]{32})"),
        # Usage in points; 8.7.6: the customer's own settings overview (only customer areas)
        ("GET", r"/verbrauch|/einstellungen|/datenschutz"),
        # 8.8.2: own personal values (language, time zone, durations, reminder, drafts, briefings)
        ("GET POST", r"/einstellungen/allgemein"),
        # 8.8.3: the controlled restart that makes saved values active (stopping stays operator only)
        ("GET POST", r"/einstellungen/neustarten"),
        # 8.7.4: learning shows points only; adoptions change only topics, sender rules and folders
        ("GET POST", r"/lernen|/lernen/postfach|/lernen/entscheidungen|/themen/lernen|/lernen/absenderregeln"),
        # 9.11.5: questions about the own archive (read only) and its allowed sources
        ("GET", r"/archivfragen"),
        # 10.2: follow-ups and the seven-day overview
        ("GET", r"/wiedervorlage|/woche"),
        # 10.6: the own calendars, read only
        ("GET", r"/kalender(?:/termin/[a-f0-9]{32})?"),
        ("POST", r"/wiedervorlage/aktion"),
        ("GET POST", r"/wiedervorlage/mail/" + _ID),
        # 10.4: cases; every member keeps its own rights, a case only bundles
        ("GET", r"/vorgaenge|/vorgaenge/[a-f0-9]{32}"),
        ("POST", r"/vorgaenge/aktion"),
        # 10.4.1
        ("GET", r"/projekte|/projekte/[a-f0-9]{32}"),
        ("POST", r"/projekte/aktion"),
        # 10.7.0: the own view; it changes only how pages look
        ("GET", r"/ansicht(?:/navigation|/startseite)?|/startseite/kalender"),
        ("POST", r"/ansicht/aktion|/suche/gespeichert|/dokumente|/datenschutz/export"),
        # 10.5.2: personal context knowledge; it only adds sources
        ("GET", r"/kontext"),
        ("POST", r"/kontext/aktion"),
        ("POST", r"/archivfragen/(?:fragen|quellen)"),
        ("GET", r"/api/lernen|/api/lernen/uebersicht|/lernen/vorschlaege|/lernen/absender-hinweis"),
        ("POST", r"/lernen/absender-hinweis/(?:uebernehmen|nicht-mehr-vorschlagen|wieder-zulassen)"
                 r"|/lernen/hinweis-ausblenden|/lernen/absenderregeln/(?:aktivieren|ablehnen|zuruecknehmen)"),
    )
)


# Routes without a session (language switch, sign-in); links to them work for everyone.
PUBLIC_LINKS = re.compile(r"/sprache|/(?:de|en)/|/anmelden(?:/.*)?")


def customer_may(method: str, path: str) -> bool:
    """Whether a customer session may call ``method path`` at all."""
    return any(method in methods and pattern.fullmatch(path) for methods, pattern in CUSTOMER_ROUTES)


def customer_may_link(href: str) -> bool:
    """Whether a local link (path with optional query or fragment) works in a customer session."""
    path = href.split("#", 1)[0].split("?", 1)[0]
    return bool(PUBLIC_LINKS.fullmatch(path)) or customer_may("GET", path)


__all__ = ["CUSTOMER_ROUTES", "PUBLIC_LINKS", "customer_may", "customer_may_link"]
