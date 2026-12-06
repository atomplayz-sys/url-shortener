import re
from urllib.parse import urlparse
from flask import Blueprint, request, redirect, jsonify, render_template, current_app
import validators
from app import db
from app.models import Url
from app.utils import generate_code

main = Blueprint("main", __name__)

ALIAS_PATTERN = re.compile(r"^[A-Za-z0-9_-]{3,20}$")
RESERVED = {"shorten", "static", "admin", "api", "login", "signup", "dashboard"}


def base_url():
    configured = current_app.config.get("BASE_URL")
    return (configured or request.host_url).rstrip("/")


def points_to_self(long_url):
    target_host = urlparse(long_url).hostname or ""
    own_hosts = {urlparse(request.host_url).hostname,
                 urlparse(base_url()).hostname}
    return target_host in own_hosts


@main.route("/")
def index():
    return render_template("index.html")


@main.route("/health")
def health():
    return "ok", 200


@main.route("/shorten", methods=["POST"])
def shorten():
    data = request.get_json() or {}
    long_url = (data.get("url") or "").strip()
    alias = (data.get("alias") or "").strip()

    if not long_url.startswith(("http://", "https://")):
        long_url = "https://" + long_url

    if not validators.url(long_url):
        return jsonify(error="Invalid URL"), 400

    if points_to_self(long_url):
        return jsonify(error="You can't shorten a link to this site."), 400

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

    entry = Url(long_url=long_url, short_code=code)
    db.session.add(entry)
    db.session.commit()

    return jsonify(short_url=base_url() + "/" + entry.short_code), 201


@main.route("/<code>")
def go(code):
    entry = Url.query.filter_by(short_code=code).first_or_404()
    entry.clicks += 1
    db.session.commit()
    return redirect(entry.long_url, code=302)