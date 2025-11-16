# Crypto-DSS Proje Dokümantasyonu

## Proje Genel Bakışı

**Proje Adı:** Crypto-DSS (Kripto Para Karar Destek Sistemi)  
**Proje Türü:** Data Science / Machine Learning  
**Depo Türü:** Monolith  
**Ana Dil:** Python  
**Mimari:** Katmanlı mimari (Veri İşleme → Özellik Mühendisliği → Model Eğitimi → Tahmin)

## Hızlı Başvuru

| Kategori | Bilgi |
|----------|-------|
| **Teknoloji Yığını** | Python 3.8+, Pandas, Scikit-learn, NumPy, Matplotlib |
| **Giriş Noktası** | `crypto_dss.py` (interaktif) veya `predict.py` (CLI) |
| **Mimari Deseni** | Katmanlı mimari (Layered Architecture) |
| **Model Türü** | Random Forest Classifier |
| **Test Kapsamı** | %97 (33 test) |
| **Veri Kaynağı** | 2013-2021 Bitcoin OHLC verileri |

## Oluşturulan Dokümantasyon

### Temel Dokümanlar
- [Proje Genel Bakış](./project-overview.md) - Proje hakkında genel bilgi
- [Mimari Dokümantasyonu](./architecture.md) - Sistem mimarisi ve tasarım kararları
- [Kaynak Kod Ağacı Analizi](./source-tree-analysis.md) - Proje yapısı ve dizin organizasyonu
- [Geliştirme Rehberi](./development-guide.md) - Geliştirme ortamı ve iş akışları

### Mevcut Dokümanlar
- [README.md](../README.md) - Proje ana açıklaması
- [API.md](../API.md) - API dokümantasyonu
- [USAGE.md](../USAGE.md) - Kullanım kılavuzu
- [CHANGELOG.md](../CHANGELOG.md) - Değişiklik logu

## Proje Bileşenleri

### Ana Modüller
1. **Veri Toplama** (`src/data_collector.py`) - Bitcoin verilerini yükleme ve temizleme
2. **Veri Doğrulama** (`src/data_validator.py`) - Veri kalitesi ve tutarlılık kontrolü
3. **Özellik Mühendisliği** (`src/feature_engineering.py`) - 40+ teknik analiz özelliği
4. **Veri Ön İşleme** (`src/preprocessor.py`) - Özellik seçimi ve ölçeklendirme
5. **Model Eğitimi** (`src/model_trainer.py`) - Random Forest modeli eğitimi
6. **Tahmin** (`src/predictor.py`) - Tahmin yapma ve sonuç formatlama

### Arayüzler
- **İnteraktif Arayüz** (`crypto_dss.py`) - Menü tabanlı kullanıcı arayüzü
- **CLI Arayüz** (`predict.py`) - Komut satırı arayüzü
- **Eğitim Script'i** (`train.py`) - Model eğitimi script'i

## Model Performansı

| Metrik | Değer |
|--------|-------|
| Doğruluk (Accuracy) | 69.78% |
| F1-Skor | 73.42% |
| ROC-AUC | 75.93% |
| Kesinlik (Precision) | 71.43% |
| Duyarlılık (Recall) | 75.53% |

### En Önemli Özellikler
1. MA_30 (30 günlük hareketli ortalama): 10.88%
2. MA_14 (14 günlük hareketli ortalama): 9.76%
3. MA_7 (7 günlük hareketli ortalama): 9.63%
4. RSI (Göreceli Güç Endeksi): 9.27%
5. Close_vs_MA_30 (Fiyat vs 30 günlük MA): 7.52%

## Hızlı Başlangıç

### 1. Kurulum
```bash
# Gerekli paketleri yükle
pip install -r requirements.txt

# Modeli eğit
python train.py
```

### 2. Tahmin Yapma
```bash
# Tek tahmin
python predict.py --mode single

# Toplu tahmin (5 gün)
python predict.py --mode batch --days 5

# İnteraktif arayüz
python crypto_dss.py
```

### 3. Test Çalıştırma
```bash
# Tüm testler
python run_tests.py --all

# Detaylı çıktı
python run_tests.py --all --verbose
```

## Geliştirme İş Akışı

### Yerel Geliştirme
1. Sanal ortam oluşturun: `python -m venv venv`
2. Aktive edin: `source venv/bin/activate` (macOS/Linux) veya `venv\Scripts\activate` (Windows)
3. Bağımlılıkları yükleyin: `pip install -r requirements.txt`
4. Modeli eğitin: `python train.py`
5. Testleri çalıştırın: `python run_tests.py --all`

### Kodlama Standartları
- **Style:** PEP 8
- **Docstring:** Google format
- **Testing:** unittest
- **Version Control:** Git with conventional commits

## Test Stratejisi

### Test Kapsamı
- **Unit Testler:** Her modül için ayrı testler
- **Entegrasyon Testleri:** Tam pipeline testleri
- **Performans Testleri:** Model doğruluğu kontrolleri

### Test Dosyaları
- `tests/test_data_collector.py` - Veri toplama testleri
- `tests/test_feature_engineering.py` - Özellik mühendisliği testleri
- `tests/test_model_trainer.py` - Model eğitimi testleri
- `tests/test_predictor.py` - Tahmin modülü testleri
- `tests/test_integration.py` - Entegrasyon testleri

## Konfigürasyon

### Merkezi Konfigürasyon (`src/config.py`)
- Proje yolları
- Model parametreleri
- Özellik mühendisliği ayarları
- Random Forest hiperparametreleri

### Önemli Sabitler
```python
# Model parametreleri
RANDOM_STATE = 42
TEST_SIZE = 0.2

# Özellik mühendisliği
MA_PERIODS = [7, 14, 30]
RSI_PERIOD = 14
TARGET_PERIOD = 7

# Random Forest
RF_N_ESTIMATORS = 100
RF_MAX_DEPTH = 10
```

## Veri Yapısı

### Girdi Verisi
- **Format:** CSV
- **Sütunlar:** Date, Open, High, Low, Close, Volume
- **Periyot:** 2013-2021
- **Frekans:** Günlük

### Özellikler
- **Hareketli Ortalamalar:** MA(7, 14, 30) + eğim analizi
- **RSI Göstergeleri:** RSI(14) + aşırı alım/satım sinyalleri
- **Hacim Analizi:** Hacim oranı, momentum, VWAP
- **Fiyat Özellikleri:** Günlük getiri, volatilite, Bollinger Bands
- **Teknik Göstergeler:** MACD, Stochastic, Williams %R, CCI

### Çıktı
- **Tahmin:** 0 (Düşüş) veya 1 (Yükseliş)
- **Güven Skoru:** 0-1 arası olasılık
- **Tarih:** Tahmin tarihi
- **Mevcut Fiyat:** Tahmin anındaki fiyat

## Deployment

### Geliştirme Ortamı
- Local development
- Virtual environment
- Jupyter notebook desteği

### Üretim Ortamı (Gelecek Planlar)
- Docker container
- CI/CD pipeline
- Monitoring ve logging
- Model versioning

## Riskler ve Sınırlamalar

### Model Sınırlamaları
- **Tarihsel Veri:** 2013-2021 Bitcoin verileri
- **Güncelleme:** Model düzenli olarak yeniden eğitilmeli
- **Piyasa Koşulları:** Aşırı volatil dönemlerde performans düşebilir

### Yatırım Riskleri
- Bu sistem sadece bir tahmin aracıdır
- %100 doğru tahmin garantisi yoktur
- Yatırım kararlarınızı dikkatli alın
- Finansal kayıplardan sorumlu değiliz

## Gelecek Geliştirmeler

### Kısa Vade
- Gerçek zamanlı veri entegrasyonu
- Web arayüzü geliştirme
- Model performans izleme

### Orta Vade
- Birden fazla kripto para desteği
- Model versiyonlama
- A/B test altyapısı

### Uzun Vade
- Mikroservis mimarisine geçiş
- Real-time processing
- Advanced ML modelleri (LSTM, Transformer)

## İletişim ve Destek

### Proje Bilgileri
- **Lisans:** MIT
- **Version:** 1.0.0
- **Python:** 3.8+
- **Geliştirici:** [Your Name]
- **Email:** [your.email@example.com]

### Yardım Kaynakları
- [GitHub Issues](https://github.com/your-repo/issues) - Hata raporları
- [Stack Overflow](https://stackoverflow.com) - Teknik sorular
- [Python Dokümantasyonu](https://docs.python.org) - Python referansı

---

**Son Güncelleme:** 16 Kasım 2025  
**Dokümantasyon Versiyonu:** 1.0.0  
**BMAD Versiyonu:** 6.0.0-alpha.10