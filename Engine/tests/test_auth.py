from datetime import date, timedelta
from uuid import uuid4

import pytest
from flask_jwt_extended import create_access_token, decode_token
from flask_migrate import upgrade
from werkzeug.security import check_password_hash

from app import create_app
from app.extensions import db
from app.models import User
from app.security import roles_required

REGISTER = "/api/auth/register"
LOGIN = "/api/auth/login"
ME = "/api/auth/me"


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
def data(app):
    email = f"test-{uuid4().hex}@example.com"
    yield dict(first_name="Đurđa", last_name="Čović", gender="female",
               birth_date="2001-01-02", country="Srbija", street="Žička Šuma",
               house_number="12A", email=email, password="Pčela-" + uuid4().hex)
    with app.app_context():
        db.session.execute(db.delete(User).where(User.email == email))
        db.session.commit()


@pytest.fixture
def registered(client, data):
    response = client.post(REGISTER, json=data)
    assert response.status_code == 201
    assert set(response.json["user"]) == {"id", "first_name", "last_name", "email", "role", "created_at"}
    return response.json["user"]


@pytest.fixture
def token(client, registered, data):
    response = client.post(LOGIN, json={"email": data["email"].upper(), "password": data["password"]})
    assert response.status_code == 200
    assert response.json["user"] == registered
    return response.json["access_token"]


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_storage(app, registered, data):
    with app.app_context():
        user = db.session.get(User, registered["id"])
        assert user.role == registered["role"] == "hiker"
        assert user.created_at and registered["created_at"].endswith("Z")
        assert user.birth_date == date.fromisoformat(data["birth_date"])
        for key in data.keys() - {"password", "birth_date"}:
            assert getattr(user, key) == data[key]
        assert user.password_hash != data["password"]
        assert check_password_hash(user.password_hash, data["password"])
        assert db.session.scalar(db.text(
            "SELECT ENGINE FROM information_schema.tables "
            "WHERE table_schema=DATABASE() AND table_name='users'"
        )) == "InnoDB"


def test_duplicate(client, data, registered):
    assert client.post(REGISTER, json={**data, "email": data["email"].upper()}).status_code == 409


@pytest.mark.parametrize("change", [
    {"role": "author"}, {"role": "admin"}, {"id": 1}, {"email": "bez-adrese"},
    {"password": "short"}, {"password": " " * 10}, {"gender": "unknown"},
    {"birth_date": "2023-02-29"}, {"birth_date": "2999-01-01"}, {"birth_date": 1},
    {"first_name": "  "}, {"last_name": None}, {"country": "x" * 101},
    {"street": []}, {"house_number": ""}, {"first_name": "123"},
])
def test_invalid(client, data, change):
    assert client.post(REGISTER, json={**data, **change}).status_code == 400


def test_missing(client, data):
    for key in data:
        assert client.post(REGISTER, json={k: v for k, v in data.items() if k != key}).status_code == 400
    for route in (REGISTER, LOGIN):
        assert client.post(route, json=[]).status_code == 400
        assert client.post(route, data="{", content_type="application/json").status_code == 400


def test_bad_login(client, data, registered):
    wrong = client.post(LOGIN, json={"email": data["email"], "password": "pogresna123"})
    missing = client.post(LOGIN, json={"email": "x" + data["email"], "password": data["password"]})
    assert wrong.status_code == missing.status_code == 401
    assert wrong.json == missing.json


def test_identity(app, client, registered, token):
    with app.app_context():
        claims = decode_token(token)
        assert claims["sub"] == str(registered["id"])
        assert claims["exp"] - claims["iat"] == app.config["JWT_ACCESS_TOKEN_EXPIRES"].total_seconds()
    result = client.get(ME, headers=bearer(token))
    assert result.status_code == 200 and result.json == {"user": registered}
    assert result.headers["Cache-Control"] == "no-store"


def test_denied(app, client, registered, token):
    with app.app_context():
        expired = create_access_token(identity=str(registered["id"]), expires_delta=timedelta(seconds=-5))
    assert client.get(ME).status_code == 401
    for invalid in ("bad", token + "abc", expired):
        assert client.get(ME, headers=bearer(invalid)).status_code == 401
    with app.app_context():
        db.session.delete(db.session.get(User, registered["id"]))
        db.session.commit()
    assert client.get(ME, headers=bearer(token)).status_code == 401


def test_live_roles(app, client, token, data):
    @roles_required("author")
    def only_author():
        return "ok", 200

    for role, expected in [("hiker", 403), ("author", 200), ("admin", 403), ("hiker", 403)]:
        result = app.test_cli_runner().invoke(args=["set-role", data["email"], role])
        assert result.exit_code == 0
        with app.test_request_context(headers=bearer(token)):
            assert only_author()[1] == expected
        assert client.get(ME, headers=bearer(token)).json["user"]["role"] == role
