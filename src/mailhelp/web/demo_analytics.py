"""Public demo branding and explicitly enabled consent UI. No customer page uses this wrapper."""
import re
from contextvars import ContextVar

from ..domain.review_types import ResultStatus
from ..i18n import Locale, current
from ..review.commands import CommandKind
from ..review.inbox import CommandEntry
from .http import CONTENT_SECURITY_POLICY, Response

DEMO_ANALYTICS: ContextVar[bool] = ContextVar("demo_analytics", default=False)


def outcome_attributes(entry: CommandEntry) -> str:
    """Opaque local deduplication key only; no mail data, and no markers on customer pages."""
    if not DEMO_ANALYTICS.get() or entry.result is None:
        return ""
    event = ""
    if entry.command.kind in {CommandKind.CONFIRM, CommandKind.CONFIRM_DUPLICATE}:
        if entry.result.status == ResultStatus.WRITTEN:
            event = "demo_action_success"
    elif entry.command.kind == CommandKind.REJECT and entry.result.status == ResultStatus.DONE:
        event = "demo_action_reject"
    if not event:
        return ""
    return f' data-demo-event="{event}" data-demo-key="{entry.id}"'


def present_demo(response: Response, measurement_id: str) -> Response:
    if not response.content_type.startswith("text/html"):
        return response
    text = response.body.decode("utf-8")
    # Exact frame markup only: never rename user data or mail content.
    text = text.replace(" · Mailhelp</title>", " · inboxstride Demo</title>")
    text = text.replace('height="28">Mailhelp</a>', 'height="28">inboxstride Demo</a>')
    text = text.replace('content="Mailhelp"', 'content="inboxstride Demo"')
    en = current() == Locale.EN
    home = "https://inboxstride.de/en/" if en else "https://inboxstride.de/"
    label = "About inboxstride" if en else "Über inboxstride"
    footer = f'<footer class="card"><a href="{home}">{label}</a></footer>'
    if re.fullmatch(r"G-[A-Z0-9]{6,20}", measurement_id):
        footer += consent_panel(measurement_id, en)
        text = text.replace("</head>", '<script src="/static/demo-analytics.js" defer></script></head>')
        policy = response.headers.get("Content-Security-Policy", CONTENT_SECURITY_POLICY)
        policy = policy.replace("script-src 'self'", "script-src 'self' https://www.googletagmanager.com")
        policy = policy.replace("connect-src 'self'", "connect-src 'self' https://*.google-analytics.com")
        response.headers["Content-Security-Policy"] = policy
    response.body = text.replace("</body>", footer + "</body>").encode("utf-8")
    return response


def consent_panel(measurement_id: str, en: bool) -> str:
    labels = (
        ("Analytics settings", "Your choice for demo analytics", "Necessary only", "Allow analytics", "Close",
         "With your permission, Google Analytics measures use of this demo. Google receives device and usage "
         "data; processing in the US is possible. No email content or text you enter is sent. "
         "The demo works without analytics. You can withdraw your choice here at any time.",
         "Privacy policy", "https://inboxstride.de/en/privacy/") if en else
        ("Statistik-Einstellungen", "Deine Wahl für Demo-Statistik", "Nur notwendige", "Statistik erlauben",
         "Schließen", "Mit deiner Zustimmung misst Google Analytics die Nutzung dieser Demo. Google erhält "
         "Geräte- und Nutzungsdaten; eine Verarbeitung in den USA ist möglich. Mailinhalte und deine Texteingaben "
         "werden nicht übermittelt. Die Demo funktioniert ohne Statistik. Du kannst deine Wahl hier jederzeit "
         "widerrufen.", "Datenschutzerklärung", "https://inboxstride.de/datenschutz/")
    )
    settings, title, reject, accept, close, description, privacy, url = labels
    return (f'<section data-demo-analytics="{measurement_id}">'
            f'<button type="button" data-demo-settings hidden>{settings}</button>'
            f'<dialog data-demo-consent aria-labelledby="demo-consent-title">'
            f'<h2 id="demo-consent-title">{title}</h2><p>{description}</p><p><a href="{url}">{privacy}</a></p>'
            f'<div class="actions"><button type="button" data-demo-reject>{reject}</button>'
            f'<button type="button" data-demo-accept>{accept}</button>'
            f'<button type="button" data-demo-close>{close}</button></div></dialog></section>')
