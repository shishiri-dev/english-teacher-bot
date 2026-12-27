# بوت تعلّم الإنجليزية — English Teacher Bot

بوت تيليجرام لتعليم الإنجليزية للناطقين بالعربية: دروس قصيرة، قواعد وأزمنة،
اختبار نقاط، نتيجة قابلة للمشاركة، تحدّي صديق، وحدّ مجاني يومي مع اشتراك
بنجوم تيليجرام (Telegram Stars).

## التشغيل
1. انسخ المتغيرات:
   - `TELEGRAM_BOT_TOKEN` — توكن البوت من BotFather (لا يُكتب في الكود أبداً).
   - `DATABASE_URL` — رابط Postgres (Render Postgres أو Neon أو Supabase).
   - `ADMIN_ID` — رقم حساب المالك في تيليجرام لأمر `/admin`.
2. `pip install -r requirements.txt`
3. `python bot.py`

الخدمة تعمل دائماً: تفتح منفذ HTTP وتجيب على `/healthz`. إذا لم يوجد توكن
تسجّل `WAITING FOR TELEGRAM_BOT_TOKEN` وتنتظر، وعند إضافته تسجّل الويبهوك
تلقائياً على `PUBLIC_BASE_URL/webhook/telegram`.

## البنية
- `bot.py` — خادم الويبهوك والتحقق من السر و`/healthz`.
- `app/content.py` — ١٢ درساً و٤٨ سؤالاً (بيانات فقط).
- `app/quiz.py` — محرك الاختبار، الحد اليومي، الدفع، والتحديات.
- `app/handlers.py` — الأوامر والقوائم والدروس والمدفوعات.
- `app/store.py` — Postgres أو SQLite محلي.
- `tests/test_flow.py` — اختبارات كاملة بدون شبكة.

## الاختبارات
`python3 -m unittest tests.test_flow`
