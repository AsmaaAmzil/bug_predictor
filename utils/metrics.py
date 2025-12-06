"""
Module de métriques pour évaluer les modèles ML
"""

import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


class MetricsCalculator:
    """Calculateur de métriques pour la classification"""
    
    def __init__(self):
        self.metrics = {}
    
    def calculate_all_metrics(self, y_true, y_pred, y_pred_proba=None):
        """
        Calcule toutes les métriques de classification
        
        Args:
            y_true: Labels réels
            y_pred: Prédictions
            y_pred_proba: Probabilités (optionnel, pour AUC)
        
        Returns:
            Dict avec toutes les métriques
        """
        self.metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, zero_division=0),
            'recall': recall_score(y_true, y_pred, zero_division=0),
            'f1': f1_score(y_true, y_pred, zero_division=0)
        }
        
        # AUC si probabilités disponibles
        if y_pred_proba is not None:
            try:
                self.metrics['roc_auc'] = roc_auc_score(y_true, y_pred_proba[:, 1])
            except:
                self.metrics['roc_auc'] = None
        
        return self.metrics
    
    def print_metrics(self):
        """Affiche les métriques de manière formatée"""
        print("\n📊 Métriques du Modèle:")
        print("=" * 40)
        for metric, value in self.metrics.items():
            if value is not None:
                print(f"  {metric.upper():12s}: {value:.4f}")
        print("=" * 40)
    
    def plot_confusion_matrix(self, y_true, y_pred, save_path=None):
        """
        Affiche la matrice de confusion
        
        Args:
            y_true: Labels réels
            y_pred: Prédictions
            save_path: Chemin de sauvegarde (optionnel)
        """
        cm = confusion_matrix(y_true, y_pred)
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                    xticklabels=['No Bug', 'Bug'],
                    yticklabels=['No Bug', 'Bug'])
        plt.title('Matrice de Confusion')
        plt.ylabel('Réel')
        plt.xlabel('Prédit')
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"💾 Matrice de confusion sauvegardée: {save_path}")
        else:
            plt.show()
        
        plt.close()
        
        return cm
    
    def get_classification_report(self, y_true, y_pred):
        """Retourne le rapport de classification"""
        report = classification_report(y_true, y_pred, target_names=['No Bug', 'Bug'])
        print("\n📄 Rapport de Classification:")
        print(report)
        return report


def calculate_metrics_suite(y_true, y_pred, y_pred_proba=None, model_name="Model"):
    """
    Fonction utilitaire pour calculer et afficher toutes les métriques
    
    Args:
        y_true: Labels réels
        y_pred: Prédictions
        y_pred_proba: Probabilités
        model_name: Nom du modèle
    
    Returns:
        Dict de métriques
    """
    print(f"\n🔍 Évaluation: {model_name}")
    
    calculator = MetricsCalculator()
    metrics = calculator.calculate_all_metrics(y_true, y_pred, y_pred_proba)
    calculator.print_metrics()
    calculator.get_classification_report(y_true, y_pred)
    
    return metrics


if __name__ == '__main__':
    # Test
    from sklearn.datasets import make_classification
    from sklearn.model_selection import train_test_split
    from sklearn.ensemble import RandomForestClassifier
    
    X, y = make_classification(n_samples=1000, random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
    
    model = RandomForestClassifier()
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)
    
    metrics = calculate_metrics_suite(y_test, y_pred, y_pred_proba, "RandomForest Test")
    print(f"\n✅ Metrics: {metrics}")
