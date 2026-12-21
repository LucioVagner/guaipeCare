import secrets

from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object("config.Config")
    if config:
        app.config.update(config)

    if not app.config["SECRET_KEY"]:
        if not (app.config["DEMO_MODE"] or app.config["TESTING"]):
            raise RuntimeError("Configure SECRET_KEY antes de iniciar fora do modo de demonstração.")
        app.config["SECRET_KEY"] = secrets.token_hex(32)

    db.init_app(app)
    from app.models import Animal
    from app.routes_public import public

    app.register_blueprint(public)

    with app.app_context():
        db.create_all()
        if app.config["DEMO_MODE"] and Animal.query.first() is None:
            from seed import cadastrar_animais
            cadastrar_animais(app)

    return app
