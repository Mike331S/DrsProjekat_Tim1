from flask import Flask

from . import security
from .auth import auth
from .cli import demo_users, set_role
from .config import settings
from .extensions import db, jwt, migrate, init_redis
from .trails import trails
from .crossings import crossings
from .weather import weather


def create_app(testing=False):
    app = Flask(__name__)
    app.config.from_mapping(settings(testing))

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    init_redis(app)

    app.register_blueprint(auth)
    app.register_blueprint(trails)
    app.register_blueprint(crossings)
    app.register_blueprint(weather)

    app.cli.add_command(demo_users)
    app.cli.add_command(set_role)

    return app