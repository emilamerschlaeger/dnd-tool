"""Leistung mit Lichtbereichen (Einheit 36a, M2 der Prüfung des Plans 36): Ablegen bis
Spielerbild und Türklick, Aufbau wie die Abnahmemessung mit 10 Lichtern (33b, M4)."""

import dataclasses
import os
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402
import pytest  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from tests.test_player_sight import LIMIT_DROP_MS  # noqa: E402
from tests.test_vision import town  # noqa: E402

from dnd_tool.app import App  # noqa: E402
from dnd_tool.core.grid import Grid  # noqa: E402
from dnd_tool.core.scene import Token  # noqa: E402
from dnd_tool.core.walls import DOOR  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.mark.parametrize(
    ("case", "ambient", "lights"),
    [
        ("Bereiche ohne Quellen", "hell", False),
        ("Bereiche mit 10 Lichtern, hell", "hell", True),
        ("Bereiche mit 10 Lichtern, dunkel", "dunkel", True),
    ],
)
def test_drop_and_door_with_areas(qapp, tmp_path, case, ambient, lights):
    width, height = 4800, 4000
    image = QImage(width, height, QImage.Format.Format_RGB32)
    image.fill(QColor("gray"))
    path = tmp_path / "gross.png"
    image.save(str(path))
    a = App(path, base_dir=tmp_path)
    try:
        a.player_window.resize(1280, 800)
        a.player_window.show()
        scene = a.scene
        scene.set_grid(Grid(0, 0, 100))
        walls = town(1000, width, height, seed=7)
        walls[0] = dataclasses.replace(walls[0], kind=DOOR, open=False)
        scene.set_walls(walls)
        spots = [(1450, 1250), (3350, 1250), (1450, 2850), (3350, 2850)]
        for i, (x, y) in enumerate(spots):
            scene.add_token(Token(f"p{i}", x, y, "#d03030", True, gives_vision=True))
            scene.set_token_sight(f"p{i}", 30, 0)
        rng = np.random.default_rng(3)
        # Bereiche: viele Räume der Stadt dunkel, einige dämmrig, einer hell
        levels = ["dunkel", "dämmrig", "dunkel", "hell"]
        for k in range(40):
            region = scene.area_region(float(rng.uniform(50, 4750)), float(rng.uniform(50, 3950)))
            scene.apply_light_area(region, levels[k % 4])
        if lights:
            for _ in range(6):
                scene.add_light(
                    "torch", float(rng.uniform(300, 4500)), float(rng.uniform(300, 3700))
                )
            for i, (x, y) in enumerate(spots):
                scene.add_token(Token(f"m{i}", x + 300, y, "#202020", True))
                scene.carry_light(f"m{i}", "lantern_hooded")
        scene.set_ambient_light(ambient)
        scene.release_to_players()
        scene.set_auto_vision(True)
        QApplication.processEvents()
        renderer = a.player_renderer

        def timed(action, runs=8):
            times = []
            for run in range(runs):
                renderer.finish_fades()
                start = time.perf_counter()
                action(run)
                a.player_window.viewport().repaint()
                QApplication.processEvents()
                if run >= 2:
                    times.append((time.perf_counter() - start) * 1000)
            return float(np.median(times))

        targets = [(3250, 2850), (3350, 2750), (3150, 2950), (3350, 2850)]

        def drop(run):
            scene.begin_move(["p3"])
            scene.move_token("p3", *targets[run % 4])
            scene.end_move()

        drop_ms = timed(drop)
        door_ms = timed(lambda run: scene.toggle_door(walls[0].id))
        print(f"{case}: Ablegen {drop_ms:.0f} ms, Türklick {door_ms:.0f} ms")
        assert drop_ms < LIMIT_DROP_MS
        assert door_ms < LIMIT_DROP_MS
    finally:
        a.player_window.close()
        a.dm_window.hide()
