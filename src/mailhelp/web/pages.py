"""Server-rendered HTML pages.

Every value from mails, LLM output or users is escaped with :func:`e`; links
from mails are shown as text.  Pages work without JavaScript; ``app.js`` only
adds the connection indicator and the automatic refresh.
"""

from __future__ import annotations

import html
import re
from collections.abc import Callable, Mapping, Sequence
from contextvars import ContextVar
from datetime import datetime
from types import MappingProxyType

from ..formatting import format_datetime_local
from ..i18n import Locale, current, heading, msg, stored, tr
from .auth import WebSession
from .banners import digest, page_notices, render_banners
from .js_texts import messages
from .permissions import customer_may_link
from .personal_view import VIEW


def e(value: object) -> str:
    """Escape any value for HTML text and attribute positions."""
    return html.escape(str(value), quote=True)


NAVIGATION = (
    ("/", "Offen"),
    ("/mails", "Mails"),
    ("/kalender", msg("Kalender")),
    ("/suche", msg("Suche")),
    ("/verlauf", msg("Verlauf")),
    ("/status", "Status"),
    ("/auswertung", msg("Auswertung")),
    ("/berichte", msg("Berichte")),
    ("/einstellungen", msg("Einstellungen")),
    ("/geraete", msg("Geräte")),
    ("/abgleich", msg("Vorschlagsabgleich")),
    ("/lernen", msg("Lernen")),
    ("/verbrauch", msg("Verbrauch")),
)

NAVIGATION_GROUPS = (
    (msg("Arbeitsbereich"), ("/", "/mails", "/kalender", "/suche", "/abgleich")),
    (msg("Einblicke"), ("/verlauf", "/berichte", "/auswertung", "/status", "/verbrauch")),
    (msg("Verwaltung"), ("/einstellungen", "/lernen", "/geraete")),
)
NAVIGATION_ICONS = {
    "/": "M4 4h16v16H4z M8 12l3 3 5-6",
    "/mails": "M3 6h18v12H3z M3 6l9 7 9-7",
    "/kalender": "M4 5h16v16H4z M4 10h16 M8 3v4 M16 3v4",
    "/suche": "M10.5 4a6.5 6.5 0 1 0 0 13a6.5 6.5 0 1 0 0-13z M15.5 15.5L21 21",
    "/abgleich": "M4 7h14l-3-3 M20 17H6l3 3 M18 7l-3 3 M6 17l3-3",
    "/verlauf": "M12 7v5l3 2 M4 4v5h5 M4 9a8 8 0 1 1 1 8",
    "/berichte": "M5 3h10l4 4v14H5z M14 3v5h5 M8 12h8 M8 16h6",
    "/auswertung": "M4 3v17h17 M8 16v-5 M13 16V6 M18 16v-8",
    "/status": "M3 12h4l3-7 4 14 3-7h4",
    "/einstellungen": "M4 7h16 M4 17h16 M9 4v6 M15 14v6",
    "/geraete": "M7 2h10v20H7z M10 18h4",
    "/lernen": "M3 5h8v15H3z M13 5h8v15h-8z M5 9h4 M15 9h4",
    "/verbrauch": "M12 3a9 9 0 1 0 9 9h-9z M14 3.5A8 8 0 0 1 20.5 10H14z",
    "/probleme": "M12 4l9 16H3z M12 10v4 M12 17h.01",
}
# 10.7.5: the entries of the reduced view; "Probleme" has no entry in the complete menu, where it belongs to "Status".
SIMPLE_NAVIGATION = {"/": "Offen", "/kalender": msg("Kalender"), "/probleme": msg("Probleme"), "/suche": msg("Suche")}
# 8.7.6: "Verbrauch" is the customer's page; operators reach it from the settings (no new link for them).
STANDARD_ORDER = tuple(href for _title, routes in NAVIGATION_GROUPS for href in routes)
CUSTOMER_NAVIGATION = frozenset({"/verbrauch"})


# 5.0.1: the phone bar at the bottom shows these routes; the others are under "Mehr".
# 6.2.8 (E3): the reconciliation is daily work and takes the place of the status page.
TAB_BAR = ("/", "/mails", "/abgleich", "/verlauf")
# Labels that would not fit a fifth of a 320 px phone bar.
TAB_LABELS = {"/abgleich": msg("Abgleich")}
MORE_ICON = "M5 12h.01 M12 12h.01 M19 12h.01"

# 8.7.6 (AP4a): whether the current request belongs to a customer session; set by the session guard.
CUSTOMER_VIEW: ContextVar[bool] = ContextVar("customer_view", default=False)
_ANCHOR = re.compile(r'<a\b[^>]*?\bhref="(/[^"]*)"[^>]*>.*?</a>', re.S)
_SEPARATORS = re.compile(r'(?:\s*·\s*){2,}')
_EDGE_SEPARATORS = re.compile(r'(<p[^>]*>)\s*·\s*|\s*·\s*(</p>)')


def shown(href: str) -> bool:
    """Whether the navigation shows *href* in the current request."""
    if CUSTOMER_VIEW.get():
        return customer_may_link(href)
    return href not in CUSTOMER_NAVIGATION


def entry_name(href: str) -> str:
    """10.7.1: the stable name of a menu entry in a stored order."""
    return href.strip("/") or "offen"


def arranged(order: Sequence[str]) -> list[str]:
    """10.7.1: the entries this request may show, in the own order; entries the order lacks follow at the end.

    A stored name never grants anything: unknown names and entries of another role are left out here, and the
    session guard refuses their pages.
    """
    allowed = {entry_name(href): href for href in STANDARD_ORDER if shown(href)}
    return [allowed[name] for name in dict.fromkeys([*order, *allowed]) if name in allowed]


def phone_bar(entries: Sequence[str]) -> list[str]:
    """The four entries of the phone bar; the open decisions always keep a place in it."""
    first = list(entries[:len(TAB_BAR)])
    return first if "/" in first else [*first[:-1], "/"]


def customer_links(page: str) -> str:
    """Drop every local link a customer may not open; the caller only passes trusted page markup.

    Pages keep their operator links; for customers the frame removes them in one place, so no page
    (including later ones) can point a customer at a route that answers "Nur für den Betreiber".
    """
    return filter_links(page, customer_may_link)


def filter_links(page: str, allowed: Callable[[str], bool]) -> str:
    """Drop every local link whose target *allowed* refuses (8.8.5: also used by the demo)."""
    def keep(match: re.Match[str]) -> str:
        return match.group(0) if allowed(html.unescape(match.group(1))) else ""

    page = _SEPARATORS.sub(" · ", _ANCHOR.sub(keep, page))
    return _EDGE_SEPARATORS.sub(lambda match: match.group(1) or match.group(2), page)


# Open decisions of the current request, set once by the session guard (5.0.1).
OPEN_DECISIONS: ContextVar[int] = ContextVar("open_decisions", default=0)
# 9.10.5: the state revision the current page was rendered at ("<process>.<n>"), set by the session guard.
PAGE_REVISION: ContextVar[str] = ContextVar("page_revision", default="")
# 9.10.5: pages with one of these refresh signals update their results in place instead of reloading.
LIVE_STATES = frozenset({"/api/stand", "/api/stand?seite=mails", "/api/stand?seite=zugaenge"})
ASSET_URLS: ContextVar[Mapping[str, str]] = ContextVar("asset_urls", default=MappingProxyType({}))
# 7.0.12: the page scripts by area; deferred, so they run in this order after parsing.
PAGE_SCRIPTS = ("app.js", "open-list.js", "dialogs.js", "push.js", "settings.js", "help.js")
# 5.3.12: whether the current request shows the floating help chat button (settings pages).
HELP_BUTTON: ContextVar[bool] = ContextVar("help_button", default=False)
HELP_WINDOW: ContextVar[Callable[[], str] | None] = ContextVar("help_window", default=None)
HELP_ICON = "M4 5h16v11H9l-5 4z M8 9h8 M8 12h5"


def shows_help_button(path: str) -> bool:
    """The settings area: every page below /einstellungen and the topics page."""
    return (path in {"/themen", "/lernen", "/einrichtung", "/diagnose", "/geraete", "/benachrichtigungen",
                     "/hilfe/frage", "/hilfe/leeren", "/hilfe/fenster"}
            or path.startswith(("/einstellungen/", "/themen/", "/lernen/", "/dienst/", "/einrichtung/", "/aktion/"))
            or path == "/einstellungen")


def _help_button() -> str:
    return (f'<a class="help-fab" href="/hilfe" aria-label="{tr("Hilfschat öffnen")}" title="{tr("Hilfschat öffnen")}">'
            + _icon(HELP_ICON) + "</a>")


def _icon(path: str) -> str:
    return (f'<svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
            f'<path d="{path}"/></svg>')


def _link(href: str, active: str | None, open_count: int, *, tab: bool = False) -> str:
    current = ' aria-current="page"' if href == active else ""
    badge = ""
    if href == "/" and open_count:
        current += msg(' aria-describedby="offen-zahl"')
        badge = f'<span class="nav-count" aria-hidden="true">{open_count}</span>'
    name = dict(NAVIGATION).get(href) or SIMPLE_NAVIGATION[href]
    label = heading(TAB_LABELS.get(href, name) if tab else name)
    return f'<a href="{href}"{current}>{_icon(NAVIGATION_ICONS[href])}<span class="nav-label">{label}</span>{badge}</a>'


def _navigation(active: str | None) -> tuple[str, str]:
    """Sidebar (from 900 px), phone bar with "Mehr" (below 900 px); both work without JavaScript."""
    open_count = OPEN_DECISIONS.get()
    groups = []
    view = VIEW.get()()
    if view.simple:
        own = [href for href in SIMPLE_NAVIGATION if shown(href)]
    else:
        own = arranged(view.navigation) if view.navigation else []
        active = "/status" if active == "/probleme" else active
    bar = phone_bar(own) if own else [href for href in TAB_BAR if shown(href)]
    rest = own or [href for href, _label in NAVIGATION if shown(href)]
    if own:
        groups.append('<div class="nav-section">' + "".join(_link(href, active, open_count) for href in own) + "</div>")
    else:
        for title, routes in NAVIGATION_GROUPS:
            links = "".join(_link(href, active, open_count) for href in routes if shown(href))
            groups.append(f'<div class="nav-section"><p class="nav-section-label">{tr(title)}</p>{links}</div>')
    described = ""
    if open_count:
        noun = tr("offene Entscheidung") if open_count == 1 else tr("offene Entscheidungen")
        described = f'<span id="offen-zahl" hidden>{open_count} {noun}</span>'
    tabs = "".join(_link(href, active, open_count, tab=True) for href in bar)
    others = "".join(_link(href, active, open_count) for href in rest if href not in bar)
    current = " has-current" if active is not None and active not in bar else ""
    more = (f'<details class="tab-more{current}"><summary>{_icon(MORE_ICON)}<span class="nav-label">{tr("Mehr")}</span>'
            f'</summary><div class="tab-menu">{others}{_language_switch()}</div></details>')
    return (described + f'<nav class="nav" aria-label="{tr("Hauptnavigation")}">' + "".join(groups)
            + _language_switch() + "</nav>",
            f'<nav class="tab-bar" aria-label="{tr("Schnellnavigation")}">{tabs}{more}</nav>')


def _language_switch(*, personal: bool = True) -> str:
    """7.5: the other language as a link; it keeps the page and works without JavaScript.

    10.7.0: a signed-in page (*personal*) also leads to the personal view.
    """
    other, name = (Locale.DE, "Deutsch") if current() == Locale.EN else (Locale.EN, "English")
    view = ""
    if personal:
        # 10.7.5: the way back to the complete view is part of every page of the reduced one.
        view = (f'<a href="/ansicht#bedienung">{tr("Vollständige Ansicht")}</a>' if VIEW.get()().simple
                else f'<a href="/ansicht">{tr("Ansicht")}</a>')
    return (f'<p class="nav-language">{view}<a href="/sprache?wert={other.value}" lang="{other.value}" '
            f'hreflang="{other.value}">{tr(name)}</a></p>')


def page_head(title: str, section: str, intro: str = "", *, count: str = "",
              back: tuple[str, str] | None = None) -> str:
    """6.2.2: the one page head – where (*section*), what (*title*), why (*intro*).

    *count* is trusted markup shown after the title; tool rows and filters follow the head.
    """
    link = f'<p class="page-back"><a href="{e(back[0])}">← {e(back[1])}</a></p>' if back else ""
    return (f'<div class="page-heading">{link}<p class="eyebrow">{e(section)}</p><h1>{e(title)}{count}</h1>'
            + (f'<p class="page-intro">{e(intro)}</p>' if intro else "") + "</div>")


def technical(summary: str, body: str, *, opened: bool = False) -> str:
    """10.7.5: details for experts: shown as they are in the complete view, folded in the reduced one.

    Only for what a decision does not depend on: consequences, target, version and warnings are never passed here.
    """
    if not body or not VIEW.get()().simple:
        return body
    return (f'<details class="disclosure technical"{" open" if opened else ""}><summary>{e(summary)}</summary>'
            f"{body}</details>")


def _scripts() -> str:
    urls = ASSET_URLS.get()
    return "\n".join(f'<script src="{urls.get(name, "/static/" + name)}" defer></script>' for name in PAGE_SCRIPTS)


def layout(title: str, content: str, *, active: str | None = None, signed_in: bool = True,
           refresh: int | None = None, fingerprint: str | None = None,
           state_url: str | None = None, before: str = "", after: str = "", wide: bool = False) -> str:
    """Page frame; *refresh* adds a no-JavaScript reload for pending commands.

    *before* and *after* are further sections at the start and end of ``main``; *wide* selects the
    second of the two page widths (6.2.2) for tables and side-by-side comparisons.

    9.9.6: a page of a signed-in request names the digest of its notices; a page without its own refresh
    signal asks ``/api/stand?seite=hinweise`` for them, so it also reloads when a notice appears or disappears.

    9.10.5: a signed-in page names its state revision (``data-revision``); a page whose *state_url* is one of
    ``LIVE_STATES`` (open decisions, mails, connections) is marked ``data-live`` and updated in place.
    """
    navigation = tab_bar = ""
    if signed_in:
        navigation, tab_bar = _navigation(active)
    else:
        navigation = _language_switch(personal=False)
    meta_refresh = f'<meta http-equiv="refresh" content="{refresh}">' if refresh else ""
    shown = page_notices() if signed_in else None
    if shown is not None and not fingerprint and not state_url:
        state_url = "/api/stand?seite=hinweise"
    data = f' data-ui-texts="{e(messages(current()))}"'
    data += f' data-fingerprint="{e(fingerprint)}"' if fingerprint else ""
    if state_url:
        # Pages with their own refresh signal (e.g. the status page).
        data += f' data-state-url="{e(state_url)}"'
    data += f' data-notices="{digest(shown)}"' if shown is not None else ""
    data += ' data-live="yes"' if signed_in and state_url in LIVE_STATES else ""
    revision = PAGE_REVISION.get() if signed_in else ""
    data += f' data-revision="{e(revision)}"' if revision else ""
    theme = VIEW.get()().theme if signed_in else "auto"
    window = HELP_WINDOW.get()
    widget = window() if signed_in and window is not None else ""
    banners = render_banners(shown or ())
    page = f"""<!doctype html>
<html lang="{current().value}"{"" if theme == "auto" else f' data-theme="{theme}"'}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="{"light dark" if theme == "auto" else theme}">
<meta name="theme-color" content="#047857">
{meta_refresh}<title>{e(title)} · Mailhelp</title>
<link rel="stylesheet" href="{ASSET_URLS.get().get("app.css", "/static/app.css")}">
<link rel="manifest" href="/manifest{"-en" if current() == Locale.EN else ""}.webmanifest">
<link rel="icon" href="/static/icon-192.png" type="image/png">
<link rel="apple-touch-icon" href="/static/icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Mailhelp">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
{_scripts()}
</head>
<body class="{"app-shell" if signed_in else "guest-shell"}"{data}>
<a class="skip-link" href="#inhalt">{tr("Zum Inhalt springen")}</a>
<header class="top">
<a class="brand" href="/"><img src="/static/icon-192.png" alt="" width="28" height="28">Mailhelp</a>
<span class="connection" id="verbindung" role="status" aria-live="polite" hidden></span>
{navigation}
</header>
<main id="inhalt"{' class="page-wide"' if wide else ""}>{banners}{before}
{content}
{after}</main>
{tab_bar}
{widget or (_help_button() if signed_in and HELP_BUTTON.get() else "")}
</body>
</html>
"""
    return customer_links(page) if signed_in and CUSTOMER_VIEW.get() else page


def notice(text: str, kind: str = "info") -> str:
    role = "alert" if kind == "error" else "status"
    # 7.5.4: result messages are stored in German and shown in the reader's language.
    return f'<p class="notice notice-{kind}" role="{role}">{e(stored(text))}</p>'


# Where pairing codes appear: the Telegram chat or, without Telegram (2.0), the PC console.
LOGIN_CHANNELS = {
    "telegram": {
        "sent": msg("Der Code wurde an deinen Telegram-Chat gesendet."),
        "label": msg("Code aus Telegram"),
        "intro": msg("Mailhelp sendet dir einen einmaligen Code in deinen Telegram-Chat."),
        "button": msg("Code per Telegram senden"),
        "again": msg("Neuen Code senden"),
    },
    "console": {
        "sent": msg(
            "Der Code steht im aufrufenden Terminal von <code>mailhelp --pair</code> "
            "(bei Docker: <code>docker compose exec mailhelp mailhelp --pair "
            "--config-directory /config</code>)."
        ),
        "label": msg("Code aus der Mailhelp-Konsole"),
        "intro": msg("Am lokalen Host mailhelp --pair starten und den Einmalcode hier eingeben."),
        "button": msg("Code in der Konsole anzeigen"),
        "again": msg("Neuen Code anzeigen"),
    },
}


def login_page(csrf: str, code_requested: bool, error: str | None = None,
               code: str = "", channel: str = "telegram", password_available: bool = False,
               customer_mode: bool = False) -> str:
    """Login; *code* pre-fills the field when the page was opened from the /web link."""
    message = notice(error, "error") if error else ""
    text = LOGIN_CHANNELS[channel]
    if code_requested or code:
        body = tr(
            (
                '<p>{p0} Er gilt 10 Minuten.</p>\n<form method="post" action="/anmelden" '
                'class="stack">\n<input type="hidden" name="csrf" value="{p1}">\n<label '
                'for="code">{p2}</label>\n<input id="code" name="code" inputmode="numeric" '
                'autocomplete="one-time-code" pattern="[0-9 ]{{4,5}}"\n maxlength="5" '
                'required autofocus value="{p3}">\n<label for="geraet">Gerätename <span '
                'class="hint">(optional)</span></label>\n<input id="geraet" name="geraet" '
                'maxlength="60" autocomplete="off" placeholder="z. B. iPhone">\n<button '
                'class="button primary" type="submit">Gerät koppeln</button>\n</form>\n<form '
                'method="post" action="/anmelden/code" class="secondary-form">\n<input '
                'type="hidden" name="csrf" value="{p4}">\n<button class="button link" '
                'type="submit">{p5}</button>\n</form>'
            ),
            p0=f"{text['sent']}",
            p1=f"{e(csrf)}",
            p2=f"{text['label']}",
            p3=f"{e(code)}",
            p4=f"{e(csrf)}",
            p5=f"{text['again']}",
        )
    else:
        body = tr(
            (
                '<p>Dieses Gerät ist noch nicht gekoppelt. {p0}</p>\n<form method="post" '
                'action="/anmelden/code" class="stack">\n<input type="hidden" name="csrf" '
                'value="{p1}">\n<button class="button primary" type="submit">{p2}</button>\n</form>'
            ),
            p0=f"{text['intro']}",
            p1=f"{e(csrf)}",
            p2=f"{text['button']}",
        )
    if customer_mode:
        body = ('<p><a href="/anmelden/einladung">' + tr("Mit Einladung anmelden") + '</a></p>' +
                ('<details><summary>' + tr("Betreiber- und Selbsthosting-Hilfe") + '</summary>' + body +
                 '</details>'))
    else:
        body += tr(
            "<details><summary>Code aus dem Terminal verwenden</summary><p>Am Host "
            "<code>mailhelp --pair</code> ausführen; bei Docker <code>docker compose "
            "exec mailhelp mailhelp --pair --config-directory /config</code>. Der Code "
            "funktioniert auch ohne Telegram.</p></details>"
        )
    if password_available:
        body += tr(
            (
                '<form method="post" action="/anmelden/passwort" class="stack"><input '
                'type="hidden" name="csrf" value="{p0}"><label '
                'for="password">Web-Passwort</label><input id="password" type="password" '
                'name="password" maxlength="1024" autocomplete="current-password" '
                'required><button type="submit">Anmelden</button></form>'
            ),
            p0=f"{e(csrf)}",
        )
    return layout(
        tr("Anmelden"),
        tr(
            '<section class="card narrow">\n<h1>Gerät koppeln</h1>\n{p0}{p1}\n</section>', p0=f"{message}", p1=f"{body}"
        ),
        signed_in=False,
    )


def _local(value: datetime, configured_timezone: str) -> str:
    return format_datetime_local(value, configured_timezone)


def devices_page(sessions: list[WebSession], current: WebSession, csrf: str,
                 configured_timezone: str, message: str | None = None) -> str:
    rows = []
    for session in sessions:
        own = session.id == current.id
        label = tr(' <span class="badge">dieses Gerät</span>') if own else ""
        # 5.4.1: forms that end this browser's session also erase its local help draft.
        ends = " data-ends-session" if own else ""
        rows.append(
            tr(
                (
                    '<li class="device">\n<div><strong>{p0}</strong>{p1}<br>\n<span '
                    'class="meta">Zuletzt aktiv: {p2} ·\ngültig bis {p3}</span></div>\n<form '
                    'method="post" action="/geraete/{p4}/abmelden"{p5}>\n<input type="hidden" '
                    'name="csrf" value="{p6}">\n<button class="button danger small" '
                    'type="submit">Abmelden</button>\n</form>\n</li>'
                ),
                p0=f"{e(session.device)}",
                p1=f"{label}",
                p2=f"{e(_local(session.last_used_at, configured_timezone))}",
                p3=f"{e(_local(session.expires_at, configured_timezone))}",
                p4=f"{e(session.id)}",
                p5=f"{ends}",
                p6=f"{e(csrf)}",
            )
        )
    content = page_head(msg("Geräte"), msg("Verwaltung"), msg("Browser, die mit Mailhelp gekoppelt sind.")) + tr(
        (
            '\n{p0}\n<ul class="devices">{p1}</ul>\n<form method="post" '
            'action="/geraete/alle-abmelden" class="stack" data-ends-session>\n<input '
            'type="hidden" name="csrf" value="{p2}">\n<button class="button danger" '
            'type="submit">Alle Geräte abmelden</button>\n</form>\n<p class="meta">Auch '
            "per Telegram: <code>/web_abmelden</code> meldet alle Geräte ab.</p>"
        ),
        p0=f"{(notice(message) if message else '')}",
        p1=f"{''.join(rows)}",
        p2=f"{e(csrf)}",
    )
    content += tr('<p><a href="/einstellungen/web-passwort">Web-Passwort festlegen oder ändern</a></p>')
    return layout(msg("Geräte"), content, active="/geraete")


def error_page(title: str, text: str, *, signed_in: bool = True) -> str:
    return layout(
        title,
        tr(
            (
                '<section class="card narrow">\n<h1>{p0}</h1>\n{p1}\n<p><a class="button" '
                'href="/">Zur Übersicht</a></p>\n</section>'
            ),
            p0=f"{e(title)}",
            p1=f"{notice(text, 'error')}",
        ),
        signed_in=signed_in,
    )


__all__ = ["CUSTOMER_NAVIGATION", "CUSTOMER_VIEW", "HELP_BUTTON", "NAVIGATION", "OPEN_DECISIONS", "STANDARD_ORDER",
           "TAB_BAR", "arranged", "customer_links", "devices_page", "e", "entry_name", "error_page", "filter_links",
           "layout", "login_page", "notice", "page_head", "phone_bar", "shown"]
