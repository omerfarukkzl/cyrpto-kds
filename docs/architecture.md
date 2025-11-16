# Crypto-DSS Mimari Dokümantasyonu

## Yönetici Özeti

Crypto-DSS, Bitcoin fiyat yönünü tahmin etmek için tasarlanmış katmanlı bir makine öğrenmesi sistemidir. Sistem, veri toplama, özellik mühendisliği, model eğitimi ve tahmin olmak üzere dört ana katmandan oluşur. Mimari, modülerlik, test edilebilirlik ve sürdürülebilirlik ilkelerine dayanmaktadır.

## Mimari Deseni

**Desen:** Katmanlı Mimari (Layered Architecture)  
**Stil:** Veri Akışı Odaklı (Data Flow Oriented)  
**Paradigma:** Prosedürel ve Nesne Yönelimli Programlama

### Mimari Katmanları

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                    │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────┐ │
│  │  crypto_dss.py  │  │   predict.py    │  │ train.py  │ │
│  │  (Interactive) │  │   (CLI)        │  │ (Training) │ │
│  └─────────────────┘  └─────────────────┘  └───────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                  │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────┐ │
│  │   predictor.py   │  │ model_trainer.py│  │feature_   │ │
│  │  (Prediction)   │  │  (Training)     │  │engineering│ │
│  │                 │  │                 │  │   .py     │ │
│  └─────────────────┘  └─────────────────┘  └───────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    DATA ACCESS LAYER                    │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────┐ │
│  │data_collector.py│  │data_validator.py│  │preprocessor│ │
│  │  (Collection)   │  │  (Validation)   │  │   .py     │ │
│  │                 │  │                 │  │(Processing)│ │
│  └─────────────────┘  └─────────────────┘  └───────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                       DATA LAYER                        │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────┐ │
│  │btc_daily_prices │  │   crypto_model  │  │preprocessor│ │
│  │    .csv        │  │     .pkl       │  │   .pkl     │ │
│  │                 │  │                 │  │           │ │
│  └─────────────────┘  └─────────────────┘  └───────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Veri Akışı Mimarisi

### Eğitim Akışı
```
CSV Veri → DataCollector → DataValidator → FeatureEngineer → Preprocessor → ModelTrainer → Model Kaydet
    ↓           ↓            ↓             ↓              ↓             ↓
  OHLC      Temizleme    Kalite      Özellik      Ölçeklendirme    Eğitim
 Verisi     (NaN,       (OHLC       (40+         (Standard      (Random
           Outlier)    Tutarlılık)  Teknik       Scaler)        Forest)
                                   Özellik)
```

### Tahmin Akışı
```
CSV Veri → DataCollector → FeatureEngineer → Preprocessor → Predictor → Tahmin Sonucu
    ↓           ↓            ↓              ↓             ↓
  OHLC      Temizleme    Özellik      Ölçeklendirme   Sınıflandırma
 Verisi     (NaN,       (40+         (Aynı         (Yükseliş/
           Outlier)     Teknik        Scaler)        Düşüş)
                        Özellik)
```

## Bileşen Detayları

### 1. Veri Katmanı (Data Layer)

**Dosyalar:**
- `data/btc_daily_prices.csv` - Tarihsel OHLC verileri
- `models/crypto_model.pkl` - Eğitilmiş Random Forest modeli
- `models/preprocessor.pkl` - Veri ön işleme nesnesi

**Sorumlulukları:**
- Kalıcı veri depolama
- Model serileştirme
- Veri bütünlüğü

### 2. Veri Erişim Katmanı (Data Access Layer)

#### DataCollector (`src/data_collector.py`)
```python
class DataCollector:
    def load_historical_data() -> pd.DataFrame
    def validate_data_structure() -> bool
    def clean_data() -> pd.DataFrame
    def get_data_summary() -> Dict
```

**Sorumlulukları:**
- CSV dosyadan veri yükleme
- Veri yapısı doğrulama
- Temel veri temizleme
- Özet istatistikler

#### DataValidator (`src/data_validator.py`)
```python
class DataValidator:
    def validate_ohlc_consistency() -> Dict
    def validate_price_movements() -> Dict
    def validate_volume_data() -> Dict
    def run_full_validation() -> Dict
```

**Sorumlulukları:**
- OHLC veri tutarlılığı kontrolü
- Fiyat hareketi geçerliliği
- Hacim verisi doğrulama
- Genel veri kalitesi

#### Preprocessor (`src/preprocessor.py`)
```python
class DataPreprocessor:
    def select_features() -> pd.DataFrame
    def handle_outliers() -> pd.DataFrame
    def scale_features() -> pd.DataFrame
    def split_data() -> Tuple
```

**Sorumlulukları:**
- Özellik seçimi
- Aykırı değer yönetimi
- Özellik ölçeklendirme
- Veri bölme (train/test)

### 3. İş Mantığı Katmanı (Business Logic Layer)

#### FeatureEngineer (`src/feature_engineering.py`)
```python
class FeatureEngineer:
    def calculate_moving_averages() -> pd.DataFrame
    def calculate_rsi() -> pd.DataFrame
    def calculate_volume_features() -> pd.DataFrame
    def calculate_technical_indicators() -> pd.DataFrame
    def create_target_variable() -> pd.DataFrame
```

**Özellik Kategorileri:**
- **Hareketli Ortalamalar:** MA(7, 14, 30) + eğim analizi
- **RSI Göstergeleri:** RSI(14) + aşırı alım/satım sinyalleri
- **Hacim Analizi:** Hacim oranı, momentum, VWAP
- **Fiyat Özellikleri:** Günlük getiri, volatilite, Bollinger Bands
- **Teknik Göstergeler:** MACD, Stochastic, Williams %R, CCI

#### ModelTrainer (`src/model_trainer.py`)
```python
class ModelTrainer:
    def create_base_model() -> RandomForestClassifier
    def train_model() -> RandomForestClassifier
    def hyperparameter_tuning() -> Dict
    def cross_validation_evaluation() -> Dict
    def evaluate_model() -> Dict
```

**Model Özellikleri:**
- Algoritma: Random Forest Classifier
- Parametreler: 100 ağaç, maksimum derinlik 10
- Cross-validation: 5-fold
- Hiperparametre optimizasyonu

#### Predictor (`src/predictor.py`)
```python
class CryptoPredictor:
    def load_model() -> bool
    def prepare_prediction_data() -> pd.DataFrame
    def predict_single() -> Dict
    def predict_batch() -> List[Dict]
    def get_prediction_summary() -> Dict
```

**Tahmin Özellikleri:**
- Tek tahmin modu
- Toplu tahmin modu (N gün)
- Güven skoru hesaplama
- Sonuç formatlama

### 4. Sunum Katmanı (Presentation Layer)

#### crypto_dss.py - İnteraktif Arayüz
- Menü tabanlı kullanıcı arayüzü
- Tek ve toplu tahmin seçenekleri
- Model bilgileri gösterme
- Veri istatistikleri

#### predict.py - CLI Arayüzü
- Komut satırı argümanları
- Otomatik tahmin akışı
- Detaylı çıktı seçenekleri

#### train.py - Eğitim Arayüzü
- Tam eğitim pipeline'ı
- İlerleme göstergesi
- Sonuç raporlama

## Konfigürasyon Yönetimi

### Merkezi Konfigürasyon (`src/config.py`)
```python
# Proje yolları
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
MODELS_DIR = os.path.join(PROJECT_ROOT, 'models')

# Model parametreleri
RANDOM_STATE = 42
TEST_SIZE = 0.2

# Özellik mühendisliği parametreleri
MA_PERIODS = [7, 14, 30]
RSI_PERIOD = 14
TARGET_PERIOD = 7

# Random Forest parametreleri
RF_N_ESTIMATORS = 100
RF_MAX_DEPTH = 10
```

## Test Mimarisi

### Test Stratejisi
- **Unit Testler:** Her modül için ayrı testler
- **Entegrasyon Testleri:** Tam pipeline testleri
- **Performans Testleri:** Model doğruluğu kontrolleri

### Test Kapsamı
- 33 test dosyası
- %97 başarı oranı
- Ana akışların tamamı test edildi

## Hata Yönetimi

### Hata Türleri
- **Veri Hataları:** Eksik veri, yanlış format
- **Model Hataları:** Model yüklenemez, tahmin başarısız
- **Sistem Hataları:** Dosya erişim, bellek sorunları

### Hata Yakalama Stratejisi
- Try-catch blokları
- Anlamlı hata mesajları
- Graceful degradation
- Loglama

## Performans Optimizasyonu

### Veri İşleme Optimizasyonu
- Pandas vektörizasyonu
- Bellek verimli işlemler
- Batch processing

### Model Optimizasyonu
- Feature importance tabanlı seçim
- Cross-validation ile overfitting önleme
- Hiperparametre tuning

## Güvenlik

### Veri Güvenliği
- Girdi doğrulama
- SQL injection koruması (gelecekte)
- Veri sanitizasyonu

### Model Güvenliği
- Model dosyası integrity kontrolü
- Versiyonlama
- Rollback mekanizması

## Gelecek Geliştirmeler

### Mimari Evrimi
- Mikroservis mimarisine geçiş
- Event-driven architecture
- Real-time processing

### Teknoloji Yükseltmeleri
- Dask veya Spark ile büyük veri desteği
- MLflow ile model yönetimi
- Docker konteynerizasyonu

## Deployment Mimarisi

### Geliştirme Ortamı
- Local development
- Virtual environment
- Jupyter notebook desteği

### Üretim Ortamı (Gelecek)
- Docker container
- Kubernetes orchestration
- CI/CD pipeline
- Monitoring ve logging

## Karar Matrisi

| Karar | Seçim | Gerekçe |
|--------|-------|---------|
| Mimari Deseni | Katmanlı Mimari | Modülerlik, test edilebilirlik |
| ML Framework | Scikit-learn | Kolay kullanım, geniş dokümantasyon |
| Veri Formatı | CSV | Basitlik, yaygın kullanım |
| Test Framework | unittest | Python standart kütüphane |
| Model Formatı | Pickle | Python native serileştirme |