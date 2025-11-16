# Bitcoin Veri Seti Bilgileri

## 📊 Veri Seti Özeti
- **Kaynak**: Kaggle / CoinGecko
- **Para Birimi**: Bitcoin (BTC)
- **Tarih Aralığı**: 2013-04-29 - 2021-07-06
- **Toplam Kayıt**: 2,991 günlük veri
- **Veri Kalite Skoru**: 100/100

## 📈 Fiyat Bilgileri
- **En Düşük Fiyat**: $68.43
- **En Yüksek Fiyat**: $63,503.46
- **Güncel Fiyat**: $34,235.19
- **Ortalama Günlük Hacim**: 11,866,440,527 BTC

## 🗂️ Veri Yapısı
| Sütun | Açıklama | Veri Tipi |
|-------|----------|-----------|
| SNo | Sıra Numarası | Integer |
| Name | Para Birimi Adı | String |
| Symbol | Para Birimi Sembolü | String |
| Date | Tarih | DateTime |
| High | Günlük En Yüksek Fiyat | Float |
| Low | Günlük En Düşük Fiyat | Float |
| Open | Açılış Fiyatı | Float |
| Close | Kapanış Fiyatı | Float |
| Volume | İşlem Hacmi | Float |
| Marketcap | Piyasa Değeri | Float |

## ✅ Veri Kalitesi
- **OHLC Tutarlılığı**: ✅ Doğrulandı
- **Fiyat Hareketleri**: ✅ Doğrulandı
- **Hacim Verileri**: ✅ Doğrulandı
- **Tarih Tutarlılığı**: ✅ Doğrulandı
- **Eksik Değerler**: ✅ Temizlendi
- **Duplikasyonlar**: ✅ Kaldırıldı

## 🔧 Yapılan Temizlik İşlemleri
1. Volume=0 olan kayıtlar ortalama değer ile düzeltildi
2. Tarih sütunu datetime formatına çevrildi
3. Veriler tarihe göre sıralandı
4. Duplikasyonlar kaldırıldı
5. Eksik değerler forward fill ile dolduruldu

## 📊 İstatistikler
- **Toplam Gün**: 2,991 gün
- **Yıllık Ortalama**: ~373 gün/yıl
- **En Yüksek Günlük Artış**: %50+ (doğrulandı)
- **Veri Bütünlüğü**: %100

## 🎯 Model İçin Hazırlık
Bu veri seti, Crypto-DSS modeli için optimize edilmiştir:
- ✅ Hedef değişken oluşturma için yeterli veri
- ✅ Özellik mühendisliği için gerekli sütunlar mevcut
- ✅ Temporal tutarlılık sağlandı
- ✅ Veri kalitesi maksimum seviyede




