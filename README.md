# Hunkfolio

An offline notebook for the **second pass** of a code review. When a patch changes, see which sections are new, keep the private notes that still fit, and pick up where you stopped.

![Hunkfolio's local review desk](docs/desk.jpg)

## Try it in a minute

Download **Hunkfolio.html** and open it in a modern browser. Unzip first if you downloaded the source archive. No runtime, install, repository access or account required.

1. Choose **Open sample notebook**. The first snapshot has three sections. One is read; another has a question about a short-query limit.
2. Choose **Load sample follow-up patch**. Now four sections, two with exact matches and two to re-read. The changed limit does not inherit its former mark or note: find the original in the **previous note without an exact match** section. The unchanged title-ranking hunk keeps its mark and note.
3. Mark a section **Follow up**, write a note, and try filtering by filename, code or note text. **Export notes** produces a Markdown handoff without patch bodies.
4. Reopen your notebook to resume at the last selected section.

## Bring your own review

Export the **whole** change against the same base on both review rounds. For a branch based on main:

    git diff --no-color --no-ext-diff --no-textconv main...HEAD > review.diff

Choose **New review**, give it a name and select/drop the file or paste a diff. After a push, export again and choose **Add revision**. Do not supply only the latest commit; that could omit existing changes. The app cannot verify that exports share a base. For unstaged changes omit main...HEAD; for staged changes replace it with --cached. Older Windows PowerShell may redirect as UTF-16; use Git Bash to keep UTF-8. UTF-16 and other non-UTF-8 encodings are rejected, with an instruction to re-export. Cancelling a file selection clears the draft; reselect or paste a patch. The create/add action stays disabled during reading and until the patch parses.

Review individual hunks as **To review / Read / Follow up**. Keep questions below the active hunk. The section index groups hunks by file. On a phone, tap **Show index** to jump to a different hunk. The arrows above the filename step through matching sections. With the diff focused, **Alt + ↑ / ↓** does the same. **Wrap lines** fits long code inside the reader without altering its contents. Use **Next unread**, filters and immutable previous snapshots. Marks denote what you have read, not an approval or a guarantee that unchanged code still behaves the same.

## Save, move and remove

- IndexedDB stores reviews locally when available. If blocked, the header says **Memory only**: export before leaving. Clearing site data clears notebooks. Direct-file storage depends on the browser; moving the HTML or switching browser may hide old notebooks.
- For one stable origin use **python3 start.py** (Windows: **py start.py**), included in the source ZIP. It serves just this HTML at http://127.0.0.1:8764/ . No patch is sent back to the server. File and localhost have separate stores; transfer via backup. If the port is busy, close the previous launcher or open the HTML directly.
- **Export backup** includes raw source and notes for every revision. Keep it private. Restore supports backups up to 24 MB and always creates a new copy. Start separate notebooks for very large series. **Export notes** omits patch bodies; handwritten notes and filenames can still be sensitive. **Manage** renames or removes one local notebook, not source files.
- A stale tab cannot silently overwrite a newer save. If the app reports a conflict, export before reloading. No data is uploaded or encrypted by the app.

## Fit and limits

Useful for interrupted, offline and multi-round reviews of meaningful patches, particularly when several parts of one file change independently. The host is still better for small one-pass changes, team conversation, approvals, CI and merging. Hunkfolio never executes submitted source, sends comments, or diagnoses correctness.

One UTF-8 unified Git diff per revision. Up to 12 revisions, 1.2M characters, 25,000 lines and 3,000 sections per patch. Standard a/ and b/ path prefixes. Supports quoted UTF-8 paths, several hunks, missing final newlines, file additions/deletions, renames, mode changes and binary-change *notices*. Binary contents need separate inspection. Git binary payloads, combined merge diffs and multi-commit email patches aren't supported. Notes are per hunk, not per line. Clipboard pastes follow browser newline conventions; select a file to retain exact decoded content.

## Develop

The released HTML is already built. Python 3.10+ for build; optional launcher Python 3.8+. Node 20+ and Git are for tests, not end users.

    python3 build.py
    node --test tests/core.test.cjs
    python3 tests/launcher.py
    python3 tests/browser.py
    python3 tests/import_reflow.py
    python3 tests/reading_desk.py
    python3 tests/gutters.py

The UI test optionally needs Playwright and a local Chromium executable (set CHROMIUM to its path). Set HF_SCREENSHOT to save a demo screenshot. [Design notes](docs/design.md) · [Evidence and alternatives](docs/problem.md) · [Architecture and roadmap](docs/architecture.md) · [Verification](QA.md).

## License

[MIT](LICENSE). The same notice is embedded in the standalone HTML.
