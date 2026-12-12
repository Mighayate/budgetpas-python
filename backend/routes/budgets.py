import re

from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import services
from ..config import DEFAULT_COLOR, PALETTE
from ..database import get_db
from ..helpers import parse_amount
from ..security import current_user_id

bp = Blueprint("budgets", __name__, url_prefix="/anggaran")


@bp.route("/", methods=["GET", "POST"])
def index():
    con, uid = get_db(), current_user_id()
    if request.method == "POST":
        category = request.form.get("category", "").strip()
        amount = parse_amount(request.form.get("amount"))
        color = request.form.get("color", DEFAULT_COLOR)
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            color = DEFAULT_COLOR
        if not category or amount <= 0:
            flash("Lengkapi nama kategori dan nominal anggaran (harus lebih dari 0).", "error")
        else:
            # Kategori sudah ada -> diperbarui, belum ada -> ditambahkan
            con.execute("INSERT INTO budgets(user_id,category,amount,color) VALUES(?,?,?,?) "
                        "ON CONFLICT(user_id,category) DO UPDATE "
                        "SET amount=excluded.amount, color=excluded.color",
                        (uid, category, amount, color))
            con.commit()
            flash(f'Anggaran "{category}" berhasil disimpan.', "success")
        return redirect(url_for("budgets.index", bulan=request.args.get("bulan")))

    month = services.pick_month(con, uid, request.args.get("bulan"))
    stats = services.budget_stats(con, uid, month)
    total = sum(b["amount"] for b in stats)
    spent = sum(b["spent"] for b in stats)
    return render_template("budgets.html", month=month, budgets=stats, total=total,
                           spent=spent, remaining=total - spent, palette=PALETTE,
                           categories=services.category_choices(con, uid))


@bp.post("/<int:budget_id>/hapus")
def delete(budget_id):
    con = get_db()
    con.execute("DELETE FROM budgets WHERE id=? AND user_id=?", (budget_id, current_user_id()))
    con.commit()
    flash("Kategori anggaran dihapus.", "success")
    return redirect(url_for("budgets.index"))
