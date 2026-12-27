# -*- coding: utf-8 -*-
"""Quiz engine, daily limit, paywall and friend challenges."""
import logging
import secrets
import time

from . import config, content, ui

log = logging.getLogger("quiz")


def remaining(store, uid):
    if store.is_pro(uid):
        return 9999
    used = store.daily_used(uid, config.today_str())
    return max(0, config.FREE_DAILY_QUESTIONS - used)


def paywall(api, store, uid, chat_id, username=""):
    used = store.daily_used(uid, config.today_str())
    invoices = []
    for days, stars in config.PRO_PLANS:
        try:
            link = api.create_invoice_link(
                title="اشتراك %d يوم في بوت الإنجليزية" % days,
                description="أسئلة بلا حد، كل الدروس، والتحديات.",
                payload="pro%d" % days, amount=stars,
                label="اشتراك %d يوم" % days)
            if link:
                invoices.append((days, stars))
        except Exception as exc:
            log.warning("invoice link failed: %s", exc)
    text = ui.paywall_text(used, config.FREE_DAILY_QUESTIONS)
    kb = {"inline_keyboard": [
        [{"text": "⭐ %d نجمة — %d أيام" % (stars, days),
          "callback_data": "buy:%d" % days}] for days, stars in invoices]}
    kb["inline_keyboard"].append([{"text": "🏠 القائمة",
                                   "callback_data": "menu"}])
    api.send_message(chat_id, text, reply_markup=kb)


def start_set(api, store, uid, chat_id, kind, qids, challenge_id=None,
              lesson_id=None):
    """Begin a question set for this user."""
    if kind != "challenge" and remaining(store, uid) <= 0:
        paywall(api, store, uid, chat_id)
        return None
    session = {"kind": kind, "qids": list(qids), "i": 0, "score": 0,
               "correct": 0, "t0": time.time(), "challenge": challenge_id,
               "lesson": lesson_id, "chat": chat_id}
    store.session_set(uid, session)
    return send_question(api, store, uid, chat_id, session)


def send_question(api, store, uid, chat_id, session):
    i = session["i"]
    if i >= len(session["qids"]):
        return finish(api, store, uid, chat_id, session)
    q = content.BY_ID[session["qids"][i]]
    api.send_message(
        chat_id,
        ui.question_text(q, i, len(session["qids"]), session["score"]),
        reply_markup=ui.options_kb(q, i))
    return session


def on_answer(api, store, uid, chat_id, message_id, cb_id, idx):
    session = store.session_get(uid)
    if not session or session.get("kind") not in ("quiz", "lesson", "challenge"):
        api.answer_callback(cb_id, "لا يوجد سؤال مفتوح. ابدأ من القائمة.")
        return
    i = session.get("i", 0)
    qids = session.get("qids") or []
    if i >= len(qids):
        api.answer_callback(cb_id, "هذا السؤال انتهى.")
        return
    q = content.BY_ID[qids[i]]
    if idx < 0 or idx >= len(q["options"]):
        api.answer_callback(cb_id, "اختيار غير صحيح.")
        return

    correct = (idx == q["answer"])
    points = config.POINTS_PER_CORRECT if correct else 0
    store.add_result(uid, correct, points)
    if session.get("kind") != "challenge":
        store.bump_daily(uid, config.today_str())

    api.answer_callback(cb_id, "✅ صح" if correct else "❌ خطأ")
    api.edit_markup(chat_id, message_id, None)
    api.send_message(chat_id, ui.feedback(correct, q))

    session["i"] = i + 1
    session["score"] = session.get("score", 0) + points
    session["correct"] = session.get("correct", 0) + (1 if correct else 0)
    store.session_set(uid, session)

    if session["i"] >= len(qids):
        return finish(api, store, uid, chat_id, session)
    if session.get("kind") != "challenge" and remaining(store, uid) <= 0:
        store.session_clear(uid)
        paywall(api, store, uid, chat_id)
        return None
    return send_question(api, store, uid, chat_id, session)


def finish(api, store, uid, chat_id, session):
    store.session_clear(uid)
    total = len(session["qids"])
    correct = session.get("correct", 0)
    points = session.get("score", 0)
    user = store.get_user(uid) or {}
    xp = int(user.get("xp") or 0)
    answered = int(user.get("answered") or 0)
    right = int(user.get("correct") or 0)
    acc = int(right * 100 / answered) if answered else 0
    secs = int(max(1, time.time() - session.get("t0", time.time())))

    if session.get("kind") == "lesson" and session.get("lesson"):
        store.lesson_done(uid, session["lesson"])

    if session.get("kind") == "challenge" and session.get("challenge"):
        return finish_challenge(api, store, uid, chat_id, session, correct,
                                points, secs)

    card = ui.result_card(user, correct, total, points, xp, acc)
    share_text = "أخذت %d من %d في اختبار الإنجليزية ⭐ مجموع نقاطي %d" % (
        correct, total, xp)
    api.send_message(chat_id, card,
                     reply_markup=ui.share_kb(api.username, share_text))


def start_challenge(api, store, uid, chat_id):
    qids = list(content.MIXED)
    secrets.SystemRandom().shuffle(qids)
    qids = qids[:config.CHALLENGE_LENGTH]
    cid = secrets.token_hex(5)
    store.challenge_create(cid, uid, qids, None, None)
    api.send_message(
        chat_id,
        "⚔️ <b>تحدّي صديق</b>\n\n"
        "ستجاوب %d أسئلة أولاً، وبعدها أعطيك رابطاً ترسله لصديقك. "
        "من يجيب أكثر يفوز." % len(qids))
    return start_set(api, store, uid, chat_id, "challenge", qids,
                     challenge_id=cid)


def finish_challenge(api, store, uid, chat_id, session, correct, points, secs):
    cid = session["challenge"]
    ch = store.challenge_get(cid)
    if not ch:
        return None
    if ch.get("status") == "pending" and ch.get("challenger") == uid:
        store.challenge_set_score(cid, correct, secs)
        api.send_message(
            chat_id,
            "⚔️ نتيجتك في التحدي: <b>%d من %d</b>\n\n"
            "أرسل هذا الرابط لصديقك، ومن يجيب أكثر يفوز:\n"
            "https://t.me/%s?start=ch_%s" % (
                correct, len(session["qids"]), api.username, cid),
            reply_markup=ui.challenge_share_kb(
                api.username,
                "https://t.me/%s?start=ch_%s" % (api.username, cid),
                "أتحداك في اختبار الإنجليزية! أنا جبت %d من %d 🇬🇧" % (
                    correct, len(session["qids"]))))
        return None
    # opponent finished
    store.challenge_complete(cid, uid, correct, secs)
    ch = store.challenge_get(cid) or {}
    mine, theirs = correct, int(ch.get("c_score") or 0)
    if mine > theirs:
        verdict = "🏆 <b>فزت!</b>"
    elif mine < theirs:
        verdict = "😅 <b>خسرت هذه المرة.</b>"
    else:
        verdict = "🤝 <b>تعادل!</b>"
    api.send_message(
        chat_id,
        "%s\n\nأنت: <b>%d</b>\nصديقك: <b>%d</b>" % (verdict, mine, theirs),
        reply_markup=ui.share_kb(api.username, "تحدّي إنجليزية: %d مقابل %d" % (
            mine, theirs)))
    try:
        api.send_message(
            ch["challenger"],
            "⚔️ صديقك أكمل تحديك!\n\nأنت: <b>%s</b>\nهو: <b>%d</b>\n\n%s" % (
                ch.get("c_score"), mine,
                "فاز عليك 😅" if mine > int(ch.get("c_score") or 0)
                else ("تعادل 🤝" if mine == int(ch.get("c_score") or 0)
                      else "أنت الفائز 🏆")))
    except Exception as exc:
        log.warning("challenger notify failed: %s", exc)
    return None


def join_challenge(api, store, uid, chat_id, cid):
    ch = store.challenge_get(cid)
    if not ch:
        api.send_message(chat_id, "هذا التحدي غير موجود.")
        return
    if ch.get("status") != "open":
        api.send_message(chat_id, "هذا التحدي انتهى بالفعل.")
        return
    if ch.get("challenger") == uid:
        api.send_message(chat_id, "هذا تحديك أنت. أرسل الرابط لصديق.")
        return
    api.send_message(
        chat_id,
        "⚔️ <b>قبلت التحدي!</b>\n\n%d أسئلة، وكل جواب بصوت واحد. يلا:" % len(
            ch["questions"]))
    return start_set(api, store, uid, chat_id, "challenge", ch["questions"],
                     challenge_id=cid)
