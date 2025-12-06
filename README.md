# Bug Predictor 🐛🔍

Outil intelligent de prédiction automatique des fichiers à risque dans un projet logiciel basé sur l'apprentissage automatique.

## 🎯 Objectif

Analyser du code source et prédire la probabilité de présence de bugs en utilisant des métriques de complexité et un modèle ML entraîné.

## 🏗️ Architecture

```
bug_predictor/
├── data/              # Datasets bruts et traités
├── core/              # Logique métier du modèle ML
├── pipeline/          # Entraînement et évaluation
├── utils/             # Utilitaires (preprocessing, metrics)
├── app/               # API Backend (Flask)
├── interface/         # Frontend web (HTML/CSS/JS)
├── models/            # Modèles ML sauvegardés
└── tests/             # Tests unitaires
```

## 🚀 Installation

### Prérequis
- Python 3.9+
- pip

### Étapes

1. **Cloner le projet**
```bash
git clone <votre-repo>
cd bug_predictor
```

2. **Créer un environnement virtuel**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Télécharger le dataset**
```bash
python scripts/download_dataset.py
```

5. **Entraîner le modèle**
```bash
python pipeline/trainer.py
```

6. **Lancer l'application**
```bash
python app/api.py
```

L'API sera disponible sur `http://localhost:5000`

## 📖 Utilisation

### Via l'interface web
1. Ouvrir `interface/web.html` dans un navigateur
2. Coller votre code
3. Cliquer sur "Analyser"

### Via API

**Prédiction de code**
```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"code": "public class Test { ... }"}'
```

**Analyse d'un repo Git** 
```bash
curl -X POST http://localhost:5000/api/analyze-git \
  -H "Content-Type: application/json" \
  -d '{
    "git_url": "https://github.com/username/my-app.git",
    "branch": "main",
    "token": "ghp_xxx"
  }'
```

**Réponse**
```json
{
  "git_url": "https://github.com/user/repo.git",
  "files_analyzed": 25,
  "results": [...],
  "summary": {
    "high_risk": 3,
    "medium_risk": 10,
    "low_risk": 12,
    "average_score": 0.42
  }
}
```

## 🧪 Tests

```bash
pytest tests/
```

## 📊 Dataset

Le projet utilise le **Software Defect Prediction Dataset** (Kaggle) avec 21 métriques de code Java.

## 🛠️ Stack Technique

- **Backend**: Flask
- **ML**: Scikit-learn, SHAP
- **Frontend**: HTML/CSS/JavaScript
- **Database**: SQLite
- **Tests**: Pytest

## 👥 Équipe

Projet académique - Mini-projet Génie Logiciel

## 📝 License

Academic Project
