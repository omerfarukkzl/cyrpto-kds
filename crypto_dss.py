#!/usr/bin/env python3
"""
Crypto-DSS Ana Uygulama
Bu script, Crypto-DSS sisteminin ana arayüzüdür.
"""

import os
import sys
import argparse
import warnings
warnings.filterwarnings('ignore')

# Proje modüllerini import et
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from src.config import *
from src.predictor import CryptoPredictor
from src.data_collector import DataCollector
from src.model_trainer import ModelTrainer

def show_banner():
    """Sistem banner'ını gösterir"""
    print("=" * 70)
    print("🚀 CRYPTO-DSS: Kripto Para Karar Destek Sistemi")
    print("=" * 70)
    print("📊 Bitcoin fiyat yönü tahmin sistemi")
    print("🤖 Random Forest makine öğrenmesi modeli")
    print("📈 40+ teknik analiz özelliği")
    print("=" * 70)

def show_menu():
    """Ana menüyü gösterir"""
    print("\n📋 ANA MENÜ:")
    print("1. 🔮 Tek Tahmin Yap")
    print("2. 📊 Toplu Tahmin Yap")
    print("3. 🤖 Model Bilgilerini Göster")
    print("4. 📈 Veri İstatistikleri")
    print("5. 🔧 Model Yeniden Eğit")
    print("6. ❓ Yardım")
    print("0. 🚪 Çıkış")

def single_prediction():
    """Tek tahmin yapar"""
    print("\n🔮 TEK TAHMİN MODU")
    print("-" * 30)
    
    predictor = CryptoPredictor()
    if not predictor.load_model():
        print("❌ Model yüklenemedi! Önce model eğitimi yapın.")
        return
    
    collector = DataCollector()
    df = collector.load_historical_data()
    
    result = predictor.predict_single(df)
    predictor.print_prediction_result(result)

def batch_prediction():
    """Toplu tahmin yapar"""
    print("\n📊 TOPLU TAHMİN MODU")
    print("-" * 30)
    
    try:
        days = int(input("Kaç günlük tahmin yapmak istiyorsunuz? (1-30): "))
        if days < 1 or days > 30:
            print("❌ Geçersiz gün sayısı! 1-30 arası olmalı.")
            return
    except ValueError:
        print("❌ Geçersiz giriş!")
        return
    
    predictor = CryptoPredictor()
    if not predictor.load_model():
        print("❌ Model yüklenemedi! Önce model eğitimi yapın.")
        return
    
    collector = DataCollector()
    df = collector.load_historical_data()
    
    batch_results = predictor.predict_batch(df, days=days)
    summary = predictor.get_prediction_summary(batch_results)
    predictor.print_batch_summary(summary)
    
    # Detaylı sonuçları göster
    show_details = input("\nDetaylı sonuçları görmek istiyor musunuz? (e/h): ").lower()
    if show_details == 'e':
        print(f"\n📅 {days} Günlük Detaylı Tahminler:")
        for result in batch_results:
            emoji = "📈" if result['prediction'] == 1 else "📉"
            print(f"   {emoji} {result['date']}: {result['prediction_text']} ({result['confidence']:.1%}) - ${result['current_price']:,.2f}")

def show_model_info():
    """Model bilgilerini gösterir"""
    print("\n🤖 MODEL BİLGİLERİ")
    print("-" * 30)
    
    predictor = CryptoPredictor()
    if not predictor.load_model():
        print("❌ Model yüklenemedi! Önce model eğitimi yapın.")
        return
    
    model_info = predictor.get_model_info()
    
    print(f"📊 Model Türü: {model_info['model_type']}")
    print(f"🎯 Özellik Sayısı: {model_info['features_count']}")
    print(f"🔧 Toplam Tahmin: {model_info['prediction_count']}")
    
    print(f"\n📋 Kullanılan Özellikler:")
    for i, feature in enumerate(model_info['feature_names'], 1):
        print(f"   {i:2d}. {feature}")

def show_data_stats():
    """Veri istatistiklerini gösterir"""
    print("\n📈 VERİ İSTATİSTİKLERİ")
    print("-" * 30)
    
    collector = DataCollector()
    df = collector.load_historical_data()
    clean_df = collector.clean_data(df)
    summary = collector.get_data_summary(clean_df)
    
    print(f"📅 Tarih Aralığı: {summary['date_range']['start']} - {summary['date_range']['end']}")
    print(f"📊 Toplam Kayıt: {summary['total_records']}")
    print(f"💰 Fiyat Aralığı: ${summary['price_range']['min_close']:,.2f} - ${summary['price_range']['max_close']:,.2f}")
    print(f"💵 Güncel Fiyat: ${summary['price_range']['current_close']:,.2f}")
    print(f"📊 Ortalama Hacim: {summary['volume_stats']['avg_volume']:,.0f}")

def retrain_model():
    """Modeli yeniden eğitir"""
    print("\n🔧 MODEL YENİDEN EĞİTİMİ")
    print("-" * 30)
    
    confirm = input("Modeli yeniden eğitmek istediğinizden emin misiniz? (e/h): ").lower()
    if confirm != 'e':
        print("❌ İşlem iptal edildi.")
        return
    
    print("🚀 Model eğitimi başlatılıyor...")
    print("⏳ Bu işlem birkaç dakika sürebilir...")
    
    try:
        # train.py'yi çalıştır
        import subprocess
        result = subprocess.run([sys.executable, 'train.py'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Model başarıyla yeniden eğitildi!")
        else:
            print(f"❌ Model eğitimi başarısız: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Hata: {e}")

def show_help():
    """Yardım bilgilerini gösterir"""
    print("\n❓ YARDIM")
    print("-" * 30)
    print("🔮 Tek Tahmin: En güncel veri ile tek bir tahmin yapar")
    print("📊 Toplu Tahmin: Son N gün için toplu tahmin yapar")
    print("🤖 Model Bilgileri: Eğitilmiş model hakkında bilgi verir")
    print("📈 Veri İstatistikleri: Kullanılan veri hakkında istatistikler")
    print("🔧 Model Yeniden Eğit: Modeli sıfırdan yeniden eğitir")
    print("\n💡 İpuçları:")
    print("   • Tahminler %100 doğru değildir, yatırım kararlarınızı dikkatli alın")
    print("   • Model 40+ teknik analiz özelliği kullanır")
    print("   • Güven skoru yüksek tahminler daha güvenilirdir")
    print("   • Sistem 2013-2021 Bitcoin verileri ile eğitilmiştir")

def main():
    """Ana uygulama fonksiyonu"""
    show_banner()
    
    while True:
        show_menu()
        
        try:
            choice = input("\nSeçiminizi yapın (0-6): ").strip()
            
            if choice == '0':
                print("\n👋 Crypto-DSS'den çıkılıyor...")
                print("💡 Yatırım kararlarınızı dikkatli alın!")
                break
            elif choice == '1':
                single_prediction()
            elif choice == '2':
                batch_prediction()
            elif choice == '3':
                show_model_info()
            elif choice == '4':
                show_data_stats()
            elif choice == '5':
                retrain_model()
            elif choice == '6':
                show_help()
            else:
                print("❌ Geçersiz seçim! Lütfen 0-6 arası bir sayı girin.")
            
            input("\nDevam etmek için Enter'a basın...")
            
        except KeyboardInterrupt:
            print("\n\n👋 Crypto-DSS'den çıkılıyor...")
            break
        except Exception as e:
            print(f"\n❌ Beklenmeyen hata: {e}")
            input("Devam etmek için Enter'a basın...")

if __name__ == "__main__":
    main()




