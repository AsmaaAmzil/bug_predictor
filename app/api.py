"""
API Flask pour Bug Predictor
Sprint 2-5: API REST complète
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import numpy as np
import joblib
import os
import sys
from pathlib import Path
from datetime import datetime
import sqlite3

# Ajouter le dossier parent au path
sys.path.append(str(Path(__file__).parent.parent))

from app.config import HOST, PORT, DEBUG, MODEL_PATH, FEATURES, DB_PATH
from core.model import ModelLoader

# Initialiser Flask avec le bon chemin vers les fichiers statiques
interface_path = Path(__file__).parent.parent / 'interface'
app = Flask(__name__, static_folder=str(interface_path), static_url_path='')
CORS(app)

# Charger le modèle au démarrage
model_loader = ModelLoader.get_instance()
try:
    model = model_loader.load(MODEL_PATH)
    preprocessor = joblib.load(MODEL_PATH.replace('.pkl', '_preprocessor.pkl'))
    print("✅ Modèle et preprocessor chargés")
except Exception as e:
    print(f"⚠️  Erreur chargement modèle: {e}")
    print("   Le modèle sera chargé à la première prédiction")
    model = None
    preprocessor = None


# ========== DATABASE SETUP ==========

def init_database():
    """Initialise la base de données SQLite"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Table des analyses
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT,
            filename VARCHAR(255),
            prediction_score REAL NOT NULL,
            risk_level VARCHAR(20) NOT NULL,
            features TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table des métriques du modèle
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS model_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_version VARCHAR(50),
            accuracy REAL,
            f1_score REAL,
            training_date DATETIME
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Base de données initialisée")


# Initialiser la DB au démarrage
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
init_database()


# ========== UTILITY FUNCTIONS ==========

def determine_risk_level(score):
    """Détermine le niveau de risque basé sur le score"""
    if score < 0.3:
        return "LOW"
    elif score < 0.6:
        return "MEDIUM"
    else:
        return "HIGH"


def save_analysis_to_db(code, filename, score, risk_level, features):
    """Sauvegarde une analyse dans la DB"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO analyses (code, filename, prediction_score, risk_level, features)
        VALUES (?, ?, ?, ?, ?)
    ''', (code, filename, score, risk_level, str(features)))
    
    analysis_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return analysis_id


# ========== API ENDPOINTS ==========

@app.route('/')
def index():
    """Page d'accueil"""
    return app.send_static_file('web.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'model_loaded': model is not None,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Endpoint de prédiction
    Body: {"code": "...", "features": {...}} or {"code": "..."}
    """
    try:
        data = request.get_json()
        
        # Vérifier que le modèle est chargé
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        # Cas 1: Code fourni → extraction automatique des features
        if 'code' in data and data['code'].strip():
            code_snippet = data['code']
            
            # Importer le parseur Java
            from utils.java_parser import extract_features_from_java_code
            
            # Extraire les features automatiquement
            features_dict = extract_features_from_java_code(code_snippet)
            features_array = np.array([[features_dict.get(f, 0) for f in FEATURES]])
            
        # Cas 2: Features pré-calculées fournies
        elif 'features' in data and isinstance(data['features'], dict):
            features_dict = data['features']
            features_array = np.array([[features_dict.get(f, 0) for f in FEATURES]])
            code_snippet = data.get('code', '')[:500]
            
        else:
            return jsonify({
                'error': 'Missing code or features',
                'message': 'Please provide either code (for automatic analysis) or pre-calculated features'
            }), 400
        
        # Normaliser les features
        if preprocessor:
            features_normalized = preprocessor.scaler.transform(features_array)
        else:
            features_normalized = features_array
        
        # Prédiction
        pred_proba = model.predict_proba(features_normalized)[0]
        score = float(pred_proba[1])  # Probabilité de bug
        risk_level = determine_risk_level(score)
        
        # Sauvegarder dans la DB
        filename = data.get('filename', 'code_snippet.py')
        analysis_id = save_analysis_to_db(code_snippet[:500], filename, score, risk_level, features_dict)
        
        return jsonify({
            'id': analysis_id,
            'prediction_score': score,
            'risk_level': risk_level,
            'features': features_dict
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload', methods=['POST'])
def upload_files():
    """
    Endpoint pour uploader des fichiers Java
    Accepte un ou plusieurs fichiers .java
    """
    try:
        # Vérifier que le modèle est chargé
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        # Vérifier qu'il y a des fichiers
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        
        if not files or files[0].filename == '':
            return jsonify({'error': 'No files selected'}), 400
        
        results = []
        
        # Analyser chaque fichier
        for file in files:
            filename = file.filename
            
            # Vérifier l'extension
            if not filename.endswith('.java'):
                results.append({
                    'filename': filename,
                    'error': 'Only .java files are supported'
                })
                continue
            
            # Lire le contenu
            code_content = file.read().decode('utf-8')
            
            # Importer le parseur Java
            from utils.java_parser import extract_features_from_java_code
            
            # Extraire les features
            features_dict = extract_features_from_java_code(code_content)
            features_array = np.array([[features_dict.get(f, 0) for f in FEATURES]])
            
            # Normaliser
            if preprocessor:
                features_normalized = preprocessor.scaler.transform(features_array)
            else:
                features_normalized = features_array
            
            # Prédiction
            pred_proba = model.predict_proba(features_normalized)[0]
            score = float(pred_proba[1])
            risk_level = determine_risk_level(score)
            
            # Sauvegarder
            analysis_id = save_analysis_to_db(code_content[:500], filename, score, risk_level, features_dict)
            
            results.append({
                'filename': filename,
                'id': analysis_id,
                'prediction_score': score,
                'risk_level': risk_level,
                'features': features_dict
            })
        
        # Trier par risque décroissant
        results.sort(key=lambda x: x.get('prediction_score', 0), reverse=True)
        
        return jsonify({'results': results, 'total': len(results)})
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """Récupère l'historique des analyses"""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, filename, prediction_score, risk_level, timestamp
            FROM analyses
            ORDER BY timestamp DESC
            LIMIT 50
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        analyses = [{
            'id': row['id'],
            'filename': row['filename'],
            'prediction_score': row['prediction_score'],
            'risk_level': row['risk_level'],
            'timestamp': row['timestamp']
        } for row in rows]
        
        return jsonify({'analyses': analyses})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history/<int:analysis_id>', methods=['GET'])
def get_analysis(analysis_id):
    """Récupère une analyse spécifique"""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM analyses WHERE id = ?', (analysis_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return jsonify({'error': 'Analysis not found'}), 404
        
        analysis = dict(row)
        return jsonify({'analysis': analysis})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/metrics', methods=['GET'])
def get_model_metrics():
    """Retourne les métriques du modèle"""
    try:
        # Pour l'instant, retourner des métriques statiques
        # TODO: Charger depuis la DB
        metrics = {
            'accuracy': 0.85,
            'precision': 0.83,
            'recall': 0.79,
            'f1': 0.81,
            'model_type': 'RandomForest',
            'training_date': '2025-12-05'
        }
        
        return jsonify(metrics)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/explain/<int:analysis_id>', methods=['GET'])
def explain_prediction(analysis_id):
    """Explicabilité - Feature importance pour une analyse"""
    try:
        # Récupérer l'analyse
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM analyses WHERE id = ?', (analysis_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return jsonify({'error': 'Analysis not found'}), 404
        
        # Pour l'instant, retourner feature importance globale
        if hasattr(model, 'get_feature_importance'):
            importances = model.get_feature_importance()
            indices = importances.argsort()[::-1][:5]
            
            top_features = {
                FEATURES[idx]: float(importances[idx])
                for idx in indices
            }
            
            return jsonify({
                'analysis_id': analysis_id,
                'top_features': top_features,
                'explanation': 'Top 5 features les plus importantes'
            })
        else:
            return jsonify({'error': 'Model does not support feature importance'}), 400
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analyze-git', methods=['POST'])
def analyze_git_repo():
    """
    Analyze an entire Git repository
    Body: {
        "git_url": "https://github.com/user/repo.git",
        "branch": "main",      // optional, default: main
        "token": "ghp_xxx"     // optional, for private repos
    }
    """
    try:
        # Vérifier que le modèle est chargé
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        data = request.get_json()
        
        # Valider les paramètres
        if not data or 'git_url' not in data:
            return jsonify({
                'error': 'Missing git_url parameter',
                'usage': {
                    'git_url': 'https://github.com/user/repo.git (required)',
                    'branch': 'main (optional, default: main)',
                    'token': 'ghp_xxx (optional, for private repos)'
                }
            }), 400
        
        git_url = data['git_url']
        branch = data.get('branch', 'main')
        token = data.get('token')
        
        # Importer le gestionnaire Git
        from utils.git_handler import (
            validate_git_url, clone_repository, find_java_files,
            read_java_file, cleanup_repository
        )
        from utils.java_parser import extract_features_from_java_code
        
        # Valider l'URL
        url_validation = validate_git_url(git_url)
        if not url_validation['valid']:
            return jsonify({
                'error': f"Invalid Git URL: {url_validation['error']}",
                'provider': url_validation['provider']
            }), 400
        
        # Cloner le repository
        clone_result = clone_repository(git_url, branch=branch, token=token)
        
        if not clone_result['success']:
            return jsonify({
                'error': clone_result['error'],
                'git_url': git_url,
                'branch': branch
            }), 400
        
        repo_path = clone_result['path']
        submodules = clone_result['submodules']
        
        try:
            # Trouver tous les fichiers Java
            java_files = find_java_files(repo_path)
            
            if not java_files:
                cleanup_repository(repo_path)
                return jsonify({
                    'git_url': git_url,
                    'branch': branch,
                    'message': 'No Java files found in repository',
                    'files_analyzed': 0,
                    'results': []
                })
            
            # Analyser chaque fichier
            results = []
            high_risk = 0
            medium_risk = 0
            low_risk = 0
            total_score = 0
            
            for java_file in java_files:
                file_path = java_file['absolute_path']
                relative_path = java_file['path']
                
                # Lire le contenu
                code_content = read_java_file(file_path)
                if code_content is None:
                    results.append({
                        'filename': os.path.basename(relative_path),
                        'path': relative_path,
                        'error': 'Could not read file'
                    })
                    continue
                
                # Extraire les features
                features_dict = extract_features_from_java_code(code_content)
                features_array = np.array([[features_dict.get(f, 0) for f in FEATURES]])
                
                # Normaliser
                if preprocessor:
                    features_normalized = preprocessor.scaler.transform(features_array)
                else:
                    features_normalized = features_array
                
                # Prédiction
                pred_proba = model.predict_proba(features_normalized)[0]
                score = float(pred_proba[1])
                risk_level = determine_risk_level(score)
                
                # Compter les risques
                if risk_level == 'HIGH':
                    high_risk += 1
                elif risk_level == 'MEDIUM':
                    medium_risk += 1
                else:
                    low_risk += 1
                total_score += score
                
                # Sauvegarder dans la DB
                analysis_id = save_analysis_to_db(
                    code_content[:500],
                    relative_path,
                    score,
                    risk_level,
                    features_dict
                )
                
                results.append({
                    'id': analysis_id,
                    'filename': os.path.basename(relative_path),
                    'path': relative_path,
                    'prediction_score': score,
                    'risk_level': risk_level,
                    'features': features_dict
                })
            
            # Trier par risque décroissant
            results.sort(key=lambda x: x.get('prediction_score', 0), reverse=True)
            
            # Calculer le résumé
            files_analyzed = len([r for r in results if 'error' not in r])
            avg_score = total_score / files_analyzed if files_analyzed > 0 else 0
            
            response = {
                'git_url': git_url,
                'branch': branch,
                'provider': url_validation['provider'],
                'submodules_detected': submodules,
                'files_analyzed': files_analyzed,
                'results': results,
                'summary': {
                    'total_files': len(java_files),
                    'files_analyzed': files_analyzed,
                    'high_risk': high_risk,
                    'medium_risk': medium_risk,
                    'low_risk': low_risk,
                    'average_score': round(avg_score, 4)
                }
            }
            
            return jsonify(response)
            
        finally:
            # Toujours nettoyer le repository cloné
            cleanup_repository(repo_path)
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


# ========== MAIN ==========

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("  🐛 BUG PREDICTOR API SERVER")
    print("=" * 60)
    print(f"\n🌐 Serveur démarré sur http://{HOST}:{PORT}")
    print(f"📚 Documentation: http://{HOST}:{PORT}/api/health")
    print(f"🖥️  Interface Web: http://{HOST}:{PORT}/")
    print("\n" + "=" * 60 + "\n")
    
    app.run(host=HOST, port=PORT, debug=DEBUG)
