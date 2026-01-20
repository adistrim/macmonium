"""
Bellows controller for MacMonium harmonium simulator.

Simulates real harmonium bellows physics:
- Pumping (moving lid) pushes air into a reservoir
- Air reservoir supplies steady pressure to reeds
- Pressure gradually drops when not pumping
- Both push and pull strokes pump air (like real harmonium)
"""

import threading
import time
from pybooklid import read_lid_angle


class BellowsController:
    """
    Simulates harmonium bellows with air reservoir.
    
    Real harmonium physics:
    - Bellows pump air into a reservoir (pressure chamber)
    - Reservoir provides steady air pressure to reeds
    - Springs/weights maintain some pressure between pumps
    - Need continuous pumping for sustained notes
    """
    
    POLL_INTERVAL = 1.0 / 60.0  # 60Hz polling
    
    # Bellows tuning parameters (adjusted for realistic feel)
    PUMP_EFFICIENCY = 0.08      # How much each degree of movement adds pressure
    RESERVOIR_LEAK = 0.985      # Air slowly escapes (per frame, ~0.9/sec at 60Hz)
    MAX_PRESSURE = 1.0          # Maximum reservoir pressure
    MIN_PUMP_VELOCITY = 0.3     # Minimum movement to count as pumping
    PUMP_SMOOTHING = 0.7        # Smooth out sudden pressure changes
    
    def __init__(self, on_pressure_change=None):
        self._on_pressure_change = on_pressure_change
        self._reservoir_pressure = 0.0  # Air in the reservoir
        self._output_pressure = 0.0     # Smoothed output pressure
        self._last_angle: float | None = None
        self._running = False
        self._thread: threading.Thread | None = None
        
    @property
    def pressure(self) -> float:
        """Current output pressure to reeds (0.0 to 1.0)."""
        return self._output_pressure
    
    @property
    def reservoir(self) -> float:
        """Current reservoir pressure (0.0 to 1.0)."""
        return self._reservoir_pressure
        
    def start(self):
        """Start polling lid angle in background thread."""
        self._running = True
        self._thread = threading.Thread(target=self._poll_loop, daemon=True)
        self._thread.start()
        
    def stop(self):
        """Stop polling."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.0)
            self._thread = None
            
    def _poll_loop(self):
        """Background thread - simulates bellows pumping and reservoir."""
        while self._running:
            try:
                angle = read_lid_angle()
                if angle is not None:
                    self._pump(angle)
            except Exception:
                pass
            
            # Reservoir always leaks (air escapes)
            self._reservoir_pressure *= self.RESERVOIR_LEAK
            if self._reservoir_pressure < 0.01:
                self._reservoir_pressure = 0.0
                
            # Smooth output pressure (prevents harsh jumps)
            self._output_pressure = (
                self.PUMP_SMOOTHING * self._output_pressure +
                (1 - self.PUMP_SMOOTHING) * self._reservoir_pressure
            )
            
            if self._on_pressure_change:
                self._on_pressure_change(self._output_pressure)
            
            time.sleep(self.POLL_INTERVAL)
            
    def _pump(self, angle: float):
        """Process lid movement as bellows pump stroke."""
        if self._last_angle is None:
            self._last_angle = angle
            return
            
        # Calculate movement (both directions pump air)
        movement = abs(angle - self._last_angle)
        self._last_angle = angle
        
        if movement > self.MIN_PUMP_VELOCITY:
            # Pumping action - add air to reservoir
            air_pumped = movement * self.PUMP_EFFICIENCY
            self._reservoir_pressure = min(
                self.MAX_PRESSURE,
                self._reservoir_pressure + air_pumped
            )
