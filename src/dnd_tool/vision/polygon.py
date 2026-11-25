"""Sichtpolygon pro Ursprung (F2, E-064, E-072, E-073). Nur ``core`` und numpy.

Strahlen auf jedes Strahlziel (Endpunkte, Verbindungsenden, Schnittpunkte), dazu je
zwei Nebenstrahlen um ``SIDE_ANGLE``. Jeder Strahl endet am ersten Treffer einer
sperrenden Strecke. "Im Zweifel blockieren": Berührt ein Strahl eine Strecke nur an
ihrem Endpunkt (Toleranz EPS), zählt das als Treffer.

Winkelfilter (27e, E-096): Je Gruppe nach Winkel sortierter Strahlen werden nur die
Strecken geprüft, die einen Strahl der Gruppe treffen können. Das Ergebnis ist bitgleich
mit der Prüfung gegen alle Strecken.
"""

from __future__ import annotations

import numpy as np

from dnd_tool.vision.segments import EPS, Prepared, _point_segment

# Nebenstrahlen (E-073): zwischen 1e-6 und 6e-4 rad
SIDE_ANGLE = 1e-5
# Strahlen je Block: begrenzt den Speicher (Strahlen mal Strecken)
RAY_CHUNK = 512
# Winkelfilter (27e, E-096): Strahlen je Gruppe, Polster und Schwellen
GROUP_SIZE = 128
ARC_PAD = 1e-6  # rad, weit über der Rundung von arctan2 und mod (etwa 1e-12)
NEAR_ORIGIN = 1e-3  # px: so nahe Strecken sind immer Kandidat
WIDE_ARC = np.pi - 1e-3  # rad: so weite Bögen sind immer Kandidat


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


def ray_angles(origin: tuple[float, float], targets: np.ndarray) -> np.ndarray:
    """Winkel aller Strahlen, aufsteigend: je Ziel der Strahl und zwei Nebenstrahlen.
    Mit den Nebenstrahlen reichen sie von −π − SIDE_ANGLE bis π + SIDE_ANGLE."""
    ox, oy = origin
    angles = np.arctan2(targets[:, 1] - oy, targets[:, 0] - ox)
    all_angles = np.concatenate([angles - SIDE_ANGLE, angles, angles + SIDE_ANGLE])
    return np.unique(all_angles)  # sortiert


def candidate_groups(
    origin: tuple[float, float],
    ray_angles: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    group_size: int = GROUP_SIZE,
) -> list[np.ndarray]:
    """Winkelfilter (27e, E-096): Indizes der Strecken je Gruppe von ``group_size``
    aufeinanderfolgenden Strahlen (``ray_angles`` aufsteigend sortiert).

    Konservativ: Jede Strecke, die ``ray_hits`` für einen Strahl der Gruppe treffen
    könnte, ist Kandidat. Es fallen nur Paare weg, die sich nicht treffen können.
    - Winkelbereich einer Strecke: kürzerer Bogen zwischen ihren Endpunkten vom Ursprung
      aus, je Seite mit Polster ARC_PAD + EPS / min(r_a, r_b). EPS / r deckt die
      Verlängerung um EPS an den Enden in ``ray_hits`` ab, ARC_PAD die Rundung
      (etwa 1e-12 rad).
    - Strahlwinkel reichen mit den Nebenstrahlen über ±π hinaus: Der Bereich wird in drei
      Kopien (−2π, 0, +2π) gegen die Spanne der Gruppe geprüft, Vergleiche geschlossen.
    - Immer Kandidat: Ursprung näher als NEAR_ORIGIN an der Strecke oder Bogen über
      WIDE_ARC (Ursprung auf oder fast auf der Strecke, kürzerer Bogen unsicher). Im
      Betrieb nicht erreichbar (Ursprung mindestens 1 px von Wand und Rand), Absicherung.
    """
    ox, oy = origin
    count = len(ray_angles)
    starts = np.arange(0, count, group_size)
    if len(a) == 0:
        return [np.zeros(0, dtype=np.intp) for _ in starts]
    rel_a = a - np.array([ox, oy])
    rel_b = b - np.array([ox, oy])
    r_a = np.hypot(rel_a[:, 0], rel_a[:, 1])
    r_b = np.hypot(rel_b[:, 0], rel_b[:, 1])
    ang_a = np.arctan2(rel_a[:, 1], rel_a[:, 0])
    ang_b = np.arctan2(rel_b[:, 1], rel_b[:, 0])
    span = np.mod(ang_b - ang_a, 2 * np.pi)  # Bogen von a nach b gegen den Uhrzeiger
    short_from_a = span <= np.pi
    low = np.where(short_from_a, ang_a, ang_b)
    width = np.where(short_from_a, span, 2 * np.pi - span)
    with np.errstate(divide="ignore"):
        pad = ARC_PAD + EPS / np.minimum(r_a, r_b)
    seg_low = low - pad
    seg_high = low + width + pad
    distance, _ = _point_segment(np.array([[ox, oy]]), a, b)
    always = (distance[0] < NEAR_ORIGIN) | (width > WIDE_ARC) | ~np.isfinite(pad)
    ends = np.minimum(starts + group_size, count) - 1
    group_low = ray_angles[starts][:, None]  # (G, 1)
    group_high = ray_angles[ends][:, None]
    hit = np.zeros((len(starts), len(a)), dtype=bool)
    for shift in (-2 * np.pi, 0.0, 2 * np.pi):
        hit |= (seg_low[None, :] + shift <= group_high) & (group_low <= seg_high[None, :] + shift)
    hit |= always[None, :]
    return [np.flatnonzero(row) for row in hit]


def visibility_polygon(
    origin: tuple[float, float],
    prepared: Prepared,
    blocking: np.ndarray,
    group_size: int | None = GROUP_SIZE,
) -> np.ndarray:
    """Eckpunkte des Sichtpolygons, nach Winkel sortiert, als (N, 2).

    ``group_size=None`` prüft jeden Strahl gegen jede Strecke (Referenz für Tests)."""
    ox, oy = origin
    a = prepared.a[blocking]
    b = prepared.b[blocking]
    all_angles = ray_angles(origin, prepared.targets)
    directions = np.stack([np.cos(all_angles), np.sin(all_angles)], axis=1)
    if group_size is None:
        dist = ray_hits(origin, directions, a, b)
    else:
        # Auswahl auf den schon gefilterten Strecken a, b (Türzustand, E-096)
        dist = np.full(len(directions), np.inf)
        groups = candidate_groups(origin, all_angles, a, b, group_size)
        for start, index in zip(range(0, len(directions), group_size), groups, strict=True):
            if len(index) == 0:
                continue  # keine Strecke möglich: bleibt inf (N1)
            part = slice(start, start + group_size)
            dist[part] = ray_hits(origin, directions[part], a[index], b[index])
    # Der Kartenrand sperrt immer, jeder Strahl trifft also irgendwo
    dist = np.where(np.isfinite(dist), dist, 0.0)
    return np.stack([ox + directions[:, 0] * dist, oy + directions[:, 1] * dist], axis=1)
