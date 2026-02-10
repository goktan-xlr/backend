# Backend’i Karşı Tarafa Açmak ve Flutter’da Kullanmak

## Genel resim

```
[Flutter uygulaması]  ←→  HTTP (JSON + Bearer token)  ←→  [Bu backend API]
     (telefon)                                              (sunucu)
```

- Flutter uygulaması **HTTP istekleri** atar (kayıt, giriş, videolar, swipe, mesaj vb.).
- Backend bir **URL** üzerinde çalışır (localhost veya yayındaki adres).
- Giriş/kayıt sonrası gelen **token**’ı Flutter saklar; her istekte `Authorization: Bearer <token>` header’ı ekler.

---

## 1. Backend’i “karşı tarafa” nasıl açarım?

Karşı taraf = başka biri, başka telefon, veya kendi Flutter uygulamasının gerçek cihazda/emülatörde bu API’ye erişmesi.

### Seçenek A: Aynı Wi‑Fi (hızlı test)

- Backend’i senin bilgisayarda çalıştır:  
  `python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
- Bilgisayarının **yerel IP**’sini bul (Windows: `ipconfig` → IPv4, örn. `192.168.1.45`).
- Flutter’da veya karşı tarafta kullanılacak adres:  
  `http://192.168.1.45:8000`  
  (Telefon/emülatör **aynı Wi‑Fi**’de olmalı.)
- Swagger: `http://192.168.1.45:8000/docs`

Bu sadece test içindir; bilgisayar kapanınca veya ağ değişince adres değişir.

### Seçenek B: ngrok (internetten erişim, kurulumu kolay)

- [ngrok](https://ngrok.com) ile bilgisayarındaki 8000 portunu internete açar, **geçici bir URL** alırsın (örn. `https://abc123.ngrok.io`).
- Karşı taraf veya Flutter bu URL’e istek atar.
- Adımlar:
  1. ngrok indir, hesap aç.
  2. Backend’i çalıştır (yukarıdaki gibi).
  3. Başka bir terminalde: `ngrok http 8000`
  4. Çıkan **Forwarding** adresini (örn. `https://xxxx.ngrok-free.app`) kopyala; Flutter’da **base URL** olarak bunu kullan.

Bilgisayarın açık ve ngrok çalışıyor olmalı; ücretsiz planda URL her seferinde değişir.

### Seçenek C: Gerçek sunucuya deploy (kalıcı)

Backend’i bir sunucuya atıp **sabit bir URL** verirsin; Flutter hep bu URL’e istek atar.

- **Railway / Render / Fly.io** gibi PaaS: Projeyi GitHub’a atıp bağlarsın; otomatik build + **https://proje-adi.railway.app** benzeri URL verir.
- **VPS** (DigitalOcean, Linode, vb.): Sunucuya SSH ile girip bu projeyi kurar, Nginx + systemd ile 80/443’te açar, domain bağlarsın.

Özet: “Karşı tarafa atmak” = backend’i bir **URL**’de çalıştırıp o URL’i Flutter’da kullanmak. Aynı Wi‑Fi = yerel IP; ngrok = geçici dış URL; Railway/Render/VPS = kalıcı URL.

---

## 2. Flutter’da nasıl kullanılır?

### Base URL

- Bilgisayarda test (emülatör aynı makinede): `http://10.0.2.2:8000` (Android emülatör) veya `http://127.0.0.1:8000` (iOS simülatör / aynı makine).
- Aynı Wi‑Fi: `http://192.168.x.x:8000`.
- Yayında: `https://senin-backend.com` (ngrok veya deploy URL’i).

Bu adrese **path** ekleyerek endpoint’lere gidersin:  
`baseUrl + "/api/auth/login"` → `POST` body: `{"username":"...", "password":"..."}`.

### Akış (özet)

1. **Kayıt:** `POST /api/auth/register` → body: email, username, password → yanıtta `access_token`.
2. **Giriş:** `POST /api/auth/login` → body: username, password → yanıtta `access_token`.
3. Token’ı sakla (örn. `shared_preferences` veya `flutter_secure_storage`).
4. Sonraki tüm isteklerde header ekle:  
   `Authorization: Bearer <access_token>`  
   (Swagger’daki “Authorize” ile yaptığın şeyin aynısı.)
5. Diğer endpoint’ler:  
   - `GET /api/users/me` → giriş yapan kullanıcı  
   - `GET/PATCH /api/users/me/profile` → profil  
   - `POST /api/videos/upload` → video (multipart)  
   - `GET /api/feed/videos` → feed  
   - `POST /api/swipe/` → swipe  
   - `GET /api/messages/chats`, `POST /api/messages/` → mesajlar  
   vb. (tam liste README / Swagger’da.)

### Flutter tarafında ne kullanılır?

- HTTP istekleri: **Dio** veya **http** paketi.
- Token’ı her istekte eklemek: Dio **Interceptor** veya ortak bir “api client” fonksiyonu.
- State / cache: **Provider**, **Riverpod**, **Bloc** vb. (tercihine göre).

Yani “geri kalan her şey” = Flutter’da bu base URL + token ile aynı endpoint’leri çağırmak; backend’in sağladığı iş mantığı (auth, profil, video, swipe, mesaj) zaten bu API’de.

---

## 3. Flutter örnek kod yapısı

Aşağıda **Dio** ile tek bir “API client” ve login/register örneği var. Kendi projenize göre base URL’i ve modelleri uyarlayın.

### 3.1 Paketler (pubspec.yaml)

```yaml
dependencies:
  dio: ^5.4.0
  shared_preferences: ^2.2.2   # token saklamak için
  # flutter_secure_storage: ^9.0.0   # isteğe bağlı, daha güvenli
```

### 3.2 Ortam / Base URL

Geliştirme ve canlı için farklı URL kullanmak iyi olur:

```dart
// lib/core/config.dart veya env
class ApiConfig {
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000', // Android emülatör
    // Gerçek cihaz / aynı wifi: 'http://192.168.1.45:8000'
    // Yayın: 'https://your-app.railway.app'
  );
}
```

### 3.3 API servisi (Dio + token)

```dart
// lib/services/api_service.dart
import 'package:dio/dio.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'config.dart';

class ApiService {
  late final Dio _dio;
  static const _tokenKey = 'access_token';

  ApiService() {
    _dio = Dio(BaseOptions(
      baseUrl: ApiConfig.baseUrl,
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 10),
      headers: {'Content-Type': 'application/json', 'Accept': 'application/json'},
    ));
    _dio.interceptors.add(InterceptorsWrapper(
      onRequest: (options, handler) async {
        final token = await _getToken();
        if (token != null) {
          options.headers['Authorization'] = 'Bearer $token';
        }
        return handler.next(options);
      },
      onError: (error, handler) async {
        if (error.response?.statusCode == 401) {
          await _clearToken();
          // Burada login ekranına yönlendirebilirsin
        }
        return handler.next(error);
      },
    ));
  }

  Future<String?> _getToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_tokenKey);
  }

  Future<void> _saveToken(String token) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_tokenKey, token);
  }

  Future<void> _clearToken() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_tokenKey);
  }

  // --- Auth ---
  Future<Map<String, dynamic>> register(String email, String username, String password) async {
    final res = await _dio.post('/api/auth/register', data: {
      'email': email,
      'username': username,
      'password': password,
    });
    final data = res.data as Map<String, dynamic>;
    await _saveToken(data['access_token'] as String);
    return data;
  }

  Future<Map<String, dynamic>> login(String username, String password) async {
    final res = await _dio.post('/api/auth/login', data: {
      'username': username,
      'password': password,
    });
    final data = res.data as Map<String, dynamic>;
    await _saveToken(data['access_token'] as String);
    return data;
  }

  Future<void> logout() async => await _clearToken();

  // --- Users ---
  Future<Map<String, dynamic>> getMe() async {
    final res = await _dio.get('/api/users/me');
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> getMyProfile() async {
    final res = await _dio.get('/api/users/me/profile');
    return res.data as Map<String, dynamic>;
  }

  // --- Feed ---
  Future<List<dynamic>> getFeedVideos({String feedType = 'for_you', int skip = 0, int limit = 20}) async {
    final res = await _dio.get('/api/feed/videos', queryParameters: {
      'feed_type': feedType,
      'skip': skip,
      'limit': limit,
    });
    return res.data as List<dynamic>;
  }

  // --- Swipe ---
  Future<Map<String, dynamic>> swipe(int swipedUserId, String direction) async {
    final res = await _dio.post('/api/swipe/', data: {
      'swiped_user_id': swipedUserId,
      'direction': direction, // 'left' | 'right'
    });
    return res.data as Map<String, dynamic>;
  }

  Future<List<dynamic>> getDiscoverUsers({int skip = 0, int limit = 20}) async {
    final res = await _dio.get('/api/swipe/discover', queryParameters: {'skip': skip, 'limit': limit});
    return res.data as List<dynamic>;
  }

  Future<List<dynamic>> getMatches() async {
    final res = await _dio.get('/api/swipe/matches');
    return res.data as List<dynamic>;
  }

  // --- Messages ---
  Future<List<dynamic>> getChats() async {
    final res = await _dio.get('/api/messages/chats');
    return res.data as List<dynamic>;
  }

  Future<List<dynamic>> getConversation(int userId, {int skip = 0, int limit = 100}) async {
    final res = await _dio.get('/api/messages/with/$userId', queryParameters: {'skip': skip, 'limit': limit});
    return res.data as List<dynamic>;
  }

  Future<Map<String, dynamic>> sendMessage(int receiverId, String text) async {
    final res = await _dio.post('/api/messages/', data: {'receiver_id': receiverId, 'text': text});
    return res.data as Map<String, dynamic>;
  }

  // --- Video upload (multipart) ---
  Future<Map<String, dynamic>> uploadVideo(File file, {String? caption, double? durationSeconds}) async {
    final formData = FormData.fromMap({
      'file': await MultipartFile.fromFile(file.path, filename: file.path.split(Platform.pathSeparator).last),
      if (caption != null) 'caption': caption,
      if (durationSeconds != null) 'duration_seconds': durationSeconds,
    });
    final res = await _dio.post('/api/videos/upload', data: formData);
    return res.data as Map<String, dynamic>;
  }
}
```

`File` ve `Platform` için:

```dart
import 'dart:io';
```

Bu yapı ile “karşı tarafa attığın” backend’in URL’ini `ApiConfig.baseUrl` yaparsın; Flutter uygulaması o sunucuya kayıt/giriş yapar, token alır, diğer tüm istekleri bu servis üzerinden atar.

---

## 4. Kısa özet

| Konu | Ne yapılır |
|------|------------|
| Karşı tarafa açmak | Backend’i bir URL’de çalıştır: aynı Wi‑Fi (yerel IP), ngrok (geçici dış URL) veya Railway/Render/VPS (kalıcı URL). |
| Flutter’da kullanmak | Base URL = bu backend’in adresi. Login/register → token al → her istekte `Authorization: Bearer <token>` gönder. |
| Geri kalan | Aynı API’yi Flutter’dan Dio/http ile çağırmak; ekranda göstermek için state yönetimi (Provider/Riverpod/Bloc). |

Tüm endpoint’ler ve request/response örnekleri **Swagger**’da: `http://<backend-url>/docs`. Flutter’da modelleri (User, Video, Match, Message vb.) bu şemalara göre oluşturabilirsin.
