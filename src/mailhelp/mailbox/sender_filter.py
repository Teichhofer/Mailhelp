"""Re-exports of sender_filter (moved to mailhelp.persistence.sender_filter in 9.1.10)."""
from __future__ import annotations

from ..persistence.sender_filter import (
    AUTOMATED as AUTOMATED,
)
from ..persistence.sender_filter import (
    FREEMAIL as FREEMAIL,
)
from ..persistence.sender_filter import (
    HITS as HITS,
)
from ..persistence.sender_filter import (
    LISTS as LISTS,
)
from ..persistence.sender_filter import (
    HeaderFilter as HeaderFilter,
)
from ..persistence.sender_filter import (
    HeaderMode as HeaderMode,
)
from ..persistence.sender_filter import (
    PrefilterMatch as PrefilterMatch,
)
from ..persistence.sender_filter import (
    RuleAction as RuleAction,
)
from ..persistence.sender_filter import (
    RuleKind as RuleKind,
)
from ..persistence.sender_filter import (
    _label as _label,
)
from ..persistence.sender_filter import (
    _legacy as _legacy,
)
from ..persistence.sender_filter import (
    _matches as _matches,
)
from ..persistence.sender_filter import (
    _Rule as _Rule,
)
from ..persistence.sender_filter import (
    active_rules as active_rules,
)
from ..persistence.sender_filter import (
    add_irrelevant_senders as add_irrelevant_senders,
)
from ..persistence.sender_filter import (
    change_irrelevant_senders as change_irrelevant_senders,
)
from ..persistence.sender_filter import (
    change_list_exception as change_list_exception,
)
from ..persistence.sender_filter import (
    drop_rule as drop_rule,
)
from ..persistence.sender_filter import (
    header_match as header_match,
)
from ..persistence.sender_filter import (
    is_irrelevant_sender as is_irrelevant_sender,
)
from ..persistence.sender_filter import (
    new_rule as new_rule,
)
from ..persistence.sender_filter import (
    prefilter as prefilter,
)
from ..persistence.sender_filter import (
    promote_exception as promote_exception,
)
from ..persistence.sender_filter import (
    put_rule as put_rule,
)
from ..persistence.sender_filter import (
    record_hit as record_hit,
)
from ..persistence.sender_filter import (
    rule_covers as rule_covers,
)
from ..persistence.sender_filter import (
    rule_hits as rule_hits,
)
from ..persistence.sender_filter import (
    rule_value as rule_value,
)
from ..persistence.sender_filter import (
    save_sender_filter as save_sender_filter,
)
from ..persistence.sender_filter import (
    sender_addresses as sender_addresses,
)
from ..persistence.sender_filter import (
    sender_entry as sender_entry,
)
from ..persistence.sender_filter import (
    set_header_mode as set_header_mode,
)
from ..persistence.sender_filter import (
    switch_rule as switch_rule,
)
from ..persistence.sender_filter import (
    wildcard as wildcard,
)

__all__ = [
    "AUTOMATED",
    "FREEMAIL",
    "HITS",
    "HeaderFilter",
    "HeaderMode",
    "LISTS",
    "PrefilterMatch",
    "RuleAction",
    "RuleKind",
    "_Rule",
    "_label",
    "_legacy",
    "_matches",
    "active_rules",
    "add_irrelevant_senders",
    "change_irrelevant_senders",
    "change_list_exception",
    "drop_rule",
    "header_match",
    "is_irrelevant_sender",
    "new_rule",
    "prefilter",
    "promote_exception",
    "put_rule",
    "record_hit",
    "rule_covers",
    "rule_hits",
    "rule_value",
    "save_sender_filter",
    "sender_addresses",
    "sender_entry",
    "set_header_mode",
    "switch_rule",
    "wildcard",
]
