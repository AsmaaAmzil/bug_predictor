"""
Module pour les modèles ML de Bug Predictor
Implémentation du Pattern Strategy pour différents algorithmes
"""

import numpy as np
from abc import ABC, abstractmethod
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
import joblib
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))
from app.config import N_ESTIMATORS, MAX_DEPTH, MIN_SAMPLES_SPLIT, MODEL_PATH


class PredictionStrategy(ABC):
    """Interface abstraite pour les stratégies de prédiction"""
    
    @abstractmethod
    def train(self, X_train, y_train):
        pass
    
    @abstractmethod
    def predict(self, X):
        pass
    
    @abstractmethod
    def predict_proba(self, X):
        pass


class RandomForestStrategy(PredictionStrategy):
    """Stratégie utilisant Random Forest"""
    
    def __init__(self, n_estimators=100, max_depth=20, min_samples_split=5, random_state=42):
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            random_state=random_state,
            n_jobs=-1
        )
        self.name = "RandomForest"
    
    def train(self, X_train, y_train):
        print(f"🌲 Entraînement {self.name}...")
        self.model.fit(X_train, y_train)
        return self.model
    
    def predict(self, X):
        return self.model.predict(X)
    
    def predict_proba(self, X):
        return self.model.predict_proba(X)
    
    def get_feature_importance(self):
        return self.model.feature_importances_


class GradientBoostingStrategy(PredictionStrategy):
    """Stratégie utilisant Gradient Boosting"""
    
    def __init__(self, n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42):
        self.model = GradientBoostingClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            random_state=random_state
        )
        self.name = "GradientBoosting"
    
    def train(self, X_train, y_train):
        print(f"⚡ Entraînement {self.name}...")
        self.model.fit(X_train, y_train)
        return self.model
    
    def predict(self, X):
        return self.model.predict(X)
    
    def predict_proba(self, X):
        return self.model.predict_proba(X)
    
    def get_feature_importance(self):
        return self.model.feature_importances_


class ModelLoader:
    """Pattern Singleton pour charger le modèle"""
    
    _instance = None
    _model = None
    _strategy = None
    
    @staticmethod
    def get_instance():
        if ModelLoader._instance is None:
            ModelLoader._instance = ModelLoader()
        return ModelLoader._instance
    
    def load(self, model_path=None):
        """Charge le modèle depuis un fichier"""
        if self._model is None:
            path = model_path or MODEL_PATH
            print(f"📥 Chargement du modèle depuis {path}...")
            self._model = joblib.load(path)
            print("✅ Modèle chargé")
        return self._model
    
    def save(self, model, model_path=None):
        """Sauvegarde le modèle"""
        path = model_path or MODEL_PATH
        print(f"💾 Sauvegarde du modèle: {path}...")
        joblib.dump(model, path)
        print("✅ Modèle sauvegardé")
        self._model = model
    
    def get_model(self):
        """Retourne le modèle chargé"""
        return self._model


if __name__ == '__main__':
    # Test des stratégies
    from sklearn.datasets import make_classification
    
    X, y = make_classification(n_samples=1000, n_features=20, random_state=42)
    
    # Test RandomForest
    rf_strategy = RandomForestStrategy()
    rf_strategy.train(X[:800], y[:800])
    predictions = rf_strategy.predict(X[800:])
    print(f"✅ RandomForest - Prédictions: {predictions[:5]}")
    
    # Test GradientBoosting
    gb_strategy = GradientBoostingStrategy()
    gb_strategy.train(X[:800], y[:800])
    predictions = gb_strategy.predict(X[800:])
    print(f"✅ GradientBoosting - Prédictions: {predictions[:5]}")
