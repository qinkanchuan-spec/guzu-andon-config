"""Tests: config validation and event lifecycle."""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from andon_config.generator import SCHEMA, generate, load_config  # noqa: E402


def test_load_and_generate(tmp_path):
    cfg = load_config(Path(__file__).resolve().parent.parent / "config" / "andon.yaml")
    assert len(cfg["stations"]) == 4
    db = generate(cfg, tmp_path / "t.sqlite")
    con = sqlite3.connect(db)
    assert con.execute("SELECT COUNT(*) FROM stations").fetchone()[0] == 4
    assert con.execute("SELECT COUNT(*) FROM escalation_rules").fetchone()[0] == 3


def test_duplicate_alarm_rejected(tmp_path):
    import yaml
    p = tmp_path / "bad.yaml"
    p.write_text(yaml.safe_dump({
        "stations": [{"id": "A", "name": "X"}],
        "alarms": [{"code": "E", "label": "x", "severity": 1},
                   {"code": "E", "label": "y", "severity": 2}]}), encoding="utf-8")
    try:
        load_config(p)
        assert False, "should raise"
    except ValueError:
        pass


def test_board_lifecycle(tmp_path):
    from andon_config.board import create_app
    cfg = load_config(Path(__file__).resolve().parent.parent / "config" / "andon.yaml")
    db = generate(cfg, tmp_path / "b.sqlite")
    app = create_app(db)
    c = app.test_client()
    assert c.post("/trigger", data={"station": "ST-01", "alarm": "EQUIP"}).status_code == 302
    con = sqlite3.connect(db)
    eid = con.execute("SELECT id FROM events").fetchone()[0]
    c.get(f"/ack/{eid}")
    c.get(f"/close/{eid}")
    row = con.execute("SELECT acked_at, closed_at FROM events WHERE id=?", (eid,)).fetchone()
    assert row[0] and row[1]
