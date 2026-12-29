"""Vercel entrypoint for a small academic demo with fictional data only."""
import os
import re
import secrets
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from flask import Response, g, jsonify, request, session
from lifedrop import create_app

if len(os.environ['LIFEDROP_SECRET']) < 32 or len(os.environ['LIFEDROP_ADMIN_PASSWORD']) < 16:
    raise RuntimeError('Set private session and administrator secrets in Vercel.')
token = os.environ['BLOB_READ_WRITE_TOKEN']
store = token.split('_')[3]
if not re.fullmatch('[a-zA-Z0-9-]+', store):
    raise RuntimeError('Invalid Blob store ID')
auth = {'Authorization': 'Bearer ' + token}
name = 'lifedrop-demo-v1.sqlite'
read_url = f'https://{store.lower()}.private.blob.vercel-storage.com/{name}?cache=0'
write_url = f'https://vercel.com/api/blob/?pathname={name}'

# No persistent files in the function. Seed once per cold start, then
# use an independent in-memory SQLite connection for each API request.
with TemporaryDirectory() as folder:
    path = Path(folder) / 'seed.db'
    app = create_app(path)
    seed = path.read_bytes()
    with sqlite3.connect(path) as db:
        admin_hash = db.execute("SELECT password_hash FROM users WHERE username='admin'").fetchone()[0]
    db.close()
app.config.update(SESSION_COOKIE_SECURE=True)

def load_snapshot():
    try:
        with urlopen(Request(read_url, headers=auth), timeout=10) as response:
            etag = response.headers.get('ETag')
            if not etag:
                raise ValueError('Missing ETag')
            return response.read(), etag
    except HTTPError as error:
        if error.code != 404:
            raise
        return seed, None

def save_snapshot(body, etag):
    # Conditional PUT as in @vercel/blob 3.0.1. Concurrent writers must
    # refresh instead of silently replacing another user's changes.
    headers = {**auth, 'x-api-version': '13', 'x-vercel-blob-access': 'private',
               'x-vercel-blob-store-id': store,
               'x-api-blob-request-id': f'{store}:{secrets.token_hex(16)}',
               'x-api-blob-request-attempt': '0',
               'x-add-random-suffix': '0', 'x-content-type': 'application/octet-stream',
               'x-allow-overwrite': '0' if etag is None else '1'}
    if etag is not None:
        headers['x-if-match'] = etag
    req = Request(write_url, data=body, headers=headers, method='PUT')
    with urlopen(req, timeout=10) as response:
        response.read()

@app.before_request
def open_snapshot():
    if not request.path.startswith('/api/'):
        return
    try:
        body, g.etag = load_snapshot()
        g.db = sqlite3.connect(':memory:')
        if hasattr(g.db, 'deserialize'):
            g.db.deserialize(body)
        else:
            # Some Python builds omit the SQLite serialization API.
            g.db.close()
            g.workspace = TemporaryDirectory()
            g.file = Path(g.workspace.name) / 'snapshot.db'
            g.file.write_bytes(body)
            g.db = sqlite3.connect(g.file)
        # Older shared snapshots predate transfer undo. Apply the idempotent schema before use.
        if not g.db.execute("SELECT 1 FROM sqlite_master WHERE type='view' AND name='current_transfers'").fetchone():
            g.db.executescript(Path(__file__).with_name('schema.sql').read_text())
        g.db.execute('SELECT revision FROM live_state WHERE id=1').fetchone()
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys=ON')
        # Respect password rotation even when restoring an older snapshot.
        if request.endpoint == "login":
            g.db.execute("UPDATE users SET password_hash=? WHERE username='admin'", (admin_hash,))
    except (URLError, OSError, ValueError, sqlite3.Error):
        return jsonify(error='Demo storage unavailable.'), 503

@app.after_request
def persist(response):
    if (request.method == 'POST' and request.endpoint != 'logout'
            and 200 <= response.status_code < 300):
        try:
            save_snapshot(g.file.read_bytes() if 'file' in g else g.db.serialize(), g.etag)
        except (URLError, OSError, sqlite3.Error) as error:
            if request.endpoint == 'login':
                session.clear()
            conflict = getattr(error, 'code', None) in (409, 412)
            response = jsonify(error='Data changed. Refresh and retry.' if conflict
                               else 'Could not confirm save. Refresh to check.')
            response.status_code = 409 if conflict else 503
    return response

@app.teardown_appcontext
def cleanup(_):
    if 'workspace' in g:
        g.pop('db').close()
        g.workspace.cleanup()

def event():
    # EventSource reconnects for a fresh snapshot without holding a function open.
    revision = app.view_functions['current_revision']().get_json()['revision']
    return Response(f'retry: 5000\ndata: {revision}\n\n', mimetype='text/event-stream')

app.view_functions['events'] = event
