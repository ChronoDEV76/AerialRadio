# SPDX-License-Identifier: GPL-2.0-only
"""Display frames without taking ownership of Kodi's player."""
import fcntl
import os
import platform
import subprocess
import tempfile
import time
from pathlib import Path

import xbmc
import xbmcgui

from .rotation import catalog, order

WORKER = Path(__file__).with_name("worker.py")
LAST = "AerialRadio.last"
FPS = 8


def audio():
    return (xbmc.getCondVisibility("Player.HasAudio") and
            not xbmc.getCondVisibility("Player.HasVideo"))


class View(xbmcgui.WindowDialog):
    done = False

    def onAction(self, action):
        self.done = True


class Watch(xbmc.Monitor):
    def onScreensaverDeactivated(self):
        self.view.done = True

    def active(self):
        return not self.view.done and not self.abortRequested() and audio()


def show_frames(folder, image, monitor, process):
    index = 0
    due = time.monotonic()
    while monitor.active():
        now = time.monotonic()
        path = folder / f"{index:06d}.jpg"
        if not path.exists():
            if process.poll() is not None or now - due > 22:
                break
            monitor.waitForAbort(0.05)
            continue
        if due > now:
            monitor.waitForAbort(min(0.08, due - now))
            continue
        image.setImage(str(path), False)
        # Leave a short tail for the asynchronous GUI texture loader.
        if index >= 12:
            (folder / f"{index - 12:06d}.jpg").unlink()
        index += 1
        due = max(due + 1 / FPS, now)
    return index


def scene(index, image, monitor):
    with tempfile.TemporaryDirectory(dir="/dev/shm", prefix="aerial-radio-") as folder:
        process = subprocess.Popen(
            ["/usr/bin/python3", "-B", str(WORKER), str(index)],
            cwd=folder, env={"PATH": "/usr/bin:/bin", "HOME": folder, "TMPDIR": folder},
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        try:
            frames = show_frames(Path(folder), image, monitor, process)
            xbmc.log(f"Aerial Radio scene={index} frames={frames} exit={process.poll()}",
                     xbmc.LOGINFO)
            return frames
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def run():
    if not audio():
        return
    if (platform.machine() != "aarch64" or not os.path.ismount("/dev/shm")
            or not os.access("/usr/bin/python3", os.X_OK)):
        xbmc.log("Aerial Radio requires ARM64, Python and a RAM mount", xbmc.LOGWARNING)
        return
    rows = catalog()
    home = xbmcgui.Window(10000)
    previous = home.getProperty(LAST)
    sequence = order(len(rows), int(previous) if previous.isdigit() else None)
    with WORKER.open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        view = View()
        monitor = Watch()
        monitor.view = view
        image = xbmcgui.ControlImage(0, 0, view.getWidth(), view.getHeight(), "")
        view.addControl(image)
        failures = 0
        try:
            view.show()
            while monitor.active() and failures < 4:
                index = next(sequence)
                frames = scene(index, image, monitor)
                if frames:
                    home.setProperty(LAST, str(index))
                failures = 0 if frames >= 64 else failures + 1
        finally:
            view.close()
