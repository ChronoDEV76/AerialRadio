# Install, verify and roll back

1. Use a test device. Record the Aerial version, current screensaver, wait time, music visualization and automatic update preference. Save a verified copy of the exact old package and settings outside the device. A custom build needs its own backup. Do not rely on the official ZIP to restore local patches.
2. Check the SHA256 against the trusted build output. Transfer only the add-on ZIP to a location Kodi can access. Do not share profiles or backups.
3. In Kodi choose **Add-ons → Install from zip file** and select the package. Proceed only if local policy permits. Do not disable security controls or force a downgrade. The ID is screensaver.atv4.
4. Open **Settings → Interface → Screensaver**. Select **Aerial • Radio Mode**. Open its settings, enable **Radio Mode (experimental)** and leave **Force Offline** off. Leave the optional upstream catalog refresh disabled. If music visualization takes precedence, record the old choice before changing it on the test device.
5. Play a radio station manually. Let the screensaver start. Check continuous sound, scene rotation and remote exit. Follow [the test checklist](TESTING.md).

## Recovery

Exit the screensaver and disable Radio Mode first. If you need the exact prior build, reinstall your verified original package via Kodi. If Kodi refuses an older version, use Kodi's normal uninstall flow, retain user data when offered, then install the original package. Restore settings from your backup if needed. Return the screensaver, visualization and update preferences to their recorded values. Check ordinary audio, video and idle behavior. Stop if the backup is incomplete. No system restore or firmware change is part of this procedure.
