import random
import struct
import wave

SAMPLE_RATE = 22050
DURATION = 8.0
VOLUME = 0.18
OUTPUT = "resources/audio/sfx/ambient/wind.wav"


def generate_wind(path=OUTPUT, duration=DURATION):
    total = int(SAMPLE_RATE * duration)
    fade = int(SAMPLE_RATE * 0.35)
    frames = bytearray()
    for index in range(total):
        value = random.uniform(-1.0, 1.0)
        envelope = min(1.0, index / max(1, fade), (total - index) / max(1, fade))
        sample = int(value * VOLUME * envelope * 32767)
        frames.extend(struct.pack("<h", sample))
    with wave.open(path, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(SAMPLE_RATE)
        output.writeframes(frames)


if __name__ == "__main__":
    generate_wind()
