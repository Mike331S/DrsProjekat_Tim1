import json
import requests

from flask import Blueprint, current_app, jsonify

from .extensions import db
from .models import Trail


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

    cached_data = cache.get(cache_key)

    if cached_data is not None:
        print(f"CACHE HIT: {cache_key}")
        return json.loads(cached_data)

    print(f"CACHE MISS: {cache_key}")

    data = fetch_weather(latitude, longitude)

    cache.set(
        cache_key,
        json.dumps(data),
        ex=current_app.config["WEATHER_CACHE_TTL"],
    )

    return data


@weather.get("/api/trails/<int:trail_id>/weather")
def trail_weather(trail_id):
    trail = db.session.get(Trail, trail_id)

    if trail is None:
        return jsonify({
            "error": "Staza nije pronadjena."
        }), 404

    data = get_weather(
        trail.peak_latitude,
        trail.peak_longitude,
    )

    return jsonify(data)