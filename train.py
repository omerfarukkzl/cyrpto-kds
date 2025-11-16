#!/usr/bin/env python3
"""
Crypto-DSS Model Eğitimi
Bu script, Bitcoin fiyat verilerini kullanarak Random Forest modelini eğitir.
"""

import os
import sys
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Proje modüllerini import et
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from src.config import *
from src.data_collector import DataCollector
from src.feature_engineering import FeatureEngineer
from src.preprocessor import DataPreprocessor
from src.model_trainer import ModelTrainer

def main():
    """
    Ana eğitim fonksiyonu
    """
    print("🚀 Crypto-DSS Model Eğitimi Başlatılıyor...")
    print("=" * 60)
    
    # Gerekli dizinleri oluştur
    os.makedirs(MODELS_DIR, exist_ok=True)
    
    try:
        # 1. Veri yükleme ve temizleme
        print("📊 Veri yükleniyor ve temizleniyor...")
        collector = DataCollector()
        df = collector.load_historical_data()
        clean_df = collector.clean_data(df)
        print(f"✅ {len(clean_df)} satır temiz veri hazır")
        
        # 2. Özellik mühendisliği
        print("🔧 Özellik mühendisliği yapılıyor...")
        engineer = FeatureEngineer()
        features_df = engineer.engineer_all_features(clean_df)
        print(f"✅ {len(features_df)} satır özellik mühendisliği tamamlandı")
        
        # 3. Veri ön işleme
        print("⚙️ Veri ön işleme yapılıyor...")
        preprocessor = DataPreprocessor(scaler_type='standard')
        X_train, X_test, y_train, y_test = preprocessor.preprocess_training_data(
            features_df, feature_selection_method='core'
        )
        print(f"✅ Veri bölündü: {len(X_train)} eğitim, {len(X_test)} test")
        
        # 4. Model eğitimi
        print("🤖 Random Forest modeli eğitiliyor...")
        trainer = ModelTrainer()
        model = trainer.train_model(X_train, y_train, X_test, y_test)
        
        # 5. Cross-validation
        print("🔄 Cross-validation değerlendirmesi...")
        cv_results = trainer.cross_validation_evaluation(X_train, y_train)
        
        # 6. Model kaydetme
        print("💾 Model ve preprocessor kaydediliyor...")
        trainer.save_model(MODEL_FILE)
        preprocessor.save_preprocessor(os.path.join(MODELS_DIR, 'preprocessor.pkl'))
        print(f"✅ Model {MODEL_FILE} olarak kaydedildi")
        print(f"✅ Preprocessor {os.path.join(MODELS_DIR, 'preprocessor.pkl')} olarak kaydedildi")
        
        # 7. Sonuçları göster
        print("\n🎯 EĞİTİM SONUÇLARI:")
        print(f"📊 Model Doğruluğu: {trainer.model_metrics['metrics']['accuracy']:.4f}")
        print(f"📊 F1-Skor: {trainer.model_metrics['metrics']['f1']:.4f}")
        print(f"📊 ROC-AUC: {trainer.model_metrics['metrics']['roc_auc']:.4f}")
        
        print(f"\n🎯 En Önemli 5 Özellik:")
        top_features = trainer.feature_importance.head(5)
        for idx, row in top_features.iterrows():
            print(f"   • {row['feature']}: {row['importance']:.4f}")
        
        print("=" * 60)
        print("🎉 Model eğitimi başarıyla tamamlandı!")
        print("💡 Şimdi 'python predict.py' komutunu çalıştırabilirsiniz.")
        
    except Exception as e:
        print(f"❌ Hata: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
