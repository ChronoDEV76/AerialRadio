import hashlib
import itertools
from pathlib import Path
import ssl
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
from types import SimpleNamespace
import xml.etree.ElementTree as ET

from resources.lib.radio import rotation

sys.modules["xbmc"] = SimpleNamespace(Monitor=object, LOGINFO=1, log=Mock())
sys.modules["xbmcgui"] = SimpleNamespace(WindowDialog=object)
from resources.lib.radio import display


class RadioTests(unittest.TestCase):
    def test_rounds(self):
        size = len(rotation.catalog())
        self.assertEqual(size, 114)
        for last in range(size):
            stream = rotation.order(size, last)
            for _ in range(5):
                group = list(itertools.islice(stream, size))
                self.assertEqual(set(group), set(range(size)))
                self.assertNotEqual(group[0], last)
                last = group[-1]

    def test_boundaries(self):
        self.assertEqual(next(rotation.order(1, 0)), 0)
        with self.assertRaises(ValueError):
            next(rotation.order(0))

    def test_catalog_guards(self):
        for bad in ['[]', '[["../x.mov","x"]]', '[["x.mov","x"],["x.mov","y"]]']:
            with patch.object(Path, "read_text", return_value=bad), self.assertRaises(ValueError):
                rotation.catalog()

    def test_public_ca(self):
        pem = Path(rotation.__file__).with_name("apple.pem").read_text()
        self.assertNotIn("PRIVATE", pem)
        self.assertEqual(hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest(),
                         "b0b1730ecbc7ff4505142c49f1295e6eda6bcaed7e2c68c5be91b5a11001f024")

    def test_opt_in(self):
        root = ET.parse("resources/settings.xml")
        self.assertEqual(root.findtext(".//setting[@id='radio-mode']/default"), "false")
        self.assertEqual(ET.parse("addon.xml").getroot().get("id"), "screensaver.atv4")

    def test_keypress(self):
        view = display.View()
        view.onAction(None)
        self.assertTrue(view.done)

    def test_buffer(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            for i in range(16):
                (folder / f"{i:06d}.jpg").touch()
            image = Mock()
            with patch.object(display.time, "monotonic", side_effect=range(30)):
                self.assertEqual(display.show_frames(folder, image, Mock(), Mock()), 16)
            self.assertEqual(image.setImage.call_count, 16)
            self.assertEqual(len(list(folder.iterdir())), 12)

    def test_cleanup_on_exit(self):
        monitor = Mock()
        monitor.active.return_value = False
        with tempfile.TemporaryDirectory() as tmp, patch.object(display.subprocess, "Popen") as popen:
            real = tempfile.TemporaryDirectory
            with patch.object(display.tempfile, "TemporaryDirectory", side_effect=lambda **kw: real(dir=tmp)):
                popen.return_value.poll.return_value = None
                self.assertEqual(display.scene(0, Mock(), monitor), 0)
                popen.return_value.terminate.assert_called_once()
                self.assertFalse(list(Path(tmp).iterdir()))
