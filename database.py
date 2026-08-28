"""
TimeBucks Bot - Database Layer
================================
Uses SQLite to store:
  - users       : Telegram users (id, username, balance, join_date, banned)
  - referrals   : Who referred whom
  - withdrawals : Withdrawal requests (user, amount, number, screenshot, status)
  - transactions: CPAlead postback earnings log
"""

import sqlite3
import threading
from datetime import datetime
from . import config

_lock = threading.Lock()


def _get_conn():
    conn = sqlite3.connect(config.DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


_conn = _get_conn()


def init_db():
    """Create all required tables if they don't exist."""
    with _lock:
        c = _conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id      INTEGER PRIMARY KEY,
                username     TEXT,
                first_name   TEXT,
                balance      REAL DEFAULT 0,
                joined_date  TEXT,
                is_banned    INTEGER DEFAULT 0,
                referred_by  INTEGER
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS withdrawals (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id      INTEGER,
                amount       REAL,
                phone_number TEXT,
                user_mention TEXT,
                screenshot_id TEXT,
                status       TEXT DEFAULT 'pending',
                created_at   TEXT
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id      INTEGER,
                amount       REAL,
                campaign_id  TEXT,
                sub_id       TEXT,
                payout       REAL,
                created_at   TEXT
            )
            """
        )
        _conn.commit()


# ---------------------------------------------------------------------------
# USER FUNCTIONS
# ---------------------------------------------------------------------------
def add_user(user_id: int, username: str, first_name: str, referred_by: int = None):
    """Insert a new user if not already present. Returns True if new."""
    with _lock:
        c = _conn.cursor()
        c.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        if c.fetchone():
            # update username in case it changed
            c.execute(
                "UPDATE users SET username = ?, first_name = ? WHERE user_id = ?",
                (username, first_name, user_id),
            )
            _conn.commit()
            return False
        c.execute(
            "INSERT INTO users (user_id, username, first_name, joined_date, referred_by) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, username, first_name, datetime.utcnow().isoformat(), referred_by),
        )
        _conn.commit()
        return True


def get_user(user_id: int):
    with _lock:
        c = _conn.cursor()
        c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        return c.fetchone()


def is_banned(user_id: int) -> bool:
    u = get_user(user_id)
    return bool(u and u["is_banned"])


def ban_user(user_id: int):
    with _lock:
        _conn.execute("UPDATE users SET is_banned = 1 WHERE user_id = ?", (user_id,))
        _conn.commit()


def unban_user(user_id: int):
    with _lock:
        _conn.execute("UPDATE users SET is_banned = 0 WHERE user_id = ?", (user_id,))
        _conn.commit()


def get_balance(user_id: int) -> float:
    u = get_user(user_id)
    return float(u["balance"]) if u else 0.0


def add_balance(user_id: int, amount: float):
    with _lock:
        _conn.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
            (amount, user_id),
        )
        _conn.commit()


def deduct_balance(user_id: int, amount: float) -> bool:
    with _lock:
        c = _conn.cursor()
        c.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
        row = c.fetchone()
        if not row or row["balance"] < amount:
            return False
        _conn.execute(
            "UPDATE users SET balance = balance - ? WHERE user_id = ?",
            (amount, user_id),
        )
        _conn.commit()
        return True


def count_users() -> int:
    with _lock:
        c = _conn.cursor()
        c.execute("SELECT COUNT(*) AS n FROM users")
        return c.fetchone()["n"]


def list_users():
    with _lock:
        c = _conn.cursor()
        c.execute("SELECT user_id, username, balance, is_banned FROM users")
        return c.fetchall()


# ---------------------------------------------------------------------------
# REFERRAL FUNCTIONS
# ---------------------------------------------------------------------------
def set_referrer(user_id: int, referrer_id: int):
    """Attach a referrer to a user (only if the user has no referrer yet)."""
    with _lock:
        c = _conn.cursor()
        c.execute("SELECT referred_by FROM users WHERE user_id = ?", (user_id,))
        row = c.fetchone()
        if row and row["referred_by"] is None and referrer_id != user_id:
            c.execute(
                "UPDATE users SET referred_by = ? WHERE user_id = ?",
                (referrer_id, user_id),
            )
            _conn.commit()


def get_referrer(user_id: int):
    u = get_user(user_id)
    return u["referred_by"] if u else None


def count_referrals(user_id: int) -> int:
    with _lock:
        c = _conn.cursor()
        c.execute(
            "SELECT COUNT(*) AS n FROM users WHERE referred_by = ?", (user_id,)
        )
        return c.fetchone()["n"]


def list_referrals(user_id: int):
    with _lock:
        c = _conn.cursor()
        c.execute(
            "SELECT user_id, username, joined_date FROM users WHERE referred_by = ?",
            (user_id,),
        )
        return c.fetchall()


# ---------------------------------------------------------------------------
# WITHDRAWAL FUNCTIONS
# ---------------------------------------------------------------------------
def create_withdrawal(user_id: int, amount: float, phone_number: str,
                      user_mention: str, screenshot_id: str) -> int:
    with _lock:
        c = _conn.cursor()
        c.execute(
            "INSERT INTO withdrawals (user_id, amount, phone_number, user_mention, "
            "screenshot_id, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, amount, phone_number, user_mention, screenshot_id,
             datetime.utcnow().isoformat()),
        )
        _conn.commit()
        return c.lastrowid


def get_withdrawal(wid: int):
    with _lock:
        c = _conn.cursor()
        c.execute("SELECT * FROM withdrawals WHERE id = ?", (wid,))
        return c.fetchone()


def pending_withdrawals():
    with _lock:
        c = _conn.cursor()
        c.execute("SELECT * FROM withdrawals WHERE status = 'pending' ORDER BY id DESC")
        return c.fetchall()


def update_withdrawal_status(wid: int, status: str):
    with _lock:
        _conn.execute(
            "UPDATE withdrawals SET status = ? WHERE id = ?", (status, wid)
        )
        _conn.commit()


# ---------------------------------------------------------------------------
# TRANSACTION / POSTBACK
# ---------------------------------------------------------------------------
def log_transaction(user_id: int, amount: float, campaign_id: str,
                    sub_id: str, payout: float):
    with _lock:
        _conn.execute(
            "INSERT INTO transactions (user_id, amount, campaign_id, sub_id, payout, "
            "created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, amount, campaign_id, sub_id, payout,
             datetime.utcnow().isoformat()),
        )
        _conn.commit()


# Initialize tables on import
init_db()
