import importlib

import pytest

MODULES = [
    "dnd_tool",
    "dnd_tool.core",
    "dnd_tool.vision",
    "dnd_tool.storage",
    "dnd_tool.ui_dm",
    "dnd_tool.ui_player",
    "dnd_tool.ui_common",
]


@pytest.mark.parametrize("name", MODULES)
def test_import(name: str) -> None:
    assert importlib.import_module(name) is not None
