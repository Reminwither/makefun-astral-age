#!/usr/bin/env python3
"""
Astral Age Sprint: One Minute of Star Magic
===========================================

Builds video.mp4 from six AI-generated clips and a score synthesised entirely
with numpy, then produces the competition keyframe sheet keyframes.jpg.

The six source clips were generated from these prompts (all sharing the same
style line):

    STYLE = ("1980s New Age space fantasy, airbrushed poster art come to life, "
             "pastel nebula, chrome and crystal, soft VHS glow, vertical portrait "
             "video, original character, no text, no logos")

    CLIP_PROMPTS = [
        # 1 — opening: a hooded traveller on a glowing dune under a ringed planet
        STYLE + ", a lone hooded traveller stands on a glowing dune beneath a vast ringed planet",
        # 2 — the traveller walks a crystal canyon toward a levitating monolith
        STYLE + ", the traveller walks through a crystal canyon toward a levitating monolith",
        # 3 — the crystal erupts with ribbons of star magic
        STYLE + ", the crystal erupts with ribbons of star magic spiralling into the sky",
        # 4 — a cosmic temple; a whale of starlight swims past
        STYLE + ", a cosmic temple floats in the nebula while a whale woven from starlight swims past",
        # 5 — the traveller opens a great circular star gate
        STYLE + ", the traveller opens a great circular star gate that blooms with light",
        # 6 — dawn on the dune; the traveller holds a small radiant star
        STYLE + ", dawn breaks over the dune again as the traveller cradles a small radiant star",
    ]

Pipeline:
  1. Synthesise soundtrack.wav (56.0 s, 44.1 kHz stereo) from scratch.
  2. Normalise and crossfade the six 10 s clips (five 0.8 s xfades -> 56.0 s),
     replace their audio with the score, encode H.264/AAC into video.mp4.
  3. Cut the eight stills and tile them into keyframes.jpg using the
     competition's published ffmpeg commands, verbatim.
  4. Print a verification summary.
"""

import glob
import json
import os
import subprocess
import sys
import wave

import numpy as np

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = [os.path.join(HERE, "clips", f"clip{i}.mp4") for i in range(1, 7)]
VIDEO_OUT = os.path.join(HERE, "video.mp4")
WAV_OUT = os.path.join(HERE, "soundtrack.wav")
SHEET_OUT = os.path.join(HERE, "keyframes.jpg")

WIDTH, HEIGHT = 720, 1280
FPS = 24
CLIP_DUR = 10.0
XFADE = 0.8
N_CLIPS = len(CLIPS)
TOTAL_DUR = N_CLIPS * CLIP_DUR - (N_CLIPS - 1) * XFADE  # 56.0 s

SR = 44100
CHORD_DUR = 7.0

# Four-chord loop (root-position voicings around C3), played twice.
# Each entry: (label, pad midi tones [root, third, fifth], bass root midi)
CHORDS = [
    ("C minor",  [48, 51, 55], 36),   # C3  Eb3 G3   / C2
    ("Ab major", [44, 48, 51], 32),   # Ab2 C3  Eb3  / Ab1
    ("Eb major", [51, 55, 58], 39),   # Eb3 G3  Bb3  / Eb2
    ("Bb major", [46, 50, 53], 34),   # Bb2 D3  F3   / Bb1
]

RUN = subprocess.run


def midi_to_hz(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def raised_cosine_env(n, attack_s, release_s):
    """Envelope of n samples: raised-cosine fade in and out, flat in between."""
    e = np.ones(n, dtype=np.float64)
    a = min(int(attack_s * SR), n)
    r = min(int(release_s * SR), n)
    if a > 0:
        e[:a] = 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    if r > 0:
        e[n - r:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(r) / r)
    return e


def synth_soundtrack():
    """Build the 56 s dreamy synthwave score and write it as a stereo WAV."""
    n_total = int(round(TOTAL_DUR * SR))
    left = np.zeros(n_total, dtype=np.float64)
    right = np.zeros(n_total, dtype=np.float64)

    chord_samples = int(round(CHORD_DUR * SR))
    sequence = CHORDS * 2  # the four-chord loop, twice

    # Eighth-note arpeggio timing (gentle, ~69 BPM quarter note).
    eighth = 0.4375
    per_chord = int(round(CHORD_DUR / eighth))  # 16
    arp_pattern = [0, 1, 2, 1]

    for seg, (label, tones, bass_root) in enumerate(sequence):
        start = seg * chord_samples
        t = np.arange(chord_samples) / SR
        env = raised_cosine_env(chord_samples, 1.2, 1.2)

        # --- warm pad: sine partials with a slow attack, slightly detuned L/R
        pad_l = np.zeros(chord_samples)
        pad_r = np.zeros(chord_samples)
        for m in tones:
            f = midi_to_hz(m)
            for detune, target in ((1.001, pad_l), (0.999, pad_r)):
                ph = 2 * np.pi * f * detune
                target += (np.sin(ph * t)
                           + 0.28 * np.sin(2 * ph * t)
                           + 0.12 * np.sin(3 * ph * t))
        pad_l *= env * 0.11
        pad_r *= env * 0.11

        # --- soft sub-bass on the root, one octave down
        fb = midi_to_hz(bass_root)
        bass = np.sin(2 * np.pi * fb * t) * raised_cosine_env(chord_samples, 0.4, 1.0)
        bass *= 0.30

        left[start:start + chord_samples] += pad_l + bass
        right[start:start + chord_samples] += pad_r + bass

        # --- gentle eighth-note arpeggio, chord tones an octave up
        for j in range(per_chord):
            midi = tones[arp_pattern[j % len(arp_pattern)]] + 12
            f = midi_to_hz(midi)
            pos = start + int(round(j * eighth * SR))
            dur = int(round(0.65 * SR))
            if pos + dur > n_total:
                dur = n_total - pos
            if dur <= 0:
                continue
            tt = np.arange(dur) / SR
            note_env = (0.5 - 0.5 * np.cos(np.pi * np.minimum(tt / 0.006, 1.0)))
            note_env *= np.exp(-tt / 0.20)
            note = (np.sin(2 * np.pi * f * tt)
                    + 0.25 * np.sin(4 * np.pi * f * tt)) * note_env * 0.16
            # equal-power pan, alternating sides
            pan = 0.6 if j % 2 == 0 else -0.6
            gl = np.sqrt(0.5 * (1.0 - pan))
            gr = np.sqrt(0.5 * (1.0 + pan))
            left[pos:pos + dur] += note * gl
            right[pos:pos + dur] += note * gr

    # Global normalisation and 1.5 s fade-in / fade-out.
    peak = max(np.max(np.abs(left)), np.max(np.abs(right)))
    if peak > 0:
        left *= 0.89 / peak
        right *= 0.89 / peak
    fade_n = int(round(1.5 * SR))
    fade = 0.5 - 0.5 * np.cos(np.pi * np.arange(fade_n) / fade_n)
    left[:fade_n] *= fade
    right[:fade_n] *= fade
    left[-fade_n:] *= fade[::-1]
    right[-fade_n:] *= fade[::-1]

    stereo = np.empty(n_total * 2, dtype=np.int16)
    stereo[0::2] = np.clip(np.round(left * 32767), -32768, 32767).astype(np.int16)
    stereo[1::2] = np.clip(np.round(right * 32767), -32768, 32767).astype(np.int16)

    with wave.open(WAV_OUT, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())
    print(f"  wrote {os.path.basename(WAV_OUT)}  "
          f"({TOTAL_DUR:.1f}s, {SR} Hz stereo)")


def assemble_video():
    """Normalise, crossfade and encode the six clips with the score."""
    inputs = []
    for path in CLIPS:
        inputs += ["-i", path]
    inputs += ["-i", WAV_OUT]
    audio_index = N_CLIPS  # last input

    parts = []
    for i in range(N_CLIPS):
        parts.append(
            f"[{i}:v]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,"
            f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={FPS},"
            f"format=yuv420p[v{i}]"
        )

    prev = "v0"
    for k in range(1, N_CLIPS):
        offset = k * (CLIP_DUR - XFADE)  # 9.2, 18.4, 27.6, 36.8, 46.0
        out = f"x{k}"
        parts.append(
            f"[{prev}][v{k}]xfade=transition=fade:duration={XFADE}:"
            f"offset={offset:.3f}[{out}]"
        )
        prev = out

    filter_complex = ";".join(parts)
    cmd = (
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
        + inputs
        + [
            "-filter_complex", filter_complex,
            "-map", f"[{prev}]",
            "-map", f"{audio_index}:a",
            "-c:v", "libx264", "-crf", "20", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
            "-movflags", "+faststart",
            "-t", f"{TOTAL_DUR:.3f}",
            VIDEO_OUT,
        ]
    )
    print("  assembling six clips with 0.8 s crossfades ...")
    RUN(cmd, check=True)
    print(f"  wrote {os.path.basename(VIDEO_OUT)}")


def probe_duration(path):
    out = RUN(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nokey=1:noprint_wrappers=1", path],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def make_keyframes():
    """Run the competition's published still + tile commands verbatim."""
    D = probe_duration(VIDEO_OUT)
    print(f"  keyframe source duration D = {D:.3f}s")

    stills = []
    for i in range(8):
        T = (i + 0.5) * D / 8
        out = f"still-{i}.png"
        stills.append(os.path.join(HERE, out))
        RUN(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-ss", f"{T:.6f}", "-i", VIDEO_OUT,
             "-frames:v", "1",
             "-vf",
             "scale=248:441:force_original_aspect_ratio=decrease,"
             "pad=248:441:(ow-iw)/2:(oh-ih)/2:black",
             out],
            cwd=HERE, check=True,
        )
    print("  extracted 8 stills at (i+0.5)*D/8")

    def tile(quality):
        RUN(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-i", "still-%d.png",
             "-vf", "tile=4x2:padding=4:color=black",
             "-frames:v", "1", "-q:v", str(quality), "keyframes.jpg"],
            cwd=HERE, check=True,
        )

    tile(3)
    if os.path.getsize(SHEET_OUT) > 1_048_576:
        print("  sheet exceeded 1 MiB at q:v 3, retiling at q:v 8")
        tile(8)

    for p in stills:
        if os.path.exists(p):
            os.remove(p)
    print("  tiled keyframes.jpg and removed the stills")


def probe_media(path):
    return json.loads(RUN(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,codec_name,width,height",
         "-of", "json", path],
        capture_output=True, text=True, check=True,
    ).stdout)


def verify():
    info = probe_media(VIDEO_OUT)
    streams = info["streams"]
    v = next(s for s in streams if s["codec_type"] == "video")
    a = next((s for s in streams if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    size = os.path.getsize(VIDEO_OUT)
    w, h = v["width"], v["height"]

    sheet = probe_media(SHEET_OUT)
    sv = next(s for s in sheet["streams"] if s["codec_type"] == "video")
    sw, sh = sv["width"], sv["height"]
    ssize = os.path.getsize(SHEET_OUT)

    def mark(ok):
        return "OK " if ok else "FAIL"

    print("\nVerification summary")
    print("-" * 60)
    print(f"  [{mark(30 <= dur <= 90)}] video duration   {dur:.3f} s  (need 30-90)")
    print(f"  [{mark(h > w)}] video dimensions {w}x{h}  (need taller than wide)")
    print(f"  [{mark(v['codec_name'] == 'h264')}] video codec      {v['codec_name']}")
    print(f"  [{mark(a and a['codec_name'] == 'aac')}] audio codec      "
          f"{a['codec_name'] if a else 'none'}")
    print(f"  [{mark(size < 100 * 1024 * 1024)}] video size       "
          f"{size / (1024 * 1024):.2f} MiB  (need < 100 MiB)")
    print(f"  [{mark(sw <= 1024 and sh <= 1024)}] sheet dimensions {sw}x{sh}"
          f"  (need <= 1024x1024)")
    print(f"  [{mark(ssize <= 1_048_576)}] sheet size       {ssize} bytes"
          f"  (need <= 1 MiB)")
    print("-" * 60)

    ok = (30 <= dur <= 90 and h > w and v["codec_name"] == "h264"
          and a and a["codec_name"] == "aac" and size < 100 * 1024 * 1024
          and sw <= 1024 and sh <= 1024 and ssize <= 1_048_576)
    return ok


def main():
    missing = [p for p in CLIPS if not os.path.exists(p)]
    if missing:
        sys.exit("missing clips: " + ", ".join(missing))

    print("1/3  synthesising soundtrack")
    synth_soundtrack()
    print("2/3  assembling video")
    assemble_video()
    print("3/3  building keyframe sheet")
    make_keyframes()

    if not verify():
        sys.exit("\nVerification FAILED")
    print("\nAll checks passed.")


if __name__ == "__main__":
    main()
