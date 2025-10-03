# Document Chat Assistant

PDF yükleyip AI ile sohbet edebileceğiniz FastAPI uygulaması.

## Özellikler

- 📄 **PDF Yükleme**: MongoDB GridFS ile güvenli dosya saklama
- 🤖 **AI Sohbet**: Gemini API ile PDF içeriği hakkında konuşma
- 🔐 **Güvenlik**: JWT tabanlı kimlik doğrulama
- 💾 **Sohbet Geçmişi**: PostgreSQL ile kalıcı mesaj saklama
- 🐳 **Docker Desteği**: Kolay deployment ve production ready

## Teknolojiler

- **Backend**: FastAPI (Python)
- **Veritabanları**: PostgreSQL (kullanıcı/sohbet) + MongoDB GridFS (PDF)
- **AI**: Google Gemini API
- **Kimlik Doğrulama**: JWT tokens
- **Containerization**: Docker & Docker Compose

## 🚀 Hızlı Başlangıç (Docker)

### Gereksinimler
- Docker ve Docker Compose
- Google Gemini API key

### Adımlar

1. **Repository'yi klonlayın**
```bash
git clone <repository-url>
cd document_chat_assistant
```

2. **Environment dosyasını oluşturun**
```bash
cp env.example .env
```

3. **`.env` dosyasını düzenleyin**
```env
# Database Configuration (Docker)
DATABASE_URL=postgresql://postgres:password@postgres:5432/document_chat_db
MONGODB_URL=mongodb://mongodb:27017/document_chat_mongo

# JWT Configuration
SECRET_KEY=your-secret-key-here-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Gemini API Configuration
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_BASE_URL=https://generativelanguage.googleapis.com/v1beta

# File Upload Configuration
MAX_FILE_SIZE_MB=10
ALLOWED_EXTENSIONS=[".pdf"]
ALLOWED_ORIGINS=["http://localhost:3000", "http://localhost:8080"]
```

4. **Uygulamayı başlatın**
```bash
docker-compose up --build
```

5. **API'yi test edin**
```bash
curl http://localhost:8000/
```

### Docker Komutları

```bash
# Servisleri başlat
docker-compose up -d

# Servisleri durdur
docker-compose down

# Logları görüntüle
docker-compose logs -f app

# Servisleri yeniden başlat
docker-compose restart

# Volume'ları temizle
docker-compose down -v
```

## 📚 API Dokümantasyonu

Uygulama çalıştıktan sonra:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## 🔌 API Endpoints

### Kimlik Doğrulama
- `POST /auth/register` - Yeni kullanıcı kaydı
- `POST /auth/login` - Kullanıcı girişi (JWT token döner)

### PDF Yönetimi
- `POST /pdf-upload` - PDF dosyası yükleme
- `GET /pdf-list` - Kullanıcının PDF listesi
- `POST /pdf-parse/{document_id}` - PDF'den metin çıkarma
- `POST /pdf-select/{document_id}` - Sohbet için PDF seçme

### Sohbet
- `POST /pdf-chat/{document_id}` - PDF ile sohbet
- `GET /chat-history` - Sohbet geçmişi (opsiyonel document_id filtresi)

## 💡 Kullanım Örnekleri

### 1. Kullanıcı Kaydı
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "testuser",
    "password": "password123"
  }'
```

### 2. Giriş
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=password123"
```

### 3. PDF Yükleme
```bash
curl -X POST http://localhost:8000/pdf-upload \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@document.pdf"
```

### 4. PDF ile Sohbet
```bash
curl -X POST http://localhost:8000/pdf-chat/1 \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Bu dokümanda ne anlatılıyor?"}'
```

### Bilinen Problemler
- Pdf görsellerinin önemsiz olması.