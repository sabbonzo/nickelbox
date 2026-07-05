#!/usr/bin/env python3
"""One-off helper: generates synthetic (royalty-free, procedurally generated) demo
audio tones and placeholder cover art for sample_data/, so the repo works out of
the box without shipping anyone's real music. Run once from the repo root.
"""
import wave
import struct
import math
from pathlib import Path

HERE = Path(__file__).parent.parent
AUDIO_DIR = HERE / "sample_data" / "audio"
COVERS_DIR = HERE / "sample_data" / "covers"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
COVERS_DIR.mkdir(parents=True, exist_ok=True)

SAMPLE_RATE = 22050


def make_tone_wav(path, freq_hz, duration_s, wave_shape="sine"):
    n_samples = int(SAMPLE_RATE * duration_s)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for i in range(n_samples):
            t = i / SAMPLE_RATE
            envelope = min(1.0, t * 8, (duration_s - t) * 8)  # quick fade in/out, avoid clicks
            if wave_shape == "sine":
                val = math.sin(2 * math.pi * freq_hz * t)
            else:  # simple triangle for variety
                period = 1 / freq_hz
                phase = (t % period) / period
                val = 4 * abs(phase - 0.5) - 1
            sample = int(max(-1.0, min(1.0, val * envelope * 0.3)) * 32767)
            frames += struct.pack("<h", sample)
        wf.writeframes(bytes(frames))


def make_cover(path, label, bg_hex, fg_hex):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("Pillow not installed, skipping cover generation:", path)
        return
    size = 1200
    img = Image.new("RGB", (size, size), bg_hex)
    draw = ImageDraw.Draw(img)
    draw.rectangle([30, 30, size - 30, size - 30], outline=fg_hex, width=6)
    try:
        font_big = ImageFont.truetype("arialbd.ttf", 110)
        font_small = ImageFont.truetype("arial.ttf", 46)
    except Exception:
        font_big = ImageFont.load_default()
        font_small = font_big
    draw.text((size / 2, size / 2 - 60), "NICKELBOX", fill=fg_hex, font=font_big, anchor="mm")
    draw.text((size / 2, size / 2 + 60), label, fill=fg_hex, font=font_small, anchor="mm")
    img.save(path, quality=90)


DEMO_TRACKS = [
    ("demo-track-1.wav", 440, 12, "sine"),
    ("demo-track-2.wav", 523, 14, "sine"),
    ("demo-track-3.wav", 349, 10, "triangle"),
    ("demo-track-4.wav", 392, 16, "sine"),
]

for fname, freq, dur, shape in DEMO_TRACKS:
    make_tone_wav(AUDIO_DIR / fname, freq, dur, shape)
    print("wrote", AUDIO_DIR / fname)

make_cover(COVERS_DIR / "demo-album-one.jpg", "Demo Album One", "#151016", "#d4a94c")
make_cover(COVERS_DIR / "demo-album-two.jpg", "Demo Album Two", "#1a1420", "#e85d75")
print("wrote covers")
