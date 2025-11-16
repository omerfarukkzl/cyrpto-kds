# Crypto-DSS Geliştirme Rehberi

## Geliştirme Ortamı Kurulumu

### Ön Gereksinimler
- **Python:** 3.8 veya üzeri
- **Paket Yöneticisi:** pip
- **İşletim Sistemi:** Windows, macOS, Linux

### Kurulum Adımları

```bash
# 1. Projeyi klonlayın
git clone <repository-url>
cd cyrpto-kds

# 2. Sanal ortam oluşturun (önerilen)
python -m venv venv

# 3. Sanal ortamı aktive edin
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 4. Bağımlılıkları yükleyin
pip install -r requirements.txt

# 5. Gerekli dizinleri oluşturun
mkdir -p models
```

### IDE Kurulumu

#### VS Code Önerilen Eklentiler
- Python
- Pylance
- Python Docstring Generator
- GitLens
- Rainbow Brackets

#### PyCharm Kurulumu
- Python plugin otomatik olarak kuruludur
- Test runner konfigürasyonu
- Code style: PEP 8

## Proje Yapısı ve Konvansiyonlar

### Dizin Yapısı
```
src/                    # Ana kaynak kodu
├── config.py          # Konfigürasyon sabitleri
├── data_collector.py   # Veri toplama işlevleri
├── data_validator.py   # Veri doğrulama
├── feature_engineering.py  # Özellik mühendisliği
├── model_trainer.py   # Model eğitimi
├── preprocessor.py    # Veri ön işleme
└── predictor.py       # Tahmin işlevleri

tests/                 # Test dosyaları
├── test_*.py         # Unit testler
└── test_integration.py # Entegrasyon testleri

data/                  # Veri dosyaları
models/                # Eğitilmiş modeller
docs/                  # Dokümantasyon
```

### Kodlama Standartları

#### Python Stili
- **Style Guide:** PEP 8
- **Line Length:** 88 karakter (black default)
- **Indentation:** 4 spaces
- **String Quotes:** Double quotes

#### İsimlendirme Konvansiyonları
```python
# Değişkenler: snake_case
btc_data = load_data()
feature_names = get_feature_names()

# Fonksiyonlar: snake_case
def calculate_moving_averages():
    pass

# Sınıflar: PascalCase
class DataCollector:
    pass

# Sabitler: UPPER_CASE
RANDOM_STATE = 42
TEST_SIZE = 0.2

# Private metotlar: başında _
def _internal_method():
    pass
```

#### Docstring Formatı
```python
def calculate_rsi(df: pd.DataFrame, period: int = RSI_PERIOD) -> pd.DataFrame:
    """
    RSI (Relative Strength Index) göstergesini hesaplar.
    
    Args:
        df (pd.DataFrame): OHLC verilerini içeren DataFrame
        period (int): RSI hesaplama periyodu (varsayılan: RSI_PERIOD)
    
    Returns:
        pd.DataFrame: RSI sütunu eklenmiş DataFrame
    
    Raises:
        ValueError: Gerekli sütunlar bulunamazsa
    """
```

## Yerel Geliştirme İş Akışı

### 1. Model Eğitimi
```bash
# Modeli sıfırdan eğitin
python train.py

# Eğitim süreci izlemesi:
# - Veri yükleme ve temizleme
# - Özellik mühendisliği
# - Model eğitimi
# - Cross-validation
# - Model kaydetme
```

### 2. Tahmin Yapma
```bash
# Tek tahmin
python predict.py --mode single

# Toplu tahmin (5 gün)
python predict.py --mode batch --days 5

# Detaylı çıktı
python predict.py --mode single --verbose
```

### 3. İnteraktif Arayüz
```bash
# Menü tabanlı arayüz
python crypto_dss.py
```

### 4. Test Çalıştırma
```bash
# Tüm testler
python run_tests.py --all

# Belirli testler
python run_tests.py --tests data_collector feature_engineering

# Detaylı çıktı
python run_tests.py --all --verbose
```

## Test Stratejisi

### Test Türleri

#### Unit Testler
Her modül için ayrı test dosyaları:
```python
# tests/test_data_collector.py
class TestDataCollector(unittest.TestCase):
    def setUp(self):
        self.collector = DataCollector()
    
    def test_load_historical_data(self):
        df = self.collector.load_historical_data()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertIn('Close', df.columns)
```

#### Entegrasyon Testleri
Tam pipeline testleri:
```python
# tests/test_integration.py
class TestIntegration(unittest.TestCase):
    def test_full_pipeline_training(self):
        # Veri yükleme → Model eğitimi → Tahmin
        pass
```

### Test Çalıştırma

```bash
# Tek test dosyası
python -m unittest tests.test_data_collector

# Tek test metodu
python -m unittest tests.test_data_collector.TestDataCollector.test_load_historical_data

# Coverage ile
coverage run -m unittest discover tests/
coverage report
```

## Hata Ayıklama (Debugging)

### Loglama
```python
import logging

# Log seviyesi ayarı
logging.basicConfig(level=logging.INFO)

# Kullanımı
logger = logging.getLogger(__name__)
logger.info("Veri yüklendi: %d satır", len(df))
logger.error("Hata oluştu: %s", str(e))
```

### Debugging Teknikleri

#### 1. Print Debugging
```python
def calculate_features(df):
    print(f"Input shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    # ... işlemler
    print(f"Output shape: {result.shape}")
    return result
```

#### 2. pdb Debugger
```python
import pdb

def problematic_function(data):
    processed = preprocess(data)
    pdb.set_trace()  # Burada duraklat
    result = calculate(processed)
    return result
```

#### 3. VS Code Debugging
```json
// .vscode/launch.json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Current File",
            "type": "python",
            "request": "launch",
            "program": "${file}",
            "console": "integratedTerminal"
        }
    ]
}
```

## Performans Optimizasyonu

### Veri İşleme
```python
# İyi: Vektörizasyon
df['returns'] = df['Close'].pct_change()

# Kötü: Loop
returns = []
for i in range(1, len(df)):
    returns.append((df['Close'].iloc[i] - df['Close'].iloc[i-1]) / df['Close'].iloc[i-1])
```

### Bellek Yönetimi
```python
# Büyük veri setleri için chunk processing
def process_large_file(filename, chunk_size=10000):
    for chunk in pd.read_csv(filename, chunksize=chunk_size):
        yield process_chunk(chunk)
```

### Model Optimizasyonu
```python
# Feature importance tabanlı seçim
important_features = model.feature_importances_ > threshold
X_selected = X[:, important_features]
```

## Sürüm Kontrolü (Git)

### Commit Mesaj Formatı
```
type(scope): description

feat(feature): add RSI calculation
fix(bug): resolve NaN handling issue
docs(readme): update installation guide
test(predictor): add batch prediction tests
```

### Branch Stratejisi
```
main          # Production
develop       # Development
feature/*     # New features
bugfix/*      # Bug fixes
release/*     # Release preparation
```

## Kod İnceleme (Code Review)

### Kontrol Listesi
- [ ] Kod PEP 8 uyumlu mu?
- [ ] Testler yazıldı mı?
- [ ] Dokümantasyon güncellendi mi?
- [ ] Hata yönetimi var mı?
- [ ] Performans etkisi nedir?

### Pull Request Template
```markdown
## Değişiklik Açıklaması
Kısa açıklama...

## Test
- [ ] Unit testler geçiyor
- [ ] Entegrasyon testleri geçiyor
- [ ] Manuel test yapıldı

## Kontrol Listesi
- [ ] Kod stili kontrol edildi
- [ ] Dokümantasyon güncellendi
```

## Yayınlama (Deployment)

### Model Versiyonlama
```python
# Model dosyası adlandırma
model_filename = f"crypto_model_v{version}_{timestamp}.pkl"
```

### Yapılandırma Yönetimi
```python
# Farklı ortamlar için config
if os.getenv('ENVIRONMENT') == 'production':
    DATA_PATH = '/prod/data/'
else:
    DATA_PATH = './data/'
```

## Sorun Giderme

### Yaygın Sorunlar

#### 1. Model Yükleme Hatası
```bash
# Çözüm: Model dosyasını kontrol et
ls -la models/
# Modeli yeniden eğit
python train.py
```

#### 2. Veri Okuma Hatası
```bash
# Çözüm: CSV dosyasını kontrol et
head data/btc_daily_prices.csv
# Sütun adlarını kontrol et
python -c "import pandas as pd; print(pd.read_csv('data/btc_daily_prices.csv').columns)"
```

#### 3. Import Hatası
```bash
# Çözüm: Bağımlılıkları kontrol et
pip list | grep pandas
# Eksik paketleri yükle
pip install -r requirements.txt
```

## İyi Pratikler

### 1. Kod Organizasyonu
- Tek sorumluluk ilkesi
- Küçük fonksiyonlar
- Anlaşılır değişken isimleri

### 2. Hata Yönetimi
- Spesifik exception'lar
- Anlamlı hata mesajları
- Graceful degradation

### 3. Test
- Test-first development
- Edge case'leri düşünün
- Mock kullanımı

### 4. Dokümantasyon
- README güncel tutun
- Kod yorumları ekleyin
- API dokümantasyonu

## Geliştirme Araçları

### Önerilen Araçlar
- **Formatter:** black
- **Linter:** flake8, pylint
- **Type Checking:** mypy
- **Testing:** pytest (gelecekte)
- **Profiling:** cProfile
- **Memory:** memory_profiler

### VS Code Ayarları
```json
// .vscode/settings.json
{
    "python.formatting.provider": "black",
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.testing.pytestEnabled": true,
    "editor.formatOnSave": true
}
```

## Yardım ve Destek

### Dokümantasyon
- Proje README.md
- API dokümantasyonu (API.md)
- Kullanım kılavuzu (USAGE.md)

### Topluluk
- GitHub Issues
- Stack Overflow
- Python dokümantasyonu

### İletişim
- Proje sahibi: [Your Name]
- Email: [your.email@example.com]