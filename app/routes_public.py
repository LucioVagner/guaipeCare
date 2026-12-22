import math
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from flask import Blueprint, abort, current_app, jsonify, render_template, request

from app import csrf, db
from app.models import Animal, Avistamento

public = Blueprint("public", __name__)
FUSO_BRASILIA = ZoneInfo("America/Sao_Paulo")


def utc(data):
    return data.replace(tzinfo=timezone.utc) if data.tzinfo is None else data.astimezone(timezone.utc)


def formatar_horario(data):
    return utc(data).astimezone(FUSO_BRASILIA).strftime(
        "%d/%m/%Y às %H:%M (Horário de Brasília)"
    )


def buscar_animal(tag):
    return Animal.query.filter_by(tag=tag).first_or_404()


def ultimo_registro(animal):
    return Avistamento.query.filter_by(animal_id=animal.id).order_by(
        Avistamento.criado_em.desc(), Avistamento.id.desc()
    ).first()


def coordenada_valida(valor, limite):
    return type(valor) in (int, float) and -limite <= valor <= limite and math.isfinite(valor)


@public.get("/")
def index():
    demonstracao = current_app.config["DEMO_MODE"]
    animais = Animal.query.order_by(Animal.nome).all() if demonstracao else []
    return render_template("index.html", animais=animais, demonstracao=demonstracao)


@public.get("/tecnologias")
@public.get("/slides")
def slide_tecnologias():
    return render_template("slide_tecnologias.html")


@public.get("/a/<tag>")
def pagina_animal(tag):
    animal = buscar_animal(tag)
    ultimo = ultimo_registro(animal)
    return render_template(
        "animal.html",
        animal=animal,
        ultimo_avistamento=formatar_horario(ultimo.criado_em) if ultimo else "Nenhum registro ainda.",
    )


@public.post("/avistamento/<tag>")
@csrf.exempt
def registrar_avistamento(tag):
    animal = buscar_animal(tag)
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify(erro="Envie um objeto JSON com latitude e longitude."), 400

    lat, lon = dados.get("latitude"), dados.get("longitude")
    if not coordenada_valida(lat, 90) or not coordenada_valida(lon, 180):
        return jsonify(erro="Coordenadas inválidas."), 400

    agora = datetime.now(timezone.utc)
    ultimo = ultimo_registro(animal)
    intervalo = current_app.config["SIGHTING_COOLDOWN_SECONDS"]
    if ultimo and (agora - utc(ultimo.criado_em)).total_seconds() < intervalo:
        return jsonify(erro="Aguarde um instante antes de registrar outro avistamento."), 429

    avistamento = Avistamento(animal_id=animal.id, latitude=lat, longitude=lon, criado_em=agora)
    db.session.add(avistamento)
    db.session.commit()

    return jsonify(
        mensagem="Avistamento registrado.",
        ultimo_avistamento=formatar_horario(avistamento.criado_em),
    ), 201
