from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import services
from ..database import get_db
from ..helpers import parse_amount, rupiah, valid_date
from ..security import current_user_id

bp = Blueprint("goals", __name__, url_prefix="/target")


@bp.route("/", methods=["GET", "POST"])
def index():
    con, uid = get_db(), current_user_id()
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        target = parse_amount(request.form.get("target"))
        deadline = request.form.get("deadline", "")
        deadline = deadline if valid_date(deadline) else ""
        if not title or target <= 0:
            flash("Isi nama target dan nominal target dengan benar.", "error")
        else:
            con.execute("INSERT INTO goals(user_id,title,target,saved,deadline) VALUES(?,?,?,0,?)",
                        (uid, title, target, deadline))
            con.commit()
            flash("Target tabungan berhasil dibuat.", "success")
        return redirect(url_for("goals.index"))

    stats = services.goal_stats(con, uid)
    return render_template("goals.html", goals=stats,
                           total_saved=sum(g["saved"] for g in stats),
                           total_target=sum(g["target"] for g in stats))


@bp.post("/<int:goal_id>/tabung")
def add_savings(goal_id):
    amount = parse_amount(request.form.get("amount"))
    if amount <= 0:
        flash("Nominal tabungan harus lebih dari 0.", "error")
    else:
        con = get_db()
        # MIN(...) menjaga tabungan tidak melebihi target (progres maks. 100%)
        con.execute("UPDATE goals SET saved=MIN(target, saved+?) WHERE id=? AND user_id=?",
                    (amount, goal_id, current_user_id()))
        con.commit()
        flash(f"Tabungan {rupiah(amount)} ditambahkan.", "success")
    return redirect(url_for("goals.index"))


@bp.post("/<int:goal_id>/hapus")
def delete(goal_id):
    con = get_db()
    con.execute("DELETE FROM goals WHERE id=? AND user_id=?", (goal_id, current_user_id()))
    con.commit()
    flash("Target tabungan dihapus.", "success")
    return redirect(url_for("goals.index"))
