"""Роутер медиаматериалов: загрузка, скачивание и удаление файлов."""
import re
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse

from backend.app.auth import require_admin
from backend.app.database import get_connection, UPLOAD_DIR
from backend.app.schemas import MediaMetaIn

router = APIRouter(prefix="/api/media", tags=["Медиа"])

ALLOWED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp",
    ".mp3", ".wav", ".ogg", ".flac",
    ".mp4", ".webm", ".mkv", ".mov",
}


@router.get("")
def list_media():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM media ORDER BY uploaded_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.post("")
def upload_media(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: str = Form(""),
    kind: str = Form(...),
    admin=Depends(require_admin),
):
    if kind not in ("фото", "аудио", "видео"):
        raise HTTPException(status_code=400, detail="Неизвестный тип медиаматериала")
    original = Path(file.filename or "file").name
    ext = Path(original).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Недопустимый формат файла")
    safe_name = f"{uuid.uuid4().hex}{ext}"
    dest = UPLOAD_DIR / safe_name
    with dest.open("wb") as out:
        while chunk := file.file.read(1024 * 1024):
            out.write(chunk)
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO media (title, description, kind, filename, stored_path) "
        "VALUES (?,?,?,?,?)",
        (title, description, kind, original, str(dest.relative_to(UPLOAD_DIR.parent))),
    )
    conn.commit()
    media_id = cur.lastrowid
    conn.close()
    return {"id": media_id, "status": "загружено"}


@router.get("/{media_id}/file")
def download_media(media_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM media WHERE id = ?", (media_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Файл не найден")
    path = UPLOAD_DIR.parent / row["stored_path"]
    if not path.exists():
        raise HTTPException(status_code=404, detail="Файл отсутствует на сервере")
    return FileResponse(path, filename=row["filename"])


@router.delete("/{media_id}")
def delete_media(media_id: int, admin=Depends(require_admin)):
    conn = get_connection()
    row = conn.execute("SELECT * FROM media WHERE id = ?", (media_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Медиаматериал не найден")
    conn.execute("DELETE FROM media WHERE id = ?", (media_id,))
    conn.commit()
    conn.close()
    path = UPLOAD_DIR.parent / row["stored_path"]
    if path.exists():
        path.unlink()
    return {"status": "удалено"}
