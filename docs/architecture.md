# Architecture

The build inlines the exact CSS, JS and synthetic sample into one portable file. No runtime dependencies, external scripts/fonts, analytics, dynamic HTML from patches or Git operations.

- **core.js:** strict line-counted patch parser, exact one-to-one anchors across consecutive revisions. Compares path pair, type, original section heading and complete content, not absolute line numbers. Duplicate or changed anchors do not transfer state. Binary records never carry automatically. Unmatched notes keep their original revision and accumulate separately.
- **app.js:** review shelf, file/section queue, note editor, immutable history, transaction-checked IndexedDB storage, exports and restore-as-copy. File reads have generation tokens; old reads cannot revive stale data and submit requires a validated latest input. Saves serialise and compare the last known record version. Restores validate schema, patch sizes, line counts, mark counts and note fields; match history is recomputed, not trusted from backup.
- **start.py:** optional loopback-only, read-only two-path server. No repository access, directory listing, arbitrary file access or notebook POST endpoint.
- **tests:** real Git-generated patch fixture plus synthetic edge cases, HTTP allowlist tests and real offline Chromium acceptance.

## Next useful milestones

1. Observe reviewers return to their own patches over a week; establish whether this saves enough re-reading to justify a second tool.
2. Add optional Git difftool integration and explicit base/target provenance, without credentials. Never infer a base for a raw diff.
3. Add whitespace/side-by-side display without weakening exact matching; extend browser/native OS and assistive-technology checks.
4. Manual note reattachment with visible provenance and undo. Never mark changed code read based on a fuzzy match.
