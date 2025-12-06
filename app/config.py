# Configuration pour Bug Predictor

# Application
APP_NAME = "Bug Predictor"
APP_VERSION = "1.0.0"
DEBUG = True
HOST = "0.0.0.0"
PORT = 5000

# Chemins
DATA_DIR = "data"
MODELS_DIR = "models"
RAW_DATA_PATH = "data/raw_dataset.csv"
PROCESSED_DATA_PATH = "data/processed_dataset.csv"
MODEL_PATH = "models/bug_predictor.pkl"

# Dataset
DATASET_URL = "https://www.kaggle.com/datasets/semillerouis/software-defect-prediction"
TEST_SIZE = 0.2
VALIDATION_SIZE = 0.15
RANDOM_STATE = 42

# Modèle ML
MODEL_TYPE = "RandomForest"  # Options: RandomForest, GradientBoosting, SVM
N_ESTIMATORS = 100
MAX_DEPTH = 20
MIN_SAMPLES_SPLIT = 5

# Hyperparamètres Grid Search
PARAM_GRID = {
    'n_estimators': [50, 100, 200],
    'max_depth': [10, 20, 30],
    'min_samples_split': [2, 5, 10]
}

# Métriques
METRICS = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']

# Seuils de risque
RISK_THRESHOLD_LOW = 0.3
RISK_THRESHOLD_MEDIUM = 0.6
# > 0.6 = HIGH

# Base de données
DB_PATH = "data/bug_predictor.db"
DB_TYPE = "sqlite"  # Options: sqlite, postgresql

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = "logs/app.log"

# Git Integration
GIT_TEMP_DIR = "data/git_clones"
GIT_CLONE_TIMEOUT = 120  # seconds
MAX_REPO_SIZE_MB = 500

# CORS (pour l'API)
CORS_ORIGINS = ["*"]  # En production: mettre les domaines spécifiques

# Features utilisées pour la prédiction (KAGGLE DATASET - Halstead + McCabe metrics)
FEATURES = [
    'loc',           # Lines of Code
    'v(g)',          # Cyclomatic complexity
    'ev(g)',         # Essential complexity
    'iv(g)',         # Design complexity
    'n',             # Halstead length
    'v',             # Halstead volume
    'l',             # Halstead level
    'd',             # Halstead difficulty
    'i',             # Halstead intelligence
    'e',             # Halstead effort
    'b',             # Halstead bugs
    't',             # Halstead time
    'lOCode',        # Lines of code (excluding comments)
    'lOComment',     # Lines of comments
    'lOBlank',       # Blank lines
    'locCodeAndComment',  # Lines with code and comments
    'uniq_Op',       # Unique operators
    'uniq_Opnd',     # Unique operands
    'total_Op',      # Total operators
    'total_Opnd',    # Total operands
    'branchCount'    # Number of branches
]

# Variable cible (1 = defect, 0 = no defect)
TARGET = 'defects'
