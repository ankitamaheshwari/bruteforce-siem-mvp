import json, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from app.config import settings

def connect():
    Path(settings.database_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.database_path, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn

def now():
    return datetime.now(timezone.utc).isoformat()

def init_db():
    with connect() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS events(event_id TEXT PRIMARY KEY, incident_id TEXT NOT NULL, received_at TEXT NOT NULL, raw_json TEXT NOT NULL, status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS investigations(incident_id TEXT PRIMARY KEY, event_id TEXT NOT NULL, created_at TEXT NOT NULL, result_json TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS approvals(approval_id TEXT PRIMARY KEY, incident_id TEXT NOT NULL, created_at TEXT NOT NULL, status TEXT NOT NULL, proposal_json TEXT NOT NULL, decision_json TEXT);
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT, incident_id TEXT NOT NULL, timestamp TEXT NOT NULL, action TEXT NOT NULL, details_json TEXT NOT NULL);
        ''')

def save_event(event_id, incident_id, raw):
    with connect() as c:
        c.execute("INSERT OR IGNORE INTO events VALUES (?,?,?,?,?)", (event_id, incident_id, now(), json.dumps(raw), "received"))
        return c.execute("SELECT changes()").fetchone()[0] == 1

def save_investigation(incident_id, event_id, result):
    with connect() as c:
        c.execute("INSERT OR REPLACE INTO investigations VALUES (?,?,?,?)", (incident_id, event_id, now(), json.dumps(result)))

def create_approval(approval_id, incident_id, proposal):
    with connect() as c:
        c.execute("INSERT OR IGNORE INTO approvals VALUES (?,?,?,?,?,NULL)", (approval_id, incident_id, now(), "pending", json.dumps(proposal)))

def decide_approval(approval_id, decision):
    with connect() as c:
        cur = c.execute("UPDATE approvals SET status=?, decision_json=? WHERE approval_id=? AND status='pending'",
                        (decision["decision"], json.dumps(decision), approval_id))
        return cur.rowcount == 1

def audit(incident_id, action, details):
    with connect() as c:
        c.execute("INSERT INTO audit(incident_id,timestamp,action,details_json) VALUES(?,?,?,?)",
                  (incident_id, now(), action, json.dumps(details)))

def rows(query, args=()):
    with connect() as c:
        return [dict(r) for r in c.execute(query, args).fetchall()]
