"""Storage layer: Postgres when DATABASE_URL is set, SQLite otherwise.

Postgres is the durable option (Render Postgres, Neon, Supabase all work).
SQLite is the local/dev fallback and is explicitly logged as ephemeral.
"""
import json
import logging
import threading
import urllib.parse
from datetime import date

from . import config

log = logging.getLogger("store")

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS users(
        user_id BIGINT PRIMARY KEY,
        username TEXT,
        first_name TEXT,
        xp INTEGER DEFAULT 0,
        answered INTEGER DEFAULT 0,
        correct INTEGER DEFAULT 0,
        pro_until TEXT,
        created_at TEXT,
        last_seen TEXT)""",
    """CREATE TABLE IF NOT EXISTS daily(
        user_id BIGINT,
        day TEXT,
        used INTEGER DEFAULT 0,
        PRIMARY KEY(user_id, day))""",
    """CREATE TABLE IF NOT EXISTS sessions(
        user_id BIGINT PRIMARY KEY,
        data TEXT,
        updated_at TEXT)""",
    """CREATE TABLE IF NOT EXISTS challenges(
        id TEXT PRIMARY KEY,
        challenger BIGINT,
        questions TEXT,
        c_score INTEGER,
        c_secs INTEGER,
        opponent BIGINT,
        o_score INTEGER,
        o_secs INTEGER,
        created_at TEXT,
        status TEXT)""",
    """CREATE TABLE IF NOT EXISTS payments(
        charge_id TEXT PRIMARY KEY,
        user_id BIGINT,
        stars INTEGER,
        days INTEGER,
        created_at TEXT)""",
    """CREATE TABLE IF NOT EXISTS lessons(
        user_id BIGINT,
        lesson_id TEXT,
        done_at TEXT,
        PRIMARY KEY(user_id, lesson_id))""",
]


class Store:
    def __init__(self, url: str = "", sqlite_path: str = "/tmp/english-bot.db"):
        self.url = (url or "").strip()
        self.sqlite_path = sqlite_path
        self.kind = "postgres" if self.url.startswith(
            ("postgres://", "postgresql://")) else "sqlite"
        self._lock = threading.RLock()
        self._conn = None
        self._pg = None

    # -- connection -------------------------------------------------------
    def _connect(self):
        if self.kind == "sqlite":
            import sqlite3
            conn = sqlite3.connect(self.sqlite_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            return conn
        import pg8000.dbapi  # imported lazily so SQLite mode needs no driver
        p = urllib.parse.urlparse(self.url)
        host = p.hostname or "localhost"
        ssl = True if "." in host else None
        q = urllib.parse.parse_qs(p.query or "")
        if q.get("sslmode", [""])[0] in ("disable", "allow"):
            ssl = None
        return pg8000.dbapi.connect(
            user=urllib.parse.unquote(p.username or ""),
            password=urllib.parse.unquote(p.password or ""),
            host=host,
            port=p.port or 5432,
            database=(p.path or "/postgres").lstrip("/"),
            ssl_context=ssl,
            timeout=15,
        )

    def conn(self):
        if self._conn is None:
            self._conn = self._connect()
        return self._conn

    def close(self):
        with self._lock:
            try:
                if self._conn is not None:
                    self._conn.close()
            except Exception:
                pass
            self._conn = None

    # -- query helpers ----------------------------------------------------
    def _run(self, sql, params=(), fetch=False):
        sql_pg = sql
        with self._lock:
            for attempt in (1, 2):
                try:
                    cur = self.conn().cursor()
                    cur.execute(sql_pg if self.kind == "postgres"
                                else sql_pg.replace("%s", "?"),
                                tuple(params))
                    rows = []
                    if fetch:
                        raw = cur.fetchall()
                        cols = [d[0] for d in cur.description] if cur.description else []
                        for r in raw:
                            rows.append(dict(r) if isinstance(r, dict)
                                        else dict(zip(cols, r)))
                    if self.kind == "postgres":
                        self._conn.commit()
                    else:
                        self._conn.commit()
                    return rows
                except Exception as exc:
                    log.warning("db error (attempt %s): %s", attempt, exc)
                    self.close()
                    if attempt == 2:
                        raise
        return []

    def query(self, sql, params=()):
        return self._run(sql, params, fetch=True)

    def execute(self, sql, params=()):
        return self._run(sql, params, fetch=False)

    def ensure_schema(self):
        for stmt in SCHEMA:
            self.execute(stmt)
        log.info("schema ready (%s)", self.kind)

    # -- users ------------------------------------------------------------
    def touch_user(self, uid, username=None, first_name=None):
        row = self.query("SELECT * FROM users WHERE user_id=%s", (uid,))
        if row:
            self.execute(
                "UPDATE users SET last_seen=%s, username=%s, first_name=%s "
                "WHERE user_id=%s",
                (config.now_iso(), username, first_name, uid))
            return row[0]
        self.execute(
            "INSERT INTO users(user_id, username, first_name, xp, answered, "
            "correct, pro_until, created_at, last_seen) "
            "VALUES(%s,%s,%s,0,0,0,NULL,%s,%s)",
            (uid, username, first_name, config.now_iso(), config.now_iso()))
        return {"user_id": uid, "xp": 0, "answered": 0, "correct": 0,
                "pro_until": None, "username": username,
                "first_name": first_name}

    def get_user(self, uid):
        row = self.query("SELECT * FROM users WHERE user_id=%s", (uid,))
        return row[0] if row else None

    def add_result(self, uid, correct, points):
        self.execute(
            "UPDATE users SET xp=xp+%s, answered=answered+1, correct=correct+%s "
            "WHERE user_id=%s", (points, 1 if correct else 0, uid))

    def is_pro(self, uid):
        row = self.query("SELECT pro_until FROM users WHERE user_id=%s", (uid,))
        if not row or not row[0].get("pro_until"):
            return False
        try:
            return date.fromisoformat(str(row[0]["pro_until"])) >= date.today()
        except ValueError:
            return False

    def grant_pro(self, uid, days):
        row = self.query("SELECT pro_until FROM users WHERE user_id=%s", (uid,))
        start = date.today()
        if row and row[0].get("pro_until"):
            try:
                start = max(start, date.fromisoformat(str(row[0]["pro_until"])))
            except ValueError:
                pass
        from datetime import timedelta
        until = (start + timedelta(days=days)).isoformat()
        self.execute("UPDATE users SET pro_until=%s WHERE user_id=%s", (until, uid))
        return until

    # -- daily counter ----------------------------------------------------
    def daily_used(self, uid, day):
        row = self.query("SELECT used FROM daily WHERE user_id=%s AND day=%s",
                         (uid, day))
        return int(row[0]["used"]) if row else 0

    def bump_daily(self, uid, day, n=1):
        self.execute("UPDATE daily SET used=used+%s WHERE user_id=%s AND day=%s",
                     (n, uid, day))
        row = self.query("SELECT used FROM daily WHERE user_id=%s AND day=%s",
                         (uid, day))
        if not row:
            self.execute("INSERT INTO daily(user_id, day, used) VALUES(%s,%s,%s)",
                         (uid, day, n))

    # -- sessions ---------------------------------------------------------
    def session_get(self, uid):
        row = self.query("SELECT data FROM sessions WHERE user_id=%s", (uid,))
        if not row:
            return None
        try:
            return json.loads(row[0]["data"])
        except (ValueError, TypeError):
            return None

    def session_set(self, uid, data):
        payload = json.dumps(data, ensure_ascii=False)
        self.execute("UPDATE sessions SET data=%s, updated_at=%s WHERE user_id=%s",
                     (payload, config.now_iso(), uid))
        row = self.query("SELECT data FROM sessions WHERE user_id=%s", (uid,))
        if not row:
            self.execute(
                "INSERT INTO sessions(user_id, data, updated_at) VALUES(%s,%s,%s)",
                (uid, payload, config.now_iso()))

    def session_clear(self, uid):
        self.execute("DELETE FROM sessions WHERE user_id=%s", (uid,))

    # -- challenges -------------------------------------------------------
    def challenge_create(self, cid, challenger, qids, score, secs):
        self.execute(
            "INSERT INTO challenges(id, challenger, questions, c_score, c_secs, "
            "opponent, o_score, o_secs, created_at, status) "
            "VALUES(%s,%s,%s,%s,%s,NULL,NULL,NULL,%s,%s)",
            (cid, challenger, json.dumps(qids), score, secs,
             config.now_iso(), "open" if score is not None else "pending"))

    def challenge_set_score(self, cid, score, secs):
        self.execute(
            "UPDATE challenges SET c_score=%s, c_secs=%s, status=%s "
            "WHERE id=%s AND status=%s", (score, secs, "open", cid, "pending"))

    def challenge_get(self, cid):
        row = self.query("SELECT * FROM challenges WHERE id=%s", (cid,))
        if not row:
            return None
        ch = row[0]
        try:
            ch["questions"] = json.loads(ch["questions"])
        except (ValueError, TypeError):
            ch["questions"] = []
        return ch

    def challenge_complete(self, cid, opponent, score, secs):
        self.execute(
            "UPDATE challenges SET opponent=%s, o_score=%s, o_secs=%s, status=%s "
            "WHERE id=%s AND status=%s",
            (opponent, score, secs, "done", cid, "open"))

    # -- payments ---------------------------------------------------------
    def record_payment(self, charge_id, uid, stars, days):
        existing = self.query("SELECT charge_id FROM payments WHERE charge_id=%s",
                              (charge_id,))
        if existing:
            return False
        self.execute(
            "INSERT INTO payments(charge_id, user_id, stars, days, created_at) "
            "VALUES(%s,%s,%s,%s,%s)",
            (charge_id, uid, stars, days, config.now_iso()))
        return True

    def stats(self):
        users = self.query("SELECT COUNT(*) AS c FROM users")[0]["c"]
        answered = self.query("SELECT COALESCE(SUM(answered),0) AS c FROM users")[0]["c"]
        pays = self.query("SELECT COUNT(*) AS c, COALESCE(SUM(stars),0) AS s "
                          "FROM payments")
        return {"users": int(users), "answers": int(answered),
                "payments": int(pays[0]["c"]), "stars": int(pays[0]["s"])}

    # -- lessons ----------------------------------------------------------
    def lesson_done(self, uid, lesson_id):
        self.execute("DELETE FROM lessons WHERE user_id=%s AND lesson_id=%s",
                     (uid, lesson_id))
        self.execute("INSERT INTO lessons(user_id, lesson_id, done_at) "
                     "VALUES(%s,%s,%s)", (uid, lesson_id, config.now_iso()))

    def lessons_done(self, uid):
        rows = self.query("SELECT lesson_id FROM lessons WHERE user_id=%s", (uid,))
        return {r["lesson_id"] for r in rows}
