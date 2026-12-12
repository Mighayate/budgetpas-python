from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import services
from ..config import EXPENSE, KINDS
from ..database import get_db
from ..helpers import parse_amount, valid_date
from ..security import current_user_id

bp = Blueprint("transactions", __name__, url_prefix="/transaksi")


@bp.route("/", methods=["GET", "POST"])
def index():
    con, uid = get_db(), current_user_id()
    if request.method == "POST":
        kind = request.form.get("kind", "")
        category = request.form.get("category", "").strip()
        note = request.form.get("note", "").strip()[:200]
        tx_date = request.form.get("tx_date", "")
        amount = parse_amount(request.form.get("amount"))
        # Validasi satu per satu; pesan error pertama yang tampil
        if kind not in KINDS:
            flash("Jenis transaksi harus dipilih.", "error")
        elif amount <= 0:
            flash("Nominal harus lebih besar dari 0.", "error")
        elif not valid_date(tx_date):
            flash("Tanggal transaksi tidak valid.", "error")
        elif not category:
            flash("Kategori harus dipilih.", "error")
        else:
            con.execute("INSERT INTO transactions(user_id,kind,category,amount,note,tx_date) "
                        "VALUES(?,?,?,?,?,?)", (uid, kind, category, amount, note, tx_date))
            con.commit()
            flash("Transaksi berhasil disimpan.", "success")
        return redirect(url_for("transactions.index"))

    q = request.args.get("q", "").strip()
    kind_filter = request.args.get("jenis", "")
    default_date = request.args.get("tgl", "")
    if not valid_date(default_date):
        default_date = date.today().isoformat()
    rows = services.search_transactions(con, uid, q, kind_filter if kind_filter in KINDS else "")
    return render_template("transactions.html", rows=rows, q=q, kind_filter=kind_filter,
                           default_date=default_date, default_kind=EXPENSE,
                           categories=services.category_choices(con, uid))


@bp.post("/<int:tx_id>/hapus")
def delete(tx_id):
    con = get_db()
    con.execute("DELETE FROM transactions WHERE id=? AND user_id=?", (tx_id, current_user_id()))
    con.commit()
    flash("Transaksi dihapus.", "success")
    return redirect(url_for("transactions.index"))
