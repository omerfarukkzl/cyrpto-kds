"""
Crypto-DSS Model Eğitimi Modülü
Bu modül, Random Forest modelini eğitir ve performansını değerlendirir.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, cross_val_score, validation_curve
from sklearn.metrics import (classification_report, confusion_matrix, accuracy_score,
                           precision_score, recall_score, f1_score, roc_auc_score,
                           roc_curve, precision_recall_curve)
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os
from typing import Dict, List, Tuple, Any, Optional
import logging
from .config import *

logger = logging.getLogger(__name__)

class ModelTrainer:
    """Model eğitimi sınıfı"""
    
    def __init__(self):
        self.model = None
        self.best_params = None
        self.training_history = {}
        self.feature_importance = None
        self.model_metrics = {}
        
    def create_base_model(self) -> RandomForestClassifier:
        """
        Temel Random Forest modeli oluşturur
        
        Returns:
            RandomForestClassifier: Temel model
        """
        logger.info("🌲 Temel Random Forest modeli oluşturuluyor...")
        
        model = RandomForestClassifier(
            n_estimators=RF_N_ESTIMATORS,
            max_depth=RF_MAX_DEPTH,
            min_samples_split=RF_MIN_SAMPLES_SPLIT,
            min_samples_leaf=RF_MIN_SAMPLES_LEAF,
            random_state=RANDOM_STATE,
            n_jobs=-1,  # Tüm CPU çekirdeklerini kullan
            class_weight='balanced'  # Sınıf dengesizliğini düzelt
        )
        
        logger.info("✅ Temel model oluşturuldu")
        return model
    
    def train_model(self, X_train: pd.DataFrame, y_train: pd.Series, 
                   X_test: pd.DataFrame, y_test: pd.Series) -> RandomForestClassifier:
        """
        Modeli eğitir
        
        Args:
            X_train: Eğitim özellikleri
            y_train: Eğitim hedef değişkeni
            X_test: Test özellikleri
            y_test: Test hedef değişkeni
            
        Returns:
            RandomForestClassifier: Eğitilmiş model
        """
        logger.info("🚀 Model eğitimi başlatılıyor...")
        
        # Temel modeli oluştur
        self.model = self.create_base_model()
        
        # Modeli eğit
        self.model.fit(X_train, y_train)
        
        # Performans değerlendirmesi
        self.evaluate_model(X_test, y_test)
        
        # Özellik önemini hesapla
        self.calculate_feature_importance(X_train.columns)
        
        logger.info("✅ Model eğitimi tamamlandı")
        
        return self.model
    
    def hyperparameter_tuning(self, X_train: pd.DataFrame, y_train: pd.Series,
                            cv_folds: int = 5) -> Dict[str, Any]:
        """
        Hiperparametre optimizasyonu yapar
        
        Args:
            X_train: Eğitim özellikleri
            y_train: Eğitim hedef değişkeni
            cv_folds: Cross-validation katları
            
        Returns:
            Dict: En iyi parametreler
        """
        logger.info("🔧 Hiperparametre optimizasyonu başlatılıyor...")
        
        # Parametre grid'i
        param_grid = {
            'n_estimators': [50, 100, 200],
            'max_depth': [5, 10, 15, None],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4],
            'max_features': ['sqrt', 'log2', None]
        }
        
        # Grid search
        grid_search = GridSearchCV(
            RandomForestClassifier(random_state=RANDOM_STATE, class_weight='balanced'),
            param_grid,
            cv=cv_folds,
            scoring='f1',
            n_jobs=-1,
            verbose=1
        )
        
        # Optimizasyonu çalıştır
        grid_search.fit(X_train, y_train)
        
        self.best_params = grid_search.best_params_
        self.model = grid_search.best_estimator_
        
        logger.info(f"✅ En iyi parametreler: {self.best_params}")
        logger.info(f"✅ En iyi CV skoru: {grid_search.best_score_:.4f}")
        
        return {
            'best_params': self.best_params,
            'best_score': grid_search.best_score_,
            'cv_results': grid_search.cv_results_
        }
    
    def cross_validation_evaluation(self, X: pd.DataFrame, y: pd.Series, 
                                  cv_folds: int = 5) -> Dict[str, Any]:
        """
        Cross-validation değerlendirmesi yapar
        
        Args:
            X: Özellikler
            y: Hedef değişken
            cv_folds: CV katları
            
        Returns:
            Dict: CV sonuçları
        """
        logger.info(f"🔄 {cv_folds}-fold cross-validation başlatılıyor...")
        
        if self.model is None:
            self.model = self.create_base_model()
        
        # Farklı metrikler için CV
        scoring_metrics = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']
        cv_results = {}
        
        for metric in scoring_metrics:
            scores = cross_val_score(self.model, X, y, cv=cv_folds, scoring=metric)
            cv_results[metric] = {
                'scores': scores,
                'mean': scores.mean(),
                'std': scores.std()
            }
            logger.info(f"✅ {metric}: {scores.mean():.4f} (+/- {scores.std() * 2:.4f})")
        
        return cv_results
    
    def evaluate_model(self, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, Any]:
        """
        Model performansını değerlendirir
        
        Args:
            X_test: Test özellikleri
            y_test: Test hedef değişkeni
            
        Returns:
            Dict: Performans metrikleri
        """
        logger.info("📊 Model performansı değerlendiriliyor...")
        
        if self.model is None:
            raise ValueError("Model eğitilmemiş!")
        
        # Tahminler
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Metrikleri hesapla
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred),
            'recall': recall_score(y_test, y_pred),
            'f1': f1_score(y_test, y_pred),
            'roc_auc': roc_auc_score(y_test, y_pred_proba)
        }
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        
        # Classification report
        class_report = classification_report(y_test, y_pred, output_dict=True)
        
        # ROC ve PR eğrileri
        fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
        precision, recall, _ = precision_recall_curve(y_test, y_pred_proba)
        
        self.model_metrics = {
            'metrics': metrics,
            'confusion_matrix': cm,
            'classification_report': class_report,
            'roc_curve': {'fpr': fpr, 'tpr': tpr},
            'pr_curve': {'precision': precision, 'recall': recall},
            'predictions': {'y_true': y_test, 'y_pred': y_pred, 'y_pred_proba': y_pred_proba}
        }
        
        # Sonuçları yazdır
        self._print_evaluation_results()
        
        return self.model_metrics
    
    def calculate_feature_importance(self, feature_names: List[str]) -> pd.DataFrame:
        """
        Özellik önemini hesaplar
        
        Args:
            feature_names: Özellik isimleri
            
        Returns:
            pd.DataFrame: Özellik önemleri
        """
        logger.info("🎯 Özellik önemleri hesaplanıyor...")
        
        if self.model is None:
            raise ValueError("Model eğitilmemiş!")
        
        # Özellik önemleri
        importance_scores = self.model.feature_importances_
        
        # DataFrame oluştur
        self.feature_importance = pd.DataFrame({
            'feature': feature_names,
            'importance': importance_scores
        }).sort_values('importance', ascending=False)
        
        logger.info("✅ Özellik önemleri hesaplandı")
        
        return self.feature_importance
    
    def plot_feature_importance(self, top_n: int = 15, save_path: Optional[str] = None):
        """
        Özellik önemini görselleştirir
        
        Args:
            top_n: Gösterilecek üst N özellik
            save_path: Kayıt yolu
        """
        if self.feature_importance is None:
            raise ValueError("Özellik önemleri hesaplanmamış!")
        
        plt.figure(figsize=(10, 8))
        
        # Üst N özelliği seç
        top_features = self.feature_importance.head(top_n)
        
        # Bar plot
        sns.barplot(data=top_features, x='importance', y='feature', palette='viridis')
        plt.title(f'En Önemli {top_n} Özellik', fontsize=16, fontweight='bold')
        plt.xlabel('Önem Skoru', fontsize=12)
        plt.ylabel('Özellik', fontsize=12)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"📊 Özellik önem grafiği kaydedildi: {save_path}")
        
        plt.show()
    
    def plot_model_performance(self, save_path: Optional[str] = None):
        """
        Model performansını görselleştirir
        
        Args:
            save_path: Kayıt yolu
        """
        if not self.model_metrics:
            raise ValueError("Model metrikleri hesaplanmamış!")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. Confusion Matrix
        cm = self.model_metrics['confusion_matrix']
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[0,0])
        axes[0,0].set_title('Confusion Matrix')
        axes[0,0].set_xlabel('Tahmin Edilen')
        axes[0,0].set_ylabel('Gerçek')
        
        # 2. ROC Curve
        roc_data = self.model_metrics['roc_curve']
        axes[0,1].plot(roc_data['fpr'], roc_data['tpr'], 'b-', linewidth=2)
        axes[0,1].plot([0, 1], [0, 1], 'r--', linewidth=1)
        axes[0,1].set_title(f'ROC Curve (AUC = {self.model_metrics["metrics"]["roc_auc"]:.3f})')
        axes[0,1].set_xlabel('False Positive Rate')
        axes[0,1].set_ylabel('True Positive Rate')
        axes[0,1].grid(True)
        
        # 3. Precision-Recall Curve
        pr_data = self.model_metrics['pr_curve']
        axes[1,0].plot(pr_data['recall'], pr_data['precision'], 'g-', linewidth=2)
        axes[1,0].set_title('Precision-Recall Curve')
        axes[1,0].set_xlabel('Recall')
        axes[1,0].set_ylabel('Precision')
        axes[1,0].grid(True)
        
        # 4. Metrics Bar Chart
        metrics = self.model_metrics['metrics']
        metric_names = list(metrics.keys())
        metric_values = list(metrics.values())
        
        bars = axes[1,1].bar(metric_names, metric_values, color=['skyblue', 'lightgreen', 'lightcoral', 'gold', 'plum'])
        axes[1,1].set_title('Model Metrikleri')
        axes[1,1].set_ylabel('Skor')
        axes[1,1].set_ylim(0, 1)
        
        # Değerleri bar'ların üzerine yaz
        for bar, value in zip(bars, metric_values):
            axes[1,1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                          f'{value:.3f}', ha='center', va='bottom')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"📊 Model performans grafiği kaydedildi: {save_path}")
        
        plt.show()
    
    def save_model(self, filepath: str):
        """
        Modeli kaydeder
        
        Args:
            filepath: Kayıt yolu
        """
        logger.info(f"💾 Model kaydediliyor: {filepath}")
        
        if self.model is None:
            raise ValueError("Kaydedilecek model yok!")
        
        # Model ve ek bilgileri kaydet
        model_data = {
            'model': self.model,
            'best_params': self.best_params,
            'feature_importance': self.feature_importance,
            'model_metrics': self.model_metrics,
            'training_history': self.training_history
        }
        
        joblib.dump(model_data, filepath)
        logger.info("✅ Model kaydedildi")
    
    def load_model(self, filepath: str):
        """
        Modeli yükler
        
        Args:
            filepath: Yükleme yolu
        """
        logger.info(f"📦 Model yükleniyor: {filepath}")
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model dosyası bulunamadı: {filepath}")
        
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.best_params = model_data.get('best_params')
        self.feature_importance = model_data.get('feature_importance')
        self.model_metrics = model_data.get('model_metrics')
        self.training_history = model_data.get('training_history', {})
        
        logger.info("✅ Model yüklendi")
    
    def _print_evaluation_results(self):
        """Değerlendirme sonuçlarını yazdırır"""
        if not self.model_metrics:
            return
        
        metrics = self.model_metrics['metrics']
        
        print("\n" + "="*60)
        print("📊 MODEL PERFORMANS SONUÇLARI")
        print("="*60)
        print(f"🎯 Doğruluk (Accuracy): {metrics['accuracy']:.4f}")
        print(f"🎯 Kesinlik (Precision): {metrics['precision']:.4f}")
        print(f"🎯 Duyarlılık (Recall): {metrics['recall']:.4f}")
        print(f"🎯 F1-Skor: {metrics['f1']:.4f}")
        print(f"🎯 ROC-AUC: {metrics['roc_auc']:.4f}")
        
        # Confusion Matrix
        cm = self.model_metrics['confusion_matrix']
        print(f"\n📊 Confusion Matrix:")
        print(f"   Gerçek Negatif: {cm[0,0]}")
        print(f"   Yanlış Pozitif: {cm[0,1]}")
        print(f"   Yanlış Negatif: {cm[1,0]}")
        print(f"   Gerçek Pozitif: {cm[1,1]}")
        
        print("="*60)
    
    def get_model_summary(self) -> Dict[str, Any]:
        """Model özetini döndürür"""
        return {
            'model_type': 'RandomForestClassifier',
            'best_params': self.best_params,
            'feature_count': len(self.feature_importance) if self.feature_importance is not None else 0,
            'metrics': self.model_metrics.get('metrics', {}),
            'feature_importance': self.feature_importance.to_dict() if self.feature_importance is not None else {}
        }

def main():
    """Test fonksiyonu"""
    print("🤖 Model Eğitimi Modülü Test Ediliyor...")
    print("=" * 60)
    
    # Veriyi hazırla
    from .data_collector import DataCollector
    from .feature_engineering import FeatureEngineer
    from .preprocessor import DataPreprocessor
    
    collector = DataCollector()
    df = collector.load_historical_data()
    clean_df = collector.clean_data(df)
    
    engineer = FeatureEngineer()
    features_df = engineer.engineer_all_features(clean_df)
    
    preprocessor = DataPreprocessor(scaler_type='standard')
    X_train, X_test, y_train, y_test = preprocessor.preprocess_training_data(
        features_df, feature_selection_method='core'
    )
    
    # Model eğitimi
    trainer = ModelTrainer()
    model = trainer.train_model(X_train, y_train, X_test, y_test)
    
    # Cross-validation
    cv_results = trainer.cross_validation_evaluation(X_train, y_train)
    
    # Özellik önemini göster
    print(f"\n🎯 En Önemli 10 Özellik:")
    top_features = trainer.feature_importance.head(10)
    for idx, row in top_features.iterrows():
        print(f"   {row['feature']}: {row['importance']:.4f}")
    
    print("\n✅ Model eğitimi modülü test edildi!")

if __name__ == "__main__":
    main()




