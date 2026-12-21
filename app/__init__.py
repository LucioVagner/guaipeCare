import secrets

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import inspect, text

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def atualizar_esquema():
    columns = {c["name"] for c in inspect(db.engine).get_columns("animal")}
    fields = {"cuidador_id": "INTEGER REFERENCES cuidador(id)", "idade": "VARCHAR(40)",
              "castracao": "VARCHAR(20)", "ultima_alimentacao": "VARCHAR(40)"}
    missing = {name: ddl for name, ddl in fields.items() if name not in columns}
    if missing and db.engine.dialect.name != "sqlite":
        raise RuntimeError("Migração automática disponível somente para SQLite.")
    with db.engine.begin() as conn:
        for name, ddl in missing.items():
            conn.execute(text(f"ALTER TABLE animal ADD COLUMN {name} {ddl}"))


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
    login_manager.init_app(app)
    login_manager.login_view = "admin.login"
    csrf.init_app(app)
    from app.models import Animal
    from app.routes_public import public
    from app.routes_admin import admin, registrar_cli
    app.register_blueprint(public)
    app.register_blueprint(admin)
    registrar_cli(app)

    with app.app_context():
        db.create_all()
        atualizar_esquema()
        if app.config["DEMO_MODE"] and Animal.query.first() is None:
            from seed import cadastrar_animais
            cadastrar_animais(app)

    return app
