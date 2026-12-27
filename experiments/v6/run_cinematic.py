# SPDX-License-Identifier: GPL-2.0-only
"""Kodi RunScript entry point for a private V6 rehearsal."""
import fcntl
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "resources" / "lib"))
from radio import display
from cinematic import Scene, rotation

CURATED = {"1": "Atacama", "2": "Atacama Sunset",
           "17": "Earth at Night", "19": "Lunar Flyby"}
SCENE_CREDITS = {"local:1": "M. Struik (CERN)/ESO", "local:2": "ESO/G. Lambert",
                 "local:17": "NASA SVS / Robert Simmon (Sigma Space Corporation)",
                 "local:19": "NASA SVS / Ernie Wright (USRA)"}
CREDIT_SECONDS = 5
START_TIMEOUT = 15
FRAME_TIMEOUT = 3
SESSION_LIMIT = 600


ACTION_MOVE_RIGHT = 2
ACTION_MOVE_UP = 3
ACTION_BUILT_IN_FUNCTION = 122


class InteractiveView(display.View):
    skip_requested = False
    favorite_requested = False

    def onAction(self, action):
        action_id = action.getId()
        # Kodi reports Action(Right) as a built-in before dispatching Right.
        if action_id == ACTION_BUILT_IN_FUNCTION:
            return
        if action_id == ACTION_MOVE_RIGHT:
            self.skip_requested = True
            return
        if action_id == ACTION_MOVE_UP:
            self.favorite_requested = True
            return
        super().onAction(action)


class Favorites:
    def __init__(self, settings):
        self.settings = settings
        self.keys = set()
        if settings is not None:
            try:
                keys = json.loads(settings.getSettingString("favorite-scenes") or "[]")
            except ValueError:
                return
            if isinstance(keys, list):
                self.keys = {key for key in keys if isinstance(key, str)}

    def toggle(self, key):
        selected = self.keys ^ {key}
        self.settings.setSettingString("favorite-scenes", json.dumps(sorted(selected)))
        self.keys = selected
        return key in selected


class Decoder:
    def __init__(self, scene):
        self.scene = scene
        self.temp = tempfile.TemporaryDirectory(dir="/dev/shm", prefix="aerial-v6-")
        self.folder = Path(self.temp.name)
        self.started = time.monotonic()
        try:
            self.process = subprocess.Popen(
                ["/usr/bin/python3", "-B", str(display.WORKER), *scene.args],
                cwd=self.folder, stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                env={"PATH": "/usr/bin:/bin", "HOME": self.temp.name,
                     "TMPDIR": self.temp.name})
        except BaseException:
            self.temp.cleanup()
            raise

    def frame(self, index):
        return self.folder / f"{index:06d}.jpg"

    def stop(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(2)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()

    def close(self):
        try:
            self.stop()
        finally:
            self.temp.cleanup()


def play(decoder, image, active, wait, preload, release_previous, credit, max_scene_seconds=0, skip_requested=lambda: False, favorite_action=lambda: None):
    due = time.monotonic()
    index = 0
    credit_until = None
    scene_until = None
    while active():
        now = time.monotonic()
        if credit_until is not None and now >= credit_until:
            credit.setLabel("")
            credit_until = None
        if skip_requested() or (scene_until is not None and now >= scene_until):
            decoder.stop()
            preload()
            return True
        favorite_action()
        path = decoder.frame(index)
        status = decoder.process.poll()
        if status not in (0, None):
            return False
        if status == 0 and index:
            preload()
        if not path.exists():
            if status == 0:
                if index and now < due:
                    wait(min(0.05, due - now))
                    continue
                return index > 0
            limit = decoder.started + START_TIMEOUT if not index else due + FRAME_TIMEOUT
            if now >= limit:
                return False
            wait(0.05)
            continue
        if now < due:
            wait(min(0.05, due - now))
            continue
        image.setImage(str(path), False)
        if index == 0:
            if max_scene_seconds:
                scene_until = time.monotonic() + max_scene_seconds
            label = SCENE_CREDITS.get(decoder.scene.key, "")
            credit.setLabel(label)
            if label:
                credit_until = time.monotonic() + CREDIT_SECONDS
        if index == 12:
            release_previous()
        if index >= 12:
            decoder.frame(index - 12).unlink()
        index += 1
        due = max(now, due) + 1 / display.FPS
    return None


def run(media_dir, lock_path, max_scene_seconds=0, interactive=False, settings=None):
    if (platform.machine() != "aarch64" or not os.path.ismount("/dev/shm")
            or not display.audio()):
        return
    apple = []
    curated = [Scene(f"local:{key}", label, ("--prepared", str(path)))
               for key, label in CURATED.items()
               if (path := media_dir / f"{key}.mp4").is_file()]
    favorites = Favorites(settings)
    if settings is not None and settings.getSettingBool("favorites-only"):
        selected_apple = [scene for scene in apple if scene.key in favorites.keys]
        selected_local = [scene for scene in curated if scene.key in favorites.keys]
        if selected_apple or selected_local:
            apple, curated = selected_apple, selected_local
    view = InteractiveView() if interactive else display.View()
    monitor = display.Watch()
    monitor.view = view
    image = display.xbmcgui.ControlImage(0, 0, view.getWidth(), view.getHeight(), "")
    view.addControl(image)
    width, height = view.getWidth(), view.getHeight()
    credit = display.xbmcgui.ControlLabel(
        width // 20, height * 86 // 100, width * 9 // 10, height // 12,
        "", font="font13", textColor="FFFFFFFF")
    view.addControl(credit)
    deadline = time.monotonic() + SESSION_LIMIT
    blocked = set()
    queue = rotation(apple, curated, blocked)
    current = following = previous = None
    consecutive = 0

    def active():
        return monitor.active() and time.monotonic() < deadline

    def preload():
        nonlocal following
        # The current decoder has exited. Only its final queued images remain.
        if following is None and active():
            scene = next(queue, None)
            if scene is not None:
                following = Decoder(scene)

    def toggle_favorite():
        if not interactive or not view.favorite_requested:
            return
        view.favorite_requested = False
        if settings is None:
            return
        added = favorites.toggle(current.scene.key)
        message = "Added to favorites" if added else "Removed from favorites"
        display.xbmcgui.Dialog().notification("AerialRadio", message, time=2000)
        display.xbmc.log(f"AerialRadio V6 {message}: {current.scene.key}", display.xbmc.LOGINFO)

    def release_previous():
        nonlocal previous
        if previous is not None:
            previous.close()
            previous = None

    with lock_path.open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        try:
            view.show()
            while active() and consecutive < 4:
                preload()
                if following is None:
                    break
                current, following = following, None
                success = play(current, image, active, monitor.waitForAbort,
                               preload, release_previous, credit, max_scene_seconds,
                               lambda: interactive and view.skip_requested, toggle_favorite)
                if interactive and view.skip_requested:
                    view.skip_requested = False
                    display.xbmc.log(f"AerialRadio V6 next scene from {current.scene.key}",
                                     display.xbmc.LOGINFO)
                if success is None:
                    break
                if not success:
                    current.stop()
                    blocked.add(current.scene.key)
                    display.xbmc.log(f"AerialRadio V6 skipped {current.scene.key}",
                                     display.xbmc.LOGWARNING)
                if success:
                    display.xbmc.log(f"AerialRadio V6 finished {current.scene.key}",
                                     display.xbmc.LOGINFO)
                consecutive = 0 if success else consecutive + 1
                release_previous()
                previous, current = current, None
        finally:
            try:
                view.close()
            finally:
                for decoder in (current, following, previous):
                    if decoder is not None:
                        decoder.close()


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
