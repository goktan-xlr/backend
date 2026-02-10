# Canlıya Ben Alıyorum — Adım Adım

Backend’i sen canlıya alacaksın. Aşağıdaki sırayı takip et; en sonda yazılımcıya vereceğin link çıkacak.

---

## 1. GitHub’da repo oluştur

1. [github.com](https://github.com) → giriş yap.
2. Sağ üst **+** → **New repository**.
3. Repository name: `flowsbackend` (veya istediğin isim).
4. **Create repository** (içini boş bırak).

---

## 2. Projeyi bilgisayarından GitHub’a gönder

Proje klasöründe terminal aç (`flowsbackend` içinde ol):

**Git Bash / terminal:**
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/KULLANICI_ADIN/flowsbackend.git
git push -u origin main
```

- `KULLANICI_ADIN` yerine kendi GitHub kullanıcı adını yaz.
- Şifre istenirse: GitHub’da **Settings → Developer settings → Personal access tokens** ile token oluşturup onu kullan (veya SSH anahtarı kullanıyorsan SSH URL’i kullan).

---

## 3. Railway’e gir ve projeyi bağla

1. [railway.app](https://railway.app) → **Login** → **Login with GitHub** (GitHub ile giriş).
2. **New Project**.
3. **Deploy from GitHub repo** seç.
4. Repo listesinden **flowsbackend** (veya verdiğin isim) seç.
5. **Deploy** / kurulum başlasın.

---

## 4. Railway’de ayarlar

### 4.1 Değişken (variable) ekle

- Açılan projede servise tıkla (veya **Variables** sekmesi).
- **Variables** → **Add Variable** veya **Raw Editor**.
- Ekle:
  - **SECRET_KEY** = Uzun rastgele bir metin (örn. `benimGizliAnahtarım123xyz456` veya [randomkeygen.com](https://randomkeygen.com) ile üret).

### 4.2 Domain (link) oluştur

- **Settings** (veya servis ayarları) → **Networking** bölümü.
- **Generate Domain** veya **Public Networking** aç.
- Sana bir adres verilir, örn: `flowsbackend-production-a1b2.up.railway.app`.

Bu adres = **canlı API linkin**.

---

## 5. Deploy’un bitmesini bekle

- **Deployments** sekmesinde build ve deploy loglarını izle.
- Hata yoksa birkaç dakika içinde **Success** görünür.
- Tarayıcıda şunu aç: `https://SENIN_DOMAIN.up.railway.app/docs`  
  Swagger sayfası açılıyorsa canlıya almışsın demektir.

---

## 6. Yazılımcıya ne vereceksin?

Şu iki linki yazılımcıya at (kendi domain’inle değiştir):

- **API Base URL (istek atılacak adres):**  
  `https://SENIN_DOMAIN.up.railway.app`
- **Swagger:**  
  `https://SENIN_DOMAIN.up.railway.app/docs`

Örnek mesaj:
```
Backend canlıda. İstek atacağın link:
https://flowsbackend-production-xxxx.up.railway.app
Swagger: https://flowsbackend-production-xxxx.up.railway.app/docs
```

---

## Sorun çıkarsa

- **Build hatası:** Railway genelde `requirements.txt` ve `Procfile` kullanır; projede bunlar var.
- **500 / uygulama hatası:** `SECRET_KEY` eklediğinden emin ol.
- **Domain açılmıyor:** Deploy’un **Success** olduğunu kontrol et; 1–2 dakika bekle.

Bu adımları tamamladığında canlıya almış olacaksın; yazılımcı da bu linke istek atacak.
