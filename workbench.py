#!/usr/bin/env python3
"""Desktop launcher and visual theme; app state stays in Ject."""
import argparse
import sys
from pathlib import Path

from PySide6 import QtGui, QtWidgets

HERE = Path(__file__).resolve().parent


def style(app):
    app.setStyle("Fusion")
    app.setFont(QtGui.QFont("Sans Serif", 10))
    app.setStyleSheet("""
QMainWindow, QWidget { background: #151923; color: #e7eaf2; }
QWidget#toolbar { background: #202636; border: 1px solid #30394d; border-radius: 12px; }
QLabel#wordmark { color: #f2f5fc; font-size: 20px; font-weight: 700; padding: 7px 12px; }
QLabel#tagline { color: #a2adc6; font-size: 12px; }
QLabel#search_caption, QLabel#edit_caption, QLabel#preview_caption {
  color: #a6b7de; font-size: 13px; font-weight: 650; padding: 6px 1px;
}
QLineEdit, QPlainTextEdit, QTextBrowser, QListWidget {
  background: #202636; color: #eef1f8; border: 1px solid #34415a;
  border-radius: 9px; selection-background-color: #364979; padding: 10px;
}
QLineEdit:focus, QPlainTextEdit:focus, QListWidget:focus { border-color: #879dff; }
QLineEdit#title { font-size: 17px; font-weight: 650; }
QPlainTextEdit#body { font-family: monospace; font-size: 14px; }
QTextBrowser#preview { font-size: 14px; }
QListWidget::item { padding: 10px; border-radius: 5px; }
QListWidget::item:selected { background: #33466f; color: white; }
QPushButton { background: #273148; color: #eef1f8; border: 1px solid #404d69;
    border-radius: 7px; padding: 8px 13px; font-weight: 600; }
QPushButton:hover { background: #344469; }
QPushButton:pressed { background: #465b8a; }
QPushButton#save { background: #a4b4ff; color: #161c32; border: 1px solid #a4b4ff; }
QPushButton#save:hover { background: #bfcbff; }
QPushButton#save:pressed { background: #8fa2fc; }
QLabel#status { color: #a2adc6; padding: 5px 10px 7px; font-size: 12px; }
QSplitter::handle { width: 5px; background: #151923; }
""")
    palette = app.palette()
    palette.setColor(QtGui.QPalette.ColorRole.PlaceholderText, QtGui.QColor("#929db5"))
    app.setPalette(palette)


def skin(window):
    central = window.centralWidget()
    if central is None or central.layout() is None:
        return
    central.layout().setContentsMargins(18, 16, 18, 8)
    wordmark = window.widgets.get("wordmark")
    if wordmark is not None:
        wordmark.parentWidget().setObjectName("toolbar")


def launch():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", nargs="?", type=Path)
    parser.add_argument("--ject", default="ject")
    parser.add_argument("--jqt", type=Path, default=HERE.parent / "jqt")
    args = parser.parse_args()
    sys.path.insert(0, str(args.jqt.resolve()))
    from qt_host import Host

    class StyledHost(Host):
        def message(self, msg):
            super().message(msg)
            if msg.get("type") == "ui" and self.built:
                skin(self)

    command = [args.ject, "run", "--"]
    command.append(str((args.workspace or Path("workbench-notes.json")).resolve()))
    app = QtWidgets.QApplication([])
    style(app)
    import os
    os.chdir(HERE)
    window = StyledHost(command)
    app.aboutToQuit.connect(window.shutdown)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(launch())
