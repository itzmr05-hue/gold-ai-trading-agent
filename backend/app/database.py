import sqlite3
from .config import DATABASE_PATH

def connect():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            symbol TEXT, side TEXT, entry REAL, stop_loss REAL, take_profit REAL,
            lots REAL, result TEXT, pnl REAL, notes TEXT)""")

def all_trades():
    with connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM trades ORDER BY id DESC LIMIT 500").fetchall()]

def insert_trade(t):
    with connect() as db:
        cur = db.execute("INSERT INTO trades(symbol,side,entry,stop_loss,take_profit,lots,result,pnl,notes) VALUES(?,?,?,?,?,?,?,?,?)", (t.get("symbol","XAUUSD"),t["side"],t["entry"],t["stop_loss"],t.get("take_profit"),t.get("lots",0),t.get("result","OPEN"),t.get("pnl",0),t.get("notes","")))
        return cur.lastrowid
