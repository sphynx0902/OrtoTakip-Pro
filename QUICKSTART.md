# ⚡ Quick Start Guide - OrtoTakip Pro

## 🎯 Seçenek 1: Docker Compose (Önerilen - En Kolay)

**Gereksinimler:** Docker + Docker Compose

```bash
# 1. Repoyu klonlayın
git clone https://github.com/kullaniciadi/OrtoTakip-Pro.git
cd OrtoTakip-Pro

# 2. Environment dosyasını oluşturun
cp .env.example .env

# 3. SECRET_KEY oluşturun ve .env'ye yapıştırın
python3 -c "import secrets; print(secrets.token_hex(32))"
# Çıktıyı kopyalayıp .env dosyasındaki SECRET_KEY satırına yapıştırın

# 4. Uygulamayı başlatın
docker-compose up -d --build

# 5. Tarayıcıda açın
# http://localhost:5000
```

**✅ Tamamlandı!** Uygulama çalışıyor.

---

## 🎯 Seçenek 2: Standalone Docker

**Gereksinimler:** Docker

```bash
# 1. Repoyu klonlayın
git clone https://github.com/kullaniciadi/OrtoTakip-Pro.git
cd OrtoTakip-Pro

# 2. Image oluşturun
docker build -t ortotakip-pro:latest .

# 3. Container çalıştırın
docker run -d \
  --name ortotakip \
  -p 5000:5000 \
  -v ortotakip-db:/app/data \
  -v ortotakip-uploads:/app/static/uploads \
  -e SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')" \
  ortotakip-pro:latest

# 4. Tarayıcıda açın
# http://localhost:5000
```

---

## 🎯 Seçenek 3: Yerel Python (Development)

**Gereksinimler:** Python 3.8+

```bash
# 1. Repoyu klonlayın
git clone https://github.com/kullaniciadi/OrtoTakip-Pro.git
cd OrtoTakip-Pro

# 2. Virtual environment oluşturun
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Bağımlılıkları yükleyin
pip install -r requirements.txt

# 4. Uygulamayı başlatın
python app.py

# 5. Tarayıcıda açın
# http://localhost:5000
```

---

## 📱 Ağdaki Diğer Cihazlardan Erişim

Uygulama varsayılan olarak `0.0.0.0:5000` adresinde çalışır, bu sayede aynı ağdaki diğer cihazlardan (telefon, tablet) erişilebilir.

**Bilgisayarınızın IP adresini bulun:**

**Linux/macOS:**
```bash
hostname -I | awk '{print $1}'
```

**Windows:**
```cmd
ipconfig | findstr IPv4
```

**Telefon/Tabletten bağlanın:**
```
http://[BILGISAYAR-IP-ADRESI]:5000
Örnek: http://192.168.1.100:5000
```

---

## 🔧 İlk Kullanım - Örnek Veri

İlk açılışta veritabanı boş olacaktır. Test için hasta ekleyin:

1. Sidebar'dan **"Yeni Kayıt"** tıklayın
2. Form alanlarını doldurun:
   - Ad Soyad: Örnek Hasta
   - TC: 12345678901 (11 hane)
   - Kategori: Protez veya Tabanlık seçin
   - Teslimat Tarihi: Yarın veya 1 hafta sonrası
3. **"Kaydet"** butonuna tıklayın

Ana sayfada hasta listesini göreceksiniz!

---

## 📚 Detaylı Dökümantasyon

| Konu | Dosya |
|------|-------|
| Proje hakkında, özellikler | [README.md](README.md) |
| Docker Compose detayları | [DOCKER_COMPOSE.md](DOCKER_COMPOSE.md) |
| Standalone Docker detayları | [DOCKER.md](DOCKER.md) |
| Environment variables | [.env.example](.env.example) |

---

## 🆘 Sorun Giderme

### Port zaten kullanımda hatası

```bash
# Farklı port kullanın (örn: 8080)
docker run -p 8080:5000 ...
# veya
APP_PORT=8080 docker-compose up
```

### Container çalışıyor ama sayfa açılmıyor

```bash
# Logları kontrol edin
docker-compose logs -f web
# veya
docker logs -f ortotakip
```

### Veritabanı dosyası bulunamadı

```bash
# Container içinde oluşturulacak, birkaç saniye bekleyin
# Logları izleyin
docker-compose logs -f web
```

### Permission denied hatası

```bash
# Docker Compose'u root ile çalıştırın
sudo docker-compose up -d
```

---

## 🎓 Sonraki Adımlar

1. ✅ **Güvenlik:** Production'da `.env` dosyasındaki `SECRET_KEY`'i değiştirin
2. ✅ **HTTPS:** Nginx reverse proxy ekleyin
3. ✅ **Backup:** Düzenli veritabanı yedekleme planlayın
4. ✅ **Monitoring:** Logları ve health check'leri izleyin

---

**⭐ Kolay gelsin! Sorularınız için GitHub Issues bölümünü kullanabilirsiniz.**
