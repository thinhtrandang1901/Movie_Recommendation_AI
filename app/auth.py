import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager

from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
LOCAL_DB_PATH = ROOT_DIR / "data" / "accounts.sqlite3"

password_hasher = PasswordHasher()


def _database_url():
    return os.getenv("DATABASE_URL", "").strip()


def _is_postgres():
    return _database_url().startswith(
        ("postgres://", "postgresql://")
    )


@contextmanager
def _connect():
    if _is_postgres():
        import psycopg
        from psycopg.rows import dict_row

        url = _database_url().replace(
            "postgres://",
            "postgresql://",
            1
        )

        conn = psycopg.connect(
            url,
            row_factory=dict_row
        )
    else:
        LOCAL_DB_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        conn = sqlite3.connect(LOCAL_DB_PATH)
        conn.row_factory = sqlite3.Row

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _placeholder():
    return "%s" if _is_postgres() else "?"


def init_database():
    if _is_postgres():
        query = """
            CREATE TABLE IF NOT EXISTS users (
                id BIGSERIAL PRIMARY KEY,
                username TEXT NOT NULL,
                username_key TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
            )
        """
    else:
        query = """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                username_key TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """

    with _connect() as conn:
        conn.execute(query)


def register_user(username, password):
    username = str(username).strip()
    username_key = username.casefold()

    if not 3 <= len(username) <= 30:
        return False, "Tên đăng nhập phải có từ 3 đến 30 ký tự."

    if not username.replace("_", "").isalnum():
        return False, "Tên đăng nhập chỉ được chứa chữ, số và dấu gạch dưới."

    if len(password) < 8:
        return False, "Mật khẩu phải có ít nhất 8 ký tự."

    password_hash = password_hasher.hash(password)
    p = _placeholder()

    try:
        with _connect() as conn:
            existing = conn.execute(
                f"SELECT id FROM users WHERE username_key = {p}",
                (username_key,)
            ).fetchone()

            if existing:
                return False, "Tên đăng nhập đã tồn tại."

            conn.execute(
                f"""
                    INSERT INTO users (
                        username,
                        username_key,
                        password_hash
                    )
                    VALUES ({p}, {p}, {p})
                """,
                (username, username_key, password_hash)
            )

        return True, "Đăng ký tài khoản thành công."

    except Exception:
        return False, "Không thể tạo tài khoản. Vui lòng thử lại."


def authenticate_user(username, password):
    username_key = str(username).strip().casefold()
    p = _placeholder()

    try:
        with _connect() as conn:
            user = conn.execute(
                f"""
                    SELECT id, username, password_hash
                    FROM users
                    WHERE username_key = {p}
                """,
                (username_key,)
            ).fetchone()

        if not user:
            return False, None

        password_hasher.verify(
            user["password_hash"],
            password
        )

        if password_hasher.check_needs_rehash(
            user["password_hash"]
        ):
            new_hash = password_hasher.hash(password)

            with _connect() as conn:
                conn.execute(
                    f"""
                        UPDATE users
                        SET password_hash = {p}
                        WHERE id = {p}
                    """,
                    (new_hash, user["id"])
                )

        return True, {
            "id": user["id"],
            "username": user["username"]
        }

    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError
    ):
        return False, None

    except Exception:
        return False, None
