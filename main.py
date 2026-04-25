import json
import os
import urllib.parse
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

BASE_DIR = Path(__file__).parent
STORAGE_DIR = BASE_DIR / "storage"
DATA_FILE = STORAGE_DIR / "data.json"
TEMPLATES_DIR = BASE_DIR / "templates"

jinja_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))


def ensure_storage():
    STORAGE_DIR.mkdir(exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text("{}", encoding="utf-8")


def read_data():
    ensure_storage()
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def write_message(username, message):
    ensure_storage()
    data = read_data()
    key = str(datetime.now())
    data[key] = {"username": username, "message": message}
    DATA_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


class Handler(BaseHTTPRequestHandler):
    def send_html(self, filename, status=200):
        filepath = BASE_DIR / filename
        if not filepath.exists():
            self.send_error_page()
            return
        content = filepath.read_bytes()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(content)

    def send_static(self, filepath, content_type):
        if not filepath.exists():
            self.send_error_page()
            return
        content = filepath.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(content)

    def send_error_page(self):
        self.send_html("error.html", 404)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            self.send_html("index.html")
        elif path == "/message.html":
            self.send_html("message.html")
        elif path == "/style.css":
            self.send_static(BASE_DIR / "style.css", "text/css")
        elif path == "/logo.png":
            self.send_static(BASE_DIR / "logo.png", "image/png")
        elif path == "/read":
            data = read_data()
            template = jinja_env.get_template("read.html")
            html = template.render(messages=data)
            encoded = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(encoded)
        else:
            self.send_error_page()

    def do_POST(self):
        if self.path == "/message":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            params = urllib.parse.parse_qs(body.decode("utf-8"))
            username = params.get("username", [""])[0]
            message = params.get("message", [""])[0]
            write_message(username, message)
            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()
        else:
            self.send_error_page()

    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {format % args}")


if __name__ == "__main__":
    ensure_storage()
    server = HTTPServer(("", 3000), Handler)
    print("Server started on http://localhost:3000")
    server.serve_forever()
