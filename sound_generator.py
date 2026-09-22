# sound_generator.py
# Offline audio synthesizer for built-in chimes and bell sounds.
# Uses pure Python standard library (wave, struct, math) to generate crisp PCM WAV files.

import wave
import struct
import math
import os

SOUNDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
os.makedirs(SOUNDS_DIR, exist_ok=True)

SAMPLE_RATE = 44100
CHANNELS = 1
SAMPLE_WIDTH = 2  # 16-bit


def write_wav(filename, samples):
    """Write float samples (-1.0 to 1.0) to a 16-bit WAV file."""
    path = os.path.join(SOUNDS_DIR, filename)
    with wave.open(path, 'w') as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(SAMPLE_WIDTH)
        wf.setframerate(SAMPLE_RATE)
        data = bytearray()
        for s in samples:
            clamped = max(-1.0, min(1.0, s))
            data.extend(struct.pack('<h', int(clamped * 32767)))
        wf.writeframes(data)


def silence(duration):
    """Generate silence for a given duration in seconds."""
    return [0.0] * int(SAMPLE_RATE * duration)


def bell_strike(duration, fundamental=850.0, volume=0.85, decay=2.8):
    """
    Generate an acoustic brass bell chime with physical overtones and natural exponential decay.
    Overtones match physical vibrating bells (hum, prime, tierce, quint, nominal).
    """
    n = int(SAMPLE_RATE * duration)
    samples = []
    # Bell partial frequency ratios and relative amplitudes
    overtones = [
        (0.500, 0.20, decay * 0.7),   # Hum tone (longer sustain)
        (1.000, 0.50, decay * 1.0),   # Strike note / Prime
        (1.200, 0.35, decay * 1.3),   # Minor third (Tierce)
        (1.500, 0.25, decay * 1.6),   # Fifth (Quint)
        (2.000, 0.20, decay * 2.2),   # Octave (Nominal)
        (2.760, 0.10, decay * 3.0),   # Super-octave
        (3.500, 0.05, decay * 4.0),   # High shimmer
    ]
    for i in range(n):
        t = i / SAMPLE_RATE
        # Crisp attack transient in first 4ms
        attack = min(1.0, t / 0.004)
        s = 0.0
        for ratio, amp, d in overtones:
            env = math.exp(-d * t)
            s += amp * env * math.sin(2.0 * math.pi * fundamental * ratio * t)
        samples.append(volume * attack * s)
    return samples


def announcement_chime_dingdong():
    """Classic 2-tone melodic Ding-Dong chime for public address announcements."""
    # Note 1: High tone (G5 = 784 Hz)
    tone1 = bell_strike(duration=0.9, fundamental=783.99, volume=0.75, decay=3.2)
    # Short gap
    gap = silence(0.08)
    # Note 2: Low tone (E5 = 659.25 Hz)
    tone2 = bell_strike(duration=1.6, fundamental=659.25, volume=0.85, decay=2.2)
    return tone1 + gap + tone2


def announcement_chime_triad():
    """3-tone rising announcement chime (C5 -> E5 -> G5)."""
    t1 = bell_strike(0.5, 523.25, volume=0.7, decay=4.0)
    g1 = silence(0.05)
    t2 = bell_strike(0.5, 659.25, volume=0.75, decay=4.0)
    g2 = silence(0.05)
    t3 = bell_strike(1.8, 783.99, volume=0.85, decay=2.0)
    return t1 + g1 + t2 + g2 + t3


def emergency_alarm_siren(duration=7.0):
    """Loud, unmistakable rapid rising-falling emergency evacuation alarm."""
    n = int(SAMPLE_RATE * duration)
    samples = []
    # 2 cycles per second (wailing siren)
    cycle_period = 0.5
    f_low = 500.0
    f_high = 1100.0
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        pos = (t % cycle_period) / cycle_period
        # Triangular frequency sweep
        if pos < 0.5:
            current_freq = f_low + (f_high - f_low) * (pos * 2.0)
        else:
            current_freq = f_high - (f_high - f_low) * ((pos - 0.5) * 2.0)
        # Advance phase
        phase += 2.0 * math.pi * current_freq / SAMPLE_RATE
        # Add harmonic richness (square-ish clipping for piercing industrial alarm sound)
        val = math.sin(phase) + 0.3 * math.sin(3.0 * phase)
        samples.append(0.85 * max(-1.0, min(1.0, val)))
    return samples


def generate_all_default_sounds():
    """Generate all standard built-in bell and chime sounds."""
    print("Generating default built-in sound assets...")

    # 1. Chimes for announcements
    write_wav("chime_dingdong.wav", announcement_chime_dingdong())
    write_wav("chime_triad.wav", announcement_chime_triad())

    # 2. Traditional school bell strikes
    write_wav("bell_single.wav", bell_strike(3.0, fundamental=880.0, volume=0.9, decay=2.5))

    double_bell = bell_strike(1.5, 880.0, volume=0.9, decay=3.0) + silence(0.3) + bell_strike(2.5, 880.0, volume=0.9, decay=2.5)
    write_wav("bell_double.wav", double_bell)

    triple_bell = (bell_strike(1.2, 880.0, volume=0.9, decay=3.5) + silence(0.25) +
                   bell_strike(1.2, 880.0, volume=0.9, decay=3.5) + silence(0.25) +
                   bell_strike(2.5, 880.0, volume=0.9, decay=2.5))
    write_wav("bell_triple.wav", triple_bell)

    # 3. Interval / recess long resonant gong
    interval_chime = bell_strike(4.5, fundamental=587.33, volume=0.9, decay=1.4)
    write_wav("bell_interval.wav", interval_chime)

    # 4. Warning bell (double ping)
    warning_bell = bell_strike(0.6, 1174.66, volume=0.8, decay=5.0) + silence(0.15) + bell_strike(1.2, 1174.66, volume=0.8, decay=4.0)
    write_wav("bell_warning.wav", warning_bell)

    # 5. Emergency siren
    write_wav("alarm_emergency.wav", emergency_alarm_siren(8.0))

    # Clean up obsolete fake tone files if present
    obsolete = [
        "sinhala_assembly.wav", "sinhala_period.wav", "sinhala_interval.wav",
        "sinhala_interval_end.wav", "sinhala_dismissal.wav",
        "english_assembly.wav", "english_period.wav", "english_interval.wav",
        "english_interval_end.wav", "english_dismissal.wav"
    ]
    for obs in obsolete:
        p = os.path.join(SOUNDS_DIR, obs)
        if os.path.isfile(p):
            try:
                os.remove(p)
            except Exception:
                pass

    print("Default sound library ready in:", SOUNDS_DIR)


if __name__ == "__main__":
    generate_all_default_sounds()
