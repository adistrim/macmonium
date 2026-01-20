"""
MacMonium main application.

Integrates synthesis engine, bellows controller, and keyboard controller.
"""

import signal
import sys
import time

from macmonium.synthesis import SynthesisEngine
from macmonium.bellows import BellowsController
from macmonium.keyboard_controller import KeyboardController


class MacMonium:
    """Main application class for the harmonium simulator."""
    
    def __init__(self):
        self._running = False
        
        # Initialize components
        self.synth = SynthesisEngine()
        self.bellows = BellowsController(
            on_pressure_change=self._on_bellows_change
        )
        self.keyboard = KeyboardController(
            on_note_on=self._on_note_on,
            on_note_off=self._on_note_off,
            on_quit=self._on_quit
        )
        
    def start(self):
        """Start the harmonium simulator."""
        print("╔════════════════════════════════════════════════════╗")
        print("║           Macmonium                                ║")
        print("╠════════════════════════════════════════════════════╣")
        print("║                                                    ║")
        print("║     Keyboard (Musical Keys):                       ║")
        print("║     Q W E R T Y U I O P [ ] → Upper octave (C5-G6) ║")
        print("║     A S D F G H J K L ; '   → Middle octave (C4-F5)║")
        print("║     Z X C V B N M , . /     → Lower octave (C3-E4) ║")
        print("║                                                    ║")
        print("║     Bellows (Lid = Air Pump):                      ║")
        print("║     Move lid up & down continuously to pump air    ║")
        print("║     Stop pumping → air runs out → sound fades      ║")
        print("║     Faster pumping = louder sound                  ║")
        print("║                                                    ║")
        print("║  Press ESC or Ctrl+C to quit                       ║")
        print("╚════════════════════════════════════════════════════╝")
        print()
        
        self._running = True
        
        # Set up signal handler for Ctrl+C
        signal.signal(signal.SIGINT, self._signal_handler)
        
        # Start all components
        self.synth.start()
        self.bellows.start()
        self.keyboard.start()
        
        print("Start pumping the lid and press keys to play!")
        print()
        
        # Main loop
        try:
            while self._running:
                # Display current state
                air_bar = self._air_meter(self.bellows.pressure)
                active_notes = len(self.synth.voices)
                
                status = f"\r  Air: {air_bar} | Notes: {active_notes}  "
                sys.stdout.write(status)
                sys.stdout.flush()
                
                time.sleep(0.1)
        except KeyboardInterrupt:
            pass
        finally:
            self.stop()
            
    def stop(self):
        """Stop all components and clean up."""
        self._running = False
        print("\n\nStopping MacMonium...")
        
        self.keyboard.stop()
        self.bellows.stop()
        self.synth.stop()
        
        print("Goodbye!")
        
    def _on_note_on(self, key_id: str, frequency: float):
        """Handle note on event from keyboard."""
        self.synth.note_on(key_id, frequency)
        
    def _on_note_off(self, key_id: str):
        """Handle note off event from keyboard."""
        self.synth.note_off(key_id)
        
    def _on_bellows_change(self, pressure: float):
        """Handle bellows pressure change."""
        self.synth.set_bellows_pressure(pressure)
        
    def _on_quit(self):
        """Handle quit request from keyboard."""
        self._running = False
        
    def _signal_handler(self, signum, frame):
        """Handle Ctrl+C signal."""
        self._running = False
        
    def _air_meter(self, pressure: float) -> str:
        """Create a visual meter for air pressure."""
        bar_length = 20
        filled = int(pressure * bar_length)
        empty = bar_length - filled
        
        # Use different symbols based on pressure level
        if pressure > 0.7:
            symbol = "▓"  # High pressure
        elif pressure > 0.3:
            symbol = "▒"  # Medium pressure  
        else:
            symbol = "░"  # Low pressure
            
        return f"[{symbol * filled}{'·' * empty}] {pressure:.0%}"
