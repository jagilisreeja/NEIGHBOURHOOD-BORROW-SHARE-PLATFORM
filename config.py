"""
config.py - application settings.
The secret key is read from the SECRET_KEY environment variable, or generated
once and stored in instance/secret_key.txt (never commit that file).
"""
import os
import secrets
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"


def _load_secret_key():
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    INSTANCE_DIR.mkdir(exist_ok=True)
    key_file = INSTANCE_DIR / "secret_key.txt"
    if not key_file.exists():
        key_file.write_text(secrets.token_hex(32))
    return key_file.read_text().strip()


class Config:
    SECRET_KEY = _load_secret_key()
    DATABASE = str(INSTANCE_DIR / "borrowshare.db")
    UPLOAD_FOLDER = str(BASE_DIR / "static" / "uploads")
    MAX_CONTENT_LENGTH = 3 * 1024 * 1024          # 3 MB upload limit
    ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("COOKIE_SECURE") == "1"  # set to 1 when using HTTPS
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
