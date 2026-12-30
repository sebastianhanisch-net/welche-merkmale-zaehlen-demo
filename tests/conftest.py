"""Gemeinsame Fixtures: das Handbeispiel mit vier Lieferungen (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def mini():
    """Vier Lieferungen (Unterlagen, Reklamationen): E_B, E_A, F_A, F_B. A senkt die Unterlagen um bis zu 2 (0,5 je Punkt), B nichts; die Reklamationen niemand.

    Rückgabe (x, fehlerhaft, Spielräume je Person)."""
    x = [[4.0, 1.0], [3.0, 2.0], [4.0, 2.0], [6.0, 1.0]]
    fehlerhaft = [False, False, True, True]
    spielraeume = [[0.0, 0.0], [2.0, 0.0], [2.0, 0.0], [0.0, 0.0]]
    return x, fehlerhaft, spielraeume
