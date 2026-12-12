"""Paket backend BudgetPas: membuat aplikasi Flask dan menyambungkan semua bagiannya."""
from flask import Flask, render_template, request, session

from . import database, helpers, security, services
from .config import FRONTEND_DIR, NAV, SECRET_KEY
from .routes import blueprints


def create_app():
    app = Flask(__name__,
                template_folder=str(FRONTEND_DIR / "templates"),
                static_folder=str(FRONTEND_DIR / "static"))
    app.secret_key = SECRET_KEY

    app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_HTTPONLY=True)

    database.init_app(app)
    database.init_db()
    security.install(app)   # wajib login + proteksi CSRF

    # Filter yang bisa dipakai di template: {{ nilai|rupiah }}
    app.jinja_env.filters.update(rupiah=helpers.rupiah, dateindo=helpers.date_indo,
                                 icon=helpers.icon_for)

    @app.context_processor
    def inject_globals():
        """Data yang tersedia di SEMUA template (sidebar, nama pengguna, dll)."""
        uid = session.get("user_id")
        profile = (services.get_profile(database.get_db(), uid) if uid
                   else {"name": "Tamu", "role": "", "monthlyAllowance": 0})
        return {"nav": NAV, "page": request.blueprint, "profile": profile,
                "month_label": helpers.month_label}

    for bp in blueprints:
        app.register_blueprint(bp)

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("404.html"), 404

    @app.errorhandler(400)
    def bad_request(e):
        return render_template("404.html", message=e.description), 400

    return app
