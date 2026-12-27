"""Роутер новостей: публичное чтение, админское управление."""
from fastapi import APIRouter, Depends, HTTPException

from backend.app.auth import require_admin
from backend.app.database import get_connection
from backend.app.schemas import NewsIn

router = APIRouter(prefix="/api/news", tags=["Новости"])


@router.get("")
def list_news():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM news ORDER BY published_at DESC, id DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.get("/{news_id}")
def get_one(news_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM news WHERE id = ?", (news_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Новость не найдена")
    return dict(row)


@router.post("")
def create_news(data: NewsIn, admin=Depends(require_admin)):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO news (title, text, image_path) VALUES (?,?,?)",
        (data.title, data.text, data.image_path),
    )
    conn.commit()
    news_id = cur.lastrowid
    conn.close()
    return {"id": news_id, "status": "создано"}


@router.put("/{news_id}")
def edit_news(news_id: int, data: NewsIn, admin=Depends(require_admin)):
    conn = get_connection()
    cur = conn.execute(
        "UPDATE news SET title=?, text=?, image_path=? WHERE id=?",
        (data.title, data.text, data.image_path, news_id),
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Новость не найдена")
    return {"status": "обновлено"}


@router.delete("/{news_id}")
def delete_news(news_id: int, admin=Depends(require_admin)):
    conn = get_connection()
    cur = conn.execute("DELETE FROM news WHERE id = ?", (news_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Новость не найдена")
    return {"status": "удалено"}
