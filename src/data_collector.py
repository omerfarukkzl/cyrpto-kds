"""
Crypto-DSS Veri Toplama Modülü
Bu modül, Bitcoin fiyat verilerini toplar ve işler.
"""

import pandas as pd
import numpy as np
import requests
import time
from datetime import datetime, timedelta
import os
from typing import Optional, Dict, Any
import logging

from .config import *

# Logging ayarları
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataCollector:
    """Bitcoin veri toplama sınıfı"""
    
    def __init__(self):
        self.data_file = BTC_DATA_FILE
        self.api_url = COINGECKO_API_URL
        
    def load_historical_data(self) -> pd.DataFrame:
        """
        Mevcut CSV dosyasından tarihsel veriyi yükler
        
        Returns:
            pd.DataFrame: Bitcoin fiyat verileri
        """
        try:
            df = pd.read_csv(self.data_file)
            logger.info(f"✅ {len(df)} satır tarihsel veri yüklendi")
            return df
        except FileNotFoundError:
            logger.error(f"❌ Veri dosyası bulunamadı: {self.data_file}")
            raise
        except Exception as e:
            logger.error(f"❌ Veri yükleme hatası: {e}")
            raise
    
    def validate_data_structure(self, df: pd.DataFrame) -> bool:
        """
        Veri yapısını doğrular
        
        Args:
            df: Kontrol edilecek DataFrame
            
        Returns:
            bool: Veri yapısı geçerli mi?
        """
        required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        
        # Gerekli sütunları kontrol et
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            logger.error(f"❌ Eksik sütunlar: {missing_columns}")
            return False
        
        # Tarih sütununu datetime'a çevir
        try:
            df['Date'] = pd.to_datetime(df['Date'])
        except Exception as e:
            logger.error(f"❌ Tarih dönüştürme hatası: {e}")
            return False
        
        # Sayısal sütunları kontrol et
        numeric_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        for col in numeric_columns:
            if not pd.api.types.is_numeric_dtype(df[col]):
                logger.error(f"❌ {col} sütunu sayısal değil")
                return False
        
        # Eksik değerleri kontrol et
        missing_values = df[numeric_columns].isnull().sum()
        if missing_values.any():
            logger.warning(f"⚠️ Eksik değerler bulundu: {missing_values[missing_values > 0].to_dict()}")
        
        logger.info("✅ Veri yapısı doğrulandı")
        return True
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Veriyi temizler ve düzenler
        
        Args:
            df: Temizlenecek DataFrame
            
        Returns:
            pd.DataFrame: Temizlenmiş DataFrame
        """
        logger.info("🧹 Veri temizleme başlatılıyor...")
        
        # Tarih sütununu datetime'a çevir
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Sıralama (tarihe göre)
        df = df.sort_values('Date').reset_index(drop=True)
        
        # Duplikasyon kontrolü
        initial_count = len(df)
        df = df.drop_duplicates(subset=['Date']).reset_index(drop=True)
        if len(df) < initial_count:
            logger.info(f"🗑️ {initial_count - len(df)} duplikasyon kaldırıldı")
        
        # Eksik değerleri doldur (forward fill)
        numeric_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        for col in numeric_columns:
            if df[col].isnull().any():
                df[col] = df[col].fillna(method='ffill')
                logger.info(f"📊 {col} sütunundaki eksik değerler dolduruldu")
        
        # Volume = 0 olan satırları düzelt (ortalama ile)
        if (df['Volume'] == 0).any():
            avg_volume = df[df['Volume'] > 0]['Volume'].mean()
            df.loc[df['Volume'] == 0, 'Volume'] = avg_volume
            logger.info(f"📊 Volume=0 olan satırlar ortalama ile düzeltildi: {avg_volume:.2f}")
        
        # OHLC tutarlılığını kontrol et
        invalid_ohlc = (df['High'] < df['Low']) | (df['High'] < df['Open']) | (df['High'] < df['Close']) | (df['Low'] > df['Open']) | (df['Low'] > df['Close'])
        if invalid_ohlc.any():
            logger.warning(f"⚠️ {invalid_ohlc.sum()} geçersiz OHLC değeri bulundu")
            # Bu satırları kaldır
            df = df[~invalid_ohlc].reset_index(drop=True)
        
        logger.info(f"✅ Veri temizleme tamamlandı. {len(df)} satır kaldı")
        return df
    
    def get_data_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Veri özeti oluşturur
        
        Args:
            df: Özetlenecek DataFrame
            
        Returns:
            Dict: Veri özeti
        """
        summary = {
            'total_records': len(df),
            'date_range': {
                'start': df['Date'].min().strftime('%Y-%m-%d'),
                'end': df['Date'].max().strftime('%Y-%m-%d')
            },
            'price_range': {
                'min_close': df['Close'].min(),
                'max_close': df['Close'].max(),
                'current_close': df['Close'].iloc[-1]
            },
            'volume_stats': {
                'avg_volume': df['Volume'].mean(),
                'max_volume': df['Volume'].max()
            },
            'missing_values': df.isnull().sum().to_dict()
        }
        
        return summary
    
    def fetch_latest_data_from_api(self) -> Optional[pd.DataFrame]:
        """
        CoinGecko API'den güncel veri çeker (gelecekte kullanım için)
        
        Returns:
            pd.DataFrame: Güncel veri veya None
        """
        try:
            # Bu fonksiyon Phase 5'te geliştirilecek
            logger.info("🔄 API'den güncel veri çekme - Phase 5'te geliştirilecek")
            return None
        except Exception as e:
            logger.error(f"❌ API veri çekme hatası: {e}")
            return None

def main():
    """Test fonksiyonu"""
    print("🔍 Veri Toplama Modülü Test Ediliyor...")
    print("=" * 50)
    
    collector = DataCollector()
    
    # Veriyi yükle
    df = collector.load_historical_data()
    
    # Veri yapısını doğrula
    if collector.validate_data_structure(df):
        print("✅ Veri yapısı geçerli")
    else:
        print("❌ Veri yapısı geçersiz")
        return
    
    # Veriyi temizle
    clean_df = collector.clean_data(df)
    
    # Özet bilgileri göster
    summary = collector.get_data_summary(clean_df)
    print("\n📊 VERİ ÖZETİ:")
    print(f"📅 Tarih Aralığı: {summary['date_range']['start']} - {summary['date_range']['end']}")
    print(f"📈 Toplam Kayıt: {summary['total_records']}")
    print(f"💰 Fiyat Aralığı: ${summary['price_range']['min_close']:.2f} - ${summary['price_range']['max_close']:.2f}")
    print(f"💵 Güncel Fiyat: ${summary['price_range']['current_close']:.2f}")
    print(f"📊 Ortalama Hacim: {summary['volume_stats']['avg_volume']:,.0f}")
    
    print("\n✅ Veri toplama modülü test edildi!")

if __name__ == "__main__":
    main()




