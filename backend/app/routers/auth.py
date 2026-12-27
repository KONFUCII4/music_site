"""Роутер авторизации администратора."""
from fastapi import APIRouter, Depends, HTTPException, Header

from backend.app.auth import (
    get_admin, verify_password, create_session, delete_session, hash_password,
    require_admin,
)
from backend.app.database import get_connection
from backend.app.schemas import LoginIn, ChangePasswordIn

router = APIRouter(prefix="/api/auth", tags=["Авторизация"])


@router.post("/login")
def login(data: LoginIn):
    conn = get_connection()
    admin = get_admin(conn, data.username)
    if admin is None or not verify_password(data.password, admin["password_hash"], admin["salt"]):
        conn.close()
        raise HTTPException(status_code=401, detail="Неверное имя пользователя или пароль")
    token = create_session(conn, admin["id"])
    conn.close()
    return {"token": token, "username": admin["username"]}


@router.post("/logout")
def logout(x_token: str = Header(default="", alias="X-Token")):
    conn = get_connection()
    delete_session(conn, x_token)
    conn.close()
    return {"status": "выход выполнен"}


@router.get("/me")
def me(admin=Depends(require_admin)):
    return admin


@router.put("/password")
def change_password(data: ChangePasswordIn, admin=Depends(require_admin)):
    conn = get_connection()
    row = get_admin(conn, admin["username"])
    if not verify_password(data.old_password, row["password_hash"], row["salt"]):
        conn.close()
        raise HTTPException(status_code=400, detail="Неверный текущий пароль")
    import secrets
    new_salt = secrets.token_hex(16)
    conn.execute(
        "UPDATE admins SET password_hash=?, salt=? WHERE id=?",
        (hash_password(data.new_password, new_salt), new_salt, admin["id"]),
    )
    conn.commit()
    conn.close()
    return {"status": "пароль изменён"}
