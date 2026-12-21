from flask import Blueprint, request
from flask_jwt_extended import current_user

from .extensions import db
from .models import Crossing, Trail, User
from .security import roles_required
from .validation import crossing_creation

crossings = Blueprint("crossings", __name__, url_prefix="/api/crossings")


@crossings.post("")
@roles_required("hiker", "author")
def create_crossing():
    try:
        fields = crossing_creation(request.get_json(silent=True))
    except ValueError as error:
        return {"message": str(error)}, 400

    trail = db.session.get(Trail, fields["trail_id"])

    if trail is None:
        return {"message": "Staza nije pronađena."}, 404

    crossing = Crossing(**fields, user_id=current_user.id)

    db.session.add(crossing)
    db.session.commit()

    return {
        "message": "Prelazak je uspešno evidentiran.",
        "crossing": crossing.public_data()
    }, 201


@crossings.get("/me")
@roles_required("hiker", "author")
def get_my_crossings():
    results = db.session.execute(
        db.select(Crossing, Trail.name)
        .join(Trail, Crossing.trail_id == Trail.id)
        .where(Crossing.user_id == current_user.id)
        .order_by(Crossing.crossing_date.desc(), Crossing.id.desc())
    ).all()

    my_crossings = []

    for crossing, trail_name in results:
        data = crossing.public_data()
        data["trail_name"] = trail_name
        my_crossings.append(data)

    return {"crossings": my_crossings}, 200


@crossings.get("/trail/<int:trail_id>")
def get_trail_crossings(trail_id):
    trail = db.session.get(Trail, trail_id)

    if trail is None:
        return {"message": "Staza nije pronađena."}, 404

    results = db.session.execute(
        db.select(Crossing, User.first_name, User.last_name)
        .join(User, Crossing.user_id == User.id)
        .where(Crossing.trail_id == trail_id)
        .order_by(Crossing.crossing_date.desc(), Crossing.id.desc())
    ).all()

    trail_crossings = []

    for crossing, first_name, last_name in results:
        data = crossing.public_data()
        data["first_name"] = first_name
        data["last_name"] = last_name
        trail_crossings.append(data)

    return {"crossings": trail_crossings}, 200