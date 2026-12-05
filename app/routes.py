import re
from flask import Blueprint, request, redirect, jsonify, render_template
import validators
from app import db
from app.models import Url
from app.utils import generate_code

main = Blueprint("main", __name__)

# Only letters, numbers, hyphen and underscore. Length 3 to 20.
ALIAS_PATTERN = re.compile(r"^[A-Za-z0-9_-]{3,20}$")

# Names we don't allow because they clash with our own routes/folders
RESERVED = {"shorten", "static", "admin", "api", "login", "signup", "dashboard"}


@main.route("/")
def index():
    return render_template("index.html")


@main.route("/shorten", methods=["POST"])
def shorten():
    data = request.get_json() or {}
    long_url = (data.get("url") or "").strip()
    alias = (data.get("alias") or "").strip()

    # --- validate the long URL ---
    if not long_url.startswith(("http://", "https://")):
        long_url = "https://" + long_url

    if not validators.url(long_url):
        return jsonify(error="Invalid URL"), 400

    # --- decide the short code ---
    if alias:
        if not ALIAS_PATTERN.match(alias):
            return jsonify(
                error="Alias must be 3-20 characters: letters, numbers, - or _ only."
            ), 400

        if alias.lower() in RESERVED:
            return jsonify(error="That alias is reserved. Try another."), 400

        if Url.query.filter_by(short_code=alias).first():
            return jsonify(error="That alias is already taken. Try another."), 409

        code = alias
    else:
        code = generate_code()

    # --- save ---
    entry = Url(long_url=long_url, short_code=code)
    db.session.add(entry)
    db.session.commit()

    return jsonify(short_url=request.host_url + entry.short_code), 201


@main.route("/<code>")
def go(code):
    entry = Url.query.filter_by(short_code=code).first_or_404()
    entry.clicks += 1
    db.session.commit()
    return redirect(entry.long_url, code=302)