"""Авторизация и разграничение прав доступа."""
import hashlib
import secrets
import sqlite3

from fastapi import Depends, Header, HTTPException

from backend.app.database import get_connection


def hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 100_000
    ).hex()


def verify_password(password: str, password_hash: str, salt: str) -> bool:
    return secrets.compare_digest(hash_password(password, salt), password_hash)


def create_session(conn: sqlite3.Connection, admin_id: int) -> str:
    token = secrets.token_hex(32)
    conn.execute(
        "INSERT INTO sessions (token, admin_id) VALUES (?, ?)", (token, admin_id)
    )
    conn.commit()
    return token


def delete_session(conn: sqlite3.Connection, token: str) -> None:
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()


def get_admin(conn: sqlite3.Connection, username: str):
    return conn.execute(
        "SELECT * FROM admins WHERE username = ?", (username,)
    ).fetchone()


def require_admin(x_token: str = Header(default="", alias="X-Token")):
    """Зависимость FastAPI: доступ только для авторизованных администраторов."""
    conn = get_connection()
    row = conn.execute(
        "SELECT admins.id AS id, admins.username AS username "
        "FROM sessions JOIN admins ON admins.id = sessions.admin_id "
        "WHERE sessions.token = ?",
        (x_token,),
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=401, detail="Требуется авторизация администратора")
    return dict(row)
