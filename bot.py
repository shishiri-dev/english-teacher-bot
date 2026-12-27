#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""English-teaching Telegram bot: webhook service that idles safely without a token."""
import collections
import hashlib
import json
import logging
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from app import config, handlers
from app.store import Store
from app.telegram import Api

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("bot")

store = Store(config.DATABASE_URL, config.SQLITE_PATH)
api = Api(config.BOT_TOKEN)
STARTED = time.time()

WEBHOOK_SECRET = config.WEBHOOK_SECRET or hashlib.sha256(
    (config.BOT_TOKEN or "no-token").encode()).hexdigest()[:32]
WEBHOOK_PATH = "/webhook/" + config.WEBHOOK_PATH

_seen = collections.OrderedDict()
_seen_lock = threading.Lock()


def already_seen(update_id):
    if update_id is None:
        return False
    with _seen_lock:
        if update_id in _seen:
            return True
        _seen[update_id] = True
        while len(_seen) > 500:
            _seen.popitem(last=False)
        return False


def process(update):
    try:
        handlers.handle_update(update, api, store)
    except Exception as exc:
        log.exception("processing failed: %s", exc)


class Handler(BaseHTTPRequestHandler):
    server_version = "EnglishBot/1.0"

    def _send(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/healthz", "/health"):
            return self._send(200, {
                "status": "ok" if config.BOT_TOKEN else "waiting_for_token",
                "token_configured": bool(config.BOT_TOKEN),
                "webhook_path_set": bool(config.PUBLIC_BASE_URL),
                "bot_username": api.username or None,
                "storage": store.kind,
                "uptime_seconds": int(time.time() - STARTED),
            })
        if path == "/robots.txt":
            return self._send(200, {"ok": True})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        if path != WEBHOOK_PATH:
            return self._send(404, {"error": "not found"})
        if self.headers.get("X-Telegram-Bot-Api-Secret-Token") != WEBHOOK_SECRET:
            log.warning("rejected webhook call with bad secret")
            return self._send(403, {"error": "forbidden"})
        try:
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            update = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            log.warning("bad webhook body: %s", exc)
            return self._send(400, {"error": "bad body"})
        self._send(200, {"ok": True})
        if already_seen(update.get("update_id")):
            log.info("duplicate update %s skipped", update.get("update_id"))
            return
        threading.Thread(target=process, args=(update,), daemon=True).start()

    def log_message(self, fmt, *args):
        log.debug("%s - %s", self.address_string(), fmt % args)


def startup():
    if store.kind == "sqlite":
        log.warning("DATABASE_URL is not set: using SQLite at %s. "
                    "Render's filesystem is ephemeral, so scores will NOT "
                    "survive a restart.", config.SQLITE_PATH)
    else:
        log.info("using Postgres storage")
    try:
        store.ensure_schema()
    except Exception as exc:
        log.error("schema setup failed (will retry on first use): %s", exc)

    if not config.BOT_TOKEN:
        log.warning("WAITING FOR TELEGRAM_BOT_TOKEN: service is up and serving "
                    "HTTP, but no webhook is registered and the bot will not "
                    "answer anyone until the token is set.")
        return
    try:
        me = api.get_me()
        log.info("bot identity: @%s (%s)", api.username, (me or {}).get("id"))
    except Exception as exc:
        log.error("getMe failed: %s", exc)
        return
    if not config.PUBLIC_BASE_URL:
        log.warning("PUBLIC_BASE_URL/RENDER_EXTERNAL_URL not set: webhook not "
                    "registered. Set it to this service's public URL.")
        return
    url = config.PUBLIC_BASE_URL + WEBHOOK_PATH
    try:
        api.set_webhook(url, WEBHOOK_SECRET)
        log.info("webhook registered: %s", url)
    except Exception as exc:
        log.error("setWebhook failed: %s", exc)


def poll_loop():
    offset = 0
    log.info("polling mode")
    api.delete_webhook()
    while True:
        try:
            updates = api.get_updates(offset)
            for u in updates or []:
                offset = u["update_id"] + 1
                process(u)
        except Exception as exc:
            log.warning("poll error: %s", exc)
            time.sleep(3)


def main():
    startup()
    if config.POLLING and config.BOT_TOKEN:
        threading.Thread(target=poll_loop, daemon=True).start()
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    log.info("listening on port %s", port)
    server.serve_forever()


if __name__ == "__main__":
    main()
