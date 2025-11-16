"""
Crypto-DSS DataCollector Test Modülü
"""

import unittest
import pandas as pd
import numpy as np
import sys
import os

# Proje modüllerini import et
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data_collector import DataCollector
from src.config import *

class TestDataCollector(unittest.TestCase):
    """DataCollector sınıfı için testler"""
    
    def setUp(self):
        """Test öncesi hazırlık"""
        self.collector = DataCollector()
        self.test_data = pd.DataFrame({
            'Date': pd.to_datetime(['2023-01-01', '2023-01-02', '2023-01-03']),
            'Open': [100.0, 101.0, 102.0],
            'High': [105.0, 106.0, 107.0],
            'Low': [95.0, 96.0, 97.0],
            'Close': [103.0, 104.0, 105.0],
            'Volume': [1000000, 1100000, 1200000]
        })
    
    def test_load_historical_data(self):
        """Tarihsel veri yükleme testi"""
        df = self.collector.load_historical_data()
        
        # Temel kontroller
        self.assertIsInstance(df, pd.DataFrame)
        self.assertGreater(len(df), 0)
        self.assertIn('Date', df.columns)
        self.assertIn('Close', df.columns)
        
        # Tarih sütunu kontrolü (clean_data sonrası datetime olur)
        clean_df = self.collector.clean_data(df)
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(clean_df['Date']))
    
    def test_validate_data_structure(self):
        """Veri yapısı doğrulama testi"""
        # Geçerli veri
        result = self.collector.validate_data_structure(self.test_data)
        self.assertTrue(result)
        
        # Eksik sütun
        invalid_data = self.test_data.drop('Close', axis=1)
        result = self.collector.validate_data_structure(invalid_data)
        self.assertFalse(result)
    
    def test_clean_data(self):
        """Veri temizleme testi"""
        # Test verisine duplikasyon ekle
        dirty_data = pd.concat([self.test_data, self.test_data.iloc[[0]]], ignore_index=True)
        
        cleaned_data = self.collector.clean_data(dirty_data)
        
        # Duplikasyon kontrolü
        self.assertEqual(len(cleaned_data), len(self.test_data))
        
        # Sıralama kontrolü
        self.assertTrue(cleaned_data['Date'].is_monotonic_increasing)
    
    def test_get_data_summary(self):
        """Veri özeti testi"""
        summary = self.collector.get_data_summary(self.test_data)
        
        # Temel alanlar
        self.assertIn('total_records', summary)
        self.assertIn('date_range', summary)
        self.assertIn('price_range', summary)
        
        # Değer kontrolleri
        self.assertEqual(summary['total_records'], len(self.test_data))
        self.assertGreater(summary['price_range']['max_close'], summary['price_range']['min_close'])

if __name__ == '__main__':
    unittest.main()
