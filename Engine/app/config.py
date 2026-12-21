import os
from datetime import timedelta
from pathlib import Path
from secrets import token_hex

from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def settings(testing):
    env = os.environ
    if testing:
        host, database, user = "127.0.0.1", "drs_hiking_test", "drs_test"
        password, port = env["TEST_MYSQL_PASSWORD"], int(env["TEST_MYSQL_PORT"])
        secret = token_hex(32)
        if port == int(env["MYSQL_PORT"]):
            raise ValueError("Testna baza zahteva zaseban port.")
    else:
        host, database, user = env["MYSQL_HOST"], env["MYSQL_DATABASE"], env["MYSQL_USER"]
        password, port = env["MYSQL_PASSWORD"], int(env["MYSQL_PORT"])
        secret = env["JWT_SECRET_KEY"]

    minutes = int(env["JWT_MINUTES"])
    if not password or user.strip().lower() in ("root", "") or len(secret.strip()) < 32 or not 1 <= minutes <= 1440:
        raise ValueError("Proveri MySQL nalog, JWT_SECRET_KEY i JWT_MINUTES.")

    return dict(
        TESTING=testing,
        SQLALCHEMY_DATABASE_URI=URL.create(
            "mysql+pymysql", username=user, password=password, host=host,
            port=port, database=database, query={"charset": "utf8mb4"},
        ),
        SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True},
        JWT_SECRET_KEY=secret,
        JWT_ACCESS_TOKEN_EXPIRES=timedelta(minutes=minutes),
        REDIS_URL=env.get(
            "REDIS_URL", "redis://127.0.0.1:6379/0"
        ),
        WEATHER_CACHE_TTL=int(
            env.get("WEATHER_CACHE_TTL", "1800")
        ),
    )
