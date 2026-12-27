"""Check the packaged entry point with strict Kodi control signatures."""
from pathlib import Path
import runpy
import sys
import tempfile
from types import SimpleNamespace
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import Mock, patch
from zipfile import ZipFile

from build_trial import ADDON_ID, build


class TrialStartup(unittest.TestCase):
    def test_credit_label_accepts_kodi_arguments(self):
        def control_label(x, y, width, height, label, *, font, textColor):
            return Mock()

        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            for clip in (1, 2, 17, 19):
                (folder / f"{clip}.mp4").write_bytes(b"\x00\x00\x00\x0cftypisom")
            with ZipFile(build(folder, folder)) as archive:
                archive.extractall(folder)
            addon = folder / ADDON_ID
            settings = ET.parse(addon / "resources/settings.xml")
            self.assertEqual(settings.findtext(".//setting[@id='max-scene-seconds']/default"), "0")
            settings_api = SimpleNamespace(getSettingInt=lambda _: 120,
                                           getSettingString=Mock(return_value="[]"),
                                           getSettingBool=Mock(return_value=False),
                                           setSettingString=Mock())
            addon_api = SimpleNamespace(Addon=lambda: settings_api)
            kodi = SimpleNamespace(Monitor=object)
            gui = SimpleNamespace(WindowDialog=object, ControlImage=Mock(),
                                  ControlLabel=Mock(side_effect=control_label))
            with patch.dict(sys.modules, {"xbmc": kodi, "xbmcgui": gui, "xbmcaddon": addon_api}), \
                    patch.object(sys, "path", [str(addon), *sys.path]):
                from resources.lib.radio import engine

                view = Mock()
                view.getWidth.return_value = 1280
                view.getHeight.return_value = 720
                monitor = Mock()
                monitor.active.return_value = False
                with patch.object(engine.platform, "machine", return_value="aarch64"), \
                        patch.object(engine.os.path, "ismount", return_value=True), \
                        patch.object(engine.display, "audio", return_value=True), \
                        patch.object(engine.display, "View", return_value=view), \
                        patch.object(engine.display, "Watch", return_value=monitor):
                    runpy.run_path(str(addon / "entrypoint.py"))
                with patch.object(engine.display, "audio", return_value=True), \
                        patch.object(engine, "run") as run:
                    runpy.run_path(str(addon / "entrypoint.py"))
                run.assert_called_once_with(addon / "media", engine.display.WORKER, 120,
                                            interactive=False, settings=settings_api)
                with patch.object(engine.display, "audio", return_value=True), \
                        patch.object(engine, "run") as run:
                    runpy.run_path(str(addon / "interactive.py"))
                run.assert_called_once_with(addon / "media", engine.display.WORKER, 120,
                                            interactive=True, settings=settings_api)
                view_with_buttons = engine.InteractiveView()
                view_with_buttons.onAction(SimpleNamespace(getId=lambda: 122))
                self.assertFalse(view_with_buttons.done)
                view_with_buttons.onAction(SimpleNamespace(getId=lambda: 2))
                self.assertTrue(view_with_buttons.skip_requested)
                self.assertFalse(view_with_buttons.done)
                view_with_buttons.onAction(SimpleNamespace(getId=lambda: 3))
                self.assertTrue(view_with_buttons.favorite_requested)
                self.assertFalse(view_with_buttons.done)
                favorites = engine.Favorites(settings_api)
                self.assertTrue(favorites.toggle("local:1"))
                settings_api.setSettingString.assert_called_with("favorite-scenes", '["local:1"]')
                settings_api.getSettingString.return_value = '["local:1"]'
                self.assertEqual(engine.Favorites(settings_api).keys, {"local:1"})
                self.assertFalse(favorites.toggle("local:1"))
                settings_api.setSettingString.assert_called_with("favorite-scenes", "[]")
                view_with_buttons.onAction(SimpleNamespace(getId=lambda: 92))
                self.assertTrue(view_with_buttons.done)
                self.check_scene_cap(engine)
                gui.ControlLabel.assert_called_once()
                view.show.assert_called_once()
                view.close.assert_called_once()


    def check_scene_cap(self, engine):
        clock = [100.0]
        frame = Mock()
        frame.exists.return_value = True
        decoder = SimpleNamespace(scene=SimpleNamespace(key="apple:1"),
                                  frame=lambda _: frame, started=90.0,
                                  process=SimpleNamespace(poll=lambda: None),
                                  stop=Mock())
        preload = Mock()

        def wait(seconds):
            clock[0] += seconds

        with patch.object(engine.time, "monotonic", lambda: clock[0]):
            self.assertIs(engine.play(decoder, Mock(), lambda: clock[0] < 140,
                                      wait, preload, Mock(), Mock(), 30), True)
        self.assertAlmostEqual(clock[0], 130, delta=0.1)
        decoder.stop.assert_called_once()
        preload.assert_called_once()

        decoder.stop.reset_mock()
        preload.reset_mock()
        self.assertIs(engine.play(decoder, Mock(), lambda: True, Mock(),
                                  preload, Mock(), Mock(), skip_requested=lambda: True), True)
        decoder.stop.assert_called_once()
        preload.assert_called_once()
