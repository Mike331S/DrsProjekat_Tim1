import json
import requests

from flask import Blueprint, current_app, jsonify

from .extensions import db
from .models import Trail
from redis.exceptions import RedisError


weather = Blueprint("weather", __name__)

WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_weather(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "wind_speed_10m,"
            "precipitation,"
            "visibility"
        ),
    }

    response = requests.get(
        WEATHER_API_URL,
        params=params,
        timeout=5,
    )

    response.raise_for_status()

    data = response.json()["current"]

    return {
        "temperature": data["temperature_2m"],
        "wind_speed": data["wind_speed_10m"],
        "precipitation": data["precipitation"],
        "visibility": data["visibility"],
    }


def get_weather(latitude, longitude):
    cache = current_app.extensions["redis"]

    cache_key = f"weather:{latitude:.2f}:{longitude:.2f}"

    try:
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            print(f"CACHE HIT: {cache_key}")
            return json.loads(cached_data)

    except (RedisError, ValueError) as error:
        print(f"CACHE READ ERROR: {error}")

    print(f"CACHE MISS: {cache_key}")

    data = fetch_weather(latitude, longitude)

    try:
        cache.set(
            cache_key,
            json.dumps(data),
            ex=current_app.config["WEATHER_CACHE_TTL"],
        )

    except RedisError as error:
        print(f"CACHE WRITE ERROR: {error}")

    return data


@weather.get("/api/trails/<int:trail_id>/weather")
def trail_weather(trail_id):
    trail = db.session.get(Trail, trail_id)

    if trail is None:
        return jsonify({
            "error": "Staza nije pronadjena."
        }), 404

    try:
        data = get_weather(
            trail.peak_latitude,
            trail.peak_longitude,
        )

    except (requests.RequestException, KeyError,
            ValueError, TypeError) as error:

        current_app.logger.warning(
            "Weather API error: %s", error
        )

        return jsonify({
            "error": "Vremenski servis trenutno nije dostupan."
        }), 503

    return jsonify(data)