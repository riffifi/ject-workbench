"""Test the real Qt application and optionally capture a populated screenshot."""
import json
import sys
import tempfile
from pathlib import Path

from PySide6 import QtCore, QtTest, QtWidgets
from qt_host import Host
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workbench import skin, style


def wait(predicate):
    for _ in range(300):
        if predicate():
            return
        QtTest.QTest.qWait(20)
    raise AssertionError("Timed out waiting on Ject Workbench")


def click(widget):
    QtTest.QTest.mouseClick(widget, QtCore.Qt.MouseButton.LeftButton)


def idle(window):
    wait(lambda: not window.pending and not window.queue)
    assert window.failure is None, window.failure


app = QtWidgets.QApplication([])
app.setQuitOnLastWindowClosed(False)
style(app)
with tempfile.TemporaryDirectory(prefix="ject-workbench-test-") as tmp:
    path = Path(tmp) / "personal-notes.json"
    path.write_text(json.dumps({
        "version": 1, "next_id": 3,
        "notes": [
            {"id": 1, "title": "Weekend field notes",
             "body": "# Weekend field notes\n\n**Saturday route**\n\n- Start at the riverside path\n- Take the camera\n- Compare café notes afterward\n\n> Good ideas usually show up halfway through the walk."},
            {"id": 2, "title": "Reading queue", "body": "A short list of essays."},
        ],
    }), encoding="utf8")

    def start():
        w = Host([sys.argv[1], "run", "--", str(path)])
        wait(lambda: w.built and not w.pending)
        assert w.failure is None
        skin(w)
        QtTest.QTest.qWait(50)
        return w

    w = start()
    try:
        controls = w.widgets
        assert controls["notes"].count() == 2
        assert controls["body"].height() >= int(w.height() * 0.65)
        assert controls["body"].width() > controls["notes"].width()
        assert controls["search"].placeholderText() == "Search titles and notes"
        controls["notes"].setCurrentRow(0)
        idle(w)
        assert controls["title"].text() == "Weekend field notes"
        assert "Good ideas" in controls["preview"].toPlainText()
        if len(sys.argv) > 2:
            assert w.grab().save(sys.argv[2])
        controls["body"].setPlainText("# Updated\n\nNew draft")
        idle(w)
        assert "New draft" in controls["preview"].toPlainText()
        click(controls["new"])
        idle(w)
        assert "before starting" in controls["status"].text()
        click(controls["save"])
        idle(w)
        assert "Saved" in controls["status"].text()
        assert json.loads(path.read_text())["notes"][0]["body"] == "# Updated\n\nNew draft"
        controls["search"].setFocus()
        QtTest.QTest.keyClicks(controls["search"], "reading")
        idle(w)
        assert controls["notes"].count() == 1
        assert controls["notes"].item(0).text() == "Reading queue"
    finally:
        w.shutdown()
        w.close()

    w = start()
    try:
        w.widgets["notes"].setCurrentRow(0)
        idle(w)
        assert w.widgets["body"].toPlainText() == "# Updated\n\nNew draft"
    finally:
        w.shutdown()
        w.close()
    bad = b'{invalid JSON'
    path.write_bytes(bad)
    w = start()
    try:
        assert "Unable to open workspace" in w.widgets["error"].text()
        assert "save" not in w.widgets
        assert path.read_bytes() == bad
    finally:
        w.shutdown()
        w.close()
print("Real Qt smoke passed: edit, preview, save, search, reopen, malformed file protection")
