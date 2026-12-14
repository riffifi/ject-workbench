# Ject Workbench

![Ject Workbench showing the notes sidebar, Markdown editor and live preview](docs/workbench.png)
A small offline Markdown notebook written in Ject, with Qt Widgets through JQt.
Use the left pane to find notes by title or contents, edit in the middle, and
see a live Markdown preview on the right.

## Run (Linux)

Prerequisites: Ject 1.0, Python 3.10+ with PySide6, and GNU coreutils.
Clone the Workbench and JQt side by side. The Ject dependency is locked to
the same JQt revision as the Qt host checked out below.

```sh
git clone https://github.com/riffifi/jqt
git -C jqt checkout --detach 03c8eeffa3986b5ea7b42551066774e2bd1677ab
git clone https://github.com/riffifi/ject-workbench
cd ject-workbench
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r ../jqt/requirements.txt
ject install --locked
python3 workbench.py
# Optional: a different workspace file in an existing directory
python3 workbench.py "$HOME/my-notes.json"
```

The notebook saves only when you select **Save**. Switching notes or starting
a new one refuses to overwrite unsaved edits. **Discard edits** restores the
last saved contents without modifying the workspace. Save before closing;
this version does not prompt on window close.

The default workspace is workbench-notes.json in the launch directory.
Saves stage a private temporary file and use a same-directory atomic replace.
An invalid workspace is displayed as an error and never silently overwritten.
Use one process per workspace; concurrent editing isn't supported.

## Tests

Run `ject test`. Tests cover note creation and updates, search, validation,
dirty-edit safeguards, preview updates, and save failures.

With PySide6 installed and JQt cloned alongside, run the real Qt widget test:

```sh
QT_QPA_PLATFORM=offscreen PYTHONPATH=../jqt python3 tests/qt_smoke.py "$(command -v ject)"
```

Pass a PNG path as a second argument to capture the populated test window.
