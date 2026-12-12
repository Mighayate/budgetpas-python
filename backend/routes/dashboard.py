from datetime import date

from flask import Blueprint, render_template, request

from .. import services
from ..config import TIPS
from ..database import get_db
from ..security import current_user_id

bp = Blueprint("dashboard", __name__)


@bp.route("/")
def index():
    con, uid = get_db(), current_user_id()
    month = services.pick_month(con, uid, request.args.get("bulan"))
    income, expense, balance = services.totals(con, uid)
    budgets = services.budget_stats(con, uid, month)
    recent = con.execute("SELECT * FROM transactions WHERE user_id=? "
                         "ORDER BY tx_date DESC, id DESC LIMIT 6", (uid,)).fetchall()
    return render_template(
        "dashboard.html", month=month, income=income, expense=expense, balance=balance,
        budgets=budgets[:5], spent_budgets=[b for b in budgets if b["spent"] > 0],
        month_expense=sum(b["spent"] for b in budgets), recent=recent,
        goals_count=con.execute("SELECT COUNT(*) FROM goals WHERE user_id=?", (uid,)).fetchone()[0],
        tip=TIPS[date.today().toordinal() % len(TIPS)])
