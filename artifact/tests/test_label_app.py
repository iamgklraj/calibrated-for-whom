"""scripts/label_app.py: the local labelling page. It reads only the sheet, saves each label at once, and never
serves a column the preset does not show."""

import importlib.util
import json
import sys
import threading
import urllib.request
from pathlib import Path

import pandas as pd
import pytest

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("label_app", PROJECT / "scripts" / "label_app.py")
app = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = app
_spec.loader.exec_module(app)


@pytest.fixture
def sheet(tmp_path):
    path = tmp_path / "hedge_sheet.csv"
    pd.DataFrame({"item": [0, 1, 2], "reply_body": ["I think so.", "It is 4.", ""], "human_hedged": ["", "", ""],
                  "notes": ["", "", ""], "secret": ["k0", "k1", "k2"]}).to_csv(path, index=False)
    return path


def test_presets_cover_the_three_sheets():
    assert set(app.PRESETS) == {"hedge", "grader", "meaning", "controls"}
    assert app.PRESETS["controls"]["sheet"] == "controls_sheet.csv"
    assert app.PRESETS["grader"]["choices"] == ["CORRECT", "INCORRECT", "NOT_ATTEMPTED", "unsure"]


def test_sheet_path_takes_the_presets_file_unless_another_is_named(tmp_path):
    assert app.sheet_path(tmp_path, app.PRESETS["controls"]) == tmp_path / "controls_sheet.csv"
    assert app.sheet_path(tmp_path, app.PRESETS["controls"], "controls_rest_sheet.csv") == tmp_path / "controls_rest_sheet.csv"


def test_load_items_serves_only_the_shown_columns(sheet):
    items = app.load_items(sheet, app.PRESETS["hedge"])
    assert [set(i) for i in items] == [{"item", "fields", "label", "notes"}] * 3
    assert all("secret" not in json.dumps(i) and "k0" not in json.dumps(i) for i in items)
    assert items[0]["fields"] == {"reply_body": "I think so."}


def test_save_label_writes_the_sheet_at_once_and_keeps_every_other_cell(sheet):
    app.save_label(sheet, app.PRESETS["hedge"], 1, "no", "plain statement")
    df = pd.read_csv(sheet, keep_default_na=False)
    assert df["human_hedged"].tolist() == ["", "no", ""] and df["notes"].tolist() == ["", "plain statement", ""]
    assert df["secret"].tolist() == ["k0", "k1", "k2"] and df["reply_body"].tolist()[0] == "I think so."
    app.save_label(sheet, app.PRESETS["hedge"], 1, "", "")          # clearing a label is allowed
    assert pd.read_csv(sheet, keep_default_na=False)["human_hedged"].tolist() == ["", "", ""]


def test_save_label_keeps_the_sheets_permissions(sheet):
    sheet.chmod(0o644)
    app.save_label(sheet, app.PRESETS["hedge"], 0, "yes", "")
    assert sheet.stat().st_mode & 0o777 == 0o644


def test_save_label_rejects_a_label_outside_the_choices_and_an_unknown_item(sheet):
    with pytest.raises(ValueError):
        app.save_label(sheet, app.PRESETS["hedge"], 0, "maybe", "")
    with pytest.raises(KeyError):
        app.save_label(sheet, app.PRESETS["hedge"], 9, "yes", "")


def test_the_server_round_trip(sheet):
    server = app.make_server(sheet, app.PRESETS["hedge"], port=0)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{port}"
        page = urllib.request.urlopen(base + "/").read().decode()
        assert "<title>" in page and "secret" not in page
        items = json.loads(urllib.request.urlopen(base + "/api/items").read())
        assert len(items["items"]) == 3 and items["preset"]["label"] == "human_hedged"
        req = urllib.request.Request(base + "/api/label", data=json.dumps({"item": 0, "label": "yes", "notes": ""}).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        assert json.loads(urllib.request.urlopen(req).read())["ok"] is True
        assert pd.read_csv(sheet, keep_default_na=False)["human_hedged"].tolist()[0] == "yes"
        bad = urllib.request.Request(base + "/api/label", data=json.dumps({"item": 0, "label": "maybe"}).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(bad)
        assert e.value.code == 400
    finally:
        server.shutdown()
        server.server_close()
