"""
Crypto-DSS Konfigürasyon Dosyası
Bu dosya, sistem genelinde kullanılan sabit değerleri ve ayarları içerir.
"""

import os

# Proje yolları
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
MODELS_DIR = os.path.join(PROJECT_ROOT, 'models')

# Veri dosya yolları
BTC_DATA_FILE = os.path.join(DATA_DIR, 'btc_daily_prices.csv')
MODEL_FILE = os.path.join(MODELS_DIR, 'crypto_model.pkl')

# Model parametreleri
RANDOM_STATE = 42
TEST_SIZE = 0.2
TRAIN_SIZE = 0.8

# Özellik mühendisliği parametreleri
MA_PERIODS = [7, 14, 30]  # Hareketli ortalama periyotları
RSI_PERIOD = 14  # RSI hesaplama periyodu
VOLUME_MA_PERIOD = 7  # Hacim hareketli ortalama periyodu
TARGET_PERIOD = 7  # Hedef değişken için ileriye bakış periyodu

# Random Forest parametreleri
RF_N_ESTIMATORS = 100
RF_MAX_DEPTH = 10
RF_MIN_SAMPLES_SPLIT = 5
RF_MIN_SAMPLES_LEAF = 2

# API ayarları (gelecekte kullanım için)
COINGECKO_API_URL = "https://api.coingecko.com/api/v3"
REQUEST_TIMEOUT = 30




