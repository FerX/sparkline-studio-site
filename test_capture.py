"""Exercise both capture paths without a desktop, an app checkout or an AI service."""
import importlib.util
import json
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

TOOLS = Path(__file__).parent / "tools"


class CaptureTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "preferences.json"
        self.connection = dict(id="chat-codex", kind="codex_cli", name="Test", model="private",
                               endpoint="", executable="codex", arguments=[])
        self.other = dict(self.connection, id="other", kind="custom_cli", executable="other")
        self.copy = Mock(data=str(self.root))
        self.copy.running.return_value = False
        self.copy.send.return_value = {"chat": {"busy": False, "messages": 4, "error": False}}
        self.copy.seed.side_effect = lambda overwrite: self.write([self.other, self.connection])
        modules = {"ui_loop": Mock(), "demo_project": Mock(ROOT=str(self.root))}
        modules["ui_loop"].Copy.return_value = self.copy
        with patch.dict(sys.modules, modules), patch.object(sys, "path", sys.path.copy()):
            spec = importlib.util.spec_from_file_location("screens", TOOLS / "screens.py")
            self.screens = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(self.screens)
        self.modules = dict(modules, screens=self.screens)

    def write(self, connections, default="other"):
        chat = dict(default_connection_id=default, connections=connections,
                    persist_history=False, persist_recovery=False)
        self.path.write_text(json.dumps({"assistant": {"chat": chat}}))

    def assert_profile(self):
        chat = json.loads(self.path.read_text())["assistant"]["chat"]
        self.assertEqual(chat["default_connection_id"], "chat-codex")
        self.assertEqual(len(chat["connections"]), 1)
        self.assertEqual(chat["connections"][0]["kind"], "codex_cli")
        self.assertEqual(chat["connections"][0]["model"], "")

    def film(self, lang):
        argv = ["assistant_film.py", "dark", lang, str(self.root / lang), str(TOOLS / "assistant_film.json")]
        with patch.dict(sys.modules, self.modules), patch.object(sys, "argv", argv), \
             patch.object(sys, "path", sys.path.copy()), patch("time.sleep"), patch("builtins.print"):
            runpy.run_path(str(TOOLS / "assistant_film.py"))

    def test_film_preserves_existing_frames_before_startup(self):
        frame = self.root / "it" / "0000.png"
        frame.parent.mkdir()
        frame.write_bytes(b"previous")
        with self.assertRaises(SystemExit):
            self.film("it")
        self.assertEqual(frame.read_bytes(), b"previous")
        self.copy.launch.assert_not_called()

    def test_qr_waits_for_the_localized_link_before_capture(self):
        screens = self.screens
        self.assertNotIn("qr", [row[0] for row in screens.screens()])
        screens.pose("light", "it", "qr")
        self.copy.send_patiently.assert_any_call(
            {"command": "open_dialog", "dialog": "code_editor", "kind": "qr"})
        self.copy.shot.assert_not_called()
        self.assertEqual({name for name, origin, *_ in screens.crops() if origin == "qr"},
                         {"d-qr-sheet", "d-qr-caption"})

    def test_still_running_copy_cannot_reuse_an_old_profile(self):
        self.copy.running.return_value = True
        with self.assertRaises(SystemExit):
            self.screens.look("light", "en")
        self.copy.seed.assert_not_called()
        self.copy.send_patiently.assert_not_called()

    def test_screens_and_film_use_the_same_isolated_connection(self):
        for lang in ("it", "en"):
            with self.subTest(lang=lang):
                self.copy.reset_mock()
                self.screens.look("light", lang)
                self.assert_profile()
                self.screens.converse(lang)
                requests = TOOLS / "assistant_film.json"
                self.film(lang)
                self.assert_profile()
                sends = [c.args[0]["text"] for c in self.copy.send_patiently.call_args_list
                         if c.args[0].get("section") == "send"]
                self.assertEqual(sends, [self.screens.CHAT_REQUEST[lang], *json.loads(requests.read_text())[lang]])

    def test_missing_ambiguous_or_misdirected_profile_never_sends(self):
        for profiles in ([], [self.other], [self.connection, self.connection],
                         [dict(self.connection, kind="custom_cli")],
                         [dict(self.connection, executable="other")],
                         [dict(self.connection, arguments=["other"])],
                         [dict(self.connection, endpoint="https://example.invalid")]):
            with self.subTest(profiles=profiles):
                self.write(profiles, "chat-codex")
                self.copy.seed.side_effect = None
                with self.assertRaises(SystemExit):
                    self.screens.look("dark", "it")
                self.copy.send_patiently.assert_not_called()

    def test_profile_is_checked_again_before_each_send(self):
        self.screens.look("dark", "it")
        for profiles, default in (([self.other, self.connection], "chat-codex"),
                                  ([self.connection], "other"),
                                  ([dict(self.connection, executable="other")], "chat-codex")):
            self.write(profiles, default)
            with self.assertRaises(SystemExit):
                self.screens.converse("it")
            self.copy.send_patiently.assert_not_called()
