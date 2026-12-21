from datetime import UTC, datetime

from .extensions import db

ROLES = ("hiker", "author", "admin")
GENDERS = ("male", "female", "other")
DIFFICULTIES = ("easy", "medium", "hard")
WEATHER_CONDITIONS = ("sunny", "cloudy", "rain", "snow", "fog")

class User(db.Model):
    __tablename__ = "users"
    __table_args__ = {
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
        "mysql_collate": "utf8mb4_0900_as_cs",
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(254, collation="utf8mb4_0900_as_ci"), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    gender = db.Column(db.Enum(*GENDERS), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    street = db.Column(db.String(150), nullable=False)
    house_number = db.Column(db.String(20), nullable=False)
    role = db.Column(db.Enum(*ROLES), nullable=False, server_default="hiker")
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC).replace(tzinfo=None))

    def public_data(self):
        return {
            "id": self.id, "first_name": self.first_name, "last_name": self.last_name,
            "email": self.email, "role": self.role,
            "created_at": self.created_at.isoformat() + "Z",
        }

class Trail(db.Model):
    __tablename__ = "trails"
    __table_args__ = {
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
        "mysql_collate": "utf8mb4_0900_as_cs",
    }
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(150), nullable=False)
    massif = db.Column(db.String(100), nullable=False)
    length_km = db.Column(db.Float, nullable=False)
    difficulty = db.Column(db.Enum(*DIFFICULTIES), nullable=False)
    elevation_m = db.Column(db.Integer, nullable=False)
    peak_latitude = db.Column(db.Float, nullable=False)
    peak_longitude = db.Column(db.Float, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(UTC).replace(tzinfo=None))
    def public_data(self):
        return {
            "id": self.id,
            "name": self.name,
            "massif": self.massif,
            "length_km": self.length_km,
            "difficulty": self.difficulty,
            "elevation_m": self.elevation_m,
            "peak_latitude": self.peak_latitude,
            "peak_longitude": self.peak_longitude,
            "duration_minutes": self.duration_minutes,
            "author_id": self.author_id,
            "created_at": self.created_at.isoformat() + "Z",
        }

class Crossing(db.Model):
    __tablename__ = "crossings"
    __table_args__ = {
        "mysql_engine": "InnoDB",
        "mysql_charset": "utf8mb4",
        "mysql_collate": "utf8mb4_0900_as_cs",
    }

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trail_id = db.Column(db.Integer, db.ForeignKey("trails.id"), nullable=False)
    crossing_date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    distance_km = db.Column(db.Float, nullable=False)
    weather = db.Column(db.Enum(*WEATHER_CONDITIONS), nullable=False)

    def public_data(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "trail_id": self.trail_id,
            "crossing_date": self.crossing_date.isoformat(),
            "duration_minutes": self.duration_minutes,
            "distance_km": self.distance_km,
            "weather": self.weather,
        }