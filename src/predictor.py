"""
Crypto-DSS Tahmin Modülü
Bu modül, eğitilmiş modeli kullanarak Bitcoin fiyat yönü tahmini yapar.
"""

import pandas as pd
import numpy as np
import os
import logging
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime, timedelta
import joblib

from .config import *
from .data_collector import DataCollector
from .feature_engineering import FeatureEngineer
from .preprocessor import DataPreprocessor
from .model_trainer import ModelTrainer

logger = logging.getLogger(__name__)

class CryptoPredictor:
    """Kripto para tahmin sınıfı"""
    
    def __init__(self):
        self.model = None
        self.preprocessor = None
        self.feature_engineer = None
        self.data_collector = None
        self.model_loaded = False
        self.prediction_history = []
        
    def load_model(self, model_path: str = MODEL_FILE, 
                   preprocessor_path: str = None) -> bool:
        """
        Eğitilmiş modeli ve preprocessor'ı yükler
        
        Args:
            model_path: Model dosya yolu
            preprocessor_path: Preprocessor dosya yolu
            
        Returns:
            bool: Yükleme başarılı mı?
        """
        logger.info("📦 Model ve preprocessor yükleniyor...")
        
        try:
            # Model yükleme
            if not os.path.exists(model_path):
                logger.error(f"❌ Model dosyası bulunamadı: {model_path}")
                return False
            
            model_data = joblib.load(model_path)
            self.model = model_data['model']
            logger.info("✅ Model yüklendi")
            
            # Preprocessor yükleme
            if preprocessor_path is None:
                preprocessor_path = os.path.join(MODELS_DIR, 'preprocessor.pkl')
            
            if not os.path.exists(preprocessor_path):
                logger.error(f"❌ Preprocessor dosyası bulunamadı: {preprocessor_path}")
                return False
            
            self.preprocessor = DataPreprocessor()
            self.preprocessor.load_preprocessor(preprocessor_path)
            logger.info("✅ Preprocessor yüklendi")
            
            # Diğer bileşenleri başlat
            self.feature_engineer = FeatureEngineer()
            self.data_collector = DataCollector()
            
            self.model_loaded = True
            logger.info("✅ Tüm bileşenler yüklendi")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Model yükleme hatası: {e}")
            return False
    
    def prepare_prediction_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Tahmin için veriyi hazırlar
        
        Args:
            df: Ham veri
            
        Returns:
            pd.DataFrame: Tahmin için hazırlanmış veri
        """
        logger.info("🔧 Tahmin verisi hazırlanıyor...")
        
        # Veri temizleme
        clean_df = self.data_collector.clean_data(df)
        
        # Özellik mühendisliği
        features_df = self.feature_engineer.engineer_all_features(clean_df)
        
        # Son satırı al (en güncel veri)
        latest_data = features_df.iloc[-1:].copy()
        
        logger.info("✅ Tahmin verisi hazırlandı")
        
        return latest_data
    
    def predict_single(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Tek bir tahmin yapar
        
        Args:
            df: Tahmin edilecek veri
            
        Returns:
            Dict: Tahmin sonuçları
        """
        if not self.model_loaded:
            raise ValueError("Model yüklenmemiş! Önce load_model() çağırın.")
        
        logger.info("🔮 Tahmin yapılıyor...")
        
        # Veriyi hazırla
        prepared_data = self.prepare_prediction_data(df)
        
        # Özellik seçimi (eğitim sırasında kullanılan özellikler)
        feature_data = prepared_data[self.preprocessor.feature_columns]
        
        # Aykırı değer işleme
        cleaned_data = self.preprocessor.handle_outliers(feature_data)
        
        # Ölçeklendirme
        scaled_data = self.preprocessor.scale_features(cleaned_data, fit_scaler=False)
        
        # Tahmin yap
        prediction_proba = self.model.predict_proba(scaled_data)[0]
        prediction = self.model.predict(scaled_data)[0]
        
        # Sonuçları hazırla
        result = {
            'prediction': int(prediction),
            'prediction_text': 'Yükseliş Potansiyeli' if prediction == 1 else 'Düşüş Potansiyeli',
            'confidence': float(max(prediction_proba)),
            'probabilities': {
                'down_probability': float(prediction_proba[0]),
                'up_probability': float(prediction_proba[1])
            },
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'current_price': float(prepared_data['Close'].iloc[0]),
            'features_used': len(self.preprocessor.feature_columns)
        }
        
        # Tahmin geçmişine ekle
        self.prediction_history.append(result)
        
        logger.info(f"✅ Tahmin tamamlandı: {result['prediction_text']}")
        
        return result
    
    def predict_batch(self, df: pd.DataFrame, days: int = 7) -> List[Dict[str, Any]]:
        """
        Toplu tahmin yapar (son N gün için)
        
        Args:
            df: Tahmin edilecek veri
            days: Tahmin edilecek gün sayısı
            
        Returns:
            List[Dict]: Tahmin sonuçları listesi
        """
        if not self.model_loaded:
            raise ValueError("Model yüklenmemiş! Önce load_model() çağırın.")
        
        logger.info(f"🔮 Toplu tahmin yapılıyor (son {days} gün)...")
        
        # Veriyi hazırla (tüm veri için)
        clean_df = self.data_collector.clean_data(df)
        features_df = self.feature_engineer.engineer_all_features(clean_df)
        
        # Son N günü al (hedef değişken oluşturulduktan sonra)
        recent_data = features_df.tail(days)
        
        results = []
        
        for idx, row in recent_data.iterrows():
            # Tek satırlık DataFrame oluştur
            single_row_df = pd.DataFrame([row])
            
            # Özellik seçimi
            feature_data = single_row_df[self.preprocessor.feature_columns]
            
            # Aykırı değer işleme
            cleaned_data = self.preprocessor.handle_outliers(feature_data)
            
            # Ölçeklendirme
            scaled_data = self.preprocessor.scale_features(cleaned_data, fit_scaler=False)
            
            # Tahmin yap
            prediction_proba = self.model.predict_proba(scaled_data)[0]
            prediction = self.model.predict(scaled_data)[0]
            
            # Sonuçları hazırla
            result = {
                'prediction': int(prediction),
                'prediction_text': 'Yükseliş Potansiyeli' if prediction == 1 else 'Düşüş Potansiyeli',
                'confidence': float(max(prediction_proba)),
                'probabilities': {
                    'down_probability': float(prediction_proba[0]),
                    'up_probability': float(prediction_proba[1])
                },
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'current_price': float(row['Close']),
                'date': row['Date'].strftime('%Y-%m-%d'),
                'features_used': len(self.preprocessor.feature_columns)
            }
            
            results.append(result)
        
        logger.info(f"✅ {len(results)} tahmin tamamlandı")
        
        return results
    
    def get_prediction_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Tahmin sonuçlarının özetini oluşturur
        
        Args:
            results: Tahmin sonuçları listesi
            
        Returns:
            Dict: Tahmin özeti
        """
        if not results:
            return {}
        
        # İstatistikleri hesapla
        total_predictions = len(results)
        up_predictions = sum(1 for r in results if r['prediction'] == 1)
        down_predictions = total_predictions - up_predictions
        
        avg_confidence = np.mean([r['confidence'] for r in results])
        avg_up_probability = np.mean([r['probabilities']['up_probability'] for r in results])
        avg_down_probability = np.mean([r['probabilities']['down_probability'] for r in results])
        
        # Trend analizi
        recent_trend = 'Yükseliş' if up_predictions > down_predictions else 'Düşüş'
        
        summary = {
            'total_predictions': total_predictions,
            'up_predictions': up_predictions,
            'down_predictions': down_predictions,
            'up_percentage': (up_predictions / total_predictions) * 100,
            'down_percentage': (down_predictions / total_predictions) * 100,
            'average_confidence': avg_confidence,
            'average_up_probability': avg_up_probability,
            'average_down_probability': avg_down_probability,
            'recent_trend': recent_trend,
            'trend_strength': abs(up_predictions - down_predictions) / total_predictions * 100
        }
        
        return summary
    
    def print_prediction_result(self, result: Dict[str, Any]):
        """
        Tahmin sonucunu güzel bir formatta yazdırır
        
        Args:
            result: Tahmin sonucu
        """
        print("\n" + "="*60)
        print("🔮 CRYPTO-DSS TAHMİN SONUCU")
        print("="*60)
        
        # Ana tahmin
        prediction_emoji = "📈" if result['prediction'] == 1 else "📉"
        print(f"{prediction_emoji} TAHMİN: {result['prediction_text']}")
        
        # Güven skoru
        confidence_emoji = "🟢" if result['confidence'] > 0.7 else "🟡" if result['confidence'] > 0.6 else "🔴"
        print(f"{confidence_emoji} Güven Skoru: {result['confidence']:.1%}")
        
        # Olasılıklar
        print(f"\n📊 Detaylı Olasılıklar:")
        print(f"   • Yükseliş Olasılığı: {result['probabilities']['up_probability']:.1%}")
        print(f"   • Düşüş Olasılığı: {result['probabilities']['down_probability']:.1%}")
        
        # Güncel fiyat
        print(f"\n💰 Güncel Bitcoin Fiyatı: ${result['current_price']:,.2f}")
        
        # Tahmin zamanı
        print(f"⏰ Tahmin Zamanı: {result['timestamp']}")
        
        # Kullanılan özellik sayısı
        print(f"🔧 Kullanılan Özellik Sayısı: {result['features_used']}")
        
        print("="*60)
    
    def print_batch_summary(self, summary: Dict[str, Any]):
        """
        Toplu tahmin özetini yazdırır
        
        Args:
            summary: Tahmin özeti
        """
        print("\n" + "="*60)
        print("📊 TOPLU TAHMİN ÖZETİ")
        print("="*60)
        
        print(f"📈 Yükseliş Tahminleri: {summary['up_predictions']} ({summary['up_percentage']:.1f}%)")
        print(f"📉 Düşüş Tahminleri: {summary['down_predictions']} ({summary['down_percentage']:.1f}%)")
        
        trend_emoji = "📈" if summary['recent_trend'] == 'Yükseliş' else "📉"
        print(f"\n{trend_emoji} Genel Trend: {summary['recent_trend']}")
        print(f"💪 Trend Gücü: {summary['trend_strength']:.1f}%")
        
        print(f"\n🎯 Ortalama Güven Skoru: {summary['average_confidence']:.1%}")
        print(f"📊 Ortalama Yükseliş Olasılığı: {summary['average_up_probability']:.1%}")
        print(f"📊 Ortalama Düşüş Olasılığı: {summary['average_down_probability']:.1%}")
        
        print("="*60)
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Model bilgilerini döndürür
        
        Returns:
            Dict: Model bilgileri
        """
        if not self.model_loaded:
            return {'error': 'Model yüklenmemiş'}
        
        return {
            'model_type': 'RandomForestClassifier',
            'features_count': len(self.preprocessor.feature_columns),
            'feature_names': self.preprocessor.feature_columns,
            'model_loaded': self.model_loaded,
            'prediction_count': len(self.prediction_history)
        }
    
    def save_prediction_history(self, filepath: str):
        """
        Tahmin geçmişini kaydeder
        
        Args:
            filepath: Kayıt yolu
        """
        if not self.prediction_history:
            logger.warning("Kaydedilecek tahmin geçmişi yok")
            return
        
        df = pd.DataFrame(self.prediction_history)
        df.to_csv(filepath, index=False)
        logger.info(f"✅ Tahmin geçmişi kaydedildi: {filepath}")

def main():
    """Test fonksiyonu"""
    print("🔮 Tahmin Modülü Test Ediliyor...")
    print("=" * 60)
    
    # Tahmin modülünü başlat
    predictor = CryptoPredictor()
    
    # Modeli yükle
    if not predictor.load_model():
        print("❌ Model yüklenemedi!")
        return
    
    # Veriyi yükle
    collector = DataCollector()
    df = collector.load_historical_data()
    
    # Tek tahmin
    print("🔮 Tek tahmin yapılıyor...")
    result = predictor.predict_single(df)
    predictor.print_prediction_result(result)
    
    # Toplu tahmin
    print("\n🔮 Toplu tahmin yapılıyor...")
    batch_results = predictor.predict_batch(df, days=5)
    summary = predictor.get_prediction_summary(batch_results)
    predictor.print_batch_summary(summary)
    
    # Model bilgileri
    model_info = predictor.get_model_info()
    print(f"\n🤖 Model Bilgileri:")
    print(f"   • Model Türü: {model_info['model_type']}")
    print(f"   • Özellik Sayısı: {model_info['features_count']}")
    print(f"   • Toplam Tahmin: {model_info['prediction_count']}")
    
    print("\n✅ Tahmin modülü test edildi!")

if __name__ == "__main__":
    main()
