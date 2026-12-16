import os
import tempfile
import unittest
from unittest.mock import Mock

os.environ["QT_QPA_PLATFORM"] = "offscreen"
from app import QApplication, Panel, Qt, QSettings
from gateway import Feed, RPC, Failure, challenge, format_message, HEADER

temp = tempfile.TemporaryDirectory()
QSettings.setDefaultFormat(QSettings.IniFormat)
QSettings.setPath(QSettings.IniFormat, QSettings.UserScope, temp.name)
application = QApplication([])
application.setStyle("Fusion")


class Tests(unittest.TestCase):
    def setUp(self):
        QSettings(
            QSettings.IniFormat, QSettings.UserScope, "DriftChat", "Overlay"
        ).clear()
        self.panel = Panel()
        self.addCleanup(self.panel.close)

    def test_demo(self):
        p = self.panel
        p.demo.click()
        o = p.overlay
        self.assertTrue(o.isVisible())
        self.assertTrue(o.windowFlags() & Qt.WindowTransparentForInput)
        p.locked.click()
        self.assertFalse(o.windowFlags() & Qt.WindowTransparentForInput)
        for i in range(100):
            o.add(("Joe", '<img src="remote">', i))
        self.assertEqual(len(o.rows), 40)
        self.assertIn("<img", o.rows[-1][2].toPlainText())
        o.grab()
        p.controls["life"][0].setValue(1)
        for row in o.rows:
            row[1] -= 2
        o.advance()
        self.assertFalse(o.rows)

    def test_channels(self):
        p = self.panel
        f = p.feed = Feed("12345678912345678")
        f.rooms.connect(p.populate)
        f.channels.connect(p.show_channels)
        f.listening.connect(p.subscribed)
        f.rooms.emit({"1": "Server", "2": "Other"})
        p.server.setCurrentIndex(0)
        self.assertEqual(f.guild, "1")
        f.channels.emit("2", [("stale", "55")])
        self.assertEqual(p.room.count(), 0)
        f.channels.emit("1", [("general", "11"), ("other", "12")])
        p.room.setCurrentIndex(0)
        self.assertEqual(f.selected, "11")
        self.assertIn("Subscribing", p.status.text())
        f.listening.emit("11")
        self.assertIn("Listening", p.status.text())
        f.pending.extend([("12", ("A", "hidden", 1)), ("11", ("B", "hello", 2))])
        p.poll()
        p.poll()
        self.assertEqual(len(p.overlay.rows), 1)
        p.room.setCurrentIndex(1)
        self.assertFalse(p.overlay.rows)
        p.server.setCurrentIndex(1)
        self.assertIsNone(f.selected)

    def test_challenge(self):
        self.assertEqual(
            challenge("dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"),
            "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM",
        )

    def test_blocked(self):
        f = Feed("1")
        rpc = RPC(None, f)
        f.selected = rpc.active = "44"
        event = dict(
            evt="MESSAGE_CREATE", data=dict(channel_id="44", message=dict(blocked=True))
        )
        rpc.event(event)
        self.assertFalse(f.pending)

    def test_denied(self):
        rpc = RPC(None, Feed("1"))
        rpc.send = Mock()
        rpc.receive = Mock(return_value={"evt": "READY"})
        rpc.call = Mock(side_effect=[{"code": "code"}, {"scopes": ["rpc"]}])
        with unittest.mock.patch("gateway.exchange", return_value="test"):
            with self.assertRaisesRegex(Failure, "messages.read"):
                rpc.login("1")
        self.assertEqual(rpc.call.call_count, 2)

    def test_emoji(self):
        self.assertEqual(format_message(dict(content="<:wow:123>"))[1], ":wow:")

    @unittest.skipIf(os.name == "nt", "Unix domain socket transport")
    def test_ipc(self):
        import socket
        import json
        import threading
        from gateway import connect

        try:
            listener = socket.socket(socket.AF_UNIX)
        except PermissionError:
            self.skipTest("Local sockets restricted")
        with tempfile.TemporaryDirectory(dir="/tmp") as root, listener as server:
            server.bind(root + "/discord-ipc-0")
            server.listen()
            server.settimeout(4)
            f = Feed("1")
            f.guild, f.selected = "1", "11"
            commands, errors = [], []

            def simulate():
                try:
                    with server.accept()[0] as client:
                        client.settimeout(4)

                        def send(payload, op=1):
                            raw = json.dumps(payload).encode()
                            header = HEADER.pack(op, len(raw))
                            client.sendall(header[:4])
                            client.sendall(header[4:] + raw)

                        def read(length):
                            data = b""
                            while len(data) < length:
                                chunk = client.recv(length - len(data))
                                if not chunk:
                                    raise EOFError
                                data += chunk
                            return data

                        while True:
                            op, length = HEADER.unpack(read(8))
                            obj = json.loads(read(length))
                            if op == 0:
                                send({"evt": "READY"})
                                send({"n": 2}, 3)
                                continue
                            if op == 4:
                                self.assertEqual(obj, {"n": 2})
                                commands.append("PONG")
                                continue
                            cmd = obj["cmd"]
                            commands.append(cmd)
                            data = {
                                "AUTHORIZE": {"code": "test"},
                                "AUTHENTICATE": {"scopes": ["rpc", "messages.read"]},
                                "GET_GUILDS": {
                                    "guilds": [{"name": "Server", "id": "1"}]
                                },
                                "GET_CHANNELS": {
                                    "channels": [
                                        {"name": "chat", "id": "11", "type": 0}
                                    ]
                                },
                            }.get(cmd, {})
                            send({"nonce": obj["nonce"], "cmd": cmd, "data": data})
                            if cmd == "SUBSCRIBE":
                                cid = obj["args"]["channel_id"]
                                send(
                                    dict(
                                        evt="MESSAGE_CREATE",
                                        data=dict(
                                            channel_id=cid, message=dict(content="test")
                                        ),
                                    )
                                )
                                if cid == "12":
                                    return
                except Exception as e:
                    errors.append(e)

            worker = threading.Thread(target=simulate, daemon=True)
            worker.start()
            with (
                unittest.mock.patch.dict(os.environ, XDG_RUNTIME_DIR=root),
                unittest.mock.patch("gateway.exchange", return_value="test"),
            ):
                pipe = connect()
                rpc = RPC(pipe, f)
                rpc.login("1")
                handle = rpc.event

                def incoming(frame):
                    handle(frame)
                    if len(f.pending) == 1:
                        f.selected = "12"
                    elif len(f.pending) == 2:
                        f.stopping.set()

                rpc.event = incoming
                rpc.listen()
                pipe.abort()
            worker.join(5)
            self.assertFalse(errors)
            self.assertEqual(
                commands,
                [
                    "AUTHORIZE",
                    "PONG",
                    "AUTHENTICATE",
                    "GET_GUILDS",
                    "GET_CHANNELS",
                    "SUBSCRIBE",
                    "UNSUBSCRIBE",
                    "SUBSCRIBE",
                ],
            )
            self.assertEqual([c for c, _ in f.pending], ["11", "12"])

    def test_protocol(self):
        import json

        f = Feed("1")
        f.guild, f.selected = "1", "11"
        commands = []

        class Pipe:
            buffer = bytearray()

            def push(self, op, data):
                raw = json.dumps(data).encode()
                self.buffer.extend(HEADER.pack(op, len(raw)) + raw)

            def write(self, data):
                op, n = HEADER.unpack_from(data)
                obj = json.loads(data[8:])
                if op == 0:
                    self.push(1, dict(evt="READY"))
                    self.push(3, dict(n=1))
                elif op == 4:
                    commands.append("PONG")
                else:
                    cmd = obj["cmd"]
                    commands.append(cmd)
                    result = {
                        "AUTHORIZE": {"code": "test"},
                        "AUTHENTICATE": {"scopes": ["rpc", "messages.read"]},
                        "GET_GUILDS": {"guilds": [{"name": "server", "id": "1"}]},
                        "GET_CHANNELS": {
                            "channels": [{"name": "text", "id": "11", "type": 0}]
                        },
                    }.get(cmd, {})
                    self.push(1, dict(nonce=obj["nonce"], data=result))
                    if cmd == "SUBSCRIBE":
                        cid = obj["args"]["channel_id"]
                        self.push(
                            1,
                            dict(
                                evt="MESSAGE_CREATE",
                                data=dict(channel_id=cid, message=dict(content="test")),
                            ),
                        )
                return len(data)

            def bytesAvailable(self):
                return len(self.buffer)

            def readAll(self):
                data = self.buffer[:5]
                del self.buffer[:5]
                return data

            def flush(self):
                pass

            def waitForReadyRead(self, ms):
                raise AssertionError("Unexpected read")

        rpc = RPC(Pipe(), f)
        with unittest.mock.patch("gateway.exchange", return_value="test"):
            rpc.login("1")
        handle = rpc.event

        def incoming(frame):
            handle(frame)
            if len(f.pending) == 1:
                f.selected = "12"
            elif len(f.pending) == 2:
                f.stopping.set()

        rpc.event = incoming
        rpc.listen()
        self.assertEqual(
            commands,
            [
                "AUTHORIZE",
                "PONG",
                "AUTHENTICATE",
                "GET_GUILDS",
                "GET_CHANNELS",
                "SUBSCRIBE",
                "UNSUBSCRIBE",
                "SUBSCRIBE",
            ],
        )
        self.assertEqual([c for c, _ in f.pending], ["11", "12"])

    def test_rpc_error_details(self):
        rpc = RPC(None, Feed("1"))
        rpc.send = Mock()
        rpc.receive = Mock(
            return_value=dict(
                nonce="abc",
                evt="ERROR",
                data={
                    "code": 5000,
                    "message": "OAuth2 error",
                    "data": {
                        "error": "invalid_scope",
                        "error_description": "Denied scope rpc",
                        "access_token": "secret",
                    },
                },
            )
        )
        with unittest.mock.patch("gateway.secrets.token_hex", return_value="abc"):
            with self.assertRaises(Failure) as error:
                rpc.call("AUTHORIZE")
        self.assertIn("invalid_scope", str(error.exception))
        self.assertIn("Denied scope rpc", str(error.exception))
        self.assertNotIn("secret", str(error.exception))

    def test_redaction(self):
        from gateway import rpc_failure

        msg = str(
            rpc_failure(
                "AUTHORIZE",
                {
                    "code": 5000,
                    "message": "invalid redirect https://localhost/?code=secret token=secret",
                },
            )
        )
        self.assertNotIn("secret", msg)
        self.assertIn("invalid redirect", msg)

    def test_redirect_only_in_token_exchange(self):
        from urllib.parse import parse_qs

        uri = "http://127.0.0.1:38473/callback"
        rpc = RPC(None, Feed("1"))
        rpc.send = Mock()
        rpc.receive = Mock(return_value={"evt": "READY"})
        rpc.call = Mock(
            side_effect=[
                {"code": "sample"},
                {"scopes": ["rpc", "messages.read"]},
                {"guilds": []},
            ]
        )
        with unittest.mock.patch("gateway.urlopen") as request:
            request.return_value.__enter__.return_value.read.return_value = (
                b'{"access_token":"test"}'
            )
            rpc.login("1")
        command, args = rpc.call.call_args_list[0].args
        self.assertEqual(command, "AUTHORIZE")
        self.assertNotIn("redirect_uri", args)
        self.assertEqual(args["response_type"], "code")
        self.assertEqual(args["scopes"], ["rpc", "messages.read"])
        self.assertEqual(args["code_challenge_method"], "S256")
        body = parse_qs(request.call_args.args[0].data.decode())
        self.assertEqual(body["redirect_uri"], [uri])
        self.assertEqual(challenge(body["code_verifier"][0]), args["code_challenge"])

    def test_token_error_details(self):
        from gateway import exchange
        from io import BytesIO
        from urllib.error import HTTPError

        err = HTTPError(
            "https://discord.com/api/oauth2/token",
            400,
            "Bad request",
            {},
            BytesIO(b'{"error":"invalid_grant","access_token":"secret"}'),
        )
        with unittest.mock.patch("gateway.urlopen", side_effect=err):
            with self.assertRaisesRegex(Failure, "invalid_grant") as caught:
                exchange("1", "sample", "verifier")
        self.assertNotIn("secret", str(caught.exception))

    def test_all_locales_and_themes(self):
        from words import WORDS
        from design import ACCENTS

        self.assertTrue(all(len(r) == 4 and all(r) for r in WORDS.values()))
        p = self.panel
        p.show()
        for i in [1, 2, 3, 0]:
            p.language.setCurrentIndex(i)
            self.assertEqual(p.layoutDirection() == Qt.RightToLeft, i == 1)
            self.assertEqual(p.connect_btn.text(), WORDS["Connect to Discord"][i])
            for dark in (False, True):
                p.dark.setChecked(dark)
                for idx in [1, 2, 3, 4, 0]:
                    p.colors[idx].click()
                    self.assertEqual(p.sample.accent, ACCENTS[idx])
                for page in (0, 1):
                    p.pages.setCurrentIndex(page)
                    application.processEvents()
                    self.assertEqual(
                        p.pages.currentWidget().horizontalScrollBar().maximum(),
                        0,
                        (
                            i,
                            dark,
                            page,
                            p.size(),
                            p.pages.currentWidget().widget().minimumSizeHint(),
                        ),
                    )
                    p.grab()

    def test_restore_only_same_account(self):
        p = self.panel
        p.remember.setChecked(True)
        for user, expected in [("alice", None), ("bob", None), ("alice", "11")]:
            f = p.feed = Feed("1")
            f.account = user
            f.rooms.connect(p.populate)
            f.channels.connect(p.show_channels)
            f.listening.connect(p.subscribed)
            f.rooms.emit({"1": "Server"})
            if not expected:
                self.assertIsNone(p.server.currentData())
                p.server.setCurrentIndex(0)
            f.channels.emit("1", [("chat", "11")])
            self.assertEqual(p.room.currentData(), expected)
            if user == "alice":
                p.room.setCurrentIndex(0)
                f.listening.emit("11")
            p.disconnect()
        p.remember.setChecked(False)
        self.assertFalse(p.settings.contains("accounts/alice"))
        p.remember.setChecked(True)

    def test_retry(self):
        p = self.panel
        for reason, active in [
            ("AUTHORIZE rejected (5000)", False),
            ("Discord desktop disconnected. Reconnect.", True),
        ]:
            f = p.feed = Feed("1")
            f.finished.connect(p.failed)
            f.finished.emit(reason)
            self.assertEqual(p.retry.isActive(), active)
        p.connect_btn.click()
        self.assertFalse(p.retry.isActive())
        self.assertIsNone(p.feed)

    def test_animation_and_style(self):
        p = self.panel
        p.switches["motion"].setChecked(False)
        p.switches["initials"].setChecked(True)
        p.switches["names"].setChecked(False)
        p.demo.click()
        self.assertEqual(p.overlay.offset, 0)
        self.assertTrue(p.overlay.initials)
        self.assertFalse(p.overlay.colored)
        p.overlay.grab()
        p.adjust_opacity(5)
        self.assertEqual(p.overlay.opacity, 5)
        p.adjust_opacity(-5)
        for k in ("motion", "initials", "names"):
            p.switches[k].click()
