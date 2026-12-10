"""Short-lived customer invitations; secrets are displayed once and never persisted."""
from __future__ import annotations

import hmac
import re
import secrets
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .auth import CODE_LIFETIME, FAILURE_LIMIT, PairingLimited, PairingRefused, WebAuth

STATE = "web-invitations"


class Invitation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    digest: str
    instance: str
    expires_at: datetime
    status: Literal["pending", "used", "revoked"] = "pending"


class Invitations(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    version: int = 0
    items: list[Invitation] = Field(default_factory=list)
    receipts: dict[str, str] = Field(default_factory=dict)
    receipt_expiry: dict[str, datetime] = Field(default_factory=dict)


class CustomerInvitations:
    def __init__(self, auth: WebAuth) -> None:
        self.auth = auth

    def state(self) -> Invitations:
        return self.auth.store.load_model(STATE, Invitations, Invitations())

    def change(self, actor: str, version: int, key: str, revoke: str = "") -> str | None:
        """Return a new token once; a replay never issues another invitation."""
        auth = self.auth
        with auth.store.locked():
            if not auth.customer_mode or not auth.active(actor, operator=True):
                raise PermissionError("operator")
            if not re.fullmatch(r"[a-f0-9]{32}", key):
                raise ValueError("key")
            state = self.state()
            state.receipts = {key: value for key, value in state.receipts.items()
                              if state.receipt_expiry[key] > auth.clock()}
            state.receipt_expiry = {key: value for key, value in state.receipt_expiry.items()
                                    if key in state.receipts}
            receipt = auth._mac("invitation-request", actor + key)
            operation = revoke or "create"
            if receipt in state.receipts:
                if state.receipts[receipt] != operation:
                    raise ValueError("key conflict")
                return None
            if version != state.version:
                raise ValueError("version")
            token = None
            if revoke:
                item = next((item for item in state.items if item.id == revoke), None)
                if item is None or item.status != "pending":
                    raise ValueError("invitation")
                item.status = "revoked"
            else:
                # Bound both live invitations and receipts; expired entries need no secrets for cleanup.
                state.items = [item for item in state.items if item.expires_at > auth.clock()]
                if len(state.items) >= 20 or len(state.receipts) >= 1000:
                    raise PairingLimited("invitation limit")
                token = secrets.token_urlsafe(32)
                state.items.append(Invitation(id=secrets.token_hex(16), digest=auth._mac("invitation", token),
                                              instance=str(auth.instance), expires_at=auth.clock() + CODE_LIFETIME))
            state.version += 1
            state.receipts[receipt] = operation
            state.receipt_expiry[receipt] = auth.clock() + CODE_LIFETIME
            auth.store.save(STATE, state.model_dump(mode="json"))
            return token

    def redeem(self, token: str, device: str) -> str:
        auth = self.auth
        with auth.store.locked():
            failures = auth._pairing()
            if len(failures.failures) >= FAILURE_LIMIT:
                raise PairingLimited("invitation limit")
            state = self.state()
            digest = auth._mac("invitation", token)
            item = next((item for item in state.items if hmac.compare_digest(item.digest, digest)
                         and item.status == "pending" and item.expires_at > auth.clock()
                         and auth.customer_mode and item.instance == auth.instance), None)
            if item is None:
                failures.failures.append(auth.clock())
                auth.store.save("web-pairing", failures.model_dump(mode="json"))
                raise PairingRefused("invitation")
            # Commit consumption BEFORE creating a session. A crash can lose a login, never reuse a link.
            # The operator issues a fresh invitation after an interrupted login; rollback ignores this file.
            item.status = "used"
            state.version += 1
            auth.store.save(STATE, state.model_dump(mode="json"))
            return auth._new_session(device, "customer")
