# Maintainer checklist

1. Review the diff against upstream commit 189c2ab, including licensing and third-party material. Verify no private files are tracked.
2. Complete the device and rollback checks in TESTING.md. Do not mark the beta stable before the soak test.
3. When authorized, fork enen92/screensaver.atv4 on GitHub under ChronoDEV76. Check inherited workflows before enabling Actions. The feature branch removes the old automatic submitter.
4. Add the verified fork as origin and push only feature/radio-mode. Set it as the fork default branch for the beta. Do not push tags or push to upstream.
5. Verify the public link, enable private vulnerability reporting and review the release draft. Attach the generated Kodi ZIP and SHA256 only after approval. Keep corresponding source available. Share the announcement only after review.
