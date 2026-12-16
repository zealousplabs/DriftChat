"""Discord desktop RPC over local IPC. No bot or embedded client secret."""

import base64
from collections import deque
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import struct
import threading
from time import monotonic
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from PySide6.QtCore import QObject, Signal
from PySide6.QtNetwork import QLocalSocket

APP_ID = "1582642643450593342"  # Public application ID for distributed builds.
REDIRECT_URI = "http://127.0.0.1:38473/callback"
SCOPES = ["rpc", "messages.read"]
HEADER = struct.Struct("<II")


class Failure(Exception):
    pass


def rpc_failure(cmd, data):
    """Display OAuth errors without dumping credentials, user data or URLs."""
    if not isinstance(data, dict):
        data = {}
    code = data.get("code", "?")
    if not str(code).isdigit():
        code = "?"
    fields = []

    def collect(value, depth=0):
        if depth > 5 or len(fields) >= 6:
            return
        if isinstance(value, dict):
            for key in (
                "error",
                "error_description",
                "description",
                "reason",
                "message",
                "oauth2_error",
                "data",
                "errors",
                "_errors",
                "scope",
                "scopes",
                "redirect_uri",
            ):
                if key in value:
                    collect(value[key], depth + 1)
        elif isinstance(value, list):
            for item in value[:5]:
                collect(item, depth + 1)
        elif isinstance(value, str):
            value = " ".join(value.split())
            if value.startswith(("{", "[")):
                try:
                    collect(json.loads(value), depth + 1)
                except ValueError:
                    pass
                return
            value = re.sub(r"https?://\S+|\S+@\S+", "[hidden]", value, flags=re.I)
            value = re.sub(
                r"(?i)\b(?:bearer|(?:access[_ ]token|refresh[_ ]token|client[_ ]secret|code|token|code_verifier|state)\s*[:=])\s*\S+",
                "[hidden]",
                value,
            )
            value = re.sub(r"[A-Za-z0-9_.-]{28,}|\d{15,}", "[hidden]", value)
            if value and value not in fields:
                fields.append(value)

    collect(data)
    details = " · ".join(fields)[:360] or "Discord supplied no additional error text."
    return Failure(f"{cmd} rejected ({code}) — {details}")


def endpoints():
    names = [f"discord-ipc-{i}" for i in range(10)]
    if os.name == "nt":
        yield from names  # QLocalSocket adds the named pipe prefix.
        return
    roots = [os.getenv(k) for k in ("XDG_RUNTIME_DIR", "TMPDIR", "TMP", "TEMP")]
    if roots[0]:
        roots.append(str(Path(roots[0]) / "app/com.discordapp.Discord"))
    for root in dict.fromkeys(roots + ["/tmp"]):
        if not root or not os.path.isabs(root):
            continue
        for name in names:
            path = Path(root) / name
            try:
                info = path.stat()
            except OSError:
                continue
            if stat.S_ISSOCK(info.st_mode) and info.st_uid == os.getuid():
                yield str(path)


def connect():
    for name in endpoints():
        pipe = QLocalSocket()
        pipe.connectToServer(name)
        if pipe.waitForConnected(350):
            return pipe
        pipe.abort()
    raise Failure("Discord desktop not found. Open Discord on this computer and retry.")


def challenge(verifier):
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


def exchange(app_id, code, verifier):
    body = urlencode(
        dict(
            client_id=app_id,
            grant_type="authorization_code",
            code=code,
            redirect_uri=REDIRECT_URI,
            code_verifier=verifier,
        )
    ).encode()
    request = Request(
        "https://discord.com/api/oauth2/token",
        data=body,
        headers={
            "User-Agent": "DriftChat/0.2.3",
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    try:
        with urlopen(request, timeout=15) as response:
            return json.load(response)["access_token"]
    except HTTPError as exc:
        try:
            details = json.loads(exc.read(8192))
        except (ValueError, OSError):
            details = {}
        if not isinstance(details, dict):
            details = {}
        raise rpc_failure(
            "OAuth exchange",
            dict(
                code=exc.code,
                error=details.get("error"),
                error_description=details.get("error_description"),
            ),
        ) from None
    except (URLError, TimeoutError):
        raise Failure("Cannot reach Discord for OAuth. Check your connection.")


def format_message(m):
    author = m.get("author") or {}
    name = (
        m.get("nick")
        or author.get("global_name")
        or author.get("username")
        or "Unknown"
    )
    body = re.sub(r"<a?:(\w+):\d+>", r":\1:", m.get("content") or "")
    return (
        name[:50],
        body.strip()[:450]
        or ("[attachment]" if m.get("attachments") else "[rich message]"),
        int(author.get("id", 0)),
    )


class RPC:
    def __init__(self, pipe, feed):
        self.pipe, self.feed = pipe, feed
        self.buffer = bytearray()
        self.active = None

    def send(self, op, payload):
        raw = json.dumps(payload).encode()
        frame = HEADER.pack(op, len(raw)) + raw
        if self.pipe.write(frame) != len(frame):
            raise Failure("Discord connection lost. Reconnect.")
        self.pipe.flush()

    def receive(self, seconds):
        deadline = monotonic() + seconds
        while not self.feed.stopping.is_set():
            if len(self.buffer) >= HEADER.size:
                op, length = HEADER.unpack_from(self.buffer)
                if length > 8 * 1024 * 1024:
                    raise Failure("Unexpected Discord frame size.")
                end = HEADER.size + length
                if len(self.buffer) >= end:
                    data = json.loads(bytes(self.buffer[HEADER.size : end]) or b"{}")
                    del self.buffer[:end]
                    if op == 2:
                        raise Failure(
                            f"Discord closed RPC ({data.get('code', '?')}). Check Application ID and access."
                        )
                    if op == 3:
                        self.send(4, data)
                        continue
                    if op == 1:
                        return data
                    continue
            remaining = deadline - monotonic()
            if remaining <= 0:
                return None
            if not self.pipe.bytesAvailable():
                self.pipe.waitForReadyRead(max(1, min(100, int(remaining * 1000))))
            if self.pipe.bytesAvailable():
                self.buffer.extend(bytes(self.pipe.readAll()))
            elif self.pipe.state() != QLocalSocket.ConnectedState:
                raise Failure("Discord desktop disconnected. Reconnect.")
        raise Failure("Disconnected")

    def event(self, frame):
        if frame.get("evt") != "MESSAGE_CREATE":
            return
        data = frame["data"]
        cid = str(data["channel_id"])
        m = data["message"]
        if cid == self.active == self.feed.selected and not m.get("blocked"):
            self.feed.pending.append((cid, format_message(m)))

    def call(self, cmd, args=None, evt=None):
        nonce = secrets.token_hex(12)
        request = dict(cmd=cmd, args=args or {}, nonce=nonce)
        if evt:
            request["evt"] = evt
        self.send(1, request)
        end = monotonic() + (120 if cmd == "AUTHORIZE" else 15)
        while True:
            frame = self.receive(end - monotonic())
            if not frame:
                raise Failure(f"{cmd} timed out. Check Discord and reconnect.")
            if frame.get("nonce") != nonce:
                self.event(frame)
                continue
            if frame.get("evt") == "ERROR":
                raise rpc_failure(cmd, frame.get("data"))
            return frame.get("data") or {}

    def login(self, app_id):
        self.send(0, dict(v=1, client_id=app_id))
        ready = self.receive(8)
        if not ready or ready.get("evt") != "READY":
            raise Failure("Discord handshake failed. Check Application ID.")
        self.feed.status.emit("Waiting for approval in Discord…")
        verifier = secrets.token_urlsafe(48)
        # Discord rejects redirect_uri on IPC. Reserve it for exchange().
        result = self.call(
            "AUTHORIZE",
            dict(
                client_id=app_id,
                scopes=SCOPES,
                response_type="code",
                code_challenge=challenge(verifier),
                code_challenge_method="S256",
            ),
        )
        self.feed.status.emit("Verifying access…")
        token = exchange(app_id, result["code"], verifier)
        if self.feed.stopping.is_set():
            raise Failure("Disconnected")
        auth = self.call("AUTHENTICATE", dict(access_token=token))
        if not set(SCOPES).issubset(auth.get("scopes", [])):
            raise Failure(
                "Discord did not grant both rpc and messages.read. Check app access."
            )
        self.feed.account = str((auth.get("user") or {}).get("id", ""))
        guilds = self.call("GET_GUILDS")["guilds"]
        self.feed.rooms.emit({str(g["id"]): g["name"] for g in guilds})

    def listen(self):
        guild = None
        while not self.feed.stopping.is_set():
            target = self.feed.guild
            cid = self.feed.selected
            if self.active and (guild != target or cid != self.active):
                old, self.active = self.active, None
                self.call("UNSUBSCRIBE", {"channel_id": old}, "MESSAGE_CREATE")
            if target != guild:
                guild = target
                if guild:
                    channels = self.call("GET_CHANNELS", {"guild_id": guild})[
                        "channels"
                    ]
                    self.feed.channels.emit(
                        guild,
                        [
                            ("#" + c["name"], str(c["id"]))
                            for c in channels
                            if c.get("type") in (0, 5)
                        ],
                    )
                continue
            if cid and guild and not self.active:
                self.call("SUBSCRIBE", {"channel_id": cid}, "MESSAGE_CREATE")
                self.active = cid
                self.feed.listening.emit(cid)
            frame = self.receive(0.08)
            if frame:
                self.event(frame)


class Feed(QObject):
    status = Signal(str)
    rooms = Signal(object)
    channels = Signal(str, object)
    listening = Signal(str)
    finished = Signal(str)

    def __init__(self, app_id):
        super().__init__()
        self.selected = self.guild = None
        self.account = ""
        self.pending = deque(maxlen=60)
        self.stopping = threading.Event()
        self.thread = threading.Thread(target=self.run, args=(app_id,), daemon=True)

    def run(self, app_id):
        pipe = None
        reason = "Disconnected"
        try:
            pipe = connect()
            rpc = RPC(pipe, self)
            rpc.login(app_id)
            rpc.listen()
        except Failure as exc:
            reason = str(exc)
        except Exception as exc:
            reason = f"Unexpected RPC response ({type(exc).__name__}). Reconnect."
        finally:
            if pipe is not None:
                pipe.abort()
            self.finished.emit(reason)
