# Crypto-DSS Kaynak Kod Ağacı Analizi

## Proje Yapısı

```
cyrpto-kds/                              # Proje kök dizini
├── 📊 data/                             # Veri dosyaları
│   ├── btc_daily_prices.csv             # Bitcoin tarihsel verileri
│   └── data_info.md                     # Veri seti dokümantasyonu
├── 🤖 models/                           # Eğitilmiş modeller
│   ├── crypto_model.pkl                  # Random Forest modeli
│   └── preprocessor.pkl                 # Veri ön işleme nesnesi
├── 🧪 tests/                            # Test dosyaları
│   ├── __init__.py
│   ├── test_data_collector.py            # Veri toplama testleri
│   ├── test_feature_engineering.py       # Özellik mühendisliği testleri
│   ├── test_integration.py               # Entegrasyon testleri
│   ├── test_model_trainer.py            # Model eğitimi testleri
│   └── test_predictor.py                # Tahmin modülü testleri
├── 🔧 src/                              # Ana kaynak kodu
│   ├── __init__.py
│   ├── config.py                        # Sistem konfigürasyonu
│   ├── data_collector.py                # Veri toplama modülü
│   ├── data_validator.py                # Veri doğrulama modülü
│   ├── feature_engineering.py           # Özellik mühendisliği
│   ├── model_trainer.py                 # Model eğitimi modülü
│   ├── preprocessor.py                  # Veri ön işleme modülü
│   └── predictor.py                    # Tahmin modülü
├── 📚 docs/                              # Dokümantasyon
│   ├── sprint-artifacts/                # Sprint dokümanları
│   ├── project-overview.md              # Proje genel bakış
│   ├── source-tree-analysis.md          # Kaynak kod ağacı analizi
│   └── project-scan-report.json        # BMAD tarama raporu
├── 🚀 train.py                          # Model eğitimi script'i
├── 🔮 predict.py                        # Tahmin script'i
├── 🎮 crypto_dss.py                     # Ana uygulama arayüzü
├── 🧪 run_tests.py                      # Test çalıştırıcı
├── 📋 requirements.txt                  # Python bağımlılıkları
├── 📄 LICENSE                           # Lisans dosyası
├── 📖 README.md                         # Proje açıklaması
├── 📝 API.md                            # API dokümantasyonu
├── 📋 CHANGELOG.md                      # Değişiklik logu
├── 📖 USAGE.md                          # Kullanım kılavuzu
└── ⚙️ setup.py                          # Kurulum script'i
```

## Kritik Dizinlerin Açıklaması

### `/src` - Ana Kaynak Kodu
Projenin çekirdek mantığını içeren modüller burada yer alır:

- **`config.py`** - Sistem genelinde kullanılan sabit değerler ve ayarlar
- **`data_collector.py`** - Bitcoin verilerini yükleme, temizleme ve doğrulama
- **`feature_engineering.py`** - 40+ teknik analiz özelliği oluşturma
- **`model_trainer.py`** - Random Forest modeli eğitimi ve optimizasyonu
- **`predictor.py`** - Tahmin yapma ve sonuçları formatlama
- **`preprocessor.py`** - Veri ön işleme ve özellik seçimi
- **`data_validator.py`** - Veri kalitesi ve tutarlılık kontrolü

### `/data` - Veri Deposu
Projenin kullandığı veri dosyaları:

- **`btc_daily_prices.csv`** - Ana veri seti (2013-2021 Bitcoin verileri)
- **`data_info.md`** - Veri seti hakkında meta bilgiler

### `/models` - Eğitilmiş Modeller
Makine öğrenmesi modeli ve ön işleme nesneleri:

- **`crypto_model.pkl`** - Eğitilmiş Random Forest modeli
- **`preprocessor.pkl`** - Veri ön işleme nesnesi (scaler, feature selector)

### `/tests` - Test Suite
Kapsamlı test paketi:

- **Unit testler** - Her modül için ayrı testler
- **Entegrasyon testleri** - Tam pipeline testleri
- **Performans testleri** - Model doğruluğu kontrolleri

## Giriş Noktaları

### Ana Uygulama
- **`crypto_dss.py`** - İnteraktif menü arayüzü
- **`predict.py`** - Komut satırı tahmin arayüzü
- **`train.py`** - Model eğitimi script'i

### Test Çalıştırıcı
- **`run_tests.py`** - Tüm testleri çalıştıran script

## Veri Akışı

```
Veri Kaynağı → data_collector.py → feature_engineering.py → preprocessor.py → model_trainer.py → predictor.py
      ↓                    ↓                    ↓                    ↓              ↓
btc_daily_prices.csv   Özellikler          Ölçeklendirme        Eğitim        Tahmin
```

## Konfigürasyon Yönetimi

- **`src/config.py`** - Merkezi konfigürasyon dosyası
- **`requirements.txt`** - Python bağımlılıkları
- **`.bmad/`** - BMAD metod yapılandırması

## Geliştirme İş Akışı

1. **Veri Hazırlama:** `data_collector.py` ile veri yükleme
2. **Özellik Mühendisliği:** `feature_engineering.py` ile özellik oluşturma
3. **Model Eğitimi:** `train.py` script'i ile model eğitimi
4. **Tahmin:** `predict.py` veya `crypto_dss.py` ile tahmin yapma
5. **Test:** `run_tests.py` ile testleri çalıştırma

## Dağıtım

- **CLI Arayüz:** `python predict.py`
- **İnteraktif Arayüz:** `python crypto_dss.py`
- **Programatik Kullanım:** `from src.predictor import CryptoPredictor`

## Notlar

- Proje monolitik yapıdadır ve tüm bileşenler birbiriyle sıkı entegredir
- Test kapsamı %97 oranındadır
- Model performans metrikleri düzenli olarak takip edilmektedir
- Konfigürasyon merkezi olarak yönetilmektedir