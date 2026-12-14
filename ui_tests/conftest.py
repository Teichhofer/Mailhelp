"""Browser tests of the web interface: real server, synthetic state, Chrome.

Run with ``python -m pytest ui_tests --no-cov``.  Every page is opened on a
desktop and mobile viewports. Screenshots are written to ``.test-tmp/ui-screens``.
The Chrome DevTools protocol measures all packaged application scripts.
The full run fails unless every block of every script was executed.
"""
from __future__ import annotations

import json
import re
import sys
import threading
from dataclasses import dataclass, field
from functools import partialmethod
from pathlib import Path
from uuid import uuid4

import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
# Page objects (ui_tests/pages.py); tests.scenarios comes from pythonpath in pyproject.toml.
sys.path.insert(0, str(ROOT / "ui_tests"))

from mailhelp.config import WebSettings  # noqa: E402
from mailhelp.persistence.storage import JsonStore  # noqa: E402
from mailhelp.review.inbox import CommandInbox  # noqa: E402
from mailhelp.review.views import ReviewViews  # noqa: E402
from mailhelp.telegram import TelegramDialogController  # noqa: E402
from mailhelp.web import WebApp, WebServer  # noqa: E402
from mailhelp.web.auth import WebAuth  # noqa: E402
from mailhelp.web.server import _Server  # noqa: E402
from mailhelp.web.site import MailhelpSite  # noqa: E402
from pages import Overview  # noqa: E402
from ports import start_on_free_port  # noqa: E402
from tests.scenarios.web_scenario import Revisions, populate  # noqa: E402

STATIC = ROOT / "src/mailhelp/web/static"
COVERED_SCRIPTS = tuple(sorted(file.name for file in STATIC.glob("*.js")))
DEVICES = {
    "desktop": dict(viewport={"width": 1366, "height": 900}),
    "mobile": dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True,
                   has_touch=True,
                   user_agent=("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) "
                               "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 "
                               "Mobile/15E148 Safari/604.1")),
    # Small phones (e.g. iPhone SE first generation) and large zoom levels.
    "narrow": dict(viewport={"width": 320, "height": 640}, device_scale_factor=2, is_mobile=True,
                   has_touch=True),
}


class Telegram:
    """Records what Mailhelp would send to Telegram."""

    def __init__(self):
        self.sent: list[str] = []

    def send(self, chat_id, text, reply_markup=None):
        self.sent.append(text)

    def poll(self, offset, timeout=None):
        return []

    def answer_callback(self, callback_id, text):
        pass

    def remove_inline_keyboard(self, chat_id, message_id):
        pass

    def send_document(self, *args, **kwargs):
        pass


class Writer:
    def __init__(self):
        self.created: list[str] = []

    def reconcile(self, key):
        return None

    def create(self, item, key):
        self.created.append(item.title)
        return {"id": f"external-{len(self.created)}", "url": "https://calendar.test/neu"}


class Logger:
    def event(self, *args, **fields):
        if "request_failed" in args:
            print("Browser-Testserverfehler:", fields)


@dataclass
class Mailhelp:
    """A running web interface on synthetic state, with a simulated main thread."""

    url: str
    store: JsonStore
    telegram: Telegram
    writer: Writer
    dialog: TelegramDialogController
    stop: threading.Event = field(default_factory=threading.Event)

    def pairing_code(self) -> str:
        message = next(text for text in reversed(self.telegram.sent) if "Code " in text)
        return re.search(r"\bCode (\d{4})\b", message).group(1)


@pytest.fixture
def mailhelp(tmp_path, monkeypatch):
    telegram, writer, logger = Telegram(), Writer(), Logger()
    with JsonStore(tmp_path / "data") as store:
        populate(store)
        commands = CommandInbox(store)
        dialog = TelegramDialogController(
            store, telegram, 1, 2, logger, {"todoist": writer, "google_calendar": writer},
            False, "Europe/Berlin", Revisions(), commands=commands)
        auth = WebAuth(store, "u" * 40, 30, lambda text: telegram.send(2, text))
        dialog.review.web_authorizer = lambda actor: auth.active(actor.removeprefix("web:"))

        def start(port):
            # Allowed hosts name the port, so each attempt builds its own application.
            settings = WebSettings(enabled=True, port=port, allowed_hosts=[f"127.0.0.1:{port}"])
            app = WebApp(settings.allowed_hosts)
            site = MailhelpSite(app, auth, settings, "Europe/Berlin", logger,
                                ReviewViews(store, "Europe/Berlin"), commands)

            def test_app(request):
                response = app(request)
                if response.content_type.startswith("text/html"):
                    response.body = response.body.replace(b"<body", b'<body data-undo-ms="1000"', 1)
                return response
            server = WebServer("127.0.0.1", port, test_app, logger)
            # WebServer binds the method when creating its thread. Poll for shutdown
            # every 20 ms on this short-lived fixture instead of idling for up to 500 ms.
            with monkeypatch.context() as startup:
                startup.setattr(_Server, "serve_forever", partialmethod(_Server.serve_forever, poll_interval=0.02))
                server.start()
            return site, server
        port, (site, server) = start_on_free_port(start)
        instance = Mailhelp(f"http://127.0.0.1:{port}", store, telegram, writer, dialog)
        instance.auth = auth
        instance.site = site
        import yaml

        from mailhelp.config.configuration import ConfigurationService
        from mailhelp.runtime.lifecycle import Lifecycle
        from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
        from tests.fakes.shared_application import settings as application_settings
        cfg = application_settings(tmp_path)
        (tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg.model_dump(mode="json")), encoding="utf-8")
        (tmp_path / "topics.yaml").write_text(
            "topics:\n- id: school\n  name: Schule\n  description: Schule\n  enabled: true\n"
            "  examples: []\n  exclusions: []\n", encoding="utf-8")
        (tmp_path / "irrelevant_topics.yaml").write_text("topics: []\n", encoding="utf-8")
        configuration = ConfigurationService(tmp_path, store, cfg, dialog.review.web_authorizer, lambda value: None)
        dialog.review.configuration = site.archive.configuration = configuration
        site.archive.metrics = MetricsRecorder(tmp_path / "metrics.jsonl", MetricsSettings())
        site.lifecycle = site.archive.lifecycle = Lifecycle(instance.stop.set, dialog.review.web_authorizer)

        def main_thread():
            # Mailhelp's main thread executes web commands between mails.
            while not instance.stop.wait(0.1):
                # This synthetic Telegram port never receives updates. Execute
                # real queued web commands, but keep idle rendering tests idle.
                # Production recovery rewrites projections on every poll and
                # would invalidate a fingerprint even without a new decision.
                if commands.queued():
                    dialog.poll_once()
                else:
                    commands.refresh()

        # Finish startup recovery before the first browser reads a fingerprint.
        # Otherwise a foreground check can legitimately reload during the test.
        dialog.poll_once()
        worker = threading.Thread(target=main_thread, daemon=True)
        worker.start()
        try:
            yield instance
        finally:
            instance.stop.set()
            worker.join(timeout=5)
            server.stop()


class Coverage:
    """Block coverage of the application scripts, merged over all pages."""

    def __init__(self):
        self.counts: dict[str, list[int]] = {}

    def add(self, result: dict) -> None:
        for script in result["result"]:
            name = script["url"].split("?", 1)[0].rsplit("/", 1)[-1]
            if name not in COVERED_SCRIPTS or not script["url"].startswith("http"):
                continue
            source = (STATIC / name).read_bytes().decode("utf-8")
            counts = [0] * len(source)
            # V8 offsets count UTF-16 code units; Python indexes Unicode characters.
            positions = [index for index, char in enumerate(source)
                         for _ in range(2 if ord(char) > 0xffff else 1)] + [len(source)]
            ranges = sorted((item for function in script["functions"] for item in function["ranges"]),
                            key=lambda item: (item["startOffset"], -item["endOffset"]))
            for item in ranges:
                start = positions[min(item["startOffset"], len(positions)-1)]
                end = positions[min(item["endOffset"], len(positions)-1)]
                for offset in range(start, end):
                    counts[offset] = item["count"]
            merged = self.counts.setdefault(name, [0] * len(source))
            self.counts[name] = [max(a, b) for a, b in zip(merged, counts, strict=False)]

    def uncovered(self) -> dict[str, list[int]]:
        report = {}
        for name in COVERED_SCRIPTS:
            source = (STATIC / name).read_bytes().decode("utf-8")
            counts = self.counts.get(name)
            if counts is None:
                report[name] = ["nie geladen"]
                continue
            lines = sorted({source.count("\n", 0, offset) + 1 for offset, count in enumerate(counts)
                            if count == 0 and not source[offset].isspace()})
            if lines:
                report[name] = lines
        return report


COVERAGE = Coverage()


@pytest.fixture
def setup_server(mailhelp):
    """A synthetic configuration runtime shared by setup and connection-form tests."""
    from types import SimpleNamespace as NS

    from mailhelp.app.setup_runtime import SetupRuntime
    from mailhelp.notifications.notification_runtime import NotificationRuntime
    from mailhelp.processing.orchestrator import Orchestrator
    from tests.fakes.shared_core import prompt_config

    site = mailhelp.site
    app = NS(settings=site.archive.configuration.active, configuration=site.archive.configuration,
             dialog=mailhelp.dialog, store=mailhelp.store, telegram=mailhelp.telegram, logger=site.logger,
             analyzer=NS(prompts=prompt_config()), calendar=None, todoist=None,
             openrouter=NS(check_access=lambda:None))
    app.configuration.activate = lambda cfg: setattr(app, "settings", cfg)
    app.orchestrator = Orchestrator(app.analyzer, app.store, object(), 2, [], 1024)
    app.orchestrator.configure_mailboxes(app.settings, app.analyzer.prompts, {"0" * 24: 1})
    app.settings.web.enabled = True
    site.setup_page.runtime = SetupRuntime(app, site, None, target_probe=lambda *args: None)
    site.notification_runtime = NotificationRuntime(app, site)
    return mailhelp


@pytest.fixture(scope="session")
def browser_runtime():
    with sync_playwright() as playwright:
        yield playwright


CONTEXT_DEFAULTS = {"locale": "de-DE", "timezone_id": "Europe/Berlin"}


class GermanBrowser:
    """8.7.11: every context speaks German in Berlin unless a test says otherwise.

    Regression: contexts opened without ``locale`` took the language of the host. On a German Windows
    that was German; on Ubuntu CI the pages came in English and the tests timed out waiting for
    "Code per Telegram senden".
    """

    def __init__(self, browser):
        self._browser = browser

    def new_context(self, **options):
        return self._browser.new_context(**{**CONTEXT_DEFAULTS, **options})

    def __getattr__(self, name):
        return getattr(self._browser, name)


@pytest.fixture(scope="session")
def browser(browser_runtime):
    # Without the compilation cache every load gets fresh block counters.
    instance = browser_runtime.chromium.launch(channel="chrome", args=["--js-flags=--no-compilation-cache"])
    yield GermanBrowser(instance)
    instance.close()


@pytest.fixture
def https_browser(browser_runtime, tmp_path):
    from tests.fakes.https_browser import HttpsBrowser
    running = []

    def start(width):
        instance = HttpsBrowser(browser_runtime, tmp_path / f"https-{len(running)}", width, Page)
        running.append(instance)
        return instance

    yield start
    for instance in reversed(running):
        instance.close()


class MeasuredContext:
    """Collect before a manually owned context destroys its pages and counters."""

    def __init__(self, context, collect):
        self.context, self.collect = context, collect

    def close(self):
        self.collect()
        self.context.close()

    def __getattr__(self, name):
        return getattr(self.context, name)


class Page:
    """A Playwright page that records console errors and script coverage."""

    def __init__(self, page, device: str):
        self.page, self.device, self.errors = page, device, []
        self.mobile = device != "desktop"
        page.on("console", lambda message: self.errors.append(message.text)
                if message.type == "error" else None)
        page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.cdp = page.context.new_cdp_session(page)
        # Cached bytecode carries no block counters; without the HTTP cache
        # every load compiles app.js afresh with block coverage.
        self.cdp.send("Network.enable")
        self.cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        self.cdp.send("Page.enable")
        self.cdp.send("Profiler.enable")
        self.cdp.on("Profiler.preciseCoverageDeltaUpdate", COVERAGE.add)
        self.cdp.send("Profiler.startPreciseCoverage", {
            "callCount": True, "detailed": True, "allowTriggeredUpdates": True})
        self.cdp.on("Page.frameRequestedNavigation", lambda event: self.collect())
        self.cdp.on("Page.frameStartedLoading", lambda event: self.collect())
        self.context = MeasuredContext(page.context, self.settle)

    def collect(self) -> None:
        COVERAGE.add(self.cdp.send("Profiler.takePreciseCoverage"))

    def responsive(self) -> bool:
        """Whether the renderer still answers within five seconds.

        8.7.13 (Linux browser suite): a renderer stuck in a navigation answers no DevTools command, and a
        DevTools call has no time limit, so a collection there turned a failed test into a hung run.
        """
        try:
            self.page.wait_for_function("true", timeout=5000)
        except PlaywrightError:
            return False
        return True

    def settle(self) -> None:
        """Collect before the page goes away, unless the renderer no longer answers.

        A page that stops answering only follows a failure, and a failed run reports no script coverage.
        """
        if self.responsive():
            self.collect()

    def goto(self, url: str, **kwargs):
        # Coverage of the current document is lost once it is replaced.
        self.collect()
        return self.page.goto(url, **kwargs)

    def reload(self, **kwargs):
        self.collect()
        return self.page.reload(**kwargs)

    def go_back(self, **kwargs):
        self.collect()
        return self.page.go_back(**kwargs)

    def __getattr__(self, name):
        return getattr(self.page, name)


@pytest.fixture(params=list(DEVICES))
def page(request, browser):
    # Service workers are tested separately (test_ui_pwa.py); here they would
    # hide requests from page.route.
    context = browser.new_context(locale="de-DE", timezone_id="Europe/Berlin",
                                  service_workers="block", **DEVICES[request.param])
    wrapped = Page(context.new_page(), request.param)
    try:
        yield wrapped
    finally:
        wrapped.settle()
        context.close()


def wait_until(page, predicate: str, arg=None, timeout: float = 10000) -> None:
    """Wait, with a time limit, until the JavaScript ``predicate`` (which may be async) is true.

    8.7.13: ``wait_for_function`` counts a returned promise as true, even one that resolves to false, so async
    conditions passed at once and the tests raced the browser. Here the predicate runs in the background and
    the synchronous poll only reads its last result. It becomes part of the polled function, so no ``eval``
    is needed under the pages' Content-Security-Policy.
    """
    key = json.dumps([predicate, arg])
    page.wait_for_function(f"""arg => {{
      const waits = window.__mailhelpWaits || (window.__mailhelpWaits = {{}});
      const state = waits[{json.dumps(key)}] || (waits[{json.dumps(key)}] = {{busy: false, done: false}});
      if (state.done) {{ delete waits[{json.dumps(key)}]; return true; }}
      if (!state.busy) {{
        state.busy = true;
        Promise.resolve().then(() => ({predicate})(arg))
          .then(value => {{ state.done = !!value; }}, () => {{ state.done = false; }})
          .finally(() => {{ state.busy = false; }});
      }}
      return false;
    }}""", arg=arg, timeout=timeout)


def sign_in(page: Page, mailhelp: Mailhelp, device_label: str = "") -> None:
    """Pair the browser through the login pages, exactly as a user would."""
    page.goto(f"{mailhelp.url}/anmelden")
    if mailhelp.auth.customer_mode:
        page.get_by_text("Betreiber- und Selbsthosting-Hilfe", exact=True).click()
    page.get_by_role("button", name="Code per Telegram senden").click()
    if mailhelp.auth.customer_mode:
        page.get_by_text("Betreiber- und Selbsthosting-Hilfe", exact=True).click()
    page.get_by_label("Code aus Telegram").fill(mailhelp.pairing_code())
    if device_label:
        page.get_by_label("Gerätename").fill(device_label)
    page.get_by_role("button", name="Gerät koppeln").click()
    page.wait_for_url(f"{mailhelp.url}/")


def navigate_collected(page: Page, mailhelp: Mailhelp, control, path: str = "/einstellungen") -> None:
    """Click ``control`` and take the script coverage before the next document replaces it.

    Handlers that run right before a navigation (form fallbacks, link handlers) are lost
    with their document. The server holds the following GET ``path`` until the coverage
    is taken; intercepting the navigation in the browser instead (``page.route``) stalls
    this harness, whose coverage hook calls the browser while a request is parked.
    """
    routes = mailhelp.site.app._routes
    index, (method, pattern, handler) = next(
        (index, route) for index, route in enumerate(routes) if route[0] == "GET" and route[1].fullmatch(path))
    entered, release = threading.Event(), threading.Event()

    def held(*args, **kwargs):
        entered.set()
        release.wait(10)
        return handler(*args, **kwargs)

    routes[index] = (method, pattern, held)
    try:
        control.click(no_wait_after=True)
        for _ in range(200):
            if entered.is_set():
                break
            page.wait_for_timeout(50)
        assert entered.is_set(), "the navigation was never requested"
        page.collect()
    finally:
        routes[index] = (method, pattern, handler)
        release.set()


def item(page: Page, selector: str):
    """An open item with its actions (see ``pages.Overview.item``)."""
    return Overview(page).item(selector)


def hold(mailhelp, monkeypatch):
    """Keep the operator busy so results arrive only after the browser moved on."""
    release = threading.Event()
    execute = mailhelp.dialog.review.execute
    def held(command):
        assert release.wait(30)
        return execute(command)
    monkeypatch.setattr(mailhelp.dialog.review, "execute", held)
    return release


def act(page: Page, control, text: str) -> None:
    """Click and wait for the durable result on the overview card."""
    control.click()
    expect(page.get_by_role("heading", name="Offene Entscheidungen")).to_be_visible(timeout=10000)
    result = page.locator("[data-command-result] .notice:visible").filter(has_text=text).first
    expect(result).to_be_visible(timeout=20000)


# 6.0.7: with pytest-xdist every worker writes its block counts here; the controller merges them.
COVERAGE_DIR = ROOT / ".test-tmp" / "ui-js-coverage"


def _parallel(config) -> bool:
    """The controller of a run with xdist workers (``-n N`` with N > 0)."""
    return not hasattr(config, "workerinput") and bool(getattr(config.option, "numprocesses", None))


def pytest_configure(config):
    config.ui_workers = {}
    worker = getattr(config, "workerinput", {})
    config.ui_coverage_dir = Path(worker.get("ui_coverage_dir", str(COVERAGE_DIR / uuid4().hex)))
    # Separate runs and workers also own their screenshots and measurement files.
    import checks
    from checks import SCREENSHOTS
    checks.SCREENSHOTS = SCREENSHOTS / config.ui_coverage_dir.name / worker.get("workerid", "serial")
    checks.SCREENSHOTS.mkdir(parents=True, exist_ok=True)


@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node):
    node.workerinput["ui_coverage_dir"] = str(node.config.ui_coverage_dir)
    node.config.ui_workers[node.gateway.id] = "Kein Abschluss gemeldet"


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):
    """xdist: remember every worker that finished, and whether it crashed."""
    node.config.ui_workers[node.gateway.id] = error


def merge_worker_coverage(config) -> list[str]:
    """Merge the counts of all workers; a crashed worker or a missing result is a failure."""
    problems = [f"Worker {worker} ausgefallen: {error}" for worker, error in config.ui_workers.items() if error]
    if not config.ui_workers:
        problems.append("Keine Worker-Ergebnisse gemeldet")
    for worker in sorted(config.ui_workers):
        path = getattr(config, "ui_coverage_dir", COVERAGE_DIR) / f"{worker}.json"
        if not path.is_file():
            problems.append(f"Abdeckungsdaten von Worker {worker} fehlen")
            continue
        try:
            result = json.loads(path.read_text(encoding="utf-8"))
            for name, counts in result.items():
                if name not in COVERED_SCRIPTS or not isinstance(counts, list):
                    raise ValueError("Ungültiges Skript oder Zählerformat")
                if len(counts) != len((STATIC / name).read_bytes().decode("utf-8")):
                    raise ValueError("Skriptlänge stimmt nicht überein")
                if any(type(count) is not int or count < 0 for count in counts):
                    raise ValueError("Ungültiger Blockzähler")
                merged = COVERAGE.counts.setdefault(name, [0] * len(counts))
                COVERAGE.counts[name] = [max(a, b) for a, b in zip(merged, counts, strict=True)]
        except (OSError, ValueError, AttributeError, TypeError) as error:
            problems.append(f"Abdeckungsdaten von Worker {worker} ungültig: {error}")
    return problems


def pytest_sessionfinish(session, exitstatus):
    """Fail the run if a block of the application scripts never ran."""
    config = session.config
    worker = getattr(config, "workerinput", None)
    if worker is not None:
        # A worker only reports; the controller decides over the merged counts.
        config.ui_coverage_dir.mkdir(parents=True, exist_ok=True)
        (config.ui_coverage_dir / f"{worker['workerid']}.json").write_text(
            json.dumps(COVERAGE.counts), encoding="utf-8")
        return
    if exitstatus != 0 or config.option.keyword or config.option.markexpr:
        return
    if getattr(config.option, "lf", False):
        return
    if _parallel(config):
        problems = merge_worker_coverage(config)
        if problems:
            print("\n" + "\n".join(problems))
            session.exitstatus = pytest.ExitCode.TESTS_FAILED
            return
    elif session.testscollected == 0:
        return
    uncovered = COVERAGE.uncovered()
    if uncovered:
        print(f"\nJavaScript nicht vollständig abgedeckt (Zeilen): {uncovered}")
        session.exitstatus = pytest.ExitCode.TESTS_FAILED
    else:
        print("\nJavaScript-Abdeckung: 100 % der Blöcke in " + ", ".join(COVERED_SCRIPTS))


__all__ = ["DEVICES", "Mailhelp", "Page", "act", "hold", "item", "navigate_collected", "sign_in", "wait_until"]
