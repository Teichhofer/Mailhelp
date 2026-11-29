"""Validated, sparse mailbox policies; configuration never comes from mail content."""

from __future__ import annotations

from typing import Any

from ..config import EventDefaultsSettings, Settings, Topic
from ..config.policies import (
    active_profiles,
    effective_settings,
    merge_policy,
    target_profiles,
    validate_policies,
)
from ..config.prompts import PromptConfig
from ..domain.mail import MailState
from ..domain.proposal import Proposal
from ..llm.fingerprints import _hash, config_fingerprint, topic_policy
from ..persistence.storage import JsonStore


def profile_label(settings: Settings, number: int) -> str:
    labels = {1: "Standard", **{item.id: item.label for item in settings.target_profiles}}
    return labels.get(number, "Entferntes Zielprofil")


def effective_topics(topics: list[Topic], mailbox_id: int) -> list[Topic]:
    return [item for item in topics if item.mailboxes is None or mailbox_id in item.mailboxes]


def event_defaults_for(settings: Settings, store: JsonStore, proposal: Proposal,
                       numbers: dict[str, Any] | None = None) -> EventDefaultsSettings:
    mail = store.peek_model("mail-" + proposal.source_mail_id, MailState)
    number = (
        (mail.proposal_policy or {}).get("mailbox_id", (numbers or {}).get(mail.imap.account_id, 1))
        if mail is not None
        else 1
    )
    if isinstance(number, tuple):
        number = number[0]
    return (
        effective_settings(settings, number).event_defaults
        if settings.imap.mailbox(number) is not None
        else settings.event_defaults
    )


def mailbox_fingerprint(settings: Settings, prompts: PromptConfig, topics: list[Topic], mailbox_id: int) -> str:
    effective = effective_settings(settings, mailbox_id)
    selected = [topic.model_copy(update={"mailboxes": None}) for topic in effective_topics(topics, mailbox_id)]
    fingerprint = config_fingerprint(effective, prompts, selected)
    mailbox = settings.imap.mailbox(mailbox_id)
    assert mailbox is not None
    if mailbox.event_defaults is not None:
        fingerprint = _hash([fingerprint, effective.event_defaults.model_dump()])
    return fingerprint


def mailbox_topic_policy(settings: Settings, prompts: PromptConfig, mailbox_id: int) -> str:
    cfg = effective_settings(settings, mailbox_id)
    value = topic_policy(cfg, prompts)
    mailbox = settings.imap.mailbox(mailbox_id)
    assert mailbox is not None
    if mailbox.event_defaults is not None:
        value = _hash([value, cfg.event_defaults.model_dump()])
    return value


__all__ = [
    "active_profiles",
    "effective_settings",
    "effective_topics",
    "event_defaults_for",
    "mailbox_fingerprint",
    "mailbox_topic_policy",
    "merge_policy",
    "profile_label",
    "target_profiles",
    "validate_policies",
]
