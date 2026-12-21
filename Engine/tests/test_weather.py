import json
from unittest.mock import Mock, patch

import pytest
import requests
from redis.exceptions import RedisError

from app.weather import fetch_weather, get_weather
from test_trails import app, client, user_factory, trail_data, bearer


LATITUDE = 45.15
LONGITUDE = 19.71
CACHE_KEY = "weather:45.15:19.71"

WEATHER_DATA = {
    "temperature": 12.5,
    "wind_speed": 15.0,
    "precipitation": 0.2,
    "visibility": 10000.0,
}


@pytest.fixture
def cache(app, monkeypatch):
    cache = Mock()
    cache.get.return_value = None

    monkeypatch.setitem(app.extensions, "redis", cache)

    return cache


@pytest.fixture
def trail_id(client, user_factory, trail_data):
    _, token = user_factory("author")

    response = client.post(
        "/api/trails",
        json=trail_data,
        headers=bearer(token)
    )

    assert response.status_code == 201

    return response.json["trail"]["id"]


def test_fetch_weather():
    with patch("app.weather.requests.get") as request:
        request.return_value.json.return_value = {
            "current": {
                "temperature_2m": 12.5,
                "wind_speed_10m": 15.0,
                "precipitation": 0.2,
                "visibility": 10000.0,
            }
        }

        result = fetch_weather(LATITUDE, LONGITUDE)

        assert result == WEATHER_DATA

        request.assert_called_once()
        request.return_value.raise_for_status.assert_called_once()


def test_weather_cache_miss(app, cache):
    with app.app_context():
        with patch(
            "app.weather.fetch_weather",
            return_value=WEATHER_DATA
        ) as fetch:

            result = get_weather(LATITUDE, LONGITUDE)

            assert result == WEATHER_DATA

            cache.get.assert_called_once_with(CACHE_KEY)
            fetch.assert_called_once_with(LATITUDE, LONGITUDE)
            cache.set.assert_called_once()


def test_weather_cache_hit(app, cache):
    cache.get.return_value = json.dumps(WEATHER_DATA)

    with app.app_context():
        with patch("app.weather.fetch_weather") as fetch:

            result = get_weather(LATITUDE, LONGITUDE)

            assert result == WEATHER_DATA

            cache.get.assert_called_once_with(CACHE_KEY)
            fetch.assert_not_called()
            cache.set.assert_not_called()


def test_weather_cache_ttl(app, cache):
    with app.app_context():
        with patch(
            "app.weather.fetch_weather",
            return_value=WEATHER_DATA
        ):

            get_weather(LATITUDE, LONGITUDE)

            cache.set.assert_called_once_with(
                CACHE_KEY,
                json.dumps(WEATHER_DATA),
                ex=app.config["WEATHER_CACHE_TTL"]
            )


def test_weather_redis_unavailable(app, cache):
    cache.get.side_effect = RedisError("Redis unavailable")
    cache.set.side_effect = RedisError("Redis unavailable")

    with app.app_context():
        with patch(
            "app.weather.fetch_weather",
            return_value=WEATHER_DATA
        ) as fetch:

            result = get_weather(LATITUDE, LONGITUDE)

            assert result == WEATHER_DATA

            fetch.assert_called_once_with(LATITUDE, LONGITUDE)
            cache.set.assert_called_once()


def test_trail_weather_success(client, trail_id, cache):
    with patch(
        "app.weather.fetch_weather",
        return_value=WEATHER_DATA
    ) as fetch:

        response = client.get(
            f"/api/trails/{trail_id}/weather"
        )

        assert response.status_code == 200
        assert response.json == WEATHER_DATA

        fetch.assert_called_once()


def test_trail_weather_not_found(client, cache):
    with patch("app.weather.fetch_weather") as fetch:

        response = client.get("/api/trails/0/weather")

        assert response.status_code == 404
        assert response.json["error"] == "Staza nije pronadjena."

        fetch.assert_not_called()
        cache.get.assert_not_called()


def test_weather_api_unavailable(client, trail_id, cache):
    with patch(
        "app.weather.requests.get",
        side_effect=requests.Timeout("Test timeout")
    ):

        response = client.get(
            f"/api/trails/{trail_id}/weather"
        )

        assert response.status_code == 503

        assert response.json["error"] == (
            "Vremenski servis trenutno nije dostupan."
        )

        cache.set.assert_not_called()