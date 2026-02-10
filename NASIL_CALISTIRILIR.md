# Flows API — Nasıl Çalıştırılır ve Test Edilir

## Adım 1: Terminali Aç

- **Cursor / VS Code** içinde: `Terminal` → `New Terminal` (veya `` Ctrl+` ``)
- Veya **Windows**: `Win + R` → `cmd` yaz → Enter  
- Proje klasörüne geç:
  - **PowerShell / CMD:** `cd C:\Users\User\Desktop\flowsbackend`
  - **Git Bash:** `cd ~/Desktop/flowsbackend` veya `cd /c/Users/User/Desktop/flowsbackend`

---

## Adım 2: Sanal Ortam (venv) Oluştur ve Aç

İlk kez yapıyorsan (aşağıdakilerden **biri**ni dene — hangisi çalışıyorsa onu kullan):

```bash
python -m venv venv
```

Çalışmazsa: `py -m venv venv` veya `python3 -m venv venv` dene.

Her seferinde sunucuyu çalıştırmadan önce sanal ortamı **aktif et**:

- **PowerShell / CMD:**
  ```bash
  venv\Scripts\activate
  ```
- **Git Bash:**
  ```bash
  source venv/Scripts/activate
  ```

Başarılı olunca satırın başında `(venv)` görünür.

---

## Adım 3: Bağımlılıkları Yükle

İlk kez (veya `requirements.txt` değiştiyse):

```bash
pip install -r requirements.txt
```

---

## Adım 4: Sunucuyu Başlat

Şunu yaz ve Enter’a bas (**python -m** kullan — böylece "uvicorn: command not found" hatası olmaz):

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Görmen gereken çıktı:**
- `Uvicorn running on http://0.0.0.0:8000`
- `Application startup complete`

Bu aşamada sunucu **açık** demektir. Terminali kapatma; kapatırsan sunucu durur.

---

## Adım 5: Tarayıcıda Aç

1. Tarayıcıyı aç (Chrome, Edge, Firefox vb.).
2. Adres çubuğuna yaz:
   ```
   http://127.0.0.1:8000/docs
   ```
3. Enter’a bas.

**Swagger** sayfası açılıyorsa her şey çalışıyor demektir.

- İstersen önce **http://127.0.0.1:8000** açıp oradaki **"Swagger UI (tıkla)"** linkine de tıklayabilirsin.

---

## Adım 6: API’yi Test Et

### 6.1 Kayıt (Register)

1. Swagger’da **Auth** bölümünü aç.
2. **POST /api/auth/register** satırına tıkla.
3. **Try it out**’a bas.
4. Request body’yi şöyle doldur:
   ```json
   {
     "email": "test@test.com",
     "username": "testuser",
     "password": "123456"
   }
   ```
5. **Execute**’a bas.

**Beklenen:** `200` döner, yanıtta `access_token` görünür. Bu token’ı kopyala (ileride kullanacağız).

### 6.2 Giriş (Login)

1. **POST /api/auth/login**’e tıkla.
2. **Try it out** → body:
   ```json
   {
     "username": "testuser",
     "password": "123456"
   }
   ```
3. **Execute**.

Yine `200` ve `access_token` dönmeli.

### 6.3 Korunan Bir Endpoint’i Denemek (Token ile)

1. Swagger sayfasının **üstünde** **Authorize** (kilit ikonu) butonuna tıkla.
2. **Value** kutusuna sadece token’ı yapıştır (Bearer yazmana gerek yok, kutu zaten Bearer için).
   - Örnek: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`
3. **Authorize** → **Close**.
4. **GET /api/users/me**’ye tıkla → **Try it out** → **Execute**.

**Beklenen:** `200` ve az önce kaydettiğin kullanıcı bilgisi (id, email, username vb.) döner.

Bu üç test (kayıt, giriş, /me) başarılıysa backend çalışıyor demektir.

---

## Özet Komutlar (Sırayla)

**PowerShell / CMD:**
```bash
cd C:\Users\User\Desktop\flowsbackend
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Git Bash (MINGW64):**
```bash
cd ~/Desktop/flowsbackend
source venv/Scripts/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Sonra tarayıcıda: **http://127.0.0.1:8000/docs**

---

## Sık Karşılaşılan Durumlar

| Durum | Ne yapmalı? |
|--------|--------------|
| **`py` bulunamadı** | `python -m venv venv` kullan. Olmazsa `python3 -m venv venv` dene. Python hiç yoksa: [python.org](https://www.python.org/downloads/) → indir, kurarken **"Add Python to PATH"** işaretle. |
| `python` de bulunamadı | Bilgisayara Python kur: [python.org/downloads](https://www.python.org/downloads/). Kurulumda **"Add Python to PATH"** kutusunu işaretle, sonra terminali kapatıp tekrar aç. |
| `pip install` hata veriyor | `python -m pip install -r requirements.txt` dene. |
| **pydantic-core / metadata-generation-failed** | Python 3.13 kullanıyorsan bu hata çıkabilir. Önce: `python -m pip install --upgrade pip setuptools wheel` yap, sonra tekrar `pip install -r requirements.txt`. Olmazsa Python 3.11 veya 3.12 kur (python.org) ve o sürümle venv oluştur. |
| **uvicorn: command not found** | `uvicorn` yerine şunu kullan: `python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000` |
| Sayfa açılmıyor / Bağlantı reddedildi | Sunucuyu başlattın mı? Terminalde `Uvicorn running...` yazıyor mu? |
| Swagger boş veya hata | Sayfayı yenile (F5). Sunucuyu durdurup tekrar `uvicorn` komutuyla başlat. |
| Sunucuyu durdurmak | Terminalde **Ctrl+C** bas. |

Bu adımlarla sunucuyu açıp test edebilirsin. Takıldığın yeri yazarsan oraya göre netleştiririz.
