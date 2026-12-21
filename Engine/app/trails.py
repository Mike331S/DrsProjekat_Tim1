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