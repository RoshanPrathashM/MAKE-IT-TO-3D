"""Compose a soft, gentle, warm ambient cinematic soundtrack (120s stereo WAV)
for the CIT Chennai 3D Campus Drone Tour.

Original harmonic composition (Fmaj9 -> Dm9 -> Bbmaj7 -> Cadd9) with:
- Warm felt-piano arpeggios & sparse melody
- Silky low-pass stereo ambient pads
- Subtle distant bell harmonics on chapter transitions
- Lush stereo hall reverb via FFT convolution
- Smooth fade-in, gentle mid-film swell, silky fade-out (strictly soft & non-heavy)
"""
from __future__ import annotations

import os
import wave
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

OUT_WAV = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity\06_blender_3d\v6_clean_build\renders\cit_cinematic_gentle_music.wav"
SR = 44100
DURATION = 122.0  # matches ~120s video with gentle tail fade


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def lowpass(sig: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    sos = butter(order, cutoff / (SR * 0.5), btype="low", output="sos")
    return sosfilt(sos, sig)


def add_stereo(mix: np.ndarray, start_s: float, mono: np.ndarray, pan: float = 0.0, gain: float = 1.0) -> None:
    """Pan in [-1, 1] using equal-power law."""
    i0 = int(start_s * SR)
    if i0 >= mix.shape[0] or i0 + mono.shape[0] <= 0:
        return
    s0 = max(0, -i0)
    d0 = max(0, i0)
    n = min(mono.shape[0] - s0, mix.shape[0] - d0)
    if n <= 0:
        return
    ang = (pan + 1.0) * (np.pi * 0.25)
    gl = np.cos(ang) * gain
    gr = np.sin(ang) * gain
    seg = mono[s0 : s0 + n]
    mix[d0 : d0 + n, 0] += seg * gl
    mix[d0 : d0 + n, 1] += seg * gr


def felt_piano_note(midi: float, dur: float = 3.8, vel: float = 0.7) -> np.ndarray:
    """Soft felt-piano / warm electric-key tone: muted upper harmonics + delicate attack."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    # Warm harmonic series (soft higher partials -> gentle & rounded)
    sig = (
        1.00 * np.sin(2 * np.pi * f * t)
        + 0.30 * np.sin(2 * np.pi * 2.0 * f * t) * np.exp(-t * 1.4)
        + 0.09 * np.sin(2 * np.pi * 3.0 * f * t) * np.exp(-t * 2.6)
        + 0.03 * np.sin(2 * np.pi * 4.0 * f * t) * np.exp(-t * 4.2)
    )
    # Very gentle hammer attack (22ms) + long singing decay
    attack = 1.0 - np.exp(-t / 0.022)
    decay = np.exp(-t / (1.35 + (72.0 - midi) * 0.035))
    # Smooth tail fade over last 150ms
    tail = np.clip((dur - t) / 0.15, 0.0, 1.0)
    env = attack * decay * tail * vel
    return lowpass(sig * env, cutoff=min(2400.0, f * 5.2), order=2).astype(np.float32)


def warm_pad_chord(midis: list[float], dur: float = 8.5, gain: float = 0.16) -> tuple[np.ndarray, np.ndarray]:
    """Lush, ultra-soft slow-evolving stereo ambient pad."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    att = np.clip(t / 2.2, 0.0, 1.0)
    rel = np.clip((dur - t) / 2.6, 0.0, 1.0)
    # Smooth raised-cosine envelope
    env = (0.5 - 0.5 * np.cos(np.pi * att)) * (0.5 - 0.5 * np.cos(np.pi * rel))
    # Subtle slow breath vibrato/tremolo
    breath = 0.90 + 0.10 * np.sin(2 * np.pi * 0.11 * t)
    L = np.zeros(n, dtype=np.float32)
    R = np.zeros(n, dtype=np.float32)
    for idx, m in enumerate(midis):
        f = midi_to_hz(m)
        det = 0.0028 * (1 if idx % 2 == 0 else -1)
        ph = idx * 1.13
        w_l = np.sin(2 * np.pi * f * (1.0 - det) * t + ph) + 0.22 * np.sin(2 * np.pi * 2 * f * (1.0 - det) * t)
        w_r = np.sin(2 * np.pi * f * (1.0 + det) * t + ph + 0.7) + 0.22 * np.sin(2 * np.pi * 2 * f * (1.0 + det) * t)
        L += w_l
        R += w_r
    norm = gain / max(1.0, len(midis) * 0.65)
    L = lowpass(L * env * breath * norm, cutoff=920.0, order=3).astype(np.float32)
    R = lowpass(R * env * breath * norm, cutoff=920.0, order=3).astype(np.float32)
    return L, R


def soft_chime(midi: float, dur: float = 4.6, vel: float = 0.16) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    sig = np.sin(2 * np.pi * f * t) + 0.18 * np.sin(2 * np.pi * f * 2.002 * t) * np.exp(-t * 2.1)
    env = (1.0 - np.exp(-t / 0.018)) * np.exp(-t / 1.8) * np.clip((dur - t) / 0.2, 0.0, 1.0)
    return lowpass(sig * env * vel, cutoff=3200.0, order=2).astype(np.float32)


def make_hall_ir(dur: float = 3.2, seed: int = 7) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = (1.0 - np.exp(-t / 0.045)) * np.exp(-t / 1.05)
    ir_l = lowpass(rng.standard_normal(n).astype(np.float32) * env, cutoff=2800.0, order=2)
    ir_r = lowpass(rng.standard_normal(n).astype(np.float32) * env, cutoff=2800.0, order=2)
    # Normalize IR energy gently
    scale = 0.11 / max(np.sqrt(np.mean(ir_l * ir_l)), 1e-6)
    return (ir_l * scale * 0.032).astype(np.float32), (ir_r * scale * 0.032).astype(np.float32)


def compose() -> str:
    n_total = int(DURATION * SR)
    dry = np.zeros((n_total, 2), dtype=np.float32)

    # 8-second serene harmonic chords (warm F major / C major pastoral palette)
    # [bass, inner voices..., upper color]
    chords = [
        # Cycle 1 — Opening Dawn (0..32s)
        ([41, 53, 57, 60, 64], [69, 72, 67, 64]),   # Fmaj9
        ([38, 50, 57, 60, 64], [69, 65, 64, 62]),   # Dm9
        ([46, 58, 62, 65, 69], [70, 69, 65, 62]),   # Bbmaj7
        ([48, 55, 60, 64, 67], [72, 67, 64, 62]),   # C6/9
        # Cycle 2 — Mid-Campus Reveal (32..64s)
        ([45, 52, 57, 60, 64], [67, 72, 69, 64]),   # Am7
        ([46, 53, 58, 62, 65], [69, 70, 65, 60]),   # Bbmaj7
        ([41, 48, 53, 57, 64], [69, 72, 74, 69]),   # Fmaj9
        ([48, 55, 60, 62, 67], [72, 74, 72, 67]),   # Cadd9
        # Cycle 3 — Grounds, Hostels & Calm Interlude (64..96s)
        ([38, 45, 53, 57, 64], [69, 67, 65, 62]),   # Dm9
        ([43, 50, 55, 58, 62], [67, 69, 65, 62]),   # Gm7
        ([46, 53, 58, 62, 69], [70, 72, 69, 65]),   # Bbmaj7
        ([48, 55, 60, 64, 67], [72, 69, 67, 64]),   # C6
        # Cycle 4 — Golden Pull-out Finale (96..122s)
        ([41, 53, 57, 60, 64], [72, 69, 67, 64]),   # Fmaj9
        ([46, 53, 58, 62, 69], [74, 72, 69, 65]),   # Bbmaj9
        ([41, 48, 53, 57, 60], [69, 65, 60, 57]),   # F resolve
    ]

    bar_s = 7.8
    for ci, (pad_notes, arp_notes) in enumerate(chords):
        t0 = ci * bar_s
        if t0 >= DURATION - 2.0:
            break
        # Soft swell envelope across entire film (calm start, warm middle, gentle resolve)
        prog = t0 / DURATION
        dyn = 0.72 + 0.28 * np.sin(prog * np.pi)

        # Ambient pad layer (slightly overlapping chords for seamless wash!)
        pl, pr = warm_pad_chord(pad_notes, dur=min(bar_s + 2.4, DURATION - t0), gain=0.145 * dyn)
        ni = pl.shape[0]
        i0 = int(t0 * SR)
        end = min(n_total, i0 + ni)
        dry[i0:end, 0] += pl[: end - i0]
        dry[i0:end, 1] += pr[: end - i0]

        # Sparse gentle bass pedal note
        bass = felt_piano_note(pad_notes[0], dur=4.8, vel=0.17 * dyn)
        add_stereo(dry, t0 + 0.15, bass, pan=-0.08, gain=1.0)

        # Delicate felt-piano arpeggio (gentle breathing spacing ~1.85s)
        for ai, m in enumerate(arp_notes):
            nt = t0 + 0.35 + ai * 1.85
            if nt >= DURATION - 1.5:
                break
            pan = -0.35 + (ai / max(1, len(arp_notes) - 1)) * 0.70
            tone = felt_piano_note(m, dur=3.8, vel=(0.15 + 0.04 * (ai % 2)) * dyn)
            add_stereo(dry, nt, tone, pan=pan, gain=1.0)

        # Subtle bell shimmer on every 2nd chord (chapter breath)
        if ci % 2 == 0 and t0 + 0.2 < DURATION - 3.0:
            ch = soft_chime(arp_notes[0] + 12, dur=4.5, vel=0.055 * dyn)
            add_stereo(dry, t0 + 0.2, ch, pan=0.25 if (ci % 4 == 0) else -0.25, gain=1.0)

    # Apply silky stereo hall reverb (wet ~38%, dry ~85%)
    ir_l, ir_r = make_hall_ir(dur=3.0)
    wet_l = fftconvolve(dry[:, 0], ir_l, mode="full")[:n_total]
    wet_r = fftconvolve(dry[:, 1], ir_r, mode="full")[:n_total]
    out = np.stack([
        dry[:, 0] * 0.82 + wet_l * 0.55,
        dry[:, 1] * 0.82 + wet_r * 0.55,
    ], axis=-1)

    # Master gentle fade-in (3.5s) and silky fade-out (6.0s)
    t = np.arange(n_total, dtype=np.float32) / SR
    fin = np.clip(t / 3.5, 0.0, 1.0)
    fout = np.clip((DURATION - t) / 6.0, 0.0, 1.0)
    master_env = (0.5 - 0.5 * np.cos(np.pi * fin)) * (0.5 - 0.5 * np.cos(np.pi * fout))
    out *= master_env[:, None]

    # Gentle normalization strictly to -4.5 dBFS (~0.59 peak) so music feels soft & soothing!
    pk = float(np.max(np.abs(out)))
    if pk > 1e-6:
        out *= 0.58 / pk

    os.makedirs(os.path.dirname(OUT_WAV), exist_ok=True)
    pcm = np.clip(out * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(OUT_WAV, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"MUSIC OK: {OUT_WAV} ({os.path.getsize(OUT_WAV)/(1024*1024):.2f} MB, {DURATION:.1f}s)")
    return OUT_WAV


if __name__ == "__main__":
    compose()
