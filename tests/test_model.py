"""
Tests unitaires pour Bug Predictor
"""

import pytest
import numpy as np
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from core.model import RandomForestStrategy, GradientBoostingStrategy
from utils.metrics import MetricsCalculator


def test_random_forest_strategy():
    """Test de la stratégie Random Forest"""
    # Données de test
    X_train = np.random.rand(100, 20)
    y_train = np.random.randint(0, 2, 100)
    X_test = np.random.rand(20, 20)
    
    # Créer et entraîner
    strategy = RandomForestStrategy(n_estimators=10)
    strategy.train(X_train, y_train)
    
    # Prédictions
    predictions = strategy.predict(X_test)
    proba = strategy.predict_proba(X_test)
    
    assert len(predictions) == 20
    assert proba.shape == (20, 2)
    assert all(p in [0, 1] for p in predictions)


def test_gradient_boosting_strategy():
    """Test de la stratégie Gradient Boosting"""
    X_train = np.random.rand(100, 20)
    y_train = np.random.randint(0, 2, 100)
    X_test = np.random.rand(20, 20)
    
    strategy = GradientBoostingStrategy(n_estimators=10)
    strategy.train(X_train, y_train)
    
    predictions = strategy.predict(X_test)
    assert len(predictions) == 20


def test_metrics_calculator():
    """Test du calculateur de métriques"""
    y_true = np.array([0, 1, 0, 1, 1, 0, 1, 0])
    y_pred = np.array([0, 1, 0, 0, 1, 0, 1, 1])
    
    calculator = MetricsCalculator()
    metrics = calculator.calculate_all_metrics(y_true, y_pred)
    
    assert 'accuracy' in metrics
    assert 'precision' in metrics
    assert 'recall' in metrics
    assert 'f1' in metrics
    assert 0 <= metrics['accuracy'] <= 1


def test_feature_importance():
    """Test de l'extraction de feature importance"""
    X_train = np.random.rand(100, 20)
    y_train = np.random.randint(0, 2, 100)
    
    strategy = RandomForestStrategy(n_estimators=10)
    strategy.train(X_train, y_train)
    
    importances = strategy.get_feature_importance()
    assert len(importances) == 20
    assert all(imp >= 0 for imp in importances)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
