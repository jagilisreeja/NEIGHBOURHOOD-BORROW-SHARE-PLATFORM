"""
app.py - creates and runs the Flask application.
Run:  python app.py
"""
import logging
import os
import secrets
import sqlite3
from datetime import date

from flask import Flask, abort, g, render_template, request, session

import db
import utils
from config import Config


def csrf_token():
    """One random token per session, placed in every form to block CSRF attacks."""
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    app.teardown_appcontext(db.close_db)
    with app.app_context():
        db.ensure_db()

    from routes import auth, borrow, items, main, profile
    for module in (main, auth, profile, items, borrow):
        app.register_blueprint(module.bp)

    @app.before_request
    def load_user_and_check_csrf():
        if request.endpoint == "static":
            return
        g.user = None
        uid = session.get("user_id")
        if uid:
            g.user = db.query("SELECT * FROM users WHERE id = ?", (uid,), one=True)
            if g.user is None:
                session.clear()
        if request.method == "POST":
            if not session.get("_csrf") or session["_csrf"] != request.form.get("csrf_token"):
                abort(400)

    @app.context_processor
    def inject_globals():
        pending = 0
        if g.get("user"):
            pending = db.query(
                """SELECT COUNT(*) AS c FROM borrow_requests r JOIN items i ON i.id = r.item_id
                   WHERE i.owner_id = ? AND r.status = 'pending'""", (g.user["id"],), one=True)["c"]
        return dict(csrf_token=csrf_token, today=date.today().isoformat(),
                    pending_count=pending, availability=utils.availability)

    messages = {
        400: "Your session expired or the form was invalid. Please go back and try again.",
        403: "You do not have permission to do that.",
        404: "We could not find that page.",
        413: "That file is too large (maximum 3 MB).",
        500: "Something went wrong on our side. Please try again.",
    }

    def make_handler(code):
        def handler(err):
            return render_template("error.html", code=code, message=messages[code]), code
        return handler

    for code in messages:
        app.register_error_handler(code, make_handler(code))

    @app.errorhandler(sqlite3.Error)
    def database_error(err):
        app.logger.exception("Database error: %s", err)
        return render_template("error.html", code=500, message=messages[500]), 500

    logging.basicConfig(level=logging.INFO)
    return app


if __name__ == "__main__":
    create_app().run(debug=True)
