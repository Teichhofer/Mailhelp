"""10.7 (Planung 10.7): how one person wants to see Mailhelp – never what that person may do.

A profile is the owner of a self-operated instance or, in customer mode, the operator or the customer. Rights
are checked when a page is opened or shown, whatever a profile names. Unlike other states a profile keeps
fields it does not know: an earlier 10.7 version can change its part without losing what a later one stored.
"""
from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

MAX_HANDLED = 50
MAX_SEARCHES = 50
Theme = Literal["auto", "light", "dark"]
Name = Annotated[str, Field(pattern=r"^[a-z]{1,40}$")]


class SavedSearch(BaseModel):
    """10.7.4 (AP 50): a question under an own name – no hit, no count, no right."""

    model_config = ConfigDict(extra="allow")
    id: str = Field(pattern=r"^[a-f0-9]{32}$")
    name: str = Field(min_length=1, max_length=80)
    q: str = Field(default="", max_length=200)
    area: str = Field(default="", max_length=20)
    # The account of the mailbox, not its number, which another mailbox may get later.
    account: str = Field(default="", max_length=200)
    sort: str = Field(default="", max_length=20)
    # The name of a relative period, or "fest" with one or both days.
    period: str = Field(default="", max_length=20)
    first: str = Field(default="", max_length=10)
    last: str = Field(default="", max_length=10)


class ProfileView(BaseModel):
    model_config = ConfigDict(extra="allow")
    # Raised by every change; a form sends it back, so a change from another device is never overwritten.
    revision: int = Field(default=0, ge=0)
    # 10.7.0 (AP 47): "auto" follows the system.
    theme: Theme = "auto"
    # 10.7.1 (AP 48): names of the menu entries in the own order; empty for the standard menu.
    navigation: list[Name] = Field(default_factory=list, max_length=50)
    # 10.7.2 (AP 46): the cards of the start page in the own order; ``None`` for the standard, empty for none.
    cards: list[Name] | None = Field(default=None, max_length=20)
    # 10.7.5 (AP 58): the reduced view; navigation and cards above stay stored for the complete one.
    simple: bool = False
    searches: list[SavedSearch] = Field(default_factory=list, max_length=MAX_SEARCHES)
    # Idempotency keys of the latest changes: a repeated submission changes nothing.
    handled: list[str] = Field(default_factory=list, max_length=MAX_HANDLED)


class PersonalViews(BaseModel):
    model_config = ConfigDict(extra="allow")
    schema_version: Literal[1] = 1
    profiles: dict[str, ProfileView] = Field(default_factory=dict)


__all__ = ["MAX_HANDLED", "MAX_SEARCHES", "PersonalViews", "ProfileView", "SavedSearch", "Theme"]
