"""Telegram bot and form API for JAC MOTORS ANGREN.

Один процесс: Flask принимает заявки с сайта, а Telegram-бот (в отдельном
потоке со своим asyncio-циклом) раздаёт их менеджерам.

Запуск:
  * локально:   python backend/bot.py
  * на сервере: gunicorn --chdir backend --workers 1 --threads 8 bot:app
    (строго один worker — иначе запустится несколько ботов одновременно)
"""

import asyncio
import csv
import hmac
import html
import json
import logging
import os
import threading
import time
import uuid
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen
from zoneinfo import ZoneInfo

from flask import Flask, jsonify, request
from flask_cors import CORS
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.error import InvalidToken
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _int_env(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip().strip("'\"")
if BOT_TOKEN.startswith("TELEGRAM_BOT_TOKEN="):
    # Частая ошибка: в поле значения вставили строку целиком «KEY=value».
    BOT_TOKEN = BOT_TOKEN.split("=", 1)[1].strip().strip("'\"")
MANAGERS_FILE = Path(os.environ.get("MANAGERS_FILE", "managers.json"))
# Необязательно: опубликованная CSV-таблица с ID менеджеров (первый столбец).
MANAGERS_SHEET_URL = os.environ.get("MANAGERS_SHEET_URL", "").strip()
# Код приглашения: менеджер подключается командой /start <код>.
# Если код не задан, самостоятельная регистрация выключена.
MANAGER_INVITE_CODE = os.environ.get("MANAGER_INVITE_CODE", "").strip()
# Куда отправлять заявки, которые никто не принял (группа или личный чат).
# Если не задано — заявка с контактами уходит всем менеджерам.
ADMIN_CHAT_ID = os.environ.get("ADMIN_CHAT_ID", "").strip()
# Сколько прокси стоит перед приложением (каждый дописывает IP в X-Forwarded-For).
TRUSTED_PROXY_COUNT = max(_int_env("TRUSTED_PROXY_COUNT", 1), 0)
TIMEZONE = ZoneInfo(os.environ.get("TIMEZONE", "Asia/Tashkent"))

AUTO_REJECT_SECONDS = 60
RATE_LIMIT_MAX = 3
RATE_LIMIT_SECONDS = 20 * 60
RATE_LIMIT_MAX_KEYS = 10_000
MAX_FIELD_LENGTHS = {"name": 100, "phone": 40, "model": 120, "comment": 1000}
CALL_US = "Позвоните нам: 71 200 77 11"

app = Flask(__name__)
CORS(app, origins=[
    "https://jac-motors.uz",
    "https://www.jac-motors.uz",
    # http оставлен на время, пока на GitHub Pages не включён Enforce HTTPS
    # (сайт сам уводит на https через js/https.js, но заявки не должны теряться).
    "http://jac-motors.uz",
    "http://www.jac-motors.uz",
    "https://neugadaypj-pixel.github.io",
])

manager_ids = []
pending = {}
rate_limits = {}
state_lock = threading.Lock()
manager_lock = threading.Lock()
bot_application = None
bot_loop = None
_bot_thread = None


# --------------------------------------------------------------------------
# Менеджеры
# --------------------------------------------------------------------------

def save_managers():
    MANAGERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with manager_lock:
        data = json.dumps({"manager_ids": manager_ids})
    MANAGERS_FILE.write_text(data, encoding="utf-8")


def load_managers():
    """Собирает ID менеджеров из MANAGER_IDS, файла и (если задана) таблицы."""
    ids = []
    configured_ids = os.environ.get("MANAGER_IDS", "")
    ids += [int(v.strip()) for v in configured_ids.split(",") if v.strip().isdigit()]

    try:
        data = json.loads(MANAGERS_FILE.read_text(encoding="utf-8"))
        ids += [int(value) for value in data.get("manager_ids", [])]
    except FileNotFoundError:
        pass
    except (OSError, ValueError, TypeError):
        logger.exception("Could not read %s", MANAGERS_FILE)

    if not ids and MANAGERS_SHEET_URL:
        try:
            with urlopen(MANAGERS_SHEET_URL, timeout=8) as response:
                rows = csv.reader(response.read().decode("utf-8-sig").splitlines())
                next(rows, None)
                ids += [int(row[0].strip()) for row in rows if row and row[0].strip().isdigit()]
        except Exception:
            logger.exception("Could not load manager IDs from the sheet")

    with manager_lock:
        manager_ids[:] = list(dict.fromkeys(ids))


def current_managers():
    with manager_lock:
        return list(manager_ids)


def is_manager(user_id):
    with manager_lock:
        return user_id in manager_ids


# --------------------------------------------------------------------------
# Сообщения
# --------------------------------------------------------------------------

def escaped(value):
    return html.escape(str(value or "—"), quote=False)


def lead_contacts(lead):
    return (
        f"👤 <b>Имя:</b> {escaped(lead['name'])}\n"
        f"📞 <b>Телефон:</b> <code>{escaped(lead['phone'])}</code>\n"
        f"🚗 <b>Модель:</b> {escaped(lead['model'])}\n"
        f"💬 <b>Комментарий:</b> {escaped(lead['comment'])}\n"
        f"⏰ <b>Время:</b> {escaped(lead['time'])}\n"
    )


def lead_message(lead, accepted=False):
    if accepted:
        return (
            "✅ <b>ЗАЯВКА ПРИНЯТА</b>\n\n"
            + lead_contacts(lead)
            + "\n<i>Свяжитесь с клиентом.</i>"
        )
    return (
        "🚘 <b>НОВАЯ ЗАЯВКА JAC MOTORS ANGREN</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"🚗 <b>Модель:</b> {escaped(lead['model'])}\n"
        f"⏰ <b>Время:</b> {escaped(lead['time'])}\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "Нажмите «Принять», чтобы увидеть контакты клиента.\n"
        "Если не ответить за минуту, заявка перейдёт следующему менеджеру."
    )


def unclaimed_message(lead):
    return (
        "⚠️ <b>ЗАЯВКУ НИКТО НЕ ПРИНЯЛ</b>\n"
        "Клиент уже видел «Заявка отправлена» и ждёт звонка.\n\n"
        + lead_contacts(lead)
    )


def lead_keyboard(lead_id):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Принять заявку", callback_data=f"accept:{lead_id}"),
        InlineKeyboardButton("↪️ Передать дальше", callback_data=f"reject:{lead_id}"),
    ]])


# --------------------------------------------------------------------------
# Маршрутизация заявок (всё ниже выполняется в цикле бота)
# --------------------------------------------------------------------------

async def send_to_next(lead_id, bot):
    """Отправляет заявку следующему менеджеру. False — менеджеры закончились."""
    lead = pending.get(lead_id)
    if not lead or lead["status"] != "pending":
        return False

    rejected = set(lead["rejected_by"])
    available = [m for m in current_managers() if m not in rejected]
    for manager_id in available:
        try:
            message = await bot.send_message(
                chat_id=manager_id,
                text=lead_message(lead),
                reply_markup=lead_keyboard(lead_id),
                parse_mode="HTML",
            )
        except Exception:
            logger.exception("Failed to deliver lead %s to a manager", lead_id)
            lead["rejected_by"].append(manager_id)
            continue

        lead["current_manager"] = manager_id
        lead["message_id"] = message.message_id
        lead["timer"] = asyncio.create_task(expire_lead(lead_id, bot))
        return True
    return False


async def escalate_unclaimed(lead_id, bot):
    """Заявку не принял никто: отдаём контакты админу или всем менеджерам."""
    lead = pending.pop(lead_id, None)
    if not lead:
        return False
    lead["status"] = "unclaimed"

    recipients = [ADMIN_CHAT_ID] if ADMIN_CHAT_ID else current_managers()
    delivered = False
    for chat_id in recipients:
        try:
            await bot.send_message(chat_id=chat_id, text=unclaimed_message(lead), parse_mode="HTML")
            delivered = True
        except Exception:
            logger.exception("Failed to escalate lead %s", lead_id)
    if not delivered:
        logger.error("Lead %s was lost: nobody could receive it", lead_id)
    return delivered


async def route_or_escalate(lead_id, bot):
    if not await send_to_next(lead_id, bot):
        await escalate_unclaimed(lead_id, bot)


async def expire_lead(lead_id, bot):
    await asyncio.sleep(AUTO_REJECT_SECONDS)
    lead = pending.get(lead_id)
    if not lead or lead["status"] != "pending":
        return

    manager_id = lead.get("current_manager")
    if manager_id is not None:
        lead["rejected_by"].append(manager_id)
        lead["current_manager"] = None
        try:
            await bot.edit_message_text(
                chat_id=manager_id,
                message_id=lead["message_id"],
                text=lead_message(lead) + "\n\n⌛ Время ответа истекло. Заявка передана дальше.",
                parse_mode="HTML",
            )
        except Exception:
            logger.info("Could not update expired lead message %s", lead_id, exc_info=True)

    await route_or_escalate(lead_id, bot)


# --------------------------------------------------------------------------
# Команды бота
# --------------------------------------------------------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type != "private":
        await update.message.reply_text("Для подключения к заявкам откройте со мной личный чат.")
        return

    user_id = update.effective_user.id
    if not is_manager(user_id):
        code = context.args[0] if context.args else ""
        if not MANAGER_INVITE_CODE or not hmac.compare_digest(code, MANAGER_INVITE_CODE):
            logger.info("Rejected manager registration from %s", user_id)
            await update.message.reply_text(
                "Это служебный бот JAC MOTORS ANGREN.\n"
                "Чтобы оставить заявку, воспользуйтесь сайтом jac-motors.uz или позвоните: 71 200 77 11."
            )
            return
        with manager_lock:
            if user_id not in manager_ids:
                manager_ids.append(user_id)
        try:
            save_managers()
        except OSError:
            with manager_lock:
                if user_id in manager_ids:
                    manager_ids.remove(user_id)
            logger.exception("Could not save newly registered manager %s", user_id)
            await update.message.reply_text("Не удалось подключить вас к заявкам. Попробуйте позже.")
            return
        logger.info("Registered manager %s", user_id)

    await update.message.reply_text(
        "👋 <b>JAC MOTORS ANGREN</b>\n\n"
        "Вы подключены к заявкам как менеджер.\n"
        "Уведомления будут приходить сюда. Нажмите «Принять», чтобы увидеть имя и телефон клиента.\n"
        "Данные заявок предназначены только для связи с клиентом.",
        parse_mode="HTML",
    )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    action, _, lead_id = (query.data or "").partition(":")
    lead = pending.get(lead_id)
    if action not in {"accept", "reject"} or not lead or lead["status"] != "pending":
        await query.answer("Заявка уже неактуальна.")
        return
    if query.from_user.id != lead.get("current_manager") or not is_manager(query.from_user.id):
        await query.answer("Эта заявка назначена другому менеджеру.")
        return

    timer = lead.get("timer")
    if timer:
        timer.cancel()

    if action == "accept":
        lead["status"] = "accepted"
        pending.pop(lead_id, None)
        await query.answer("Заявка принята.")
        await query.edit_message_text(lead_message(lead, accepted=True), parse_mode="HTML")
        return

    lead["rejected_by"].append(query.from_user.id)
    lead["current_manager"] = None
    await query.answer("Передаём заявку.")
    await query.edit_message_text("↪️ Вы передали заявку следующему менеджеру.")
    await route_or_escalate(lead_id, context.bot)


async def managers_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_manager(update.effective_user.id):
        await update.message.reply_text("Команда доступна только менеджерам.")
        return
    await update.message.reply_text(f"В списке менеджеров: {len(current_managers())}.")


async def remove_manager(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    with manager_lock:
        was_manager = user_id in manager_ids
        if was_manager:
            manager_ids.remove(user_id)
    if not was_manager:
        await update.message.reply_text("Вы не подключены к заявкам.")
        return
    try:
        save_managers()
    except OSError:
        with manager_lock:
            manager_ids.append(user_id)
        logger.exception("Could not save manager removal for %s", user_id)
        await update.message.reply_text("Не удалось отключить уведомления. Попробуйте позже.")
        return
    await update.message.reply_text("Вы отключены от заявок.")


async def create_lead(payload, bot):
    lead_id = uuid.uuid4().hex[:16]
    lead = {
        **payload,
        "id": lead_id,
        "time": datetime.now(TIMEZONE).strftime("%d.%m.%Y %H:%M"),
        "status": "pending",
        "rejected_by": [],
        "current_manager": None,
        "message_id": None,
        "timer": None,
    }
    pending[lead_id] = lead
    if await send_to_next(lead_id, bot):
        return True
    # Ни одному менеджеру не удалось отправить — пробуем запасной канал.
    return await escalate_unclaimed(lead_id, bot)


# --------------------------------------------------------------------------
# HTTP API
# --------------------------------------------------------------------------

def client_ip():
    """Реальный IP клиента.

    Прокси хостинга дописывает IP клиента в конец X-Forwarded-For, а всё,
    что левее, клиент может подставить сам. Поэтому берём адрес, который
    добавил ближайший доверенный прокси (N-й с конца).
    """
    forwarded = [p.strip() for p in request.headers.get("X-Forwarded-For", "").split(",") if p.strip()]
    if TRUSTED_PROXY_COUNT and len(forwarded) >= TRUSTED_PROXY_COUNT:
        return forwarded[-TRUSTED_PROXY_COUNT]
    return request.remote_addr or "unknown"


def rate_limited(ip):
    """Вызывать под state_lock."""
    now = time.time()
    if len(rate_limits) > RATE_LIMIT_MAX_KEYS:
        for key in [k for k, v in rate_limits.items() if not v or now - v[-1] >= RATE_LIMIT_SECONDS]:
            del rate_limits[key]
    attempts = [stamp for stamp in rate_limits.get(ip, []) if now - stamp < RATE_LIMIT_SECONDS]
    if len(attempts) >= RATE_LIMIT_MAX:
        rate_limits[ip] = attempts
        return True
    attempts.append(now)
    rate_limits[ip] = attempts
    return False


@app.post("/api/submit")
def submit_lead():
    data = request.get_json(silent=True) if request.is_json else None
    if not isinstance(data, dict):
        return jsonify({"ok": False, "error": "Некорректный формат заявки."}), 400

    payload = {}
    for field in ("name", "phone", "model", "comment"):
        value = data.get(field, "")
        if not isinstance(value, str):
            return jsonify({"ok": False, "error": "Проверьте заполненные поля."}), 400
        value = value.strip()
        if len(value) > MAX_FIELD_LENGTHS[field]:
            return jsonify({"ok": False, "error": "Некоторые поля слишком длинные."}), 400
        payload[field] = value
    if not payload["name"] or not payload["phone"]:
        return jsonify({"ok": False, "error": "Укажите имя и номер телефона."}), 400

    if bot_loop is None or bot_application is None:
        logger.error("Lead rejected because the Telegram bot is not ready")
        return jsonify({"ok": False, "error": f"Сервис временно недоступен. {CALL_US}"}), 503
    if not current_managers() and not ADMIN_CHAT_ID:
        logger.error("Lead rejected because no managers are configured")
        return jsonify({"ok": False, "error": f"Приём заявок временно недоступен. {CALL_US}"}), 503

    with state_lock:
        if rate_limited(client_ip()):
            return jsonify({"ok": False, "error": "Слишком много заявок. Попробуйте позже."}), 429

    future = asyncio.run_coroutine_threadsafe(create_lead(payload, bot_application.bot), bot_loop)
    try:
        delivered = future.result(timeout=20)
    except Exception:
        logger.exception("Could not route a new customer lead")
        return jsonify({"ok": False, "error": f"Не удалось отправить заявку. {CALL_US}"}), 503
    if not delivered:
        logger.error("Nobody could receive a new lead")
        return jsonify({"ok": False, "error": f"Не удалось отправить заявку. {CALL_US}"}), 503
    return jsonify({"ok": True, "message": "Заявка отправлена менеджеру."})


@app.get("/health")
def health():
    return jsonify({
        "ok": True,
        "bot_ready": bot_application is not None and bot_loop is not None,
        "managers": len(current_managers()),
        "pending": len(pending),
    })


# --------------------------------------------------------------------------
# Запуск бота
# --------------------------------------------------------------------------

async def run_bot():
    global bot_application, bot_loop
    load_managers()
    if not current_managers():
        logger.warning("No managers are configured; leads go to ADMIN_CHAT_ID or are rejected.")
    if not MANAGER_INVITE_CODE:
        logger.warning("MANAGER_INVITE_CODE is not set; manager self-registration is disabled.")

    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("managers", managers_command))
    application.add_handler(CommandHandler("remove", remove_manager))
    application.add_handler(CallbackQueryHandler(handle_callback))

    await application.initialize()
    await application.start()
    await application.updater.start_polling()
    bot_application = application
    bot_loop = asyncio.get_running_loop()
    logger.info("Telegram bot is running; loaded %d managers.", len(current_managers()))

    try:
        await asyncio.Event().wait()
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()


def start_bot():
    """Запускает бота в фоновом потоке (один раз на процесс)."""
    global _bot_thread
    if _bot_thread is not None:
        return
    if not BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN is not set; the API is up but leads will be rejected (503).")
        return

    def target():
        try:
            asyncio.run(run_bot())
        except InvalidToken:
            # Текст исключения содержит сам токен — в логи его не пишем.
            logger.error(
                "Telegram rejected TELEGRAM_BOT_TOKEN. Check the value in the hosting settings: "
                "it must be only the token (digits:letters), without 'TELEGRAM_BOT_TOKEN=' or quotes."
            )
        except Exception:
            logger.exception("Telegram bot crashed")

    _bot_thread = threading.Thread(target=target, name="telegram-bot", daemon=True)
    _bot_thread.start()


start_bot()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=_int_env("PORT", 5000), debug=False, use_reloader=False)
