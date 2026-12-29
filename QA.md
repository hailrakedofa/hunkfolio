# Hunkfolio 0.2.1 verification

Linux, Chromium 158.0.8127.0, Python 3.12.16, Node 24.24.0, Git 2.56.1. Browser acceptance runs opened the actual standalone HTML in fresh contexts with network offline and used only synthetic fixtures.

| Check | Result |
| --- | --- |
| Core and real Git diff fixture | 10/10 Node tests passed. Covers exact transfer and ambiguity, coordinate shifts, rename/mode/binary notices, strict validation, Unicode, backup reconstruction and notes-only handoff. Core algorithm unchanged from 0.1.1. |
| Local launcher | 1/1 passed: both allowed paths serve exact standalone bytes; unrelated paths return 404. |
| End-to-end review | Opened, marked, wrote notes, added a second snapshot, inspected mismatched notes and read-only history, filtered results, reloaded at the saved location, exported and restored to a second notebook, renamed/deleted locally and dismissed the guide with the keyboard. The stale tab warned before overwrite, made editing read-only, and retained the unsaved draft for backup. No page exceptions or outgoing HTTP(S) observed. |
| Import regressions | Valid file followed by invalid UTF-16, cancelled file selection, repeated selection and an identical follow-up patch were handled. Slow reads could not replace a newer valid/invalid selection, pasted text, or a closed/reopened dialog. |
| Reading desk | File grouping, keyboard section activation and adjacent navigation, next/previous bounds, exact +/- totals, state filtering, stable focus when selecting via mobile index, empty-filter recovery, note persistence and the optional wrap toggle passed. Explicit signs accompany color. The blocked-storage fallback retained notes in a downloadable JSON backup. |
| Reflow | At 320, 360, 390, 600, 700, 701, 768, 920, 1024, 1280 and 1600 CSS pixels the page stayed within the viewport. Extra-long identifiers and notes did not expand the page; unwrapped code scrolled only inside the reader. Reduced motion was enabled in the new reading-desk test. |
| Large coordinate gutters | The previous 0.2.0 candidate failed when old/new 3999 overlapped at a 320px viewport. 24 real Chromium geometry checks now pass, covering same-row 4- and 6-digit old/new numbers, asymmetric digit growth beyond the first 240 rows, both line wrapping modes, and 320/390/1280 CSS-pixel viewports. DOM Range glyph bounds verify distinct number and code surfaces. Long unwrapped code scrolls locally. |
| Visual check | Compared the previous and current library/desk at 1280×840 and 390×844. Narrow screens show the diff before the index; desktop keeps the active patch and its state and note visible together. docs/desk.jpg is the actual redesigned page with sample data. |
| Contrast spot check | Body text/white 15.26:1; secondary/white 7.26:1; command blue/white 8.37:1; secondary index text/charcoal 8.70:1. This checks these pairs, not full WCAG conformance. |

Not verified: native Windows/macOS; Safari, Firefox, real mobile hardware, screen-reader user testing, or a broad third-party corpus. Available space and persistence vary by browser. Virtual viewport testing is not native hardware testing. The app doesn't validate a patch's base, execute reviewed code or determine review correctness. Reproduction commands are in README.md.
