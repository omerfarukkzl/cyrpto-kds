# 📖 Crypto-DSS Kullanım Kılavuzu

## 🎯 Genel Bakış

Bu kılavuz, Crypto-DSS sisteminin detaylı kullanımını açıklar. Sistem, Bitcoin fiyat yönü tahmini için 40+ teknik analiz özelliği kullanan Random Forest makine öğrenmesi modelidir.

## 🚀 İlk Kurulum

### 1. Sistem Gereksinimleri
- **Python**: 3.8 veya üzeri
- **RAM**: En az 4GB (8GB önerilen)
- **Disk**: 1GB boş alan
- **İşletim Sistemi**: Windows, macOS, Linux

### 2. Kurulum Adımları
```bash
# 1. Projeyi klonlayın
git clone <repository-url>
cd cyrpto-kds

# 2. Sanal ortam oluşturun (önerilen)
python -m venv crypto_dss_env
source crypto_dss_env/bin/activate  # Linux/macOS
# veya
crypto_dss_env\Scripts\activate     # Windows

# 3. Gerekli paketleri yükleyin
pip install -r requirements.txt

# 4. Modeli eğitin
python train.py
```

## 🎮 Kullanım Modları

### 1. Komut Satırı Arayüzü

#### Tek Tahmin
```bash
python predict.py --mode single
```
**Çıktı Örneği:**
```
🔮 CRYPTO-DSS TAHMİN SONUCU
============================================================
📉 TAHMİN: Düşüş Potansiyeli
🟢 Güven Skoru: 86.1%

📊 Detaylı Olasılıklar:
   • Yükseliş Olasılığı: 13.9%
   • Düşüş Olasılığı: 86.1%

💰 Güncel Bitcoin Fiyatı: $34,235.19
⏰ Tahmin Zamanı: 2025-10-23 15:38:14
```

#### Toplu Tahmin
```bash
python predict.py --mode batch --days 7
```
**Çıktı Örneği:**
```
📊 TOPLU TAHMİN ÖZETİ
============================================================
📈 Yükseliş Tahminleri: 3 (42.9%)
📉 Düşüş Tahminleri: 4 (57.1%)

📉 Genel Trend: Düşüş
💪 Trend Gücü: 14.3%

🎯 Ortalama Güven Skoru: 78.2%
```

#### Detaylı Çıktı
```bash
python predict.py --mode single --verbose
```

### 2. Interaktif Arayüz

```bash
python crypto_dss.py
```

**Ana Menü:**
```
📋 ANA MENÜ:
1. 🔮 Tek Tahmin Yap
2. 📊 Toplu Tahmin Yap
3. 🤖 Model Bilgilerini Göster
4. 📈 Veri İstatistikleri
5. 🔧 Model Yeniden Eğit
6. ❓ Yardım
0. 🚪 Çıkış
```

### 3. Programatik Kullanım

```python
from src.predictor import CryptoPredictor
from src.data_collector import DataCollector

# Tahmin modülünü başlat
predictor = CryptoPredictor()
predictor.load_model()

# Veriyi yükle
collector = DataCollector()
data = collector.load_historical_data()

# Tek tahmin
result = predictor.predict_single(data)
print(f"Tahmin: {result['prediction_text']}")
print(f"Güven: {result['confidence']:.1%}")

# Toplu tahmin
batch_results = predictor.predict_batch(data, days=5)
for result in batch_results:
    print(f"{result['date']}: {result['prediction_text']}")
```

## 📊 Model Performansı

### Performans Metrikleri
- **Doğruluk (Accuracy)**: 69.78%
- **F1-Skor**: 73.42%
- **ROC-AUC**: 75.93%
- **Kesinlik (Precision)**: 71.43%
- **Duyarlılık (Recall)**: 75.53%

### Güven Skoru Yorumlama
- **🟢 70%+**: Yüksek güven
- **🟡 60-70%**: Orta güven
- **🔴 <60%**: Düşük güven

## 🔧 Gelişmiş Konfigürasyon

### Model Parametreleri
`src/config.py` dosyasından ayarları değiştirebilirsiniz:

```python
# Random Forest parametreleri
RF_N_ESTIMATORS = 100      # Ağaç sayısı
RF_MAX_DEPTH = 10          # Maksimum derinlik
RF_MIN_SAMPLES_SPLIT = 5   # Bölme için minimum örnek
RF_MIN_SAMPLES_LEAF = 2    # Yaprak için minimum örnek

# Özellik mühendisliği
MA_PERIODS = [7, 14, 30]   # Hareketli ortalama periyotları
RSI_PERIOD = 14            # RSI hesaplama periyodu
TARGET_PERIOD = 7          # Hedef değişken periyodu (t+7 gün)

# Veri bölme
TEST_SIZE = 0.2            # Test seti oranı
RANDOM_STATE = 42          # Rastgele durum
```

### Özellik Seçimi
```python
# Core özellikler (16 özellik)
feature_selection_method = 'core'

# Tüm özellikler (40+ özellik)
feature_selection_method = 'all'
```

## 🧪 Test ve Doğrulama

### Test Çalıştırma
```bash
# Tüm testler
python run_tests.py --all

# Belirli modül testleri
python run_tests.py --tests data_collector
python run_tests.py --tests feature_engineering
python run_tests.py --tests model_trainer
python run_tests.py --tests predictor
python run_tests.py --tests integration

# Birden fazla test
python run_tests.py --tests data_collector feature_engineering
```

### Test Sonuçları Yorumlama
```
📊 TEST SONUÇLARI
============================================================
📈 Toplam Test: 33
✅ Başarılı: 32
❌ Başarısız: 1
💥 Hata: 0
⏭️ Atlanan: 0
⏱️ Süre: 3.61 saniye
🎯 Başarı Oranı: 97.0%
```

## 🔍 Hata Ayıklama

### Yaygın Hatalar ve Çözümleri

#### 1. Model Dosyası Bulunamadı
```
❌ Hata: Model dosyası bulunamadı: models/crypto_model.pkl
💡 Çözüm: Önce 'python train.py' komutunu çalıştırın
```

#### 2. Veri Dosyası Bulunamadı
```
❌ Hata: data/btc_daily_prices.csv dosyası bulunamadı!
💡 Çözüm: Veri dosyasının doğru konumda olduğundan emin olun
```

#### 3. Paket Eksikliği
```
❌ Hata: No module named 'pandas'
💡 Çözüm: pip install -r requirements.txt
```

#### 4. Bellek Hatası
```
❌ Hata: MemoryError
💡 Çözüm: Daha küçük veri seti kullanın veya RAM artırın
```

### Log Seviyeleri
```python
import logging

# Debug modu
logging.basicConfig(level=logging.DEBUG)

# Info modu (varsayılan)
logging.basicConfig(level=logging.INFO)

# Sadece hatalar
logging.basicConfig(level=logging.ERROR)
```

## 📈 Veri Güncelleme

### Yeni Veri Ekleme
1. **Veri dosyasını güncelleyin**: `data/btc_daily_prices.csv`
2. **Modeli yeniden eğitin**: `python train.py`
3. **Testleri çalıştırın**: `python run_tests.py --all`

### Veri Formatı
CSV dosyası şu sütunları içermelidir:
```csv
SNo,Name,Symbol,Date,High,Low,Open,Close,Volume,Marketcap
1,Bitcoin,BTC,2013-04-29 23:59:59,147.48,134.0,134.44,144.54,0.0,1603768864.5
```

## 🎯 En İyi Uygulamalar

### 1. Model Kullanımı
- **Düzenli güncelleme**: Modeli haftalık olarak yeniden eğitin
- **Güven skoru**: %70+ güven skorlu tahminleri tercih edin
- **Çoklu tahmin**: Tek tahmin yerine toplu tahmin kullanın

### 2. Risk Yönetimi
- **Çeşitlendirme**: Sadece bu modele güvenmeyin
- **Stop-loss**: Kayıpları sınırlayın
- **Pozisyon boyutu**: Riskinize uygun pozisyon alın

### 3. Performans İzleme
- **Backtesting**: Geçmiş verilerle test edin
- **Paper trading**: Gerçek para ile test etmeden önce simülasyon yapın
- **Performans takibi**: Tahmin doğruluğunu izleyin

## 🔧 Gelişmiş Özellikler

### Özellik Mühendisliği
```python
from src.feature_engineering import FeatureEngineer

engineer = FeatureEngineer()
features_df = engineer.engineer_all_features(data)

# Özellik özeti
summary = engineer.get_feature_summary()
print(f"Toplam özellik: {summary['total_features']}")
```

### Model Analizi
```python
from src.model_trainer import ModelTrainer

trainer = ModelTrainer()
trainer.load_model('models/crypto_model.pkl')

# Özellik önemleri
importance = trainer.feature_importance
print(importance.head(10))

# Model özeti
summary = trainer.get_model_summary()
print(summary)
```

### Veri Analizi
```python
from src.data_collector import DataCollector

collector = DataCollector()
data = collector.load_historical_data()
summary = collector.get_data_summary(data)

print(f"Tarih aralığı: {summary['date_range']}")
print(f"Fiyat aralığı: ${summary['price_range']['min_close']:.2f} - ${summary['price_range']['max_close']:.2f}")
```

## 📞 Destek

### Sorun Bildirimi
1. **GitHub Issues** kullanın
2. **Detaylı hata mesajı** ekleyin
3. **Sistem bilgileri** paylaşın (OS, Python versiyonu)
4. **Adım adım** yeniden üretim talimatları verin

### Topluluk
- **GitHub Discussions** - Genel sorular
- **Issues** - Hata bildirimi
- **Pull Requests** - Katkılar

---

**💡 İpucu**: Bu kılavuzu sık sık kontrol edin, yeni özellikler ve güncellemeler eklenmektedir!




