"""
Flows API - TikTok + Tinder benzeri uygulama backend'i.
Swagger UI: /docs  |  ReDoc: /redoc
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import init_db
from app.api import auth, users, videos, swipe, messages, feed


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Uygulama başlangıç/bitiş."""
    settings = get_settings()
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    await init_db()
    yield
    # shutdown cleanup if needed


app = FastAPI(
    title="Flows API",
    description="""
## TikTok + Tinder Benzeri Sosyal Uygulama Backend

- **Auth**: Kayıt, giriş (JSON body). Yanıtta `access_token` döner; korumalı endpoint'lerde **Authorize** ile `Bearer <access_token>` kullanın.
- **Profiller**: Kullanıcı profili, fotoğraflar, tercihler (Tinder)
- **Videolar**: Yükleme, beğeni, yorum, takip (TikTok)
- **Eşleşme**: Sağ/sol kaydırma, match (Tinder)
- **Mesajlaşma**: Sadece eşleşen kullanıcılar arası sohbet
- **Feed**: Video akışı (for_you / following) ve keşfet
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    swagger_ui_parameters={"persistAuthorization": True},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Upload klasörünü statik dosya olarak sun (videolar/resimler için URL)
settings = get_settings()
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

# Routers
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(users.router, prefix="/api/users", tags=["Users & Profiles"])
app.include_router(videos.router, prefix="/api/videos", tags=["Videos (TikTok)"])
app.include_router(swipe.router, prefix="/api/swipe", tags=["Swipe & Match (Tinder)"])
app.include_router(messages.router, prefix="/api/messages", tags=["Messages"])
app.include_router(feed.router, prefix="/api/feed", tags=["Feed & Discovery"])


@app.get("/", include_in_schema=False)
def root():
    """Ana sayfa: Tarayıcıda açınca Swagger/ReDoc linklerini gösterir."""
    from fastapi.responses import HTMLResponse
    return HTMLResponse(
        """
        <!DOCTYPE html>
        <html>
        <head><meta charset="utf-8"><title>Flows API</title></head>
        <body style="font-family: sans-serif; max-width: 600px; margin: 2rem auto; padding: 1rem;">
        <h1>Flows API</h1>
        <p>Sunucu çalışıyor. Dokümantasyon:</p>
        <ul>
            <li><a href="/docs" style="font-size: 1.2rem;">Swagger UI (tıkla)</a> — API'yi buradan dene</li>
            <li><a href="/redoc">ReDoc</a> — Alternatif dokümantasyon</li>
            <li><a href="/openapi.json">openapi.json</a></li>
        </ul>
        <p><strong>Swagger görmek için yukarıdaki "Swagger UI" linkine tıklayın veya adres çubuğuna /docs yazın.</strong></p>
        </body>
        </html>
        """
    )
