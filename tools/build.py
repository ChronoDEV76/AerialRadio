"""Build only Kodi payload files from a clean Git commit."""
import hashlib
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
ALLOW = {"addon.xml", "service.py", "entrypointscreensaver.py", "entrypointscript.py",
         "LICENSE", "icon.png", "fanart.jpg", "changelog.txt"}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    if git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("Commit tracked changes before building")
    manifest = ET.fromstring(git("show", "HEAD:addon.xml"))
    name, version = manifest.attrib["id"], manifest.attrib["version"]
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    target = out / f"{name}-{version}.zip"
    with ZipFile(target, "w") as archive:
        for path in sorted(git("ls-tree", "-r", "--name-only", "HEAD").decode().splitlines()):
            if path not in ALLOW and not path.startswith("resources/"):
                continue
            if Path(path).suffix.lower() not in {".xml", ".py", ".pem", ".po", ".jpg",
                                                ".png", ".txt", ".json"} and path != "LICENSE":
                raise ValueError(path)
            info = ZipInfo(f"{name}/{path}", (2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, git("show", "HEAD:" + path), ZIP_DEFLATED)
    with ZipFile(target) as archive:
        if archive.testzip() is not None:
            raise ValueError("CRC failure")
        for path in ALLOW | {"resources/lib/radio/" + leaf for leaf in
                             ("worker.py", "rotation.py", "display.py", "catalog.json", "apple.pem")}:
            archive.getinfo(name + "/" + path)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".zip.sha256").write_text(f"{digest}  {target.name}\n")
    print(target.name, digest)


if __name__ == "__main__":
    main()
