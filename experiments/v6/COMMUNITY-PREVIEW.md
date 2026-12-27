# AerialRadio V6 Community Preview 0.6.9

This experimental Kodi add-on targets Raspberry Pi 4 with ARM64 LibreELEC 13,
Kodi 22, system Python with Pillow, a RAM mount, and the FFmpeg ABI described
in [the design notes](../../docs/DESIGN.md). Install the Kodi ZIP through
Add-ons → Install from zip file. Select AerialRadio V6 Trial in the screensaver
settings and set Player visualisation to None when testing with TuneIn.

This edition includes four silent ESO and NASA clips and operates without
network video requests. Credits and changes appear in the included CREDITS.txt.
The GPL-2.0-only license applies to the source code.

This build shares the Kodi ID of earlier private V6 trials. Keep the ZIP
of your previous build if you want to restore it. The original Aerial add-on
uses a different ID.

The preceding trial was tested on one Raspberry Pi 4. A blue display was
reported once and its cause remains open. The community build was checked
offline. Report your hardware, operating system, Kodi build and behavior
using the repository's device test issue template.

## Rebuild

Obtain the four original MP4 files listed in curation-v6.csv for IDs 1, 2,
17 and 19. Name them 1.mp4, 2.mp4, 17.mp4 and 19.mp4. The renderer verifies
the source hashes. It uses Python GI bindings for GStreamer and the
GStreamer H.264 decoder, x264 encoder and MP4 plugins.

Run these commands from the repository root with separate source and output
directories. The prepared media directory must be empty.

    python3 experiments/v6/render_review.py /path/to/originals /path/to/prepared
    python3 experiments/v6/build_trial.py /path/to/prepared dist

The ZIP includes the corresponding credits and code license. Encoder and
archive metadata differences can affect the ZIP checksum when rebuilding.
