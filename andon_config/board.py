"""Minimal local Andon board: trigger / ack / close with a full event log."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from flask import Flask, redirect, request

DB = Path(__file__).with_name("andon.sqlite")


def create_app(db: Path = DB) -> Flask:
    app = Flask(__name__)
    app.config["DB"] = str(db)

    def q(sql, args=(), one=False):
        con = sqlite3.connect(app.config["DB"])
        con.row_factory = sqlite3.Row
        rows = con.execute(sql, args).fetchall()
        con.commit()
        con.close()
        return (rows[0] if rows else None) if one else rows

    @app.get("/")
    def board():
        stations = q("SELECT * FROM stations WHERE enabled=1")
        alarms = q("SELECT * FROM alarms ORDER BY severity")
        events = q(
            "SELECT e.*, s.name station, a.label alarm FROM events e "
            "JOIN stations s ON s.id=e.station_id JOIN alarms a ON a.code=e.alarm_code "
            "ORDER BY e.id DESC LIMIT 50")
        open_events = q("SELECT COUNT(*) c FROM events WHERE closed_at IS NULL")[0]["c"]
        rows = "".join(
            f"<tr><td>#{e['id']}</td><td>{e['station']}</td><td>{e['alarm']}</td>"
            f"<td>{e['triggered_at']}</td><td>{e['acked_at'] or '—'}</td>"
            f"<td>{e['closed_at'] or ('<a href=/ack/%d>ACK</a> / <a href=/close/%d>CLOSE</a>' % (e['id'], e['id']))}</td></tr>"
            for e in events)
        st = "".join(
            f"<form method=post action=/trigger style=display:inline>"
            f"<input type=hidden name=station value='{s['id']}'>"
            f"<b>{s['name']}</b> <select name=alarm>" +
            "".join(f"<option value='{a['code']}'>{a['label']} (L{a['severity']})</option>" for a in alarms) +
            f"</select> <button>🔔 CALL</button></form>"
            for s in stations)
        return (f"<h1>Andon Board — {open_events} open</h1><div>{st}</div>"
                f"<table border=1 cellpadding=4><tr><th>#</th><th>Station</th><th>Alarm</th>"
                f"<th>Triggered</th><th>Acked</th><th>Actions</th></tr>{rows}</table>")

    @app.post("/trigger")
    def trigger():
        q("INSERT INTO events(station_id,alarm_code) VALUES(?,?)",
          (request.form["station"], request.form["alarm"]))
        return redirect("/")

    @app.get("/ack/<int:eid>")
    def ack(eid):
        q("UPDATE events SET acked_at=datetime('now') WHERE id=? AND acked_at IS NULL", (eid,))
        return redirect("/")

    @app.get("/close/<int:eid>")
    def close(eid):
        q("UPDATE events SET closed_at=datetime('now') WHERE id=? AND closed_at IS NULL", (eid,))
        return redirect("/")

    return app


if __name__ == "__main__":
    create_app().run(port=5000)
