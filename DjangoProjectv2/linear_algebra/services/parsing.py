"""Lecture bornée de nombres exacts, sans évaluation de code utilisateur."""
import ast
import math
import re

import sympy as sp

MAX_SIZE = 5
MAX_EIGEN_SIZE = 3


class MathInputError(ValueError):
    pass


def parse_scalar(value):
    """Accepte décimaux, fractions, sqrt et i ; aucun symbole libre ni eval."""
    if isinstance(value, bool) or value is None:
        raise MathInputError('Saisissez un nombre, une fraction ou une racine carrée.')
    text = str(value).strip().replace('−', '-').replace(',', '.').replace('^', '**')
    if not text or len(text) > 64:
        raise MathInputError('Chaque coefficient doit contenir entre 1 et 64 caractères.')
    text = re.sub(r'(?<=[0-9)])\s*(?=[iI]\b)', '*', text)
    try:
        tree = ast.parse(text, mode='eval')
        if sum(1 for _ in ast.walk(tree)) > 45:
            raise MathInputError('Expression trop longue : simplifiez le coefficient.')

        def read_node(node):
            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                literal = ast.get_source_segment(text, node)
                if len(re.sub(r'\D', '', literal)) > 18:
                    raise MathInputError('Utilisez au plus 18 chiffres par nombre.')
                exponent = re.search(r'[eE]([+-]?\d+)', literal)
                if exponent and abs(int(exponent.group(1))) > 18:
                    raise MathInputError('L’exposant décimal doit être compris entre -18 et 18.')
                return sp.Rational(literal)
            if isinstance(node, ast.Name) and node.id in ('i', 'I'):
                return sp.I
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                number = read(node.operand)
                return -number if isinstance(node.op, ast.USub) else number
            if isinstance(node, ast.BinOp):
                left, right = read(node.left), read(node.right)
                if isinstance(node.op, ast.Add):
                    return left + right
                if isinstance(node.op, ast.Sub):
                    return left - right
                if isinstance(node.op, ast.Mult):
                    return left * right
                if isinstance(node.op, ast.Div):
                    if right == 0:
                        raise MathInputError('Division par zéro dans un coefficient.')
                    return left / right
                if isinstance(node.op, ast.Pow):
                    if not right.is_Integer or abs(right) > 6:
                        raise MathInputError('Les puissances doivent être entières, entre -6 et 6.')
                    if left == 0 and right < 0:
                        raise MathInputError('Division par zéro dans une puissance.')
                    return left ** right
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == 'sqrt' and len(node.args) == 1 and not node.keywords):
                return sp.sqrt(read(node.args[0]))
            raise MathInputError('Expression non autorisée. Exemples : -2, 0.5, 1/3, sqrt(2), 1+2*i.')

        def read(node):
            result = read_node(node)
            if len(str(result)) > 180:
                raise MathInputError('Coefficient trop complexe : simplifiez les calculs intermédiaires.')
            return result

        result = sp.simplify(read(tree.body))
        if result.has(sp.nan, sp.zoo, sp.oo, -sp.oo) or result.free_symbols:
            raise MathInputError('Les coefficients doivent être des nombres finis.')
        numeric = complex(result.evalf())
        if not math.isfinite(numeric.real) or not math.isfinite(numeric.imag) or abs(numeric) > 1_000_000:
            raise MathInputError('Le module de chaque coefficient doit être inférieur ou égal à 1 000 000.')
        if len(str(result)) > 180:
            raise MathInputError('Coefficient trop complexe : utilisez une expression plus simple.')
        return result
    except MathInputError:
        raise
    except (SyntaxError, TypeError, ValueError, ZeroDivisionError, OverflowError, RecursionError):
        raise MathInputError('Coefficient invalide. Exemples : 2, -0.5, 1/3, sqrt(2), i.') from None


def parse_matrix(values, label='A', max_size=MAX_SIZE):
    if not isinstance(values, (list, tuple)) or not 1 <= len(values) <= max_size:
        raise MathInputError(f'{label} doit comporter entre 1 et {max_size} lignes.')
    if not isinstance(values[0], (list, tuple)) or not 1 <= len(values[0]) <= max_size:
        raise MathInputError(f'{label} doit comporter entre 1 et {max_size} colonnes.')
    columns = len(values[0])
    if any(not isinstance(row, (list, tuple)) or len(row) != columns for row in values):
        raise MathInputError(f'Toutes les lignes de {label} doivent avoir la même longueur.')
    rows = []
    for i, row in enumerate(values):
        parsed = []
        for j, value in enumerate(row):
            try:
                parsed.append(parse_scalar(value))
            except MathInputError as error:
                raise MathInputError(f'{label}, ligne {i + 1}, colonne {j + 1} : {error}') from None
        rows.append(parsed)
    return sp.Matrix(rows)


def require_square(matrix):
    if matrix.rows != matrix.cols:
        raise MathInputError('Cette opération exige une matrice carrée : autant de lignes que de colonnes.')


def require_vector(vector):
    if vector.cols != 1:
        raise MathInputError('Un vecteur doit être saisi sous forme de colonne.')
