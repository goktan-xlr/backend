# Sadece GitHub ile Ücretsiz Host — Mümkün mü?

**Kısa cevap:** GitHub **tek başına** backend’i host etmez (sadece repo tutar). Ama **GitHub’daki repoyu bağladığın ücretsiz servisler** var; repo’yu push’ladığında otomatik deploy olur, link ile test edersin.

---

## Seçenek 1: GitHub + Railway (ücretsiz kredi)

- Repoyu GitHub’a atıyorsun → Railway’e “Deploy from GitHub” diyorsun.
- **Ücretsiz:** Aylık ~5$ değerinde kredi veriyor; küçük bir API için genelde yeter.
- Link: `https://xxx.up.railway.app` → Bunu kullanarak test edersin.

**Adım:** Repo GitHub’da olsun → [railway.app](https://railway.app) → New Project → Deploy from GitHub repo.

---

## Seçenek 2: GitHub + Render (ücretsiz tier)

- Yine repoyu GitHub’a bağlıyorsun, Render’da **Web Service** oluşturuyorsun.
- **Ücretsiz:** Servis 15 dk kullanılmazsa uyur; ilk istekte 30–60 sn uyanır (test için sorun olmaz).
- Link: `https://xxx.onrender.com`

**Adım:** Repo GitHub’da → [render.com](https://render.com) → New → Web Service → Repo seç → Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

---

## Seçenek 3: GitHub + Fly.io (ücretsiz tier)

- Fly da GitHub repo’dan deploy alır.
- **Ücretsiz:** Küçük VM’ler için ücretsiz kotası var.
- Link: `https://xxx.fly.dev`

---

## “Sadece GitHub” ile ne yapılır?

| Ne istiyorsun? | Mümkün mü? |
|----------------|------------|
| Kodu sadece GitHub’da saklamak | Evet. |
| Backend’i **sadece** GitHub’da çalıştırıp link vermek | **Hayır.** GitHub sunucu çalıştırmaz. |
| GitHub’a push’layınca otomatik deploy + ücretsiz link | **Evet.** Yukarıdaki servislerden biri + GitHub repo. |

---

## Sadece test için (host etmeden)

- Backend’i kendi bilgisayarında çalıştırıp **[ngrok](https://ngrok.com)** ile dışarı açarsın → Geçici link alırsın, yazılımcı o linke istek atar.
- Ücretsiz; ama bilgisayarın açık ve ngrok çalışıyor olmalı.

---

## Özet

- **Sadece GitHub** = host yok, sadece kod.
- **GitHub + Railway / Render / Fly.io** = ücretsiz (veya sınırlı ücretsiz) host + test linki; repoyu push’layınca deploy olur.

En az ekstra iş için: **GitHub’a at → Railway veya Render’a bağla → çıkan linki kullan.**
