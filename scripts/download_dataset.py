"""
Script pour télécharger le dataset Software Defect Prediction
Dataset: https://www.kaggle.com/datasets/semillerouis/software-defect-prediction
"""

import os
import sys
import requests
import zipfile
from pathlib import Path

# Ajouter le dossier parent au path
sys.path.append(str(Path(__file__).parent.parent))

def download_from_url(url, dest_path):
    """
    Télécharge un fichier depuis une URL
    """
    print(f"📥 Téléchargement depuis {url}...")
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    with open(dest_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    
    print(f"✅ Téléchargé: {dest_path}")

def download_kaggle_dataset():
    """
    Télécharge le dataset depuis Kaggle
   
    IMPORTANT: Nécessite la configuration de l'API Kaggle
    1. Installer: pip install kaggle
    2. Créer un compte Kaggle
    3. Télécharger kaggle.json depuis Account > API > Create New Token
    4. Placer dans ~/.kaggle/kaggle.json (Linux/Mac) ou %USERPROFILE%\.kaggle\kaggle.json (Windows)
    """
    try:
        import kaggle
        print("📥 Téléchargement du dataset depuis Kaggle...")
        
        # Télécharger le dataset
        kaggle.api.dataset_download_files(
            'semillerouis/software-defect-prediction',
            path='data/',
            unzip=True
        )
        print("✅ Dataset téléchargé et extrait dans data/")
        
    except ImportError:
        print("❌ Erreur: 'kaggle' n'est pas installé")
        print("   Installez avec: pip install kaggle")
        return False
    except Exception as e:
        print(f"❌ Erreur lors du téléchargement: {e}")
        print("\n📚 Instructions:")
        print("   1. Créez un compte sur kaggle.com")
        print("   2. Allez dans Account > API > Create New Token")
        print("   3. Placez kaggle.json dans ~/.kaggle/")
        return False
    
    return True

def use_alternative_source():
    """
    Alternative: Télécharge depuis une source miroir
    (À utiliser si Kaggle API ne fonctionne pas)
    """
    print("\n📥 Option alternative: Téléchargement manuel")
    print("\n📝 Étapes manuelles:")
    print("   1. Visitez: https://www.kaggle.com/datasets/semillerouis/software-defect-prediction")
    print("   2. Cliquez sur 'Download'")
    print("   3. Extrayez le fichier CSV dans le dossier 'data/'")
    print("   4. Renommez le fichier en 'raw_dataset.csv'")
    
def create_sample_dataset():
    """
    Crée un dataset synthétique pour tester rapidement
    """
    import pandas as pd
    import numpy as np
    
    print("🔬 Création d'un dataset synthétique pour test...")
    
    np.random.seed(42)
    n_samples = 1000
    
    # Générer des features aléatoires
    data = {
        'wmc': np.random.randint(1, 50, n_samples),
        'dit': np.random.randint(0, 10, n_samples),
        'noc': np.random.randint(0, 20, n_samples),
        'cbo': np.random.randint(0, 30, n_samples),
        'rfc': np.random.randint(1, 100, n_samples),
        'lcom': np.random.uniform(0, 1, n_samples),
        'ca': np.random.randint(0, 20, n_samples),
        'ce': np.random.randint(0, 30, n_samples),
        'npm': np.random.randint(1, 30, n_samples),
        'lcom3': np.random.uniform(0, 1, n_samples),
        'loc': np.random.randint(10, 500, n_samples),
        'dam': np.random.uniform(0, 1, n_samples),
        'moa': np.random.randint(0, 10, n_samples),
        'mfa': np.random.uniform(0, 1, n_samples),
        'cam': np.random.uniform(0, 1, n_samples),
        'ic': np.random.randint(0, 10, n_samples),
        'cbm': np.random.randint(0, 50, n_samples),
        'amc': np.random.uniform(1, 20, n_samples),
        'max_cc': np.random.randint(1, 30, n_samples),
        'avg_cc': np.random.uniform(1, 15, n_samples),
        'bug': np.random.choice([0, 1], n_samples, p=[0.7, 0.3])
    }
    
    df = pd.DataFrame(data)
    
    # Sauvegarder
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/raw_dataset.csv', index=False)
    
    print(f"✅ Dataset synthétique créé: {len(df)} instances")
    print(f"   - Classes avec bug: {(df['bug'] == 1).sum()} ({(df['bug'] == 1).mean()*100:.1f}%)")
    print(f"   - Classes sans bug: {(df['bug'] == 0).sum()} ({(df['bug'] == 0).mean()*100:.1f}%)")
    
    return True

def main():
    """
    Point d'entrée principal
    """
    print("=" * 60)
    print("  BUG PREDICTOR - Téléchargement du Dataset")
    print("=" * 60)
    
    # Créer le dossier data
    os.makedirs('data', exist_ok=True)
    
    print("\n📊 Choisissez une option:")
    print("1. Télécharger depuis Kaggle (recommandé)")
    print("2. Instructions pour téléchargement manuel")
    print("3. Créer un dataset synthétique (pour test)")
    
    choice = input("\nVotre choix (1/2/3): ").strip()
    
    if choice == '1':
        success = download_kaggle_dataset()
        if not success:
            print("\n⚠️  Échec du téléchargement Kaggle")
            use_alternative_source()
    
    elif choice == '2':
        use_alternative_source()
    
    elif choice == '3':
        create_sample_dataset()
    
    else:
        print("❌ Choix invalide")
        return
    
    print("\n" + "=" * 60)
    print("✅ Terminé! Vous pouvez maintenant entraîner le modèle")
    print("   Commande: python pipeline/trainer.py")
    print("=" * 60)

if __name__ == '__main__':
    main()
