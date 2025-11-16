"""
Crypto-DSS Özellik Mühendisliği Modülü
Bu modül, ham fiyat verilerini makine öğrenmesi için anlamlı özelliklere dönüştürür.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
import logging
from .config import *

logger = logging.getLogger(__name__)

class FeatureEngineer:
    """Özellik mühendisliği sınıfı"""
    
    def __init__(self):
        self.feature_names = []
        self.feature_stats = {}
    
    def calculate_moving_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Hareketli ortalamaları hesaplar
        
        Args:
            df: Fiyat verileri DataFrame'i
            
        Returns:
            pd.DataFrame: Hareketli ortalama özellikleri eklenmiş DataFrame
        """
        logger.info("📊 Hareketli ortalamalar hesaplanıyor...")
        
        df = df.copy()
        
        for period in MA_PERIODS:
            # Kapanış fiyatı için hareketli ortalama
            ma_col = f'MA_{period}'
            df[ma_col] = df['Close'].rolling(window=period).mean()
            
            # Hareketli ortalama ile fiyat arasındaki fark
            df[f'Close_vs_MA_{period}'] = (df['Close'] - df[ma_col]) / df[ma_col] * 100
            
            # Hareketli ortalama eğimi (trend)
            df[f'MA_{period}_slope'] = df[ma_col].diff(periods=1)
            
            self.feature_names.extend([ma_col, f'Close_vs_MA_{period}', f'MA_{period}_slope'])
            logger.info(f"✅ MA_{period} özellikleri eklendi")
        
        return df
    
    def calculate_rsi(self, df: pd.DataFrame, period: int = RSI_PERIOD) -> pd.DataFrame:
        """
        RSI (Göreceli Güç Endeksi) hesaplar
        
        Args:
            df: Fiyat verileri DataFrame'i
            period: RSI hesaplama periyodu
            
        Returns:
            pd.DataFrame: RSI özellikleri eklenmiş DataFrame
        """
        logger.info(f"📈 RSI({period}) hesaplanıyor...")
        
        df = df.copy()
        
        # Fiyat değişimlerini hesapla
        df['Price_Change'] = df['Close'].diff()
        
        # Pozitif ve negatif değişimleri ayır
        df['Gain'] = df['Price_Change'].where(df['Price_Change'] > 0, 0)
        df['Loss'] = -df['Price_Change'].where(df['Price_Change'] < 0, 0)
        
        # Ortalama kazanç ve kayıp
        df['Avg_Gain'] = df['Gain'].rolling(window=period).mean()
        df['Avg_Loss'] = df['Loss'].rolling(window=period).mean()
        
        # RSI hesapla
        rs = df['Avg_Gain'] / df['Avg_Loss']
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # RSI sinyalleri
        df['RSI_Overbought'] = (df['RSI'] > 70).astype(int)
        df['RSI_Oversold'] = (df['RSI'] < 30).astype(int)
        df['RSI_Neutral'] = ((df['RSI'] >= 30) & (df['RSI'] <= 70)).astype(int)
        
        # RSI momentum
        df['RSI_Momentum'] = df['RSI'].diff()
        
        self.feature_names.extend(['RSI', 'RSI_Overbought', 'RSI_Oversold', 'RSI_Neutral', 'RSI_Momentum'])
        logger.info(f"✅ RSI({period}) özellikleri eklendi")
        
        return df
    
    def calculate_volume_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Hacim tabanlı özellikler hesaplar
        
        Args:
            df: Fiyat verileri DataFrame'i
            
        Returns:
            pd.DataFrame: Hacim özellikleri eklenmiş DataFrame
        """
        logger.info("📊 Hacim özellikleri hesaplanıyor...")
        
        df = df.copy()
        
        # Hacim hareketli ortalaması
        df['Volume_MA'] = df['Volume'].rolling(window=VOLUME_MA_PERIOD).mean()
        
        # Hacim oranı (günlük hacim / ortalama hacim)
        df['Volume_Ratio'] = df['Volume'] / df['Volume_MA']
        
        # Hacim momentum
        df['Volume_Momentum'] = df['Volume'].pct_change()
        
        # Fiyat-hacim korelasyonu (son 7 gün)
        df['Price_Volume_Corr'] = df['Close'].rolling(window=7).corr(df['Volume'])
        
        # Hacim ağırlıklı ortalama fiyat (VWAP benzeri)
        df['VWAP'] = (df['Volume'] * (df['High'] + df['Low'] + df['Close']) / 3).rolling(window=7).sum() / df['Volume'].rolling(window=7).sum()
        
        self.feature_names.extend(['Volume_MA', 'Volume_Ratio', 'Volume_Momentum', 'Price_Volume_Corr', 'VWAP'])
        logger.info("✅ Hacim özellikleri eklendi")
        
        return df
    
    def calculate_price_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Fiyat tabanlı özellikler hesaplar
        
        Args:
            df: Fiyat verileri DataFrame'i
            
        Returns:
            pd.DataFrame: Fiyat özellikleri eklenmiş DataFrame
        """
        logger.info("💰 Fiyat özellikleri hesaplanıyor...")
        
        df = df.copy()
        
        # Günlük fiyat değişimi
        df['Daily_Return'] = df['Close'].pct_change()
        
        # Günlük volatilite (High-Low oranı)
        df['Daily_Volatility'] = (df['High'] - df['Low']) / df['Close']
        
        # Fiyat pozisyonu (günlük aralıkta nerede)
        df['Price_Position'] = (df['Close'] - df['Low']) / (df['High'] - df['Low'])
        
        # Bollinger Bands benzeri özellikler
        df['Price_Std'] = df['Close'].rolling(window=20).std()
        df['Price_Upper_Band'] = df['Close'].rolling(window=20).mean() + (2 * df['Price_Std'])
        df['Price_Lower_Band'] = df['Close'].rolling(window=20).mean() - (2 * df['Price_Std'])
        df['Price_Band_Position'] = (df['Close'] - df['Price_Lower_Band']) / (df['Price_Upper_Band'] - df['Price_Lower_Band'])
        
        # Fiyat momentum (farklı periyotlar)
        for period in [1, 3, 7]:
            df[f'Price_Momentum_{period}'] = df['Close'].pct_change(periods=period)
        
        # Gap (açılış-kapanış farkı)
        df['Gap'] = (df['Open'] - df['Close'].shift(1)) / df['Close'].shift(1)
        
        self.feature_names.extend([
            'Daily_Return', 'Daily_Volatility', 'Price_Position', 'Price_Std',
            'Price_Upper_Band', 'Price_Lower_Band', 'Price_Band_Position',
            'Price_Momentum_1', 'Price_Momentum_3', 'Price_Momentum_7', 'Gap'
        ])
        logger.info("✅ Fiyat özellikleri eklendi")
        
        return df
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Teknik göstergeleri hesaplar
        
        Args:
            df: Fiyat verileri DataFrame'i
            
        Returns:
            pd.DataFrame: Teknik göstergeler eklenmiş DataFrame
        """
        logger.info("🔧 Teknik göstergeler hesaplanıyor...")
        
        df = df.copy()
        
        # MACD (Moving Average Convergence Divergence)
        ema_12 = df['Close'].ewm(span=12).mean()
        ema_26 = df['Close'].ewm(span=26).mean()
        df['MACD'] = ema_12 - ema_26
        df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
        df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
        
        # Stochastic Oscillator
        low_14 = df['Low'].rolling(window=14).min()
        high_14 = df['High'].rolling(window=14).max()
        df['Stoch_K'] = 100 * (df['Close'] - low_14) / (high_14 - low_14)
        df['Stoch_D'] = df['Stoch_K'].rolling(window=3).mean()
        
        # Williams %R
        df['Williams_R'] = -100 * (high_14 - df['Close']) / (high_14 - low_14)
        
        # Commodity Channel Index (CCI)
        typical_price = (df['High'] + df['Low'] + df['Close']) / 3
        sma_tp = typical_price.rolling(window=20).mean()
        mad = typical_price.rolling(window=20).apply(lambda x: np.mean(np.abs(x - x.mean())))
        df['CCI'] = (typical_price - sma_tp) / (0.015 * mad)
        
        self.feature_names.extend([
            'MACD', 'MACD_Signal', 'MACD_Histogram', 'Stoch_K', 'Stoch_D',
            'Williams_R', 'CCI'
        ])
        logger.info("✅ Teknik göstergeler eklendi")
        
        return df
    
    def create_target_variable(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Hedef değişkeni oluşturur (t+7 gün fiyat yönü)
        
        Args:
            df: Fiyat verileri DataFrame'i
            
        Returns:
            pd.DataFrame: Hedef değişken eklenmiş DataFrame
        """
        logger.info(f"🎯 Hedef değişken oluşturuluyor (t+{TARGET_PERIOD} gün)...")
        
        df = df.copy()
        
        # t+7 gün sonraki fiyat
        df['Future_Close'] = df['Close'].shift(-TARGET_PERIOD)
        
        # Hedef değişken: 1 = Yükseliş, 0 = Düşüş
        df['Target'] = (df['Future_Close'] > df['Close']).astype(int)
        
        # Hedef değişken yüzdesi
        df['Target_Percentage'] = (df['Future_Close'] - df['Close']) / df['Close'] * 100
        
        # Hedef değişken kategorileri
        df['Target_Category'] = pd.cut(
            df['Target_Percentage'],
            bins=[-np.inf, -5, -2, 2, 5, np.inf],
            labels=['Strong_Down', 'Down', 'Neutral', 'Up', 'Strong_Up']
        )
        
        self.feature_names.extend(['Target', 'Target_Percentage', 'Target_Category'])
        logger.info(f"✅ Hedef değişken oluşturuldu (t+{TARGET_PERIOD} gün)")
        
        return df
    
    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Eksik değerleri işler
        
        Args:
            df: İşlenecek DataFrame
            
        Returns:
            pd.DataFrame: Eksik değerler işlenmiş DataFrame
        """
        logger.info("🔧 Eksik değerler işleniyor...")
        
        df = df.copy()
        
        # Eksik değer sayısını kontrol et
        missing_before = df.isnull().sum().sum()
        
        # Sayısal sütunlar için forward fill, sonra backward fill
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        df[numeric_columns] = df[numeric_columns].fillna(method='ffill').fillna(method='bfill')
        
        # Kategorik sütunlar için mode ile doldur
        categorical_columns = df.select_dtypes(include=['object', 'category']).columns
        for col in categorical_columns:
            if df[col].isnull().any():
                if df[col].dtype.name == 'category':
                    # Kategorik sütun için yeni kategori ekle
                    if 'Unknown' not in df[col].cat.categories:
                        df[col] = df[col].cat.add_categories(['Unknown'])
                    df[col] = df[col].fillna('Unknown')
                else:
                    # Normal object sütun için
                    mode_value = df[col].mode()[0] if not df[col].mode().empty else 'Unknown'
                    df[col] = df[col].fillna(mode_value)
        
        missing_after = df.isnull().sum().sum()
        
        if missing_before > 0:
            logger.info(f"✅ {missing_before - missing_after} eksik değer işlendi")
        else:
            logger.info("✅ Eksik değer bulunamadı")
        
        return df
    
    def engineer_all_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Tüm özellikleri hesaplar
        
        Args:
            df: Ham fiyat verileri DataFrame'i
            
        Returns:
            pd.DataFrame: Tüm özellikler eklenmiş DataFrame
        """
        logger.info("🚀 Tüm özellikler hesaplanıyor...")
        print("=" * 60)
        
        # Özellik hesaplama sırası önemli!
        df = self.calculate_moving_averages(df)
        df = self.calculate_rsi(df)
        df = self.calculate_volume_features(df)
        df = self.calculate_price_features(df)
        df = self.calculate_technical_indicators(df)
        df = self.create_target_variable(df)
        df = self.handle_missing_values(df)
        
        # Son satırları kaldır (hedef değişken için yeterli gelecek veri yok)
        df = df.dropna().reset_index(drop=True)
        
        # Özellik istatistiklerini hesapla
        self._calculate_feature_stats(df)
        
        logger.info(f"✅ Toplam {len(self.feature_names)} özellik oluşturuldu")
        logger.info(f"✅ {len(df)} satır veri hazır")
        
        return df
    
    def _calculate_feature_stats(self, df: pd.DataFrame):
        """Özellik istatistiklerini hesaplar"""
        numeric_features = df.select_dtypes(include=[np.number]).columns
        
        self.feature_stats = {
            'total_features': len(numeric_features),
            'feature_names': list(numeric_features),
            'missing_values': df[numeric_features].isnull().sum().to_dict(),
            'feature_ranges': {}
        }
        
        for feature in numeric_features:
            self.feature_stats['feature_ranges'][feature] = {
                'min': df[feature].min(),
                'max': df[feature].max(),
                'mean': df[feature].mean(),
                'std': df[feature].std()
            }
    
    def get_feature_summary(self) -> Dict[str, Any]:
        """Özellik özetini döndürür"""
        return {
            'total_features': len(self.feature_names),
            'feature_names': self.feature_names,
            'feature_stats': self.feature_stats
        }
    
    def print_feature_summary(self):
        """Özellik özetini yazdırır"""
        print("\n" + "="*60)
        print("📊 ÖZELLİK MÜHENDİSLİĞİ ÖZETİ")
        print("="*60)
        print(f"🎯 Toplam Özellik Sayısı: {len(self.feature_names)}")
        print(f"📈 Hedef Değişken: t+{TARGET_PERIOD} gün fiyat yönü")
        
        print("\n📋 Oluşturulan Özellik Kategorileri:")
        categories = {
            'Hareketli Ortalamalar': [f for f in self.feature_names if 'MA_' in f],
            'RSI Göstergeleri': [f for f in self.feature_names if 'RSI' in f],
            'Hacim Özellikleri': [f for f in self.feature_names if 'Volume' in f or 'VWAP' in f],
            'Fiyat Özellikleri': [f for f in self.feature_names if 'Price' in f or 'Daily' in f or 'Gap' in f],
            'Teknik Göstergeler': [f for f in self.feature_names if any(x in f for x in ['MACD', 'Stoch', 'Williams', 'CCI'])],
            'Hedef Değişken': [f for f in self.feature_names if 'Target' in f]
        }
        
        for category, features in categories.items():
            if features:
                print(f"   • {category}: {len(features)} özellik")
        
        print("="*60)

def main():
    """Test fonksiyonu"""
    print("🔧 Özellik Mühendisliği Modülü Test Ediliyor...")
    print("=" * 60)
    
    # Veriyi yükle
    from .data_collector import DataCollector
    
    collector = DataCollector()
    df = collector.load_historical_data()
    clean_df = collector.clean_data(df)
    
    # Özellik mühendisliği
    engineer = FeatureEngineer()
    features_df = engineer.engineer_all_features(clean_df)
    
    # Özet bilgileri göster
    engineer.print_feature_summary()
    
    print(f"\n📊 İşlenmiş Veri Boyutu: {features_df.shape}")
    print(f"🎯 Hedef Değişken Dağılımı:")
    target_dist = features_df['Target'].value_counts()
    print(f"   • Yükseliş (1): {target_dist.get(1, 0)} kayıt ({target_dist.get(1, 0)/len(features_df)*100:.1f}%)")
    print(f"   • Düşüş (0): {target_dist.get(0, 0)} kayıt ({target_dist.get(0, 0)/len(features_df)*100:.1f}%)")
    
    print("\n✅ Özellik mühendisliği modülü test edildi!")

if __name__ == "__main__":
    main()
