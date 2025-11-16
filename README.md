# 🚀 Crypto-DSS: Kripto Para Karar Destek Sistemi

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-97%25-success.svg)](tests/)

## 📋 Projeye Genel Bakış

Crypto-DSS, Bitcoin fiyat yönünü tahmin etmek amacıyla geliştirilen kapsamlı bir **Karar Destek Sistemi**'dir. Sistem, 40+ teknik analiz özelliği kullanarak Random Forest makine öğrenmesi modeli ile "Yükseliş Potansiyeli" veya "Düşüş Potansiyeli" tahminleri sunar.

### 🎯 Problem Tipi
- **Yarı-Yapılandırılmış (Semi-structured)**: Model çıktısı ile desteklenen karar, son tercih kullanıcıya aittir
- **Sınıflandırma (Classification)**: t+7 gün fiyat yönü tahmini (0: Düşüş, 1: Yükseliş)

### 🛠️ Teknoloji Yığını
- **Python 3.8+** - Ana programlama dili
- **Pandas** - Veri işleme ve analiz
- **Scikit-learn** - Makine öğrenmesi
- **Matplotlib/Seaborn** - Görselleştirme
- **NumPy** - Sayısal hesaplamalar

## 🏗️ Sistem Mimarisi

### 📊 4 Ana Modül

#### 1. **Veri Toplama Modülü** (`src/data_collector.py`)
- **Kaynak**: Kaggle/CoinGecko tarihsel veriler
- **İşlev**: Bitcoin fiyat verilerini yükleme, temizleme ve doğrulama
- **Özellikler**: OHLC tutarlılığı, eksik değer işleme, veri kalite kontrolü

#### 2. **Özellik Mühendisliği Modülü** (`src/feature_engineering.py`)
- **40+ Teknik Özellik**:
  - **Hareketli Ortalamalar**: MA(7, 14, 30) + eğim analizi
  - **RSI Göstergeleri**: RSI(14) + aşırı alım/satım sinyalleri
  - **Hacim Analizi**: Hacim oranı, momentum, VWAP
  - **Fiyat Özellikleri**: Günlük getiri, volatilite, Bollinger Bands
  - **Teknik Göstergeler**: MACD, Stochastic, Williams %R, CCI
- **Hedef Değişken**: t+7 gün fiyat yönü (1: Yükseliş, 0: Düşüş)

#### 3. **Model Eğitimi Modülü** (`src/model_trainer.py`)
- **Algoritma**: Random Forest Classifier
- **Özellikler**: 
  - 100 ağaç, maksimum derinlik 10
  - Cross-validation (5-fold)
  - Hiperparametre optimizasyonu
  - Özellik önem analizi
- **Performans**: %69.8 doğruluk, %75.9 ROC-AUC

#### 4. **Tahmin Modülü** (`src/predictor.py`)
- **Tek Tahmin**: En güncel veri ile tahmin
- **Toplu Tahmin**: N günlük tahmin serisi
- **Güven Skoru**: Her tahmin için güvenilirlik
- **Kullanıcı Arayüzü**: Komut satırı + interaktif menü

## 🚀 Hızlı Başlangıç

### 📦 Kurulum

```bash
# 1. Projeyi klonlayın
git clone <repository-url>
cd cyrpto-kds

# 2. Gerekli paketleri yükleyin
pip install -r requirements.txt

# 3. Modeli eğitin
python train.py

# 4. Tahmin yapın
python predict.py
```

### 🎮 Kullanım

#### **Komut Satırı Arayüzü**
```bash
# Tek tahmin
python predict.py --mode single

# Toplu tahmin (5 gün)
python predict.py --mode batch --days 5 --verbose

# Detaylı çıktı
python predict.py --mode single --verbose
```

#### **Interaktif Arayüz**
```bash
python crypto_dss.py
```

#### **Programatik Kullanım**
```python
from src.predictor import CryptoPredictor

# Tahmin modülünü başlat
predictor = CryptoPredictor()
predictor.load_model()

# Tek tahmin
result = predictor.predict_single(data)
print(f"Tahmin: {result['prediction_text']}")
print(f"Güven: {result['confidence']:.1%}")
```

## 📊 Model Performansı

### 🎯 Eğitim Sonuçları
- **Doğruluk (Accuracy)**: 69.78%
- **F1-Skor**: 73.42%
- **ROC-AUC**: 75.93%
- **Kesinlik (Precision)**: 71.43%
- **Duyarlılık (Recall)**: 75.53%

### 🏆 En Önemli 5 Özellik
1. **MA_30** (30 günlük hareketli ortalama): 10.88%
2. **MA_14** (14 günlük hareketli ortalama): 9.76%
3. **MA_7** (7 günlük hareketli ortalama): 9.63%
4. **RSI** (Göreceli Güç Endeksi): 9.27%
5. **Close_vs_MA_30** (Fiyat vs 30 günlük MA): 7.52%

## 🧪 Test Sistemi

### 📋 Test Kapsamı
- **33 Test** - %97 başarı oranı
- **Unit Testler**: Her modül için ayrı testler
- **Entegrasyon Testleri**: Tam pipeline testleri
- **Performans Testleri**: Model doğruluğu kontrolleri

### 🔧 Test Çalıştırma
```bash
# Tüm testler
python run_tests.py --all

# Belirli testler
python run_tests.py --tests data_collector feature_engineering

# Detaylı çıktı
python run_tests.py --all --verbose
```

## 📁 Proje Yapısı

```
cyrpto-kds/
├── 📊 data/
│   ├── btc_daily_prices.csv      # Bitcoin tarihsel verileri
│   └── data_info.md              # Veri seti dokümantasyonu
├── 🤖 models/
│   ├── crypto_model.pkl          # Eğitilmiş Random Forest modeli
│   └── preprocessor.pkl          # Veri ön işleme nesnesi
├── 🧪 tests/
│   ├── test_data_collector.py    # Veri toplama testleri
│   ├── test_feature_engineering.py # Özellik mühendisliği testleri
│   ├── test_model_trainer.py     # Model eğitimi testleri
│   ├── test_predictor.py         # Tahmin modülü testleri
│   └── test_integration.py       # Entegrasyon testleri
├── 🔧 src/
│   ├── config.py                 # Sistem konfigürasyonu
│   ├── data_collector.py         # Veri toplama modülü
│   ├── feature_engineering.py    # Özellik mühendisliği
│   ├── preprocessor.py           # Veri ön işleme
│   ├── model_trainer.py          # Model eğitimi
│   └── predictor.py              # Tahmin modülü
├── 🚀 train.py                   # Model eğitimi scripti
├── 🔮 predict.py                 # Tahmin scripti
├── 🎮 crypto_dss.py              # Ana uygulama
├── 🧪 run_tests.py               # Test çalıştırıcı
├── 📋 requirements.txt           # Python bağımlılıkları
└── 📖 README.md                  # Bu dosya
```

## ⚠️ Önemli Uyarılar

### 🚨 Yatırım Riski
- **Bu sistem sadece bir tahmin aracıdır**
- **%100 doğru tahmin garantisi yoktur**
- **Yatırım kararlarınızı dikkatli alın**
- **Finansal kayıplardan sorumlu değiliz**

### 📈 Model Sınırlamaları
- **Tarihsel veri**: 2013-2021 Bitcoin verileri
- **Güncelleme**: Model düzenli olarak yeniden eğitilmeli
- **Piyasa koşulları**: Aşırı volatil dönemlerde performans düşebilir

## 🔧 Gelişmiş Kullanım

### 🎛️ Konfigürasyon
`src/config.py` dosyasından sistem parametrelerini özelleştirebilirsiniz:

```python
# Model parametreleri
RF_N_ESTIMATORS = 100
RF_MAX_DEPTH = 10

# Özellik mühendisliği
MA_PERIODS = [7, 14, 30]
RSI_PERIOD = 14
TARGET_PERIOD = 7  # t+7 gün tahmin
```

### 📊 Veri Güncelleme
```bash
# Yeni veri ile model yeniden eğitimi
python train.py

# Model performansını kontrol et
python run_tests.py --tests model_trainer
```

### 🔍 Hata Ayıklama
```bash
# Detaylı log çıktısı
python predict.py --mode single --verbose

# Test sonuçlarını kontrol et
python run_tests.py --all
```

## 🤝 Katkıda Bulunma

1. **Fork** yapın
2. **Feature branch** oluşturun (`git checkout -b feature/amazing-feature`)
3. **Commit** yapın (`git commit -m 'Add amazing feature'`)
4. **Push** yapın (`git push origin feature/amazing-feature`)
5. **Pull Request** oluşturun

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır. Detaylar için [LICENSE](LICENSE) dosyasına bakın.

## 📞 İletişim

- **Proje**: Crypto-DSS
- **Geliştirici**: [Your Name]
- **Email**: [your.email@example.com]

## 🙏 Teşekkürler

- **Kaggle** - Bitcoin veri seti
- **CoinGecko** - Kripto para API'si
- **Scikit-learn** - Makine öğrenmesi kütüphanesi
- **Pandas** - Veri analizi kütüphanesi

---

**⚡ Crypto-DSS ile akıllı yatırım kararları alın!**