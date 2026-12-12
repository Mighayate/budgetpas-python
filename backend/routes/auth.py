"""Halaman daftar, masuk, dan keluar."""
import re

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from .. import database
from ..config import MIN_PASSWORD_LEN
from ..database import get_db

bp = Blueprint("auth", __name__)

USERNAME_RULE = re.compile(r"[A-Za-z0-9_.]{3,30}")


def safe_next(target):
    """Hanya izinkan pindah ke alamat di dalam web ini (cegah redirect ke situs lain)."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("dashboard.index")


@bp.route("/masuk", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = database.find_user(get_db(), username)
        if user and check_password_hash(user["password_hash"], password):
            session.clear()                      # sesi baru setelah login
            session["user_id"] = user["id"]
            return redirect(safe_next(request.args.get("next")))
        flash("Username atau password salah.", "error")   # sengaja tidak spesifik
    return render_template("login.html")


@bp.route("/daftar", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        con = get_db()
        if not USERNAME_RULE.fullmatch(username):
            flash("Username 3-30 karakter: huruf, angka, titik, atau garis bawah.", "error")
        elif len(password) < MIN_PASSWORD_LEN:
            flash(f"Password minimal {MIN_PASSWORD_LEN} karakter.", "error")
        elif password != request.form.get("confirm", ""):
            flash("Konfirmasi password tidak sama.", "error")
        elif database.find_user(con, username):
            flash("Username sudah dipakai, pilih yang lain.", "error")
        else:
            user_id = database.create_user(con, username, password)
            session.clear()
            session["user_id"] = user_id
            flash(f"Akun dibuat. Selamat datang, {username}!", "success")
            return redirect(url_for("dashboard.index"))
    return render_template("register.html")


@bp.post("/keluar")
def logout():
    session.clear()
    flash("Kamu sudah keluar.", "success")
    return redirect(url_for("auth.login"))
