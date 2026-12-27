# -*- coding: utf-8 -*-
"""Arabic UI strings and keyboards."""
from urllib.parse import quote

WELCOME = (
    "أهلاً {name} 👋\n\n"
    "أنا بوت تعلّم الإنجليزية: دروس قصيرة، قواعد وأزمنة، وسؤال بعد كل درس، "
    "واختبار نقاط وتحدّي مع صديق.\n\n"
    "🎁 عندك <b>{free} أسئلة مجاناً كل يوم</b>.\n"
    "اختر من القائمة:"
)

MENU_ROWS = [
    [("📘 الدروس", "lessons"), ("🎯 اختبار النقاط", "quiz")],
    [("⚔️ تحدّي صديق", "ch"), ("🏆 ملفي", "prof")],
    [("⭐ الاشتراك", "pay")],
]


def kb(rows):
    return {"inline_keyboard": [[{"text": t, "callback_data": d} for t, d in row]
                                for row in rows]}


def menu_kb():
    return kb(MENU_ROWS)


def lessons_kb(lessons, done=()):
    rows, row = [], []
    for l in lessons:
        mark = "✅ " if l["id"] in done else ""
        row.append((mark + l["title"].split("—")[0].strip(), "ls:" + l["id"]))
        if len(row) == 1:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([("🏠 القائمة", "menu")])
    return kb(rows)


def lesson_kb(lesson_id):
    return kb([[("اختبرني في هذا الدرس ✍️", "lq:" + lesson_id)],
               [("📘 درس آخر", "lessons"), ("🏠 القائمة", "menu")]])


def options_kb(question, index):
    rows = [[(opt, "ans:%d" % i)] for i, opt in enumerate(question["options"])]
    return kb(rows)


def question_text(question, index, total, score):
    return (
        "❓ <b>سؤال %d من %d</b>   ⭐ %d\n\n"
        "<b>%s</b>\n\n"
        "اختر الجواب الصحيح:"
    ) % (index + 1, total, score, question["text"])


def feedback(correct, question):
    if correct:
        head = "✅ <b>إجابة صحيحة</b>"
    else:
        head = "❌ <b>الإجابة الصحيحة:</b> %s" % question["options"][question["answer"]]
    return "%s\n\n%s" % (head, question["explain"])


def result_card(user, correct, total, points, xp, accuracy, extra=""):
    stars = "⭐" * max(1, min(5, round(correct / max(1, total) * 5)))
    lines = [
        "🏁 <b>انتهى الاختبار</b>",
        "%s" % stars,
        "✅ الصحيح: <b>%d من %d</b>" % (correct, total),
        "➕ نقاط الجولة: <b>%d</b>" % points,
        "📊 مجموع نقاطك: <b>%d</b>" % xp,
        "🎯 دقتك: <b>%d%%</b>" % accuracy,
    ]
    if extra:
        lines.append(extra)
    return "\n".join(lines)


def share_kb(username, text):
    if not username:
        return None
    url = "https://t.me/share/url?url=%s&text=%s" % (
        quote("https://t.me/" + username), quote(text))
    return kb([[("📤 شارك نتيجتك", "share")]]) | {
        "inline_keyboard": [[{"text": "📤 شارك نتيجتك", "url": url}]]}


def challenge_share_kb(username, link, text):
    url = "https://t.me/share/url?url=%s&text=%s" % (quote(link), quote(text))
    return {"inline_keyboard": [[{"text": "📤 أرسل التحدي لصديق", "url": url}],
                                [{"text": "🏠 القائمة", "callback_data": "menu"}]]}


def paywall_text(used, free):
    return (
        "⏳ <b>خلصت %d سؤال المجانية اليوم</b>\n\n"
        "تقدر ترجع بكرة وتكمل مجاناً، أو تفتح الاستخدام غير المحدود بالنجوم ⭐ "
        "من تيليجرام — بدون بطاقة بنكية.\n\n"
        "الاشتراك يفتح: أسئلة بلا حد، كل الدروس، والتحديات."
    ) % (free,)


def paywall_kb(invoices):
    rows = [[("⭐ %d نجمة — %d أيام" % (stars, days), "buy:%d" % days)]
            for days, stars in invoices]
    rows.append([("🏠 القائمة", "menu")])
    return kb(rows)


def profile_text(user, pro, done_lessons, total_lessons, used, free):
    answered = int(user.get("answered") or 0)
    correct = int(user.get("correct") or 0)
    acc = int(correct * 100 / answered) if answered else 0
    until = user.get("pro_until") or "-"
    status = ("⭐ مشترك حتى %s" % until) if pro else "مجاني"
    return (
        "🏆 <b>ملفك</b>\n\n"
        "⭐ النقاط: <b>%d</b>\n"
        "📝 الأسئلة: %d\n"
        "🎯 الدقة: %d%%\n"
        "📘 الدروس المكتملة: %d من %d\n"
        "🔓 الحالة: %s\n"
        "📅 أسئلة اليوم: %d من %d"
    ) % (int(user.get("xp") or 0), answered, acc, len(done_lessons),
         total_lessons, status, used, free)
