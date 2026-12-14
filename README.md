# Ject Workbench

![Ject Workbench showing the notes sidebar, Markdown editor and live preview](docs/workbench.png)

An offline Markdown notebook written in Ject, with native Qt Widgets through
JQt. Find notes by title or contents on the left, edit in the middle, and
see the live Markdown preview on the right. The app theme is embedded, so
it does not depend on the working directory or an external stylesheet.

## Run on Linux

Install Ject 1.0, Rust/Cargo, a C++17 toolchain and pkg-config, and the Qt 6
Widgets development libraries, plus GNU coreutils and iconv. For example, Qt 6 is available on Debian or
Ubuntu as `qt6-base-dev`. GNU coreutils is needed for atomic note saves.

```sh
git clone https://github.com/riffifi/ject-workbench
cd ject-workbench
ject install --locked
ject run
# Optional: a different workspace file in an existing directory
ject run -- "$HOME/my-notes.json"
```

Ject builds the Qt bridge when required, using the system Qt libraries. No
Python, separate Qt-host checkout, launcher, or manual CMake build is needed.
The application manifest explicitly trusts its pinned native JQt dependency.
Review that pin before running, as native code executes with your permissions.
In your own app, inspect JQt first, then authorize it with `ject native trust jqt`.

Use the native menus or keyboard shortcuts: **Ctrl+N** for a new note,
**Ctrl+S** to save, **Ctrl+F** to focus notebook search, and **Ctrl+W** to
close the window. Menu actions follow the same unsaved-edit rules as the
toolbar and window close button.

![Native File menu showing New, Save, and Close shortcuts](docs/file-menu.png)

The open menu is an offscreen Qt capture overlaid onto the actual app window.

**File → Import Markdown** opens a UTF-8 Markdown file (up to 256 KiB)
as a new unsaved draft, using its filename as the note title. Save or
discard current edits before importing. **File → Export Markdown** writes
the editor's current Markdown, including unsaved edits, to a new file.
It never overwrites an existing path (including a link) and does not
change or save the notebook. The destination filesystem must support
hard links.

![Qt Markdown import picker over Workbench](docs/file-dialog.png)

Actual offscreen Qt picker and app captures composited to show the dialog.

Use **Save note** to persist your edits. Switching notes or starting a new
one refuses to overwrite unsaved edits. **Discard edits** restores the last
saved contents without changing the workspace. Closing with unsaved edits asks whether to save, discard, or cancel. Cancel
is the default, and a failed save keeps the note open.

The default workspace is `workbench-notes.json`, relative to the directory
from which you launched Ject. Saves stage a private temporary file and use a
same-directory atomic replace. Before reading a workspace, Workbench locks
its canonical path until the process exits. If another Workbench already
holds the lock, close that instance and try again. A failed open leaves the
workspace file unchanged.

On local Linux filesystems, relative paths and symlinks to existing files
resolve to the same workspace. New workspaces are supported through symlinked
parent directories; dangling file symlinks and hard-linked workspaces are
rejected. The directory must be writable to create the adjacent hidden
lock sidecar. Names ending in `.jqt-lock` or `.jqt-lock.rmlock` are
reserved, including as export destinations. This protects cooperating Workbench instances,
not older versions or external editors; network filesystems and mount aliases
are not supported.

### Native status bar

The bottom bar keeps the last action message on the left and the current
save state and word count on the right. It counts whitespace-delimited
tokens in the Markdown source, excluding the note title. Undoing edits back
to the saved contents clears the unsaved indicator; exporting does not.

![Workbench status bar showing unsaved edits and 41 words](docs/status-bar.png)

### Heading outline

The outline is hidden until you choose **Edit → Toggle heading outline**
or press **Ctrl+Shift+O**. Use **↑/↓** to select a heading and **Enter** to
move the caret to its source line. Duplicate titles are disambiguated by
line number. Jumping only moves the caret and focus; it does not change,
save, or discard the note, and Undo history remains available.

The outline recognizes top-level ATX lines (such as `## Route notes`) and
single-line Setext headings (underlined with `=` or `-`). It skips Markdown
top-level backtick and tilde fenced blocks and recognizes LF, CRLF and CR
line endings. It does not attempt full CommonMark parsing of nested blocks
or multi-line Setext headings. At most the first 500 headings are shown.

![Workbench outline jumping to a duplicate heading in an unsaved article](docs/outline.png)

## Tests

```sh
ject test
QT_QPA_PLATFORM=offscreen ject run -- --smoke
bash tests/workspace-lock.sh
```

Model and controller tests cover creation, updates, search, validation,
dirty-edit guards, preview patches, and save failures. The offscreen smoke
uses real Qt Widgets and checks that the Qt ready callback returns to Ject
and closes the application.

To regenerate the README image using the real Workbench UI and sample notes:

```sh
QT_QPA_PLATFORM=offscreen ject run -- --capture docs/workbench.png
```

The capture is opt-in and does not open or modify your notebook.

### Unsaved changes

![Native Save, Discard, and Cancel dialog over the Workbench](docs/close-confirmation.png)

Offscreen captures of the actual Workbench and Qt dialog, overlaid so the
modal is visible in the screenshot.


For a manual end-to-end file-picker check, create a small Markdown text file,
launch Workbench, then choose **File → Import Markdown** and select that file.
Verify the draft and preview, choose **File → Export Markdown**, and use a
different name. Compare the output, then close and select **Discard** to verify
that exporting did not save the notebook.
