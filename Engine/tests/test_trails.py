from uuid import uuid4

import pytest
from flask_migrate import upgrade

from app import create_app
from app.extensions import db
from app.models import User, Trail

REGISTER = "/api/auth/register"
LOGIN = "/api/auth/login"
TRAILS = "/api/trails"


@pytest.fixture(scope="session")
def app():
    app = create_app(testing=True)
    with app.app_context():
        assert db.engine.url.database == "drs_hiking_test"
        assert db.engine.url.username == "drs_test"
        upgrade()
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def trail_data():
    return {
        "name": "Staza do Crvenog Cota",
        "massif": "Fruska gora",
        "length_km": 12.5,
        "difficulty": "medium",
        "elevation_m": 539,
        "peak_latitude": 45.15,
        "peak_longitude": 19.71,
        "duration_minutes": 180
    }


def bearer(token):
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def user_factory(app, client):
    user_ids = []

    def create_user(role):
        data = {
            "first_name": "Test",
            "last_name": "Korisnik",
            "gender": "male",
            "birth_date": "2003-01-01",
            "country": "Srbija",
            "street": "Test ulica",
            "house_number": "10",
            "email": f"test-{uuid4().hex}@example.com",
            "password": "Test1234"
        }

        response = client.post(REGISTER, json=data)
        assert response.status_code == 201

        user_id = response.json["user"]["id"]
        user_ids.append(user_id)

        with app.app_context():
            user = db.session.get(User, user_id)
            user.role = role
            db.session.commit()

        response = client.post(LOGIN, json={
            "email": data["email"],
            "password": data["password"]
        })

        assert response.status_code == 200

        return user_id, response.json["access_token"]

    yield create_user

    with app.app_context():
        for user_id in user_ids:
            db.session.execute(
                db.delete(Trail).where(Trail.author_id == user_id)
            )
            db.session.execute(
                db.delete(User).where(User.id == user_id)
            )

        db.session.commit()


def test_create_trail(app, client, user_factory, trail_data):
    author_id, token = user_factory("author")

    response = client.post(
        TRAILS,
        json=trail_data,
        headers=bearer(token)
    )

    assert response.status_code == 201

    trail = response.json["trail"]

    assert trail["author_id"] == author_id
    assert trail["created_at"].endswith("Z")

    with app.app_context():
        stored = db.session.get(Trail, trail["id"])

        assert stored is not None
        assert stored.author_id == author_id

        for key, value in trail_data.items():
            if isinstance(value, float):
                assert trail[key] == pytest.approx(value)
                assert getattr(stored, key) == pytest.approx(value)
            else:
                assert trail[key] == value
                assert getattr(stored, key) == value


@pytest.mark.parametrize("role", ["hiker", "admin"])
def test_create_trail_denied(client, user_factory, trail_data, role):
    _, token = user_factory(role)

    response = client.post(
        TRAILS,
        json=trail_data,
        headers=bearer(token)
    )

    assert response.status_code == 403


def test_create_trail_unauthorized(client, trail_data):
    response = client.post(TRAILS, json=trail_data)

    assert response.status_code == 401

@pytest.mark.parametrize("change", [
    {"name": ""},
    {"name": "123"},
    {"name": "x" * 151},
    {"massif": ""},
    {"massif": "x" * 101},
    {"length_km": -5},
    {"length_km": 0},
    {"length_km": "12.5"},
    {"difficulty": "unknown"},
    {"elevation_m": 10000},
    {"peak_latitude": 91},
    {"peak_longitude": 181},
    {"duration_minutes": 0},
    {"duration_minutes": -10},
    {"author_id": 1},
    {"id": 1},
])
def test_invalid_trail(client, user_factory, trail_data, change):
    _, token = user_factory("author")

    response = client.post(
        TRAILS,
        json={**trail_data, **change},
        headers=bearer(token)
    )

    assert response.status_code == 400


def test_missing_trail_data(client, user_factory, trail_data):
    _, token = user_factory("author")

    for key in trail_data:
        response = client.post(
            TRAILS,
            json={k: v for k, v in trail_data.items() if k != key},
            headers=bearer(token)
        )

        assert response.status_code == 400

def test_get_trails(client, user_factory, trail_data):
    author_id, token = user_factory("author")

    first = client.post(
        TRAILS,
        json=trail_data,
        headers=bearer(token)
    )

    second = client.post(
        TRAILS,
        json={**trail_data, "name": "Druga testna staza"},
        headers=bearer(token)
    )

    assert first.status_code == 201
    assert second.status_code == 201

    response = client.get(TRAILS)

    assert response.status_code == 200

    trails = response.json["trails"]
    ids = [trail["id"] for trail in trails]

    assert first.json["trail"]["id"] in ids
    assert second.json["trail"]["id"] in ids
    assert ids == sorted(ids)


def test_get_trail(client, user_factory, trail_data):
    _, token = user_factory("author")

    created = client.post(
        TRAILS,
        json=trail_data,
        headers=bearer(token)
    )

    assert created.status_code == 201

    trail = created.json["trail"]

    response = client.get(f"{TRAILS}/{trail['id']}")

    assert response.status_code == 200
    assert response.json["trail"] == trail


def test_get_missing_trail(client):
    response = client.get(f"{TRAILS}/0")

    assert response.status_code == 404
    assert response.json["message"] == "Staza nije pronađena."