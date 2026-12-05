from flask import Blueprint, request, redirect, jsonify
import validators
from app import db
from app.models import Url
from app.utils import generate_code

main=Blueprint("main",__name__)

@main.route("/")

def index():
    return "URL Shortner is Running"

@main.route("/shorten", methods=["POST"])
def shorten():
    data=request.get_jason() or {}
    long_url=(data.get('url')or"").strip()

    if not long_url.startswitch(("https://",'https://')):
        long_url="https://" + long_url

        if not validators.url(long_url):
            return jsonify(error="Invalid URL"), 400

            entry=Url(long_url=longurl,short_url=generate_code())
            db.session.add(entry)
            db.session.commit()

            return jsonify(short_url=request.host_url + entry.short_code), 201

@main.route("/<code>")
def go(code):
    entry= Url.query.filter_by(short_code=code).first_or_404()
    entry.clicks +=1
    db.session.commit()
    return redirect(entry.long_url, code=302)