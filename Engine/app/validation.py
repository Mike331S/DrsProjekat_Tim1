import re
from datetime import date

from email_validator import EmailNotValidError, validate_email

from .models import GENDERS, DIFFICULTIES, WEATHER_CONDITIONS

TEXT_FIELDS = {
    "first_name": ("Ime", 80), "last_name": ("Prezime", 80),
    "country": ("Država", 100), "street": ("Ulica", 150), "house_number": ("Broj", 20),
}

TRAIL_TEXT_FIELDS = {
    "name": ("Naziv staze", 150),
    "massif": ("Planinski masiv", 100),
}

def credentials(data):
    if not isinstance(data, dict) or not isinstance(data.get("email"), str):
        raise ValueError("Unesite imejl adresu.")
    try:
        email = validate_email(data["email"].strip(), check_deliverability=False,
                               allow_smtputf8=False).normalized.lower()
    except EmailNotValidError:
        raise ValueError("Imejl adresa nije ispravna.") from None

    password = data.get("password")
    if not isinstance(password, str) or not password.strip() or not 8 <= len(password) <= 128:
        raise ValueError("Lozinka mora imati od 8 do 128 znakova i ne sme biti prazna.")
    return email, password


def registration(data):
    email, password = credentials(data)
    if data.keys() - TEXT_FIELDS.keys() - {"email", "password", "birth_date", "gender"}:
        raise ValueError("Zahtev sadrži nedozvoljena polja.")

    fields = {"email": email}
    for key, (label, limit) in TEXT_FIELDS.items():
        raw = data.get(key)
        value = raw.strip() if isinstance(raw, str) else ""
        if not value.isprintable() or not 1 <= len(value) <= limit:
            raise ValueError(f"{label} je obavezno polje sa najviše {limit} znakova.")
        if key != "house_number" and not any(c.isalpha() for c in value):
            raise ValueError(f"Polje „{label}” mora sadržati slova.")
        if key == "house_number" and not any(c.isalnum() for c in value):
            raise ValueError("Unesite kućni broj ili oznaku bb.")
        fields[key] = value

    if data.get("gender") not in GENDERS:
        raise ValueError("Izaberite pol.")
    fields["gender"] = data["gender"]
    raw = data.get("birth_date")
    if not isinstance(raw, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", raw):
        raise ValueError("Unesite datum rođenja u formatu GGGG-MM-DD.")
    try:
        born = date.fromisoformat(raw)
    except ValueError:
        raise ValueError("Datum rođenja nije ispravan.") from None
    if not date(1900, 1, 1) <= born <= date.today():
        raise ValueError("Datum rođenja mora biti između 1. 1. 1900. i danas.")
    fields["birth_date"] = born
    return fields, password


def trail_creation(data):
    if not isinstance(data, dict):
        raise ValueError("Podaci o stazi nisu ispravni.")

    fields = {}
    if data.keys() - TRAIL_TEXT_FIELDS.keys() - {
        "difficulty", "length_km", "elevation_m",
        "peak_latitude", "peak_longitude", "duration_minutes"
    }:
        raise ValueError("Zahtev sadrži nedozvoljena polja.")
    for key, (label, limit) in TRAIL_TEXT_FIELDS.items():
        raw = data.get(key)
        value = raw.strip() if isinstance(raw, str) else ""

        if not value.isprintable() or not 1 <= len(value) <= limit:
            raise ValueError(f"{label} je obavezno polje sa najviše {limit} znakova.")

        if not any(c.isalpha() for c in value):
            raise ValueError(f"Polje „{label}” mora sadržati slova.")

        fields[key] = value

    if data.get("difficulty") not in DIFFICULTIES:
        raise ValueError("Izaberite ispravnu težinu staze.")

    fields["difficulty"] = data["difficulty"]


    length = data.get("length_km")

    if type(length) not in (int, float) or not 0 < length <= 10000:
        raise ValueError("Dužina staze mora biti pozitivan broj do 10000 km.")

    fields["length_km"] = length

    elevation = data.get("elevation_m")

    if type(elevation) is not int or not -500 <= elevation <= 9000:
        raise ValueError("Nadmorska visina mora biti ceo broj između -500 i 9000 metara.")

    fields["elevation_m"] = elevation


    latitude = data.get("peak_latitude")

    if type(latitude) not in (int, float) or not -90 <= latitude <= 90:
        raise ValueError("Geografska širina mora biti između -90 i 90 stepeni.")

    fields["peak_latitude"] = latitude

    longitude = data.get("peak_longitude")

    if type(longitude) not in (int, float) or not -180 <= longitude <= 180:
        raise ValueError("Geografska dužina mora biti između -180 i 180 stepeni.")

    fields["peak_longitude"] = longitude


    duration = data.get("duration_minutes")

    if type(duration) is not int or not 1 <= duration <= 525600:
        raise ValueError("Trajanje staze mora biti pozitivan ceo broj do 525600 minuta.")

    fields["duration_minutes"] = duration
    return fields



def crossing_creation(data):
    if not isinstance(data, dict):
        raise ValueError("Podaci o prelasku nisu ispravni.")

    fields = {}

    if data.keys() - {
        "trail_id", "crossing_date", "duration_minutes",
        "distance_km", "weather"
    }:
        raise ValueError("Zahtev sadrži nedozvoljena polja.")

    trail_id = data.get("trail_id")

    if type(trail_id) is not int or trail_id <= 0:
        raise ValueError("ID staze nije ispravan.")

    fields["trail_id"] = trail_id

    raw = data.get("crossing_date")

    if not isinstance(raw, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", raw):
        raise ValueError("Unesite datum prelaska u formatu GGGG-MM-DD.")

    try:
        crossing_date = date.fromisoformat(raw)
    except ValueError:
        raise ValueError("Datum prelaska nije ispravan.") from None

    if not date(1000, 1, 1) <= crossing_date <= date.today():
        raise ValueError("Unesite ispravan datum prelaska koji nije u budućnosti.")

    fields["crossing_date"] = crossing_date

    duration = data.get("duration_minutes")

    if type(duration) is not int or not 1 <= duration <= 525600:
        raise ValueError("Trajanje prelaska mora biti pozitivan ceo broj do 525600 minuta.")

    fields["duration_minutes"] = duration

    distance = data.get("distance_km")

    if type(distance) not in (int, float) or not 0 < distance <= 10000:
        raise ValueError("Pređena distanca mora biti pozitivan broj do 10000 km.")

    fields["distance_km"] = distance

    if data.get("weather") not in WEATHER_CONDITIONS:
        raise ValueError("Izaberite ispravne vremenske uslove.")

    fields["weather"] = data["weather"]

    return fields