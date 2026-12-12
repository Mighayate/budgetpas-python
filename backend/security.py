"""Keamanan: wajib login untuk semua halaman + perlindungan CSRF pada form."""
import secrets

from flask import abort, g, redirect, request, session, url_for

from .database import find_user_by_id, get_db

# Halaman yang boleh dibuka tanpa login
PUBLIC_ENDPOINTS = {"auth.login", "auth.register", "static"}


def csrf_token():
    """Token acak per sesi; ditempel di setiap form agar tidak bisa dipalsukan situs lain."""
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


def current_user_id():
    return g.user["id"]


def install(app):
    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def guard():
        if request.endpoint is None:          # URL tidak dikenal -> biarkan jadi 404
            return None
        if request.method == "POST":
            sent = request.form.get("csrf_token", "")
            if not sent or not secrets.compare_digest(sent, session.get("csrf", "")):
                abort(400, "Token keamanan form tidak valid. Muat ulang halaman lalu coba lagi.")
        if request.endpoint in PUBLIC_ENDPOINTS:
            return None
        user = find_user_by_id(get_db(), session.get("user_id")) if "user_id" in session else None
        if user is None:                      # belum login (atau akun sudah tidak ada)
            session.clear()
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        g.user = user
        return None
