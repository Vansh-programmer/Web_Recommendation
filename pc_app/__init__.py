from pathlib import Path

from flask import Flask

from pc_app.config import get_settings
from pc_app.routes.admin import admin_bp
from pc_app.routes.public import public_bp


def create_app():
    base_dir = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(base_dir / "templates"),
        static_folder=str(base_dir / "static"),
    )

    settings = get_settings()
    app.secret_key = settings["APP_SECRET_KEY"]
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp)
    return app
