"""9.10.4 (Planung 9.10, AP 20): a target profile without a task service has no task connection.

Neither the service check nor the account list offers a task row for it, and the analysis of its mailbox
extracts no tasks. Synthetic configuration only.
"""
from __future__ import annotations

from types import SimpleNamespace as NS

import yaml

from mailhelp.processing.pipeline_proposals import _writes_tasks
from mailhelp.web.status_accounts import configured_accounts
from tests.fakes.factories import build_mail_state
from tests.fakes.shared_profiles import settings


def without_tasks(tmp_path):
    cfg = settings(tmp_path)
    raw = cfg.model_dump(mode="json")
    raw["target_profiles"][0]["task_provider"] = "none"
    return type(cfg).model_validate(raw)


def test_the_service_checks_skip_the_missing_task_service(profiled):
    cfg = without_tasks(profiled.tmp_path)
    (profiled.tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg.model_dump(mode="json")), encoding="utf-8")
    runtime = profiled.runtime
    runtime.update_profile_checks()
    checks = {name for name in runtime.diagnostics.checks if name.startswith(("calendar:", "tasks:"))}
    assert checks == {"calendar:1", "tasks:1", "calendar:2"}


def test_the_account_list_has_no_task_row_for_the_profile(tmp_path):
    keys = [account.key for account in configured_accounts(without_tasks(tmp_path))]
    assert keys == ["imap:1", "imap:2", "google_calendar:1", "todoist:1", "outlook_calendar:2", "telegram"]
    assert "microsoft_todo:2" in [account.key for account in configured_accounts(settings(tmp_path))]


def test_the_analysis_extracts_tasks_only_where_they_can_be_written(tmp_path):
    pipeline = NS(o=NS(targets=settings(tmp_path).targets))
    plain = build_mail_state()
    assert _writes_tasks(pipeline, plain)
    pipeline.o.targets = without_tasks(tmp_path).target_profiles[0]
    assert not _writes_tasks(pipeline, plain)
    policy = {"targets": {"task_provider": "todoist"}}
    assert _writes_tasks(pipeline, plain.model_copy(update={"proposal_policy": policy}))
    pipeline.o.targets = settings(tmp_path).targets
    refused = plain.model_copy(update={"proposal_policy": {"targets": {"task_provider": "none"}}})
    assert not _writes_tasks(pipeline, refused)
    assert _writes_tasks(pipeline, plain.model_copy(update={"proposal_policy": {"targets": None}}))
