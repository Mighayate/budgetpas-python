"""Logika bisnis keuangan. Murni Python: tidak tahu apa-apa soal HTML atau request.

Fungsi di sini menerima koneksi database (`con`) dan id pengguna (`uid`), lalu
mengembalikan angka/daftar yang siap ditampilkan oleh frontend.
"""
import calendar as pycal
from datetime import date

from .config import (COLOR_DANGER, COLOR_WARNING, DANGER_PCT, DEFAULT_CATEGORIES,
                     EXPENSE, INCOME, WARNING_PCT)
from .helpers import valid_month


# ---- Profil & periode ------------------------------------------------------
def get_profile(con, uid):
    p = {r["key"]: r["value"] for r in
         con.execute("SELECT key,value FROM profile WHERE user_id=?", (uid,))}
    return {"name": p.get("name", "Mahasiswa"),
            "role": p.get("role", "Mahasiswa Kos"),
            "monthlyAllowance": int(p.get("monthlyAllowance", 0) or 0)}


def pick_month(con, uid, requested):
    """Bulan aktif (YYYY-MM): pakai yang diminta, kalau tidak ada pakai bulan transaksi terbaru."""
    if valid_month(requested):
        return requested
    latest = con.execute("SELECT MAX(tx_date) FROM transactions WHERE user_id=?",
                         (uid,)).fetchone()[0]
    return (latest or date.today().isoformat())[:7]


# ---- Saldo -----------------------------------------------------------------
def totals(con, uid):
    """Return (pemasukan, pengeluaran, saldo). Saldo = pemasukan - pengeluaran."""
    def total_of(kind):
        return con.execute("SELECT COALESCE(SUM(amount),0) FROM transactions "
                           "WHERE user_id=? AND kind=?", (uid, kind)).fetchone()[0]
    income, expense = total_of(INCOME), total_of(EXPENSE)
    return income, expense, income - expense


# ---- Anggaran & pengingat --------------------------------------------------
def budget_status(pct):
    """Aturan pengingat: persen pemakaian -> (label, tag warna). Dipakai untuk banner & badge."""
    if pct >= DANGER_PCT:
        return "Melebihi anggaran", "red"
    if pct >= WARNING_PCT:
        return "Hampir habis", "yellow"
    return "Aman", "green"


def budget_stats(con, uid, month):
    """Pemakaian setiap anggaran pada `month`, lengkap dengan persen & status."""
    spent = {r["category"]: r["total"] for r in con.execute(
        "SELECT category, SUM(amount) total FROM transactions "
        "WHERE user_id=? AND kind=? AND substr(tx_date,1,7)=? GROUP BY category",
        (uid, EXPENSE, month))}
    rows = []
    for b in con.execute("SELECT * FROM budgets WHERE user_id=? ORDER BY id", (uid,)):
        used = spent.get(b["category"], 0)
        pct = round(used / b["amount"] * 100) if b["amount"] else 0
        label, tag = budget_status(pct)
        bar = {"red": COLOR_DANGER, "yellow": COLOR_WARNING}.get(tag, b["color"])
        rows.append({**dict(b), "spent": used, "pct": pct, "remaining": b["amount"] - used,
                     "label": label, "tag": tag, "bar": bar})
    return rows


# ---- Target tabungan -------------------------------------------------------
def goal_stats(con, uid):
    rows = []
    for goal in con.execute("SELECT * FROM goals WHERE user_id=? ORDER BY id DESC", (uid,)):
        pct = min(100, round(goal["saved"] / goal["target"] * 100)) if goal["target"] else 0
        rows.append({**dict(goal), "pct": pct, "remaining": max(0, goal["target"] - goal["saved"])})
    return rows


# ---- Transaksi -------------------------------------------------------------
def category_choices(con, uid):
    """Kategori bawaan + kategori dari anggaran yang dibuat pengguna."""
    cats = list(DEFAULT_CATEGORIES)
    for r in con.execute("SELECT category FROM budgets WHERE user_id=? ORDER BY id", (uid,)):
        if r["category"] not in cats:
            cats.append(r["category"])
    return cats


def search_transactions(con, uid, query="", kind=""):
    sql, params = "SELECT * FROM transactions WHERE user_id=?", [uid]
    if query:
        sql += " AND (note LIKE ? OR category LIKE ?)"
        params += [f"%{query}%"] * 2
    if kind:
        sql += " AND kind=?"
        params.append(kind)
    return con.execute(sql + " ORDER BY tx_date DESC, id DESC", params).fetchall()


# ---- Laporan ---------------------------------------------------------------
def report_data(con, uid, start="", end=""):
    """Rekap pengeluaran per kategori & per bulan pada rentang tanggal (boleh kosong)."""
    extra, params = "", []
    if start:
        extra += " AND tx_date>=?"
        params.append(start)
    if end:
        extra += " AND tx_date<=?"
        params.append(end)

    cats = con.execute("SELECT category, SUM(amount) amount FROM transactions "
                       f"WHERE user_id=? AND kind=?{extra} GROUP BY category ORDER BY amount DESC",
                       [uid, EXPENSE, *params]).fetchall()
    monthly = con.execute("SELECT substr(tx_date,1,7) month, SUM(amount) amount FROM transactions "
                          f"WHERE user_id=? AND kind=?{extra} GROUP BY month ORDER BY month",
                          [uid, EXPENSE, *params]).fetchall()
    income = con.execute("SELECT COALESCE(SUM(amount),0) FROM transactions "
                         f"WHERE user_id=? AND kind=?{extra}", [uid, INCOME, *params]).fetchone()[0]
    expense = sum(c["amount"] for c in cats)
    return {"cats": cats, "monthly": monthly, "income": income, "expense": expense,
            "net": income - expense}


def spending_analysis(cats, total_expense):
    """Teks analisis otomatis: pos terbesar + saran hemat."""
    if not cats or not total_expense:
        return "Belum ada data pengeluaran pada periode ini."
    top = cats[0]
    share = round(top["amount"] / total_expense * 100)
    text = f"Pos pengeluaran terbesar adalah {top['category']} ({share}% dari total pengeluaran)."
    if share >= 40:
        text += " Porsinya cukup dominan, coba tinjau lagi apakah ada yang bisa dihemat."
    else:
        text += " Distribusi pengeluaranmu relatif seimbang."
    return text


# ---- Kalender --------------------------------------------------------------
def month_grid(month):
    """Grid minggu untuk kalender: list minggu, tiap minggu 7 angka (0 = sel kosong)."""
    return pycal.Calendar(firstweekday=0).monthdayscalendar(int(month[:4]), int(month[5:]))


def daily_totals(con, uid, month):
    """{'2026-10-05': {'Pemasukan': 100, 'Pengeluaran': 50}, ...} untuk titik di kalender."""
    per_day = {}
    for r in con.execute("SELECT tx_date, kind, SUM(amount) total FROM transactions "
                         "WHERE user_id=? AND substr(tx_date,1,7)=? GROUP BY tx_date, kind",
                         (uid, month)):
        per_day.setdefault(r["tx_date"], {})[r["kind"]] = r["total"]
    return per_day
