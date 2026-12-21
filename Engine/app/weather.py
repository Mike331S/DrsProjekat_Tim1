import requests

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