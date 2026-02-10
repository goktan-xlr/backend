# Backend’i Canlıya Alma — Adım Adım

Yazılımcının istek atacağı **tek bir link** (base URL) almak için backend’i canlıya alman gerekiyor. Aşağıda en kolay yöntemler var.

---

## Yöntem 1: Railway ile canlıya almak (önerilen, ücretsiz başlangıç)

Railway’de projeyi ayağa kaldırırsın; sana `https://xxx.up.railway.app` gibi bir link verir. Yazılımcı tüm istekleri bu linke atar.

### Adım 1: GitHub’a projeyi at

1. [github.com](https://github.com) → giriş yap, **New repository** oluştur (örn. `flowsbackend`).
2. Projeyi bu repo’ya bağla:
   - Bilgisayarında `flowsbackend` klasöründe terminal aç.
   - Sırayla:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/KULLANICI_ADIN/flowsbackend.git
   git push -u origin main
   ```
   (`KULLANICI_ADIN` yerine kendi GitHub kullanıcı adını yaz.)

### Adım 2: Railway hesabı ve proje

1. [railway.app](https://railway.app) → **Login** → **Login with GitHub**.
2. **New Project** → **Deploy from GitHub repo**.
3. Repo’yu seç: `flowsbackend` (veya verdiğin isim).
4. **Deploy now** / **Add variables** kısmına geç.

### Adım 3: Ortam değişkenleri (Railway’de)

Proje açıldıktan sonra **Variables** sekmesine gir. Şunları ekle:

| Name | Value |
|------|--------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./flows.db` (veya Railway’in verdiği PostgreSQL URL’i kullanabilirsin; o zaman aşağıdaki nota bak) |
| `SECRET_KEY` | Uzun rastgele bir metin (örn. 32+ karakter) |

Not: Railway’de SQLite kalıcı olmayabilir; kalıcı veri istersen **PostgreSQL** ekle (Railway’de Add Plugin → PostgreSQL) ve `DATABASE_URL` olarak verilen adresi yapıştır. O zaman `requirements.txt`’e `asyncpg` ekleyip DB URL’ini `postgresql+asyncpg://...` yapman gerekir (istersen sonra detay veririm).

### Adım 4: Başlangıç komutunu ayarla

Railway’de **Settings** → **Deploy** bölümünde:

- **Build Command:** boş bırakabilirsin veya `pip install -r requirements.txt`
- **Start Command:**  
  `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

(Port’u Railway kendisi verir; `$PORT` kullan.)

### Adım 5: Deploy ve domain

1. **Deploy** tetiklenir; birkaç dakika bekle.
2. **Settings** → **Networking** → **Generate Domain**.
3. Çıkan adres örn: `flowsbackend-production-xxxx.up.railway.app`.

**Yazılımcıya vereceğin link:**

- **Base URL (API):**  
  `https://flowsbackend-production-xxxx.up.railway.app`  
  (kendi üretilen domain’inle değiştir.)
- **Swagger:**  
  `https://flowsbackend-production-xxxx.up.railway.app/docs`

Yazılımcı tüm istekleri `https://...railway.app` adresine atar; örn. login:  
`POST https://...railway.app/api/auth/login`.

---

## Yöntem 2: Render ile canlıya almak

1. [render.com](https://render.com) → **Get started** → GitHub ile giriş.
2. **New** → **Web Service**.
3. Repo’yu bağla (önce projeyi GitHub’a atmış olmalısın).
4. Ayarlar:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Environment:** `SECRET_KEY` ve gerekirse `DATABASE_URL` ekle.
5. **Create Web Service** → deploy bitsin.
6. **Settings** → **Custom domain** veya otomatik verilen URL (örn. `https://flowsbackend.onrender.com`).

**Yazılımcıya vereceğin:**

- Base URL: `https://flowsbackend.onrender.com` (kendi servis adresin)
- Swagger: `https://flowsbackend.onrender.com/docs`

---

## Yöntem 3: Sadece test için — ngrok (geçici link)

Canlıya “gerçek” almadan, kendi bilgisayarında çalışan backend’i internete açmak için:

1. [ngrok.com](https://ngrok.com) → hesap aç, indir.
2. Bilgisayarında backend’i çalıştır:  
   `python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
3. Başka bir terminalde: `ngrok http 8000`
4. Çıkan **Forwarding** adresi (örn. `https://abc123.ngrok-free.app`) = geçici base URL.

**Yazılımcıya vereceğin:**

- Base URL: `https://abc123.ngrok-free.app`
- Swagger: `https://abc123.ngrok-free.app/docs`

Not: Bilgisayarın kapalı veya ngrok kapatılırsa link çalışmaz; ücretsiz planda her açılışta adres değişebilir. Sadece test için uygun.

---

## Özet: Yazılımcıya ne söyleyeceksin?

Canlıya aldıktan sonra tek mesajda şunu yazabilirsin:

- **API Base URL:** `https://senin-uygulama-adresi.com` (kendi linkinle değiştir)  
  (Sonunda `/api` veya `/docs` ekleme; sadece kök adres.)
- **Swagger (dokümantasyon):** `https://senin-uygulama-adresi.com/docs`
- Açıklama: “Tüm istekleri bu base URL’e at. Örnek: `POST https://senin-uygulama-adresi.com/api/auth/login`”

Yazılımcı Flutter’da (veya başka client’ta) sadece bu base URL’i değişken olarak koyup tüm endpoint’lere bu adres üzerinden istek atar.
