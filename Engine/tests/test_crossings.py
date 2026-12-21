import pytest

from app.extensions import db
from app.models import Crossing

from test_trails import app, client, user_factory, trail_data, bearer


CROSSINGS = "/api/crossings"
TRAILS = "/api/trails"


@pytest.fixture
def trail(app, client, user_factory, trail_data):
    _, token = user_factory("author")

    response = client.post(
        TRAILS,
        json=trail_data,
        headers=bearer(token)
    )

    assert response.status_code == 201

    trail_id = response.json["trail"]["id"]

    yield trail_id

    with app.app_context():
        db.session.execute(
            db.delete(Crossing).where(Crossing.trail_id == trail_id)
        )
        db.session.commit()


@pytest.fixture
def crossing_data(trail):
    return {
        "trail_id": trail,
        "crossing_date": "2026-12-19",
        "duration_minutes": 150,
        "distance_km": 12.5,
        "weather": "sunny"
    }


@pytest.mark.parametrize("role", ["hiker", "author"])
def test_create_crossing(app, client, user_factory, crossing_data, role):
    user_id, token = user_factory(role)

    response = client.post(
        CROSSINGS,
        json=crossing_data,
        headers=bearer(token)
    )

    assert response.status_code == 201

    crossing = response.json["crossing"]

    assert crossing["user_id"] == user_id

    for key, value in crossing_data.items():
        assert crossing[key] == value

    with app.app_context():
        stored = db.session.get(Crossing, crossing["id"])

        assert stored is not None
        assert stored.user_id == user_id
        assert stored.trail_id == crossing_data["trail_id"]


def test_create_crossing_unauthorized(client, crossing_data):
    response = client.post(CROSSINGS, json=crossing_data)

    assert response.status_code == 401


def test_create_crossing_denied(client, user_factory, crossing_data):
    _, token = user_factory("admin")

    response = client.post(
        CROSSINGS,
        json=crossing_data,
        headers=bearer(token)
    )

    assert response.status_code == 403


@pytest.mark.parametrize("change", [
    {"trail_id": -1},
    {"crossing_date": "neispravan-datum"},
    {"crossing_date": "2026-02-31"},
    {"crossing_date": "2999-01-01"},
    {"duration_minutes": 0},
    {"duration_minutes": -10},
    {"distance_km": 0},
    {"distance_km": -5},
    {"weather": "unknown"},
    {"user_id": 1},
    {"id": 1},
])
def test_invalid_crossing(client, user_factory, crossing_data, change):
    _, token = user_factory("hiker")

    response = client.post(
        CROSSINGS,
        json={**crossing_data, **change},
        headers=bearer(token)
    )

    assert response.status_code == 400


def test_missing_crossing_data(client, user_factory, crossing_data):
    _, token = user_factory("hiker")

    for key in crossing_data:
        response = client.post(
            CROSSINGS,
            json={k: v for k, v in crossing_data.items() if k != key},
            headers=bearer(token)
        )

        assert response.status_code == 400


def test_get_my_crossings(client, user_factory, crossing_data):
    first_id, first_token = user_factory("hiker")
    _, second_token = user_factory("author")

    first = client.post(
        CROSSINGS,
        json=crossing_data,
        headers=bearer(first_token)
    )

    second = client.post(
        CROSSINGS,
        json=crossing_data,
        headers=bearer(second_token)
    )

    assert first.status_code == 201
    assert second.status_code == 201

    response = client.get(
        CROSSINGS + "/me",
        headers=bearer(first_token)
    )

    assert response.status_code == 200

    crossings = response.json["crossings"]

    assert len(crossings) == 1
    assert crossings[0]["user_id"] == first_id
    assert "trail_name" in crossings[0]


def test_get_my_crossings_unauthorized(client):
    response = client.get(CROSSINGS + "/me")

    assert response.status_code == 401


def test_get_trail_crossings(client, user_factory, crossing_data, trail):
    first_id, first_token = user_factory("hiker")
    second_id, second_token = user_factory("author")

    first = client.post(
        CROSSINGS,
        json=crossing_data,
        headers=bearer(first_token)
    )

    second = client.post(
        CROSSINGS,
        json=crossing_data,
        headers=bearer(second_token)
    )

    assert first.status_code == 201
    assert second.status_code == 201

    response = client.get(f"{CROSSINGS}/trail/{trail}")

    assert response.status_code == 200

    crossings = response.json["crossings"]

    assert len(crossings) == 2
    assert {c["user_id"] for c in crossings} == {first_id, second_id}
    assert all(c["trail_id"] == trail for c in crossings)


def test_get_empty_trail_crossings(client, trail):
    response = client.get(f"{CROSSINGS}/trail/{trail}")

    assert response.status_code == 200
    assert response.json["crossings"] == []


def test_get_missing_trail_crossings(client):
    response = client.get(CROSSINGS + "/trail/0")

    assert response.status_code == 404