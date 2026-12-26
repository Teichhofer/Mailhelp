"""Schreibfreier IMAP-Adapter (BODY.PEEK verändert \\Seen nicht)."""
from __future__ import annotations

import base64
import binascii
import imaplib
import re
import time
import traceback
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any, Protocol, TypeVar, cast

from ..config.policies import account_id as account_id
from ..external.contracts import AccessTokenProvider, OAuthTokenError
from ..external.hosted_oauth import HostedAuthClient, HostedTokenProvider
from ..llm.adapter import RetryPolicy
from ..logging import EventLogger, NullLogger

if TYPE_CHECKING:
    from ..config import ImapCredentials, MailboxSettings
    from ..config.target_settings import HostedAuthSettings

T = TypeVar("T")


class ImapTokenProvider(AccessTokenProvider, Protocol):
    def close(self) -> None: ...


@dataclass(frozen=True)
class FetchedMail:
    folder: str
    uidvalidity: int
    uid: int
    raw: bytes
    account_id: str = "0" * 24
    received_at: datetime = datetime.min.replace(tzinfo=UTC)
    # IServ stops downloading oversized files; retain their metadata for local review.
    oversized_attachments: tuple[tuple[str, str, int], ...] = ()


@dataclass(frozen=True)
class MailCandidate:
    """Body-free message identity used for mailbox-wide ordering."""

    folder: str
    uidvalidity: int
    uid: int
    account_id: str
    received_at: datetime


@dataclass(frozen=True)
class ListedMailbox:
    """A validated LIST entry and its provider-independent standard role."""

    name: str
    flags: frozenset[str]
    role: str | None = None


_SPECIAL_USE_ROLES = {
    "\\inbox": "inbox", "\\drafts": "drafts", "\\sent": "sent",
    "\\junk": "junk", "\\trash": "trash",
}


class UIDValidityChanged(RuntimeError):
    """Report a new UID generation before any message body is fetched."""

    def __init__(self, folder: str, previous: int, current: int) -> None:
        super().__init__(f"IMAP-UIDVALIDITY hat sich geändert: {folder}")
        self.previous = previous
        self.current = current


class ImapLoginRejected(RuntimeError):
    """6.1: the server refused the login (wrong user, password or IMAP not enabled)."""


class MessageNotFound(RuntimeError):
    """The exact UID is absent in the expected, rechecked mailbox generation."""

    def __init__(self) -> None:
        super().__init__("IMAP-Nachricht nicht mehr vorhanden")


class StartTlsFailed(RuntimeError):
    """6.1: the server did not switch the connection to TLS."""


class FolderNotReadable(RuntimeError):
    """Identify a configured mailbox that the server cannot select read-only."""

    def __init__(self, folder: str) -> None:
        super().__init__(f"IMAP-Ordner nicht lesbar: {folder}")
        self.folder = folder


def _decode_mailbox_name(value: bytes) -> str:
    """Decode an IMAP LIST mailbox name, including legacy modified UTF-7."""
    if any(byte > 127 for byte in value):
        try:
            return value.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise RuntimeError("IMAP-LIST lieferte einen ungültigen Ordnernamen") from exc
    result: list[str] = []
    position = 0
    while position < len(value):
        marker = value.find(b"&", position)
        if marker < 0:
            result.append(value[position:].decode("ascii"))
            break
        result.append(value[position:marker].decode("ascii"))
        end = value.find(b"-", marker)
        if end < 0:
            raise RuntimeError("IMAP-LIST lieferte einen ungültigen Ordnernamen")
        encoded = value[marker + 1:end]
        if not encoded:
            result.append("&")
        else:
            padded = encoded.replace(b",", b"/") + b"=" * (-len(encoded) % 4)
            try:
                result.append(base64.b64decode(padded, validate=True).decode("utf-16-be"))
            except (binascii.Error, UnicodeDecodeError) as exc:
                raise RuntimeError("IMAP-LIST lieferte einen ungültigen Ordnernamen") from exc
        position = end + 1
    name = "".join(result)
    if not name.strip() or "\x00" in name or any(ord(character) < 32 for character in name):
        raise RuntimeError("IMAP-LIST lieferte einen ungültigen Ordnernamen")
    return name


def _encode_mailbox_name(value: str) -> bytes:
    """Encode a Unicode mailbox name using IMAP's modified UTF-7."""
    result = bytearray()
    non_ascii: list[str] = []

    def flush() -> None:
        if not non_ascii:
            return
        encoded = base64.b64encode("".join(non_ascii).encode("utf-16-be"))
        result.extend(b"&" + encoded.rstrip(b"=").replace(b"/", b",") + b"-")
        non_ascii.clear()

    for character in value:
        codepoint = ord(character)
        if 0x20 <= codepoint <= 0x7e:
            flush()
            result.extend(b"&-" if character == "&" else character.encode("ascii"))
        else:
            non_ascii.append(character)
    flush()
    return bytes(result)


def mailbox_argument(folder: str) -> str | bytes:
    """Return an atom or safely quoted wire value for an IMAP mailbox command."""
    if not folder or any(ord(character) < 32 or ord(character) == 127
                         for character in folder):
        raise ValueError("IMAP-Ordnername enthält ungültige Steuerzeichen")
    if folder.isascii() and not any(character in ' (){%*"\\]' for character in folder):
        return folder
    encoded = _encode_mailbox_name(folder)
    return b'"' + encoded.replace(b"\\", b"\\\\").replace(b'"', b'\\"') + b'"'


def _list_mailbox_name(item: object) -> ListedMailbox | None:
    """Extract a selectable mailbox from one conventional LIST response."""
    if not isinstance(item, bytes):
        raise RuntimeError("IMAP-LIST-Antwort ist strukturell unbrauchbar")
    match = re.fullmatch(
        rb'\(([^)]*)\)\s+(?:NIL|"(?:[^"\\]|\\.)*")\s+(.+)', item
    )
    if match is None:
        raise RuntimeError("IMAP-LIST-Antwort ist strukturell unbrauchbar")
    raw_flags = match.group(1).split()
    if any(re.fullmatch(rb"(?:\\)?[A-Za-z0-9]+", flag) is None for flag in raw_flags):
        raise RuntimeError("IMAP-LIST-Antwort enthält ungültige Flags")
    flags = frozenset(flag.decode("ascii") for flag in raw_flags)
    normalized_flags = {flag.lower() for flag in flags}
    if "\\noselect" in normalized_flags:
        return None
    mailbox = match.group(2)
    if mailbox.startswith(b'"'):
        if len(mailbox) < 2 or not mailbox.endswith(b'"'):
            raise RuntimeError("IMAP-LIST-Antwort ist strukturell unbrauchbar")
        mailbox = re.sub(rb'\\([\\"])', rb'\1', mailbox[1:-1])
        if b"\\" in mailbox:
            raise RuntimeError("IMAP-LIST-Antwort ist strukturell unbrauchbar")
    elif any(character in mailbox for character in b' (){%*"\\'):
        raise RuntimeError("IMAP-LIST-Antwort ist strukturell unbrauchbar")
    name = _decode_mailbox_name(mailbox)
    roles = {_SPECIAL_USE_ROLES[flag] for flag in normalized_flags
             if flag in _SPECIAL_USE_ROLES}
    if len(roles) > 1:
        raise RuntimeError("IMAP-LIST-Antwort enthält widersprüchliche Special-Use-Flags")
    return ListedMailbox(name, flags, next(iter(roles), None))


def _fetched_mail(folder: str, uidvalidity: int, uid: int, data: object,
                  mailbox: str) -> FetchedMail:
    """Validate the deliberately combined FETCH response without trusting its shape."""
    if not isinstance(data, list):
        raise RuntimeError(f"IMAP-Abruf fehlgeschlagen: UID {uid}")
    item = next((part for part in data if isinstance(part, tuple) and len(part) >= 2), None)
    if item is None or not isinstance(item[0], bytes) or not isinstance(item[1], bytes):
        raise RuntimeError(f"IMAP-Abruf fehlgeschlagen: UID {uid}")
    match = re.search(rb'\bINTERNALDATE\s+"([^"]+)"', item[0], re.IGNORECASE)
    if match is None:
        raise RuntimeError(f"IMAP lieferte kein gültiges INTERNALDATE: UID {uid}")
    try:
        received_at = datetime.strptime(match.group(1).decode("ascii"), "%d-%b-%Y %H:%M:%S %z")
    except (UnicodeDecodeError, ValueError) as exc:
        raise RuntimeError(f"IMAP lieferte kein gültiges INTERNALDATE: UID {uid}") from exc
    return FetchedMail(folder, uidvalidity, uid, item[1], mailbox, received_at)


def _uid_and_date(metadata: bytes) -> tuple[int, datetime]:
    """UID and receive time of one ``(UID INTERNALDATE)`` response item."""
    uid_match = re.search(rb'\bUID\s+(\d+)\b', metadata, re.IGNORECASE)
    match = re.search(rb'\bINTERNALDATE\s+"([^"]+)"', metadata, re.IGNORECASE)
    if uid_match is None or match is None:
        raise RuntimeError("IMAP-INTERNALDATE-Antwort leer oder strukturell unbrauchbar")
    try:
        received_at = datetime.strptime(match.group(1).decode("ascii"), "%d-%b-%Y %H:%M:%S %z")
    except (UnicodeDecodeError, ValueError) as exc:
        raise RuntimeError("IMAP lieferte ungültigen INTERNALDATE-Datumswert") from exc
    return int(uid_match.group(1)), received_at


def reader_arguments(mailbox: MailboxSettings, credentials: ImapCredentials,
                     hosted_auth: HostedAuthSettings | None = None
                     ) -> tuple[tuple[str, int, str, str], dict[str, Any]]:
    """Connection arguments of :class:`ImapReader` for one configured mailbox (3.1)."""
    address = (mailbox.host, mailbox.port, credentials.username, credentials.password.get_secret_value())
    options: dict[str, Any] = {"factory": imaplib.IMAP4_SSL if mailbox.connection_mode == "ssl" else imaplib.IMAP4,
                               "starttls": mailbox.connection_mode == "starttls"}
    if mailbox.auth_method != "password":
        if hosted_auth is None or not hosted_auth.enabled:
            raise ValueError("Postfach-OAuth benötigt den konfigurierten Anmeldedienst")
        options["token_provider"] = HostedTokenProvider(HostedAuthClient(hosted_auth), mailbox.oauth_connection,
                                                        purpose=mailbox.auth_method)
    return address, options


def mailbox_account_id(mailbox: MailboxSettings, credentials: ImapCredentials) -> str:
    return account_id(mailbox.host, mailbox.port, credentials.username)


@dataclass(frozen=True)
class ReadOptions:
    """Retry and batching policy, independent of authentication and transport."""

    policy: RetryPolicy | None = None
    batch_size: int = 25
    logger: EventLogger | None = field(default=None, repr=False)


DEFAULT_READ_OPTIONS = ReadOptions()


class ImapReader:
    def __init__(self, host: str, port: int, username: str, password: str, timeout: float = 30,
                 factory: Callable[..., imaplib.IMAP4] = imaplib.IMAP4_SSL,
                 starttls: bool = False,
                 options: ReadOptions = DEFAULT_READ_OPTIONS,
                 token_provider: ImapTokenProvider | None = None) -> None:
        # Connection material deliberately remains in memory only.  In
        # particular it is never included in events or persistent state.
        self._host, self._port = host, port
        self._token_provider = token_provider
        if token_provider is not None and (port != 993 or host not in {"imap.gmail.com", "outlook.office365.com"}
                                            or any(char in username for char in "\x00\x01\r\n")):
            token_provider.close()
            raise ValueError("Unsicheres OAuth-Ziel oder ungültige Anmeldekennung")
        self._username, self._password = username, password
        self._timeout, self._factory, self._starttls = timeout, factory, starttls
        self.policy = options.policy or RetryPolicy(2, 1, 4, lambda _delay: False)
        self.logger = options.logger or NullLogger()
        self.batch_size = options.batch_size
        self._reconnect_required = False
        try:
            self.connection = self._connect()
        except BaseException:
            if token_provider is not None:
                token_provider.close()
            raise
        self.account_id = account_id(host, port, username)
        self.last_uidvalidity: int | None = None
        self.inventory: tuple[int, set[int], set[int]] | None = None
        try:
            self._authenticate()
        except BaseException:
            self.close()
            raise

    # imaplib accepts the quoted bytes form of a mailbox and None as search charset at
    # runtime; its type stubs only declare str. These two calls carry that difference.
    def _select(self, folder: str) -> tuple[str, list[Any]]:
        return cast(Any, self.connection).select(mailbox_argument(folder), readonly=True)

    def _uid(self, command: str, *args: str | bytes | None) -> tuple[str, list[Any]]:
        return cast(Any, self.connection).uid(command, *args)

    def _connect(self) -> imaplib.IMAP4:
        return self._factory(self._host, self._port, timeout=self._timeout)

    def _authenticate(self) -> None:
        if self._starttls:
            status, _ = self.connection.starttls()
            if status != "OK":
                raise StartTlsFailed("IMAP STARTTLS fehlgeschlagen")
        try:
            if self._token_provider is None:
                self.connection.login(self._username, self._password)
            else:
                self.connection.debug = 0
                token = self._token_provider.access_token()
                if not token or any(char in token for char in "\x00\x01\r\n"):
                    raise ImapLoginRejected("Ungültiger OAuth-Token")
                payload = f"user={self._username}\x01auth=Bearer {token}\x01\x01".encode()
                self.connection.authenticate("XOAUTH2", lambda challenge: payload if not challenge else b"")
        except OAuthTokenError:
            raise ImapLoginRejected(
                "IMAP-Anmeldung vom Server abgelehnt. OAuth-Postfachzugang erneut verbinden."
            ) from None
        except imaplib.IMAP4.error:
            raise ImapLoginRejected(
                "IMAP-Anmeldung vom Server abgelehnt. Die erfolgreiche "
                "Webmail-Anmeldung bestätigt den IMAP-Zugang nicht. Für genau "
                "dieses Postfach die verlangte Anmeldekennung (oft die primäre "
                "vollständige E-Mail-Adresse statt eines Alias), ein eventuell "
                "separates App-Passwort und die postfachbezogene IMAP-Freischaltung "
                "prüfen. Punkte und Bindestriche werden unverändert übertragen. "
                "Außerdem beachten: Bereits gesetzte Prozessvariablen "
                "IMAP_USERNAME/IMAP_PASSWORD überschreiben die .env-Datei"
            ) from None

    def _reconnect(self) -> None:
        self._logout()
        self.connection = self._connect()
        try:
            self._authenticate()
        except BaseException:
            self.close()
            raise

    def _operation(self, name: str, operation: Callable[[], T]) -> T:
        """Run one complete read operation, reconnecting before each retry."""
        reconnect = False

        def attempt() -> T:
            nonlocal reconnect
            if reconnect or getattr(self, "_reconnect_required", False):
                self._reconnect()
                reconnect = False
                self._reconnect_required = False
            if getattr(self.connection, "state", None) == "LOGOUT":
                raise imaplib.IMAP4.abort("IMAP connection is closed")
            return operation()

        def failed(attempt_number: int, exc: Exception) -> None:
            nonlocal reconnect
            reconnect = True
            # RetryPolicy invokes this callback only for transport/HTTP adapter
            # failures; IMAP operations do not issue HTTP requests.  Preserve
            # the reconnect requirement even after the final exhausted attempt.
            self._reconnect_required = True
            self.logger.event("WARNING", "imap", "request_retry", operation=name,
                              attempt=attempt_number, error=exc)

        return self.policy.run(attempt, on_error=failed)

    def check_access(self, folders: list[str]) -> None:
        """Verify read-only access without searching for or fetching messages."""
        return self._operation("select", lambda: self._check_access(folders))

    def _check_access(self, folders: list[str]) -> None:
        for folder in folders:
            status, _ = self._select(folder)
            if status != "OK":
                raise FolderNotReadable(folder)

    def list_folders(self) -> list[ListedMailbox]:
        """Return every mailbox advertised by the authenticated IMAP server."""
        return self._operation("list", self._list_folders)

    def _list_folders(self) -> list[ListedMailbox]:
        status, data = self.connection.list()
        if status != "OK":
            raise RuntimeError("IMAP-Ordnerliste konnte nicht geladen werden")
        folders = [folder for item in data or []
                   if (folder := _list_mailbox_name(item)) is not None]
        if len(folders) != len({folder.name for folder in folders}):
            raise RuntimeError("IMAP-Ordnerliste enthält doppelte Ordnernamen")
        return folders

    def fetch_since(self, folder: str, after_uid: int = 0,
                    expected_uidvalidity: int | None = None,
                    max_count: int | None = None,
                    completed_uid_ranges: tuple[tuple[int, int], ...] = ()) -> list[FetchedMail]:
        started = time.perf_counter()
        self.logger.event("INFO", "imap", "request_started", folder=folder, after_uid=after_uid)
        try:
            result = self._operation("uid_fetch_batch", lambda: self._fetch_since(
                folder, after_uid, expected_uidvalidity, max_count,
                completed_uid_ranges))
        except Exception as exc:
            self.logger.event("ERROR", "imap", "request_failed", folder=folder, error=exc,
                              stacktrace=traceback.format_exc(),
                              duration_ms=round((time.perf_counter()-started)*1000, 3))
            raise
        self.logger.event("INFO", "imap", "request_completed", folder=folder, count=len(result),
                          duration_ms=round((time.perf_counter()-started)*1000, 3))
        return result

    def fetch_uid(self, folder: str, uid: int, expected_uidvalidity: int) -> FetchedMail:
        """Load one known message without setting ``\\Seen``."""
        started = time.perf_counter()
        message = self._operation("uid_fetch", lambda: self._fetch_uid(
            folder, uid, expected_uidvalidity))
        self.logger.event("INFO", "imap", "uid_loaded", duration_ms=(time.perf_counter() - started) * 1000,
                          size_bytes=len(message.raw))
        return message

    def _fetch_uid(self, folder: str, uid: int, expected_uidvalidity: int) -> FetchedMail:
        status, _data = self._select(folder)
        if status != "OK": raise FolderNotReadable(folder)
        status, validity = self.connection.response("UIDVALIDITY")
        if status != "UIDVALIDITY" or not validity: raise RuntimeError("IMAP lieferte keine UIDVALIDITY")
        uidvalidity = int(validity[0])
        self.last_uidvalidity = uidvalidity
        if uidvalidity != expected_uidvalidity:
            raise UIDValidityChanged(folder, expected_uidvalidity, uidvalidity)
        status, body = self._uid("fetch", str(uid).encode(), "(BODY.PEEK[] INTERNALDATE)")
        if status != "OK":
            raise RuntimeError(f"IMAP-Abruf fehlgeschlagen: UID {uid}")
        try:
            return _fetched_mail(folder, uidvalidity, uid, body, self.account_id)
        except RuntimeError:
            # A malformed FETCH is not evidence of deletion. Verify the exact
            # identity, and reject generation changes before AND after SEARCH.
            self._select_generation(folder, expected_uidvalidity)
            search_status, matches = self._uid("search", None, "UID", str(uid))
            self._select_generation(folder, expected_uidvalidity)
            if search_status == "OK" and matches == [b""]:
                raise MessageNotFound() from None
            raise

    def discover_since(self, folder: str, after_uid: int = 0,
                       expected_uidvalidity: int | None = None,
                       completed_uid_ranges: tuple[tuple[int, int], ...] = (),
                       max_count: int | None = None,
                       historical_start: datetime | None = None) -> list[MailCandidate]:
        """Discover a bounded, body-free newest window for mailbox-wide ordering."""
        return self._operation("uid_search", lambda: self._discover_since(
            folder, after_uid, expected_uidvalidity, completed_uid_ranges,
            max_count, historical_start))

    def _discover_since(self, folder: str, after_uid: int = 0,
                        expected_uidvalidity: int | None = None,
                        completed_uid_ranges: tuple[tuple[int, int], ...] = (),
                        max_count: int | None = None,
                        historical_start: datetime | None = None) -> list[MailCandidate]:
        uidvalidity = self._select_generation(folder, expected_uidvalidity)
        tokens = self._search_uids(after_uid, historical_start)
        available = [token for token in tokens
                     if not any(start <= int(token) <= end
                                for start, end in completed_uid_ranges)]
        self.inventory = uidvalidity, set(map(int, tokens)), set(map(int, available))
        if max_count is not None and max_count < 0:
            raise ValueError("max_count darf nicht negativ sein")
        selected = available if max_count is None else available[-max_count:] if max_count else []
        if not selected:
            self.logger.event("INFO", "imap", "messages_discovered", folder=folder, account_id=self.account_id,
                              available_count=len(available), batch_count=0,
                              historical_excluded_count=0)
            return []
        candidates = [MailCandidate(folder, uidvalidity, uid, self.account_id, received_at)
                      for uid, received_at in self._internal_dates(selected)
                      if historical_start is None or received_at >= historical_start]
        self.logger.event("INFO", "imap", "messages_discovered", folder=folder, account_id=self.account_id,
                          available_count=len(available), batch_count=len(candidates),
                          historical_excluded_count=len(selected) - len(candidates))
        return candidates

    def _select_generation(self, folder: str, expected_uidvalidity: int | None) -> int:
        """Select read-only and return the UID generation; a changed one is reported, never mixed."""
        status, _data = self._select(folder)
        if status != "OK":
            raise FolderNotReadable(folder)
        status, validity = self.connection.response("UIDVALIDITY")
        if status != "UIDVALIDITY" or not validity:
            raise RuntimeError("IMAP lieferte keine UIDVALIDITY")
        uidvalidity = int(validity[0])
        self.last_uidvalidity = uidvalidity
        if expected_uidvalidity is not None and expected_uidvalidity != uidvalidity:
            raise UIDValidityChanged(folder, expected_uidvalidity, uidvalidity)
        return uidvalidity

    def _search_uids(self, after_uid: int, historical_start: datetime | None) -> list[bytes]:
        search: list[str] = [f"UID {after_uid + 1}:*"]
        if historical_start is not None:
            # SEARCH has day precision.  Include the preceding UTC day and apply
            # the configured instant exactly to the returned INTERNALDATE values.
            since = (historical_start.astimezone(UTC) - timedelta(days=1))
            search.extend(("SINCE", since.strftime("%d-%b-%Y")))
        status, matches = self._uid("search", None, *search)
        if status != "OK":
            raise RuntimeError("IMAP-Suche fehlgeschlagen")
        # RFC 3501: x:* also includes the highest assigned UID when x is
        # larger than it. Enforce our exclusive boundary before any FETCH.
        return [token for token in matches[0].split() if int(token) > after_uid] if matches else []

    def _internal_dates(self, selected: list[bytes]) -> list[tuple[int, datetime]]:
        """UID and INTERNALDATE of exactly the selected messages, in one sequence-set FETCH.

        One sequence-set FETCH replaces one request per UID.  Only the newest
        per-folder window needed for a global N-result can contribute to it.
        """
        status, data = self._uid("fetch", b",".join(selected), "(UID INTERNALDATE)")
        if status != "OK":
            raise RuntimeError(f"IMAP-INTERNALDATE-Abruf abgelehnt: {status}")
        metadata_items = [part[0] if isinstance(part, tuple) and part else part
                          for part in data or []]
        selected_uids = {int(token) for token in selected}
        result: list[tuple[int, datetime]] = []
        returned: set[int] = set()
        for metadata in metadata_items:
            if not isinstance(metadata, bytes) or metadata.strip() == b")":
                continue
            uid, received_at = _uid_and_date(metadata)
            if uid not in selected_uids or uid in returned:
                raise RuntimeError("IMAP-INTERNALDATE-Antwort leer oder strukturell unbrauchbar")
            returned.add(uid)
            result.append((uid, received_at))
        if returned != selected_uids:
            raise RuntimeError("IMAP-INTERNALDATE-Antwort leer oder strukturell unbrauchbar")
        return result

    def determine_start_uid(self, folder: str, start: datetime) -> int:
        """Resolve an absolute historical boundary once, without changing flags."""
        return self._operation("historical_boundary", lambda: self._determine_start_uid(folder, start))

    def _determine_start_uid(self, folder: str, start: datetime) -> int:
        status, _ = self._select(folder)
        if status != "OK": raise FolderNotReadable(folder)
        status, validity = self.connection.response("UIDVALIDITY")
        if status != "UIDVALIDITY" or not validity: raise RuntimeError("IMAP lieferte keine UIDVALIDITY")
        self.last_uidvalidity = int(validity[0])
        # IMAP SEARCH only has day precision. Search one day early and inspect
        # INTERNALDATE so the configured instant remains exact and timezone-safe.
        utc_start = start.astimezone(UTC)
        since = (utc_start - timedelta(days=1)).strftime("%d-%b-%Y")
        status, matches = self._uid("search", None, "SINCE", since)
        if status != "OK": raise RuntimeError("IMAP-Suche nach Startgrenze fehlgeschlagen")
        candidates = matches[0].split() if matches else []
        for token in candidates:
            status, data = self._uid("fetch", token, "(INTERNALDATE)")
            if status != "OK":
                raise RuntimeError(f"IMAP-INTERNALDATE-Abruf abgelehnt: {status}")
            metadata = []
            for part in data or []:
                candidate = part[0] if isinstance(part, tuple) and part else part
                if isinstance(candidate, bytes) and candidate.strip() != b")":
                    metadata.append(candidate)
            match = next((found for item in metadata
                          if (found := re.search(
                              rb'\bINTERNALDATE\s+"([^"]*)"', item,
                              re.IGNORECASE)) is not None), None)
            if match is None:
                raise RuntimeError(
                    "IMAP-INTERNALDATE-Antwort leer oder strukturell unbrauchbar")
            try:
                instant = datetime.strptime(match.group(1).decode("ascii"), "%d-%b-%Y %H:%M:%S %z")
            except (UnicodeDecodeError, ValueError) as exc:
                raise RuntimeError("IMAP lieferte ungültigen INTERNALDATE-Datumswert") from exc
            if instant >= utc_start:
                return max(0, int(token) - 1)
        status, all_matches = self._uid("search", None, "ALL")
        if status != "OK": raise RuntimeError("IMAP-Suche fehlgeschlagen")
        all_uids = all_matches[0].split() if all_matches else []
        return int(all_uids[-1]) if all_uids else 0

    def _fetch_since(self, folder: str, after_uid: int,
                     expected_uidvalidity: int | None,
                     max_count: int | None,
                     completed_uid_ranges: tuple[tuple[int, int], ...] = ()) -> list[FetchedMail]:
        status, data = self._select(folder)
        if status != "OK": raise FolderNotReadable(folder)
        status, validity = self.connection.response("UIDVALIDITY")
        if status != "UIDVALIDITY" or not validity: raise RuntimeError("IMAP lieferte keine UIDVALIDITY")
        uidvalidity = int(validity[0])
        self.last_uidvalidity = uidvalidity
        if expected_uidvalidity is not None and expected_uidvalidity != uidvalidity:
            # Do not search or fetch in a UID generation whose durable boundary
            # has not been resolved yet.  In particular, BODY.PEEK must not run.
            raise UIDValidityChanged(folder, expected_uidvalidity, uidvalidity)
        tokens = self._search_uids(after_uid, None)
        def completed(uid: int) -> bool:
            return any(start <= uid <= end for start, end in completed_uid_ranges)
        available = [token for token in reversed(tokens) if not completed(int(token))]
        # ``max_count`` is the explicit budget of a bounded one-off run.  It
        # deliberately replaces the regular polling batch size so operators
        # can use ``--max-mails`` to test more than one normal batch at once.
        fetch_count = self.batch_size if max_count is None else max_count
        selected = available[:fetch_count]
        self.logger.event("INFO", "imap", "messages_discovered", folder=folder, account_id=self.account_id,
                          available_count=len(available), batch_count=len(selected))
        result = []
        for token in selected:
            uid = int(token)
            started = time.perf_counter()
            status, body = self._uid("fetch", token, "(BODY.PEEK[] INTERNALDATE)")
            if status != "OK": raise RuntimeError(f"IMAP-Abruf fehlgeschlagen: UID {uid}")
            result.append(_fetched_mail(folder, uidvalidity, uid, body, self.account_id))
            self.logger.event("INFO", "imap", "message_fetched", folder=folder, uid=uid,
                              batch_index=len(result), batch_count=len(selected), size_bytes=len(result[-1].raw),
                              duration_ms=(time.perf_counter() - started) * 1000)
        return result

    def close(self) -> None:
        self._logout()
        if self._token_provider is not None:
            self._token_provider.close()

    def _logout(self) -> None:
        """Log out without turning an already broken transport into a run failure."""
        try:
            self.connection.logout()
        except (imaplib.IMAP4.abort, OSError) as exc:
            # LOGOUT is only best-effort once TLS/the socket has already failed.
            # In particular, do not mask a successful run (or an exception from
            # construction) with imaplib's follow-up ``socket error`` abort.
            self.logger.event("WARNING", "imap", "logout_failed", error_class=type(exc).__name__)
