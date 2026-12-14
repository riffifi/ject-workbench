# Ject Workbench

![Ject Workbench showing the notes sidebar, Markdown editor and live preview](docs/workbench.png)

An offline Markdown notebook written in Ject, with native Qt Widgets through
JQt. Find notes by title or contents on the left, edit in the middle, and
see the live Markdown preview on the right. The app theme is embedded, so
it does not depend on the working directory or an external stylesheet.

## Run on Linux

Install Ject 1.0, Rust/Cargo, a C++17 toolchain and pkg-config, and the Qt 6
Widgets development libraries. For example, Qt 6 is available on Debian or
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

Use **Save note** to persist your edits. Switching notes or starting a new
one refuses to overwrite unsaved edits. **Discard edits** restores the last
saved contents without changing the workspace. Closing with unsaved edits asks whether to save, discard, or cancel. Cancel
is the default, and a failed save keeps the note open.

The default workspace is `workbench-notes.json`, relative to the directory
from which you launched Ject. Saves stage a private temporary file and use a
same-directory atomic replace. An invalid workspace produces an error window
rather than being overwritten. Run only one process per workspace.

## Tests

```sh
ject test
QT_QPA_PLATFORM=offscreen ject run -- --smoke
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
