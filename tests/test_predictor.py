"""
Crypto-DSS Predictor Test Modülü
"""

import unittest
import pandas as pd
import numpy as np
import sys
import os

# Proje modüllerini import et
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.predictor import CryptoPredictor
from src.config import *

class TestCryptoPredictor(unittest.TestCase):
    """CryptoPredictor sınıfı için testler"""
    
    def setUp(self):
        """Test öncesi hazırlık"""
        self.predictor = CryptoPredictor()
        
        # Test verisi oluştur
        dates = pd.date_range('2023-01-01', periods=50, freq='D')
        np.random.seed(42)
        
        self.test_data = pd.DataFrame({
            'Date': dates,
            'Open': 100 + np.cumsum(np.random.randn(50) * 0.1),
            'High': 105 + np.cumsum(np.random.randn(50) * 0.1),
            'Low': 95 + np.cumsum(np.random.randn(50) * 0.1),
            'Close': 100 + np.cumsum(np.random.randn(50) * 0.1),
            'Volume': np.random.randint(1000000, 2000000, 50)
        })
        
        # OHLC tutarlılığı
        self.test_data['High'] = np.maximum(self.test_data['High'], self.test_data['Low'] + 1)
        self.test_data['High'] = np.maximum(self.test_data['High'], self.test_data['Open'])
        self.test_data['High'] = np.maximum(self.test_data['High'], self.test_data['Close'])
        self.test_data['Low'] = np.minimum(self.test_data['Low'], self.test_data['Open'])
        self.test_data['Low'] = np.minimum(self.test_data['Low'], self.test_data['Close'])
    
    def test_load_model_success(self):
        """Model yükleme başarı testi"""
        if os.path.exists(MODEL_FILE):
            result = self.predictor.load_model()
            self.assertTrue(result)
            self.assertTrue(self.predictor.model_loaded)
            self.assertIsNotNone(self.predictor.model)
            self.assertIsNotNone(self.predictor.preprocessor)
        else:
            self.skipTest("Model dosyası bulunamadı")
    
    def test_load_model_failure(self):
        """Model yükleme başarısızlık testi"""
        result = self.predictor.load_model("nonexistent_model.pkl")
        self.assertFalse(result)
        self.assertFalse(self.predictor.model_loaded)
    
    def test_prepare_prediction_data(self):
        """Tahmin verisi hazırlama testi"""
        if not self.predictor.model_loaded:
            if os.path.exists(MODEL_FILE):
                self.predictor.load_model()
            else:
                self.skipTest("Model dosyası bulunamadı")
        
        prepared_data = self.predictor.prepare_prediction_data(self.test_data)
        
        # Veri kontrolü
        self.assertIsInstance(prepared_data, pd.DataFrame)
        self.assertEqual(len(prepared_data), 1)  # Son satır
        self.assertGreater(len(prepared_data.columns), len(self.test_data.columns))
    
    def test_predict_single(self):
        """Tek tahmin testi"""
        if not self.predictor.model_loaded:
            if os.path.exists(MODEL_FILE):
                self.predictor.load_model()
            else:
                self.skipTest("Model dosyası bulunamadı")
        
        result = self.predictor.predict_single(self.test_data)
        
        # Sonuç kontrolü
        self.assertIsInstance(result, dict)
        self.assertIn('prediction', result)
        self.assertIn('prediction_text', result)
        self.assertIn('confidence', result)
        self.assertIn('probabilities', result)
        self.assertIn('timestamp', result)
        self.assertIn('current_price', result)
        
        # Değer kontrolü
        self.assertIn(result['prediction'], [0, 1])
        self.assertIn(result['prediction_text'], ['Yükseliş Potansiyeli', 'Düşüş Potansiyeli'])
        self.assertGreaterEqual(result['confidence'], 0)
        self.assertLessEqual(result['confidence'], 1)
        
        # Olasılık kontrolü
        self.assertIn('up_probability', result['probabilities'])
        self.assertIn('down_probability', result['probabilities'])
        self.assertAlmostEqual(
            result['probabilities']['up_probability'] + result['probabilities']['down_probability'], 
            1.0, places=5
        )
    
    def test_predict_batch(self):
        """Toplu tahmin testi"""
        if not self.predictor.model_loaded:
            if os.path.exists(MODEL_FILE):
                self.predictor.load_model()
            else:
                self.skipTest("Model dosyası bulunamadı")
        
        results = self.predictor.predict_batch(self.test_data, days=3)
        
        # Sonuç kontrolü
        self.assertIsInstance(results, list)
        self.assertEqual(len(results), 3)
        
        # Her sonuç kontrolü
        for result in results:
            self.assertIsInstance(result, dict)
            self.assertIn('prediction', result)
            self.assertIn('date', result)
            self.assertIn('confidence', result)
    
    def test_get_prediction_summary(self):
        """Tahmin özeti testi"""
        # Test sonuçları oluştur
        test_results = [
            {'prediction': 1, 'confidence': 0.8, 'probabilities': {'up_probability': 0.8, 'down_probability': 0.2}},
            {'prediction': 0, 'confidence': 0.7, 'probabilities': {'up_probability': 0.3, 'down_probability': 0.7}},
            {'prediction': 1, 'confidence': 0.9, 'probabilities': {'up_probability': 0.9, 'down_probability': 0.1}}
        ]
        
        summary = self.predictor.get_prediction_summary(test_results)
        
        # Özet kontrolü
        self.assertIsInstance(summary, dict)
        self.assertIn('total_predictions', summary)
        self.assertIn('up_predictions', summary)
        self.assertIn('down_predictions', summary)
        self.assertIn('average_confidence', summary)
        self.assertIn('recent_trend', summary)
        
        # Değer kontrolü
        self.assertEqual(summary['total_predictions'], 3)
        self.assertEqual(summary['up_predictions'], 2)
        self.assertEqual(summary['down_predictions'], 1)
        self.assertGreater(summary['average_confidence'], 0)
    
    def test_get_model_info(self):
        """Model bilgileri testi"""
        if not self.predictor.model_loaded:
            if os.path.exists(MODEL_FILE):
                self.predictor.load_model()
            else:
                self.skipTest("Model dosyası bulunamadı")
        
        model_info = self.predictor.get_model_info()
        
        # Bilgi kontrolü
        self.assertIsInstance(model_info, dict)
        self.assertIn('model_type', model_info)
        self.assertIn('features_count', model_info)
        self.assertIn('model_loaded', model_info)
        
        # Değer kontrolü
        self.assertEqual(model_info['model_type'], 'RandomForestClassifier')
        self.assertGreater(model_info['features_count'], 0)
        self.assertTrue(model_info['model_loaded'])
    
    def test_model_not_loaded_error(self):
        """Model yüklenmemiş hata testi"""
        predictor = CryptoPredictor()  # Yeni predictor, model yüklenmemiş
        
        with self.assertRaises(ValueError):
            predictor.predict_single(self.test_data)
        
        with self.assertRaises(ValueError):
            predictor.predict_batch(self.test_data)

if __name__ == '__main__':
    unittest.main()




