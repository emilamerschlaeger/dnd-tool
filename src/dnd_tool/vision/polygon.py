"""Sichtpolygon pro Ursprung (F2, E-064, E-072, E-073). Nur ``core`` und numpy.

Strahlen auf jedes Strahlziel (Endpunkte, Verbindungsenden, Schnittpunkte), dazu je
zwei Nebenstrahlen um ``SIDE_ANGLE``. Jeder Strahl endet am ersten Treffer einer
sperrenden Strecke. "Im Zweifel blockieren": Berührt ein Strahl eine Strecke nur an
ihrem Endpunkt (Toleranz EPS), zählt das als Treffer.
"""

from __future__ import annotations

import numpy as np

from dnd_tool.vision.segments import EPS, Prepared

# Nebenstrahlen (E-073): zwischen 1e-6 und 6e-4 rad
SIDE_ANGLE = 1e-5
# Strahlen je Block: begrenzt den Speicher (Strahlen mal Strecken)
RAY_CHUNK = 512


def ray_hits(
    origin: tuple[float, float], directions: np.ndarray, a: np.ndarray, b: np.ndarray
) -> np.ndarray:
    """Abstand bis zum ersten Treffer für jede Richtung (R, 2, Einheitsvektoren).

    Gleiche Funktion für Berechnung und Testreferenz (E-073). Ein Treffer liegt vor,
    wenn der Schnitt auf der Strecke liegt (mit EPS in Kartenpixeln an den Enden) und
    vor dem Ursprung (t > EPS). Parallele Strecken treffen nicht.
    """
    ox, oy = origin
    seg = b - a  # (S, 2)
    seg_len = np.hypot(seg[:, 0], seg[:, 1])
    rel = a - np.array([ox, oy])  # (S, 2)
    result = np.full(len(directions), np.inf)
    for start in range(0, len(directions), RAY_CHUNK):
        d = directions[start : start + RAY_CHUNK]  # (R, 2)
        # O + t d = A + s (B - A)  ->  t d - s seg = rel
        denom = d[:, 0:1] * (-seg[None, :, 1]) - d[:, 1:2] * (-seg[None, :, 0])  # (R, S)
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (
                rel[None, :, 0] * (-seg[None, :, 1]) - rel[None, :, 1] * (-seg[None, :, 0])
            ) / denom
            s = (d[:, 0:1] * rel[None, :, 1] - d[:, 1:2] * rel[None, :, 0]) / denom
        tol = EPS / np.maximum(seg_len, EPS)[None, :]
        ok = (np.abs(denom) > 1e-15) & (s >= -tol) & (s <= 1 + tol) & (t > EPS)
        result[start : start + RAY_CHUNK] = np.where(ok, t, np.inf).min(axis=1)
    return result


def visibility_polygon(
    origin: tuple[float, float], prepared: Prepared, blocking: np.ndarray
) -> np.ndarray:
    """Eckpunkte des Sichtpolygons, nach Winkel sortiert, als (N, 2)."""
    ox, oy = origin
    a = prepared.a[blocking]
    b = prepared.b[blocking]
    targets = prepared.targets
    angles = np.arctan2(targets[:, 1] - oy, targets[:, 0] - ox)
    all_angles = np.concatenate([angles - SIDE_ANGLE, angles, angles + SIDE_ANGLE])
    all_angles = np.unique(all_angles)  # sortiert
    directions = np.stack([np.cos(all_angles), np.sin(all_angles)], axis=1)
    dist = ray_hits(origin, directions, a, b)
    # Der Kartenrand sperrt immer, jeder Strahl trifft also irgendwo
    dist = np.where(np.isfinite(dist), dist, 0.0)
    return np.stack([ox + directions[:, 0] * dist, oy + directions[:, 1] * dist], axis=1)
