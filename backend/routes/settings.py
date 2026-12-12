import json
from datetime import date

from flask import Blueprint, Response, flash, g, redirect, render_template, request, url_for

from .. import database
from ..database import get_db
from ..helpers import parse_amount
from ..security import current_user_id

bp = Blueprint("settings", __name__, url_prefix="/pengaturan")


@bp.route("/")
def index():
    return render_template("settings.html")


@bp.post("/profil")
def save_profile():
    con, uid = get_db(), current_user_id()
    name = request.form.get("name", "").strip() or g.user["username"]
    role = request.form.get("role", "").strip() or "Mahasiswa"
    allowance = parse_amount(request.form.get("allowance"))
    for key, value in (("name", name), ("role", role), ("monthlyAllowance", allowance)):
        con.execute("INSERT OR REPLACE INTO profile(user_id,key,value) VALUES(?,?,?)",
                    (uid, key, str(value)))
    con.commit()
    flash("Profil berhasil disimpan.", "success")
    return redirect(url_for("settings.index"))


@bp.get("/export")
def export_json():
    payload = json.dumps(database.export_data(get_db(), current_user_id()),
                         indent=2, ensure_ascii=False)
    filename = f"budgetpas-data-{date.today().isoformat()}.json"
    return Response(payload, mimetype="application/json",
                    headers={"Content-Disposition": f"attachment; filename={filename}"})


@bp.post("/import")
def import_json():
    file = request.files.get("file")
    con = get_db()
    try:
        data = json.loads(file.read().decode("utf-8"))
        if not all(isinstance(data.get(k), list) for k in ("budgets", "transactions", "goals")):
            raise ValueError("struktur tidak sesuai")
        database.load_data(con, current_user_id(), data)
        flash("Data berhasil diimpor.", "success")
    except Exception:
        con.rollback()
        flash("Gagal mengimpor: file JSON tidak valid.", "error")
    return redirect(url_for("settings.index"))


@bp.post("/reset")
def reset_dummy():
    database.load_data(get_db(), current_user_id(), database.load_seed())
    flash("Data dikembalikan ke data dummy awal.", "success")
    return redirect(url_for("settings.index"))


@bp.post("/kosongkan")
def clear_all():
    database.load_data(get_db(), current_user_id(),
                       {"profile": {"name": g.user["username"], "role": "Mahasiswa"}})
    flash("Semua data berhasil dikosongkan.", "warning")
    return redirect(url_for("settings.index"))
