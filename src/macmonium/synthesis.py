"""
Audio synthesis engine for MacMonium harmonium simulator.

Generates harmonium-like sounds using additive synthesis with
reed overtones and ADSR envelopes.
"""

import numpy as np
import sounddevice as sd
import threading
from dataclasses import dataclass
from typing import Dict


SAMPLE_RATE = 44100
BUFFER_SIZE = 512

# Harmonium reed harmonics (relative amplitudes)
# Free reeds produce strong odd harmonics with decreasing amplitude
HARMONIC_AMPLITUDES = [1.0, 0.5, 0.35, 0.25, 0.15, 0.1]


@dataclass
class ADSREnvelope:
    """Attack-Decay-Sustain-Release envelope generator."""
    attack: float = 0.02   # 20ms
    decay: float = 0.05    # 50ms  
    sustain: float = 0.8   # 80% level
    release: float = 0.1   # 100ms
    
    def get_amplitude(self, time_since_on: float, time_since_off: float | None) -> float:
        """Calculate envelope amplitude at given time."""
        if time_since_off is not None:
            # In release phase
            release_progress = time_since_off / self.release
            if release_progress >= 1.0:
                return 0.0
            # Calculate level at note-off, then decay from there
            level_at_off = self._get_level(time_since_on - time_since_off)
            return level_at_off * (1.0 - release_progress)
        
        return self._get_level(time_since_on)
    
    def _get_level(self, t: float) -> float:
        """Get envelope level during attack/decay/sustain."""
        if t < self.attack:
            # Attack phase
            return t / self.attack
        elif t < self.attack + self.decay:
            # Decay phase
            decay_progress = (t - self.attack) / self.decay
            return 1.0 - (1.0 - self.sustain) * decay_progress
        else:
            # Sustain phase
            return self.sustain


@dataclass 
class Voice:
    """A single synthesizer voice for one note."""
    frequency: float
    start_time: float
    release_time: float | None = None
    phase: float = 0.0
    
    def is_finished(self, current_time: float, envelope: ADSREnvelope) -> bool:
        """Check if voice has completed its release phase."""
        if self.release_time is None:
            return False
        return (current_time - self.release_time) >= envelope.release


class SynthesisEngine:
    """Real-time polyphonic synthesizer for harmonium sounds."""
    
    def __init__(self):
        self.voices: Dict[str, Voice] = {}  # key_id -> Voice
        self.envelope = ADSREnvelope()
        self.master_volume = 0.5
        self.bellows_pressure = 1.0  # Controlled by lid angle
        self._lock = threading.Lock()
        self._time = 0.0
        self._stream: sd.OutputStream | None = None
        
    def start(self):
        """Start the audio stream."""
        self._stream = sd.OutputStream(
            samplerate=SAMPLE_RATE,
            blocksize=BUFFER_SIZE,
            channels=1,
            dtype='float32',
            callback=self._audio_callback
        )
        self._stream.start()
        
    def stop(self):
        """Stop the audio stream."""
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None
            
    def note_on(self, key_id: str, frequency: float):
        """Start playing a note."""
        with self._lock:
            # If key already playing, restart it
            self.voices[key_id] = Voice(
                frequency=frequency,
                start_time=self._time
            )
            
    def note_off(self, key_id: str):
        """Release a note."""
        with self._lock:
            if key_id in self.voices:
                self.voices[key_id].release_time = self._time
                
    def set_bellows_pressure(self, pressure: float):
        """Set bellows pressure (0.0 to 1.0)."""
        self.bellows_pressure = max(0.0, min(1.0, pressure))
        
    def _audio_callback(self, outdata: np.ndarray, frames: int, 
                        time_info, status):
        """Audio callback - generates samples for the buffer."""
        samples = np.zeros(frames, dtype=np.float32)
        
        with self._lock:
            # Generate samples for each active voice
            voices_to_remove = []
            
            for key_id, voice in self.voices.items():
                if voice.is_finished(self._time, self.envelope):
                    voices_to_remove.append(key_id)
                    continue
                    
                # Generate waveform with harmonics
                voice_samples = self._generate_voice_samples(voice, frames)
                samples += voice_samples
                
            # Remove finished voices
            for key_id in voices_to_remove:
                del self.voices[key_id]
                
        # Apply master volume and bellows pressure
        samples *= self.master_volume * self.bellows_pressure
        
        # Soft clip to prevent harsh distortion
        samples = np.tanh(samples)
        
        # Update time
        self._time += frames / SAMPLE_RATE
        
        # Output
        outdata[:, 0] = samples
        
    def _generate_voice_samples(self, voice: Voice, frames: int) -> np.ndarray:
        """Generate samples for a single voice with harmonics."""
        samples = np.zeros(frames, dtype=np.float32)
        t = np.arange(frames) / SAMPLE_RATE
        
        # Generate each harmonic
        for i, amplitude in enumerate(HARMONIC_AMPLITUDES):
            harmonic_num = i + 1
            freq = voice.frequency * harmonic_num
            
            # Calculate phase-continuous waveform
            phase_increment = 2 * np.pi * freq / SAMPLE_RATE
            phases = voice.phase * harmonic_num + np.cumsum(
                np.full(frames, phase_increment)
            )
            samples += amplitude * np.sin(phases)
            
        # Update voice phase for continuity
        voice.phase += 2 * np.pi * voice.frequency * frames / SAMPLE_RATE
        voice.phase %= 2 * np.pi
        
        # Apply envelope
        for i in range(frames):
            sample_time = self._time + i / SAMPLE_RATE
            time_since_on = sample_time - voice.start_time
            time_since_off = None
            if voice.release_time is not None:
                time_since_off = sample_time - voice.release_time
            
            env_amp = self.envelope.get_amplitude(time_since_on, time_since_off)
            samples[i] *= env_amp
            
        # Normalize by number of harmonics
        samples /= sum(HARMONIC_AMPLITUDES)
        
        return samples
