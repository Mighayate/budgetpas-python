"""Lapisan database (SQLite): koneksi, skema, akun pengguna, dan impor/ekspor data.

Semua data keuangan punya kolom `user_id`, jadi tiap akun hanya melihat datanya sendiri.
"""
import json
import sqlite3

from flask import g
from werkzeug.security import generate_password_hash

from .config import DB_PATH, DEFAULT_COLOR, DEMO_PASSWORD, DEMO_USERNAME, SEED_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    kind TEXT NOT NULL CHECK(kind IN ('Pemasukan','Pengeluaran')),
    category TEXT NOT NULL,
    amount INTEGER NOT NULL CHECK(amount > 0),
    note TEXT DEFAULT '',
    tx_date TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS budgets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category TEXT NOT NULL,
    amount INTEGER NOT NULL,
    color TEXT NOT NULL,
    UNIQUE(user_id, category)
);
CREATE TABLE IF NOT EXISTS goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    target INTEGER NOT NULL,
    saved INTEGER NOT NULL DEFAULT 0,
    deadline TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS profile (
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    key TEXT NOT NULL,
    value TEXT,
    PRIMARY KEY (user_id, key)
);
"""


def get_db():
    """Satu koneksi per request; otomatis ditutup oleh close_db."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_app(app):
    app.teardown_appcontext(close_db)


# ---- Akun pengguna ---------------------------------------------------------
def find_user(con, username):
    return con.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()


def find_user_by_id(con, user_id):
    return con.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()


def create_user(con, username, password):
    """Buat akun baru (password disimpan sebagai hash, bukan teks asli). Return id user."""
    cur = con.execute("INSERT INTO users(username,password_hash) VALUES(?,?)",
                      (username, generate_password_hash(password)))
    user_id = cur.lastrowid
    for key, value in (("name", username), ("role", "Mahasiswa")):
        con.execute("INSERT INTO profile(user_id,key,value) VALUES(?,?,?)", (user_id, key, value))
    con.commit()
    return user_id


# ---- Impor / ekspor data milik satu pengguna -------------------------------
def load_seed():
    return json.loads(SEED_PATH.read_text(encoding="utf-8"))


def load_data(con, uid, data):
    """Ganti SELURUH data milik `uid` dengan `data` (dict seperti sample-data.json)."""
    for table in ("transactions", "budgets", "goals", "profile"):
        con.execute(f"DELETE FROM {table} WHERE user_id=?", (uid,))
    for key, value in (data.get("profile") or {}).items():
        con.execute("INSERT INTO profile(user_id,key,value) VALUES(?,?,?)", (uid, key, str(value)))
    for b in data.get("budgets", []):
        con.execute("INSERT INTO budgets(user_id,category,amount,color) VALUES(?,?,?,?)",
                    (uid, b["category"], int(b["amount"]), b.get("color", DEFAULT_COLOR)))
    for t in data.get("transactions", []):
        con.execute("INSERT INTO transactions(user_id,kind,category,amount,note,tx_date) "
                    "VALUES(?,?,?,?,?,?)",
                    (uid, t["kind"], t["category"], int(t["amount"]), t.get("note", ""), t["tx_date"]))
    for goal in data.get("goals", []):
        con.execute("INSERT INTO goals(user_id,title,target,saved,deadline) VALUES(?,?,?,?,?)",
                    (uid, goal["title"], int(goal["target"]), int(goal.get("saved", 0)),
                     goal.get("deadline", "")))
    con.commit()


def export_data(con, uid):
    """Kebalikan load_data: seluruh data milik `uid` -> dict siap di-JSON-kan."""
    def rows(table):
        return [{k: v for k, v in dict(r).items() if k not in ("id", "user_id")}
                for r in con.execute(f"SELECT * FROM {table} WHERE user_id=? ORDER BY id", (uid,))]
    profile = {r["key"]: r["value"] for r in
               con.execute("SELECT key,value FROM profile WHERE user_id=?", (uid,))}
    if "monthlyAllowance" in profile:
        profile["monthlyAllowance"] = int(profile["monthlyAllowance"])
    return {"profile": profile, "budgets": rows("budgets"),
            "transactions": rows("transactions"), "goals": rows("goals")}


# ---- Inisialisasi ----------------------------------------------------------
def _is_old_schema(con):
    cols = [r[1] for r in con.execute("PRAGMA table_info(transactions)")]
    return bool(cols) and "user_id" not in cols


def init_db():
    """Buat tabel. Database versi lama (tanpa login) dicadangkan ke budgetpas.old.db."""
    if DB_PATH.exists():
        con = sqlite3.connect(DB_PATH)
        old = _is_old_schema(con)
        con.close()
        if old:
            DB_PATH.replace(DB_PATH.with_name("budgetpas.old.db"))

    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    if not con.execute("SELECT 1 FROM users LIMIT 1").fetchone():
        demo_id = create_user(con, DEMO_USERNAME, DEMO_PASSWORD)  # akun demo berisi data contoh
        load_data(con, demo_id, load_seed())
    con.close()
