"""
Crypto-DSS FeatureEngineering Test Modülü
"""

import unittest
import pandas as pd
import numpy as np
import sys
import os

# Proje modüllerini import et
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.feature_engineering import FeatureEngineer
from src.config import *

class TestFeatureEngineering(unittest.TestCase):
    """FeatureEngineer sınıfı için testler"""
    
    def setUp(self):
        """Test öncesi hazırlık"""
        self.engineer = FeatureEngineer()
        
        # Test verisi oluştur (30 günlük)
        dates = pd.date_range('2023-01-01', periods=30, freq='D')
        np.random.seed(42)
        
        self.test_data = pd.DataFrame({
            'Date': dates,
            'Open': 100 + np.cumsum(np.random.randn(30) * 0.1),
            'High': 105 + np.cumsum(np.random.randn(30) * 0.1),
            'Low': 95 + np.cumsum(np.random.randn(30) * 0.1),
            'Close': 100 + np.cumsum(np.random.randn(30) * 0.1),
            'Volume': np.random.randint(1000000, 2000000, 30)
        })
        
        # High >= Low kontrolü
        self.test_data['High'] = np.maximum(self.test_data['High'], self.test_data['Low'] + 1)
        self.test_data['High'] = np.maximum(self.test_data['High'], self.test_data['Open'])
        self.test_data['High'] = np.maximum(self.test_data['High'], self.test_data['Close'])
        self.test_data['Low'] = np.minimum(self.test_data['Low'], self.test_data['Open'])
        self.test_data['Low'] = np.minimum(self.test_data['Low'], self.test_data['Close'])
    
    def test_calculate_moving_averages(self):
        """Hareketli ortalama hesaplama testi"""
        result = self.engineer.calculate_moving_averages(self.test_data)
        
        # Sütun kontrolü
        for period in MA_PERIODS:
            self.assertIn(f'MA_{period}', result.columns)
            self.assertIn(f'Close_vs_MA_{period}', result.columns)
            self.assertIn(f'MA_{period}_slope', result.columns)
        
        # Değer kontrolü
        self.assertFalse(result[f'MA_7'].isnull().all())
    
    def test_calculate_rsi(self):
        """RSI hesaplama testi"""
        result = self.engineer.calculate_rsi(self.test_data)
        
        # Sütun kontrolü
        self.assertIn('RSI', result.columns)
        self.assertIn('RSI_Overbought', result.columns)
        self.assertIn('RSI_Oversold', result.columns)
        
        # RSI değer aralığı kontrolü
        rsi_values = result['RSI'].dropna()
        if len(rsi_values) > 0:
            self.assertTrue((rsi_values >= 0).all())
            self.assertTrue((rsi_values <= 100).all())
    
    def test_calculate_volume_features(self):
        """Hacim özellikleri hesaplama testi"""
        result = self.engineer.calculate_volume_features(self.test_data)
        
        # Sütun kontrolü
        self.assertIn('Volume_MA', result.columns)
        self.assertIn('Volume_Ratio', result.columns)
        self.assertIn('Volume_Momentum', result.columns)
        
        # Değer kontrolü
        self.assertFalse(result['Volume_MA'].isnull().all())
    
    def test_calculate_price_features(self):
        """Fiyat özellikleri hesaplama testi"""
        result = self.engineer.calculate_price_features(self.test_data)
        
        # Sütun kontrolü
        self.assertIn('Daily_Return', result.columns)
        self.assertIn('Daily_Volatility', result.columns)
        self.assertIn('Price_Position', result.columns)
        
        # Değer kontrolü
        self.assertFalse(result['Daily_Return'].isnull().all())
    
    def test_calculate_technical_indicators(self):
        """Teknik göstergeler hesaplama testi"""
        result = self.engineer.calculate_technical_indicators(self.test_data)
        
        # Sütun kontrolü
        self.assertIn('MACD', result.columns)
        self.assertIn('MACD_Signal', result.columns)
        self.assertIn('Stoch_K', result.columns)
        
        # Değer kontrolü
        self.assertFalse(result['MACD'].isnull().all())
    
    def test_create_target_variable(self):
        """Hedef değişken oluşturma testi"""
        result = self.engineer.create_target_variable(self.test_data)
        
        # Sütun kontrolü
        self.assertIn('Target', result.columns)
        self.assertIn('Target_Percentage', result.columns)
        self.assertIn('Target_Category', result.columns)
        
        # Hedef değişken değerleri
        target_values = result['Target'].dropna()
        if len(target_values) > 0:
            self.assertTrue((target_values.isin([0, 1])).all())
    
    def test_handle_missing_values(self):
        """Eksik değer işleme testi"""
        # Eksik değer ekle
        data_with_missing = self.test_data.copy()
        data_with_missing.loc[5, 'Close'] = np.nan
        
        result = self.engineer.handle_missing_values(data_with_missing)
        
        # Eksik değer kontrolü
        self.assertFalse(result['Close'].isnull().any())
    
    def test_engineer_all_features(self):
        """Tüm özellikler hesaplama testi"""
        result = self.engineer.engineer_all_features(self.test_data)
        
        # Temel kontroller
        self.assertIsInstance(result, pd.DataFrame)
        self.assertGreater(len(result.columns), len(self.test_data.columns))
        
        # Hedef değişken kontrolü
        self.assertIn('Target', result.columns)
        
        # Eksik değer kontrolü
        self.assertFalse(result.isnull().any().any())

if __name__ == '__main__':
    unittest.main()




