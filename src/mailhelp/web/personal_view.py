"""10.7.0: read and change the personal view of the signed-in profile.

The state is web-owned (``web-…``): changing it neither raises the review revision nor reaches a provider.
A damaged file shows the standard view; the next change starts a new one, and the damaged copy stays isolated.
"""
from __future__ import annotations

from collections.abc import Callable
from contextvars import ContextVar

from ..domain.personal_view import MAX_HANDLED, PersonalViews, ProfileView
from ..i18n import msg, tr
from ..persistence.storage import CorruptState, JsonStore
from .auth import WebAuth, WebSession

STATE = "web-personal-views"
STALE = msg("Deine Ansicht wurde inzwischen geändert, etwa auf einem anderen Gerät. Bitte prüfen und erneut "
            "speichern.")


def _standard() -> ProfileView:
    return ProfileView()


# The view of the current request; set by the session guard and read only when a page is rendered.
VIEW: ContextVar[Callable[[], ProfileView]] = ContextVar("personal_view", default=_standard)


def profile(auth: WebAuth, session: WebSession) -> str:
    """Whose view it is: never taken from the request, only from the role of the live session."""
    if not auth.customer_mode:
        return "owner"
    return "operator" if auth.is_operator(session) else "customer"


def _profiles(state: PersonalViews) -> dict[str, ProfileView]:
    """Module level, for ``JsonStore.cached``."""
    return state.profiles


def read(store: JsonStore, name: str) -> ProfileView:
    try:
        found = (store.cached(STATE, PersonalViews, _profiles) or {}).get(name)
    except CorruptState:
        found = None
    return found if found is not None else ProfileView()


def _load(store: JsonStore) -> PersonalViews:
    try:
        return store.load_model(STATE, PersonalViews, PersonalViews())
    except CorruptState:
        return PersonalViews()  # The damaged file was isolated just now.


def change(store: JsonStore, name: str, form: dict[str, str],
           apply: Callable[[ProfileView], str | None]) -> str | None:
    """Apply one change to the profile as it is now; returns the reason if nothing was changed."""
    with store.locked():
        state = _load(store)
        view = state.profiles.setdefault(name, ProfileView())
        key = form.get("key", "")
        if key and key in view.handled:
            return None
        if form.get("revision", "") != str(view.revision):
            return tr(STALE)
        problem = apply(view)
        if problem is None:
            view.revision += 1
            view.handled = [*view.handled, *([key] if key else [])][-MAX_HANDLED:]
            store.save(STATE, state.model_dump(mode="json"))
        return problem


__all__ = ["STALE", "STATE", "VIEW", "change", "profile", "read"]
