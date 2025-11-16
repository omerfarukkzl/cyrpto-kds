"""
Crypto-DSS Entegrasyon Test Modülü
"""

import unittest
import pandas as pd
import numpy as np
import sys
import os

# Proje modüllerini import et
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data_collector import DataCollector
from src.feature_engineering import FeatureEngineer
from src.preprocessor import DataPreprocessor
from src.model_trainer import ModelTrainer
from src.predictor import CryptoPredictor
from src.config import *

class TestIntegration(unittest.TestCase):
    """Entegrasyon testleri"""
    
    def setUp(self):
        """Test öncesi hazırlık"""
        # Test verisi oluştur (100 günlük)
        dates = pd.date_range('2023-01-01', periods=100, freq='D')
        np.random.seed(42)
        
        # Gerçekçi fiyat verisi
        base_price = 100
        returns = np.random.randn(100) * 0.02  # %2 günlük volatilite
        prices = base_price * np.exp(np.cumsum(returns))
        
        self.test_data = pd.DataFrame({
            'SNo': range(1, 101),
            'Name': ['Bitcoin'] * 100,
            'Symbol': ['BTC'] * 100,
            'Date': dates,
            'Open': prices * (1 + np.random.randn(100) * 0.001),
            'High': prices * (1 + np.abs(np.random.randn(100)) * 0.01),
            'Low': prices * (1 - np.abs(np.random.randn(100)) * 0.01),
            'Close': prices,
            'Volume': np.random.randint(1000000, 5000000, 100),
            'Marketcap': prices * 1000000
        })
        
        # OHLC tutarlılığı
        for i in range(len(self.test_data)):
            high = max(self.test_data.loc[i, 'Open'], self.test_data.loc[i, 'Close'])
            low = min(self.test_data.loc[i, 'Open'], self.test_data.loc[i, 'Close'])
            self.test_data.loc[i, 'High'] = max(self.test_data.loc[i, 'High'], high)
            self.test_data.loc[i, 'Low'] = min(self.test_data.loc[i, 'Low'], low)
    
    def test_full_pipeline_training(self):
        """Tam pipeline eğitim testi"""
        # 1. Veri toplama
        collector = DataCollector()
        clean_data = collector.clean_data(self.test_data)
        
        # 2. Özellik mühendisliği
        engineer = FeatureEngineer()
        features_df = engineer.engineer_all_features(clean_data)
        
        # 3. Veri ön işleme
        preprocessor = DataPreprocessor(scaler_type='standard')
        X_train, X_test, y_train, y_test = preprocessor.preprocess_training_data(
            features_df, feature_selection_method='core'
        )
        
        # 4. Model eğitimi
        trainer = ModelTrainer()
        model = trainer.train_model(X_train, y_train, X_test, y_test)
        
        # Kontroller
        self.assertIsNotNone(model)
        self.assertGreater(trainer.model_metrics['metrics']['accuracy'], 0.5)
        self.assertIsNotNone(trainer.feature_importance)
        
        return trainer, preprocessor
    
    def test_full_pipeline_prediction(self):
        """Tam pipeline tahmin testi"""
        # Önce modeli eğit
        trainer, preprocessor = self.test_full_pipeline_training()
        
        # Modeli kaydet
        test_model_path = os.path.join(MODELS_DIR, 'test_integration_model.pkl')
        test_preprocessor_path = os.path.join(MODELS_DIR, 'test_integration_preprocessor.pkl')
        
        try:
            trainer.save_model(test_model_path)
            preprocessor.save_preprocessor(test_preprocessor_path)
            
            # Tahmin modülünü test et
            predictor = CryptoPredictor()
            result = predictor.load_model(test_model_path, test_preprocessor_path)
            
            self.assertTrue(result)
            
            # Tahmin yap
            prediction_result = predictor.predict_single(self.test_data)
            
            # Sonuç kontrolü
            self.assertIsInstance(prediction_result, dict)
            self.assertIn('prediction', prediction_result)
            self.assertIn('confidence', prediction_result)
            
        finally:
            # Test dosyalarını temizle
            for path in [test_model_path, test_preprocessor_path]:
                if os.path.exists(path):
                    os.remove(path)
    
    def test_data_consistency(self):
        """Veri tutarlılığı testi"""
        collector = DataCollector()
        
        # Veri doğrulama
        is_valid = collector.validate_data_structure(self.test_data)
        self.assertTrue(is_valid)
        
        # Veri temizleme
        clean_data = collector.clean_data(self.test_data)
        
        # Temizleme sonrası kontrol
        self.assertFalse(clean_data.isnull().any().any())
        self.assertTrue(clean_data['Date'].is_monotonic_increasing)
        
        # OHLC tutarlılığı
        self.assertTrue((clean_data['High'] >= clean_data['Low']).all())
        self.assertTrue((clean_data['High'] >= clean_data['Open']).all())
        self.assertTrue((clean_data['High'] >= clean_data['Close']).all())
        self.assertTrue((clean_data['Low'] <= clean_data['Open']).all())
        self.assertTrue((clean_data['Low'] <= clean_data['Close']).all())
    
    def test_feature_engineering_consistency(self):
        """Özellik mühendisliği tutarlılığı testi"""
        collector = DataCollector()
        clean_data = collector.clean_data(self.test_data)
        
        engineer = FeatureEngineer()
        features_df = engineer.engineer_all_features(clean_data)
        
        # Özellik kontrolü
        self.assertGreater(len(features_df.columns), len(clean_data.columns))
        self.assertIn('Target', features_df.columns)
        
        # Hedef değişken kontrolü
        target_values = features_df['Target'].dropna()
        self.assertTrue((target_values.isin([0, 1])).all())
        
        # Hareketli ortalama kontrolü
        for period in MA_PERIODS:
            self.assertIn(f'MA_{period}', features_df.columns)
            ma_values = features_df[f'MA_{period}'].dropna()
            self.assertTrue((ma_values > 0).all())
        
        # RSI kontrolü
        rsi_values = features_df['RSI'].dropna()
        self.assertTrue((rsi_values >= 0).all())
        self.assertTrue((rsi_values <= 100).all())
    
    def test_model_performance_consistency(self):
        """Model performans tutarlılığı testi"""
        collector = DataCollector()
        clean_data = collector.clean_data(self.test_data)
        
        engineer = FeatureEngineer()
        features_df = engineer.engineer_all_features(clean_data)
        
        preprocessor = DataPreprocessor(scaler_type='standard')
        X_train, X_test, y_train, y_test = preprocessor.preprocess_training_data(
            features_df, feature_selection_method='core'
        )
        
        trainer = ModelTrainer()
        model = trainer.train_model(X_train, y_train, X_test, y_test)
        
        # Performans kontrolleri
        metrics = trainer.model_metrics['metrics']
        
        # Makul performans aralıkları
        self.assertGreater(metrics['accuracy'], 0.4)  # En az %40 doğruluk
        self.assertLess(metrics['accuracy'], 1.0)     # %100'den az
        self.assertGreater(metrics['roc_auc'], 0.5)   # En az %50 AUC
        self.assertLess(metrics['roc_auc'], 1.0)      # %100'den az
        
        # Cross-validation
        cv_results = trainer.cross_validation_evaluation(X_train, y_train)
        self.assertGreater(cv_results['accuracy']['mean'], 0.4)
        self.assertLess(cv_results['accuracy']['std'], 0.3)  # Düşük varyans
    
    def test_prediction_consistency(self):
        """Tahmin tutarlılığı testi"""
        # Modeli eğit
        trainer, preprocessor = self.test_full_pipeline_training()
        
        # Test dosya yolları
        test_model_path = os.path.join(MODELS_DIR, 'test_consistency_model.pkl')
        test_preprocessor_path = os.path.join(MODELS_DIR, 'test_consistency_preprocessor.pkl')
        
        try:
            # Modeli kaydet
            trainer.save_model(test_model_path)
            preprocessor.save_preprocessor(test_preprocessor_path)
            
            # Tahmin modülünü başlat
            predictor = CryptoPredictor()
            predictor.load_model(test_model_path, test_preprocessor_path)
            
            # Aynı veri ile birden fazla tahmin
            results = []
            for _ in range(5):
                result = predictor.predict_single(self.test_data)
                results.append(result['prediction'])
            
            # Tutarlılık kontrolü (aynı veri ile aynı sonuç)
            self.assertTrue(all(r == results[0] for r in results))
            
            # Toplu tahmin
            batch_results = predictor.predict_batch(self.test_data, days=3)
            self.assertEqual(len(batch_results), 3)
            
            # Her tahmin geçerli olmalı
            for result in batch_results:
                self.assertIn(result['prediction'], [0, 1])
                self.assertGreaterEqual(result['confidence'], 0)
                self.assertLessEqual(result['confidence'], 1)
        
        finally:
            # Test dosyalarını temizle
            for path in [test_model_path, test_preprocessor_path]:
                if os.path.exists(path):
                    os.remove(path)

if __name__ == '__main__':
    unittest.main()




