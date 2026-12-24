"""9.10.0 (Planung 9.10, AP 14): one connection status in four states, the same on every page.

Regression: until 9.9.10 the status page, "Eigene Verbindungen" and the setup checks each named the state
of a connection in their own words and from their own source. A Google sign-in refused after the start
was "Anmeldung fehlgeschlagen" in the notice, "noch nicht geprüft" on the status page and "erreichbar"
after an older successful check; none of them had a colour, a symbol or a state a screen reader could
compare. Synthetic connections only; no provider is called.
"""
from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from mailhelp.runtime.diagnostics import DiagnosticResult
from mailhelp.support.access_problems import AccessProblem
from mailhelp.support.connection_health import ConnectionHealthRecorder, ConnectionProblem
from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
from mailhelp.web.connection_state import (
    LEVELS,
    ConnectionState,
    ConnectionStates,
    badge,
    checks_of,
    from_check,
    from_observed,
    worst,
)

T0 = datetime(2026, 12, 18, 9, 0, tzinfo=UTC)
CSS = Path(__file__).parents[2] / "src" / "mailhelp" / "web" / "static" / "app.css"


def problem(key, service, number, code="refresh_denied", at=T0):
    return ConnectionProblem(key=key, service=service, number=number, code=code, first_seen=at, last_seen=at,
                             sequence=1)


def ready(at, **extra):
    return {"status": "ready", "checked_at": at.isoformat(), **extra}


def test_every_state_has_its_own_colour_symbol_and_text():
    shown = {level: badge(ConnectionState(level)) for level in LEVELS}
    symbols = {re.search(r'aria-hidden="true">([^<]+)<', html).group(1) for html in shown.values()}
    texts = {re.sub(r"<[^>]+>", "", html).strip()[1:].strip() for html in shown.values()}
    tones = {re.search(r'class="badge conn-state (\w+)"', html).group(1) for html in shown.values()}
    assert len(symbols) == len(texts) == len(tones) == 4
    assert texts == {"Funktionsfähig", "Eingeschränkt", "Handlung nötig", "Ungeprüft"}
    for level, html in shown.items():
        # The symbol is decoration; the text that a screen reader reads names the state on its own.
        assert f'data-level="{level}"' in html and 'aria-hidden="true"' in html
    detail = badge(ConnectionState("action", "<Anmeldung> & mehr"))
    assert '<span class="meta">&lt;Anmeldung&gt; &amp; mehr</span>' in detail


def _luminance(colour):
    channels = [int(colour[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast(first, second):
    high, low = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_every_state_is_readable_in_the_light_and_the_dark_view(scheme):
    css = CSS.read_text(encoding="utf-8")
    dark = css.index("@media (prefers-color-scheme: dark)")
    block = css[:dark] if scheme == "light" else css[dark:css.index("\n}\n", dark)]
    tokens = dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9a-f]{6});", block))
    pairs = {"ok": ("ok", "ok-soft"), "warn": ("warn", "warn-soft"), "danger": ("danger", "danger-soft"),
             "neutral": ("muted", "surface-2")}
    for tone, (text, surface) in pairs.items():
        assert re.search(rf"\.badge\.{tone}\s*\{{[^}}]*var\(--{surface}\)[^}}]*var\(--{text}\)", css), tone
        assert _contrast(tokens[text], tokens[surface]) >= 4.5, (scheme, tone)


@pytest.mark.parametrize(("result", "level"), [
    (DiagnosticResult(status="ready", checked_at=T0), "ok"),
    (DiagnosticResult(status="limited", checked_at=T0), "limited"),
    (DiagnosticResult(status="failed", code="auth", checked_at=T0), "action"),
    (DiagnosticResult(status="failed", code="permission", checked_at=T0), "action"),
    (DiagnosticResult(status="failed", code="unauthorized", checked_at=T0), "action"),
    (DiagnosticResult(status="failed", code="configuration", checked_at=T0), "action"),
    (DiagnosticResult(status="failed", code="timeout", checked_at=T0), "limited"),
    (DiagnosticResult(status="failed", code="network", checked_at=T0), "limited"),
    (DiagnosticResult(status="running"), "unchecked"),
    (DiagnosticResult(status="disabled"), "unchecked"),
    (DiagnosticResult(), "unchecked"),
])
def test_a_check_result_maps_to_one_state_and_a_timeout_demands_no_sign_in(result, level):
    state = from_check(result)
    assert state.level == level and (bool(state.detail) or level == "ok")
    assert (state.at is None) == (level == "unchecked")


def test_an_observed_contact_maps_to_one_state():
    assert from_observed(ready(T0)) == ConnectionState("ok", "", T0)
    assert from_observed(ready(T0, rights="unchecked")).detail == "Schreibrecht ungeprüft"
    assert from_observed({"status": "failed", "checked_at": T0.isoformat(), "cause": "read_only"}).level == "action"
    assert from_observed({"status": "failed", "checked_at": T0.isoformat(), "cause": "network"}).level == "limited"
    assert from_observed({"status": "failed", "checked_at": T0.isoformat()}).level == "limited"
    assert from_observed({}) == ConnectionState("unchecked", "noch nicht geprüft", None)


def test_the_checks_that_cover_a_connection():
    assert checks_of("imap:2") == ("imap:2", "imap")
    assert checks_of("google_calendar:1") == ("calendar:1", "calendar")
    assert checks_of("outlook_calendar:2") == ("calendar:2",)
    assert checks_of("todoist:1") == ("tasks:1", "todoist")
    assert checks_of("google_tasks:1") == ("tasks:1",)
    assert checks_of("microsoft_todo:2") == ("tasks:2",)
    assert checks_of("iserv:1") == () and checks_of("telegram") == ()


def test_an_open_sign_in_problem_outranks_an_older_and_a_newer_success():
    later = T0 + timedelta(hours=1)
    states = ConnectionStates(observed={"google_calendar:1": ready(later)},
                              problems=(problem("google_oauth", "google_oauth", None),),
                              checks={"calendar": DiagnosticResult(status="ready", checked_at=later)})
    assert states.account("google_calendar:1") == ConnectionState("action", "Anmeldung fehlgeschlagen.", T0)
    assert states.account("google_tasks:2").level == "action"  # the same sign-in serves every profile
    assert states.account("todoist:1").level == "unchecked"


def test_a_problem_names_only_its_own_profile_and_mailbox():
    states = ConnectionStates(problems=(
        problem("google_oauth:profile-2", "google_oauth", 2),
        problem("todoist", "todoist", 3, "login_rejected"),
        problem("google_oauth:mailbox-1", "google_oauth", 1, "permission_denied"),
        problem("imap:" + "a" * 24, "imap", 2, "login_rejected"),
        problem("iserv:1", "iserv", 1, "login_rejected")))
    assert states.account("google_calendar:2").level == "action"
    assert states.account("google_calendar:1").level == "unchecked"  # the mailbox sign-in is not profile 1
    assert states.account("todoist:3").detail == "Anmeldung abgelehnt."
    assert states.account("todoist:1").level == "unchecked"
    assert states.account("imap:1").detail == "Zugriff verweigert – eine nötige Berechtigung fehlt."
    assert states.account("imap:2").detail == "Anmeldung abgelehnt."
    assert states.account("imap:3").level == "unchecked"
    assert states.account("iserv:1").level == "action" and states.account("iserv:2").level == "unchecked"


def test_a_finding_of_the_access_check_and_a_failed_folder():
    states = ConnectionStates(observed={"imap:1": ready(T0)}, failed_mailboxes=frozenset({"imap:1", "imap:2"}),
                              access=(AccessProblem("google_calendar", 2, "target_missing", T0),))
    assert states.account("google_calendar:2") == ConnectionState("action", "Ziel nicht gefunden – Auswahl prüfen", T0)
    assert states.account("google_calendar:1").level == "unchecked"
    assert states.account("imap:1") == ConnectionState("limited", "Ein Ordner war beim letzten Abruf nicht lesbar.", T0)
    assert states.account("imap:2").level == "limited"


def test_the_newest_of_contact_and_check_decides():
    later = T0 + timedelta(minutes=5)
    failed = DiagnosticResult(status="failed", code="auth", checked_at=later)
    newer_check = ConnectionStates(observed={"imap:1": ready(T0)}, checks={"imap": failed})
    assert newer_check.account("imap:1").level == "action"
    newer_contact = ConnectionStates(observed={"imap:1": ready(later + timedelta(seconds=1))}, checks={"imap": failed})
    assert newer_contact.account("imap:1").level == "ok"
    running = ConnectionStates(checks={"imap": DiagnosticResult(status="running")})
    assert running.account("imap:1") == ConnectionState("unchecked", "wird geprüft", None)


def test_one_line_for_all_mailboxes_shows_the_worst_and_an_uncovered_check_its_own_result():
    states = ConnectionStates(observed={"imap:1": ready(T0)}, failed_mailboxes=frozenset({"imap:2"}),
                              keys=("imap:1", "imap:2", "telegram"),
                              checks={"telegram": DiagnosticResult(status="ready", checked_at=T0)})
    assert states.check("imap").level == "limited"
    assert states.check("telegram").level == "ok"
    assert states.check("llm").level == "unchecked"
    assert worst([ConnectionState("ok"), ConnectionState("unchecked")]).level == "unchecked"


def _level(page, label):
    """The state shown right after *label*; the first badge that follows it."""
    start = page.index(label)
    return re.search(r'data-level="(\w+)"', page[start:]).group(1)


def test_acceptance_the_same_connection_shows_the_same_state_on_every_page(profiled):
    web = profiled.web
    metrics = MetricsRecorder(profiled.tmp_path / "metrics.jsonl", MetricsSettings(enabled=False))
    web.site.archive.metrics = metrics
    metrics.observe("messages_discovered", {"service": "imap", "mailbox": 1, "folder": "INBOX"})
    metrics.observe("messages_discovered", {"service": "imap", "mailbox": 2, "folder": "INBOX"})
    ConnectionHealthRecorder(web.site.views.store).observe("token_refresh_denied", {"service": "google_oauth"})
    diagnostics = profiled.runtime.diagnostics
    state = diagnostics.state()
    fingerprint = profiled.runtime.setup.fingerprint()
    now = datetime.now(UTC)
    state.results["calendar"] = DiagnosticResult(status="ready", checked_at=now, config_revision=fingerprint)
    state.results["todoist"] = DiagnosticResult(status="failed", code="timeout", checked_at=now,
                                                config_revision=fingerprint)
    diagnostics._save(state)
    status = web.browser.request("GET", "/status").body.decode()
    own = web.browser.request("GET", "/einstellungen/postfaecher").body.decode()
    own = own[own.index("Eigene Verbindungen</h2>"):]
    setup = web.browser.request("GET", "/diagnose").body.decode()
    expected = {"calendar": "action", "todoist": "limited", "imap": "ok"}
    assert _level(status, "Kalender · Standard (1)") == _level(own, "Kalender (Zielprofil 1)") == _level(
        setup, "<h2>calendar</h2>") == expected["calendar"]
    assert _level(status, "Aufgaben · Standard (1)") == _level(own, "Aufgaben (Zielprofil 1)") == _level(
        setup, "<h2>todoist</h2>") == expected["todoist"]
    assert _level(status, "IMAP 1 · Privat") == _level(status, "IMAP 2 · Arbeit") == _level(
        own, "Postfächer") == _level(setup, "<h2>imap</h2>") == expected["imap"]
    assert "Anmeldung fehlgeschlagen." in own and web.writer.created == 0
