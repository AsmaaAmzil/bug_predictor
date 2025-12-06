"""
Module d'analyse de code Java pour extraire les métriques Halstead + McCabe
Compatible avec le dataset Kaggle (JM1, KC1, PC1, PC2)
"""

import re
from collections import defaultdict
import ast


def extract_features_from_java_code(code: str) -> dict:
    """
    Extrait les métriques Halstead + McCabe d'un code Java
    
    Args:
        code: Code source Java
        
    Returns:
        Dict avec les 21 features du dataset Kaggle
    """
    features = {}
    
    try:
        # Nettoyer le code
        code_clean = remove_comments(code)
        
        # 1. Métriques de lignes
        features['loc'] = count_lines_of_code(code)
        features['lOCode'] = count_code_lines(code_clean)
        features['lOComment'] = count_comment_lines(code)
        features['lOBlank'] = count_blank_lines(code)
        features['locCodeAndComment'] = 0  # Simplifié
        
        # 2. Métriques de McCabe (complexité)
        mccabe = calculate_mccabe_complexity(code_clean)
        features['v(g)'] = mccabe['cyclomatic']  # Complexité cyclomatique
        features['ev(g)'] = mccabe['essential']  # Complexité essentielle
        features['iv(g)'] = mccabe['design']     # Complexité de design
        
        # 3. Métriques de Halstead
        halstead = calculate_halstead_metrics(code_clean)
        features['n'] = halstead['length']
        features['v'] = halstead['volume']
        features['l'] = halstead['level']
        features['d'] = halstead['difficulty']
        features['i'] = halstead['intelligence']
        features['e'] = halstead['effort']
        features['b'] = halstead['bugs']
        features['t'] = halstead['time']
        
        # 4. Métriques d'opérateurs
        operators = count_operators(code_clean)
        features['uniq_Op'] = operators['unique']
        features['total_Op'] = operators['total']
        
        # 5. Métriques d'opérandes
        operands = count_operands(code_clean)
        features['uniq_Opnd'] = operands['unique']
        features['total_Opnd'] = operands['total']
        
        # 6. Branches
        features['branchCount'] = count_branches(code_clean)
        
    except Exception as e:
        print(f"Erreur extraction: {e}")
        features = get_default_features()
    
    return features


def remove_comments(code: str) -> str:
    """Supprime les commentaires Java"""
    code = re.sub(r'//.*?$', '', code, flags=re.MULTILINE)
    code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
    return code


def count_lines_of_code(code: str) -> int:
    """Compte les lignes de code totales"""
    return len(code.split('\n'))


def count_code_lines(code: str) -> int:
    """Compte les lignes de code (sans blancs ni commentaires)"""
    lines = [line.strip() for line in code.split('\n')]
    return sum(1 for line in lines if line and line not in ['{', '}', ''])


def count_comment_lines(code: str) -> int:
    """Compte les lignes de commentaires"""
    single_line = len(re.findall(r'//.*$', code, flags=re.MULTILINE))
    multi_line = len(re.findall(r'/\*.*?\*/', code, flags=re.DOTALL))
    return single_line + multi_line


def count_blank_lines(code: str) -> int:
    """Compte les lignes blanches"""
    lines = code.split('\n')
    return sum(1 for line in lines if not line.strip())


def calculate_mccabe_complexity(code: str) -> dict:
    """
    Calcule les métriques de McCabe
    - v(g): Complexité cyclomatique
    - ev(g): Complexité essentielle
    - iv(g): Complexité de design
    """
    # Patterns de décision
    decision_points = [
        r'\bif\b', r'\belse\b', r'\bfor\b', r'\bwhile\b', r'\bdo\b',
        r'\bcase\b', r'\bcatch\b', r'\?', r'&&', r'\|\|'
    ]
    
    cyclomatic = 1  # Base
    for pattern in decision_points:
        cyclomatic += len(re.findall(pattern, code))
    
    # Estimation simplifiée pour ev(g) et iv(g)
    essential = max(1, cyclomatic // 2)
    design = max(1, cyclomatic // 3)
    
    return {
        'cyclomatic': cyclomatic,
        'essential': essential,
        'design': design
    }


def count_operators(code: str) -> dict:
    """Compte les opérateurs uniques et totaux"""
    # Opérateurs Java
    operators = re.findall(r'[+\-*/%=<>!&|^~?:]|\b(new|instanceof|sizeof)\b', code)
    return {
        'unique': len(set(operators)),
        'total': len(operators)
    }


def count_operands(code: str) -> dict:
    """Compte les opérandes (variables, constantes)"""
    # Identifiants et nombres
    operands = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b|\b\d+\.?\d*\b', code)
    # Filtrer mots-clés
    keywords = {'if', 'else', 'for', 'while', 'do', 'return', 'public', 'private', 
                'class', 'void', 'int', 'boolean', 'new', 'this', 'super'}
    operands = [op for op in operands if op not in keywords]
    
    return {
        'unique': len(set(operands)),
        'total': len(operands)
    }


def count_branches(code: str) -> int:
    """Compte le nombre de branches"""
    branches = len(re.findall(r'\b(if|else|case|catch)\b', code))
    return branches


def calculate_halstead_metrics(code: str) -> dict:
    """
    Calcule les métriques de Halstead
    """
    operators = count_operators(code)
    operands = count_operands(code)
    
    n1 = operators['unique']  # Nombre d'opérateurs uniques
    n2 = operands['unique']   # Nombre d'opérandes uniques
    N1 = operators['total']   # Nombre total d'opérateurs
    N2 = operands['total']    # Nombre total d'opérandes
    
    # Éviter division par zéro
    n1 = max(n1, 1)
    n2 = max(n2, 1)
    N1 = max(N1, 1)
    N2 = max(N2, 1)
    
    # Calculs Halstead
    import math
    
    length = N1 + N2  # n
    vocabulary = n1 + n2
    volume = length * math.log2(vocabulary) if vocabulary > 1 else length  # v
    difficulty = (n1 / 2.0) * (N2 / n2)  # d
    level = 1.0 / difficulty if difficulty > 0 else 1  # l
    effort = difficulty * volume  # e
    time_required = effort / 18.0  # t (secondes)
    bugs = volume / 3000.0  # b
    intelligence = level * volume  # i
    
    return {
        'length': int(length),
        'volume': round(volume, 2),
        'level': round(level, 4),
        'difficulty': round(difficulty, 2),
        'intelligence': round(intelligence, 2),
        'effort': round(effort, 2),
        'bugs': round(bugs, 4),
        'time': round(time_required, 2)
    }


def get_default_features() -> dict:
    """Retourne des features par défaut"""
    return {
        'loc': 50, 'v(g)': 5, 'ev(g)': 3, 'iv(g)': 2,
        'n': 100, 'v': 500, 'l': 0.1, 'd': 10,
        'i': 50, 'e': 5000, 'b': 0.17, 't': 277,
        'lOCode': 40, 'lOComment': 5, 'lOBlank': 5,
        'locCodeAndComment': 0, 'uniq_Op': 15, 'uniq_Opnd': 30,
        'total_Op': 80, 'total_Opnd': 120, 'branchCount': 8
    }


# Test
if __name__ == '__main__':
    test_java_code = """
public class Calculator {
    private int result;
    
    public int add(int a, int b) {
        if (a < 0 || b < 0) {
            return -1;
        }
        result = a + b;
        return result;
    }
    
    public int factorial(int n) {
        if (n <= 1) {
            return 1;
        }
        return n * factorial(n - 1);
    }
}
"""
    
    features = extract_features_from_java_code(test_java_code)
    print("Features extraites (Halstead + McCabe):")
    for key, value in features.items():
        print(f"  {key}: {value}")
