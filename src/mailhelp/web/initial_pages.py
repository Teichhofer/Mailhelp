"""Five-step initial setup, with empty secret inputs on every render."""

from __future__ import annotations

from typing import Any

from ..config.target_settings import NO_TASKS
from ..external.hosted_oauth import is_disconnected
from ..i18n import msg, tr
from ..runtime.initial_setup import CHECKED_STEPS, FIELDS, HIDDEN_FIELDS, SECRET_FIELDS, InitialDraft
from ..runtime.setup_messages import CATALOGUE, CheckResult
from .forms import field, post_form, select
from .pages import e, layout
from .provider_fields import provider_fields

_INITIAL_PAGE_TEXT_1 = msg(
    "<p>Die Verbindungen werden erneut lesend geprüft. Danach wird die Konfiguration "
    "aktiviert und der Normalbetrieb im selben Prozess gestartet. Anschließend steht der "
    'Web-Lernmodus bereit.</p><label><input type="checkbox" name="confirm" value="yes" '
    "required> Konfiguration speichern und Normalbetrieb starten</label>"
)

_INITIAL_PAGE_TEXT_2 = msg(
    '<button type="submit" class="button" formaction="/einrichtung/pruefen" data-check formnovalidate>Prüfen</button>'
)

_INITIAL_PAGE_TEXT_3 = msg(
    '<button type="submit" class="button" formaction="/einrichtung/pruefen" data-check '
    "formnovalidate>Alles prüfen</button>"
)

_INITIAL_PAGE_TEXT_4 = msg(
    '<p><a href="/hilfe/google-playground">Google: Anleitung zum OAuth 2.0 '
    "Playground</a></p><p>Zuerst Clientdaten speichern; dann bei Bedarf direkt "
    'verbinden:</p><p><a href="/auth/google/start">Google verbinden</a> · <a '
    'href="/auth/microsoft">Microsoft verbinden</a> · <a '
    'href="/auth/google/kalender">Google-Kalender auswählen</a> · <a '
    'href="/auth/google/aufgabenlisten">Google-Tasks-Liste auswählen</a></p>'
)

_OPERATOR_LLM = msg(
    "<p>Den KI-Zugang dieser Kundeninstanz stellt der Betreiber am Host bereit. Hier lässt er sich nur "
    "prüfen; Schlüssel, Anbieter und Modelle werden nicht im Browser eingegeben.</p>"
)

_INITIAL_PAGE_TEXT_5 = msg(
    '<label>Web-Passwort (mindestens 12 Zeichen)<input type="password" name="password" '
    'minlength="12" maxlength="1024" autocomplete="new-password"></label>'
)

TITLES = (
    msg("Web-Zugang und Zeitzone"),
    msg("Postfach"),
    msg("KI-Anbieter"),
    msg("Kalender und Aufgaben"),
    msg("Abschluss"),
)
LABELS = {
    "timezone": msg("Zeitzone"),
    "imap.host": msg("IMAP-Server"),
    "imap.port": msg("Port"),
    "imap.connection_mode": msg("Verschlüsselung"),
    "imap.primary_folder": msg("Posteingang"),
    "imap.drafts_folder": msg("Entwurfsordner"),
    "llm.provider": msg("KI-Anbieter"),
    "llm.ollama_address": msg("Ollama-Adresse (HOST:PORT)"),
    "targets.calendar_provider": msg("Kalenderdienst"),
    "targets.task_provider": msg("Aufgabendienst"),
    "targets.google_calendar": msg("Google-Kalender-ID"),
    "targets.todoist_project": msg("Todoist-Projekt-ID"),
    "targets.caldav_calendar_url": msg("CalDAV-Kalenderadresse"),
    "targets.caldav_task_url": msg("CalDAV-Aufgabenadresse"),
    "targets.outlook_calendar": msg("Outlook-Kalender-ID"),
    "targets.microsoft_todo_list": msg("Microsoft-To-Do-Liste"),
    "targets.microsoft_tenant": msg("Microsoft-Mandant"),
    "targets.google_tasks_list": msg("Google-Tasks-Liste"),
    "web.google_redirect_uri": msg("Google-Rückleitungsadresse (Webanwendungs-Client)"),
    # 6.1: names in the links of the check result.
    "password": msg("Web-Passwort"),
    "model": msg("Ollama-Modell"),
}
CHOICES = {
    "imap.connection_mode": ("ssl", 'starttls', 'plain'),
    "llm.provider": ("openrouter", 'ollama'),
    "targets.calendar_provider": ("google", 'caldav', 'outlook'),
    "targets.task_provider": (
        "todoist",
        'microsoft_todo',
        'caldav',
        'apple_reminders',
        'google_tasks',
        NO_TASKS,
    ),
}
# 9.10.4: a choice whose value says nothing on its own.
CHOICE_LABELS = {NO_TASKS: msg("Kein Aufgabendienst")}
# 9.10.4 (AP 20): the state of each visible step in the progress list; steps of another role are not listed.
STATUS = {"done": msg("erledigt"), "unchecked": msg("gespeichert, noch nicht geprüft"), "open": msg("offen")}
_NO_TASKS_NOTE = msg("Aufgaben übersprungen: kein Aufgabendienst")


def _found(check: CheckResult | None) -> dict[str, Any] | None:
    """The choices of a fresh check in the shape of the stored probe result."""
    if check is None or not check.choices:
        return None
    choices = check.choices
    return {"folders": choices.get("folders", []), "inbox": (choices.get("inbox") or [""])[0],
            "drafts": (choices.get("drafts") or [""])[0], "models": choices.get("models", [])}


ALL_STEPS = (1, 2, 3, 4, 5)


def check_box(results: list[CheckResult], steps: tuple[int, ...] = ALL_STEPS) -> str:
    """6.1: the result above the form – what is wrong, which field and what to do; only catalogue texts.

    9.3: with *steps* of a customer instance the operator's AI access has no step of its own.
    """
    if not results:
        return ""
    failed = any(not result.ok for result in results)
    warned = any(result.warnings for result in results)
    kind = "error" if failed else "warn" if warned else "ok"
    title = (
        msg("Prüfung fehlgeschlagen")
        if failed
        else msg("Geprüft – mit Hinweisen")
        if warned
        else msg("Geprüft – alles in Ordnung")
    )
    role = "alert" if failed else "status"
    body = (f'<section class="notice notice-{kind} check-result" id="pruefergebnis" role="{role}" tabindex="-1" '
            f'aria-labelledby="pruefergebnis-titel"><h2 id="pruefergebnis-titel">{title}</h2>')
    for result in results:
        if len(results) > 1 and result.step not in steps:
            mark = "✓" if result.ok else "✗"
            body += tr("<h3>{mark} KI-Zugang des Betreibers</h3>", mark=mark)
        elif len(results) > 1:
            mark = "✓" if result.ok else "✗"
            body += tr(
                ('<h3>{p0} Schritt {p1}: {p2} <a href="/einrichtung/schritt/{p3}">Zu Schritt {p4}</a></h3>'),
                p0=mark,
                p1=steps.index(result.step) + 1,
                p2=e(TITLES[result.step - 1]),
                p3=result.step,
                p4=steps.index(result.step) + 1,
            )
        for item in result.findings:
            message = CATALOGUE[item.code]
            label = tr(LABELS.get(item.field or "", item.field or ""))
            target = (
                tr(' <a href="#feld-{p0}">Feld „{p1}“</a>', p0=f"{_slug(item.field)}", p1=f"{e(label)}")
                if item.field and item.severity != "ok"
                else ""
            )
            detail = f' <span class="meta">({e(item.detail)})</span>' if item.detail else ""
            body += (f'<div class="check-finding {item.severity}" id="meldung-{_slug(item.field or item.code)}">'
                     f'<p><strong>{e(tr(message.cause))}</strong>{detail}{target}</p>')
            if message.steps and item.severity != "ok":
                body += "<ul>" + "".join(f"<li>{e(tr(step))}</li>" for step in message.steps) + "</ul>"
            body += "</div>"
        if result.facts:
            body += "<dl class=\"check-facts\">" + "".join(
                f"<dt>{e(key)}</dt><dd>{e(value)}</dd>" for key, value in result.facts.items()) + "</dl>"
    return body + "</section>"


def _identify(controls: str, step: int, results: list[CheckResult]) -> str:
    """Give every field an id for the links of the result box; a field with a problem says so (ARIA)."""
    wrong = {item.field for result in results for item in result.findings
             if item.field and item.severity == "error"}
    names = [*FIELDS.get(step, ()), *SECRET_FIELDS.get(step, ()), "password", "model"]
    for name in names:
        marker = f'name="{name}"'
        if marker not in controls:
            continue
        extra = tr(' id="feld-{p0}"', p0=f"{_slug(name)}")
        if name in wrong:
            extra += f' aria-invalid="true" aria-describedby="meldung-{_slug(name)}"'
        controls = controls.replace(marker, marker + extra, 1)
    return controls


def _slug(name: str) -> str:
    return "".join(char if char.isalnum() else "-" for char in name.lower())


def hosted_google_box(targets: dict[str, object], profile: int = 1) -> str:
    """8.0: the Google connection of a hosted instance; no client data, only connect or reconnect."""
    link = f"/google/verbinden?profile={profile}"
    connection = str(targets.get("google_connection") or "")
    if connection and is_disconnected(connection):
        # 9.3.7: after "Verbindung trennen" the reference stays, but the access no longer issues tokens.
        return tr('<p role="status">Die Google-Verbindung über Inboxstride ist getrennt.</p>'
                  '<p><a class="button primary" href="{link}">Mit Google verbinden</a></p>', link=link)
    if connection:
        return tr('<p role="status">Google ist über Inboxstride verbunden (Kalender {calendar}). '
                  '<a href="{link}">Google erneut verbinden</a></p>',
                  calendar=e(str(targets.get("google_calendar", ""))), link=link)
    return tr('<p>Google-Kalender über Inboxstride verbinden; Client-Daten oder Tokens sind nicht nötig.</p>'
              '<p><a class="button primary" href="{link}">Mit Google verbinden</a></p>', link=link)


def hosted_target_boxes(targets: dict[str, object], profile: int = 1) -> str:
    """8.2: Microsoft and Notion target connections through Inboxstride."""
    ms_link = f"/microsoft/verbinden?profile={profile}"
    notion_link = f"/notion/verbinden?profile={profile}"
    ms = (tr('<p role="status">Microsoft ist über Inboxstride verbunden. '
             '<a href="{link}">Microsoft erneut verbinden</a></p>', link=ms_link)
          if _connected(targets, "microsoft_connection")
          else tr('<p><a class="button" href="{link}">Mit Microsoft verbinden</a></p>', link=ms_link))
    notion = (tr('<p role="status">Notion ist über Inboxstride verbunden. '
                 '<a href="{link}">Notion erneut verbinden</a></p>', link=notion_link)
              if _connected(targets, "notion_connection")
              else tr('<p><a class="button" href="{link}">Mit Notion verbinden</a></p>', link=notion_link))
    return ms + notion


def _connected(targets: dict[str, object], key: str) -> bool:
    """9.3.7: a referenced access counts as connected until it is disconnected."""
    connection = str(targets.get(key) or "")
    return bool(connection) and not is_disconnected(connection)


def step_status(state: InitialDraft, step: int, passed: frozenset[int]) -> str:
    """9.10.4: done once saved and, where a check exists, checked with the saved values."""
    if step == 5:
        return "done" if state.status == "done" else "open"
    if step > state.completed_step:
        return "open"
    return "unchecked" if step in CHECKED_STEPS and step not in passed else "done"


def progress(state: InitialDraft, steps: tuple[int, ...], passed: frozenset[int]) -> int:
    """9.10.4: saved steps and passed checks; 100 only when every required check passed for the saved values."""
    required = [step for step in steps if step != 5]
    units = len(required) + sum(1 for step in required if step in CHECKED_STEPS)
    done = (sum(1 for step in required if step <= state.completed_step)
            + sum(1 for step in required if step in CHECKED_STEPS and step in passed))
    return 100 * done // units


def _navigation(state: InitialDraft, step: int, steps: tuple[int, ...], reachable: int,
                passed: frozenset[int]) -> str:
    """9.10.4: every step with its state, the current one marked, and the share already done."""
    share = progress(state, steps, passed)
    items = ""
    for number, index in enumerate(steps, 1):
        status = step_status(state, index, passed)
        name = f"{number}. {e(TITLES[index - 1])}"
        link = f'<a href="/einrichtung/schritt/{index}">{name}</a>' if index <= reachable else f"<span>{name}</span>"
        note = tr(STATUS[status])
        if index == 4 and state.config.get("targets", {}).get("task_provider") == NO_TASKS:
            note += " · " + tr(_NO_TASKS_NOTE)
        current = ' aria-current="step"' if index == step else ""
        items += f'<li data-status="{status}"{current}>{link} <span class="meta">{e(note)}</span></li>'
    return (f'<nav aria-label="{e(tr("Einrichtungsschritte"))}" class="setup-progress">'
            + tr('<p id="einrichtung-fortschritt">{share} % erledigt</p>', share=share)
            + f'<progress max="100" value="{share}" aria-labelledby="einrichtung-fortschritt">{share} %</progress>'
            + f"<ol>{items}</ol></nav>")


def initial_page(state: InitialDraft, csrf: str, step: int, *, checks: list[CheckResult] | None = None,
                 values: dict[str, str] | None = None, steps: tuple[int, ...] = ALL_STEPS,
                 reachable: int | None = None, passed: frozenset[int] = frozenset()) -> str:
    """9.3: *steps* are the visible steps (four in a customer instance), *reachable* the furthest one.

    9.10.4: *passed* are the checked steps whose saved values passed (``InitialSetup.passed``).
    """
    reachable = state.completed_step + 1 if reachable is None else reachable
    navigation = _navigation(state, step, steps, reachable, passed)
    body = tr(
        "<h1>Mailhelp einrichten: {p0}</h1><p>Schritt {p1} von {p3}</p>{p2}",
        p0=e(TITLES[step - 1]),
        p1=steps.index(step) + 1 if step in steps else step,
        p2=navigation,
        p3=len(steps),
    )
    if step not in steps:
        return _operator_step(body, csrf, step, checks or [], steps)
    controls = ""
    hosted = bool(state.config.get("hosted_auth", {}).get("enabled"))
    if step == 5:
        controls = tr(_INITIAL_PAGE_TEXT_1)
    else:
        check = checks[0] if checks else None
        controls = _fields(state, step, values, _found(check))
        if step == 2:
            controls = provider_fields(values or {}, "/einrichtung/pruefen") + controls
        for name in SECRET_FIELDS[step]:
            if (step == 2 and name == "IMAP_PASSWORD"
                    and state.config["imap"].get("auth_method", "password") != "password"):
                continue
            if step == 2 and name == "IMAP_USERNAME":
                controls += field(name, name, (values or {}).get(name, (values or {}).get("provider_email", "")))
                continue
            if hosted and name.startswith("GOOGLE_OAUTH_"):
                continue  # 8.0: the operator's central sign-in holds them; users never enter Google secrets.
            controls += tr(
                (
                    '<label>{p0}<input type="password" name="{p1}" maxlength="4096" '
                    'autocomplete="new-password" placeholder="Leer: gespeicherten Wert behalten"></label>'
                ),
                p0=f"{e(name)}",
                p1=f"{e(name)}",
            )
        if step == 1:
            controls += tr(_INITIAL_PAGE_TEXT_5)
            if values is None:
                # 8.7.12: only an untouched page may take the browser's zone; after a check or a refused save
                # the field holds the entered value, even when it was sent before setup.js ran.
                controls = controls.replace('name="timezone"', 'name="timezone" data-suggest-zone', 1)
        if step == 3:
            found = _found(checks[0] if checks else None)
            models = (found or {}).get("models", [])
            controls += (
                select("model", msg("Ollama-Modell"), state.model, [(name, name) for name in models])
                if models and state.config.get("llm", {}).get("provider") == "ollama"
                else field("model", msg("Ollama-Modell (nur für lokalen Betrieb)"), state.model)
            )
        # 6.1: every step can be checked; checking changes nothing.
        # formnovalidate: the server explains a too short password instead of a bare browser bubble.
        controls += tr(_INITIAL_PAGE_TEXT_2)
    if step == 5:
        controls += tr(_INITIAL_PAGE_TEXT_3)
    controls = _identify(controls, step, checks or [])
    body += check_box(checks or [], steps) + '<p class="meta" role="status" data-check-status></p>'
    body += post_form(
        "/einrichtung/speichern",
        csrf,
        controls,
        msg("Speichern und starten") if step == 5 else msg("Speichern und weiter"),
        version=state.version,
        step=step,
    )
    if step == 4:
        body += (hosted_google_box(state.config["targets"])
                 + hosted_target_boxes(state.config["targets"])) if hosted else tr(_INITIAL_PAGE_TEXT_4)
    return layout(tr("Ersteinrichtung"), '<section class="card">' + body + '</section>', signed_in=False,
                  after='<script src="/static/setup.js" defer></script>')


def _operator_step(body: str, csrf: str, step: int, checks: list[CheckResult], steps: tuple[int, ...]) -> str:
    """9.3: only an operator session reaches step 3 of a customer instance – to check, never to enter."""
    body += check_box(checks, steps) + '<p class="meta" role="status" data-check-status></p>'
    body += post_form("/einrichtung/pruefen", csrf, tr(_OPERATOR_LLM), msg("Prüfen"), step=step)
    return layout(tr("Ersteinrichtung"), '<section class="card">' + body + '</section>', signed_in=False,
                  after='<script src="/static/setup.js" defer></script>')


def _fields(state: InitialDraft, step: int, values: dict[str, str] | None = None,
            found: dict[str, Any] | None = None) -> str:
    """Saved values, or the entered ones after a check; *found* offers folders checked just now."""
    body = ""
    found = found or {}
    for name in FIELDS[step]:
        if name in HIDDEN_FIELDS:
            continue
        parent, _, key = name.rpartition(".")
        value: Any = state.config[parent][key] if parent else state.config[key]
        value = (values or {}).get(name, value)
        choices = CHOICES.get(name)
        if name == "imap.primary_folder" or name == "imap.drafts_folder":
            folders = found.get("folders", [])
            if folders:
                suggested = found.get("inbox" if "primary" in name else "drafts", value)
                value = value if value in folders else suggested
                body += select(name, LABELS[name], value, [(f, f) for f in folders])
                continue
        body += (select(name, LABELS[name], value, [(choice, tr(CHOICE_LABELS[choice]) if choice in CHOICE_LABELS
                                                     else choice) for choice in choices]) if choices
                 else field(name, LABELS[name], value))
    return body
