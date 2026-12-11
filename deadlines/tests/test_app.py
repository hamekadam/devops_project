import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(str(tmp_path / "test.db"))
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_toevoegen_en_tonen(client):
    client.post("/toevoegen", data={"vak": "DevOps", "titel": "labo 6", "datum": "2026-12-20"},
                headers={"Remote-User": "adam"})
    pagina = client.get("/", headers={"Remote-User": "adam"}).get_data(as_text=True)
    assert "labo 6" in pagina


def test_gebruikers_zien_elkaars_deadlines_niet(client):
    client.post("/toevoegen", data={"vak": "NLP", "titel": "geheim", "datum": "2026-12-20"},
                headers={"Remote-User": "adam"})
    pagina = client.get("/", headers={"Remote-User": "iemand-anders"}).get_data(as_text=True)
    assert "geheim" not in pagina


def test_ongeldige_datum_wordt_geweigerd(client):
    antwoord = client.post("/toevoegen", data={"vak": "X", "titel": "Y", "datum": "geen-datum"})
    assert antwoord.status_code == 400


def test_links_houden_rekening_met_het_pad(client):
    pagina = client.get("/", headers={"X-Forwarded-Prefix": "/deadlines"}).get_data(as_text=True)
    assert 'action="/deadlines/toevoegen"' in pagina
