"""GUI import and packaging smoke tests without requiring a display server."""

import builtins
import importlib


def test_gui_module_import_does_not_load_tkinter(monkeypatch) -> None:
    module = importlib.import_module("python_toolkit.gui.app")
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "tkinter" or name.startswith("tkinter."):
            raise AssertionError("Tkinter must only be imported when the GUI is launched.")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    reloaded = importlib.reload(module)
    assert callable(reloaded.main)
