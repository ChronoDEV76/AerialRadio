# SPDX-License-Identifier: GPL-2.0-only
"""Package the private V6 trial alongside the installed Aerial add-on."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ADDON_ID = "screensaver.aerialradio.v6trial"
VERSION = "0.6.9"
RADIO_FILES = ("__init__.py", "display.py", "rotation.py",
               "worker.py")
MANIFEST = f"""<?xml version="1.0" encoding="UTF-8"?>
<addon id="{ADDON_ID}" name="AerialRadio V6 Trial" version="{VERSION}" provider-name="enen92, ChronoDEV76">
  <requires><import addon="xbmc.python" version="3.0.0"/></requires>
  <extension point="xbmc.ui.screensaver" library="entrypoint.py"/>
  <extension point="xbmc.python.script" library="interactive.py">
    <provides>executable</provides>
  </extension>
  <extension point="xbmc.addon.metadata">
    <platform>linux</platform>
    <license>GPL-2.0-only (code)</license>
    <summary lang="en_GB">AerialRadio V6 community preview for ARM64 LibreELEC</summary>
    <description lang="en_GB">Plays silent aerial scenes while Kodi plays audio.</description>
    <assets><icon>icon.png</icon></assets>
  </extension>
</addon>
"""
ENTRYPOINT = """from pathlib import Path

import xbmcaddon

from resources.lib.radio import display, engine

if display.audio():
    settings = xbmcaddon.Addon()
    seconds = settings.getSettingInt("max-scene-seconds")
    engine.run(Path(__file__).resolve().parent / "media", display.WORKER,
               seconds if 30 <= seconds <= 600 else 0,
               interactive=Path(__file__).name == "interactive.py", settings=settings)
"""
SETTINGS = f"""<?xml version="1.0" encoding="UTF-8"?>
<settings version="1">
  <section id="{ADDON_ID}">
    <category id="visuals" label="30000">
      <group id="1">
        <setting id="max-scene-seconds" type="integer" label="30001" help="30002">
          <level>0</level>
          <default>0</default>
          <constraints><minimum>0</minimum><step>30</step><maximum>600</maximum></constraints>
          <control type="slider" format="integer"><popup>false</popup></control>
        </setting>
        <setting id="favorites-only" type="boolean" label="30003" help="30004">
          <level>0</level>
          <default>false</default>
          <control type="toggle"/>
        </setting>
        <setting id="favorite-scenes" type="string" label="30005">
          <level>4</level>
          <default>[]</default>
          <control type="edit" format="string"/>
        </setting>
      </group>
    </category>
  </section>
</settings>
"""
STRINGS = r"""msgid ""
msgstr ""
"Content-Type: text/plain; charset=UTF-8\n"

msgctxt "#30000"
msgid "Visuals"
msgstr ""

msgctxt "#30001"
msgid "Maximum scene duration (seconds)"
msgstr ""

msgctxt "#30002"
msgid "Set to 0 for full scenes. Applies from the next screensaver session."
msgstr ""

msgctxt "#30003"
msgid "Favorites only"
msgstr ""

msgctxt "#30004"
msgid "Applies next session. If no favorites are available, use the full collection."
msgstr ""

msgctxt "#30005"
msgid "Saved favorites"
msgstr ""
"""
CREDITS = """AerialRadio V6 community preview

Code based on Aerial by enen92 and the AerialRadio fork by ChronoDEV76.
This edition uses four local clips and makes no Apple CDN requests.
The GPL-2.0-only license applies to the code.

Atacama Desert (trimmed, slowed and rendered silent)
M. Struik (CERN)/ESO
https://www.eso.org/public/videos/desert_droneaerial2015/

Atacama Sunset (trimmed and rendered silent)
ESO/G. Lambert
https://www.eso.org/public/videos/earthshadowsunset/

ESO footage is CC BY 4.0.
https://creativecommons.org/licenses/by/4.0/
ESO image and video terms
https://www.eso.org/public/outreach/copyright/

Earth at Night (retimed and rendered silent)
NASA Scientific Visualization Studio / Robert Simmon (Sigma Space Corporation)
https://science.nasa.gov/svs/rotating-earth-at-night/

Lunar Flyby (trimmed, retimed and rendered silent)
NASA Scientific Visualization Studio / Ernie Wright (USRA)
https://science.nasa.gov/svs/simulated-artemis-ii-lunar-flyby/
NASA SVS reuse terms: https://science.nasa.gov/svs/svs-faq/

Candidate build for controlled testing.
"""


def build(media_dir, out):
    media = {f"media/{i}.mp4": media_dir / f"{i}.mp4" for i in (1, 2, 17, 19)}
    for path in media.values():
        with path.open("rb") as file:
            header = file.read(12)
        if header[4:8] != b"ftyp":
            raise ValueError(f"Expected prepared MP4: {path}")
    engine = (HERE / "run_cinematic.py").read_text()
    # Use Kodi's normal intra-package imports in the installed entry point.
    start = engine.index("sys.path.insert")
    end = engine.index("CURATED", start)
    engine = (engine[:start] + "from . import display\n"
              "from .cinematic import Scene, rotation\n\n\n" + engine[end:])
    engine = engine.split('\n\nif __name__ == "__main__":', 1)[0].replace("import sys\n", "")
    engine = engine.replace("SESSION_LIMIT = 600\n", "")
    engine = engine.replace("    deadline = time.monotonic() + SESSION_LIMIT\n", "")
    engine = engine.replace("monitor.active() and time.monotonic() < deadline", "monitor.active()")
    engine = engine.replace(
        "Kodi RunScript entry point for a private V6 rehearsal.", "V6 radio screensaver.")
    payload = {"addon.xml": MANIFEST, "entrypoint.py": ENTRYPOINT,
               "interactive.py": ENTRYPOINT,
               "CREDITS.txt": CREDITS, "resources/lib/radio/engine.py": engine,
               "resources/settings.xml": SETTINGS,
               "resources/language/resource.language.en_gb/strings.po": STRINGS}
    files = {"LICENSE": ROOT / "LICENSE", "icon.png": ROOT / "icon.png",
             "resources/lib/radio/cinematic.py": HERE / "cinematic.py", **media}
    files.update({f"resources/lib/radio/{name}": ROOT / "resources/lib/radio" / name
                  for name in RADIO_FILES})
    files["resources/lib/radio/worker.py"] = HERE / "local_worker.py"
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"{ADDON_ID}-{VERSION}.zip"
    with ZipFile(target, "x", ZIP_DEFLATED) as archive:
        for name, contents in payload.items():
            if name.endswith(".py"):
                compile(contents, name, "exec")
            archive.writestr(f"{ADDON_ID}/{name}", contents)
        for name, path in files.items():
            archive.write(path, f"{ADDON_ID}/{name}")
    with ZipFile(target) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP integrity check failed")
    with target.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    target.with_suffix(".zip.sha256").write_text(f"{digest}  {target.name}\n")
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prepared_media", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    print(build(args.prepared_media, args.output_directory))
