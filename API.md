# 🔌 Crypto-DSS API Dokümantasyonu

## 📋 Genel Bakış

Crypto-DSS, Python modülleri aracılığıyla programatik erişim sağlar. Bu dokümantasyon, tüm sınıfların ve metodların detaylı kullanımını açıklar.

## 🏗️ Modül Yapısı

```
src/
├── config.py              # Sistem konfigürasyonu
├── data_collector.py      # Veri toplama ve temizleme
├── feature_engineering.py # Özellik mühendisliği
├── preprocessor.py        # Veri ön işleme
├── model_trainer.py       # Model eğitimi
└── predictor.py           # Tahmin sistemi
```

## ⚙️ Konfigürasyon Modülü

### `src.config`

Sistem genelinde kullanılan sabit değerler ve ayarlar.

```python
from src.config import *

# Proje yolları
PROJECT_ROOT = "/path/to/project"
DATA_DIR = "/path/to/data"
MODELS_DIR = "/path/to/models"

# Model parametreleri
RF_N_ESTIMATORS = 100
RF_MAX_DEPTH = 10
RANDOM_STATE = 42

# Özellik mühendisliği
MA_PERIODS = [7, 14, 30]
RSI_PERIOD = 14
TARGET_PERIOD = 7
```

## 📊 Veri Toplama Modülü

### `DataCollector` Sınıfı

Bitcoin veri toplama, temizleme ve doğrulama işlemleri.

```python
from src.data_collector import DataCollector

collector = DataCollector()
```

#### Metodlar

##### `load_historical_data() -> pd.DataFrame`
Tarihsel veriyi CSV dosyasından yükler.

```python
df = collector.load_historical_data()
print(f"Yüklenen veri: {len(df)} satır")
```

**Dönüş Değeri**: `pd.DataFrame` - Bitcoin fiyat verileri

##### `validate_data_structure(df: pd.DataFrame) -> bool`
Veri yapısını doğrular.

```python
is_valid = collector.validate_data_structure(df)
if is_valid:
    print("Veri yapısı geçerli")
else:
    print("Veri yapısı geçersiz")
```

**Parametreler**:
- `df`: Kontrol edilecek DataFrame

**Dönüş Değeri**: `bool` - Veri yapısı geçerli mi?

##### `clean_data(df: pd.DataFrame) -> pd.DataFrame`
Veriyi temizler ve düzenler.

```python
clean_df = collector.clean_data(df)
print(f"Temizlenmiş veri: {len(clean_df)} satır")
```

**Parametreler**:
- `df`: Temizlenecek DataFrame

**Dönüş Değeri**: `pd.DataFrame` - Temizlenmiş veri

##### `get_data_summary(df: pd.DataFrame) -> Dict[str, Any]`
Veri özeti oluşturur.

```python
summary = collector.get_data_summary(df)
print(f"Tarih aralığı: {summary['date_range']}")
print(f"Fiyat aralığı: ${summary['price_range']['min_close']:.2f} - ${summary['price_range']['max_close']:.2f}")
```

**Dönüş Değeri**: `Dict` - Veri özeti

## 🔧 Özellik Mühendisliği Modülü

### `FeatureEngineer` Sınıfı

Ham fiyat verilerini makine öğrenmesi için anlamlı özelliklere dönüştürür.

```python
from src.feature_engineering import FeatureEngineer

engineer = FeatureEngineer()
```

#### Metodlar

##### `calculate_moving_averages(df: pd.DataFrame) -> pd.DataFrame`
Hareketli ortalamaları hesaplar.

```python
df_with_ma = engineer.calculate_moving_averages(df)
print("Hareketli ortalama özellikleri eklendi")
```

**Dönüş Değeri**: `pd.DataFrame` - Hareketli ortalama özellikleri eklenmiş DataFrame

##### `calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame`
RSI (Göreceli Güç Endeksi) hesaplar.

```python
df_with_rsi = engineer.calculate_rsi(df, period=14)
print("RSI özellikleri eklendi")
```

**Parametreler**:
- `df`: Fiyat verileri DataFrame'i
- `period`: RSI hesaplama periyodu (varsayılan: 14)

**Dönüş Değeri**: `pd.DataFrame` - RSI özellikleri eklenmiş DataFrame

##### `calculate_volume_features(df: pd.DataFrame) -> pd.DataFrame`
Hacim tabanlı özellikler hesaplar.

```python
df_with_volume = engineer.calculate_volume_features(df)
print("Hacim özellikleri eklendi")
```

##### `calculate_price_features(df: pd.DataFrame) -> pd.DataFrame`
Fiyat tabanlı özellikler hesaplar.

```python
df_with_price = engineer.calculate_price_features(df)
print("Fiyat özellikleri eklendi")
```

##### `calculate_technical_indicators(df: pd.DataFrame) -> pd.DataFrame`
Teknik göstergeleri hesaplar (MACD, Stochastic, Williams %R, CCI).

```python
df_with_indicators = engineer.calculate_technical_indicators(df)
print("Teknik göstergeler eklendi")
```

##### `create_target_variable(df: pd.DataFrame) -> pd.DataFrame`
Hedef değişkeni oluşturur (t+7 gün fiyat yönü).

```python
df_with_target = engineer.create_target_variable(df)
print("Hedef değişken oluşturuldu")
```

##### `engineer_all_features(df: pd.DataFrame) -> pd.DataFrame`
Tüm özellikleri hesaplar.

```python
features_df = engineer.engineer_all_features(df)
print(f"Toplam {len(features_df.columns)} özellik oluşturuldu")
```

**Dönüş Değeri**: `pd.DataFrame` - Tüm özellikler eklenmiş DataFrame

##### `get_feature_summary() -> Dict[str, Any]`
Özellik özetini döndürür.

```python
summary = engineer.get_feature_summary()
print(f"Toplam özellik: {summary['total_features']}")
```

## ⚙️ Veri Ön İşleme Modülü

### `DataPreprocessor` Sınıfı

Özellik mühendisliği sonrası veriyi model eğitimi için hazırlar.

```python
from src.preprocessor import DataPreprocessor

preprocessor = DataPreprocessor(scaler_type='standard')
```

#### Konstrüktör

```python
preprocessor = DataPreprocessor(
    scaler_type='standard'  # 'standard', 'minmax', 'robust'
)
```

#### Metodlar

##### `select_features(df: pd.DataFrame, feature_selection_method: str = 'all') -> pd.DataFrame`
Özellik seçimi yapar.

```python
selected_df = preprocessor.select_features(df, feature_selection_method='core')
print(f"Seçilen özellik sayısı: {len(preprocessor.feature_columns)}")
```

**Parametreler**:
- `df`: Özellik mühendisliği yapılmış DataFrame
- `feature_selection_method`: 'all' veya 'core'

##### `handle_outliers(df: pd.DataFrame, method: str = 'iqr') -> pd.DataFrame`
Aykırı değerleri işler.

```python
cleaned_df = preprocessor.handle_outliers(df, method='iqr')
print("Aykırı değerler işlendi")
```

**Parametreler**:
- `method`: 'iqr' veya 'zscore'

##### `scale_features(df: pd.DataFrame, fit_scaler: bool = True) -> pd.DataFrame`
Özellikleri ölçeklendirir.

```python
scaled_df = preprocessor.scale_features(df, fit_scaler=True)
print("Özellikler ölçeklendirildi")
```

##### `split_data(df: pd.DataFrame, test_size: float = 0.2) -> Tuple`
Veriyi eğitim ve test setlerine ayırır.

```python
X_train, X_test, y_train, y_test = preprocessor.split_data(df, test_size=0.2)
print(f"Eğitim: {len(X_train)}, Test: {len(X_test)}")
```

**Dönüş Değeri**: `Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]`

##### `preprocess_training_data(df: pd.DataFrame) -> Tuple`
Eğitim verisi için tam ön işleme pipeline'ı.

```python
X_train, X_test, y_train, y_test = preprocessor.preprocess_training_data(df)
print("Eğitim verisi hazırlandı")
```

##### `preprocess_prediction_data(df: pd.DataFrame) -> pd.DataFrame`
Tahmin verisi için ön işleme.

```python
processed_data = preprocessor.preprocess_prediction_data(df)
print("Tahmin verisi hazırlandı")
```

##### `save_preprocessor(filepath: str)`
Ön işleme nesnesini kaydeder.

```python
preprocessor.save_preprocessor('models/preprocessor.pkl')
```

##### `load_preprocessor(filepath: str)`
Ön işleme nesnesini yükler.

```python
preprocessor.load_preprocessor('models/preprocessor.pkl')
```

## 🤖 Model Eğitimi Modülü

### `ModelTrainer` Sınıfı

Random Forest modelini eğitir ve performansını değerlendirir.

```python
from src.model_trainer import ModelTrainer

trainer = ModelTrainer()
```

#### Metodlar

##### `create_base_model() -> RandomForestClassifier`
Temel Random Forest modeli oluşturur.

```python
model = trainer.create_base_model()
print("Temel model oluşturuldu")
```

##### `train_model(X_train, y_train, X_test, y_test) -> RandomForestClassifier`
Modeli eğitir.

```python
model = trainer.train_model(X_train, y_train, X_test, y_test)
print("Model eğitimi tamamlandı")
```

**Dönüş Değeri**: `RandomForestClassifier` - Eğitilmiş model

##### `hyperparameter_tuning(X_train, y_train, cv_folds: int = 5) -> Dict`
Hiperparametre optimizasyonu yapar.

```python
best_params = trainer.hyperparameter_tuning(X_train, y_train, cv_folds=5)
print(f"En iyi parametreler: {best_params['best_params']}")
```

##### `cross_validation_evaluation(X, y, cv_folds: int = 5) -> Dict`
Cross-validation değerlendirmesi yapar.

```python
cv_results = trainer.cross_validation_evaluation(X, y, cv_folds=5)
print(f"CV Doğruluk: {cv_results['accuracy']['mean']:.4f}")
```

##### `evaluate_model(X_test, y_test) -> Dict`
Model performansını değerlendirir.

```python
metrics = trainer.evaluate_model(X_test, y_test)
print(f"Doğruluk: {metrics['metrics']['accuracy']:.4f}")
print(f"F1-Skor: {metrics['metrics']['f1']:.4f}")
```

##### `calculate_feature_importance(feature_names: List[str]) -> pd.DataFrame`
Özellik önemini hesaplar.

```python
importance = trainer.calculate_feature_importance(feature_names)
print(importance.head(10))
```

##### `save_model(filepath: str)`
Modeli kaydeder.

```python
trainer.save_model('models/crypto_model.pkl')
```

##### `load_model(filepath: str)`
Modeli yükler.

```python
trainer.load_model('models/crypto_model.pkl')
```

##### `get_model_summary() -> Dict`
Model özetini döndürür.

```python
summary = trainer.get_model_summary()
print(f"Model türü: {summary['model_type']}")
print(f"Özellik sayısı: {summary['feature_count']}")
```

## 🔮 Tahmin Modülü

### `CryptoPredictor` Sınıfı

Eğitilmiş modeli kullanarak Bitcoin fiyat yönü tahmini yapar.

```python
from src.predictor import CryptoPredictor

predictor = CryptoPredictor()
```

#### Metodlar

##### `load_model(model_path: str, preprocessor_path: str = None) -> bool`
Eğitilmiş modeli ve preprocessor'ı yükler.

```python
success = predictor.load_model('models/crypto_model.pkl')
if success:
    print("Model başarıyla yüklendi")
else:
    print("Model yüklenemedi")
```

**Dönüş Değeri**: `bool` - Yükleme başarılı mı?

##### `prepare_prediction_data(df: pd.DataFrame) -> pd.DataFrame`
Tahmin için veriyi hazırlar.

```python
prepared_data = predictor.prepare_prediction_data(df)
print("Tahmin verisi hazırlandı")
```

##### `predict_single(df: pd.DataFrame) -> Dict[str, Any]`
Tek bir tahmin yapar.

```python
result = predictor.predict_single(df)
print(f"Tahmin: {result['prediction_text']}")
print(f"Güven: {result['confidence']:.1%}")
print(f"Yükseliş olasılığı: {result['probabilities']['up_probability']:.1%}")
```

**Dönüş Değeri**: `Dict` - Tahmin sonuçları
```python
{
    'prediction': 1,  # 0: Düşüş, 1: Yükseliş
    'prediction_text': 'Yükseliş Potansiyeli',
    'confidence': 0.861,
    'probabilities': {
        'down_probability': 0.139,
        'up_probability': 0.861
    },
    'timestamp': '2025-10-23 15:38:14',
    'current_price': 34235.19,
    'features_used': 16
}
```

##### `predict_batch(df: pd.DataFrame, days: int = 7) -> List[Dict]`
Toplu tahmin yapar.

```python
results = predictor.predict_batch(df, days=5)
for result in results:
    print(f"{result['date']}: {result['prediction_text']} ({result['confidence']:.1%})")
```

**Dönüş Değeri**: `List[Dict]` - Tahmin sonuçları listesi

##### `get_prediction_summary(results: List[Dict]) -> Dict`
Tahmin sonuçlarının özetini oluşturur.

```python
summary = predictor.get_prediction_summary(results)
print(f"Toplam tahmin: {summary['total_predictions']}")
print(f"Yükseliş: {summary['up_predictions']} ({summary['up_percentage']:.1f}%)")
print(f"Genel trend: {summary['recent_trend']}")
```

##### `get_model_info() -> Dict`
Model bilgilerini döndürür.

```python
info = predictor.get_model_info()
print(f"Model türü: {info['model_type']}")
print(f"Özellik sayısı: {info['features_count']}")
```

##### `save_prediction_history(filepath: str)`
Tahmin geçmişini kaydeder.

```python
predictor.save_prediction_history('predictions.csv')
```

## 📊 Kullanım Örnekleri

### Tam Pipeline Örneği

```python
from src.data_collector import DataCollector
from src.feature_engineering import FeatureEngineer
from src.preprocessor import DataPreprocessor
from src.model_trainer import ModelTrainer
from src.predictor import CryptoPredictor

# 1. Veri yükleme
collector = DataCollector()
df = collector.load_historical_data()
clean_df = collector.clean_data(df)

# 2. Özellik mühendisliği
engineer = FeatureEngineer()
features_df = engineer.engineer_all_features(clean_df)

# 3. Veri ön işleme
preprocessor = DataPreprocessor(scaler_type='standard')
X_train, X_test, y_train, y_test = preprocessor.preprocess_training_data(features_df)

# 4. Model eğitimi
trainer = ModelTrainer()
model = trainer.train_model(X_train, y_train, X_test, y_test)

# 5. Model kaydetme
trainer.save_model('models/crypto_model.pkl')
preprocessor.save_preprocessor('models/preprocessor.pkl')

# 6. Tahmin
predictor = CryptoPredictor()
predictor.load_model('models/crypto_model.pkl', 'models/preprocessor.pkl')
result = predictor.predict_single(clean_df)

print(f"Tahmin: {result['prediction_text']}")
print(f"Güven: {result['confidence']:.1%}")
```

### Özelleştirilmiş Model Eğitimi

```python
from src.model_trainer import ModelTrainer
from src.preprocessor import DataPreprocessor

# Özel parametrelerle preprocessor
preprocessor = DataPreprocessor(scaler_type='robust')

# Özellik seçimi
X_train, X_test, y_train, y_test = preprocessor.preprocess_training_data(
    features_df, 
    feature_selection_method='core'
)

# Model eğitimi
trainer = ModelTrainer()
model = trainer.train_model(X_train, y_train, X_test, y_test)

# Hiperparametre optimizasyonu
best_params = trainer.hyperparameter_tuning(X_train, y_train, cv_folds=10)

# Cross-validation
cv_results = trainer.cross_validation_evaluation(X_train, y_train, cv_folds=5)
print(f"CV Doğruluk: {cv_results['accuracy']['mean']:.4f} (+/- {cv_results['accuracy']['std']*2:.4f})")
```

### Toplu Tahmin ve Analiz

```python
from src.predictor import CryptoPredictor

predictor = CryptoPredictor()
predictor.load_model()

# Toplu tahmin
results = predictor.predict_batch(df, days=10)

# Özet analiz
summary = predictor.get_prediction_summary(results)
print(f"Genel trend: {summary['recent_trend']}")
print(f"Trend gücü: {summary['trend_strength']:.1f}%")
print(f"Ortalama güven: {summary['average_confidence']:.1%}")

# Detaylı sonuçlar
for result in results:
    emoji = "📈" if result['prediction'] == 1 else "📉"
    print(f"{emoji} {result['date']}: {result['prediction_text']} ({result['confidence']:.1%}) - ${result['current_price']:,.2f}")
```

## ⚠️ Hata Yönetimi

### Yaygın Hatalar

```python
try:
    predictor = CryptoPredictor()
    result = predictor.predict_single(df)
except ValueError as e:
    if "Model yüklenmemiş" in str(e):
        print("Önce modeli yükleyin: predictor.load_model()")
    else:
        print(f"Hata: {e}")
except FileNotFoundError as e:
    print(f"Dosya bulunamadı: {e}")
except Exception as e:
    print(f"Beklenmeyen hata: {e}")
```

### Model Durumu Kontrolü

```python
predictor = CryptoPredictor()

# Model yüklü mü kontrol et
if not predictor.model_loaded:
    print("Model yüklenmemiş, yükleniyor...")
    success = predictor.load_model()
    if not success:
        print("Model yüklenemedi!")
        exit(1)

# Tahmin yap
result = predictor.predict_single(df)
```

---

**💡 İpucu**: API'yi kullanırken her zaman hata yönetimi yapın ve model durumunu kontrol edin!




