"""Isolated, read-only paired mail analysis with explicitly retained raw data."""
from __future__ import annotations

import base64
import hashlib
import json
import time
from collections.abc import Callable
from contextlib import ExitStack
from copy import copy
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from threading import Lock
from typing import TYPE_CHECKING, Any, cast
from uuid import uuid4

import httpx

from ..config import MailboxSettings, PromptConfig, Secrets, Settings, Topic
from ..domain.relevance import IrrelevantSenders, Relevance
from ..logging import NullLogger, redact
from ..mailbox.imap import FolderNotReadable, ImapReader, MailCandidate, ReadOptions, reader_arguments
from ..mailbox.mailbox_settings import effective_topics
from ..mailbox.mime import prepare
from ..mailbox.sender_filter import prefilter
from ..paths import runtime_path
from ..processing.analysis import Analyzer
from ..support.metrics import DECISION_TEST_FILE, MetricsRecorder, metrics_directory
from .adapter import RetryPolicy
from .decisions import DecisionAnalyzer, DecisionClient, JevRelevanceAnalyzer, load_relevance_prompts
from .evaluation import write_report
from .laya import LayaClient, LayaRelevanceAnalyzer, load_laya_prompts
from .ollama import LocalLlm, OllamaClient
from .openrouter import OpenRouterClient

if TYPE_CHECKING:
    from ..support.metrics import MetricsRecorder


class ComparisonRecorder(NullLogger):
    """Retain content only inside this explicitly selected comparison run."""

    def __init__(self, log_path: Path, secrets: tuple[str, ...]) -> None:
        self.path, self.secrets = log_path, secrets
        self.entries: list[dict[str, Any]] = []
        self.metrics: MetricsRecorder | None = None

    def event(self, level: str, module: str, event: str, **context: Any) -> None:
        self._record(event, {"level": level, "module": module, **context})

    def llm_event(self, event: str, request: Any = None, response: Any = None,
                  **context: Any) -> None:
        self._record(event, {"request": request, "response": response, **context})

    def _record(self, event: str, context: dict[str, Any]) -> None:
        if self.metrics is not None:
            try:
                self.metrics.observe(event, redact(context, self.secrets))
            except OSError:
                self.metrics.failures += 1
        entry = redact({"timestamp": datetime.now(UTC).isoformat(),
                        "event": event, **context}, self.secrets)
        self.entries.append(entry)
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def http_response(self, response: httpx.Response) -> None:
        response.read()
        try:
            raw = response.json()
        except ValueError:
            raw = response.text
        # No request/response headers are retained: they can contain credentials.
        self._record("http_response", {"http_status": response.status_code, "response": raw})


def _raw_mail(raw: bytes, secrets: tuple[str, ...]) -> str:
    """Keep binary MIME data reversible while removing credentials before base64."""
    text = raw.decode("latin-1")
    encoded_secrets = tuple(secret.encode("utf-8").decode("latin-1") for secret in secrets)
    cleaned = redact(text, encoded_secrets)
    return base64.b64encode(cleaned.encode("latin-1")).decode("ascii")


class LocalPipeline:
    """Ollama path whose relevance check runs on Laya, a local decision model."""

    def __init__(self, main: Analyzer, relevance: Any) -> None:
        self.main, self.relevance_analyzer = main, relevance

    def relevance(self, mail: dict[str, Any], topics: list[Topic]) -> Any:
        return self.relevance_analyzer.relevance(mail, topics)

    def __getattr__(self, name: str) -> Any:
        return getattr(self.main, name)


# Intermediate reports are written at most this often.  The report holds every
# raw mail, so rewriting it after each stage would grow quadratically with the
# mail count.  The final state and aborts are always written immediately.
SAVE_INTERVAL_SECONDS = 60.0


@dataclass(frozen=True)
class DecisionTestOptions:
    """Bundled runtime options for ``DecisionTestMode`` (Planung 9.1)."""

    ignore_historical_start: bool = False
    relevance_only: bool = False
    save_interval: float = SAVE_INTERVAL_SECONDS
    clock: Callable[[], float] = time.monotonic
    mailbox: MailboxSettings | None = None
    sources: list[tuple[MailboxSettings, Any]] | None = None
    blocked_senders: IrrelevantSenders | None = None


@dataclass(frozen=True)
class DecisionRunOptions:
    """Bundled optional arguments for ``run_decision_test`` and ``_initial_report`` (Planung 9.1)."""

    ignore_historical_start: bool = False
    laya: tuple[str, int] | None = None
    laya_model: str | None = None
    relevance_only: bool = False
    irrelevant_topics: list[Topic] | None = None
    mailboxes: list[MailboxSettings] | None = None


class DecisionTestMode:
    def __init__(self, imap: ImapReader, standard: Analyzer, ollama: Analyzer,
                 settings: Settings, topics: list[Topic], report: dict[str, Any],
                 output: Path, recorder: ComparisonRecorder, *,
                 options: DecisionTestOptions | None = None, **kwargs: Any) -> None:
        opt = options or DecisionTestOptions(**kwargs)
        self.imap, self.standard, self.ollama = imap, standard, ollama
        self.settings, self.topics = settings, topics
        self.mailbox = opt.mailbox or settings.imap.enabled_mailboxes()[0]
        # Several mailboxes form one selection of the newest unique mail (3.1).
        self.sources = opt.sources or [(self.mailbox, imap)]
        self.report, self.output, self.recorder = report, output, recorder
        self.ignore_historical_start = opt.ignore_historical_start
        self.relevance_only = opt.relevance_only
        self.save_interval, self.clock = opt.save_interval, opt.clock
        self.saved_at: float | None = None
        self.blocked_senders = opt.blocked_senders

    def _save(self, *, force: bool = False) -> None:
        now = self.clock()
        if not force and self.saved_at is not None and now - self.saved_at < self.save_interval:
            return
        write_report(self.output, redact(self.report, self.recorder.secrets))
        self.saved_at = now

    def _stage(self, result: dict[str, Any], name: str, operation: Callable[[], Any]) -> Any:
        stage: dict[str, Any] = {"status": "running", "events": []}
        result["stages"][name] = stage
        start = len(self.recorder.entries)
        self._save()
        try:
            call, value = operation()
            stage.update(status="completed", call_id=call, result=value.model_dump(mode="json"))
            return value
        except Exception as exc:
            stage.update(status="failed", error_type=type(exc).__name__)
            return None
        finally:
            stage["events"] = self.recorder.entries[start:]
            self._save()

    def _pipeline(self, record: dict[str, Any], name: str, mail: dict[str, Any],
                  classifier: Analyzer | LocalPipeline) -> None:
        result: dict[str, Any] = {"status": "running", "stages": {}}
        record["paths"][name] = result
        if self.recorder.metrics is not None:
            self.recorder.metrics.test_mail_hash = record.get("mail_sha256")
        topics = effective_topics(self.topics, record.get("mailbox", self.mailbox.id))
        number = record.get("mailbox", self.mailbox.id)
        if isinstance(classifier, LocalPipeline):
            classifier = LocalPipeline(classifier.main, copy(classifier.relevance_analyzer))
            classifier.relevance_analyzer.irrelevant = effective_topics(
                classifier.relevance_analyzer.irrelevant, number
            )
        headers = mail.get("headers", {})
        # 7.7.2: the same rules as the pipeline; a VIP rule never filters, the stored mail has no list headers.
        match = None if self.blocked_senders is None else prefilter(
            headers.get("from", ""), headers.get("subject", ""), None, self.blocked_senders, number)
        blocked = match is not None and match.action == "ignore"
        if blocked or not any(topic.enabled for topic in topics):
            operation = lambda: ("prefilter", Relevance(decision="irrelevant", topic_ids=[], reason="Postfachfilter"))
        else:
            operation = lambda: classifier.relevance(mail, topics)
        relevance = self._stage(result, "relevance", operation)
        result["would_process_in_normal_mode"] = relevance is not None and relevance.decision == "relevant"
        if self.relevance_only:
            # Only the relevance decision is compared; no follow-up stage runs.
            for stage in ("summary", "action_router", "task_extraction", "event_extraction"):
                result["stages"][stage] = {"status": "skipped", "reason": "relevance_only"}
        elif not result["would_process_in_normal_mode"]:
            reason = "relevance_failed" if relevance is None else "relevance_" + relevance.decision
            for stage in ("summary", "action_router", "task_extraction", "event_extraction"):
                result["stages"][stage] = {"status": "skipped", "reason": reason}
        else:
            summary = self._stage(result, "summary", lambda: classifier.summary(mail))
            if summary is None:
                result["stages"]["action_router"] = {"status": "skipped", "reason": "summary_failed"}
                route = None
            else:
                route = self._stage(result, "action_router", lambda: classifier.action_route(mail))
            for stage, count, extract in (
                ("task_extraction", None if route is None else route.task_count, classifier.extract_tasks),
                ("event_extraction", None if route is None else route.event_count, classifier.extract_events),
            ):
                if count is None:
                    reason = "summary_failed" if summary is None else "routing_failed"
                    result["stages"][stage] = {"status": "skipped", "reason": reason}
                elif count == 0:
                    result["stages"][stage] = {"status": "skipped", "reason": "no_candidates"}
                else:
                    self._stage(result, stage, partial(extract, mail, expected_count=count))
        result["status"] = ("failed" if any(stage["status"] == "failed"
                                             for stage in result["stages"].values()) else "completed")
        self._save()

    def run(self, count: int) -> int:
        try:
            candidates: list[tuple[MailCandidate, int, int, Any]] = []
            for source_rank, (mailbox, reader) in enumerate(self.sources):
                for folder_rank, folder in enumerate(mailbox.folders):
                    try:
                        found = reader.discover_since(
                            folder, max_count=count,
                            historical_start=(None if self.ignore_historical_start
                                              else mailbox.historical_start))
                    except FolderNotReadable:
                        if folder == mailbox.primary_folder:
                            raise
                        self.report["selection_errors"].append({"folder": folder, "error_type": "FolderNotReadable"})
                        continue
                    candidates.extend((item, -source_rank, -folder_rank, reader) for item in found)
            # Mailbox and then folder order break ties of equal receive times and UIDs.
            candidates.sort(key=lambda entry: (entry[0].received_at, entry[0].uid, entry[1], entry[2]),
                            reverse=True)
            seen = set()
            for candidate, _source_rank, _folder_rank, reader in candidates:
                if len(self.report["mails"]) >= count:
                    break
                try:
                    fetched = reader.fetch_uid(candidate.folder, candidate.uid, candidate.uidvalidity)
                except Exception as exc:
                    self.report["selection_errors"].append({"folder": candidate.folder, "uid": candidate.uid,
                                                            "error_type": type(exc).__name__})
                    self._save()
                    continue
                fingerprint = hashlib.sha256(fetched.raw).hexdigest()
                if fingerprint in seen:
                    continue
                seen.add(fingerprint)
                record: dict[str, Any] = {"mail_sha256": fingerprint, "folder": fetched.folder,
                          "uidvalidity": fetched.uidvalidity, "uid": fetched.uid,
                          "received_at": fetched.received_at.isoformat(),
                          "raw_rfc822_base64": _raw_mail(fetched.raw, self.recorder.secrets),
                          "raw_credentials_redacted": True, "paths": {}, "status": "running"}
                record["mailbox"] = self.sources[-_source_rank][0].id
                self.report["mails"].append(record)
                self._save()
                try:
                    mail = prepare(fetched.raw, self.settings.limits, fetched.received_at, self.settings.timezone)
                except Exception as exc:
                    record.update(status="failed", error_type=type(exc).__name__)
                    self._save()
                    continue
                record["prepared_mail"] = mail
                self._pipeline(record, "standard", mail, self.standard)
                self._pipeline(record, "ollama", mail, self.ollama)
                record["status"] = ("failed" if any(path["status"] == "failed"
                                                       for path in record["paths"].values()) else "completed")
                self._save()
                print(f"Decision-Test: {len(self.report['mails'])}/{count} Mails verglichen.", flush=True)
            self.report["complete"] = True
        except BaseException as exc:
            self.report["error_type"] = type(exc).__name__
            raise
        finally:
            self.report["selected_mail_count"] = len(self.report["mails"])
            self.report["count_satisfied"] = len(self.report["mails"]) == count
            self._save(force=True)
        failed = any(item["status"] == "failed" for item in self.report["mails"])
        return 1 if not self.report["count_satisfied"] or self.report["selection_errors"] or failed else 0


def _create_output(settings: Settings, output: Path | None, directory: Path) -> Path:
    """A new comparison file outside the normal state; existing files are never replaced."""
    if output is None:
        output = runtime_path(settings.data_directory, directory) / "decision-tests" / f"decision-test-{uuid4()}.json"
    else:
        output = runtime_path(output, directory)
    output = output.resolve()
    data_root = runtime_path(settings.data_directory, directory)
    protected = (data_root / "test", data_root / "production")
    if any(output.is_relative_to(path.resolve()) for path in protected):
        raise ValueError("Decision-Testdatei darf nicht im normalen Zustandsverzeichnis liegen")
    output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation protects prior comparisons and configuration/state files.
    # It also fails before connecting to IMAP or making a paid model call.
    with output.open("x", encoding="utf-8") as stream:
        stream.write("{}\n")
    return output


def _laya_url(laya: tuple[str, int] | None, model: str) -> str:
    assert laya is not None  # Laya prompts are only loaded together with a Laya server
    return LocalLlm(*laya, model).base_url


def _pause(delay: float) -> bool:
    """Retry wait of the decision test: sleep, never interrupted."""
    time.sleep(delay)
    return False


def _initial_report(settings: Settings, topics: list[Topic], prompts: PromptConfig, count: int,
                    decision_prompts: Any, local_llm: LocalLlm, laya_prompts: Any,
                    mailboxes: list[MailboxSettings], options: DecisionRunOptions) -> dict[str, Any]:
    def start(mailbox: MailboxSettings) -> str | None:
        if options.ignore_historical_start or mailbox.historical_start is None:
            return None
        return mailbox.historical_start.isoformat()
    return {"schema_version": 2, "mode": "decision_test",
            "comparison": "standard_vs_ollama",
            "pipeline_policy": "relevance_only" if options.relevance_only else "relevant_only",
            "ollama": asdict(local_llm),
            "ollama_relevance": (None if laya_prompts is None else {
                "engine": "laya", "base_url": _laya_url(options.laya, laya_prompts.model),
                "model": laya_prompts.model}),
            "laya_prompts": None if laya_prompts is None else laya_prompts.model_dump(mode="json"),
            # Laya builds its questions from these categories as well.
            "laya_irrelevant_topics": (None if laya_prompts is None else
                                       [topic.model_dump() for topic in options.irrelevant_topics or []]),
            "timeouts": {"openrouter": settings.timeouts.openrouter.model_dump(),
                         "ollama": settings.timeouts.ollama.model_dump()}, "run_id": str(uuid4()),
            "started_at": datetime.now(UTC).isoformat(), "complete": False,
            "requested_mail_count": count, "selection": "global_newest_first_unique_raw_mail",
            # One value for one mailbox (as before 3.1), otherwise one per mailbox number.
            "historical_start": (start(mailboxes[0]) if len(mailboxes) == 1
                                 else {str(mailbox.id): start(mailbox) for mailbox in mailboxes}),
            "mailboxes": [mailbox.id for mailbox in mailboxes],
            "timezone": settings.timezone,
            "prompts": prompts.model_dump(mode="json"),
            "decisions_prompts": decision_prompts.model_dump(mode="json"),
            "topics": [topic.model_dump() for topic in topics],
            "selection_errors": [], "mails": []}


def _comparison_reader(settings: Settings, secrets: Secrets, recorder: ComparisonRecorder,
                       stack: ExitStack, mailbox: MailboxSettings) -> ImapReader:
    cfg = settings.timeouts.imap
    address, options = reader_arguments(mailbox, secrets.imap_credentials(mailbox.id), settings.hosted_auth)
    policy = RetryPolicy(cfg.retries, cfg.initial_backoff_seconds, cfg.max_backoff_seconds, _pause)
    reader = ImapReader(*address, cfg.timeout_seconds, **options,
                        options=ReadOptions(policy, settings.imap.batch_size, recorder))
    stack.callback(reader.close)
    return reader


def _comparison_analyzers(settings: Settings, secrets: Secrets, prompts: PromptConfig, decision_prompts: Any,
                          local_llm: LocalLlm, laya: tuple[str, int] | None, laya_prompts: Any,
                          irrelevant_topics: list[Topic] | None, recorder: ComparisonRecorder,
                          stack: ExitStack) -> tuple[Any, Any]:
    """The standard path and the local Ollama (optionally Laya) path, both read-only."""
    cfg = settings.timeouts.openrouter
    # Both clients share one isolated in-memory rate budget. No production checkpoint is loaded.
    calls: list[float] = []
    def save_calls(values: list[float]) -> None:
        calls[:] = values
    clients = []
    shared_lock = Lock()
    for client_type in (OpenRouterClient, DecisionClient):
        client = client_type(secrets.openrouter_api_key.get_secret_value(), cfg.timeout_seconds,
                             cfg.retries, settings.limits.llm_calls_per_minute,
                             initial_backoff=cfg.initial_backoff_seconds, max_backoff=cfg.max_backoff_seconds,
                             load_calls=lambda: calls, save_calls=save_calls, logger=recorder)
        stack.callback(client.close)
        client._state_lock = shared_lock
        client.client.event_hooks["response"].append(recorder.http_response)
        clients.append(client)
    cfg = settings.timeouts.ollama
    local: dict[str, Any] = dict(initial_backoff=cfg.initial_backoff_seconds,
                 max_backoff=cfg.max_backoff_seconds, logger=recorder)
    local_client = OllamaClient(local_llm, cfg.timeout_seconds, cfg.retries,
                                settings.limits.llm_calls_per_minute, **local)
    stack.callback(local_client.close)
    local_clients: list[Any] = [local_client]
    if laya is not None and laya_prompts is not None:
        laya_client = LayaClient(*laya, laya_prompts.model, cfg.timeout_seconds, cfg.retries,
                                 settings.limits.llm_calls_per_minute, **local)
        stack.callback(laya_client.close)
        local_clients.append(laya_client)
    for client in local_clients:
        # Fail before any mail is read if a local model is not installed.
        client.check_access()
        client.client.event_hooks["response"].append(recorder.http_response)
    options = dict(provider_retries=settings.retries.provider_retry,
                   json_repair_retries=settings.retries.json_repair,
                   schema_repair_retries=settings.retries.schema_repair)
    # The loop above created the DecisionClient second.
    decision_client = cast(DecisionClient, clients[1])
    standard = JevRelevanceAnalyzer(
        clients[0], prompts, decisions=DecisionAnalyzer(
            decision_client, decision_prompts, settings.limits.max_llm_payload_bytes), **options)
    ollama: Any = Analyzer(local_client, prompts, **options)
    if laya_prompts is not None:
        ollama = LocalPipeline(ollama, LayaRelevanceAnalyzer(
            local_clients[1], laya_prompts, settings.limits.max_llm_payload_bytes,
            irrelevant_topics or []))
    return standard, ollama


def run_decision_test(settings: Settings, secrets: Secrets, topics: list[Topic],
                      prompts: PromptConfig, count: int, directory: Path,
                      output: Path | None = None, *, local_llm: LocalLlm,
                      options: DecisionRunOptions | None = None, **kwargs: Any) -> int:
    """Construct only read adapters; production stores and write services do not exist here."""
    opt = options or DecisionRunOptions(**kwargs)
    mailboxes = opt.mailboxes or settings.imap.enabled_mailboxes()[:1]
    decision_prompts = load_relevance_prompts(directory)
    # With Laya, the Ollama path checks relevance with the local decision model.
    laya_prompts = None
    if opt.laya is not None:
        laya_prompts = load_laya_prompts(directory)
        if opt.laya_model:
            laya_prompts = laya_prompts.model_copy(update={"model": opt.laya_model})
    output = _create_output(settings, output, directory)
    log_path = output.with_suffix(output.suffix + ".jsonl")
    with log_path.open("x", encoding="utf-8"):
        pass
    known_secrets = secrets.known_values()
    recorder = ComparisonRecorder(log_path, known_secrets)
    # Content-free metrics of every comparison run in one log, separate from production.
    metrics = MetricsRecorder(
        metrics_directory(runtime_path(settings.logging.directory, directory)) / DECISION_TEST_FILE,
        settings.metrics, "decision_test")
    recorder.metrics = metrics
    report = _initial_report(settings, topics, prompts, count, decision_prompts, local_llm,
                             laya_prompts, mailboxes, opt)
    write_report(output, redact(report, known_secrets))
    print(f"Decision-Testdatei: {output}", flush=True)
    metrics.run_id = report["run_id"]
    try:
        with ExitStack() as stack:
            sources = [(mailbox, _comparison_reader(settings, secrets, recorder, stack, mailbox))
                       for mailbox in mailboxes]
            standard, ollama = _comparison_analyzers(settings, secrets, prompts, decision_prompts, local_llm,
                                                     opt.laya, laya_prompts, opt.irrelevant_topics, recorder, stack)
            sender_file = directory / "irrelevant-senders.json"
            blocked = (IrrelevantSenders.model_validate(json.loads(sender_file.read_text(encoding="utf-8")))
                       if sender_file.exists() else IrrelevantSenders())
            return DecisionTestMode(sources[0][1], standard, ollama, settings, topics, report, output,
                                    recorder, ignore_historical_start=opt.ignore_historical_start,
                                    relevance_only=opt.relevance_only, mailbox=mailboxes[0],
                                    sources=sources, blocked_senders=blocked).run(count)
    except BaseException as exc:
        report["error_type"] = type(exc).__name__
        write_report(output, redact(report, known_secrets))
        raise
