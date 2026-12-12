from datetime import date

from flask import Blueprint, render_template, request

from .. import services
from ..config import EXPENSE, INCOME
from ..database import get_db
from ..helpers import shift_month, valid_date
from ..security import current_user_id

# Nama blueprint "calendar" (bukan calendar_page) supaya URL-nya url_for('calendar.index')
bp = Blueprint("calendar", __name__, url_prefix="/kalender")


@bp.route("/")
def index():
    con, uid = get_db(), current_user_id()
    month = services.pick_month(con, uid, request.args.get("bulan"))
    selected = request.args.get("tgl", "")
    if not (valid_date(selected) and selected[:7] == month):
        selected = ""
    day_rows = []
    if selected:
        day_rows = con.execute("SELECT * FROM transactions WHERE user_id=? AND tx_date=? "
                               "ORDER BY id DESC", (uid, selected)).fetchall()
    today = date.today().isoformat()
    return render_template(
        "calendar.html", month=month, selected=selected, today=today,
        weeks=services.month_grid(month), per_day=services.daily_totals(con, uid, month),
        prev_month=shift_month(month, -1), next_month=shift_month(month, 1),
        today_month=today[:7], day_rows=day_rows,
        day_income=sum(r["amount"] for r in day_rows if r["kind"] == INCOME),
        day_expense=sum(r["amount"] for r in day_rows if r["kind"] == EXPENSE),
        INCOME=INCOME, EXPENSE=EXPENSE)
