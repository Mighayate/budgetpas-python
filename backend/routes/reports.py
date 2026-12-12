from flask import Blueprint, render_template, request

from .. import services
from ..config import DEFAULT_COLOR
from ..database import get_db
from ..helpers import month_label, valid_date
from ..security import current_user_id

bp = Blueprint("reports", __name__, url_prefix="/laporan")


@bp.route("/")
def index():
    con, uid = get_db(), current_user_id()
    start, end = request.args.get("dari", ""), request.args.get("sampai", "")
    start = start if valid_date(start) else ""
    end = end if valid_date(end) else ""
    data = services.report_data(con, uid, start, end)
    colors = {b["category"]: b["color"] for b in
              con.execute("SELECT category,color FROM budgets WHERE user_id=?", (uid,))}
    cats = data["cats"]
    return render_template(
        "reports.html", start=start, end=end, cats=cats,
        total_expense=data["expense"], total_income=data["income"], net=data["net"],
        analysis=services.spending_analysis(cats, data["expense"]),
        chart_labels=[c["category"] for c in cats],
        chart_values=[c["amount"] for c in cats],
        chart_colors=[colors.get(c["category"], DEFAULT_COLOR) for c in cats],
        month_labels=[month_label(m["month"]) for m in data["monthly"]],
        month_values=[m["amount"] for m in data["monthly"]])
