"""
Script d'entraînement du modèle Bug Predictor
Sprint 1: Entraînement du modèle ML
"""

import sys
from pathlib import Path
import joblib
import os

# Ajouter le dossier parent au path
sys.path.append(str(Path(__file__).parent.parent))

from utils.preprocessing import preprocess_pipeline
from core.model import RandomForestStrategy, GradientBoostingStrategy, ModelLoader
from utils.metrics import calculate_metrics_suite, MetricsCalculator
from app.config import (
    RAW_DATA_PATH, MODEL_PATH, MODEL_TYPE,
    N_ESTIMATORS, MAX_DEPTH, MIN_SAMPLES_SPLIT, FEATURES
)


def train_model(strategy_name='RandomForest'):
    """
    Entraîne le modèle de prédiction de bugs
    
    Args:
        strategy_name: 'RandomForest' ou 'GradientBoosting'
    
    Returns:
        model_strategy, metrics
    """
    print("\n" + "=" * 70)
    print("  BUG PREDICTOR - ENTRAÎNEMENT DU MODÈLE")
    print("=" * 70)
    
    # 1. Preprocessing
    print("\n📊 ÉTAPE 1: Preprocessing des données")
    print("-" * 70)
    X_train, X_val, X_test, y_train, y_val, y_test, preprocessor = preprocess_pipeline(
        RAW_DATA_PATH,
        remove_outliers_flag=False
    )
    
    # 2. Choix de la stratégie
    print(f"\n🤖 ÉTAPE 2: Initialisation du modèle ({strategy_name})")
    print("-" * 70)
    
    if strategy_name == 'RandomForest':
        strategy = RandomForestStrategy(
            n_estimators=N_ESTIMATORS,
            max_depth=MAX_DEPTH,
            min_samples_split=MIN_SAMPLES_SPLIT
        )
    elif strategy_name == 'GradientBoosting':
        strategy = GradientBoostingStrategy(
            n_estimators=N_ESTIMATORS,
            max_depth=10
        )
    else:
        raise ValueError(f"Stratégie inconnue: {strategy_name}")
    
    # 3. Entraînement
    print(f"\n🚀 ÉTAPE 3: Entraînement")
    print("-" * 70)
    strategy.train(X_train, y_train)
    
    # 4. Évaluation sur validation
    print(f"\n📈 ÉTAPE 4: Évaluation sur Validation")
    print("-" * 70)
    y_val_pred = strategy.predict(X_val)
    y_val_proba = strategy.predict_proba(X_val)
    
    val_metrics = calculate_metrics_suite(
        y_val, y_val_pred, y_val_proba,
        f"{strategy_name} - Validation"
    )
    
    # 5. Évaluation sur test
    print(f"\n🎯 ÉTAPE 5: Évaluation sur Test")
    print("-" * 70)
    y_test_pred = strategy.predict(X_test)
    y_test_proba = strategy.predict_proba(X_test)
    
    test_metrics = calculate_metrics_suite(
        y_test, y_test_pred, y_test_proba,
        f"{strategy_name} - Test"
    )
    
    # 6. Feature importance
    print(f"\n🔍 ÉTAPE 6: Feature Importance (Top 10)")
    print("-" * 70)
    importances = strategy.get_feature_importance()
    indices = importances.argsort()[::-1][:10]
    
    for i, idx in enumerate(indices, 1):
        print(f"  {i:2d}. {FEATURES[idx]:15s}: {importances[idx]:.4f}")
    
    # 7. Sauvegarde du modèle
    print(f"\n💾 ÉTAPE 7: Sauvegarde du modèle")
    print("-" * 70)
    
    # Créer le dossier models s'il n'existe pas
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    
    # Sauvegarder
    loader = ModelLoader.get_instance()
    loader.save(strategy, MODEL_PATH)
    
    # Sauvegarder aussi le preprocessor
    preprocessor_path = MODEL_PATH.replace('.pkl', '_preprocessor.pkl')
    joblib.dump(preprocessor, preprocessor_path)
    print(f"💾 Preprocessor sauvegardé: {preprocessor_path}")
    
    # Résumé
    print("\n" + "=" * 70)
    print("  ✅ ENTRAÎNEMENT TERMINÉ")
    print("=" * 70)
    print(f"\n📊 Résultats finaux:")
    print(f"   Accuracy (Validation): {val_metrics['accuracy']:.3f}")
    print(f"   Accuracy (Test):       {test_metrics['accuracy']:.3f}")
    print(f"   F1-Score (Test):       {test_metrics['f1']:.3f}")
    print(f"   Précision (Test):      {test_metrics['precision']:.3f}")
    print(f"   Rappel (Test):         {test_metrics['recall']:.3f}")
    
    if test_metrics['accuracy'] >= 0.70:
        print(f"\n🎉 Objectif atteint! Accuracy > 70%")
    else:
        print(f"\n⚠️  Accuracy < 70%, optimisation recommandée")
    
    print("=" * 70)
    
    return strategy, test_metrics


def compare_models():
    """Compare plusieurs modèles"""
    print("\n🔬 Comparaison de modèles")
    print("=" * 70)
    
    results = {}
    
    for strategy_name in ['RandomForest', 'GradientBoosting']:
        print(f"\n📊 Test: {strategy_name}")
        _, metrics = train_model(strategy_name)
        results[strategy_name] = metrics
    
    # Afficher la comparaison
    print("\n📊 COMPARAISON FINALE")
    print("=" * 70)
    print(f"{'Modèle':<20} {'Accuracy':>10} {'F1':>10} {'Precision':>10} {'Recall':>10}")
    print("-" * 70)
    
    for name, metrics in results.items():
        print(f"{name:<20} {metrics['accuracy']:>10.3f} {metrics['f1']:>10.3f} "
              f"{metrics['precision']:>10.3f} {metrics['recall']:>10.3f}")
    
    # Meilleur modèle
    best_model = max(results.items(), key=lambda x: x[1]['accuracy'])
    print("=" * 70)
    print(f"🏆 Meilleur modèle: {best_model[0]} (Accuracy={best_model[1]['accuracy']:.3f})")
    

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Entraîner le modèle Bug Predictor')
    parser.add_argument('--model', type=str, default='RandomForest',
                        choices=['RandomForest', 'GradientBoosting'],
                        help='Type de modèle à entraîner')
    parser.add_argument('--compare', action='store_true',
                        help='Comparer plusieurs modèles')
    
    args = parser.parse_args()
    
    try:
        if args.compare:
            compare_models()
        else:
            train_model(args.model)
    except FileNotFoundError as e:
        print(f"\n❌ Erreur: {e}")
        print("\n📥 Le dataset n'a pas été trouvé.")
        print("   Exécutez d'abord: python scripts/download_dataset.py")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
