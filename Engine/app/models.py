from datetime import UTC, datetime

from .extensions import db

ROLES = ("hiker", "author", "admin")
GENDERS = ("male", "female", "other")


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
