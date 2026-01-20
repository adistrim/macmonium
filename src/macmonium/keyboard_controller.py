"""
Keyboard controller for MacMonium harmonium simulator.

Maps laptop keyboard keys to musical notes in a harmonium-like layout.
"""

from pynput import keyboard
from typing import Callable


# Note frequencies (Hz) - Equal temperament, A4 = 440Hz
def note_frequency(semitones_from_a4: int) -> float:
    """Calculate frequency for a note given semitones from A4."""
    return 440.0 * (2 ** (semitones_from_a4 / 12.0))


# Key mappings: key -> semitones from A4
# Layout inspired by harmonium/accordion style
# Bottom row: Lower octave (C3 to E4)
# Middle row: Middle octave (C4 to F5) 
# Top row: Upper octave (C5 to G6)

KEY_MAP = {
    # Bottom row - Lower octave (C3 = -21 semitones from A4)
    'z': -21,  # C3
    'x': -19,  # D3
    'c': -17,  # E3
    'v': -16,  # F3
    'b': -14,  # G3
    'n': -12,  # A3
    'm': -10,  # B3
    ',': -9,   # C4
    '.': -7,   # D4
    '/': -5,   # E4
    
    # Middle row - Middle octave (C4 = -9 semitones from A4)
    'a': -9,   # C4
    's': -7,   # D4
    'd': -5,   # E4
    'f': -4,   # F4
    'g': -2,   # G4
    'h': 0,    # A4 (440Hz)
    'j': 2,    # B4
    'k': 3,    # C5
    'l': 5,    # D5
    ';': 7,    # E5
    "'": 8,    # F5
    
    # Top row - Upper octave (C5 = 3 semitones from A4)
    'q': 3,    # C5
    'w': 5,    # D5
    'e': 7,    # E5
    'r': 8,    # F5
    't': 10,   # G5
    'y': 12,   # A5
    'u': 14,   # B5
    'i': 15,   # C6
    'o': 17,   # D6
    'p': 19,   # E6
    '[': 20,   # F6
    ']': 22,   # G6
}


class KeyboardController:
    """
    Handles keyboard input and maps keys to notes.
    
    Supports polyphonic play (multiple keys pressed simultaneously).
    """
    
    def __init__(
        self, 
        on_note_on: Callable[[str, float], None] | None = None,
        on_note_off: Callable[[str], None] | None = None,
        on_quit: Callable[[], None] | None = None
    ):
        self._on_note_on = on_note_on
        self._on_note_off = on_note_off
        self._on_quit = on_quit
        self._listener: keyboard.Listener | None = None
        self._pressed_keys: set[str] = set()
        
    def start(self):
        """Start listening to keyboard events."""
        self._listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        )
        self._listener.start()
        
    def stop(self):
        """Stop listening to keyboard events."""
        if self._listener:
            self._listener.stop()
            self._listener = None
            
    def _on_press(self, key):
        """Handle key press event."""
        key_char = self._get_key_char(key)
        
        # Check for quit keys
        if key == keyboard.Key.esc:
            if self._on_quit:
                self._on_quit()
            return False  # Stop listener
            
        if key_char and key_char not in self._pressed_keys:
            self._pressed_keys.add(key_char)
            
            if key_char in KEY_MAP:
                semitones = KEY_MAP[key_char]
                frequency = note_frequency(semitones)
                if self._on_note_on:
                    self._on_note_on(key_char, frequency)
                    
    def _on_release(self, key):
        """Handle key release event."""
        key_char = self._get_key_char(key)
        
        if key_char and key_char in self._pressed_keys:
            self._pressed_keys.discard(key_char)
            
            if key_char in KEY_MAP:
                if self._on_note_off:
                    self._on_note_off(key_char)
                    
    def _get_key_char(self, key) -> str | None:
        """Extract character from key event."""
        try:
            if hasattr(key, 'char') and key.char:
                return key.char.lower()
        except AttributeError:
            pass
        return None
