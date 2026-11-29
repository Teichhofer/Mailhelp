"""A new access never consumes a previous generation's consent, including the default profile."""
from datetime import UTC, datetime, timedelta

from mailhelp import state_names
from mailhelp.app.oauth_proposals import invalidate
from mailhelp.domain.proposal import Proposal
from mailhelp.persistence.storage import JsonStore
from mailhelp.proposals.profile_binding import available, choices, policy_hash, retarget
from tests.fakes.shared_application import settings
from tests.fakes.shared_core import proposal


def test_changed_access_invalidates_confirmation_and_cached_facts_once(tmp_path):
    cfg = settings(tmp_path)
    cfg.targets = cfg.targets.model_copy(update={"oauth_bindings": {"google": "a" * 64}})
    start = datetime(2026, 12, 1, 10, tzinfo=UTC)
    original = proposal(kind="event", target=cfg.targets.google_calendar, target_provider="google", status="confirmed",
                        start=start, end=start + timedelta(hours=1))
    key = state_names.proposal(original.source_mail_id, original.id)
    with JsonStore(tmp_path / "state") as store:
        store.save(key, original.model_dump(mode="json"))
        store.save(key + "-v1", original.model_dump(mode="json"))
        store.save("proposal-damaged", {})
        invalidate(store, cfg, 1, {"tasks"})
        assert store.load_model(key, Proposal) == original
        invalidate(store, cfg, 1, {"calendar"})
        changed = store.load_model(key, Proposal)
        assert changed.version == original.version + 1 and changed.status != "confirmed"
        assert not changed.confirmed_web_actor and not changed.explicit_create_fallback_confirmed
        assert choices(cfg, changed)
        selected = retarget(cfg, changed, 1, policy_hash(cfg))
        assert selected.target_provider == cfg.targets.calendar_binding
        assert not available(cfg, {}, original)
        invalidate(store, cfg, 1, {"calendar"})
        assert store.load_model(key, Proposal) == changed  # replay does not create another proposal version
