"""
utils.py - small helper functions used across the app.
"""
import functools
import math
import re
import uuid
from datetime import date
from pathlib import Path

from flask import current_app, flash, g, redirect, request, url_for

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9+\-\s()]{7,20}$")


def login_required(view):
    """Decorator: redirect anonymous visitors to the login page."""
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in to continue.", "info")
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)
    return wrapped


def clean(value, max_len=200):
    """Trim whitespace and limit length."""
    return (value or "").strip()[:max_len]


def parse_date(text):
    """'2026-05-01' -> date object, or None if invalid."""
    try:
        return date.fromisoformat((text or "").strip())
    except ValueError:
        return None


def is_safe_next(url):
    """Only allow redirects inside our own site (prevents open-redirect attacks)."""
    return bool(url) and url.startswith("/") and not url.startswith("//") and "\\" not in url


def haversine_km(lat1, lon1, lat2, lon2):
    """Distance in km between two latitude/longitude points."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 1)


def distance_between(user_row, lat, lng):
    if user_row is None or None in (user_row["latitude"], user_row["longitude"], lat, lng):
        return None
    return haversine_km(user_row["latitude"], user_row["longitude"], lat, lng)


# ---------------------------------------------------------------- photo upload
def _image_kind(head: bytes):
    """Check the real file content (magic bytes), not just the file name."""
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    return None


def save_photo(file_storage):
    """Validate and store an uploaded photo. Returns the new file name or None."""
    if not file_storage or not file_storage.filename:
        return None
    ext = file_storage.filename.rsplit(".", 1)[-1].lower() if "." in file_storage.filename else ""
    if ext not in current_app.config["ALLOWED_EXTENSIONS"]:
        raise ValueError("Photo must be a JPG, PNG, GIF or WEBP image.")
    head = file_storage.stream.read(16)
    file_storage.stream.seek(0)
    kind = _image_kind(head)
    if kind is None:
        raise ValueError("That file is not a valid image.")
    name = f"{uuid.uuid4().hex}.{kind}"           # random name: no path tricks, no clashes
    file_storage.save(Path(current_app.config["UPLOAD_FOLDER"]) / name)
    return name


def delete_photo(name):
    if name:
        try:
            (Path(current_app.config["UPLOAD_FOLDER"]) / name).unlink(missing_ok=True)
        except OSError:
            pass


# ---------------------------------------------------------------- item status
def availability(item, today_iso):
    """Returns (css_class, label) describing whether an item can be requested now."""
    if item["on_loan_until"]:
        return "loan", f"On loan until {item['on_loan_until']}"
    if not item["is_available"]:
        return "off", "Not available"
    if item["available_until"] and item["available_until"] < today_iso:
        return "off", "Availability ended"
    return "ok", "Available"
