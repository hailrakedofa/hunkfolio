# A reading desk for a second pass

Two directions were considered. A continuous review journal would put all notes and diffs in a single quiet document; it suits handing a finished review to someone else. It was rejected as the main workspace because jumping from a question back to a different file is a primary task. The Markdown export still serves that reading order.

The chosen design keeps a file-and-line index beside one actual patch section. File, function, old/new coordinates and change signs identify the active change before the reader sees any note. Revision and progress stay separate from the code. Read state is an explicit action; an unchanged code block is never silently treated as approval. The current hunk is distinguished by background, a leading bar and text; insertions and deletions keep their plus/minus signs. Color is not the only signal.

On narrow screens, a single index toggle replaces a tall navigation list that formerly buried the patch. Picking a location closes the index and focuses the file heading. Code can be scrolled natively or wrapped without modifying its contents. Old and new line-number columns reserve independent widths for the largest displayed coordinates in the entire section, including rows not yet rendered. Edits, state, snapshot and exports remain local.

## Research

- [GitHub: reviewing proposed changes](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/reviewing-proposed-changes-in-a-pull-request). File navigation and marking files viewed are distinct tasks. Here they operate on individual hunks, not whole files.
- [IntelliJ IDEA: Differences viewer](https://www.jetbrains.com/help/idea/differences-viewer.html). A unified view and explicitly stepping between differences are useful on a small display. This notebook steps through only the sections that match the current filter.
- [VS Code: tips and tricks](https://code.visualstudio.com/docs/editing/getting-started/tips-and-tricks). Diff navigation and inline comparison informed a keyboard-readable, one-column code region rather than a simulated editor with inaccessible controls.
- [Git: diff format](https://git-scm.com/docs/git-diff). The paired coordinates and signs are the input's native structure; the page need not invent a visualization for them.

These references informed workflow choices, not visual or asset reuse. The interface, mark, sample patch and screenshot are original. Type is provided by the OS; the distributed app has no dependencies, remote fonts, icons, or image assets.
