from app import db
from app.models import Animal


ANIMAIS_DEMO = [
    {
        "nome": "Almofadinhas",
        "tag": "almofadinhas",
        "especie": "Cadela",
        "descricao": "Perfil de demonstração da coleira inteligente.",
        "vacinas": "Dados de vacinação não informados nesta demonstração.",
        "foto_url": ", ".join(f"/static/img/{i:03d}.jpeg" for i in range(1, 7)),
    },
    {
        "nome": "Caramelo",
        "tag": "QI3u1Kd84hk",
        "especie": "Cão",
        "descricao": "Perfil ilustrativo de um cão comunitário.",
        "vacinas": "Dados de vacinação não informados nesta demonstração.",
    },
]


def cadastrar_animais(app=None):
    if app is None:
        from app import create_app
        app = create_app()

    with app.app_context():
        if not app.config["DEMO_MODE"]:
            raise RuntimeError("O seed é exclusivo do modo de demonstração.")
        for dados in ANIMAIS_DEMO:
            if Animal.query.filter_by(tag=dados["tag"]).first() is None:
                db.session.add(Animal(**dados))
        db.session.commit()


if __name__ == "__main__":
    cadastrar_animais()
