"""Vercel entry point for the shared LifeDrop demo."""
import hashlib
import hmac
import os

from flask import Flask, jsonify, render_template

token = os.getenv("BLOB_READ_WRITE_TOKEN")
password = os.getenv("LIFEDROP_ADMIN_PASSWORD", "")
if token and len(password) >= 16:
    # A dedicated private store provides stable key material across functions.
    if not os.getenv("LIFEDROP_SECRET"):
        os.environ["LIFEDROP_SECRET"] = hmac.new(
            token.encode(), b"LifeDrop session signing v1", hashlib.sha256
        ).hexdigest()
    from shared_app import app
else:
    # Never present isolated browser data as a shared database.
    app = Flask(__name__)

    @app.get("/")
    def setup():
        return render_template("setup.html")

    @app.route("/api/<path:endpoint>", methods=["GET", "POST"])
    def unavailable(endpoint):
        return jsonify(error="Shared database setup is incomplete."), 503
