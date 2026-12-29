"""Vercel entry point. Use private shared storage only when configured."""
import os
from flask import Flask, send_from_directory

bindings = ('LIFEDROP_SECRET', 'LIFEDROP_ADMIN_PASSWORD', 'BLOB_READ_WRITE_TOKEN')
if all(os.environ.get(key) for key in bindings):
    from shared_app import app
else:
    # No server-side demo login, state, or API is exposed in this mode.
    app = Flask(__name__)

    @app.get('/')
    def home():
        return send_from_directory('demo', 'index.html')

    @app.get('/<any("demo.js","browser.js","worker.js","demo.zip"):asset>')
    def runtime(asset):
        return send_from_directory('demo', asset)
