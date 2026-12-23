# Draft announcements — unpublished

## Kodi and LibreELEC forums

**[Testers wanted] Aerial Radio Mode for LibreELEC 13 on Raspberry Pi 4**

I wanted to keep TuneIn playing while watching aerial scenes. My prototype now shows silent moving images using a separate decoder while Kodi keeps playing music. Thanks to enen92 and the original Aerial contributors.

I am looking for testers with a spare Raspberry Pi 4 setup. The target is 720p at about eight image changes per second. The package shares the original add-on ID and is experimental. Please review the compatibility and rollback notes before testing. Feedback on audio continuity, remote exit and longer sessions is especially welcome.

Project link to verify before posting: https://github.com/ChronoDEV76/screensaver.atv4

## Upstream discussion

Would you be open to an optional audio-only screensaver path? The prototype avoids Kodi Player calls and uses a bounded RAM queue. I would like feedback on a portable decoder interface before proposing a merge. The current FFmpeg structure offsets are platform-specific.
