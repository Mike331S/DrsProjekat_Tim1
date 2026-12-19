from functools import wraps

from flask_jwt_extended import current_user, jwt_required

from .extensions import db, jwt
from .models import ROLES, User


@jwt.user_lookup_loader
def load_user(header, claims):
    # Uloga dolazi iz baze pri svakom zahtevu, čak i ako je token izdat ranije.
    subject = claims["sub"]
    if not isinstance(subject, str) or not subject.isdecimal() or len(subject) > 10:
        return None
    return db.session.get(User, int(subject))


@jwt.user_lookup_error_loader
def unknown_user(header, claims):
    return {"message": "Korisnički nalog nije dostupan."}, 401


@jwt.unauthorized_loader
def missing_token(reason):
    return {"message": "Prijava je obavezna."}, 401


@jwt.invalid_token_loader
def invalid_token(reason):
    return {"message": "Token nije ispravan."}, 401


@jwt.expired_token_loader
def expired_token(header, claims):
    return {"message": "Sesija je istekla. Prijavite se ponovo."}, 401


def roles_required(*roles):
    if not roles or not set(roles).issubset(ROLES):
        raise ValueError("Proveri spisak dozvoljenih uloga.")

    def decorate(view):
        @wraps(view)
        @jwt_required()
        def protected(*args, **kwargs):
            if current_user.role not in roles:
                return {"message": "Nemate dozvolu za ovu radnju."}, 403
            return view(*args, **kwargs)
        return protected
    return decorate
