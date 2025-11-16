"""
Crypto-DSS ModelTrainer Test Modülü
"""

import unittest
import pandas as pd
import numpy as np
import sys
import os

# Proje modüllerini import et
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.model_trainer import ModelTrainer
from src.config import *

class TestModelTrainer(unittest.TestCase):
    """ModelTrainer sınıfı için testler"""
    
    def setUp(self):
        """Test öncesi hazırlık"""
        self.trainer = ModelTrainer()
        
        # Test verisi oluştur
        np.random.seed(42)
        n_samples = 100
        n_features = 10
        
        self.X_train = pd.DataFrame(
            np.random.randn(n_samples, n_features),
            columns=[f'feature_{i}' for i in range(n_features)]
        )
        
        self.y_train = pd.Series(np.random.randint(0, 2, n_samples))
        
        self.X_test = pd.DataFrame(
            np.random.randn(20, n_features),
            columns=[f'feature_{i}' for i in range(n_features)]
        )
        
        self.y_test = pd.Series(np.random.randint(0, 2, 20))
    
    def test_create_base_model(self):
        """Temel model oluşturma testi"""
        model = self.trainer.create_base_model()
        
        # Model türü kontrolü
        self.assertIsNotNone(model)
        self.assertEqual(model.__class__.__name__, 'RandomForestClassifier')
        
        # Parametre kontrolü
        self.assertEqual(model.n_estimators, RF_N_ESTIMATORS)
        self.assertEqual(model.max_depth, RF_MAX_DEPTH)
    
    def test_train_model(self):
        """Model eğitimi testi"""
        model = self.trainer.train_model(
            self.X_train, self.y_train, 
            self.X_test, self.y_test
        )
        
        # Model kontrolü
        self.assertIsNotNone(model)
        self.assertIsNotNone(self.trainer.model)
        
        # Metrikler kontrolü
        self.assertIsNotNone(self.trainer.model_metrics)
        self.assertIn('metrics', self.trainer.model_metrics)
        
        # Özellik önemleri kontrolü
        self.assertIsNotNone(self.trainer.feature_importance)
        self.assertEqual(len(self.trainer.feature_importance), len(self.X_train.columns))
    
    def test_cross_validation_evaluation(self):
        """Cross-validation değerlendirmesi testi"""
        # Önce modeli eğit
        self.trainer.train_model(
            self.X_train, self.y_train, 
            self.X_test, self.y_test
        )
        
        cv_results = self.trainer.cross_validation_evaluation(self.X_train, self.y_train)
        
        # Sonuç kontrolü
        self.assertIsInstance(cv_results, dict)
        self.assertIn('accuracy', cv_results)
        self.assertIn('precision', cv_results)
        self.assertIn('recall', cv_results)
        self.assertIn('f1', cv_results)
        self.assertIn('roc_auc', cv_results)
        
        # Değer aralığı kontrolü
        for metric in cv_results:
            self.assertGreaterEqual(cv_results[metric]['mean'], 0)
            self.assertLessEqual(cv_results[metric]['mean'], 1)
    
    def test_calculate_feature_importance(self):
        """Özellik önem hesaplama testi"""
        # Önce modeli eğit
        self.trainer.train_model(
            self.X_train, self.y_train, 
            self.X_test, self.y_test
        )
        
        feature_importance = self.trainer.calculate_feature_importance(self.X_train.columns)
        
        # DataFrame kontrolü
        self.assertIsInstance(feature_importance, pd.DataFrame)
        self.assertIn('feature', feature_importance.columns)
        self.assertIn('importance', feature_importance.columns)
        
        # Değer kontrolü
        self.assertTrue((feature_importance['importance'] >= 0).all())
        self.assertAlmostEqual(feature_importance['importance'].sum(), 1.0, places=5)
    
    def test_evaluate_model(self):
        """Model değerlendirme testi"""
        # Önce modeli eğit
        self.trainer.train_model(
            self.X_train, self.y_train, 
            self.X_test, self.y_test
        )
        
        metrics = self.trainer.model_metrics['metrics']
        
        # Metrik kontrolü
        self.assertIn('accuracy', metrics)
        self.assertIn('precision', metrics)
        self.assertIn('recall', metrics)
        self.assertIn('f1', metrics)
        self.assertIn('roc_auc', metrics)
        
        # Değer aralığı kontrolü
        for metric_name, metric_value in metrics.items():
            self.assertGreaterEqual(metric_value, 0)
            self.assertLessEqual(metric_value, 1)
    
    def test_save_and_load_model(self):
        """Model kaydetme ve yükleme testi"""
        # Önce modeli eğit
        self.trainer.train_model(
            self.X_train, self.y_train, 
            self.X_test, self.y_test
        )
        
        # Test dosya yolu
        test_model_path = os.path.join(MODELS_DIR, 'test_model.pkl')
        
        try:
            # Modeli kaydet
            self.trainer.save_model(test_model_path)
            self.assertTrue(os.path.exists(test_model_path))
            
            # Yeni trainer oluştur ve modeli yükle
            new_trainer = ModelTrainer()
            new_trainer.load_model(test_model_path)
            
            # Model kontrolü
            self.assertIsNotNone(new_trainer.model)
            self.assertIsNotNone(new_trainer.feature_importance)
            
        finally:
            # Test dosyasını temizle
            if os.path.exists(test_model_path):
                os.remove(test_model_path)
    
    def test_get_model_summary(self):
        """Model özeti testi"""
        # Önce modeli eğit
        self.trainer.train_model(
            self.X_train, self.y_train, 
            self.X_test, self.y_test
        )
        
        summary = self.trainer.get_model_summary()
        
        # Özet kontrolü
        self.assertIsInstance(summary, dict)
        self.assertIn('model_type', summary)
        self.assertIn('feature_count', summary)
        self.assertIn('metrics', summary)
        
        # Değer kontrolü
        self.assertEqual(summary['model_type'], 'RandomForestClassifier')
        self.assertEqual(summary['feature_count'], len(self.X_train.columns))

if __name__ == '__main__':
    unittest.main()




