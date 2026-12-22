import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


class Config:
    DEMO_MODE = os.getenv("GUIAPECARE_DEMO", "1") == "1"
    SECRET_KEY = os.getenv("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "GUIAPECARE_DATABASE_URL", f"sqlite:///{BASE_DIR / 'guaipecare.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 4096
    SIGHTING_COOLDOWN_SECONDS = 60

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("GUIAPECARE_HTTPS", "0") == "1"
