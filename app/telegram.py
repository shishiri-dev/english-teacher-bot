"""Minimal Telegram Bot API client (stdlib only)."""
import json
import logging
import urllib.error
import urllib.request

log = logging.getLogger("telegram")


class TelegramError(RuntimeError):
    pass


class Api:
    def __init__(self, token: str, timeout: int = 30):
        self.token = token
        self.timeout = timeout
        self.base = "https://api.telegram.org/bot%s/" % token
        self.username = ""

    # -- raw call ---------------------------------------------------------
    def call(self, method: str, **params):
        if not self.token:
            raise TelegramError("no bot token configured")
        data = json.dumps(params).encode("utf-8")
        req = urllib.request.Request(
            self.base + method,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:  # API error, body still readable
            raw = exc.read().decode("utf-8", "replace")
            log.warning("telegram %s HTTP %s: %s", method, exc.code, raw[:500])
            try:
                body = json.loads(raw)
            except ValueError:
                raise TelegramError("%s failed: HTTP %s" % (method, exc.code))
        except Exception as exc:  # network
            log.warning("telegram %s network error: %s", method, exc)
            raise TelegramError("%s failed: %s" % (method, exc))
        if not body.get("ok"):
            log.warning("telegram %s not ok: %s", method, str(body)[:500])
            raise TelegramError("%s: %s" % (method, body.get("description")))
        return body.get("result")

    # -- helpers ----------------------------------------------------------
    def get_me(self):
        me = self.call("getMe")
        self.username = (me or {}).get("username", "")
        return me

    def send_message(self, chat_id, text, reply_markup=None, parse_mode="HTML",
                     disable_web_page_preview=True):
        params = {
            "chat_id": chat_id,
            "text": text,
            "disable_web_page_preview": disable_web_page_preview,
        }
        if parse_mode:
            params["parse_mode"] = parse_mode
        if reply_markup:
            params["reply_markup"] = reply_markup
        return self.call("sendMessage", **params)

    def answer_callback(self, callback_id, text=None, show_alert=False):
        params = {"callback_query_id": callback_id}
        if text:
            params["text"] = text
            params["show_alert"] = show_alert
        return self.call("answerCallbackQuery", **params)

    def edit_markup(self, chat_id, message_id, reply_markup=None):
        try:
            return self.call(
                "editMessageReplyMarkup",
                chat_id=chat_id,
                message_id=message_id,
                reply_markup=reply_markup or {"inline_keyboard": []},
            )
        except TelegramError:
            return None

    def answer_pre_checkout(self, query_id, ok=True, error=None):
        params = {"pre_checkout_query_id": query_id, "ok": ok}
        if error:
            params["error_message"] = error
        return self.call("answerPreCheckoutQuery", **params)

    def create_invoice_link(self, title, description, payload, amount, label):
        return self.call(
            "createInvoiceLink",
            title=title,
            description=description,
            payload=payload,
            currency="XTR",  # Telegram Stars
            prices=[{"label": label, "amount": amount}],
        )

    def set_webhook(self, url, secret):
        return self.call(
            "setWebhook",
            url=url,
            secret_token=secret,
            allowed_updates=["message", "callback_query", "pre_checkout_query"],
            drop_pending_updates=False,
        )

    def delete_webhook(self):
        return self.call("deleteWebhook", drop_pending_updates=False)

    def get_updates(self, offset, timeout=25):
        return self.call("getUpdates", offset=offset, timeout=timeout,
                         allowed_updates=["message", "callback_query",
                                          "pre_checkout_query"])
