"""9.8.9: every problem that needs attention is a notice at the top of every signed-in page.

Regression: the production instance logged ``access_check_failed`` with ``cause: target_pending`` for
Google Calendar from 10.12.2026 on (signed in, no calendar chosen). No page except the status page said
so, because the page-wide notices only knew a pending restart and the sign-in warnings only refused
sign-ins. Synthetic data and simulated services only.
"""
from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from threading import Event

import pytest

from mailhelp.app.application import Application
from mailhelp.domain.mail import MailState
from mailhelp.domain.processing import ProcessingError
from mailhelp.external.pending_target import PendingTarget
from mailhelp.i18n import Locale, use_locale
from mailhelp.support.access_problems import AccessProblem
from mailhelp.support.connection_health import STATE, ConnectionHealth, ConnectionProblem
from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
from mailhelp.web.banners import render_banners
from mailhelp.web.problem_banners import ProblemFacts, digest, problem_banners
from tests.fakes.customer_mode import signed_in
from tests.fakes.shared_application import Orch
from tests.fakes.shared_application import settings as app_settings
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.fakes.shared_web_v12 import configure
from tests.scenarios.web_scenario import mail_id

PAGES = ("/", "/mails", "/verlauf", "/status", "/einstellungen", "/themen", "/verbrauch")
WHEN = datetime(2026, 12, 15, 6, 12, tzinfo=UTC)
PENDING = {"service": "google_calendar", "error": "TargetPending: Angemeldet – Ziel auswählen",
           "cause": "target_pending", "profile": 1}


class Service:
    """A simulated service whose read-only check succeeds."""

    def __init__(self, service: str = ""):
        self.service = service

    def check_access(self) -> None:
        pass


class MetricsLogger:
    """Forwards events to the metrics like JsonlLogger.event."""

    def __init__(self, metrics: MetricsRecorder):
        self.metrics, self.events = metrics, []

    def event(self, level, module, event, **context):
        self.events.append((level, module, event))
        self.metrics.observe(event, {"service": module, **context})


def application(tmp_path, calendar):
    logger = MetricsLogger(MetricsRecorder(tmp_path / "access.jsonl", MetricsSettings(), "standard"))
    return Application(app_settings(tmp_path), object(), logger, object(), Service(), object(), Service(),
                       Service("todoist"), calendar, Orch(), Event())


def page(web, path="/"):
    return web.browser.request("GET", path).body.decode()


def fingerprint(web):
    return json.loads(web.browser.request("GET", "/api/stand?seite=verbindungen", accept="application/json").body)[
        "fingerprint"]


def html(*, operator=True, timezone="Europe/Berlin", **facts):
    return render_banners(problem_banners(ProblemFacts(**facts), timezone, operator=operator))


def access(service, cause, number=1):
    return AccessProblem(service, number, cause, WHEN)


def connection(key, service, code="login_rejected", number=None):
    return ConnectionProblem(key=key, service=service, number=number, code=code, first_seen=WHEN, last_seen=WHEN,
                             sequence=1)


def fail(web, number):
    state = web.store.load_model("mail-" + mail_id(number), MailState)
    state.error = ProcessingError(code="llm_schema_validation_exhausted", stage="action_router", occurred_at=WHEN,
                                  retryable=True)
    web.store.save("mail-" + mail_id(number), state.model_dump(mode="json"))


def test_regression_a_calendar_without_chosen_target_is_shown_on_every_page(web, tmp_path):
    """The real access check with the real placeholder writer, as on the production server."""
    configure(web, tmp_path)
    app = application(tmp_path, calendar=PendingTarget("calendar", "google", 1, "google"))
    web.site.archive.metrics = app.logger.metrics
    before = fingerprint(web)
    app.confirm_access()
    assert ("WARNING", "google_calendar", "access_check_failed") in app.logger.events
    for path in PAGES:
        text = page(web, path)
        assert 'data-banner="access:google_calendar:1:target_pending"' in text, path
        assert "<strong>Google Kalender: Angemeldet, aber noch kein Ziel gewählt.</strong>" in text
        assert "Kalenderabgleich und Kalenderänderungen sind derzeit nicht möglich." in text
        assert 'href="/google/kalender/wechseln?profile=1">Ziel auswählen</a>' in text
        assert text.index('data-banner="access:') < text.index("</main>")
    assert fingerprint(web) != before  # open pages reload when the notice appears
    # Choosing the calendar installs a new writer; its proof removes the notice at once.
    app.logger.event("INFO", "google_calendar", "binding_activated", profile=1, binding_generation="g2")
    assert "data-banner=" not in page(web) and fingerprint(web) == before
    assert app.logger.metrics.access_problems() == ()


def test_the_customer_sees_their_target_but_not_the_operators_records(web, tmp_path):
    configure(web, tmp_path)
    metrics = web.site.archive.metrics
    metrics.observe("access_check_failed", PENDING)
    metrics.observe("access_check_failed", {"service": "llm", "cause": "login_rejected", "profile": 1})
    (web.commands.incoming.directory / "quarantine").mkdir(parents=True, exist_ok=True)
    (web.commands.incoming.directory / "quarantine" / "incoming-1.invalid").write_text("x", encoding="utf-8")
    operator = page(web)
    assert 'data-banner="quarantined"' in operator and 'href="/einstellungen/zugangsdaten"' in operator
    web.auth.enter_customer_mode("kunde-a")
    web.browser = signed_in(web)
    customer = page(web)
    assert 'data-banner="access:google_calendar:1:target_pending"' in customer
    assert 'href="/google/kalender/wechseln?profile=1">Ziel auswählen</a>' in customer
    assert "<strong>KI-Zugang: Anmeldung abgelehnt.</strong>" in customer
    assert 'href="/einstellungen/zugangsdaten"' not in customer  # the frame drops operator links
    assert 'data-banner="quarantined"' not in customer


def test_notices_need_the_web_sign_in(web, tmp_path):
    configure(web, tmp_path)
    web.site.archive.metrics.observe("access_check_failed", PENDING)
    from tests.fakes.shared_web_auth import Browser
    stranger = Browser(web.app)
    response = stranger.request("GET", "/")
    assert response.status == 303 and b"Google Kalender" not in response.body
    assert b"data-banner" not in stranger.request("GET", "/anmelden").body


def test_failed_mails_are_counted_from_the_overview_and_link_to_the_failure_list(web):
    assert "failed-mails" not in page(web)
    fail(web, 7)
    fail(web, 6)
    web.site.refresh_overview()
    assert web.site.overview().failed == 2
    for path in ("/", "/verlauf", "/einstellungen"):
        text = page(web, path)
        assert 'data-banner="failed-mails:2"' in text and "<strong>2 Mails mit Fehler.</strong>" in text
        assert 'href="/mails?state=failed&amp;gruppe=' in text and ">Fehler ansehen</a>" in text  # 9.10.2: one group
        assert 'href="/mails/fehler/alle?aktion=retry">Alle erneut versuchen</a>' in text
    state = web.store.load_model("mail-" + mail_id(6), MailState)
    state.processing_filed = True  # "Ignorieren" in the failure list files the mail
    web.store.save("mail-" + mail_id(6), state.model_dump(mode="json"))
    web.site.refresh_overview()  # the main thread publishes the new read model
    assert "<strong>1 Mail mit Fehler.</strong>" in page(web)


def test_the_sign_in_warning_is_a_notice_everywhere_and_left_the_lists(web):
    problem = connection("google_oauth", "google_oauth", "refresh_denied")
    web.store.save(STATE, ConnectionHealth(sequence=1, problems={"google_oauth": problem}).model_dump(mode="json"))
    for path in ("/", "/mails", "/verlauf", "/einstellungen"):
        text = page(web, path)
        assert "<strong>Google-Anmeldung: Anmeldung fehlgeschlagen.</strong>" in text, path
        assert "Zuletzt fehlgeschlagen: 15.12.2026, 07:12 Uhr." in text  # in the configured zone
        assert "connection-warnings" not in text  # 7.9.2's own area is gone; one notice is enough


def test_each_access_cause_names_its_effect_and_repair():
    text = html(access=(access("google_calendar", "target_missing", 2), access("todoist", "api_disabled"),
                        access("google_tasks", "auth_reconnect"), access("outlook_calendar", "permission"),
                        access("telegram", "login_rejected"), access("iserv", "login_rejected", 3),
                        access("unavailable", "target_pending")))
    assert ("<strong>Google Kalender (Zielprofil 2): Das gewählte Ziel wurde nicht gefunden.</strong> "
            "Kalenderabgleich") in text
    assert 'href="/google/kalender/wechseln?profile=2">Ziel auswählen</a>' in text
    assert 'href="/einstellungen/zielprofile">Ziel auswählen</a>' in html(access=(access("todoist", "target_missing"),))
    assert "<strong>Todoist: Die Schnittstelle ist im Projekt des Anbieters nicht aktiviert.</strong> " \
           "Abgleich und Anlage von Aufgaben" in text
    assert "<strong>Google Tasks: Die Freigabe ist nicht mehr gültig.</strong>" in text
    assert "<strong>Outlook-Kalender: Zugriff verweigert – eine nötige Berechtigung fehlt.</strong>" in text
    assert "<strong>Telegram: Anmeldung abgelehnt.</strong> Nachrichten und Freigaben über Telegram" in text
    assert "<strong>IServ-Konto 3: Anmeldung abgelehnt.</strong> Neue Elternbriefe" in text
    assert 'href="/einstellungen/verbindungen#iserv-3">Verbindung prüfen</a>' in text
    assert "Zuletzt geprüft: 15.12.2026, 07:12 Uhr." in text
    assert "unavailable" not in text and text.count("system-banner") == 6
    hosted = html(hosted=True, access=(access("google_calendar", "auth_reconnect", 2),
                                       access("google_calendar", "target_pending"),
                                       access("todoist", "login_rejected")))
    assert 'href="/google/verbinden?profile=2">Google erneut verbinden</a>' in hosted
    assert 'href="/google/kalender/wechseln?profile=1">Ziel auswählen</a>' in hosted
    assert 'href="/einstellungen/verbindungen#todoist-1">Verbindung prüfen</a>' in hosted
    with use_locale(Locale.EN):
        english = html(access=(access("google_calendar", "target_pending"), access("llm", "login_rejected")))
    assert "<strong>Google Calendar: Signed in, but no target chosen yet.</strong>" in english
    assert "<strong>AI access: Sign-in refused.</strong>" in english and ">Check credentials</a>" in english


def test_a_connection_already_named_by_the_sign_in_status_gets_one_notice():
    text = html(connections=(connection("todoist", "todoist", number=1),),
                access=(access("todoist", "login_rejected"), access("todoist", "login_rejected", 2)))
    assert 'data-banner="connection:todoist:login_rejected"' in text
    assert 'data-banner="access:todoist:1:login_rejected"' not in text
    assert 'data-banner="access:todoist:2:login_rejected"' in text


def test_unreadable_folders_name_their_effect_and_skip_refused_mailboxes():
    errors = ({"account_id": "a" * 24, "required": True}, {"account_id": "b" * 24, "required": False})
    operator = html(imap_errors=errors)
    assert "<strong>Mailabruf: 2 Ordner nicht lesbar.</strong> Neue Mails dieser Ordner" in operator
    assert 'href="/status#imap-fehler">Details anzeigen</a>' in operator
    optional = html(imap_errors=errors[1:], operator=False)
    assert "Nur zusätzlich abgerufene Ordner sind betroffen." in optional
    assert 'href="/einstellungen/verbindungen#postfaecher">Postfächer prüfen</a>' in optional
    refused = html(imap_errors=errors[:1], connections=(connection("imap:" + "a" * 24, "imap", number=1),))
    assert "Mailabruf" not in refused and "<strong>Postfach 1: Anmeldung abgelehnt.</strong>" in refused
    with use_locale(Locale.EN):
        assert "Mail retrieval: 2 folder(s) unreadable." in html(imap_errors=errors)


def test_operator_records_come_first_and_stay_with_the_operator():
    facts = {"damaged": 3, "quarantined": 1, "push_warnings": ("Web-Push: Schlüssel geändert.",),
             "failed_mails": 1, "restart_pending": True}
    banners = problem_banners(ProblemFacts(**facts), "UTC", operator=True)
    assert [banner.id for banner in banners] == ["damaged", "quarantined", "failed-mails:1", "push:0", "restart"]
    assert banners[0].severity == "error" and banners[0].title == "3 beschädigte Datensätze."
    assert render_banners(banners[:1]).count('role="alert"') == 1
    customer = problem_banners(ProblemFacts(**facts), "UTC", operator=False)
    assert [banner.id for banner in customer] == ["failed-mails:1", "restart"]
    assert problem_banners(ProblemFacts(), "UTC", operator=True) == ()


def test_the_digest_follows_kinds_not_check_times():
    first = problem_banners(ProblemFacts(access=(access("todoist", "login_rejected"),)), "UTC", operator=True)
    later = AccessProblem("todoist", 1, "login_rejected", WHEN + timedelta(minutes=15))
    again = problem_banners(ProblemFacts(access=(later,)), "UTC", operator=True)
    other = problem_banners(ProblemFacts(access=(access("todoist", "api_disabled"),)), "UTC", operator=True)
    assert digest(first) == digest(again) != digest(other) and digest(()) != digest(first)


@pytest.mark.parametrize("path", ["/api/stand", "/api/stand?seite=verbindungen"])
def test_json_answers_never_render_notices(web, tmp_path, path, monkeypatch):
    configure(web, tmp_path)
    rendered = []
    monkeypatch.setattr("mailhelp.web.pages.render_banners", lambda banners: rendered.append(banners) or "")
    web.browser.request("GET", path, accept="application/json")
    assert rendered == []
    page(web)
    assert len(rendered) == 1
