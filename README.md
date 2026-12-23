# Aerial Radio Mode

**Keep the music playing while aerial scenes move across your TV.**

[Installation and rollback](docs/INSTALL.md) · [Test matrix](docs/TESTING.md) · [Architecture](docs/DESIGN.md) · [Original Aerial documentation](docs/UPSTREAM.md)

Experimental community fork by **ChronoDEV76**, based on [Aerial 3.0.3 by enen92 and contributors](https://github.com/enen92/screensaver.atv4). The Radio Mode prototype ran alongside TuneIn on a Raspberry Pi 4. **This packaged beta still needs device testing.** No affiliation with Apple, Kodi, TuneIn or LibreELEC.

## What changes

When Kodi starts Aerial during audio playback, Radio Mode displays silent scenes without calling Kodi's media player. It is off by default. With no music playing, Aerial follows its original playback path.

| Radio Mode | Behavior |
| --- | --- |
| Video | 1080p H.264 input, 720p JPEG frames, target 8 changes per second |
| Selection | 114 Apple movie references in a shuffled round per session |
| Buffer | Up to 64 queued frames in RAM, no saved movie library |
| Exit | Remote input, screensaver dismissal, Kodi shutdown or end of audio |
| Network | Direct HTTPS requests to Apple, no account required |

The slideshow-like frame rate suits slow pans. It does not preserve the source timing. Radio Mode has its own fixed catalog and ignores normal location, HDR, resolution and power-management settings. Force Offline prevents Radio Mode from starting. Normal Aerial options remain separate.

## Before installing

Target for testing: LibreELEC 13 on Raspberry Pi 4, ARM64, Kodi 22, system Python with Pillow and the specific FFmpeg ABI in [the compatibility notes](docs/DESIGN.md). No general Linux, Windows, Android or x86 support is claimed.

**Same Kodi ID as Aerial.** Installing this ZIP replaces the existing add-on. Back up the current version and its settings first. Use a spare test installation for the first trial. A Kodi update can replace the fork.

## Build locally

From a clean checkout of the Radio Mode branch with Git and Python 3.10+:

~~~sh
python3 -m unittest discover -s tests -v
python3 tools/build.py
(cd dist && sha256sum -c *.zip.sha256)
~~~

The builder reads committed files only. Install the generated Kodi ZIP, not the GitHub source archive. CI runs offline tests and packaging without publishing.

## Credits and distribution

Original Aerial code and Radio Mode changes are under [GPL-2.0-only](LICENSE). Keep original notices. Apple retains rights in its content. No Apple movies are packaged. See [third-party material](docs/DESIGN.md) for catalog and certificate provenance. Review redistribution terms before publishing binaries.
