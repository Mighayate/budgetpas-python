from flask import Blueprint, render_template, request

from .. import services
from ..config import DANGER_PCT, WARNING_PCT
from ..database import get_db
from ..security import current_user_id

bp = Blueprint("reminders", __name__, url_prefix="/pengingat")


@bp.route("/")
def index():
    con, uid = get_db(), current_user_id()
    month = services.pick_month(con, uid, request.args.get("bulan"))
    stats = services.budget_stats(con, uid, month)
    return render_template(
        "reminders.html", month=month, budgets=stats,
        danger=sum(1 for b in stats if b["pct"] >= DANGER_PCT),
        warning=sum(1 for b in stats if WARNING_PCT <= b["pct"] < DANGER_PCT))
