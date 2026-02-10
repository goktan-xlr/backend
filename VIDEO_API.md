# Video API — Özet

Video ile ilgili her şey burada toplu; Flutter veya başka bir client için yeterli.

---

## Endpoint'ler

| Metot | Endpoint | Açıklama |
|-------|----------|----------|
| GET | `/api/videos` | Video listesi (opsiyonel: `user_id`, `skip`, `limit`) |
| POST | `/api/videos/upload` | Video yükle (multipart: `file`, `caption`, `duration_seconds`) |
| POST | `/api/videos/{video_id}/thumbnail` | Thumbnail yükle (opsiyonel; multipart: `file`) |
| GET | `/api/videos/{video_id}` | Video detay (view sayacı +1) |
| POST | `/api/videos/{video_id}/like` | Beğen / beğeniyi kaldır (toggle) |
| POST | `/api/videos/{video_id}/comments` | Yorum ekle (body: `text`, `parent_id` opsiyonel) |
| GET | `/api/videos/{video_id}/comments` | Yorum listesi |

Tümü (login hariç) **Authorization: Bearer &lt;token&gt;** ister.

---

## Yükleme kuralları

- **Video:** `.mp4`, `.mov`, `.webm` (config’den değiştirilebilir).
- **Thumbnail:** `.jpg`, `.jpeg`, `.png`, `.webp`.
- **Max boyut:** Varsayılan 100 MB (config: `max_upload_size_mb`).

---

## Yanıtta gelen `file_path` ve `thumbnail_path`

- Örnek: `file_path`: `"/uploads/videos/1_abc123.mp4"`, `thumbnail_path`: `"/uploads/thumbnails/v1_xyz.jpg"` veya `null`.
- **Oynatma / önizleme URL’i:**  
  `baseUrl + file_path`  
  Örnek: `https://api.example.com` + `/uploads/videos/1_abc123.mp4` →  
  `https://api.example.com/uploads/videos/1_abc123.mp4`
- Sunucu bu dosyaları `/uploads` altında statik sunar; **Range** desteklenir (video seek/streaming için uygun).

---

## Like davranışı

- Aynı kullanıcı aynı videoya tekrar like atarsa **beğeni kaldırılır** (toggle).
- Yanıt: `{"liked": true/false, "message": "..."}`.

---

## Feed

Video listesi için ayrıca **feed** kullanılabilir:

- `GET /api/feed/videos?feed_type=for_you` — tüm / algoritmik.
- `GET /api/feed/videos?feed_type=following` — takip edilenlerin videoları.

---

## Özet

- Yükleme, thumbnail, like, yorum, listeleme ve feed hepsi hazır.
- Client tarafında sadece **base URL + file_path** ile oynatma/thumbnail göstermek yeterli.
