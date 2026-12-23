# Design and limitations

The original add-on avoids active media. Bypassing that check and starting a second video replaced the radio in prototype tests. The fork instead handles audio-only playback before that check when explicitly enabled. The original code handles all other cases.

Kodi displays JPEGs from a private temporary directory on /dev/shm. A file lock limits concurrent readers to one Radio Mode window. One Python child per scene opens the HTTPS movie, selects H.264 stream zero, samples every third decoded frame, scales to 1280×720 and writes JPEGs by atomic rename. The GUI retains 12 frames for asynchronous loading. It waits up to 22 seconds for a frame. Four consecutive scenes with fewer than 64 delivered frames end the session. A new session starts a fresh shuffle and avoids the last recorded index if Kodi still holds it.

## Experimental decoder

The worker uses ctypes with Linux little-endian AArch64 LP64 FFmpeg layouts. It checks libavformat 63, libavcodec 63, libavutil 61 and libswscale 10. Offsets in bytes include AVFormatContext.streams 48, AVStream.codecpar 16, AVCodecParameters.codec_id 4, AVPacket.stream_index 36, AVFrame.linesize 64 and AVFrame.width 104. A major-version check cannot guarantee layout compatibility. Incompatible binaries may crash the child. The child shares Kodi's user privileges. Process separation is not a security sandbox. Replace offsets with compiled, versioned bindings before broad deployment.

Needs /usr/bin/python3 with Pillow, FFmpeg HTTPS/TLS and MOV support, /dev/shm, and the thermal_zone0 sensor. The child limits virtual memory to 1100 MiB and disables core dumps. Periodic guards exit below 128 MiB of free RAM-disk space or at 79 °C. These are experimental cutoffs. A hard crash can leave temporary frames until cleanup or reboot. Kodi may maintain its own texture cache.

## Third-party material

Radio Mode uses a fixed list derived from [Apple resources-15.tar](https://sylvan.apple.com/Aerials/resources-15.tar), entries.json SHA256 1d58c26e5071d2ad5803dd9df96c4ea691b6cc49ea1e23207e80ded34a648e82. Only basenames and scene labels are included. The separate upstream entries.json serves normal Aerial playback. Availability may change.

The Radio Mode worker uses a per-process [Apple public root certificate](https://www.apple.com/appleca/AppleIncRootCertificate.cer) from [Apple PKI](https://www.apple.com/certificateauthority/). No system trust changes. Verify the DER fingerprint in the test suite before replacing it. The original non-radio playlist code still includes legacy HTTP paths. The optional Apple refresh uses HTTP and tar extraction. Leave it disabled. HTTPS statements here apply only to Radio Mode.
