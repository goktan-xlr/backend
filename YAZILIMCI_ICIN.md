# Yazılımcı İncelemesi İçin

Bu proje **Flows** backend’i (TikTok + Tinder tarzı API). Çalışıp çalışmadığını test etmek için aşağıdakiler yeterli.

---

## 1. Yazılımcıya ne verilmeli?

- **Tüm proje klasörü** (zip veya Git ile)
  - `app/`, `requirements.txt`, `README.md`, bu dosya vb. hepsi dahil
- **Bu dosya:** `YAZILIMCI_ICIN.md` (çalıştırma ve test adımları için)
- **İsteğe bağlı:** Backend’i siz deploy ettiyseniz, **Swagger ve API base URL’i** (aşağıda)

---

## 2. Swagger linki nasıl verilir?

Swagger, backend **çalışırken** şu adreste açılır:

- Yerel: **http://127.0.0.1:8000/docs**
- Aynı ağda (sizin bilgisayar IP’niz): **http://&lt;sizin-IP&gt;:8000/docs** (örn. `http://192.168.1.45:8000/docs`)
- Deploy edilmiş sunucu: **https://&lt;api-domain&gt;/docs** (örn. `https://flows-api.railway.app/docs`)

**Önemli:** Swagger sayfası sadece backend ayaktayken açılır. Yani:

- **Kodu veriyorsanız:** Yazılımcı projeyi çalıştırır, tarayıcıda `http://127.0.0.1:8000/docs` açar.
- **Siz backend’i bir sunucuda/ngrok’ta açtıysanız:** Yazılımcıya doğrudan link verirsiniz, örn.  
  `Swagger: https://abc123.ngrok-free.app/docs`  
  Böylece kodu çalıştırmadan da API’yi inceleyebilir.

**Yazılımcıya iletilebilecek örnek metin:**

> Backend’i incelemek için:
> 1. Projeyi çalıştırıp tarayıcıda **http://127.0.0.1:8000/docs** adresine gidebilirsin (Swagger).
> 2. Veya canlı API kullanacaksan: Swagger ve API base URL’i şu: **[buraya linki yazın]**.

---

## 3. Hızlı çalıştırma (inceleyen için)

```bash
cd flowsbackend
python -m venv venv
# Windows PowerShell:   venv\Scripts\activate
# Git Bash:             source venv/Scripts/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Tarayıcıda: **http://127.0.0.1:8000/docs**

Detaylı kurulum: `NASIL_CALISTIRILIR.md`

---

## 4. Ne test edilmeli?

- **POST /api/auth/register** → 200, `access_token` dönmeli
- **POST /api/auth/login** → 200, `access_token` dönmeli
- **Authorize** ile token girip **GET /api/users/me** → 200, kullanıcı bilgisi
- İsteğe bağlı: profil, feed, swipe, mesaj endpoint’leri

Tüm endpoint’ler Swagger’da listeli; oradan "Try it out" ile test edilebilir.

---

## 5. Özet

| Verilecek | Açıklama |
|-----------|----------|
| Proje klasörü (veya repo) | Tüm kaynak kod |
| Bu dosya (YAZILIMCI_ICIN.md) | Çalıştırma ve test notları |
| Swagger linki | Backend çalışıyorsa: `http://<backend-adresi>/docs` — siz deploy ettiyseniz bu linki ayrıca iletin |

README genel proje bilgisi için; inceleyen kişi için asıl adımlar bu dosyada.
