from flask import Blueprint, request
from flask_jwt_extended import create_access_token, current_user, jwt_required
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db
from .models import User
from .validation import credentials, registration

auth = Blueprint("auth", __name__, url_prefix="/api/auth")
DUPLICATE = {"message": "Ova imejl adresa je već registrovana."}, 409


@auth.after_request
def prevent_caching(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@auth.post("/register")
def register():
    try:
        fields, password = registration(request.get_json(silent=True))
    except ValueError as error:
        return {"message": str(error)}, 400

    if db.session.scalar(db.select(User.id).filter_by(email=fields["email"])):
        return DUPLICATE
    user = User(**fields, role="hiker", password_hash=generate_password_hash(password, method="scrypt"))
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError as error:
        db.session.rollback()
        # UNIQUE štiti i od istovremenih registracija iste adrese.
        if error.orig.args[0] == 1062:
            return DUPLICATE
        raise
    return {"message": "Nalog je kreiran. Prijavite se.", "user": user.public_data()}, 201


@auth.post("/login")
def login():
    try:
        email, password = credentials(request.get_json(silent=True))
    except ValueError as error:
        return {"message": str(error)}, 400

    user = db.session.scalar(db.select(User).filter_by(email=email))
    if not user or not check_password_hash(user.password_hash, password):
        return {"message": "Imejl ili lozinka nisu ispravni."}, 401

    return {"access_token": create_access_token(identity=str(user.id)), "user": user.public_data()}


@auth.get("/me")
@jwt_required()
def me():
    return {"user": current_user.public_data()}
