#!/usr/bin/env python3
"""
Crypto-DSS Tahmin Sistemi
Bu script, eğitilmiş modeli kullanarak Bitcoin fiyat yönü tahmini yapar.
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

def main():
    """
    Ana tahmin fonksiyonu
    """
    parser = argparse.ArgumentParser(description='Crypto-DSS Bitcoin Fiyat Tahmin Sistemi')
    parser.add_argument('--mode', choices=['single', 'batch'], default='single',
                       help='Tahmin modu: single (tek tahmin) veya batch (toplu tahmin)')
    parser.add_argument('--days', type=int, default=7,
                       help='Toplu tahmin için gün sayısı (varsayılan: 7)')
    parser.add_argument('--verbose', action='store_true',
                       help='Detaylı çıktı göster')
    
    args = parser.parse_args()
    
    print("🔮 Crypto-DSS Tahmin Sistemi")
    print("=" * 50)
    
    try:
        # Tahmin modülünü başlat
        predictor = CryptoPredictor()
        
        # Modeli yükle
        print("📦 Model yükleniyor...")
        if not predictor.load_model():
            print("❌ Model yüklenemedi!")
            print("💡 Önce 'python train.py' komutunu çalıştırın.")
            return
        
        print("✅ Model başarıyla yüklendi")
        
        # Veriyi yükle
        print("📊 Veri yükleniyor...")
        from src.data_collector import DataCollector
        collector = DataCollector()
        df = collector.load_historical_data()
        print(f"✅ {len(df)} satır veri yüklendi")
        
        if args.mode == 'single':
            # Tek tahmin
            print("🔮 Tek tahmin yapılıyor...")
            result = predictor.predict_single(df)
            predictor.print_prediction_result(result)
            
            if args.verbose:
                print(f"\n🔧 Kullanılan Özellikler:")
                for i, feature in enumerate(predictor.preprocessor.feature_columns, 1):
                    print(f"   {i:2d}. {feature}")
        
        elif args.mode == 'batch':
            # Toplu tahmin
            print(f"🔮 Toplu tahmin yapılıyor (son {args.days} gün)...")
            batch_results = predictor.predict_batch(df, days=args.days)
            summary = predictor.get_prediction_summary(batch_results)
            predictor.print_batch_summary(summary)
            
            if args.verbose:
                print(f"\n📅 Günlük Tahminler:")
                for result in batch_results:
                    emoji = "📈" if result['prediction'] == 1 else "📉"
                    print(f"   {emoji} {result['date']}: {result['prediction_text']} ({result['confidence']:.1%})")
        
        # Model bilgileri
        model_info = predictor.get_model_info()
        print(f"\n🤖 Model Bilgileri:")
        print(f"   • Model Türü: {model_info['model_type']}")
        print(f"   • Özellik Sayısı: {model_info['features_count']}")
        print(f"   • Toplam Tahmin: {model_info['prediction_count']}")
        
        print("\n" + "=" * 50)
        print("✅ Tahmin tamamlandı!")
        print("💡 Yatırım kararlarınızı dikkatli alın - bu sadece bir tahmin aracıdır.")
        
    except Exception as e:
        print(f"❌ Hata: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
