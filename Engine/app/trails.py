from flask import Blueprint, request
from flask_jwt_extended import current_user

from .extensions import db
from .models import Trail
from .security import roles_required
from .validation import trail_creation

trails = Blueprint("trails", __name__, url_prefix="/api/trails")

@trails.post("")
@roles_required("author")
def create_trail():
    try:
        fields = trail_creation(request.get_json(silent=True))
    except ValueError as error:
        return {"message": str(error)}, 400
    
    trail = Trail(**fields, author_id=current_user.id)

    db.session.add(trail)
    db.session.commit()

    return {"message": "Staza je uspešno kreirana.", "trail": trail.public_data()}, 201

@trails.get("")
def get_trails():
    all_trails = db.session.scalars(db.select(Trail).order_by(Trail.id)).all()

    return {"trails": [trail.public_data() for trail in all_trails]}, 200

@trails.get("/<int:trail_id>")
def get_trail(trail_id):
    trail = db.session.get(Trail, trail_id)

    if trail is None:
        return {"message": "Staza nije pronađena."}, 404

    return {"trail": trail.public_data()}, 200