"""
Module de preprocessing pour Bug Predictor
Fonctions pour nettoyer et préparer les données
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.model_selection import train_test_split
import sys
from pathlib import Path

# Ajouter le dossier parent au path
sys.path.append(str(Path(__file__).parent.parent))

from app.config import FEATURES, TARGET, TEST_SIZE, VALIDATION_SIZE, RANDOM_STATE


class DataPreprocessor:
    """
    Classe pour le preprocessing des données
    """
    
    def __init__(self, scaler_type='standard'):
        """
        Initialise le preprocessor
        
        Args:
            scaler_type: 'standard' ou 'robust'
        """
        if scaler_type == 'robust':
            self.scaler = RobustScaler()
        else:
            self.scaler = StandardScaler()
        
        self.is_fitted = False
    
    def load_data(self, filepath):
        """
        Charge le dataset depuis un fichier CSV
        
        Args:
            filepath: Chemin vers le fichier CSV
            
        Returns:
            DataFrame pandas
        """
        print(f"📂 Chargement des données depuis {filepath}...")
        df = pd.read_csv(filepath)
        
        # CORRECTION: Convertir toutes les colonnes (sauf target) en numérique
        print("🔄 Conversion des colonnes en numérique...")
        for col in df.columns:
            if col != TARGET:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        print(f"✅ {len(df)} instances chargées")
        print(f"   Features: {len(FEATURES)}, Target: {TARGET}")
        return df
    
    def check_missing_values(self, df):
        """
        Vérifie et affiche les valeurs manquantes
        
        Args:
            df: DataFrame
            
        Returns:
            DataFrame avec les statistiques de valeurs manquantes
        """
        missing = df.isnull().sum()
        missing_percent = (missing / len(df)) * 100
        
        missing_df = pd.DataFrame({
            'Missing_Count': missing,
            'Percentage': missing_percent
        })
        
        missing_df = missing_df[missing_df['Missing_Count'] > 0].sort_values(
            'Missing_Count', ascending=False
        )
        
        if len(missing_df) > 0:
            print(f"⚠️  Valeurs manquantes détectées:")
            print(missing_df)
        else:
            print("✅ Aucune valeur manquante")
        
        return missing_df
    
    def handle_missing_values(self, df, strategy='median'):
        """
        Gère les valeurs manquantes
        
        Args:
            df: DataFrame
            strategy: 'mean', 'median', 'mode', 'drop'
            
        Returns:
            DataFrame nettoyé
        """
        print(f"   Traitement des valeurs manquantes (stratégie: {strategy})...")
        
        if strategy == 'drop':
            df_clean = df.dropna()
        elif strategy == 'mean':
            df_clean = df.fillna(df.mean(numeric_only=True))
        elif strategy == 'median':
            df_clean = df.fillna(df.median(numeric_only=True))
        elif strategy == 'mode':
            df_clean = df.fillna(df.mode().iloc[0])
        else:
            raise ValueError(f"Stratégie inconnue: {strategy}")
        
        print(f"   ✅ Valeurs manquantes traitées")
        return df_clean
    
    def remove_outliers(self, df, columns=None, threshold=3):
        """
        Supprime les outliers basés sur le Z-score
        
        Args:
            df: DataFrame
            columns: Liste de colonnes (None = toutes les colonnes numériques)
            threshold: Seuil du Z-score (défaut: 3)
            
        Returns:
            DataFrame sans outliers
        """
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns
        
        df_clean = df.copy()
        
        for col in columns:
            z_scores = np.abs((df_clean[col] - df_clean[col].mean()) / df_clean[col].std())
            df_clean = df_clean[z_scores < threshold]
        
        print(f"🧹 {len(df) - len(df_clean)} outliers supprimés")
        return df_clean
    
    def normalize_features(self, X_train, X_test=None):
        """
        Normalise les features
        
        Args:
            X_train: Features d'entraînement
            X_test: Features de test (optionnel)
            
        Returns:
            X_train_scaled, X_test_scaled (ou juste X_train_scaled si X_test=None)
        """
        # Fit sur train seulement
        X_train_scaled = self.scaler.fit_transform(X_train)
        self.is_fitted = True
        
        if X_test is not None:
            X_test_scaled = self.scaler.transform(X_test)
            return X_train_scaled, X_test_scaled
        
        return X_train_scaled
    
    def split_data(self, df, stratify=True):
        """
        Sépare les données en train/validation/test
        
        Args:
            df: DataFrame complet
            stratify: Si True, maintient la proportion des classes
            
        Returns:
            X_train, X_val, X_test, y_train, y_val, y_test
        """
        # Séparer features et target
        X = df[FEATURES].values
        y = df[TARGET].values
        
        # Split train+val / test
        stratify_split = y if stratify else None
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, 
            test_size=TEST_SIZE, 
            random_state=RANDOM_STATE,
            stratify=stratify_split
        )
        
        # Split train / validation
        val_size_adjusted = VALIDATION_SIZE / (1 - TEST_SIZE)
        stratify_val = y_temp if stratify else None
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp,
            test_size=val_size_adjusted,
            random_state=RANDOM_STATE,
            stratify=stratify_val
        )
        
        print(f"📊 Données séparées:")
        print(f"   Train:      {len(X_train)} ({len(X_train)/len(df)*100:.1f}%)")
        print(f"   Validation: {len(X_val)} ({len(X_val)/len(df)*100:.1f}%)")
        print(f"   Test:       {len(X_test)} ({len(X_test)/len(df)*100:.1f}%)")
        
        return X_train, X_val, X_test, y_train, y_val, y_test
    
    def get_class_distribution(self, y, label=""):
        """
        Affiche la distribution des classes
        
        Args:
            y: Labels
            label: Description (ex: "Train", "Test")
        """
        unique, counts = np.unique(y, return_counts=True)
        
        print(f"\n📊 Distribution {label}:")
        for cls, count in zip(unique, counts):
            percentage = (count / len(y)) * 100
            print(f"   Classe {cls}: {count} ({percentage:.1f}%)")


def preprocess_pipeline(input_path, output_path=None, remove_outliers_flag=False):
    """
    Pipeline complet de preprocessing
    
    Args:
        input_path: Chemin du fichier brut
        output_path: Chemin de sauvegarde (optionnel)
        remove_outliers_flag: Supprimer les outliers ou non
        
    Returns:
        X_train, X_val, X_test, y_train, y_val, y_test, preprocessor
    """
    print("=" * 60)
    print("  PREPROCESSING PIPELINE")
    print("=" * 60)
    
    # Initialiser le preprocessor
    preprocessor = DataPreprocessor(scaler_type='standard')
    
    # 1. Charger les données
    df = preprocessor.load_data(input_path)
    
    # 2. Vérifier les valeurs manquantes
    preprocessor.check_missing_values(df)
    
    # 3. Gérer les valeurs manquantes
    df = preprocessor.handle_missing_values(df, strategy='median')
    
    # 4. Supprimer les outliers (optionnel)
    if remove_outliers_flag:
        df = preprocessor.remove_outliers(df, columns=FEATURES, threshold=3)
    
    # 5. Séparer train/val/test
    X_train, X_val, X_test, y_train, y_val, y_test = preprocessor.split_data(df, stratify=True)
    
    # 6. Afficher la distribution
    preprocessor.get_class_distribution(y_train, "Train")
    preprocessor.get_class_distribution(y_test, "Test")
    
    # 7. Normaliser
    print("\n🔄 Normalisation des features...")
    X_train_scaled, X_val_scaled = preprocessor.normalize_features(X_train, X_val)
    X_test_scaled = preprocessor.scaler.transform(X_test)
    
    # 8. Sauvegarder le dataset traité (optionnel)
    if output_path:
        print(f"\n💾 Sauvegarde du dataset traité: {output_path}")
        # Reconstruire le DataFrame avec les données normalisées
        df_processed = pd.DataFrame(
            np.concatenate([X_train_scaled, X_val_scaled, X_test_scaled]),
            columns=FEATURES
        )
        df_processed[TARGET] = np.concatenate([y_train, y_val, y_test])
        df_processed.to_csv(output_path, index=False)
    
    print("\n✅ Preprocessing terminé!")
    print("=" * 60)
    
    return X_train_scaled, X_val_scaled, X_test_scaled, y_train, y_val, y_test, preprocessor


if __name__ == '__main__':
    # Test du preprocessing
    from app.config import RAW_DATA_PATH, PROCESSED_DATA_PATH
    
    try:
        X_train, X_val, X_test, y_train, y_val, y_test, preprocessor = preprocess_pipeline(
            RAW_DATA_PATH,
            PROCESSED_DATA_PATH,
            remove_outliers_flag=False
        )
        
        print(f"\n✅ Shapes:")
        print(f"   X_train: {X_train.shape}")
        print(f"   X_val:   {X_val.shape}")
        print(f"   X_test:  {X_test.shape}")
        
    except FileNotFoundError:
        print("❌ Erreur: Dataset non trouvé")
        print("   Exécutez d'abord: python scripts/download_dataset.py")
