# -*- coding: utf-8 -*-
"""
SAYT.BUSINESS.TJ ORDER BOT
Принимает заявки с сайта (POST /api/order) и отправляет их админу в Telegram.
Плюс авто-пинг для Render.
Зависимости: pip install python-telegram-bot aiohttp
"""

import os
import json
import time
import secrets
from datetime import datetime
from pathlib import Path
from aiohttp import web
import aiohttp
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# 🛡️ Токен из переменных окружения Render (или впиши строкой для локального теста)
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("❌ ОШИБКА: BOT_TOKEN не найден! Добавь переменную окружения BOT_TOKEN в Render.")

# ✅ Твой Telegram ID (администратор, кому приходят заявки)
ADMIN_ID = int(os.environ.get("ADMIN_ID", "6141071010"))

DB_FILE = Path("orders.json")
RATE_LIMIT_SECONDS = 8  # защита от спама: 1 заявка с одного IP за 8 сек
_last_order_by_ip = {}


def load_orders() -> dict:
    if DB_FILE.exists():
        try:
            data = json.loads(DB_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "orders" in data:
                return data
        except Exception:
            pass
    data = {"orders": {}, "next_id": 1}
    save_orders(data)
    return data


def save_orders(data: dict) -> None:
    DB_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def new_order_id(data: dict) -> str:
    oid = data.get("next_id", 1)
    data["next_id"] = oid + 1
    return f"ORD-{oid:04d}"


# ───────────────────────── TELEGRAM ─────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🤖 Бот заявок SAYT.BUSINESS.TJ на связи.\n"
        "Все сообщения с сайта будут приходить сюда.\n\n"
        "Команды:\n"
        "/orders — последние 10 заявок\n"
        "/id — показать твой Telegram ID"
    )


async def cmd_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"🆔 Твой ID: {update.effective_user.id}")


async def cmd_orders(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Доступ только для администратора.")
        return
    data = load_orders()
    orders = list(data["orders"].values())[-10:]
    if not orders:
        await update.message.reply_text("Заявок пока нет.")
        return
    lines = []
    for o in reversed(orders):
        lines.append(
            f"#{o['id']} · {o['time']}\n"
            f"👤 {o['name']} · {o['contact']}\n"
            f"💼 {o['service']}\n"
            f"💬 {o['message'][:120]}"
        )
    text = "📋 Последние заявки:\n\n" + "\n\n".join(lines)
    if len(text) > 4000:
        text = text[:3990] + "…"
    await update.message.reply_text(text)


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if query.from_user.id != ADMIN_ID:
        await query.answer("⛔ Доступ запрещён", show_alert=True)
        return

    try:
        action, order_id = query.data.split(":", 1)
    except ValueError:
        return

    data = load_orders()
    order = data["orders"].get(order_id)
    if not order:
        await query.answer("Заявка не найдена", show_alert=True)
        return

    if action == "take":
        order["status"] = "in_progress"
        save_orders(data)
        old = query.message.caption or query.message.text or ""
        if "✅ В работе" not in old:
            if query.message.caption is not None:
                await query.edit_message_caption(caption=old + "\n\n✅ В работе")
            else:
                await query.edit_message_text(text=old + "\n\n✅ В работе")
    elif action == "contact":
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=(
                f"📞 Контакт по заявке {order_id}:\n\n"
                f"👤 {order['name']}\n"
                f"🔗 {order['contact']}\n"
                f"💼 {order['service']}\n"
                f"💬 {order['message']}"
            ),
        )


async def unknown_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Это бот заявок. Напиши /orders, чтобы посмотреть последние заявки, или /id."
    )


# ───────────────────────── HTTP API ─────────────────────────

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, GET, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
}


async def healthcheck(request: web.Request) -> web.Response:
    return web.Response(text="SAYT.BUSINESS.TJ Order Bot is Alive!", status=200)


async def api_order(request: web.Request) -> web.Response:
    if request.method == "OPTIONS":
        return web.Response(status=204, headers=CORS_HEADERS)

    try:
        body = await request.json()
    except Exception:
        return web.json_response({"ok": False, "error": "Invalid JSON"}, headers=CORS_HEADERS, status=400)

    # honeypot-поле: если заполнено — это бот-спам
    if (body.get("company") or "").strip():
        return web.json_response({"ok": True, "message": "Спасибо!"}, headers=CORS_HEADERS)

    name = str(body.get("name", "")).strip()
    contact = str(body.get("contact", "")).strip()
    service = str(body.get("service", "Не указано")).strip() or "Не указано"
    message = str(body.get("message", "")).strip()

    if not name or not contact or not message:
        return web.json_response(
            {"ok": False, "error": "Заполни имя, контакт и сообщение."},
            headers=CORS_HEADERS,
            status=400,
        )

    if len(name) > 100 or len(contact) > 150 or len(message) > 2500:
        return web.json_response(
            {"ok": False, "error": "Слишком длинный текст."},
            headers=CORS_HEADERS,
            status=400,
        )

    # простое ограничение частоты по IP
    ip = request.headers.get("X-Forwarded-For", request.remote or "unknown").split(",")[0].strip()
    now = time.time()
    last = _last_order_by_ip.get(ip, 0)
    if now - last < RATE_LIMIT_SECONDS:
        return web.json_response(
            {"ok": False, "error": "Подожди пару секунд перед следующей заявкой."},
            headers=CORS_HEADERS,
            status=429,
        )
    _last_order_by_ip[ip] = now

    data = load_orders()
    oid = new_order_id(data)
    order = {
        "id": oid,
        "time": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
        "name": name,
        "contact": contact,
        "service": service,
        "message": message,
        "ip": ip,
        "status": "new",
    }
    data["orders"][oid] = order
    save_orders(data)

    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("✅ Взять в работу", callback_data=f"take:{oid}"),
                InlineKeyboardButton("📞 Показать контакт", callback_data=f"contact:{oid}"),
            ]
        ]
    )

    admin_text = (
        f"🚀 Новая заявка с сайта SAYT.BUSINESS.TJ!\n\n"
        f"🆔 {oid}\n"
        f"🕒 {order['time']}\n"
        f"👤 Имя: {name}\n"
        f"📞 Контакт: {contact}\n"
        f"💼 Услуга: {service}\n"
        f"💬 Сообщение:\n{message}"
    )

    try:
        app_tg: ApplicationBuilder = request.app["tg_app"]
        await app_tg.bot.send_message(
            chat_id=ADMIN_ID,
            text=admin_text[:4000],
            reply_markup=keyboard,
        )
    except Exception as e:
        print(f"[order] ошибка отправки в TG: {e}")

    return web.json_response(
        {"ok": True, "order_id": oid, "message": "Заявка отправлена!"},
        headers=CORS_HEADERS,
    )


# ───────────────────────── AUTO-PING ─────────────────────────

async def self_ping():
    url = os.environ.get("RENDER_EXTERNAL_URL")
    if not url:
        print("⚠️ RENDER_EXTERNAL_URL не найден. Авто-пинг отключён (локальный запуск).")
        return
    print(f"🔄 Авто-пинг активирован для: {url}")
    while True:
        await asyncio.sleep(180)
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=15) as response:
                    print(f"🔄 Самопроверка: HTTP {response.status}")
        except Exception as e:
            print(f"❌ Ошибка самопроверки: {e}")


# ───────────────────────── MAIN ─────────────────────────

async def main() -> None:
    load_orders()
    asyncio.create_task(self_ping())

    tg_app = ApplicationBuilder().token(BOT_TOKEN).build()
    tg_app.add_handler(CommandHandler("start", cmd_start))
    tg_app.add_handler(CommandHandler("id", cmd_id))
    tg_app.add_handler(CommandHandler("orders", cmd_orders))
    tg_app.add_handler(CallbackQueryHandler(on_callback))
    tg_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_text))

    await tg_app.bot.delete_webhook(drop_pending_updates=True)
    await tg_app.initialize()
    await tg_app.start()
    await tg_app.updater.start_polling()
    print("✅ Telegram-бот запущен.")

    web_app = web.Application()
    web_app["tg_app"] = tg_app
    web_app.router.add_get("/", healthcheck)
    web_app.router.add_route("*", "/api/order", api_order)

    runner = web.AppRunner(web_app)
    await runner.setup()
    port = int(os.environ.get("PORT", "8765"))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"✅ HTTP сервер запущен на порту {port}")

    await asyncio.Event().wait()


if __name__ == "__main__":
    import asyncio  # на случай локального запуска
    asyncio.run(main())
