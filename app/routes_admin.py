from datetime import date, datetime
from io import BytesIO
from urllib.parse import urlsplit

import click
import qrcode
import qrcode.image.svg
from flask import Blueprint, abort, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app import db, login_manager
from app.models import Animal, Avistamento, Cuidador, Vacina
from app.routes_public import formatar_horario

admin = Blueprint("admin", __name__, url_prefix="/admin")


@login_manager.user_loader
def carregar_cuidador(user_id):
    try:
        return db.session.get(Cuidador, int(user_id))
    except (TypeError, ValueError):
        return None


@admin.after_request
def privacidade(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


def animal_do_cuidador(tag):
    return Animal.query.filter_by(tag=tag, cuidador_id=current_user.id).first_or_404()


@admin.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.painel"))
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip().lower()
        senha = request.form.get("senha", "")
        cuidador = Cuidador.query.filter_by(usuario=usuario).first()
        if cuidador and cuidador.verificar_senha(senha):
            login_user(cuidador)
            return redirect(url_for("admin.painel"))
        flash("Usuário ou senha inválidos.")
    return render_template("admin/login.html")


@admin.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("admin.login"))


@admin.get("/")
@login_required
def painel():
    animais = Animal.query.filter_by(cuidador_id=current_user.id).order_by(Animal.nome).all()
    return render_template("admin/painel.html", animais=animais)


def campo(nome, limite, obrigatorio=False):
    valor = request.form.get(nome, "").strip()
    if (obrigatorio and not valor) or len(valor) > limite:
        raise ValueError(f"Campo inválido: {nome}.")
    return valor or None


def preencher_animal(animal):
    dados = {
        "nome": campo("nome", 100, True), "especie": campo("especie", 50, True),
        "descricao": campo("descricao", 1000), "idade": campo("idade", 40),
        "contato": campo("contato", 255), "foto_url": campo("foto_url", 800),
        "ultima_alimentacao": campo("ultima_alimentacao", 40),
        "castracao": campo("castracao", 20),
    }
    if dados["castracao"] not in (None, "Sim", "Não", "Não informado"):
        raise ValueError("Estado de castração inválido.")
    for foto in (dados["foto_url"] or "").replace("\n", ",").split(","):
        foto = foto.strip()
        if foto and not (foto.startswith("/static/img/") or
                         (urlsplit(foto).scheme == "https" and urlsplit(foto).netloc)):
            raise ValueError("Use fotos locais ou URLs HTTPS.")
    if dados["ultima_alimentacao"]:
        datetime.fromisoformat(dados["ultima_alimentacao"])
    for key, value in dados.items():
        setattr(animal, key, value)


@admin.route("/animais/novo", methods=["GET", "POST"])
@login_required
def novo_animal():
    animal = Animal(cuidador_id=current_user.id)
    if request.method == "POST":
        try:
            preencher_animal(animal)
        except ValueError as erro:
            flash(str(erro))
            return render_template("admin/animal_form.html", animal=animal), 400
        db.session.add(animal)
        db.session.commit()
        return redirect(url_for("admin.editar_animal", tag=animal.tag))
    return render_template("admin/animal_form.html", animal=animal)


@admin.route("/animais/<tag>/editar", methods=["GET", "POST"])
@login_required
def editar_animal(tag):
    animal = animal_do_cuidador(tag)
    if request.method == "POST":
        try:
            preencher_animal(animal)
        except ValueError as erro:
            flash(str(erro))
            return render_template("admin/animal_form.html", animal=animal), 400
        db.session.commit()
        flash("Perfil atualizado.")
        return redirect(url_for("admin.editar_animal", tag=tag))
    return render_template("admin/animal_form.html", animal=animal)


@admin.post("/animais/<tag>/vacinas")
@login_required
def cadastrar_vacina(tag):
    animal = animal_do_cuidador(tag)
    try:
        nome = campo("nome", 100, True)
        aplicada = date.fromisoformat(request.form.get("aplicada_em", ""))
        observacao = campo("observacao", 255)
        if aplicada > date.today():
            raise ValueError("Data futura.")
        ident = request.form.get("vacina_id")
        vacina = Vacina.query.filter_by(id=ident, animal_id=animal.id).first_or_404() if ident else Vacina(animal_id=animal.id)
        vacina.nome, vacina.aplicada_em, vacina.observacao = nome, aplicada, observacao
    except ValueError as erro:
        flash(str(erro))
        return redirect(url_for("admin.editar_animal", tag=tag))
    db.session.add(vacina)
    db.session.commit()
    return redirect(url_for("admin.editar_animal", tag=tag))


@admin.get("/animais/<tag>/mapa")
@login_required
def mapa(tag):
    animal = animal_do_cuidador(tag)
    pontos = [{"latitude": item.latitude, "longitude": item.longitude,
               "horario": formatar_horario(item.criado_em)} for item in
              Avistamento.query.filter_by(animal_id=animal.id).order_by(Avistamento.criado_em.desc()).all()]
    return render_template("admin/mapa.html", animal=animal, pontos=pontos)


@admin.get("/animais/<tag>/qr")
@login_required
def qr(tag):
    animal = animal_do_cuidador(tag)
    url = url_for("public.pagina_animal", tag=animal.tag, _external=True)
    imagem = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage)
    output = BytesIO()
    imagem.save(output)
    output.seek(0)
    return send_file(output, mimetype="image/svg+xml", download_name=f"guaipecare-{animal.tag}.svg")


def registrar_cli(app):
    @app.cli.command("criar-cuidador")
    @click.option("--usuario", prompt=True)
    @click.option("--senha", prompt=True, hide_input=True, confirmation_prompt=True)
    def criar_cuidador(usuario, senha):
        usuario = usuario.strip().lower()
        if not usuario or len(usuario) > 80 or len(senha) < 12:
            raise click.ClickException("Informe usuário válido e senha de pelo menos 12 caracteres.")
        if Cuidador.query.filter_by(usuario=usuario).first():
            raise click.ClickException("Usuário já existe.")
        cuidador = Cuidador(usuario=usuario)
        cuidador.definir_senha(senha)
        db.session.add(cuidador)
        db.session.commit()
        click.echo("Cuidador cadastrado.")

    @app.cli.command("atribuir-animal")
    @click.argument("tag")
    @click.argument("usuario")
    def atribuir_animal(tag, usuario):
        animal = Animal.query.filter_by(tag=tag).first()
        cuidador = Cuidador.query.filter_by(usuario=usuario.lower()).first()
        if not animal or not cuidador:
            raise click.ClickException("Animal ou cuidador inexistente.")
        if animal.cuidador_id is not None:
            raise click.ClickException("Animal já possui cuidador; nenhuma alteração realizada.")
        animal.cuidador_id = cuidador.id
        db.session.commit()
        click.echo("Animal atribuído.")
