"""Andon config generator: validate YAML, emit SQLite schema + seed data."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import yaml

SCHEMA = """
CREATE TABLE IF NOT EXISTS stations (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, enabled INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS alarms (
  code TEXT PRIMARY KEY, label TEXT NOT NULL, severity INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  station_id TEXT NOT NULL REFERENCES stations(id),
  alarm_code TEXT NOT NULL REFERENCES alarms(code),
  triggered_at TEXT NOT NULL DEFAULT (datetime('now')),
  acked_at TEXT, closed_at TEXT,
  note TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS escalation_rules (
  severity INTEGER PRIMARY KEY,
  ack_within_min INTEGER NOT NULL,
  notify TEXT NOT NULL
);
"""


def load_config(path: str | Path) -> dict:
    cfg = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not cfg.get("stations"):
        raise ValueError("config.stations is empty")
    if not cfg.get("alarms"):
        raise ValueError("config.alarms is empty")
    codes = set()
    for a in cfg["alarms"]:
        if a["code"] in codes:
            raise ValueError(f"duplicate alarm code {a['code']}")
        codes.add(a["code"])
    severities = {a["severity"] for a in cfg["alarms"]}
    for e in cfg.get("escalation", []):
        if e["severity"] not in severities:
            raise ValueError(f"escalation for unknown severity {e['severity']}")
    return cfg


def generate(cfg: dict, db_path: str | Path) -> Path:
    db = Path(db_path)
    con = sqlite3.connect(db)
    con.executescript(SCHEMA)
    con.execute("DELETE FROM stations")
    con.execute("DELETE FROM alarms")
    con.execute("DELETE FROM escalation_rules")
    con.executemany("INSERT INTO stations(id,name) VALUES(?,?)",
                    [(s["id"], s["name"]) for s in cfg["stations"]])
    con.executemany("INSERT INTO alarms(code,label,severity) VALUES(?,?,?)",
                    [(a["code"], a["label"], a["severity"]) for a in cfg["alarms"]])
    con.executemany("INSERT INTO escalation_rules(severity,ack_within_min,notify) VALUES(?,?,?)",
                    [(e["severity"], e["ack_within_min"], ",".join(e["notify"]))
                     for e in cfg.get("escalation", [])])
    con.commit()
    con.close()
    return db
