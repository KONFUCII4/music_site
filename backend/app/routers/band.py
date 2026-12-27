"""Роутер группы и участников (публичное чтение, админское управление)."""
from fastapi import APIRouter, Depends, HTTPException

from backend.app.auth import require_admin
from backend.app.database import get_connection
from backend.app.schemas import GroupIn, MemberIn

router = APIRouter(prefix="/api/band", tags=["Группа"])


@router.get("")
def get_band():
    conn = get_connection()
    band = conn.execute("SELECT * FROM groups LIMIT 1").fetchone()
    conn.close()
    if band is None:
        raise HTTPException(status_code=404, detail="Информация о группе не найдена")
    return dict(band)


@router.get("/members")
def get_members():
    conn = get_connection()
    band = conn.execute("SELECT id FROM groups LIMIT 1").fetchone()
    rows = []
    if band:
        rows = conn.execute(
            "SELECT * FROM members WHERE group_id = ? ORDER BY id", (band["id"],)
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.put("")
def update_band(data: GroupIn, admin=Depends(require_admin)):
    conn = get_connection()
    band = conn.execute("SELECT id FROM groups LIMIT 1").fetchone()
    if band:
        conn.execute(
            "UPDATE groups SET name=?, description=?, genre=?, founded=? WHERE id=?",
            (data.name, data.description, data.genre, data.founded, band["id"]),
        )
    else:
        conn.execute(
            "INSERT INTO groups (name, description, genre, founded) VALUES (?,?,?,?)",
            (data.name, data.description, data.genre, data.founded),
        )
    conn.commit()
    conn.close()
    return {"status": "обновлено"}


@router.post("/members")
def add_member(data: MemberIn, admin=Depends(require_admin)):
    conn = get_connection()
    band = conn.execute("SELECT id FROM groups LIMIT 1").fetchone()
    if band is None:
        conn.close()
        raise HTTPException(status_code=400, detail="Сначала заполните информацию о группе")
    cur = conn.execute(
        "INSERT INTO members (group_id, name, role, photo_path) VALUES (?,?,?,?)",
        (band["id"], data.name, data.role, data.photo_path),
    )
    conn.commit()
    member_id = cur.lastrowid
    conn.close()
    return {"id": member_id, "status": "создано"}


@router.put("/members/{member_id}")
def edit_member(member_id: int, data: MemberIn, admin=Depends(require_admin)):
    conn = get_connection()
    cur = conn.execute(
        "UPDATE members SET name=?, role=?, photo_path=? WHERE id=?",
        (data.name, data.role, data.photo_path, member_id),
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Участник не найден")
    return {"status": "обновлено"}


@router.delete("/members/{member_id}")
def remove_member(member_id: int, admin=Depends(require_admin)):
    conn = get_connection()
    cur = conn.execute("DELETE FROM members WHERE id = ?", (member_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Участник не найден")
    return {"status": "удалено"}
