# OrtoTakip Pro

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/flask-2.0%2B-green)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![SQLite](https://img.shields.io/badge/database-SQLite3-lightgrey)

## 📋 Proje Hakkında

**OrtoTakip Pro**, ortopedi ve protez atölyelerinin hasta kayıtlarını, üretim süreçlerini ve finansal takibini dijital ortamda yönetmek için geliştirilmiş kapsamlı bir web uygulamasıdır. Kanban tarzı görsel panolar, otomatik bakiye hesaplama ve WhatsApp entegrasyonu ile iş akışınızı hızlandırır.

## 📸 Ekran Görüntüleri

<!-- Add screenshots here -->

## ✨ Özellikler

### 🏥 Hasta Yönetimi
- ✅ **Gelişmiş hasta kayıt sistemi** - TC kimlik doğrulama, dinamik form alanları
- ✅ **Kategori bazlı form yapısı** - Protez, Tabanlık, Korse, AFO için özelleşmiş alanlar
- ✅ **Dosya yükleme desteği** - Hasta fotoğrafları ve ölçü formları (PNG, JPG, PDF)
- ✅ **Durum yönetimi** - 4 aşamalı iş akışı (Ölçü Alındı → Üretimde → Prova → Teslim Edildi)
- ✅ **Detaylı arama ve filtreleme** - İsim, TC, telefon, kategori bazlı canlı arama

### 🏭 Üretim Takibi
- ✅ **Kanban tarzı atölye panosu** - 4 sütunlu görsel üretim bandı
  - Günlük Ajanda (görev ekleme/tamamlama)
  - Üretim (ağır işler)
  - Tabanlık İşleri (özel sütun)
  - Prova Bekleyenler
- ✅ **Arandı/Aranmadı işaretleme** - Müşteri iletişim takibi
- ✅ **Yazdırılabilir iş emri listesi** - Atölye için fiziksel çıktı alma

### 💰 Finans Modülü
- ✅ **Toplam tutar ve ödeme takibi** - Hasta bazlı finansal kayıtlar
- ✅ **Otomatik kalan bakiye hesaplama** - Gerçek zamanlı borç durumu
- ✅ **Teslim sonrası tahsilat takibi** - Teslim edilenlerde bakiye görüntüleme

### 📊 Dashboard & Raporlama
- ✅ **Gerçek zamanlı istatistikler** - Bekleyen teslimat, acil işler, tabanlık sayısı
- ✅ **Akıllı sıralama** - En yeni eklenen / Teslimatı yaklaşan
- ✅ **Acil iş uyarıları** - 2 gün ve altı kalan teslimatlar için kırmızı işaretleme
- ✅ **Haftalık teslimat takvimi** - Günlük iş yoğunluğu görüntüleme

### 🗂️ Arşiv Sistemi
- ✅ **Soft delete mekanizması** - Kayıtlar kalıcı silinmez, arşive gönderilir
- ✅ **Geri yükleme özelliği** - Arşivden aktif listeye geri döndürme
- ✅ **Toplu arşivleme** - Teslim edilenler için checkbox ile çoklu seçim
- ✅ **Kalıcı silme** - Onay gerektiren kesin silme işlemi

### 🔗 Entegrasyonlar
- ✅ **WhatsApp hızlı erişim** - Tek tıkla müşteriye mesaj gönderme
- ✅ **Responsive tasarım** - Mobil ve tablet uyumlu arayüz

## 🛠️ Teknoloji Stack

| Teknoloji | Versiyon | Açıklama |
|-----------|----------|----------|
| **Python** | 3.8+ | Backend runtime |
| **Flask** | 2.0+ | Web framework |
| **SQLite3** | - | Veritabanı (SQLAlchemy kullanılmamış, raw SQL) |
| **Jinja2** | - | Template engine (Flask ile birlikte) |
| **Bootstrap** | 5.3.0 | Frontend UI framework |
| **Font Awesome** | 6.4.0 | İkon kütüphanesi |
| **Google Fonts (Inter)** | - | Tipografi |

## 📁 Proje Yapısı

```
OrtoTakip-Pro/
│
├── app.py                      # Ana Flask uygulaması (tüm route'lar ve veritabanı mantığı)
├── requirements.txt            # Python bağımlılıkları
├── .gitignore                  # Git ignore kuralları (veritabanı, uploads)
│
├── templates/                  # Jinja2 HTML şablonları
│   ├── layout.html            # Ana şablon (sidebar, navbar, flash mesajları)
│   ├── index.html             # Ana sayfa - aktif hasta listesi ve istatistikler
│   ├── ekle.html              # Yeni hasta kayıt formu (dinamik alanlar)
│   ├── guncelle.html          # Hasta güncelleme ekranı (tüm alanlar düzenlenebilir)
│   ├── atolye.html            # Kanban tarzı 4 sütunlu üretim panosu
│   ├── teslim_edilenler.html  # Teslim edilen işler + toplu arşivleme
│   ├── arsiv.html             # Arşivlenmiş kayıtlar (geri yükleme/kalıcı silme)
│   ├── detay.html             # Hasta detay görüntüleme sayfası
│   └── uretim.html            # Yazdırılabilir iş emri listesi
│
├── static/
│   └── uploads/               # Hasta fotoğrafları ve PDF dosyaları (gitignore'da)
│
└── klinik_v3.db               # SQLite veritabanı dosyası (otomatik oluşur, gitignore'da)
```

## 📋 Önkoşullar

Sisteminizde aşağıdaki yazılımların kurulu olması gerekmektedir:

- **Python 3.8 veya üzeri**
- **pip** (Python paket yöneticisi)
- **Git** (projeyi klonlamak için)

## 🚀 Kurulum ve Çalıştırma

### 1. Projeyi Klonlayın

```bash
git clone https://github.com/kullaniciadi/OrtoTakip-Pro.git
cd OrtoTakip-Pro
```

### 2. Sanal Ortam Oluşturun ve Aktifleştirin

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Gerekli Paketleri Yükleyin

```bash
pip install -r requirements.txt
```

> **Not:** `requirements.txt` dosyası şu bağımlılıkları içermelidir:
> ```
> Flask>=2.0.0
> Werkzeug>=2.0.0
> ```

### 4. Uygulamayı Başlatın

```bash
python app.py
```

veya

```bash
flask run --host=0.0.0.0 --port=5000
```

### 5. Tarayıcıda Açın

Uygulama başarıyla çalıştığında şu adreslere gidebilirsiniz:

- **Yerel:** http://localhost:5000
- **Ağ üzerinden:** http://[YEREL-IP-ADRESINIZ]:5000

> **Ağ erişimi:** `app.py` dosyasındaki `host='0.0.0.0'` ayarı sayesinde aynı ağdaki diğer cihazlardan da (telefon, tablet) erişim sağlanabilir.

## 🐳 Docker ile Çalıştırma

### Docker Compose (Önerilen)

**En hızlı yol - 3 komut:**

```bash
# 1. Environment dosyasını kopyalayın ve düzenleyin
cp .env.example .env
nano .env  # SECRET_KEY değerini değiştirin

# 2. Servisleri başlatın
docker-compose up -d --build

# 3. Tarayıcıda açın
# http://localhost:5000
```

**Detaylı dökümantasyon:** [DOCKER_COMPOSE.md](DOCKER_COMPOSE.md)

### Standalone Docker

```bash
# Image oluştur
docker build -t ortotakip-pro:latest .

# Container çalıştır
docker run -d \
  --name ortotakip \
  -p 5000:5000 \
  -v $(pwd)/data:/app/data \
  -e SECRET_KEY="your-secret-key" \
  ortotakip-pro:latest
```

**Detaylı dökümantasyon:** [DOCKER.md](DOCKER.md)

## 🔐 Ortam Değişkenleri

Uygulama şu ortam değişkenlerini desteklemektedir:

| Değişken | Açıklama | Varsayılan | Gerekli |
|----------|----------|------------|---------|
| `SECRET_KEY` | Flask session şifreleme anahtarı | `gizli_anahtar_mülakat_için` | ✅ Production'da evet |
| `APP_PORT` | Uygulama portu (Docker Compose için) | `5000` | ❌ Hayır |
| `FLASK_ENV` | Flask ortamı (development/production) | `development` | ❌ Hayır |

**Production için `.env` dosyası oluşturma:**

```bash
cp .env.example .env
```

**Güvenli SECRET_KEY oluşturma:**

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Çıktıyı kopyalayıp `.env` dosyasındaki `SECRET_KEY` değerine yapıştırın.

> **Önemli:** `.env` dosyası `.gitignore` listesinde olduğu için Git'e commit edilmez. Bu dosya her ortamda (development, staging, production) ayrı ayrı oluşturulmalıdır.

## 🗺️ API Rotaları (Endpoints)

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| `GET` `POST` | `/` | Ana sayfa - aktif hasta listesi, istatistikler ve filtreleme |
| `GET` | `/teslim_edilenler` | Teslim edilmiş işlerin listesi |
| `POST` | `/toplu_arsivle` | Seçili kayıtları toplu arşivleme (checkbox ile) |
| `GET` | `/atolye` | Kanban tarzı 4 sütunlu atölye üretim panosu |
| `GET` | `/hizli_teslim/<id>` | Hasta durumunu "Teslim Edildi" olarak işaretle |
| `GET` | `/arandi_isaretle/<id>` | Arandı/Aranmadı durumunu toggle et |
| `POST` | `/ajanda_ekle` | Atölye ajandası için yeni görev ekle |
| `GET` | `/ajanda_tamamla/<id>` | Ajanda görevini tamamlandı olarak işaretle |
| `GET` `POST` | `/ekle` | Yeni hasta kaydı oluşturma formu |
| `GET` `POST` | `/guncelle/<id>` | Hasta bilgilerini güncelleme (tüm alanlar düzenlenebilir) |
| `GET` | `/arsiv` | Arşivlenmiş kayıtları listele |
| `GET` | `/sil/<id>` | Kaydı arşive gönder (soft delete) |
| `GET` | `/arsiv_geri_yukle/<id>` | Arşivden aktif listeye geri yükle |
| `GET` | `/tamamen_sil/<id>` | Kaydı kalıcı olarak sil (DELETE - onay gerektirir) |
| `GET` | `/detay/<id>` | Hasta detay görüntüleme sayfası |

## 📊 Veritabanı Şeması

### `hastalar` Tablosu
```sql
CREATE TABLE hastalar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ad_soyad TEXT NOT NULL,
    tc_kimlik TEXT NOT NULL,
    telefon TEXT,
    dogum_yili INTEGER,
    kategori TEXT,              -- Protez, Tabanlık, Korse, AFO
    alt_kategori TEXT,          -- TT, TF, Yaprak AFO, vb.
    ayakkabi_no INTEGER,
    toplam_tutar INTEGER DEFAULT 0,
    alinan_odeme INTEGER DEFAULT 0,
    notlar TEXT,
    resim_yolu TEXT,
    kayit_tarihi DATE NOT NULL,
    teslimat_tarihi DATE NOT NULL,
    durum TEXT DEFAULT 'Ölçü Alındı',  -- Ölçü Alındı, Üretimde, Prova, Teslim Edildi
    arsivlendi INTEGER DEFAULT 0,       -- 0: aktif, 1: arşivde
    arandi INTEGER DEFAULT 0            -- 0: aranmadı, 1: arandı
)
```

### `ajanda` Tablosu
```sql
CREATE TABLE ajanda (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tarih DATE NOT NULL,
    gorev TEXT NOT NULL,
    durum INTEGER DEFAULT 0  -- 0: bekliyor, 1: tamamlandı
)
```

## 🤝 Katkıda Bulunma

Projeye katkıda bulunmak isterseniz aşağıdaki adımları izleyebilirsiniz:

1. Projeyi fork edin
2. Yeni bir feature branch oluşturun (`git checkout -b feature/yeniOzellik`)
3. Değişikliklerinizi commit edin (`git commit -m 'Yeni özellik: X eklendi'`)
4. Branch'inizi push edin (`git push origin feature/yeniOzellik`)
5. Pull Request oluşturun

**Katkı kuralları:**
- Kod standartlarına uygun yazın (PEP 8)
- Yeni özellikler için açıklayıcı commit mesajları kullanın
- Büyük değişiklikler için önce issue açın ve tartışın

## 📝 Lisans

Bu proje **MIT Lisansı** ile lisanslanmıştır. Detaylar için [LICENSE](LICENSE) dosyasına bakabilirsiniz.

---

## 🔧 Geliştirme Notları

### Güvenlik Uyarıları (Production için)

⚠️ **Production ortamına geçmeden önce mutlaka yapılması gerekenler:**

1. **Secret Key'i değiştirin:** `app.secret_key` değerini environment variable'a taşıyın
2. **Debug modunu kapatın:** `app.run(debug=False)` yapın
3. **Güvenli veritabanı:** SQLite yerine PostgreSQL/MySQL kullanmayı düşünün
4. **HTTPS kullanın:** Nginx/Apache ile reverse proxy kurun
5. **Dosya yükleme güvenliği:** Dosya boyut limiti ve antivirus tarama ekleyin

### Bilinen Limitasyonlar

- SQLite kullanıldığı için yüksek trafikte performans sorunu yaşanabilir
- Multi-user senaryolarında eş zamanlı yazma işlemleri sınırlıdır
- Dosya yükleme boyut kontrolü bulunmamaktadır

### Gelecek Özellikler (Roadmap)

- [ ] Kullanıcı yetkilendirme sistemi (admin/kullanıcı rolleri)
- [ ] SMS bildirimleri (teslimat hatırlatmaları)
- [ ] Excel/PDF raporlama
- [ ] Stok takibi modülü
- [ ] Multi-tenant (çoklu atölye) desteği
- [ ] API endpoint'leri (REST API)

---

**Geliştirici:** [Ortunc](https://github.com/ortunc)
**İletişim:** Sorularınız için issue açabilirsiniz.

**⭐ Projeyi beğendiyseniz yıldız vermeyi unutmayın!**
