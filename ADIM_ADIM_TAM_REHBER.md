# GitHub Sonrası — Adım Adım Tam Rehber

Repo'yu GitHub'da oluşturdun. Şimdi sırayla: (1) projeyi GitHub'a yükleyeceğiz, (2) Railway'de canlıya alacağız, (3) linki alacağız.

---

# BÖLÜM 1: Projeyi GitHub'a Yüklemek

Bilgisayarındaki `flowsbackend` klasöründeki tüm dosyaları GitHub'daki repoya göndereceğiz.

---

## Adım 1.1: Git’in yüklü olup olmadığını kontrol et

1. **Cursor** veya **VS Code** aç.
2. Üst menüden **Terminal** → **New Terminal** (veya kısayol: Ctrl + `).
3. Aşağıdaki komutu **aynen** yazıp Enter’a bas:

```bash
git --version
```

- **Eğer** bir şey yazıp “git version 2.x.x” gibi bir satır geldiyse → Git kurulu, **Adım 1.2**’ye geç.
- **Eğer** “command not found” veya “tanınmadı” gibi bir hata geldiyse → Önce Git kur:
  - [git-scm.com/download/win](https://git-scm.com/download/win) → İndir, kur (hepsinde “Next” diyebilirsin).
  - Kurduktan sonra terminali **kapat**, tekrar aç ve `git --version` yaz.

---

## Adım 1.2: Proje klasörüne git

Terminalde şunu yazıp Enter’a bas (kendi kullanıcı adın ve masaüstü yolun farklıysa ona göre değiştir):

**Windows CMD / PowerShell için:**
```bash
cd C:\Users\User\Desktop\flowsbackend
```

**Git Bash kullanıyorsan:**
```bash
cd ~/Desktop/flowsbackend
```

- Eğer zaten Cursor’u `flowsbackend` klasörünü açarak kullandıysan, terminal muhtemelen bu klasörde açılmış olur. Yine de `cd` komutunu çalıştırman iyi olur.
- Başarılı olunca satırın sonunda yol görünür, örn: `...\flowsbackend>` veya `user@... flowsbackend $`.

---

## Adım 1.3: Bu klasörü “git projesi” yap

Sırayla **her satırı** yazıp Enter’a bas (tek seferde hepsini değil, satır satır):

```bash
git init
```

Ne işe yarar: Bu klasörü Git’in takip ettiği bir proje yapar.

---

```bash
git add .
```

Ne işe yarar: Klasördeki tüm dosyaları “bir dahaki gönderimde gidecekler” listesine ekler. Nokta (.) = tüm dosyalar.

---

```bash
git commit -m "Ilk yukleme"
```

Ne işe yarar: Bu dosyaları “ilk paket” gibi kaydeder. Tırnak içindeki metni istersen “Backend projesi” gibi değiştirebilirsin.

---

## Adım 1.4: GitHub’daki reponun adresini bul

1. Tarayıcıda [github.com](https://github.com) aç, giriş yap.
2. Sağ üstten profil resmine tıkla → **Your repositories**.
3. Az önce oluşturduğun repoya tıkla (örn. `flowsbackend`).
4. Yeşil **Code** butonuna tıkla.
5. **HTTPS** seçili olsun; alttaki adres kopyalansın. Örnek:
   `https://github.com/KULLANICI_ADIN/flowsbackend.git`
   (KULLANICI_ADIN yerine senin kullanıcı adın olacak.)

Bu adresi kopyala; bir sonraki adımda kullanacağız.

---

## Adım 1.5: GitHub’ı “uzak adres” olarak ekle

Terminalde (yine `flowsbackend` klasöründeyken) şunu yaz; **KENDİ ADRESİNİ** yapıştır (az önce kopyaladığın):

```bash
git remote add origin BURAYA_GITHUB_ADRESINI_YAPISTIR
```

Örnek (kendi kullanıcı adınla değiştir):
```bash
git remote add origin https://github.com/KULLANICI_ADIN/flowsbackend.git
```

Ne işe yarar: “origin” = GitHub’daki o repo. Bir dahaki adımda “push” dediğimizde kod oraya gidecek.

---

## Adım 1.6: Ana dalı “main” yap ve GitHub’a gönder

Sırayla:

```bash
git branch -M main
```

Sonra:

```bash
git push -u origin main
```

- **Eğer** şifre veya kullanıcı adı isterse:
  - GitHub artık şifreyle push’a izin vermiyor. **Personal Access Token** kullanman gerekir:
    1. GitHub → Sağ üst profil → **Settings**.
    2. Sol menü en altta **Developer settings**.
    3. **Personal access tokens** → **Tokens (classic)**.
    4. **Generate new token (classic)**. İsim ver (örn. “flows”), süre seç, **repo** kutusunu işaretle.
    5. **Generate token** → Çıkan token’ı **bir yere kopyala** (bir daha gösterilmez).
  - `git push -u origin main` dediğinde:
    - Username: GitHub kullanıcı adın
    - Password: Bu token’ı yapıştır (normal şifren değil).

- **Eğer** “Everything up-to-date” veya “branch main set up to track” gibi bir şey görürsen → Başarılı, kod GitHub’da.

GitHub’da repoya girip dosyaların (app, requirements.txt vb.) göründüğünü kontrol et.

---

# BÖLÜM 2: Railway’de Canlıya Almak

GitHub’daki bu repoyu Railway’e bağlayıp “çalışan bir site” yapacağız; sana bir link verecek.

---

## Adım 2.1: Railway’e giriş

1. Tarayıcıda [railway.app](https://railway.app) aç.
2. **Login** → **Login with GitHub**.
3. Açılan pencerede **Authorize Railway** (veya benzeri) de → GitHub ile giriş tamamlanır.

---

## Adım 2.2: Yeni proje ve GitHub repo seçimi

1. **New Project** (veya “Start a new project”) butonuna tıkla.
2. “What do you want to deploy?” gibi bir ekranda:
   - **Deploy from GitHub repo** seçeneğini seç.
3. “Configure GitHub App” veya repo listesi çıkarsa **Configure** / **Install** de, repoları göster.
4. Listeden **flowsbackend** (veya repona verdiğin isim) reponun yanındaki **Deploy** / **Select** benzeri butona tıkla.
5. Railway projeyi çekmeye ve kurmaya başlar; bir süre “Building” / “Deploying” görürsün.

---

## Adım 2.3: Gerekli ayarı ekle (SECRET_KEY)

1. Açılan projede ortada veya solda **flowsbackend** (veya servis adı) kartına tıkla.
2. Üstte **Variables** sekmesine gir (veya **Settings** içinde **Variables**).
3. **Add Variable** veya **New Variable**:
   - **Name (isim):** `SECRET_KEY` (tam böyle, büyük harfle).
   - **Value (değer):** Uzun rastgele bir metin. Örnek: `flowsGizliAnahtar2024xyz123abc`  
     İstersen [randomkeygen.com](https://randomkeygen.com) gibi bir siteden “Code” kopyalayıp yapıştırabilirsin.
4. Kaydet (Save). Deploy tekrar çalışabilir; bitmesini bekle.

---

## Adım 2.4: Dış dünyaya açık link (domain) oluştur

1. Aynı serviste **Settings** (veya **Networking**) bölümüne gir.
2. **Networking** / **Public Networking** / **Generate Domain** gibi bir buton ara.
3. **Generate Domain** (veya benzeri) tıkla.
4. Bir adres üretilir, örn: `flowsbackend-production-a1b2c3.up.railway.app`  
   Bu adres = **canlı backend’in**. Bunu kopyala.

---

## Adım 2.5: Başlangıç komutunun doğru olduğundan emin ol

Projede **Procfile** var; Railway bunu kullanır. Eğer deploy hata verirse:

1. Serviste **Settings** → **Deploy** / **Build & Deploy** kısmına bak.
2. **Start Command** (başlatma komutu) şöyle olmalı:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
   Boşsa veya farklıysa bu satırı yaz / düzelt, kaydet. Deploy yeniden başlar.

---

## Adım 2.6: Deploy’un bitmesini bekle

- **Deployments** sekmesinde durum **Success** (yeşil) olana kadar bekle.
- Bazen 2–5 dakika sürebilir. Hata varsa kırmızı uyarı çıkar; çoğu zaman **Variables**’ta `SECRET_KEY` eklemek veya **Start Command**’ı düzeltmek yeterli.

---

# BÖLÜM 3: Test Etmek ve Linki Kullanmak

## Adım 3.1: Swagger’ı aç

Tarayıcıda şunu aç (kendi domain’ini yaz):

```
https://SENIN_RAILWAY_DOMAIN.up.railway.app/docs
```

Örnek:
```
https://flowsbackend-production-a1b2c3.up.railway.app/docs
```

- **Eğer** sayfa açılıp API listesi (Auth, Users, Videos vb.) görünüyorsa → Backend canlıda, her şey tamam.
- **Eğer** sayfa açılmaz veya hata verirse → Deploy’un Success olduğunu ve doğru domain’i kopyaladığını kontrol et; 1–2 dakika daha bekleyip tekrar dene.

---

## Adım 3.2: Yazılımcıya / kendine vereceğin iki link

1. **API base URL (istek atılacak adres):**
   ```
   https://SENIN_RAILWAY_DOMAIN.up.railway.app
   ```
   Sonunda `/docs` veya `/api` ekleme; sadece bu adres.

2. **Swagger (dokümantasyon):**
   ```
   https://SENIN_RAILWAY_DOMAIN.up.railway.app/docs
   ```

Yazılımcıya diyebilirsin: “İstekleri bu base URL’e at; dokümantasyon için /docs linkini kullan.”

---

# Özet Kontrol Listesi

- [ ] Terminalde `cd` ile `flowsbackend` klasörüne girdim.
- [ ] `git init`, `git add .`, `git commit -m "Ilk yukleme"` yaptım.
- [ ] GitHub repo adresini kopyalayıp `git remote add origin ...` ile ekledim.
- [ ] `git push -u origin main` yaptım (gerekirse token kullandım); dosyalar GitHub’da görünüyor.
- [ ] Railway’e GitHub ile giriş yaptım, “Deploy from GitHub repo” ile repoyu seçtim.
- [ ] Variables’a `SECRET_KEY` ekledim.
- [ ] Networking’ten “Generate Domain” ile link oluşturdum.
- [ ] Deploy Success oldu; `https://...railway.app/docs` açıldı.

Bu listeyi tamamladıysan proje GitHub’da ve canlıda demektir. Takıldığın adımı (örn. “1.6’da push’ta hata veriyor”) yazarsan, o adımı tek tek birlikte çözeriz.
