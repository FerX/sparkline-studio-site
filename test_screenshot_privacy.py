"""Check the ICC metadata boundary with synthetic device records."""
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

import build
from tools.screenshot_privacy import clean_display, save_capture


def screenshot(device=bytes(range(32)), version=2, identifier=bytes(16), extra=b""):
    header = bytearray(128)
    header[8] = version
    header[36:40] = b"acsp"
    header[84:100] = identifier
    tags = struct.pack(">I4sII", 1 + len(extra) // 12, b"mmod", 144 + len(extra), 40)
    profile = header + tags + extra + b"mmod" + bytes(4) + device
    profile[:4] = struct.pack(">I", len(profile))
    body = b"ICC_PROFILE\0\x01\x01" + profile
    return b"\xff\xd8\xff\xe2" + struct.pack(">H", len(body) + 2) + body + b"\xff\xdaimage\xff\xd9"


class ScreenshotTests(unittest.TestCase):
    def test_only_device_bytes_change(self):
        clean = screenshot(bytes(32))
        self.assertEqual(clean_display(screenshot()), clean)
        self.assertEqual(clean_display(clean), clean)
        self.assertEqual(clean_display(b"\xff\xd8\xff\xd9"), b"\xff\xd8\xff\xd9")
        other = screenshot().replace(b"mmod", b"test")
        self.assertEqual(clean_display(other), other)

    def test_reject_ambiguous_profiles(self):
        for data in (screenshot(version=4), screenshot(identifier=b"i"*16),
                     screenshot(extra=struct.pack(">4sII", b"rTRC", 160, 12)),
                     screenshot(extra=struct.pack(">4sII", b"mmod", 156, 40)),
                     screenshot(extra=struct.pack(">4sII", b"desc", 210, 8)),
                     screenshot()[:-20], screenshot() * 2,
                     screenshot().replace(b"ICC_PROFILE\0\1\1", b"ICC_PROFILE\0\1\2")):
            with self.subTest(length=len(data)), self.assertRaises(ValueError):
                clean_display(data)

    def test_capture_preserves_previous_file_on_invalid_input(self):
        with tempfile.TemporaryDirectory() as folder:
            source, out = Path(folder) / "raw.jpg", Path(folder) / "target.jpg"
            source.write_bytes(screenshot())
            save_capture(source, out)
            self.assertEqual(out.read_bytes(), screenshot(bytes(32)))
            source.write_bytes(screenshot()[:-20])
            with self.assertRaises(ValueError):
                save_capture(source, out)
            self.assertEqual(out.read_bytes(), screenshot(bytes(32)))

    def test_build_rejects_unreferenced_screenshot_before_replacing_output(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "static").mkdir()
            (root / "static" / "manual.JPEG").write_bytes(screenshot())
            out = root / "public"
            out.mkdir()
            (out / "previous").write_text("ok")
            with patch.object(build, "ROOT", root), patch.object(build, "OUT", out):
                with self.assertRaisesRegex(ValueError, "manual.JPEG: ICC display metadata"):
                    build.build()
            self.assertEqual((out / "previous").read_text(), "ok")
