"""
Crypto-DSS Veri Ön İşleme Modülü
Bu modül, özellik mühendisliği sonrası veriyi model eğitimi için hazırlar.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from sklearn.model_selection import train_test_split
from typing import Dict, List, Tuple, Any, Optional
import logging
import joblib
import os
from .config import *

logger = logging.getLogger(__name__)

class DataPreprocessor:
    """Veri ön işleme sınıfı"""
    
    def __init__(self, scaler_type: str = 'standard'):
        """
        Args:
            scaler_type: Ölçeklendirme türü ('standard', 'minmax', 'robust')
        """
        self.scaler_type = scaler_type
        self.scaler = None
        self.feature_columns = []
        self.target_column = 'Target'
        self.preprocessing_stats = {}
        
        # Scaler seçimi
        if scaler_type == 'standard':
            self.scaler = StandardScaler()
        elif scaler_type == 'minmax':
            self.scaler = MinMaxScaler()
        elif scaler_type == 'robust':
            self.scaler = RobustScaler()
        else:
            raise ValueError(f"Geçersiz scaler türü: {scaler_type}")
    
    def select_features(self, df: pd.DataFrame, feature_selection_method: str = 'all') -> pd.DataFrame:
        """
        Özellik seçimi yapar
        
        Args:
            df: Özellik mühendisliği yapılmış DataFrame
            feature_selection_method: Özellik seçim yöntemi
            
        Returns:
            pd.DataFrame: Seçilmiş özellikler
        """
        logger.info(f"🎯 Özellik seçimi yapılıyor ({feature_selection_method})...")
        
        # Hedef değişken ve temel sütunları ayır
        exclude_columns = [
            'SNo', 'Name', 'Symbol', 'Date', 'Target', 'Target_Percentage', 
            'Target_Category', 'Future_Close'
        ]
        
        # Sayısal özellikleri seç
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        self.feature_columns = [col for col in numeric_columns if col not in exclude_columns]
        
        if feature_selection_method == 'all':
            # Tüm özellikleri kullan
            selected_features = self.feature_columns
        elif feature_selection_method == 'core':
            # Temel özellikleri seç
            core_features = [
                'MA_7', 'MA_14', 'MA_30', 'Close_vs_MA_7', 'Close_vs_MA_14', 'Close_vs_MA_30',
                'RSI', 'RSI_Overbought', 'RSI_Oversold',
                'Volume_Ratio', 'Volume_Momentum',
                'Daily_Return', 'Daily_Volatility', 'Price_Position',
                'MACD', 'MACD_Histogram'
            ]
            selected_features = [col for col in core_features if col in self.feature_columns]
        else:
            selected_features = self.feature_columns
        
        self.feature_columns = selected_features
        logger.info(f"✅ {len(self.feature_columns)} özellik seçildi")
        
        return df[self.feature_columns + [self.target_column]]
    
    def handle_outliers(self, df: pd.DataFrame, method: str = 'iqr') -> pd.DataFrame:
        """
        Aykırı değerleri işler
        
        Args:
            df: İşlenecek DataFrame
            method: Aykırı değer işleme yöntemi
            
        Returns:
            pd.DataFrame: Aykırı değerler işlenmiş DataFrame
        """
        logger.info(f"🔍 Aykırı değerler işleniyor ({method})...")
        
        df = df.copy()
        outlier_count = 0
        
        for column in self.feature_columns:
            if column in df.columns:
                if method == 'iqr':
                    # IQR yöntemi
                    Q1 = df[column].quantile(0.25)
                    Q3 = df[column].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    
                    # Aykırı değerleri sınırlarla değiştir
                    outliers = (df[column] < lower_bound) | (df[column] > upper_bound)
                    if outliers.any():
                        df.loc[df[column] < lower_bound, column] = lower_bound
                        df.loc[df[column] > upper_bound, column] = upper_bound
                        outlier_count += outliers.sum()
                
                elif method == 'zscore':
                    # Z-score yöntemi
                    z_scores = np.abs((df[column] - df[column].mean()) / df[column].std())
                    outliers = z_scores > 3
                    if outliers.any():
                        # Aykırı değerleri ortalama ile değiştir
                        df.loc[outliers, column] = df[column].mean()
                        outlier_count += outliers.sum()
        
        if outlier_count > 0:
            logger.info(f"✅ {outlier_count} aykırı değer işlendi")
        else:
            logger.info("✅ Aykırı değer bulunamadı")
        
        return df
    
    def scale_features(self, df: pd.DataFrame, fit_scaler: bool = True) -> pd.DataFrame:
        """
        Özellikleri ölçeklendirir
        
        Args:
            df: Ölçeklendirilecek DataFrame
            fit_scaler: Scaler'ı eğit (True) veya mevcut scaler'ı kullan (False)
            
        Returns:
            pd.DataFrame: Ölçeklendirilmiş DataFrame
        """
        logger.info(f"📏 Özellikler ölçeklendiriliyor ({self.scaler_type})...")
        
        df = df.copy()
        
        if fit_scaler:
            # Scaler'ı eğit
            df[self.feature_columns] = self.scaler.fit_transform(df[self.feature_columns])
            logger.info("✅ Scaler eğitildi ve özellikler ölçeklendirildi")
        else:
            # Mevcut scaler'ı kullan
            if self.scaler is None:
                raise ValueError("Scaler eğitilmemiş! Önce fit_scaler=True ile çalıştırın.")
            df[self.feature_columns] = self.scaler.transform(df[self.feature_columns])
            logger.info("✅ Mevcut scaler ile özellikler ölçeklendirildi")
        
        return df
    
    def split_data(self, df: pd.DataFrame, test_size: float = TEST_SIZE, 
                   random_state: int = RANDOM_STATE) -> Tuple[pd.DataFrame, pd.DataFrame, 
                                                              pd.Series, pd.Series]:
        """
        Veriyi eğitim ve test setlerine ayırır
        
        Args:
            df: Bölünecek DataFrame
            test_size: Test seti oranı
            random_state: Rastgele durum
            
        Returns:
            Tuple: (X_train, X_test, y_train, y_test)
        """
        logger.info(f"✂️ Veri bölünüyor (test_size={test_size})...")
        
        # Özellikler ve hedef değişken
        X = df[self.feature_columns]
        y = df[self.target_column]
        
        # Veriyi böl
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        # İstatistikleri kaydet
        self.preprocessing_stats = {
            'total_samples': len(df),
            'train_samples': len(X_train),
            'test_samples': len(X_test),
            'features_count': len(self.feature_columns),
            'target_distribution': {
                'train': y_train.value_counts().to_dict(),
                'test': y_test.value_counts().to_dict()
            }
        }
        
        logger.info(f"✅ Veri bölündü: {len(X_train)} eğitim, {len(X_test)} test")
        
        return X_train, X_test, y_train, y_test
    
    def save_preprocessor(self, filepath: str):
        """
        Ön işleme nesnesini kaydeder
        
        Args:
            filepath: Kayıt yolu
        """
        logger.info(f"💾 Ön işleme nesnesi kaydediliyor: {filepath}")
        
        preprocessor_data = {
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'target_column': self.target_column,
            'scaler_type': self.scaler_type,
            'preprocessing_stats': self.preprocessing_stats
        }
        
        joblib.dump(preprocessor_data, filepath)
        logger.info("✅ Ön işleme nesnesi kaydedildi")
    
    def load_preprocessor(self, filepath: str):
        """
        Ön işleme nesnesini yükler
        
        Args:
            filepath: Yükleme yolu
        """
        logger.info(f"📦 Ön işleme nesnesi yükleniyor: {filepath}")
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Ön işleme dosyası bulunamadı: {filepath}")
        
        preprocessor_data = joblib.load(filepath)
        
        self.scaler = preprocessor_data['scaler']
        self.feature_columns = preprocessor_data['feature_columns']
        self.target_column = preprocessor_data['target_column']
        self.scaler_type = preprocessor_data['scaler_type']
        self.preprocessing_stats = preprocessor_data['preprocessing_stats']
        
        logger.info("✅ Ön işleme nesnesi yüklendi")
    
    def preprocess_training_data(self, df: pd.DataFrame, 
                                feature_selection_method: str = 'all',
                                outlier_method: str = 'iqr') -> Tuple[pd.DataFrame, pd.DataFrame, 
                                                                     pd.Series, pd.Series]:
        """
        Eğitim verisi için tam ön işleme pipeline'ı
        
        Args:
            df: Ham veri
            feature_selection_method: Özellik seçim yöntemi
            outlier_method: Aykırı değer işleme yöntemi
            
        Returns:
            Tuple: (X_train, X_test, y_train, y_test)
        """
        logger.info("🚀 Eğitim verisi ön işleme pipeline'ı başlatılıyor...")
        print("=" * 60)
        
        # 1. Özellik seçimi
        df_selected = self.select_features(df, feature_selection_method)
        
        # 2. Aykırı değer işleme
        df_cleaned = self.handle_outliers(df_selected, outlier_method)
        
        # 3. Ölçeklendirme
        df_scaled = self.scale_features(df_cleaned, fit_scaler=True)
        
        # 4. Veri bölme
        X_train, X_test, y_train, y_test = self.split_data(df_scaled)
        
        logger.info("✅ Eğitim verisi ön işleme tamamlandı")
        
        return X_train, X_test, y_train, y_test
    
    def preprocess_prediction_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Tahmin verisi için ön işleme
        
        Args:
            df: Tahmin edilecek veri
            
        Returns:
            pd.DataFrame: Ön işlenmiş veri
        """
        logger.info("🔮 Tahmin verisi ön işleme başlatılıyor...")
        
        # Özellik seçimi (eğitim sırasında seçilen özellikler)
        df_selected = df[self.feature_columns + [self.target_column] if self.target_column in df.columns else self.feature_columns]
        
        # Aykırı değer işleme
        df_cleaned = self.handle_outliers(df_selected)
        
        # Ölçeklendirme (eğitilmiş scaler ile)
        df_scaled = self.scale_features(df_cleaned, fit_scaler=False)
        
        logger.info("✅ Tahmin verisi ön işleme tamamlandı")
        
        return df_scaled
    
    def get_preprocessing_summary(self) -> Dict[str, Any]:
        """Ön işleme özetini döndürür"""
        return {
            'scaler_type': self.scaler_type,
            'feature_count': len(self.feature_columns),
            'feature_names': self.feature_columns,
            'preprocessing_stats': self.preprocessing_stats
        }
    
    def print_preprocessing_summary(self):
        """Ön işleme özetini yazdırır"""
        print("\n" + "="*60)
        print("🔧 VERİ ÖN İŞLEME ÖZETİ")
        print("="*60)
        print(f"📏 Ölçeklendirme Türü: {self.scaler_type}")
        print(f"🎯 Özellik Sayısı: {len(self.feature_columns)}")
        
        if self.preprocessing_stats:
            stats = self.preprocessing_stats
            print(f"📊 Toplam Örnek: {stats['total_samples']}")
            print(f"🏋️ Eğitim Örnekleri: {stats['train_samples']}")
            print(f"🧪 Test Örnekleri: {stats['test_samples']}")
            
            print(f"\n🎯 Hedef Değişken Dağılımı:")
            train_dist = stats['target_distribution']['train']
            test_dist = stats['target_distribution']['test']
            
            print(f"   Eğitim Seti:")
            print(f"     • Yükseliş (1): {train_dist.get(1, 0)} ({train_dist.get(1, 0)/stats['train_samples']*100:.1f}%)")
            print(f"     • Düşüş (0): {train_dist.get(0, 0)} ({train_dist.get(0, 0)/stats['train_samples']*100:.1f}%)")
            
            print(f"   Test Seti:")
            print(f"     • Yükseliş (1): {test_dist.get(1, 0)} ({test_dist.get(1, 0)/stats['test_samples']*100:.1f}%)")
            print(f"     • Düşüş (0): {test_dist.get(0, 0)} ({test_dist.get(0, 0)/stats['test_samples']*100:.1f}%)")
        
        print("="*60)

def main():
    """Test fonksiyonu"""
    print("🔧 Veri Ön İşleme Modülü Test Ediliyor...")
    print("=" * 60)
    
    # Veriyi yükle ve özellik mühendisliği yap
    from .data_collector import DataCollector
    from .feature_engineering import FeatureEngineer
    
    collector = DataCollector()
    df = collector.load_historical_data()
    clean_df = collector.clean_data(df)
    
    engineer = FeatureEngineer()
    features_df = engineer.engineer_all_features(clean_df)
    
    # Ön işleme
    preprocessor = DataPreprocessor(scaler_type='standard')
    X_train, X_test, y_train, y_test = preprocessor.preprocess_training_data(
        features_df, feature_selection_method='core'
    )
    
    # Özet bilgileri göster
    preprocessor.print_preprocessing_summary()
    
    print(f"\n📊 İşlenmiş Veri Boyutları:")
    print(f"   • X_train: {X_train.shape}")
    print(f"   • X_test: {X_test.shape}")
    print(f"   • y_train: {y_train.shape}")
    print(f"   • y_test: {y_test.shape}")
    
    print("\n✅ Veri ön işleme modülü test edildi!")

if __name__ == "__main__":
    main()




