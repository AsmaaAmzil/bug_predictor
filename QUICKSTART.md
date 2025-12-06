# Bug Predictor - Quickstart Guide

## 🚀 Démarrage Rapide (3 étapes)

### 1. Installer les dépendances
```bash
cd bug_predictor
pip install -r requirements.txt
```

### 2. Télécharger le dataset
```bash
python scripts/download_dataset.py
```
Choisissez l'option 3 pour créer un dataset synthétique (test rapide)

### 3. Entraîner le modèle
```bash
python pipeline/trainer.py
```

### 4. Lancer l'application
```bash
python app/api.py
```

Ouvrez votre navigateur: `http://localhost:5000`

## 📊 Utilisation

### Via l'Interface Web
1. Entrez les métriques du code (LOC, complexité, etc.)
2. Cliquez sur "Analyser"
3. Consultez le résultat (risque LOW/MEDIUM/HIGH)

### Via API
```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "test.java",
    "features": {
      "loc": 150,
      "avg_cc": 5,
      "max_cc": 10,
      "cbo": 8,
      "wmc": 20,
      "rfc": 30
    }
  }'
```

## 🧪 Tests
```bash
pytest tests/
```

## 📚 Endpoints API

| Endpoint | Méthode | Description |
|:---|:---|:---|
| `/api/health` | GET | Health check |
| `/api/predict` | POST | Prédiction de bug |
| `/api/history` | GET | Historique des analyses |
| `/api/metrics` | GET | Métriques du modèle |
| `/api/explain/<id>` | GET | Explicabilité |

## ⚙️ Configuration

Éditez `app/config.py` pour modifier :
- Type de modèle (RandomForest, GradientBoosting)
- Hyperparamètres
- Seuils de risque
- Port de l'API

## 🔧 Troubleshooting

**Le modèle n'est pas chargé**
→ Exécutez `python pipeline/trainer.py`

**Erreur "Dataset not found"**
→ Exécutez `python scripts/download_dataset.py`

**API non accessible**
→ Vérifiez que le serveur est démarré : `python app/api.py`
