# -*- coding: utf-8 -*-
"""Update routing: commands, menus, lessons, payments."""
import logging
import random

from . import config, content, quiz, ui

log = logging.getLogger("handlers")


def _uid(src):
    return int(src.get("id") or 0)


def handle_update(update, api, store):
    try:
        if "pre_checkout_query" in update:
            q = update["pre_checkout_query"]
            api.answer_pre_checkout(q["id"], True)
            return
        if "callback_query" in update:
            on_callback(update["callback_query"], api, store)
            return
        if "message" in update:
            on_message(update["message"], api, store)
            return
    except Exception as exc:  # never crash the webhook
        log.exception("update failed: %s", exc)


def on_message(msg, api, store):
    chat_id = msg["chat"]["id"]
    src = msg.get("from") or {}
    uid = _uid(src)
    if not uid:
        return
    store.touch_user(uid, src.get("username"), src.get("first_name"))

    if "successful_payment" in msg:
        on_payment(msg, api, store)
        return

    text = (msg.get("text") or "").strip()
    low = text.lower()

    if low.startswith("/start"):
        parts = text.split(maxsplit=1)
        payload = parts[1].strip() if len(parts) > 1 else ""
        if payload.startswith("ch_"):
            return quiz.join_challenge(api, store, uid, chat_id, payload[3:])
        return send_welcome(api, store, uid, chat_id, src)

    if low.startswith("/lessons") or low in ("/دروس",):
        return send_lessons(api, store, uid, chat_id)
    if low.startswith("/quiz") or low in ("/اختبار",):
        return start_quiz(api, store, uid, chat_id)
    if low.startswith("/challenge") or low in ("/تحدي", "/تحدّي"):
        return quiz.start_challenge(api, store, uid, chat_id)
    if low.startswith("/me") or low in ("/ملفي",):
        return send_profile(api, store, uid, chat_id)
    if low.startswith("/subscribe") or low in ("/اشتراك",):
        return send_paywall(api, store, uid, chat_id)
    if low.startswith("/help"):
        return api.send_message(
            chat_id,
            "الأوامر:\n"
            "/start القائمة\n/lessons الدروس\n/quiz اختبار نقاط\n"
            "/challenge تحدّي صديق\n/me ملفي\n/subscribe الاشتراك\n\n"
            "أو اضغط الأزرار تحت 👇",
            reply_markup=ui.menu_kb())
    if low.startswith("/admin"):
        return send_admin(api, store, uid, chat_id)

    api.send_message(chat_id, "اختر من القائمة 👇", reply_markup=ui.menu_kb())


def send_welcome(api, store, uid, chat_id, src):
    name = src.get("first_name") or "صديقي"
    api.send_message(
        chat_id,
        ui.WELCOME.format(name=name, free=config.FREE_DAILY_QUESTIONS),
        reply_markup=ui.menu_kb())


def send_lessons(api, store, uid, chat_id):
    done = store.lessons_done(uid)
    api.send_message(
        chat_id,
        "📘 <b>الدروس</b>\nاختر درساً، اقرأه، وبعدها سؤال عليه:",
        reply_markup=ui.lessons_kb(content.LESSONS, done))


def send_lesson(api, store, uid, chat_id, lesson_id):
    lesson = content.LESSON_BY_ID.get(lesson_id)
    if not lesson:
        return api.send_message(chat_id, "الدرس غير موجود.",
                                reply_markup=ui.menu_kb())
    lines = ["📘 <b>%s</b>" % lesson["title"], "", lesson["text"], "",
             "<b>أمثلة:</b>"]
    for en, ar in lesson["examples"]:
        lines.append("• %s\n  <i>%s</i>" % (en, ar))
    api.send_message(chat_id, "\n".join(lines),
                     reply_markup=ui.lesson_kb(lesson_id))


def start_quiz(api, store, uid, chat_id):
    pool = [q["id"] for q in content.QUESTIONS if q["lesson"] != "mix"]
    random.shuffle(pool)
    qids = pool[:config.QUIZ_LENGTH]
    api.send_message(chat_id, "🎯 <b>اختبار النقاط</b>\n\n%d أسئلة، وكل جواب "
                              "صحيح %d نقطة." % (len(qids),
                                                 config.POINTS_PER_CORRECT))
    return quiz.start_set(api, store, uid, chat_id, "quiz", qids)


def start_lesson_quiz(api, store, uid, chat_id, lesson_id):
    ids = [q["id"] for q in content.QUESTIONS if q["lesson"] == lesson_id]
    if not ids:
        return api.send_message(chat_id, "لا يوجد سؤال لهذا الدرس.")
    random.shuffle(ids)
    return quiz.start_set(api, store, uid, chat_id, "lesson", ids[:1],
                          lesson_id=lesson_id)


def send_profile(api, store, uid, chat_id):
    user = store.get_user(uid) or {}
    done = store.lessons_done(uid)
    used = store.daily_used(uid, config.today_str())
    api.send_message(
        chat_id,
        ui.profile_text(user, store.is_pro(uid), done, len(content.LESSONS),
                        used, config.FREE_DAILY_QUESTIONS),
        reply_markup=ui.menu_kb())


def send_paywall(api, store, uid, chat_id):
    if store.is_pro(uid):
        user = store.get_user(uid) or {}
        return api.send_message(
            chat_id, "⭐ أنت مشترك حتى <b>%s</b>." % user.get("pro_until"),
            reply_markup=ui.menu_kb())
    quiz.paywall(api, store, uid, chat_id)


def send_admin(api, store, uid, chat_id):
    if not config.ADMIN_ID or uid != config.ADMIN_ID:
        return api.send_message(chat_id, "هذا الأمر للمالك فقط.")
    s = store.stats()
    api.send_message(
        chat_id,
        "📊 <b>إحصاءات البوت</b>\n\n"
        "👥 المستخدمون: %d\n📝 الأسئلة المجابة: %d\n"
        "💳 المدفوعات: %d\n⭐ النجوم: %d" % (
            s["users"], s["answers"], s["payments"], s["stars"]))


def on_payment(msg, api, store):
    sp = msg["successful_payment"]
    uid = _uid(msg.get("from") or {})
    chat_id = msg["chat"]["id"]
    charge = (sp.get("telegram_payment_charge_id")
              or sp.get("provider_payment_charge_id") or "")
    payload = sp.get("invoice_payload") or ""
    days = 30
    if payload.startswith("pro") and payload[3:].isdigit():
        days = int(payload[3:])
    stars = int(sp.get("total_amount") or 0)
    if store.record_payment(charge, uid, stars, days):
        until = store.grant_pro(uid, days)
        api.send_message(
            chat_id,
            "✅ <b>تم الاشتراك</b>\n\n"
            "⭐ %d نجمة\n📅 صالح حتى <b>%s</b>\n\n"
            "صار عندك أسئلة بلا حد. يلا نكمل:" % (stars, until),
            reply_markup=ui.menu_kb())
    else:
        api.send_message(chat_id, "تم استلام هذه الدفعة من قبل ✅",
                         reply_markup=ui.menu_kb())


def on_callback(cb, api, store):
    uid = _uid(cb.get("from") or {})
    msg = cb.get("message") or {}
    chat_id = (msg.get("chat") or {}).get("id")
    message_id = msg.get("message_id")
    data = cb.get("data") or ""
    store.touch_user(uid, (cb.get("from") or {}).get("username"),
                     (cb.get("from") or {}).get("first_name"))

    if data == "menu":
        api.answer_callback(cb["id"])
        return api.send_message(chat_id, "اختر من القائمة 👇",
                                reply_markup=ui.menu_kb())
    if data == "lessons":
        api.answer_callback(cb["id"])
        return send_lessons(api, store, uid, chat_id)
    if data.startswith("ls:"):
        api.answer_callback(cb["id"])
        return send_lesson(api, store, uid, chat_id, data[3:])
    if data.startswith("lq:"):
        api.answer_callback(cb["id"])
        return start_lesson_quiz(api, store, uid, chat_id, data[3:])
    if data == "quiz":
        api.answer_callback(cb["id"])
        return start_quiz(api, store, uid, chat_id)
    if data == "ch":
        api.answer_callback(cb["id"])
        return quiz.start_challenge(api, store, uid, chat_id)
    if data.startswith("ans:"):
        try:
            idx = int(data[4:])
        except ValueError:
            return api.answer_callback(cb["id"], "اختيار غير صحيح.")
        return quiz.on_answer(api, store, uid, chat_id, message_id, cb["id"], idx)
    if data == "prof":
        api.answer_callback(cb["id"])
        return send_profile(api, store, uid, chat_id)
    if data == "pay":
        api.answer_callback(cb["id"])
        return send_paywall(api, store, uid, chat_id)
    if data.startswith("buy:"):
        api.answer_callback(cb["id"])
        return buy(api, store, uid, chat_id, data[4:])
    api.answer_callback(cb["id"])


def buy(api, store, uid, chat_id, days_raw):
    if store.is_pro(uid):
        return api.send_message(chat_id, "أنت مشترك بالفعل ⭐",
                                reply_markup=ui.menu_kb())
    try:
        days = int(days_raw)
    except ValueError:
        return api.send_message(chat_id, "خطأ في الطلب.")
    stars = dict(config.PRO_PLANS).get(days)
    if not stars:
        return api.send_message(chat_id, "هذه الباقة غير متاحة.")
    try:
        link = api.create_invoice_link(
            title="اشتراك %d يوم" % days,
            description="أسئلة بلا حد، كل الدروس، والتحديات.",
            payload="pro%d" % days, amount=stars,
            label="اشتراك %d يوم" % days)
    except Exception as exc:
        log.warning("invoice failed: %s", exc)
        return api.send_message(chat_id, "تعذر إنشاء الفاتورة، جرّب بعد قليل.")
    api.send_message(
        chat_id,
        "⭐ <b>اشتراك %d يوم — %d نجمة</b>\nاضغط للدفع بالنجوم:" % (days, stars),
        reply_markup={"inline_keyboard": [
            [{"text": "ادفع %d نجمة ⭐" % stars, "url": link}],
            [{"text": "🏠 القائمة", "callback_data": "menu"}]]})
