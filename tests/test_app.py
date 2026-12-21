import unittest

from app import create_app, db
from app.models import Animal, Avistamento
from seed import cadastrar_animais


class AppTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "DEMO_MODE": False,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        })
        self.client = self.app.test_client()
        with self.app.app_context():
            db.session.add(Animal(nome="Teste", especie="Cão", tag="tag-teste"))
            db.session.commit()

    def test_profile_and_missing_tag(self):
        res = self.client.get("/a/tag-teste")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Registrar avistamento", res.data)
        self.assertEqual(self.client.get("/a/unknown").status_code, 404)

    def test_directory_hidden(self):
        self.assertNotIn(b"tag-teste", self.client.get("/").data)

    def test_invalid_coordinates(self):
        payloads = [[], {}, {"latitude": True, "longitude": 1},
                    {"latitude": 91, "longitude": 0},
                    {"latitude": 0, "longitude": 181},
                    {"latitude": float("nan"), "longitude": 0},
                    {"latitude": "1", "longitude": 0}]
        for payload in payloads:
            with self.subTest(payload=payload):
                self.assertEqual(self.client.post("/avistamento/tag-teste", json=payload).status_code, 400)
        with self.app.app_context():
            self.assertEqual(Avistamento.query.count(), 0)

    def test_record_and_cooldown(self):
        res = self.client.post("/avistamento/tag-teste", json={"latitude": 10.5, "longitude": 20.5})
        self.assertEqual(res.status_code, 201)
        self.assertIn("ultimo_avistamento", res.json)
        self.assertNotIn("latitude", res.json)
        self.assertEqual(self.client.post("/avistamento/tag-teste", json={
            "latitude": 11, "longitude": 21}).status_code, 429)
        with self.app.app_context():
            self.assertEqual(Avistamento.query.count(), 1)
            self.assertEqual(Avistamento.query.first().latitude, 10.5)
        profile = self.client.get("/a/tag-teste").data
        self.assertNotIn(b"10.5", profile)
        self.assertNotIn(b"Nenhum registro ainda.", profile)

    def test_unknown_tag(self):
        self.assertEqual(self.client.post("/avistamento/unknown", json={
            "latitude": 1, "longitude": 1}).status_code, 404)

    def test_demo_seed_no_invented_sightings(self):
        app = create_app({
            "TESTING": True, "DEMO_MODE": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
        })
        cadastrar_animais(app)
        with app.app_context():
            self.assertEqual(Animal.query.count(), 2)
            self.assertEqual(Avistamento.query.count(), 0)
        self.assertIn(b"almofadinhas", app.test_client().get("/").data)

    def test_request_limit(self):
        res = self.client.post("/avistamento/tag-teste", data=" " * 5000,
                               content_type="application/json")
        self.assertEqual(res.status_code, 413)


if __name__ == "__main__":
    unittest.main()
