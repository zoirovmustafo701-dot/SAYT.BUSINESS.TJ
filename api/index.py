# -*- coding: utf-8 -*-
"""
SAYT BUSINESS TJ — Vercel Serverless + Telegram Webhook
Без pip-зависимостей (только стандартная библиотека Python).
"""
import os
import json
import time
import urllib.request
import urllib.parse
from http.server import BaseHTTPRequestHandler
from datetime import datetime

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
ADMIN_ID = os.environ.get("ADMIN_ID", "6141071010").strip()

TG_API = f"https://api.telegram.org/bot{BOT_TOKEN}/"
SITE_URL = "https://zoirovmustafo701-dot.github.io/SAYT.BUSINESS.TJ"

_last_ip = {}


def tg_call(method, payload=None):
    if not BOT_TOKEN:
        return None
    url = TG_API + method
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        url,
        data=data,
        headers=headers,
        method="POST" if data else "GET"
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print("TG error:", method, e, flush=True)
        return None


def send_order_to_admin(order):
    oid = order["id"]
    keyboard = {
        "inline_keyboard": [
            [
                {"text": "✅ Взять в работу", "callback_data": f"take:{oid}"},
                {"text": "📞 Контакт", "callback_data": f"contact:{oid}"},
            ]
        ]
    }
    text = (
        f"🚀 Новая заявка с сайта SAYT BUSINESS TJ!\n"
        f"🌐 {SITE_URL}\n\n"
        f"🆔 {oid}\n"
        f"🕒 {order['time']}\n"
        f"👤 Имя: {order['name']}\n"
        f"📞 Контакт: {order['contact']}\n"
        f"💼 Услуга: {order['service']}\n"
        f"💬 Сообщение:\n{order['message']}"
    )
    return tg_call("sendMessage", {
        "chat_id": ADMIN_ID,
        "text": text[:4000],
        "reply_markup": keyboard,
    })


class handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _text(self, text, status=200):
        body = text.encode("utf-8")
        self.send_response(status)
        self._cors()
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path

        if path in ("/", "/api", "/api/health"):
            return self._text("SAYT BUSINESS TJ Order Bot is Alive!")

        if path == "/api/setwebhook":
            host = (
                os.environ.get("VERCEL_PROJECT_PRODUCTION_URL")
                or os.environ.get("VERCEL_URL")
                or ""
            ).strip()
            if not host:
                return self._json({"ok": False, "error": "VERCEL_URL not found"}, 400)
            if not host.startswith("http"):
                host = "https://" + host
            webhook_url = f"{host}/api/webhook"
            res = tg_call("setWebhook", {"url": webhook_url, "drop_pending_updates": True})
            return self._json({"ok": True, "webhook": webhook_url, "telegram": res})

        return self._json({"ok": False, "error": "Not found"}, 404)

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode("utf-8", errors="ignore")

        try:
            body = json.loads(raw) if raw else {}
        except Exception:
            return self._json({"ok": False, "error": "Invalid JSON"}, 400)

        if path == "/api/order":
            return self._handle_order(body)

        if path == "/api/webhook":
            return self._handle_webhook(body)

        return self._json({"ok": False, "error": "Not found"}, 404)

    def _handle_order(self, body):
        if (body.get("company") or "").strip():
            return self._json({"ok": True, "message": "Спасибо!"})

        name = str(body.get("name", "")).strip()
        contact = str(body.get("contact", "")).strip()
        service = str(body.get("service", "Не указано")).strip() or "Не указано"
        message = str(body.get("message", "")).strip()

        if not name or not contact or not message:
            return self._json({"ok": False, "error": "Заполни имя, контакт и сообщение."}, 400)

        if len(name) > 100 or len(contact) > 150 or len(message) > 2500:
            return self._json({"ok": False, "error": "Слишком длинный текст."}, 400)

        ip = (self.headers.get("X-Forwarded-For") or "unknown").split(",")[0].strip()
        now = time.time()
        if now - _last_ip.get(ip, 0) < 5:
            return self._json({"ok": False, "error": "Подожди пару секунд."}, 429)
        _last_ip[ip] = now

        oid = "ORD-" + datetime.now().strftime("%H%M%S")
        order = {
            "id": oid,
            "time": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
            "name": name,
            "contact": contact,
            "service": service,
            "message": message,
        }

        res = send_order_to_admin(order)
        if not res or not res.get("ok"):
            return self._json(
                {"ok": False, "error": "Не удалось отправить в Telegram. Проверь BOT_TOKEN и ADMIN_ID."},
                500
            )

        return self._json({"ok": True, "order_id": oid, "message": "Заявка отправлена!"})

    def _handle_webhook(self, update):
        if "message" in update:
            msg = update["message"]
            chat_id = msg["chat"]["id"]
            text = (msg.get("text") or "").strip().lower()
            if text in ("/start", "start"):
                tg_call("sendMessage", {
                    "chat_id": chat_id,
                    "text": (
                        "🤖 Бот заявок SAYT BUSINESS TJ на связи.\n"
                        f"🌐 Сайт: {SITE_URL}\n\n"
                        "Все заявки с сайта приходят сюда."
                    ),
                })
            elif text == "/id":
                tg_call("sendMessage", {"chat_id": chat_id, "text": f"🆔 Твой ID: {chat_id}"})
            return self._json({"ok": True})

        if "callback_query" in update:
            cb = update["callback_query"]
            cb_id = cb["id"]
            user_id = cb["from"]["id"]
            data = cb.get("data", "")
            tg_call("answerCallbackQuery", {"callback_query_id": cb_id})

            if str(user_id) != str(ADMIN_ID):
                return self._json({"ok": True})

            msg = cb.get("message") or {}
            chat_id = msg.get("chat", {}).get("id", ADMIN_ID)
            message_id = msg.get("message_id")
            old_text = msg.get("text") or msg.get("caption") or ""

            if data.startswith("take:"):
                if "✅ В работе" not in old_text:
                    new_text = old_text + "\n\n✅ В работе"
                    tg_call("editMessageText", {
                        "chat_id": chat_id,
                        "message_id": message_id,
                        "text": new_text[:4000],
                    })
            elif data.startswith("contact:"):
                tg_call("sendMessage", {
                    "chat_id": ADMIN_ID,
                    "text": "📞 Заявка:\n" + old_text[:3500],
                })

            return self._json({"ok": True})

        return self._json({"ok": True})
