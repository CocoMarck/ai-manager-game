import math
import os
import random
import struct
import wave

SAMPLE_RATE = 44100


def clamp(value):
    return max(-1.0, min(1.0, value))


def write_wav(path, samples):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for sample in samples:
            value = int(clamp(sample) * 32767)
            frames.extend(struct.pack("<h", value))
        wf.writeframes(frames)


def tone(freq, duration, volume=0.5, wave_type="square", slide=0.0):
    total = int(SAMPLE_RATE * duration)
    result = []
    for i in range(total):
        t = i / SAMPLE_RATE
        f = freq + slide * t
        phase = 2 * math.pi * f * t
        if wave_type == "square":
            value = volume if math.sin(phase) >= 0 else -volume
        elif wave_type == "saw":
            value = volume * (2 * ((f * t) % 1.0) - 1)
        elif wave_type == "noise":
            value = random.uniform(-volume, volume)
        else:
            value = volume * math.sin(phase)
        env = 1.0
        attack = int(SAMPLE_RATE * 0.01)
        release = int(SAMPLE_RATE * 0.04)
        if i < attack:
            env = i / max(1, attack)
        elif i > total - release:
            env = max(0.0, (total - i) / max(1, release))
        result.append(value * env)
    return result


def merge(parts):
    length = max((len(p) for p in parts), default=0)
    mixed = [0.0] * length
    for part in parts:
        for i, value in enumerate(part):
            mixed[i] += value
    return mixed


def concat(parts):
    result = []
    for part in parts:
        result.extend(part)
    return result


def silence(duration):
    return [0.0] * int(SAMPLE_RATE * duration)


def make_jump():
    return concat([
        tone(220, 0.06, 0.35, "square", slide=900),
        tone(520, 0.1, 0.3, "square", slide=500),
        tone(900, 0.08, 0.2, "sine", slide=-100),
    ])


def make_hit():
    return concat([
        tone(120, 0.04, 0.45, "noise"),
        tone(260, 0.05, 0.35, "square", slide=-300),
        tone(90, 0.06, 0.25, "saw", slide=-100),
    ])


def make_hurt():
    return concat([
        tone(220, 0.05, 0.35, "square", slide=-400),
        tone(140, 0.08, 0.35, "square", slide=-200),
        tone(90, 0.1, 0.25, "saw", slide=-80),
    ])


def make_death():
    return concat([
        tone(260, 0.08, 0.35, "square", slide=-300),
        tone(180, 0.1, 0.35, "square", slide=-200),
        tone(120, 0.14, 0.3, "saw", slide=-120),
        tone(70, 0.2, 0.25, "saw", slide=-40),
    ])


def make_pickup():
    return concat([
        tone(523, 0.05, 0.25, "sine"),
        tone(784, 0.05, 0.25, "sine"),
        tone(1046, 0.09, 0.28, "sine"),
    ])


def make_victory():
    return concat([
        tone(523, 0.08, 0.25, "square"),
        tone(659, 0.08, 0.25, "square"),
        tone(784, 0.1, 0.28, "square"),
        tone(1046, 0.18, 0.3, "square"),
    ])


def make_step(freq=90, duration=0.045, volume=0.2):
    return concat([
        tone(freq, duration * 0.35, volume, "noise"),
        tone(freq * 0.7, duration * 0.65, volume * 0.6, "saw", slide=-30),
    ])


def main():
    base = os.path.join("resources", "audio", "sfx")
    sounds = {
        "jump.wav": make_jump(),
        "hit.wav": make_hit(),
        "hurt.wav": make_hurt(),
        "death.wav": make_death(),
        "pickup.wav": make_pickup(),
        "victory.wav": make_victory(),
        "step_1.wav": make_step(85, 0.04, 0.18),
        "step_2.wav": make_step(105, 0.045, 0.16),
        "step_3.wav": make_step(95, 0.035, 0.2),
    }
    for name, samples in sounds.items():
        path = os.path.join(base, name)
        if os.path.exists(path):
            print(f"existe: {path}")
            continue
        write_wav(path, samples)
        print(f"creado: {path}")


if __name__ == "__main__":
    main()
