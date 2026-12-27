"""Точка входа веб-приложения: FastAPI, REST API и раздача фронтенда."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.app.database import init_db, BASE_DIR, UPLOAD_DIR
from backend.app.routers import band, news, events, media, auth

app = FastAPI(
    title="Веб-приложение рок-группы",
    description="REST API для сайта музыкальной рок-группы",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

app.include_router(auth.router)
app.include_router(band.router)
app.include_router(news.router)
app.include_router(events.router)
app.include_router(media.router)

# Загруженные медиаматериалы
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
# Пользовательская часть и административная панель (статика)
app.mount("/site", StaticFiles(directory=BASE_DIR / "frontend", html=True), name="site")


@app.get("/")
def root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/site/index.html")
