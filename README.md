# ![AerialRadio](docs/assets/aerialradio.png)

<p align="center"><strong>Turn your TV into a living painting with your favourite music.</strong></p>

<p align="center">
  <a href="https://github.com/ChronoDEV76/AerialRadio/actions/workflows/test.yml"><img alt="Offline tests and Kodi ZIP" src="https://github.com/ChronoDEV76/AerialRadio/actions/workflows/test.yml/badge.svg?branch=main"></a>
  <a href="LICENSE"><img alt="GPL-2.0-only" src="https://img.shields.io/badge/license-GPL--2.0--only-126878"></a>
  <a href="docs/TESTING.md"><img alt="Prototype tested on Raspberry Pi 4" src="https://img.shields.io/badge/prototype-Raspberry_Pi_4-126878"></a>
  <a href="docs/DESIGN.md"><img alt="Target LibreELEC 13 and Kodi 22" src="https://img.shields.io/badge/target-LibreELEC_13_%C2%B7_Kodi_22-164463"></a>
</p>

Play your favourite radio station in Kodi and let the screensaver start. AerialRadio draws silent aerial scenes while Kodi keeps playing your music. Press a remote button to return to Kodi.

**[Installation and rollback](docs/INSTALL.md) · [Test results](docs/TESTING.md) · [How it works](docs/DESIGN.md) · [Report a device test](https://github.com/ChronoDEV76/AerialRadio/issues/new?template=device.md)**

> [!IMPORTANT]
> **V6 Preview · In development.** V6 Trial 0.6.8 has been tested on one Raspberry Pi 4 running LibreELEC 13 and Kodi 22 with TuneIn. It mixes Apple Aerial scenes with four silent ESO and NASA clips and adds scene preloading, a duration limit and local favorites. [Download the local-scene V6 Community Preview 0.6.9](https://github.com/ChronoDEV76/AerialRadio/releases/tag/v6-preview-0.6.9). [Explore the V6 preview](https://chronodev76.github.io/AerialRadio/#v6-preview) · [Share feedback](https://github.com/ChronoDEV76/AerialRadio/issues/new?template=device.md).
>
> **Public build · 3.0.4~beta1.** The installation instructions below apply to this experimental build. It uses the same Kodi ID as Aerial and replaces the installed version. Device acceptance for this package is still pending.

## V5 prototype test · One radio session, three scenes

| Dubai | Grand Canyon | Alaskan Jellies |
| :--- | :--- | :--- |
| First test clip | Automatic scene change | Regular screensaver playback |

During the V5 trial, Kodi reported active audio through both clips. The listener then confirmed moving jellyfish and uninterrupted music on the TV. Each new session shuffles the catalog.

## Radio Mode

Enable **Radio Mode (experimental)** in Aerial settings. It is off by default. With no music playing, Aerial follows its original playback path.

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

From a clean checkout of main with Git and Python 3.10+:

~~~sh
python3 -m unittest discover -s tests -v
python3 tools/build.py
(cd dist && sha256sum -c *.zip.sha256)
~~~

The builder reads committed files only. Install the generated Kodi ZIP, not the GitHub source archive. CI runs offline tests and packaging without publishing.

## Credits and distribution

Community fork by **ChronoDEV76**, based on [Aerial 3.0.3 by enen92 and contributors](https://github.com/enen92/screensaver.atv4). See the [original documentation](docs/UPSTREAM.md). No affiliation with Apple, Kodi, TuneIn or LibreELEC.

Original Aerial code and Radio Mode changes are under [GPL-2.0-only](LICENSE). Keep original notices. Apple retains rights in its content. No Apple movies are packaged. See [third-party material](docs/DESIGN.md) for catalog and certificate provenance. Review redistribution terms before publishing binaries.
