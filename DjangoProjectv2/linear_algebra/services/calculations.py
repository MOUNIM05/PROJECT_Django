"""Calculs exacts et étapes pédagogiques, indépendants de Django et des vues."""
from dataclasses import dataclass, field

import numpy as np
import sympy as sp

from .parsing import MAX_EIGEN_SIZE, MathInputError, require_square, require_vector


@dataclass
class Step:
    title: str
    latex: str = ''
    text: str = ''
    matrix: object = None


@dataclass
class Calculation:
    title: str
    message: str
    answer: object = None
    kind: str = 'success'
    matrices: list = field(default_factory=list)
    values: list = field(default_factory=list)
    steps: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    meta: dict = field(default_factory=dict)


def clean(matrix):
    return matrix.applyfunc(sp.simplify)


def is_zero(value):
    return sp.simplify(value) == 0


def zero_matrix(matrix):
    return all(is_zero(value) for value in matrix)


def real_matrix(matrix):
    return all(value.is_real is True for value in matrix)


def terms(left, right):
    return ' + '.join(rf'\left({sp.latex(a)}\right)\times\left({sp.latex(b)}\right)'
                      for a, b in zip(left, right))


def echelon(matrix, coefficient_columns=None, reduced=False):
    """Élimination explicite : aucune étape n'est reconstruite a posteriori."""
    work = matrix.copy()
    columns = work.cols if coefficient_columns is None else coefficient_columns
    steps = [Step('Matrice de départ', matrix=work.copy())]
    pivots, swaps, row = [], 0, 0
    for column in range(columns):
        pivot_row = next((i for i in range(row, work.rows) if not is_zero(work[i, column])), None)
        if pivot_row is None:
            continue
        if pivot_row != row:
            work.row_swap(row, pivot_row)
            swaps += 1
            steps.append(Step('Échanger deux lignes pour obtenir un pivot non nul',
                              rf'L_{{{row + 1}}}\leftrightarrow L_{{{pivot_row + 1}}}', matrix=work.copy()))
        pivot = work[row, column]
        if reduced and not is_zero(pivot - 1):
            work[row, :] = clean(work[row, :] / pivot)
            steps.append(Step('Normaliser la ligne du pivot',
                              rf'L_{{{row + 1}}}\leftarrow \frac{{L_{{{row + 1}}}}}{{{sp.latex(pivot)}}}',
                              matrix=work.copy()))
        targets = range(work.rows) if reduced else range(row + 1, work.rows)
        for i in targets:
            if i == row or is_zero(work[i, column]):
                continue
            factor = sp.simplify(work[i, column] / work[row, column])
            work[i, :] = clean(work[i, :] - factor * work[row, :])
            steps.append(Step('Annuler un coefficient dans la colonne du pivot',
                              rf'L_{{{i + 1}}}\leftarrow L_{{{i + 1}}}-\left({sp.latex(factor)}\right)L_{{{row + 1}}}',
                              matrix=work.copy()))
        pivots.append((row, column))
        row += 1
        if row == work.rows:
            break
    return work, pivots, swaps, steps


def solve_system(a, b):
    require_vector(b)
    if a.rows != b.rows:
        raise MathInputError('AX = B exige autant de lignes dans A et dans B.')
    augmented = a.row_join(b)
    upper, pivots, _, steps = echelon(augmented, a.cols)
    rank = len(pivots)
    contradictions = [i for i in range(a.rows)
                      if all(is_zero(upper[i, j]) for j in range(a.cols)) and not is_zero(upper[i, -1])]
    result = Calculation('Résolution du système AX = B', '',
                         matrices=[('Matrice A', a), ('Second membre B', b), ('Matrice augmentée [A | B]', augmented)],
                         steps=steps, meta={'rank_a': rank, 'rank_augmented': rank + bool(contradictions),
                                           'augmented_columns': a.cols})
    result.values = [('Rang de A', sp.Integer(rank)),
                     ('Rang de [A | B]', sp.Integer(rank + bool(contradictions)))]
    if contradictions:
        i = contradictions[0]
        result.kind = 'impossible'
        result.message = 'Système impossible : les équations sont incompatibles.'
        result.steps.append(Step('Identifier la contradiction', rf'0={sp.latex(upper[i, -1])}',
                                 'Une ligne nulle à gauche correspond à un second membre non nul.'))
        result.notes.append('Le rang de la matrice augmentée est supérieur au rang de A : aucune solution.')
        return result
    pivot_columns = {column for _, column in pivots}
    free_columns = [j for j in range(a.cols) if j not in pivot_columns]
    solution = sp.zeros(a.cols, 1)
    parameters = []
    for number, j in enumerate(free_columns, 1):
        parameter = sp.Symbol(f't_{number}')
        parameters.append(parameter)
        solution[j] = parameter
        result.steps.append(Step('Choisir une variable libre', rf'x_{{{j + 1}}}={sp.latex(parameter)}'))
    for i, j in reversed(pivots):
        rhs = upper[i, -1] - sum(upper[i, k] * solution[k] for k in range(j + 1, a.cols))
        solution[j] = sp.simplify(rhs / upper[i, j])
        result.steps.append(Step('Remonter par substitution', rf'x_{{{j + 1}}}={sp.latex(solution[j])}'))
    residual = clean(a * solution - b)
    result.answer = solution
    result.kind = 'infinite' if free_columns else 'unique'
    result.message = ('Une infinité de solutions : les variables libres paramètrent toutes les solutions.'
                      if free_columns else 'Le système possède une solution unique.')
    result.meta.update({'parameters': parameters, 'residual': residual, 'verified': zero_matrix(residual)})
    result.steps.append(Step('Vérifier dans le système initial', r'AX-B=0', matrix=residual))
    if free_columns:
        result.notes.append('Les paramètres sont arbitraires : réels pour un système réel, complexes pour un système complexe.')
    return result


def matrix_vector(a, v):
    require_vector(v)
    if a.cols != v.rows:
        raise MathInputError(f'Produit impossible : A a {a.cols} colonnes, mais v a {v.rows} coordonnées.')
    answer = clean(a * v)
    steps = [Step('Vérifier les dimensions', rf'({a.rows}\times {a.cols})({v.rows}\times 1)=({a.rows}\times 1)')]
    for i in range(a.rows):
        steps.append(Step(f'Calculer la coordonnée {i + 1}',
                          rf'(Av)_{{{i + 1}}}={terms(a.row(i), v)}={sp.latex(answer[i])}'))
    return Calculation('Produit matrice × vecteur', 'Chaque coordonnée est le produit scalaire d’une ligne de A avec v.',
                       answer, matrices=[('Matrice A', a), ('Vecteur v', v)], steps=steps,
                       notes=['La matrice représente une application linéaire : chaque colonne est l’image d’un vecteur de la base.'])


def matrix_matrix(a, b):
    if a.cols != b.rows:
        raise MathInputError(f'AB exige colonnes(A) = lignes(B) ; ici {a.cols} ≠ {b.rows}.')
    answer = clean(a * b)
    steps = [Step('Vérifier les dimensions', rf'({a.rows}\times {a.cols})({b.rows}\times {b.cols})=({a.rows}\times {b.cols})')]
    for i in range(a.rows):
        for j in range(b.cols):
            steps.append(Step(f'Ligne {i + 1} × colonne {j + 1}',
                              rf'c_{{{i + 1},{j + 1}}}={terms(a.row(i), b.col(j))}={sp.latex(answer[i, j])}'))
    result = Calculation('Produit matrice × matrice', 'La matrice AB applique d’abord B, puis A.', answer,
                         matrices=[('Matrice A', a), ('Matrice B', b)], steps=steps,
                         notes=['L’ordre des applications est essentiel : AB correspond à la composition A après B.'])
    if b.cols == a.rows:
        ba = clean(b * a)
        equal = answer.shape == ba.shape and zero_matrix(answer - ba)
        result.matrices.append(('Produit dans l’autre ordre BA', ba))
        result.meta.update({'ba': ba, 'commute': equal})
        result.notes.append('Pour cet exemple, AB = BA ; cette égalité n’est pas vraie en général.' if equal
                            else 'Dans cet exemple, AB ≠ BA : la multiplication matricielle n’est pas commutative.')
    else:
        result.meta['commute'] = None
        result.notes.append('Le produit BA n’est pas défini avec ces dimensions, bien que AB le soit.')
    return result


def dot_product(u, v):
    require_vector(u)
    require_vector(v)
    if u.rows != v.rows:
        raise MathInputError('Les deux vecteurs doivent avoir le même nombre de coordonnées.')
    product = sp.simplify((u.H * v)[0])
    nu, nv = sp.sqrt(sp.simplify((u.H * u)[0])), sp.sqrt(sp.simplify((v.H * v)[0]))
    real = real_matrix(u) and real_matrix(v)
    steps = [Step('Multiplier les coordonnées et additionner',
                  rf'\langle u,v\rangle={terms(u.conjugate(), v)}={sp.latex(product)}'),
             Step('Calculer les normes', rf'\|u\|={sp.latex(nu)},\qquad\|v\|={sp.latex(nv)}')]
    result = Calculation('Produit scalaire, normes et similarité',
                         'Le produit scalaire mesure l’alignement de deux vecteurs.' if real
                         else 'Pour les vecteurs complexes, on utilise le produit hermitien conjuguant le premier vecteur.',
                         product, matrices=[('Vecteur u', u), ('Vecteur v', v)], steps=steps,
                         values=[('Norme de u', nu), ('Norme de v', nv)],
                         meta={'norm_u': nu, 'norm_v': nv, 'dot': product, 'cosine': None, 'angle': None, 'projection': None})
    if not is_zero(nv):
        projection = clean(v * sp.simplify((v.H * u)[0] / (v.H * v)[0]))
        result.matrices.append(('Projection de u sur la direction de v', projection))
        result.meta['projection'] = projection
        result.steps.append(Step('Projeter u sur la direction de v',
                                 r'\operatorname{proj}_v(u)=\frac{\langle v,u\rangle}{\langle v,v\rangle}v', matrix=projection))
    else:
        result.notes.append('Le vecteur v est nul : sa direction et la projection sur cette direction ne sont pas définies.')
    if is_zero(nu) or is_zero(nv):
        result.kind = 'warning'
        result.notes.append('Un vecteur est nul : l’angle et la similarité cosinus ne sont pas définis (division par zéro).')
    elif real:
        cosine = sp.simplify(product / (nu * nv))
        angle = sp.acos(cosine) * 180 / sp.pi
        result.values.extend([('Similarité cosinus', cosine), ('Angle en degrés', angle)])
        result.steps.append(Step('Déduire l’angle et la similarité',
                                 rf'\cos(\theta)=\frac{{\langle u,v\rangle}}{{\|u\|\|v\|}}={sp.latex(cosine)},\quad\theta={sp.latex(angle)}^\circ'))
        result.meta.update({'cosine': cosine, 'angle': angle})
    else:
        normalized = sp.simplify(product / (nu * nv))
        result.values.append(('Produit hermitien normalisé', normalized))
        result.notes.append('L’angle géométrique réel et la similarité cosinus classique sont présentés uniquement pour les vecteurs réels.')
    return result


def determinant(a):
    require_square(a)
    n = a.rows
    value = sp.simplify(a.det())
    steps = [Step('Matrice carrée', rf'A\in\mathbb{{C}}^{{{n}\times {n}}}', matrix=a)]
    if n == 1:
        steps.append(Step('Déterminant d’ordre 1', rf'\det(A)={sp.latex(value)}'))
    elif n == 2:
        steps.append(Step('Appliquer ad − bc',
                          rf'\det(A)=({sp.latex(a[0,0])})({sp.latex(a[1,1])})-({sp.latex(a[0,1])})({sp.latex(a[1,0])})={sp.latex(value)}'))
    elif n == 3:
        positive = [(a[0,0], a[1,1], a[2,2]), (a[0,1], a[1,2], a[2,0]), (a[0,2], a[1,0], a[2,1])]
        negative = [(a[0,2], a[1,1], a[2,0]), (a[0,0], a[1,2], a[2,1]), (a[0,1], a[1,0], a[2,2])]
        product_latex = lambda xs: r'\times'.join(rf'({sp.latex(x)})' for x in xs)
        pos, neg = sum(sp.prod(xs) for xs in positive), sum(sp.prod(xs) for xs in negative)
        steps.extend([Step('Sarrus : les trois diagonales positives', ' + '.join(map(product_latex, positive)) + '=' + sp.latex(pos)),
                      Step('Sarrus : les trois diagonales négatives', ' + '.join(map(product_latex, negative)) + '=' + sp.latex(neg)),
                      Step('Soustraire les deux sommes', rf'\det(A)=({sp.latex(pos)})-({sp.latex(neg)})={sp.latex(value)}')])
    else:
        upper, _, swaps, elimination_steps = echelon(a)
        steps.extend(elimination_steps[1:])
        steps.append(Step('Produit diagonal, corrigé des échanges de lignes',
                          rf'\det(A)=(-1)^{{{swaps}}}\prod_i u_{{ii}}={sp.latex(value)}', matrix=upper))
    invertible = not is_zero(value)
    notes = ['Une matrice carrée est inversible si et seulement si son déterminant est non nul.']
    if real_matrix(a):
        notes.append('En dimension 2, |det(A)| multiplie les aires ; en dimension 3, il multiplie les volumes. Un signe négatif inverse l’orientation.')
        if not invertible:
            notes.append('Le déterminant nul traduit un écrasement dans une dimension inférieure.')
    else:
        notes.append('L’interprétation en aire orientée réelle concerne uniquement les matrices réelles.')
    return Calculation('Déterminant et inversibilité', 'La matrice est inversible.' if invertible else 'La matrice est singulière : elle n’est pas inversible.',
                       value, kind='success' if invertible else 'singular', matrices=[('Matrice A', a)],
                       steps=steps, notes=notes, meta={'invertible': invertible, 'determinant': value})


def inverse(a):
    require_square(a)
    det = sp.simplify(a.det())
    result = Calculation('Inverse d’une matrice', '', matrices=[('Matrice A', a)],
                         values=[('Déterminant', det)], meta={'determinant': det})
    if is_zero(det):
        result.kind = 'singular'
        result.message = 'Matrice non inversible : son déterminant est nul.'
        result.steps.append(Step('Tester l’inversibilité', r'\det(A)=0\;\Longrightarrow\;A^{-1}\text{ n’existe pas}'))
        result.meta['invertible'] = False
        return result
    if a.rows == 1:
        answer = sp.Matrix([[1 / a[0]]])
        result.steps.append(Step('Inverser le coefficient non nul', rf'A^{{-1}}={sp.latex(answer)}'))
    elif a.rows == 2:
        adjugate = sp.Matrix([[a[1,1], -a[0,1]], [-a[1,0], a[0,0]]])
        answer = clean(adjugate / det)
        result.steps.extend([Step('Permuter a et d, puis changer les signes de b et c', matrix=adjugate),
                             Step('Diviser par le déterminant', rf'A^{{-1}}=\frac{{1}}{{{sp.latex(det)}}}{sp.latex(adjugate)}', matrix=answer)])
    else:
        augmented = a.row_join(sp.eye(a.rows))
        reduced, _, _, result.steps = echelon(augmented, a.cols, reduced=True)
        answer = clean(reduced[:, a.cols:])
        result.meta['augmented_columns'] = a.cols
        result.notes.append('Gauss-Jordan applique les mêmes opérations à A et à I : [A | I] devient [I | A⁻¹].')
    verification = clean(a * answer)
    result.answer = answer
    result.message = 'L’inverse existe ; le produit AA⁻¹ redonne la matrice identité.'
    result.steps.append(Step('Vérifier AA⁻¹ = I', r'AA^{-1}=I', matrix=verification))
    result.meta.update({'invertible': True, 'verified': zero_matrix(verification - sp.eye(a.rows)), 'verification': verification})
    return result


def eigen(a):
    require_square(a)
    if a.rows > MAX_EIGEN_SIZE:
        raise MathInputError('Le calcul pédagogique des valeurs propres est limité aux matrices d’ordre 1 à 3.')
    lam = sp.Symbol('lambda')
    polynomial = sp.expand((-1) ** a.rows * a.charpoly(lam).as_expr())
    steps = [Step('Soustraire λ sur la diagonale', matrix=a - lam * sp.eye(a.rows)),
             Step('Construire le polynôme caractéristique', rf'p_A(\lambda)=\det(A-\lambda I)={sp.latex(polynomial)}'),
             Step('Résoudre l’équation caractéristique', rf'{sp.latex(polynomial)}=0')]
    if a.rows == 2:
        steps.insert(2, Step('Développer le déterminant d’ordre 2',
                            rf'({sp.latex(a[0,0])}-\lambda)({sp.latex(a[1,1])}-\lambda)-({sp.latex(a[0,1])})({sp.latex(a[1,0])})=0'))
    roots = sp.roots(polynomial, lam, cubics=False, quartics=False)
    exact = sum(roots.values()) == a.rows
    spaces = []
    if exact:
        for value, multiplicity in sorted(roots.items(), key=lambda item: sp.default_sort_key(item[0])):
            basis = (a - value * sp.eye(a.rows)).nullspace()
            normalized = []
            for v in basis:
                first = next(x for x in v if not is_zero(x))
                v = clean(v / first)
                residual = clean(a * v - value * v)
                verified = zero_matrix(residual)
                normalized.append({'vector': v, 'image': clean(a * v), 'residual': residual, 'verified': verified})
                steps.append(Step('Résoudre (A − λI)v = 0 avec v non nul',
                                  rf'\lambda={sp.latex(value)},\quad v={sp.latex(v)}'))
                steps.append(Step('Vérifier Av = λv',
                                  rf'Av={sp.latex(clean(a * v))}={sp.latex(value)}\,{sp.latex(v)}', matrix=residual))
            spaces.append({'value': value, 'multiplicity': int(multiplicity), 'basis': normalized})
    else:
        values, vectors = np.linalg.eig(np.array(a.evalf().tolist(), dtype=complex))
        for index, value in enumerate(values):
            numeric_vector = vectors[:, index]
            v = sp.Matrix([sp.Float(float(x.real), 12) + sp.I * sp.Float(float(x.imag), 12) for x in numeric_vector])
            eigenvalue = sp.Float(float(value.real), 12) + sp.I * sp.Float(float(value.imag), 12)
            residual = clean(a * v - eigenvalue * v)
            error = float(np.linalg.norm(np.array(residual.evalf().tolist(), dtype=complex)))
            scale = max(1.0, float(np.linalg.norm(np.array(a.evalf().tolist(), dtype=complex))))
            spaces.append({'value': eigenvalue, 'multiplicity': 1,
                           'basis': [{'vector': v, 'image': clean(a * v), 'residual': residual,
                                      'verified': error <= 1e-9 * scale}], 'residual_norm': error})
            steps.append(Step('Vérification numérique du résidu',
                              rf'\|Av-\lambda v\|\approx {sp.latex(sp.Float(error, 5))}'))
    diagonalizable = sum(len(space['basis']) for space in spaces) == a.rows if exact else None
    result = Calculation('Valeurs propres et vecteurs propres',
                         'Le polynôme caractéristique et les espaces propres sont calculés exactement.' if exact
                         else 'Polynôme exact ; valeurs et vecteurs propres approchés numériquement pour cette matrice.',
                         matrices=[('Matrice A', a)], values=[('Polynôme det(A − λI)', polynomial)], steps=steps,
                         meta={'polynomial': polynomial, 'symbol': lam, 'spaces': spaces,
                               'exact': exact, 'diagonalizable': diagonalizable})
    if exact:
        result.notes.append('La matrice est diagonalisable sur ℂ.' if diagonalizable
                            else 'La matrice n’a pas assez de vecteurs propres indépendants pour être diagonalisable.')
    if not exact:
        result.notes.append('Pour une cubique sans factorisation simple, NumPy fournit une approximation ; le résidu Av − λv mesure sa précision. Les multiplicités numériques ne sont pas une preuve de diagonalisabilité.')
    result.notes.append('En ACP, on centre les données puis on diagonalise leur matrice de covariance, réelle symétrique. Les vecteurs propres donnent les axes principaux et les valeurs propres la variance portée par ces axes.')
    return result


OPERATIONS = {'gauss': solve_system, 'matrice-vecteur': matrix_vector, 'matrice-matrice': matrix_matrix,
              'produit-scalaire': dot_product, 'determinant': determinant, 'inverse': inverse, 'valeurs-propres': eigen}


def calculate(topic, matrices):
    if topic not in OPERATIONS:
        raise MathInputError('Opération inconnue.')
    args = {'gauss': ('a', 'b'), 'matrice-vecteur': ('a', 'v'), 'matrice-matrice': ('a', 'b'),
            'produit-scalaire': ('u', 'v')}.get(topic, ('a',))
    return OPERATIONS[topic](*(matrices[key] for key in args))
