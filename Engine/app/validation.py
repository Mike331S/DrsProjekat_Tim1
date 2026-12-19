import re
from datetime import date

from email_validator import EmailNotValidError, validate_email

from .models import GENDERS

TEXT_FIELDS = {
    "first_name": ("Ime", 80), "last_name": ("Prezime", 80),
    "country": ("Država", 100), "street": ("Ulica", 150), "house_number": ("Broj", 20),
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
