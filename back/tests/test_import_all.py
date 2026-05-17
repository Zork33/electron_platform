from __future__ import annotations

import importlib
import pkgutil
from pathlib import Path

import pytest


SRC_ROOT = Path(__file__).resolve().parents[1] / "src"
ROOT = SRC_ROOT.parent

SKIP = {
    "app",
}


def _module_names():
    for module_info in pkgutil.walk_packages([str(SRC_ROOT)]):
        if module_info.ispkg:
            continue
        if module_info.name in SKIP:
            continue
        yield module_info.name


def test_import_sweep():
    failures = []
    for module_name in sorted(set(_module_names())):
        try:
            importlib.import_module(module_name)
        except Exception as exc:  # pragma: no cover - reported by assertion below
            failures.append(f"{module_name}: {type(exc).__name__}: {exc}")

    assert not failures, "\n".join(failures)
