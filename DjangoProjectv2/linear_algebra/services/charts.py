"""Visualisations Matplotlib/NumPy sans état graphique global partagé."""
import base64
import io

import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Polygon

from .calculations import real_matrix

COLORS = {'original': '#94a3b8', 'image': '#4f46e5', 'second': '#f59e0b', 'third': '#059669'}


class GeometryUnavailable(ValueError):
    """Un résultat exact peut dépasser l'échelle représentable d'un graphique."""


def numeric(matrix):
    try:
        values = np.array(matrix.evalf().tolist(), dtype=float)
    except (OverflowError, ValueError):
        raise GeometryUnavailable from None
    if not np.all(np.isfinite(values)) or np.max(np.abs(values)) > 1e100:
        raise GeometryUnavailable
    return values


def axes(figure, title):
    ax = figure.add_subplot(111)
    ax.set_title(title, fontsize=12, fontweight='bold', color='#1e293b', pad=15)
    ax.axhline(0, color='#cbd5e1', linewidth=.8)
    ax.axvline(0, color='#cbd5e1', linewidth=.8)
    ax.grid(True, color='#e2e8f0', linewidth=.6, alpha=.75)
    ax.set_xlabel('Coordonnée 1')
    ax.set_ylabel('Coordonnée 2')
    ax.set_aspect('equal', adjustable='box')
    for spine in ax.spines.values():
        spine.set_color('#e2e8f0')
    return ax


def arrow(ax, vector, label, color):
    x, y = np.asarray(vector, dtype=float).reshape(2)
    ax.annotate('', xy=(x, y), xytext=(0, 0),
                arrowprops={'arrowstyle': '->', 'color': color, 'lw': 2.4})
    ax.scatter([x], [y], s=24, color=color, label=label, zorder=5)


def frame(ax, points):
    points = np.vstack([np.zeros((1, 2)), *[np.asarray(point).reshape(-1, 2) for point in points]])
    low, high = points.min(axis=0), points.max(axis=0)
    span = max(1.0, float(np.max(high - low)))
    center = (high + low) / 2
    ax.set_xlim(center[0] - .7 * span, center[0] + .7 * span)
    ax.set_ylim(center[1] - .7 * span, center[1] + .7 * span)
    ax.legend(loc='best', fontsize=9, framealpha=.95)


def polygon(ax, points, label, color, dashed=False):
    ax.add_patch(Polygon(points, closed=True, facecolor=color, edgecolor=color, alpha=.15,
                         linewidth=2, linestyle='--' if dashed else '-'))
    ax.plot(points[:, 0], points[:, 1], color=color, linewidth=2,
            linestyle='--' if dashed else '-', label=label)


def build_chart(topic, matrices, result):
    try:
        return _build_chart(topic, matrices, result)
    except GeometryUnavailable:
        return None, 'Le résultat exact est conservé ; son échelle dépasse les limites de cette visualisation numérique.'


def _build_chart(topic, matrices, result):
    if not all(real_matrix(matrix) for matrix in matrices.values()):
        return None, 'Les calculs complexes sont conservés ; la visualisation géométrique est réservée aux données réelles.'
    figure = Figure(figsize=(7.8, 5.2), facecolor='white', layout='constrained')
    unit = np.array([[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]], dtype=float)
    if topic == 'gauss' and matrices['a'].cols == 2:
        ax = axes(figure, 'Équations du système dans le plan')
        a, b = numeric(matrices['a']), numeric(matrices['b']).ravel()
        bound = 5.0
        if result.kind == 'unique':
            solution = numeric(result.answer).ravel()
            bound = max(bound, float(np.max(np.abs(solution))) * 1.5 + 1)
            ax.scatter(*solution, color=COLORS['image'], s=75, zorder=7, label='Solution commune')
        grid = np.linspace(-bound, bound, 200)
        for i, (row, rhs) in enumerate(zip(a, b)):
            if row[1] != 0:
                ax.plot(grid, (rhs - row[0] * grid) / row[1], label=f'Équation {i + 1}')
            elif row[0] != 0:
                ax.axvline(rhs / row[0], label=f'Équation {i + 1}', linestyle='--')
        ax.set_xlim(-bound, bound)
        ax.set_ylim(-bound, bound)
        handles, _ = ax.get_legend_handles_labels()
        if handles:
            ax.legend(fontsize=9)
        caption = 'Les intersections des droites correspondent aux solutions communes des équations non triviales.'
    elif topic == 'matrice-vecteur' and matrices['a'].shape == (2, 2) and matrices['v'].rows == 2:
        ax = axes(figure, 'Vecteur initial et image par la transformation')
        a, v, image = numeric(matrices['a']), numeric(matrices['v']).ravel(), numeric(result.answer).ravel()
        for value in range(-2, 3):
            line = np.array([[value, -2], [value, 2]], dtype=float) @ a.T
            ax.plot(*line.T, color='#c7d2fe', linewidth=.8)
            line = np.array([[-2, value], [2, value]], dtype=float) @ a.T
            ax.plot(*line.T, color='#c7d2fe', linewidth=.8)
        arrow(ax, v, 'Vecteur v', COLORS['second'])
        arrow(ax, image, 'Image Av', COLORS['image'])
        frame(ax, [v, image, unit @ a.T])
        caption = 'La grille pâle représente la base transformée. Comparez la direction et la longueur de v et Av.'
    elif topic == 'matrice-matrice' and matrices['a'].shape == matrices['b'].shape == (2, 2):
        ax = axes(figure, 'Composition : B agit avant A dans le produit AB')
        b = numeric(matrices['b'])
        image_b, image_ab = unit @ b.T, unit @ numeric(result.answer).T
        polygon(ax, unit, 'Carré unité', COLORS['original'])
        polygon(ax, image_b, 'Après B', COLORS['second'])
        polygon(ax, image_ab, 'Après B puis A : AB', COLORS['image'])
        points = [unit, image_b, image_ab]
        if result.meta.get('ba') is not None:
            image_ba = unit @ numeric(result.meta['ba']).T
            polygon(ax, image_ba, 'Après A puis B : BA', COLORS['third'], dashed=True)
            points.append(image_ba)
        frame(ax, points)
        caption = 'L’ordre des transformations peut changer l’image du carré unité.'
    elif topic == 'produit-scalaire' and matrices['u'].rows == matrices['v'].rows == 2:
        ax = axes(figure, 'Vecteurs et projection orthogonale')
        u, v = numeric(matrices['u']).ravel(), numeric(matrices['v']).ravel()
        arrow(ax, u, 'Vecteur u', COLORS['image'])
        arrow(ax, v, 'Vecteur v', COLORS['second'])
        points = [u, v]
        if result.meta['projection'] is not None:
            projection = numeric(result.meta['projection']).ravel()
            arrow(ax, projection, 'Projection de u sur v', COLORS['third'])
            ax.plot([u[0], projection[0]], [u[1], projection[1]], '--', color='#64748b', label='Résidu orthogonal')
            points.append(projection)
        frame(ax, points)
        caption = 'Le segment pointillé relie u à sa projection sur la droite portée par v.'
    elif topic in ('determinant', 'inverse') and matrices['a'].shape == (2, 2):
        ax = axes(figure, 'Image du carré unité et aire orientée')
        image = unit @ numeric(matrices['a']).T
        polygon(ax, unit, 'Carré unité : aire 1', COLORS['original'])
        polygon(ax, image, 'Image par A', COLORS['image'])
        points = [unit, image]
        if topic == 'inverse' and result.answer is not None:
            restored = image @ numeric(result.answer).T
            polygon(ax, restored, 'Retour par A⁻¹', COLORS['third'], dashed=True)
            points.append(restored)
        frame(ax, points)
        caption = 'La valeur absolue du déterminant multiplie les aires ; un déterminant nul écrase le carré sur une droite ou un point.'
    elif topic == 'valeurs-propres' and matrices['a'].shape == (2, 2):
        eligible = [(space['value'], item['vector']) for space in result.meta['spaces']
                    if space['value'].is_real is True for item in space['basis'] if real_matrix(item['vector'])]
        if not eligible:
            return None, 'Cette matrice ne possède aucune direction propre réelle : ses valeurs propres sont complexes.'
        ax = axes(figure, 'Directions propres réelles : Av reste colinéaire à v')
        points = []
        for index, (value, vector) in enumerate(eligible):
            v = numeric(vector).ravel()
            v = v / np.linalg.norm(v)
            image = float(value.evalf()) * v
            color = ['#4f46e5', '#059669'][index % 2]
            arrow(ax, v, f'v{index + 1}', color)
            arrow(ax, image, f'Av{index + 1} (λ = {float(value.evalf()):.3g})', COLORS['second'])
            ax.plot([-v[0] * 3, v[0] * 3], [-v[1] * 3, v[1] * 3], '--', color=color, alpha=.3)
            points.extend([v, image, -3 * v, 3 * v])
        frame(ax, points)
        caption = 'Une valeur propre négative inverse le sens ; une valeur propre nulle envoie le vecteur propre sur l’origine.'
    else:
        return None, 'La visualisation géométrique est proposée en dimension 2 ; les calculs restent disponibles dans les dimensions autorisées.'
    buffer = io.BytesIO()
    figure.savefig(buffer, format='png', dpi=125, bbox_inches='tight', facecolor='white')
    return 'data:image/png;base64,' + base64.b64encode(buffer.getvalue()).decode('ascii'), caption
