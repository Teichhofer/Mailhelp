"""Operator commands of the central OAuth service: ``python -m inboxstride_auth <command>``.

Paths come from the environment, so no secret is ever part of a command line or a log:
``INBOXSTRIDE_AUTH_STATE`` (state directory), ``INBOXSTRIDE_AUTH_KEY`` (secret key file outside it),
``INBOXSTRIDE_AUTH_LOG`` (JSONL event log), ``INBOXSTRIDE_AUTH_PUBLIC`` / ``INBOXSTRIDE_AUTH_INTERNAL``
(``host:port``) and ``INBOXSTRIDE_AUTH_TLS_CERT`` / ``_TLS_KEY`` / ``_TLS_CA`` for the internal mTLS side.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from .ca import create_ca, fingerprint, issue
from .google import Client, GoogleTokens
from .http_api import serve, server_context
from .microsoft import MicrosoftTokens
from .models import MAIL_SCOPES, AuthState, Instance
from .notion import NotionTokens
from .secret_store import SecretStore, create_key
from .service import AuthService, register_instance
from .state_file import StateFile


def _env(name: str, environ: dict[str, str]) -> str:
    value = environ.get(name, "")
    if not value:
        raise SystemExit(f"{name} fehlt")
    return value


def _address(value: str) -> tuple[str, int]:
    host, _, port = value.rpartition(":")
    return host, int(port)


def event_log(path: Path) -> Callable[[str, dict[str, Any]], None]:
    """Content-free JSONL events (state changes and safe reasons only)."""
    lock = threading.Lock()

    def write(event: str, context: dict[str, Any]) -> None:
        record = {"timestamp": datetime.now(UTC).isoformat(), "event": event, **context}
        with lock, path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    return write


def public_origin(environ: dict[str, str]) -> str:
    origin = environ.get("INBOXSTRIDE_AUTH_PUBLIC_URL", "https://auth.inboxstride.de").rstrip("/")
    parts = urlsplit(origin)
    local_http = parts.scheme == "http" and parts.hostname in {"localhost", "127.0.0.1"}
    if (not parts.hostname or parts.username or parts.password or parts.path or parts.query or parts.fragment
            or (parts.scheme != "https" and not local_http)):
        raise ValueError("Invalid public auth origin")
    return origin


def build(environ: dict[str, str]) -> AuthService:
    state_dir = Path(_env("INBOXSTRIDE_AUTH_STATE", environ))
    store = SecretStore(state_dir, Path(_env("INBOXSTRIDE_AUTH_KEY", environ)))
    client_id, client_secret = store.get("client:id"), store.get("client:secret")
    microsoft_id, microsoft_secret = store.get("microsoft:id"), store.get("microsoft:secret")
    notion_id, notion_secret = store.get("notion:id"), store.get("notion:secret")
    if (not client_id or not client_secret) and (
            (not microsoft_id or not microsoft_secret) and (not notion_id or not notion_secret)
            or environ.get("INBOXSTRIDE_AUTH_GMAIL_ENABLED") == "1"):
        raise SystemExit("Google-Client fehlt; zuerst 'set-client' ausführen")
    origin = public_origin(environ)
    google = GoogleTokens(Client(client_id or "", client_secret or "", origin + "/auth/google/callback"))
    mail: dict[str, GoogleTokens] = {}
    if environ.get("INBOXSTRIDE_AUTH_GMAIL_ENABLED") == "1":
        mail["gmail"] = google
    if microsoft_id and microsoft_secret:
        ms_client = Client(microsoft_id, microsoft_secret, origin + "/auth/microsoft/callback")
        tenant = store.get("microsoft:tenant") or "common"
        mail["microsoft"] = MicrosoftTokens(ms_client, tenant)
        if environ.get("INBOXSTRIDE_AUTH_MICROSOFT_TARGETS_ENABLED") == "1":
            mail["microsoft_targets"] = MicrosoftTokens(ms_client, tenant, scopes=MAIL_SCOPES["microsoft_targets"])
    if notion_id and notion_secret:
        mail["notion"] = NotionTokens(Client(notion_id, notion_secret, origin + "/auth/notion/callback"))
    return AuthService(StateFile(state_dir), store, google, mail_providers=mail)


def set_notion_client(environ: dict[str, str], client_file: Path) -> None:
    """Import the registered Notion OAuth application from a private file."""
    data = json.loads(client_file.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or any(not isinstance(data.get(key), str) or not data[key]
                                         for key in ("client_id", "client_secret")):
        raise ValueError("Missing Notion client")
    client = Client(data["client_id"], data["client_secret"], public_origin(environ) + "/auth/notion/callback")
    NotionTokens(client).close()
    store = SecretStore(Path(_env("INBOXSTRIDE_AUTH_STATE", environ)), Path(_env("INBOXSTRIDE_AUTH_KEY", environ)))
    store.put("notion:id", client.client_id)
    store.put("notion:secret", client.client_secret)
    states = StateFile(Path(_env("INBOXSTRIDE_AUTH_STATE", environ)))
    states.update(lambda state: state.model_copy(update={"client_revision": state.client_revision + 1}))


def set_mail_client(environ: dict[str, str], client_file: Path) -> None:
    """Import the separately registered Microsoft IMAP application from a private file."""
    data = json.loads(client_file.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or any(not isinstance(data.get(key), str) or not data[key]
                                         for key in ("client_id", "client_secret")):
        raise ValueError("Missing Microsoft client")
    client = Client(data["client_id"], data["client_secret"], public_origin(environ) + "/auth/microsoft/callback")
    tenant = data.get("tenant", "common")
    probe = MicrosoftTokens(client, tenant)
    probe.close()
    store = SecretStore(Path(_env("INBOXSTRIDE_AUTH_STATE", environ)),
                        Path(_env("INBOXSTRIDE_AUTH_KEY", environ)))
    for key, value in (("id", client.client_id), ("secret", client.client_secret), ("tenant", tenant)):
        store.put("microsoft:" + key, value)
    states = StateFile(Path(_env("INBOXSTRIDE_AUTH_STATE", environ)))
    states.update(lambda state: state.model_copy(update={"client_revision": state.client_revision + 1}))


def set_client(environ: dict[str, str], client_file: Path) -> int:
    """Take client id and secret from Google's JSON file; a new client invalidates open sign-ins."""
    data = json.loads(client_file.read_text(encoding="utf-8")).get("web", {})
    if not data.get("client_id") or not data.get("client_secret"):
        raise SystemExit("Datei enthält keinen Webanwendungsclient")
    state_dir = Path(_env("INBOXSTRIDE_AUTH_STATE", environ))
    store = SecretStore(state_dir, Path(_env("INBOXSTRIDE_AUTH_KEY", environ)))
    store.put("client:id", data["client_id"])
    store.put("client:secret", data["client_secret"])

    def change(state: AuthState) -> AuthState:
        return state.model_copy(update={"client_revision": state.client_revision + 1})
    return StateFile(state_dir).update(change).client_revision


def disable_instance(environ: dict[str, str], instance_id: str) -> int:
    """Block an instance and end every access it holds (9.3, removal of a trial).

    Its certificate no longer authenticates; refresh tokens of its connections are deleted, the grants at
    Google, Microsoft or Notion stay with the user. Returns the number of ended accesses; repeatable.
    """
    state_dir = Path(_env("INBOXSTRIDE_AUTH_STATE", environ))
    store = SecretStore(state_dir, Path(_env("INBOXSTRIDE_AUTH_KEY", environ)))
    states = StateFile(state_dir)
    if instance_id not in states.read().instances:
        raise SystemExit(f"Instanz {instance_id} ist nicht registriert")
    ended: list[str] = []

    def change(state: AuthState) -> AuthState:
        ended.clear()
        connections = dict(state.connections)
        for key, item in state.connections.items():
            if item.instance == instance_id and item.status != "disconnected":
                connections[key] = item.model_copy(update={"status": "disconnected"})
                ended.append(item.secret)
        instance = state.instances[instance_id].model_copy(update={"enabled": False})
        return state.model_copy(update={"instances": {**state.instances, instance_id: instance},
                                        "connections": connections})
    states.update(change)
    for secret in ended:
        store.delete(secret)
    return len(ended)


def main(argv: Sequence[str] | None = None, environ: dict[str, str] | None = None,
         wait: Callable[[], object] | None = None) -> int:
    environ = dict(os.environ) if environ is None else environ
    parser = argparse.ArgumentParser(prog="python -m inboxstride_auth")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("create-key", help="Schlüsseldatei anlegen (INBOXSTRIDE_AUTH_KEY)")
    ca = commands.add_parser("ca-init", help="Interne CA anlegen")
    ca.add_argument("directory", type=Path)
    cert = commands.add_parser("issue", help="Server- oder Instanzzertifikat ausstellen")
    cert.add_argument("ca", type=Path)
    cert.add_argument("out", type=Path)
    cert.add_argument("name")
    cert.add_argument("--server", action="store_true")
    register = commands.add_parser("register", help="Instanz registrieren oder ersetzen")
    register.add_argument("id")
    register.add_argument("host")
    register.add_argument("certificate", type=Path)
    block = commands.add_parser("disable", help="Instanz sperren (widerruft ihr Zertifikat sofort) und ihre "
                                                "Verbindungen trennen")
    block.add_argument("id")
    client = commands.add_parser("set-client", help="Google-Webanwendungsclient aus JSON übernehmen")
    mail_client = commands.add_parser("set-mail-client", help="Microsoft-IMAP-Client aus privater JSON übernehmen")
    notion_client = commands.add_parser("set-notion-client", help="Notion-OAuth-Client aus privater JSON übernehmen")
    mail_client.add_argument("file", type=Path)
    notion_client.add_argument("file", type=Path)
    client.add_argument("file", type=Path)
    commands.add_parser("sweep", help="Abgelaufene Aufträge beenden")
    commands.add_parser("serve", help="Öffentlichen Callback und interne mTLS-Schnittstelle starten")
    args = parser.parse_args(argv)
    if args.command == "create-key":
        create_key(Path(_env("INBOXSTRIDE_AUTH_KEY", environ)))
    elif args.command == "ca-init":
        print(create_ca(args.directory))
    elif args.command == "issue":
        print(issue(args.ca, args.out, args.name, server=args.server))
    elif args.command == "register":
        register_instance(StateFile(Path(_env("INBOXSTRIDE_AUTH_STATE", environ))),
                          Instance(id=args.id, host=args.host, certificate=fingerprint(args.certificate.read_bytes())))
    elif args.command == "disable":
        print(f"Instanz {args.id} gesperrt, {disable_instance(environ, args.id)} Verbindung(en) getrennt")
    elif args.command == "set-client":
        print(f"Clientrevision {set_client(environ, args.file)}")
    elif args.command == "set-mail-client":
        set_mail_client(environ, args.file)
        print("Microsoft-IMAP-Client gespeichert")
    elif args.command == "set-notion-client":
        set_notion_client(environ, args.file)
        print("Notion-OAuth-Client gespeichert")
    elif args.command == "sweep":
        print(build(environ).sweep())
    else:
        service = build(environ)
        log = event_log(Path(_env("INBOXSTRIDE_AUTH_LOG", environ)))
        context = server_context(_env("INBOXSTRIDE_AUTH_TLS_CERT", environ), _env("INBOXSTRIDE_AUTH_TLS_KEY", environ),
                                 _env("INBOXSTRIDE_AUTH_TLS_CA", environ))
        servers = [serve(service, _address(_env("INBOXSTRIDE_AUTH_PUBLIC", environ)), log),
                   serve(service, _address(_env("INBOXSTRIDE_AUTH_INTERNAL", environ)), log, context)]
        log("service_started", {})
        try:
            (wait or threading.Event().wait)()
        finally:
            for server in servers:
                server.shutdown()
            log("service_stopped", {})
    return 0


if __name__ == "__main__":
    sys.exit(main())
