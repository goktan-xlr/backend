# Flows Backend

TikTok + Tinder tarzı sosyal uygulama için Python (FastAPI) backend. Swagger dokümantasyonu dahildir.

## Özellikler

- **Auth**: Kayıt, giriş, JWT token
- **Profiller**: Kullanıcı profili, fotoğraf galerisi, tercihler (yaş, cinsiyet, mesafe – Tinder)
- **Videolar**: Yükleme, beğeni, yorum (TikTok)
- **Swipe & Match**: Sağ/sol kaydırma, karşılıklı beğenide eşleşme (Tinder)
- **Mesajlaşma**: Sadece eşleşen kullanıcılar arası sohbet
- **Feed**: For You / Takip edilenler video akışı, takip et / bırak
- **Keşfet**: Swipe atılabilecek kullanıcı listesi

## Kurulum

```bash
# venv oluştur (py yoksa: python -m venv venv)
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
# source venv/bin/activate

pip install -r requirements.txt
```

Opsiyonel: `.env` dosyası oluşturun (`.env.example` örnek alınabilir).

## Çalıştırma

**1. Sunucuyu başlatın:**

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Windows’ta kısayol: `run.bat` veya `.\run.ps1` çalıştırabilirsiniz.

**2. Swagger’ı açın:**

- Tarayıcıda şu adresi açın: **http://127.0.0.1:8000/docs**
- Veya önce http://127.0.0.1:8000 açıp çıkan sayfadaki **"Swagger UI (tıkla)"** linkine tıklayın.

Swagger açılmıyorsa: Sunucunun çalıştığından emin olun (terminalde hata olmamalı). Aynı bilgisayarda **http://localhost:8000/docs** veya **http://127.0.0.1:8000/docs** deneyin.

- **API ana sayfa**: http://localhost:8000  
- **Swagger UI**: http://localhost:8000/docs  
- **ReDoc**: http://localhost:8000/redoc  
- **OpenAPI JSON**: http://localhost:8000/openapi.json  

## API Özeti

| Grup | Endpoint | Açıklama |
|------|----------|----------|
| Auth | `POST /api/auth/register` | Kayıt (JSON: email, username, password) |
| Auth | `POST /api/auth/login` | Giriş (JSON: username, password) → `access_token` |
| Users | `GET /api/users/me` | Giriş yapan kullanıcı |
| Users | `GET /api/users/me/profile` | Kendi profilini getir |
| Users | `PATCH /api/users/me/profile` | Profil güncelle |
| Users | `POST /api/users/me/photos` | Profil fotoğrafı yükle |
| Users | `GET /api/users/{user_id}` | Kullanıcı bilgisi |
| Users | `GET /api/users/{user_id}/profile` | Kullanıcı profili |
| Videos | `GET /api/videos` | Video listesi (opsiyonel: `user_id`) |
| Videos | `POST /api/videos/upload` | Video yükle (multipart: file, caption, duration_seconds) |
| Videos | `GET /api/videos/{video_id}` | Video detay (view sayacı artar) |
| Videos | `POST /api/videos/{video_id}/like` | Beğen / beğeniyi kaldır |
| Videos | `POST /api/videos/{video_id}/comments` | Yorum ekle |
| Videos | `GET /api/videos/{video_id}/comments` | Yorum listesi |
| Swipe | `POST /api/swipe/` | Swipe at (body: `swiped_user_id`, `direction`: left/right) |
| Swipe | `GET /api/swipe/matches` | Eşleşme listesi |
| Swipe | `GET /api/swipe/discover` | Keşfet (swipe atılacak kullanıcılar) |
| Messages | `POST /api/messages/` | Mesaj gönder (body: receiver_id, text) |
| Messages | `GET /api/messages/with/{user_id}` | Sohbet geçmişi |
| Messages | `GET /api/messages/chats` | Sohbet listesi (ChatSummary) |
| Feed | `GET /api/feed/videos` | Video feed (`feed_type`: for_you veya following) |
| Feed | `POST /api/feed/follow/{user_id}` | Takip et |
| Feed | `DELETE /api/feed/follow/{user_id}` | Takibi bırak |

**Yetkilendirme:** Korunan endpoint'lerde `Authorization: Bearer <access_token>` header'ı gerekir. Token, login veya register yanıtındaki `access_token` alanından alınır. Swagger'da **Authorize** ile Bearer token girin.

## Veritabanı

Varsayılan: SQLite (`./flows.db`). İlk çalıştırmada tablolar otomatik oluşturulur.

PostgreSQL için `DATABASE_URL=postgresql+asyncpg://...` ve `pip install asyncpg` kullanabilirsiniz.

## Lisans

MIT
