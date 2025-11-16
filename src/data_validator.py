"""
Crypto-DSS Veri Doğrulama Modülü
Bu modül, veri kalitesini kontrol eder ve raporlar.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
import logging

logger = logging.getLogger(__name__)

class DataValidator:
    """Veri doğrulama sınıfı"""
    
    def __init__(self):
        self.validation_results = {}
        self.errors = []
        self.warnings = []
    
    def validate_ohlc_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        OHLC (Open, High, Low, Close) tutarlılığını kontrol eder
        
        Args:
            df: Kontrol edilecek DataFrame
            
        Returns:
            Dict: Doğrulama sonuçları
        """
        logger.info("🔍 OHLC tutarlılığı kontrol ediliyor...")
        
        results = {
            'total_records': len(df),
            'invalid_records': 0,
            'invalid_indices': [],
            'issues': []
        }
        
        # High >= Low kontrolü
        high_low_invalid = df['High'] < df['Low']
        if high_low_invalid.any():
            invalid_count = high_low_invalid.sum()
            results['invalid_records'] += invalid_count
            results['invalid_indices'].extend(df[high_low_invalid].index.tolist())
            results['issues'].append(f"High < Low: {invalid_count} kayıt")
        
        # High >= Open kontrolü
        high_open_invalid = df['High'] < df['Open']
        if high_open_invalid.any():
            invalid_count = high_open_invalid.sum()
            results['invalid_records'] += invalid_count
            results['invalid_indices'].extend(df[high_open_invalid].index.tolist())
            results['issues'].append(f"High < Open: {invalid_count} kayıt")
        
        # High >= Close kontrolü
        high_close_invalid = df['High'] < df['Close']
        if high_close_invalid.any():
            invalid_count = high_close_invalid.sum()
            results['invalid_records'] += invalid_count
            results['invalid_indices'].extend(df[high_close_invalid].index.tolist())
            results['issues'].append(f"High < Close: {invalid_count} kayıt")
        
        # Low <= Open kontrolü
        low_open_invalid = df['Low'] > df['Open']
        if low_open_invalid.any():
            invalid_count = low_open_invalid.sum()
            results['invalid_records'] += invalid_count
            results['invalid_indices'].extend(df[low_open_invalid].index.tolist())
            results['issues'].append(f"Low > Open: {invalid_count} kayıt")
        
        # Low <= Close kontrolü
        low_close_invalid = df['Low'] > df['Close']
        if low_close_invalid.any():
            invalid_count = low_close_invalid.sum()
            results['invalid_records'] += invalid_count
            results['invalid_indices'].extend(df[low_close_invalid].index.tolist())
            results['issues'].append(f"Low > Close: {invalid_count} kayıt")
        
        # Duplikasyonları kaldır
        results['invalid_indices'] = list(set(results['invalid_indices']))
        results['invalid_records'] = len(results['invalid_indices'])
        
        if results['invalid_records'] > 0:
            self.errors.append(f"OHLC tutarsızlığı: {results['invalid_records']} kayıt")
            logger.error(f"❌ OHLC tutarsızlığı: {results['invalid_records']} kayıt")
        else:
            logger.info("✅ OHLC tutarlılığı doğrulandı")
        
        return results
    
    def validate_price_movements(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Fiyat hareketlerinin mantıklılığını kontrol eder
        
        Args:
            df: Kontrol edilecek DataFrame
            
        Returns:
            Dict: Doğrulama sonuçları
        """
        logger.info("🔍 Fiyat hareketleri kontrol ediliyor...")
        
        results = {
            'extreme_movements': 0,
            'zero_prices': 0,
            'negative_prices': 0,
            'issues': []
        }
        
        # Sıfır fiyat kontrolü
        zero_prices = (df['Close'] == 0).sum()
        if zero_prices > 0:
            results['zero_prices'] = zero_prices
            results['issues'].append(f"Sıfır fiyat: {zero_prices} kayıt")
            self.errors.append(f"Sıfır fiyat: {zero_prices} kayıt")
        
        # Negatif fiyat kontrolü
        negative_prices = (df['Close'] < 0).sum()
        if negative_prices > 0:
            results['negative_prices'] = negative_prices
            results['issues'].append(f"Negatif fiyat: {negative_prices} kayıt")
            self.errors.append(f"Negatif fiyat: {negative_prices} kayıt")
        
        # Aşırı fiyat hareketleri (günlük %50+ değişim)
        df_sorted = df.sort_values('Date')
        price_changes = df_sorted['Close'].pct_change().abs()
        extreme_movements = (price_changes > 0.5).sum()
        
        if extreme_movements > 0:
            results['extreme_movements'] = extreme_movements
            results['issues'].append(f"Aşırı fiyat hareketi (>%50): {extreme_movements} kayıt")
            self.warnings.append(f"Aşırı fiyat hareketi: {extreme_movements} kayıt")
        
        if results['zero_prices'] == 0 and results['negative_prices'] == 0:
            logger.info("✅ Fiyat hareketleri doğrulandı")
        
        return results
    
    def validate_volume_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Hacim verilerini kontrol eder
        
        Args:
            df: Kontrol edilecek DataFrame
            
        Returns:
            Dict: Doğrulama sonuçları
        """
        logger.info("🔍 Hacim verileri kontrol ediliyor...")
        
        results = {
            'zero_volume': 0,
            'negative_volume': 0,
            'missing_volume': 0,
            'issues': []
        }
        
        # Sıfır hacim kontrolü
        zero_volume = (df['Volume'] == 0).sum()
        if zero_volume > 0:
            results['zero_volume'] = zero_volume
            results['issues'].append(f"Sıfır hacim: {zero_volume} kayıt")
            self.warnings.append(f"Sıfır hacim: {zero_volume} kayıt")
        
        # Negatif hacim kontrolü
        negative_volume = (df['Volume'] < 0).sum()
        if negative_volume > 0:
            results['negative_volume'] = negative_volume
            results['issues'].append(f"Negatif hacim: {negative_volume} kayıt")
            self.errors.append(f"Negatif hacim: {negative_volume} kayıt")
        
        # Eksik hacim kontrolü
        missing_volume = df['Volume'].isnull().sum()
        if missing_volume > 0:
            results['missing_volume'] = missing_volume
            results['issues'].append(f"Eksik hacim: {missing_volume} kayıt")
            self.errors.append(f"Eksik hacim: {missing_volume} kayıt")
        
        if results['zero_volume'] == 0 and results['negative_volume'] == 0 and results['missing_volume'] == 0:
            logger.info("✅ Hacim verileri doğrulandı")
        
        return results
    
    def validate_date_consistency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Tarih tutarlılığını kontrol eder
        
        Args:
            df: Kontrol edilecek DataFrame
            
        Returns:
            Dict: Doğrulama sonuçları
        """
        logger.info("🔍 Tarih tutarlılığı kontrol ediliyor...")
        
        results = {
            'duplicate_dates': 0,
            'missing_dates': 0,
            'future_dates': 0,
            'issues': []
        }
        
        # Duplikasyon kontrolü
        duplicate_dates = df['Date'].duplicated().sum()
        if duplicate_dates > 0:
            results['duplicate_dates'] = duplicate_dates
            results['issues'].append(f"Duplikasyon tarih: {duplicate_dates} kayıt")
            self.errors.append(f"Duplikasyon tarih: {duplicate_dates} kayıt")
        
        # Eksik tarih kontrolü
        missing_dates = df['Date'].isnull().sum()
        if missing_dates > 0:
            results['missing_dates'] = missing_dates
            results['issues'].append(f"Eksik tarih: {missing_dates} kayıt")
            self.errors.append(f"Eksik tarih: {missing_dates} kayıt")
        
        # Gelecek tarih kontrolü
        today = pd.Timestamp.now().normalize()
        future_dates = (df['Date'] > today).sum()
        if future_dates > 0:
            results['future_dates'] = future_dates
            results['issues'].append(f"Gelecek tarih: {future_dates} kayıt")
            self.warnings.append(f"Gelecek tarih: {future_dates} kayıt")
        
        if results['duplicate_dates'] == 0 and results['missing_dates'] == 0:
            logger.info("✅ Tarih tutarlılığı doğrulandı")
        
        return results
    
    def run_full_validation(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Tüm doğrulama kontrollerini çalıştırır
        
        Args:
            df: Doğrulanacak DataFrame
            
        Returns:
            Dict: Tüm doğrulama sonuçları
        """
        logger.info("🔍 Tam veri doğrulama başlatılıyor...")
        
        # Tüm kontrolleri çalıştır
        ohlc_results = self.validate_ohlc_consistency(df)
        price_results = self.validate_price_movements(df)
        volume_results = self.validate_volume_data(df)
        date_results = self.validate_date_consistency(df)
        
        # Genel sonuçları topla
        full_results = {
            'ohlc_validation': ohlc_results,
            'price_validation': price_results,
            'volume_validation': volume_results,
            'date_validation': date_results,
            'summary': {
                'total_errors': len(self.errors),
                'total_warnings': len(self.warnings),
                'errors': self.errors,
                'warnings': self.warnings,
                'data_quality_score': self._calculate_quality_score(df)
            }
        }
        
        # Sonuçları raporla
        self._print_validation_report(full_results)
        
        return full_results
    
    def _calculate_quality_score(self, df: pd.DataFrame) -> float:
        """
        Veri kalite skorunu hesaplar (0-100)
        
        Args:
            df: Skorlanacak DataFrame
            
        Returns:
            float: Kalite skoru
        """
        total_records = len(df)
        if total_records == 0:
            return 0.0
        
        # Hata puanları
        error_penalty = len(self.errors) * 10  # Her hata -10 puan
        warning_penalty = len(self.warnings) * 2  # Her uyarı -2 puan
        
        # Eksik değer puanı
        missing_penalty = df.isnull().sum().sum() / (total_records * len(df.columns)) * 20
        
        # Toplam puan
        score = max(0, 100 - error_penalty - warning_penalty - missing_penalty)
        
        return round(score, 2)
    
    def _print_validation_report(self, results: Dict[str, Any]):
        """Doğrulama raporunu yazdırır"""
        print("\n" + "="*60)
        print("📊 VERİ DOĞRULAMA RAPORU")
        print("="*60)
        
        summary = results['summary']
        print(f"🎯 Veri Kalite Skoru: {summary['data_quality_score']}/100")
        print(f"❌ Toplam Hata: {summary['total_errors']}")
        print(f"⚠️ Toplam Uyarı: {summary['total_warnings']}")
        
        if summary['errors']:
            print("\n❌ HATALAR:")
            for error in summary['errors']:
                print(f"   • {error}")
        
        if summary['warnings']:
            print("\n⚠️ UYARILAR:")
            for warning in summary['warnings']:
                print(f"   • {warning}")
        
        if not summary['errors'] and not summary['warnings']:
            print("\n✅ Tüm doğrulamalar başarılı!")
        
        print("="*60)

def main():
    """Test fonksiyonu"""
    print("🔍 Veri Doğrulama Modülü Test Ediliyor...")
    print("=" * 50)
    
    # Test verisi oluştur
    from .data_collector import DataCollector
    
    collector = DataCollector()
    df = collector.load_historical_data()
    clean_df = collector.clean_data(df)
    
    # Doğrulama çalıştır
    validator = DataValidator()
    results = validator.run_full_validation(clean_df)
    
    print("\n✅ Veri doğrulama modülü test edildi!")

if __name__ == "__main__":
    main()




