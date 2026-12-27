# -*- coding: utf-8 -*-
"""Offline end-to-end tests: drive the handlers with fake Telegram updates."""
import os
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.pop("DATABASE_URL", None)
os.environ["SQLITE_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["FREE_DAILY_QUESTIONS"] = "10"

from app import config, handlers, quiz  # noqa: E402
from app.store import Store  # noqa: E402

UID = 900001
UID2 = 900002
CHAT = 900001


class FakeApi:
    def __init__(self):
        self.username = "TestBot"
        self.calls = []
        self.next_id = 100

    def _rec(self, method, **params):
        self.calls.append((method, params))
        return None

    def send_message(self, chat_id, text, reply_markup=None, parse_mode="HTML",
                     disable_web_page_preview=True):
        self.next_id += 1
        self.calls.append(("sendMessage", {"chat_id": chat_id, "text": text,
                                           "reply_markup": reply_markup,
                                           "message_id": self.next_id}))
        return {"message_id": self.next_id}

    def answer_callback(self, cb_id, text=None, show_alert=False):
        self.calls.append(("answerCallbackQuery", {"id": cb_id, "text": text}))

    def edit_markup(self, chat_id, message_id, reply_markup=None):
        self.calls.append(("editMessageReplyMarkup", {"chat_id": chat_id}))

    def answer_pre_checkout(self, query_id, ok=True, error=None):
        self.calls.append(("answerPreCheckoutQuery", {"id": query_id, "ok": ok}))

    def create_invoice_link(self, title, description, payload, amount, label):
        self.calls.append(("createInvoiceLink", {"payload": payload,
                                                 "amount": amount}))
        return "https://t.me/$invoice-%s" % payload

    def texts(self):
        return [p["text"] for m, p in self.calls if m == "sendMessage"]

    def last_kb(self):
        for m, p in reversed(self.calls):
            if m == "sendMessage" and p.get("reply_markup"):
                return p["reply_markup"]
        return None

    def reset(self):
        self.calls = []


def msg_update(text, uid=UID, chat=CHAT):
    return {"update_id": 1, "message": {
        "message_id": 1, "date": 0, "text": text,
        "chat": {"id": chat, "type": "private"},
        "from": {"id": uid, "first_name": "Meedo", "username": "meedo"}}}


def cb_update(data, uid=UID, chat=CHAT, message_id=55):
    return {"update_id": 2, "callback_query": {
        "id": "cb1", "data": data,
        "from": {"id": uid, "first_name": "Meedo"},
        "message": {"message_id": message_id,
                    "chat": {"id": chat, "type": "private"}}}}


class FlowTest(unittest.TestCase):
    def setUp(self):
        self.store = Store("", os.environ["SQLITE_PATH"] + ".%s" % self._testMethodName)
        self.store.ensure_schema()
        self.api = FakeApi()

    def send(self, update):
        handlers.handle_update(update, self.api, self.store)

    def answer_all(self, uid=UID, chat=CHAT, correct=True, count=None):
        """Answer the open session question by question."""
        answered = 0
        while True:
            session = self.store.session_get(uid)
            if not session or session["i"] >= len(session["qids"]):
                break
            q = __import__("app.content", fromlist=["x"]).BY_ID[
                session["qids"][session["i"]]]
            idx = q["answer"] if correct else (q["answer"] + 1) % len(q["options"])
            self.send(cb_update("ans:%d" % idx, uid=uid, chat=chat))
            answered += 1
            if count and answered >= count:
                break
        return answered

    # -- menu and lessons -------------------------------------------------
    def test_start_welcome(self):
        self.send(msg_update("/start"))
        texts = self.api.texts()
        self.assertTrue(any("أهلاً" in t for t in texts))
        self.assertIn("10", texts[-1])
        kb = self.api.last_kb()
        self.assertTrue(any(b["callback_data"] == "quiz"
                            for row in kb["inline_keyboard"] for b in row))

    def test_lessons_list_and_lesson(self):
        self.send(cb_update("lessons"))
        self.assertIn("الدروس", self.api.texts()[-1])
        self.send(cb_update("ls:l5"))
        self.assertIn("Present Perfect", self.api.texts()[-1])
        self.send(cb_update("lq:l5"))
        last = self.api.texts()[-1]
        self.assertIn("سؤال 1 من 1", last)

    def test_lesson_question_flow(self):
        self.send(cb_update("lq:l1"))
        self.answer_all()
        self.assertIn("انتهى الاختبار", self.api.texts()[-1])
        self.assertIn("الصحيح: <b>1 من 1</b>", self.api.texts()[-1])
        self.assertEqual(self.store.get_user(UID)["xp"], 10)

    # -- quiz + scoring ---------------------------------------------------
    def test_quiz_full_run(self):
        self.send(cb_update("quiz"))
        self.assertIn("سؤال 1 من 5", self.api.texts()[-1])
        self.answer_all()
        card = self.api.texts()[-1]
        self.assertIn("الصحيح: <b>5 من 5</b>", card)
        self.assertIn("مجموع نقاطك: <b>50</b>", card)
        kb = self.api.last_kb()
        self.assertIn("t.me/share/url", str(kb))
        user = self.store.get_user(UID)
        self.assertEqual(user["answered"], 5)
        self.assertEqual(user["correct"], 5)
        self.assertEqual(self.store.daily_used(UID, config.today_str()), 5)

    def test_wrong_answer_and_feedback(self):
        self.send(cb_update("quiz"))
        self.answer_all(correct=False, count=1)
        texts = self.api.texts()
        self.assertTrue(any("الإجابة الصحيحة" in t for t in texts))
        self.assertEqual(self.store.get_user(UID)["xp"], 0)

    # -- daily limit + paywall + payment ----------------------------------
    def test_daily_limit_then_paywall(self):
        for _ in range(10):
            self.store.bump_daily(UID, config.today_str())
        self.store.touch_user(UID, "meedo", "Meedo")
        self.send(cb_update("quiz"))
        last = self.api.texts()[-1]
        self.assertIn("خلصت 10 سؤال", last)
        self.assertIsNone(self.store.session_get(UID))
        self.assertTrue(any(m == "createInvoiceLink" for m, _ in self.api.calls))

    def test_buy_then_pay(self):
        self.send(cb_update("buy:30"))
        self.assertIn("150", self.api.texts()[-1])
        kb = self.api.last_kb()
        url = kb["inline_keyboard"][0][0]["url"]
        self.assertTrue(url.startswith("https://t.me/"))
        payment = {"update_id": 3, "message": {
            "message_id": 9, "date": 0,
            "chat": {"id": CHAT, "type": "private"},
            "from": {"id": UID, "first_name": "Meedo"},
            "successful_payment": {
                "currency": "XTR", "total_amount": 150,
                "invoice_payload": "pro30",
                "telegram_payment_charge_id": "charge-1"}}}
        self.send(payment)
        self.assertIn("تم الاشتراك", self.api.texts()[-1])
        self.assertTrue(self.store.is_pro(UID))
        # duplicate delivery must not double-grant
        before = self.store.get_user(UID)["pro_until"]
        self.send(payment)
        self.assertEqual(self.store.get_user(UID)["pro_until"], before)
        # pro user is not stopped by the daily cap
        for _ in range(20):
            self.store.bump_daily(UID, config.today_str())
        self.send(cb_update("quiz"))
        self.assertIn("سؤال 1 من 5", self.api.texts()[-1])

    def test_pre_checkout_answered(self):
        self.send({"update_id": 4, "pre_checkout_query": {
            "id": "pcq1", "from": {"id": UID},
            "currency": "XTR", "total_amount": 50,
            "invoice_payload": "pro7"}})
        self.assertEqual(self.api.calls[-1][0], "answerPreCheckoutQuery")
        self.assertTrue(self.api.calls[-1][1]["ok"])

    # -- challenge --------------------------------------------------------
    def test_challenge_end_to_end(self):
        self.send(cb_update("ch"))
        self.answer_all()
        share = self.api.texts()[-1]
        self.assertIn("أرسل هذا الرابط", share)
        cid = re.search(r"start=ch_([0-9a-f]+)", share).group(1)
        kb = self.api.last_kb()
        self.assertIn("t.me/share/url", kb["inline_keyboard"][0][0]["url"])
        # friend opens the link
        self.api.reset()
        self.send(msg_update("/start ch_" + cid, uid=UID2, chat=UID2))
        self.assertTrue(any("قبلت التحدي" in t for t in self.api.texts()))
        self.answer_all(uid=UID2, chat=UID2)
        result = self.api.texts()[-1]
        self.assertIn("أنت:", result)
        # challenger got notified
        notified = [p for m, p in self.api.calls
                    if m == "sendMessage" and p["chat_id"] == CHAT]
        self.assertTrue(any("صديقك أكمل تحديك" in p["text"] for p in notified))

    def test_challenge_cannot_play_twice(self):
        self.send(cb_update("ch"))
        self.answer_all()
        cid = re.search(r"start=ch_([0-9a-f]+)",
                        self.api.texts()[-1]).group(1)
        self.send(msg_update("/start ch_" + cid, uid=UID2, chat=UID2))
        self.answer_all(uid=UID2, chat=UID2)
        self.api.reset()
        self.send(msg_update("/start ch_" + cid, uid=UID, chat=CHAT))
        self.assertIn("انتهى بالفعل", self.api.texts()[-1])

    def test_stale_callback_is_rejected(self):
        self.send(cb_update("ans:1"))
        self.assertEqual(self.api.calls[-1][0], "answerCallbackQuery")
        self.assertIn("لا يوجد سؤال", self.api.calls[-1][1]["text"])

    def test_profile(self):
        self.send(msg_update("/me"))
        self.assertIn("ملفك", self.api.texts()[-1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
