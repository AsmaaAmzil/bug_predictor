"""
Module d'analyse de code source pour extraire les features
Utilise radon pour calculer la complexité et autres métriques
"""

import ast
import re
from radon.complexity import cc_visit
from radon.metrics import mi_visit, h_visit
from radon.raw import analyze


def extract_features_from_code(code: str) -> dict:
    """
    Extrait les features d'un code Python
    
    Args:
        code: Code source Python
        
    Returns:
        Dict avec les 20 features nécessaires
    """
    features = {}
    
    try:
        # 1. Analyse brute (LOC, commentaires, etc.)
        raw_analysis = analyze(code)
        
        features['loc'] = raw_analysis.loc  # Lines of Code
        features['npm'] = count_functions(code)  # Number of Public Methods
        
        # 2. Complexité cyclomatique
        complexity_list = cc_visit(code)
        if complexity_list:
            complexities = [item.complexity for item in complexity_list]
            features['avg_cc'] = sum(complexities) / len(complexities)
            features['max_cc'] = max(complexities)
            features['wmc'] = sum(complexities)  # Weighted Methods per Class
        else:
            features['avg_cc'] = 1
            features['max_cc'] = 1
            features['wmc'] = 1
        
        # 3. Analyse AST pour métriques OO
        try:
            tree = ast.parse(code)
            features['dit'] = calculate_inheritance_depth(tree)
            features['noc'] = count_classes(tree)
            features['num_imports'] = count_imports(tree)
        except:
            features['dit'] = 0
            features['noc'] = 0
            features['num_imports'] = 0
        
        # 4. Métriques de couplage (estimées)
        features['cbo'] = estimate_coupling(code)
        features['rfc'] = features['npm'] + features['num_imports']
        
        # 5. Cohésion (estimée)
        features['lcom'] = 0.5  # Valeur par défaut
        features['lcom3'] = 0.5
        
        # 6. Autres métriques (valeurs par défaut ou estimées)
        features['ca'] = min(features['num_imports'], 10)  # Afferent coupling
        features['ce'] = min(features['cbo'], 15)  # Efferent coupling
        features['dam'] = 0.5
        features['moa'] = 0
        features['mfa'] = 0.3
        features['cam'] = 0.6
        features['ic'] = 0
        features['cbm'] = features['npm'] * 2
        features['amc'] = features['avg_cc']
        
    except Exception as e:
        print(f"Erreur lors de l'extraction: {e}")
        # Valeurs par défaut en cas d'erreur
        features = get_default_features()
    
    return features


def count_functions(code: str) -> int:
    """Compte le nombre de fonctions"""
    try:
        tree = ast.parse(code)
        return sum(1 for node in ast.walk(tree) if isinstance(node, ast.FunctionDef))
    except:
        return 0


def count_classes(tree) -> int:
    """Compte le nombre de classes"""
    return sum(1 for node in ast.walk(tree) if isinstance(node, ast.ClassDef))


def count_imports(tree) -> int:
    """Compte le nombre d'imports"""
    imports = sum(1 for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom)))
    return imports


def calculate_inheritance_depth(tree) -> int:
    """Calcule la profondeur d'héritage maximum"""
    max_depth = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            depth = len(node.bases)
            max_depth = max(max_depth, depth)
    return max_depth


def estimate_coupling(code: str) -> int:
    """Estime le couplage basé sur les appels de méthodes externes"""
    # Compte les appels de type objet.methode()
    pattern = r'\w+\.\w+\('
    matches = re.findall(pattern, code)
    return min(len(set(matches)), 30) // 3  # Normaliser


def get_default_features() -> dict:
    """Retourne des features par défaut en cas d'erreur"""
    return {
        'wmc': 10, 'dit': 0, 'noc': 0, 'cbo': 5, 'rfc': 15,
        'lcom': 0.5, 'ca': 3, 'ce': 5, 'npm': 5, 'lcom3': 0.5,
        'loc': 50, 'dam': 0.5, 'moa': 0, 'mfa': 0.3, 'cam': 0.6,
        'ic': 0, 'cbm': 10, 'amc': 3, 'max_cc': 5, 'avg_cc': 3
    }


# Test
if __name__ == '__main__':
    test_code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

class Calculator:
    def add(self, a, b):
        return a + b
    
    def multiply(self, a, b):
        result = 0
        for i in range(b):
            result += a
        return result
"""
    
    features = extract_features_from_code(test_code)
    print("Features extraites:")
    for key, value in features.items():
        print(f"  {key}: {value}")
