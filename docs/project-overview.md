# Crypto-DSS Proje Genel Bakış

## Proje Bilgileri

**Proje Adı:** Crypto-DSS (Kripto Para Karar Destek Sistemi)  
**Proje Türü:** Data Science / Machine Learning  
**Kategori:** Veri odaklı analiz projesi  
**Dil:** Python  
**Lisans:** MIT  

## Yönetici Özeti

Crypto-DSS, Bitcoin fiyat yönünü tahmin etmek amacıyla geliştirilen kapsamlı bir Karar Destek Sistemi'dir. Sistem, 40+ teknik analiz özelliği kullanarak Random Forest makine öğrenmesi modeli ile "Yükseliş Potansiyeli" veya "Düşüş Potansiyeli" tahminleri sunar. Proje, yarı-yapılandırılmış karar problemleri için tasarlanmıştır ve model çıktısı ile desteklenen karar, son tercih kullanıcıya aittir.

## Teknoloji Yığını

| Kategori | Teknoloji | Versiyon | Açıklama |
|----------|-----------|----------|----------|
| Dil | Python | 3.8+ | Ana programlama dili |
| Veri İşleme | Pandas | - | Veri manipülasyonu ve analizi |
| Makine Öğrenmesi | Scikit-learn | - | Random Forest modeli |
| Sayısal Hesaplama | NumPy | - | Matematiksel işlemler |
| Görselleştirme | Matplotlib/Seaborn | - | Veri görselleştirme |
| Test | unittest | - | Birim testleri |

## Proje Yapısı

**Depo Türü:** Monolith (tek parça)  
**Mimari Deseni:** Katmanlı mimari (Veri toplama → Özellik mühendisliği → Model eğitimi → Tahmin)

### Ana Modüller

1. **Veri Toplama Modülü** (`src/data_collector.py`)
   - Bitcoin fiyat verilerini yükleme ve temizleme
   - Veri kalite kontrolü

2. **Özellik Mühendisliği Modülü** (`src/feature_engineering.py`)
   - 40+ teknik analiz özelliği oluşturma
   - Hareketli ortalamalar, RSI, MACD, vb.

3. **Model Eğitimi Modülü** (`src/model_trainer.py`)
   - Random Forest modeli eğitimi
   - Cross-validation ve hiperparametre optimizasyonu

4. **Tahmin Modülü** (`src/predictor.py`)
   - Tek ve toplu tahmin yapma
   - Güven skoru hesaplama

5. **Veri Doğrulama Modülü** (`src/data_validator.py`)
   - OHLC tutarlılığı kontrolü
   - Veri kalitesi analizi

6. **Veri Ön İşleme Modülü** (`src/preprocessor.py`)
   - Özellik seçimi ve ölçeklendirme
   - Veri bölme ve ön işleme

## Model Performansı

- **Doğruluk (Accuracy):** 69.78%
- **F1-Skor:** 73.42%
- **ROC-AUC:** 75.93%
- **Kesinlik (Precision):** 71.43%
- **Duyarlılık (Recall):** 75.53%

## Kullanım Arayüzleri

1. **Komut Satırı Arayüzü** (`predict.py`)
2. **İnteraktif Menü** (`crypto_dss.py`)
3. **Programatik API** (`src/predictor.py`)

## Test Kapsamı

- **Toplam Test:** 33 test
- **Başarı Oranı:** %97
- **Test Türleri:** Unit testler, entegrasyon testleri, performans testleri

## Veri Kaynakları

- **Tarihsel Veri:** 2013-2021 Bitcoin verileri
- **Veri Dosyası:** `data/btc_daily_prices.csv`
- **API Desteği:** CoinGecko API (gelecekte kullanım için)

## Dağıtım ve Kurulum

```bash
# Gerekli paketleri yükle
pip install -r requirements.txt

# Modeli eğit
python train.py

# Tahmin yap
python predict.py
```

## Riskler ve Sınırlamalar

- Model %100 doğru tahmin garantisi vermez
- Yatırım kararları dikkatli alınmalıdır
- Model düzenli olarak yeniden eğitilmelidir
- Aşırı volatil piyasa koşullarında performans düşebilir

## Geliştirme Alanları

- Gerçek zamanlı veri entegrasyonu
- Web arayüzü geliştirme
- Birden fazla kripto para desteği
- Model versiyonlama
- A/B test altyapısı
- Performans izleme sistemi