import sqlite3
import threading
from datetime import datetime, timedelta
from config import config

DB_LOCK = threading.Lock()


def get_conn():
    conn = sqlite3.connect(config.DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with DB_LOCK, get_conn() as c:
        cur = c.cursor()
        cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            uid INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            language TEXT DEFAULT 'hinglish',
            ai_personality TEXT DEFAULT 'friendly',
            theme TEXT DEFAULT 'dark',
            is_vip INTEGER DEFAULT 0,
            vip_expiry TEXT,
            is_banned INTEGER DEFAULT 0,
            referral_code TEXT UNIQUE,
            referred_by INTEGER,
            points INTEGER DEFAULT 0,
            ai_used_today INTEGER DEFAULT 0,
            last_ai_reset TEXT,
            joined_at TEXT,
            last_seen TEXT,
            conversation TEXT DEFAULT '[]'
        );
        CREATE TABLE IF NOT EXISTS referral_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            referrer INTEGER,
            referred INTEGER,
            created_at TEXT,
            points INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS vip_codes (
            code TEXT PRIMARY KEY,
            days INTEGER DEFAULT 30,
            used INTEGER DEFAULT 0,
            used_by INTEGER,
            used_at TEXT
        );
        CREATE TABLE IF NOT EXISTS admin_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_uid INTEGER,
            action TEXT,
            target TEXT,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid INTEGER,
            text TEXT,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        );
        """)
        c.commit()


# ---------- USER ----------
def ensure_user(uid: int, username: str, first_name: str):
    with DB_LOCK, get_conn() as c:
        cur = c.cursor()
        cur.execute("SELECT uid FROM users WHERE uid=?", (uid,))
        row = cur.fetchone()
        now = datetime.utcnow().isoformat()
        if not row:
            import secrets
            code = f"RK{secrets.token_hex(3).upper()}"
            cur.execute(
                """INSERT INTO users (uid, username, first_name, referral_code, joined_at, last_seen)
                   VALUES (?,?,?,?,?,?)""",
                (uid, username or "", first_name or "", code, now, now),
            )
        else:
            cur.execute(
                "UPDATE users SET username=?, first_name=?, last_seen=? WHERE uid=?",
                (username or "", first_name or "", now, uid),
            )
        c.commit()


def get_user(uid: int):
    with get_conn() as c:
        return c.execute("SELECT * FROM users WHERE uid=?", (uid,)).fetchone()


def update_user(uid: int, **fields):
    if not fields:
        return
    cols = ", ".join(f"{k}=?" for k in fields)
    vals = list(fields.values()) + [uid]
    with DB_LOCK, get_conn() as c:
        c.execute(f"UPDATE users SET {cols} WHERE uid=?", vals)
        c.commit()


def is_banned(uid: int) -> bool:
    u = get_user(uid)
    return bool(u and u["is_banned"])


def is_vip(uid: int) -> bool:
    u = get_user(uid)
    if not u or not u["is_vip"]:
        return False
    if not u["vip_expiry"]:
        return True
    try:
        return datetime.fromisoformat(u["vip_expiry"]) > datetime.utcnow()
    except Exception:
        return False


def get_all_users(limit=0):
    with get_conn() as c:
        q = "SELECT * FROM users"
        if limit:
            q += f" LIMIT {int(limit)}"
        return c.execute(q).fetchall()


def count_users():
    with get_conn() as c:
        return c.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"]


def count_vip():
    with get_conn() as c:
        return c.execute("SELECT COUNT(*) AS n FROM users WHERE is_vip=1").fetchone()["n"]


def count_banned():
    with get_conn() as c:
        return c.execute("SELECT COUNT(*) AS n FROM users WHERE is_banned=1").fetchone()["n"]


def count_new_today():
    today = datetime.utcnow().date().isoformat()
    with get_conn() as c:
        return c.execute(
            "SELECT COUNT(*) AS n FROM users WHERE substr(joined_at,1,10)=?",
            (today,),
        ).fetchone()["n"]


def count_active_today():
    today = datetime.utcnow().date().isoformat()
    with get_conn() as c:
        return c.execute(
            "SELECT COUNT(*) AS n FROM users WHERE substr(last_seen,1,10)=?",
            (today,),
        ).fetchone()["n"]


def ban_user(uid: int, flag: bool):
    update_user(uid, is_banned=1 if flag else 0)


def set_vip(uid: int, days: int):
    expiry = (datetime.utcnow() + timedelta(days=days)).isoformat()
    update_user(uid, is_vip=1, vip_expiry=expiry)


def remove_vip(uid: int):
    update_user(uid, is_vip=0, vip_expiry=None)


# ---------- AI USAGE ----------
def ai_reset_if_needed(uid: int):
    u = get_user(uid)
    today = datetime.utcnow().date().isoformat()
    if not u:
        return
    if not u["last_ai_reset"] or u["last_ai_reset"] != today:
        update_user(uid, ai_used_today=0, last_ai_reset=today)


def ai_remaining(uid: int) -> int:
    ai_reset_if_needed(uid)
    u = get_user(uid)
    limit = config.VIP_DAILY_AI if is_vip(uid) else config.FREE_DAILY_AI
    return max(0, limit - (u["ai_used_today"] or 0))


def ai_bump(uid: int):
    ai_reset_if_needed(uid)
    u = get_user(uid)
    update_user(uid, ai_used_today=(u["ai_used_today"] or 0) + 1)


# ---------- CONVERSATION CONTEXT ----------
import json


def get_conversation(uid: int):
    u = get_user(uid)
    try:
        return json.loads(u["conversation"] or "[]")
    except Exception:
        return []


def set_conversation(uid: int, conv: list):
    update_user(uid, conversation=json.dumps(conv[-20:]))


def clear_conversation(uid: int):
    update_user(uid, conversation="[]")


# ---------- REFERRAL ----------
def get_by_referral_code(code: str):
    with get_conn() as c:
        return c.execute(
            "SELECT * FROM users WHERE referral_code=?", (code,)
        ).fetchone()


def bind_referral(new_uid: int, referrer_uid: int):
    u = get_user(new_uid)
    if u and u["referred_by"]:
        return False
    if new_uid == referrer_uid:
        return False
    update_user(new_uid, referred_by=referrer_uid)
    r = get_user(referrer_uid)
    update_user(referrer_uid, points=(r["points"] or 0) + 10)
    with DB_LOCK, get_conn() as c:
        c.execute(
            "INSERT INTO referral_logs (referrer, referred, created_at, points) VALUES (?,?,?,?)",
            (referrer_uid, new_uid, datetime.utcnow().isoformat(), 10),
        )
        c.commit()
    return True


def referral_count(uid: int):
    with get_conn() as c:
        return c.execute(
            "SELECT COUNT(*) AS n FROM referral_logs WHERE referrer=?", (uid,)
        ).fetchone()["n"]


def leaderboard(limit=10):
    with get_conn() as c:
        return c.execute(
            "SELECT uid, first_name, points FROM users ORDER BY points DESC LIMIT ?",
            (limit,),
        ).fetchall()


# ---------- VIP CODES ----------
def create_vip_code(code: str, days: int):
    with DB_LOCK, get_conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO vip_codes (code, days, used) VALUES (?,?,0)",
            (code, days),
        )
        c.commit()


def redeem_vip_code(uid: int, code: str):
    with DB_LOCK, get_conn() as c:
        row = c.execute("SELECT * FROM vip_codes WHERE code=?", (code,)).fetchone()
        if not row or row["used"]:
            return None
        c.execute(
            "UPDATE vip_codes SET used=1, used_by=?, used_at=? WHERE code=?",
            (uid, datetime.utcnow().isoformat(), code),
        )
        c.commit()
    set_vip(uid, row["days"])
    return row["days"]


# ---------- LOGS ----------
def add_admin_log(admin_uid: int, action: str, target: str = ""):
    with DB_LOCK, get_conn() as c:
        c.execute(
            "INSERT INTO admin_logs (admin_uid, action, target, created_at) VALUES (?,?,?,?)",
            (admin_uid, action, target, datetime.utcnow().isoformat()),
        )
        c.commit()


def get_admin_logs(limit=30):
    with get_conn() as c:
        return c.execute(
            "SELECT * FROM admin_logs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()


def add_feedback(uid: int, text: str):
    with DB_LOCK, get_conn() as c:
        c.execute(
            "INSERT INTO feedback (uid, text, created_at) VALUES (?,?,?)",
            (uid, text, datetime.utcnow().isoformat()),
        )
        c.commit()


# ---------- SETTINGS (global) ----------
def get_setting(key: str, default=""):
    with get_conn() as c:
        row = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row["value"] if row else default


def set_setting(key: str, value: str):
    with DB_LOCK, get_conn() as c:
        c.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?,?)",
            (key, value),
        )
        c.commit()


def is_maintenance() -> bool:
    return get_setting("maintenance", "0") == "1"
