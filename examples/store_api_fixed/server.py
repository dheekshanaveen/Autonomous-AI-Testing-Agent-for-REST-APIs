"""Small local order service with SQLite persistence and a browser interface."""
from contextlib import closing
import argparse
import json
from pathlib import Path
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer

USERS = {'mia': ('demo-mia', 'customer-1'), 'leo': ('demo-leo', 'customer-2')}
SESSIONS = {}


def initialize():
    with closing(sqlite3.connect('store.sqlite')) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS purchases (id TEXT PRIMARY KEY, owner_id TEXT, item TEXT, total INTEGER)')


def create_purchase(user, body):
    if set(body) - {'item', 'total'} or not isinstance(body.get('item'), str) or not body['item'].strip() or type(body.get('total')) is not int or body['total'] <= 0:
        return 422, {'error': 'item and positive integer total required'}
    obj = {'id': secrets.token_hex(8), 'owner_id': user, 'item': body['item'], 'total': body['total']}
    with closing(sqlite3.connect('store.sqlite')) as db, db:
        db.execute('INSERT INTO purchases VALUES (?, ?, ?, ?)', tuple(obj.values()))
    return 201, obj


def read_purchase(user, purchase_id):
    with closing(sqlite3.connect('store.sqlite')) as db, db:
        row = db.execute('SELECT id, owner_id, item, total FROM purchases WHERE id = ?', (purchase_id,)).fetchone()
    if row is None:
        return 404, {'error': 'Not found'}
    obj = dict(zip(('id', 'owner_id', 'item', 'total'), row))
    if obj["owner_id"] != user:
        return 403, {"error": "Forbidden"}
    return 200, obj


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_json(self, status, body):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(Path('index.html').read_bytes())
        elif self.path == '/catalog':
            self.send_json(200, {'item': 'Keyboard', 'price_cents': 12000})
        elif self.path == '/health':
            self.send_json(200, {'status': 'ok'})
        elif self.path == '/openapi.json':
            self.send_json(200, json.loads(Path('openapi.json').read_text()))
        elif self.path.startswith('/purchases/'):
            user = SESSIONS.get(self.headers.get('Authorization', '').removeprefix('Bearer '))
            if not user:
                self.send_json(401, {'error': 'Sign in'})
                return
            self.send_json(*read_purchase(user, self.path.split('/')[-1]))
        else:
            self.send_json(404, {'error': 'Not found'})

    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length > 65536:
                self.send_json(413, {'error': 'Request too large'})
                return
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError('Object required')
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {'error': 'Invalid JSON object'})
            return
        if self.path == '/sessions':
            account = USERS.get(body.get('username'))
            if not account or account[0] != body.get('password'):
                self.send_json(401, {'error': 'Invalid credentials'})
                return
            token = secrets.token_hex(24)
            SESSIONS[token] = account[1]
            self.send_json(200, {'access_token': token, 'user_id': account[1]})
        elif self.path == '/purchases':
            user = SESSIONS.get(self.headers.get('Authorization', '').removeprefix('Bearer '))
            if not user:
                self.send_json(401, {'error': 'Sign in'})
                return
            self.send_json(*create_purchase(user, body))
        else:
            self.send_json(404, {'error': 'Not found'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8080)
    args = parser.parse_args()
    initialize()
    print(f'Order app: http://127.0.0.1:{args.port}', flush=True)
    HTTPServer(('127.0.0.1', args.port), Handler).serve_forever()
