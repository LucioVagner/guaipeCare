import re
import unittest
from uuid import UUID

from app import create_app, db
from app.models import Animal, Avistamento, Cuidador, Vacina


class AdminTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"TESTING": True, "DEMO_MODE": False,
                               "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
        self.client = self.app.test_client()
        with self.app.app_context():
            a, b = Cuidador(usuario="alice"), Cuidador(usuario="bob")
            for user in (a,b):
                user.definir_senha("senha-teste-segura")
                db.session.add(user)
            db.session.flush()
            self.alice = a.id
            animal = Animal(nome="Teste", especie="Cão", cuidador_id=a.id)
            db.session.add(animal)
            db.session.flush()
            self.tag = animal.tag
            db.session.add(Avistamento(animal_id=animal.id,latitude=10.5,longitude=20.5))
            db.session.commit()
            self.assertNotEqual(a.senha_hash,"senha-teste-segura")

    def token(self, path):
        resp = self.client.get(path)
        match = re.search(rb'name="csrf_token" value="([^"]+)"',resp.data)
        self.assertIsNotNone(match)
        return match.group(1).decode()

    def login(self, user="alice"):
        return self.client.post("/admin/login",data={"usuario":user, "senha":"senha-teste-segura",
                                                   "csrf_token":self.token("/admin/login")})

    def test_anonymous_forbidden(self):
        for path in ("/admin/", f"/admin/animais/{self.tag}/mapa", f"/admin/animais/{self.tag}/qr"):
            self.assertEqual(self.client.get(path).status_code,302)
        page=self.client.get(f"/a/{self.tag}")
        self.assertNotIn(b"10.5",page.data)
        self.assertEqual(page.status_code,200)
        self.assertEqual(UUID(self.tag).version,4)

    def test_csrf_and_login(self):
        self.assertEqual(self.client.post("/admin/login",data={"usuario":"alice","senha":"senha-teste-segura"}).status_code,400)
        self.assertEqual(self.login().status_code,302)
        panel=self.client.get("/admin/")
        self.assertIn(b"Teste",panel.data)
        self.assertEqual(panel.headers["Cache-Control"],"no-store")

    def test_map_owner_only(self):
        self.login("bob")
        self.assertEqual(self.client.get(f"/admin/animais/{self.tag}/mapa").status_code,404)
        self.assertEqual(self.client.get(f"/admin/animais/{self.tag}/editar").status_code,404)

    def test_create_edit_vaccine_and_qr(self):
        self.login()
        data={"nome":"Animal demo","especie":"Cão","idade":"2 anos","castracao":"Sim",
              "csrf_token":self.token("/admin/animais/novo")}
        resp=self.client.post("/admin/animais/novo",data=data)
        self.assertEqual(resp.status_code,302)
        with self.app.app_context():
            tag=Animal.query.filter_by(nome="Animal demo").one().tag
            self.assertEqual(UUID(tag).version,4)
        path=f"/admin/animais/{tag}/editar"
        token=self.token(path)
        res=self.client.post(f"/admin/animais/{tag}/vacinas",data={"nome":"Vacina demonstrativa",
                         "aplicada_em":"2026-01-01","csrf_token":token})
        self.assertEqual(res.status_code,302)
        with self.app.app_context():
            vacina=Vacina.query.one()
            ident=vacina.id
        self.client.post(f"/admin/animais/{tag}/vacinas",data={"vacina_id":ident,"nome":"Atualizada",
                         "aplicada_em":"2026-01-02","csrf_token":token})
        with self.app.app_context():
            self.assertEqual(Vacina.query.one().nome,"Atualizada")
        self.assertIn(b"Atualizada",self.client.get(f"/a/{tag}").data)
        self.assertEqual(self.client.get(f"/admin/animais/{tag}/qr").status_code,200)
        self.assertIn(b"10.5",self.client.get(f"/admin/animais/{self.tag}/mapa").data)

    def test_owner_post_only(self):
        self.login("bob")
        path="/admin/animais/novo"
        token=self.token(path)
        self.assertEqual(self.client.post(f"/admin/animais/{self.tag}/vacinas",data={
            "csrf_token":token,"nome":"Invalida","aplicada_em":"2026-01-01"}).status_code,404)


if __name__ == "__main__":
    unittest.main()
