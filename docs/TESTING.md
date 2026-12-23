# Compatibility and release gates

| Evidence | Status |
| --- | --- |
| V5 prototype on Raspberry Pi 4, LibreELEC 13 Beta 1, Kodi 22 RC2 ARM64 | TuneIn continued during Dubai and Grand Canyon test excerpts. User confirmed moving jellyfish with music. |
| Catalog | 114 unique paths, 52 labels. Range reads identified AVC 1920×1080 metadata. Full playback of every scene remains unverified. |
| Packaged 3.0.4~beta1 | Local offline tests only. Device acceptance pending. |
| Other boards, OS builds, Kodi releases and FFmpeg layouts | Untested |

## Manual acceptance before release

- Verify clean ZIP installation and rollback on a spare device. Confirm English and Dutch settings and default-off behavior.
- Check normal video and Aerial behavior, forced offline mode, radio, local music, paused playback, remote exit and return to Kodi.
- Watch two full transitions. Compare the picture with the scene log. A submitted frame count cannot prove HDMI output.
- Try unavailable content in a controlled lab. Check timeout, retries and child cleanup. Avoid disrupting a production network.
- Run a 24–48 hour soak. Record temperature, RAM, RAM-disk space, child count, audio interruptions, cache growth and failures. Stop on repeated crashes or storage pressure.
- Check updates and restoration of the previous version. Record the actual versions tested.

Only share sanitized Aerial Radio log lines. Do not attach full Kodi logs, URLs with tokens, profiles or backups.
