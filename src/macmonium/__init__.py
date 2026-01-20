"""
MacMonium - Harmonium Simulator for MacBook

A harmonium-like instrument where:
- Pump the lid like bellows to push air through reeds
- Keyboard keys act as musical keys (3 octaves)
"""

__version__ = "0.1.0"

from macmonium.synthesis import SynthesisEngine
from macmonium.bellows import BellowsController
from macmonium.keyboard_controller import KeyboardController
from macmonium.app import MacMonium

__all__ = [
    "SynthesisEngine",
    "BellowsController",
    "KeyboardController",
    "MacMonium",
]
