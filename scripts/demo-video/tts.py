#!/usr/bin/env python3
"""Generate the Egyptian Arabic voice-over for one demo clip.

Usage: python3 scripts/demo-video/tts.py <storyboard.json> <out_dir>

Writes <out_dir>/tts/<scene>.mp3 and <out_dir>/tts/manifest.json with each
scene's audio duration and per-word timings (used for captions). The recorder
reads the durations so every scene on screen lasts as long as its narration.

Needs: pip install edge-tts. Uses the agent proxy CA when it is present.
"""
import asyncio
import json
import os
import ssl
import subprocess
import sys

import edge_tts
import edge_tts.communicate as _comm

CA = "/root/.ccr/ca-bundle.crt"
if os.path.exists(CA):
    _comm._SSL_CTX = ssl.create_default_context(cafile=CA)

DEFAULT_VOICE = "ar-EG-ShakirNeural"
DEFAULT_RATE = "+8%"  # house setting, shared with the slide-deck voice-over

# What the voice says differs from what the captions show. The brand is an
# English name: "Agri" as in agriculture, "Pulse" like a heart pulse.
# "Agri-Puhls" is the spelling the owner picked from samples for this voice
# (2026-11-29); written as Arabic or as "Pulse" it comes out wrong. Acronyms are spoken as their Arabic
# name, then the English letters. Order matters: longer keys first.
SPOKEN = [
    ("app.agripulse.cloud", "Agri-Puhls دوت كلاود"),
    ("agripulse.cloud", "Agri-Puhls دوت كلاود"),
    ("أجري بالس", "Agri-Puhls"),
    ("AgriPulse", "Agri-Puhls"),
    ("Agri Pulse", "Agri-Puhls"),
    ("ET₀", "إي تي صفر"),
]


def spoken(text):
    for a, b in SPOKEN:
        text = text.replace(a, b)
    return text


def duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]
    )
    return float(out.strip())


def spread(sentences):
    """Word timings estimated from sentence boundaries, by character length."""
    words = []
    for s in sentences:
        toks = s["w"].split()
        total = sum(len(t) for t in toks) or 1
        t = s["t"]
        for tok in toks:
            d = s["d"] * len(tok) / total
            words.append({"t": t, "d": d, "w": tok})
            t += d
    return words


async def synth(text, voice, rate, path):
    # The service drops requests at random (same text passes on a retry, or in
    # the other boundary mode), so alternate modes and back off.
    last = None
    for attempt in range(14):
        mode = "WordBoundary" if attempt % 2 == 0 else "SentenceBoundary"
        try:
            marks, audio = [], bytearray()
            comm = edge_tts.Communicate(spoken(text), voice, rate=rate, boundary=mode)
            async for ch in comm.stream():
                if ch["type"] == "audio":
                    audio += ch["data"]
                elif ch["type"] == mode:
                    marks.append({"t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7, "w": ch["text"]})
            if not audio:
                raise RuntimeError("empty audio")
            with open(path, "wb") as f:
                f.write(audio)
            return marks if mode == "WordBoundary" else spread(marks)
        except Exception as e:
            last = e
            await asyncio.sleep(min(60, 5 + attempt * 5))
    raise RuntimeError(f"TTS failed for {path}: {last}")


async def main(sb_path, out_dir):
    sb = json.load(open(sb_path, encoding="utf-8"))
    voice = sb.get("voice", DEFAULT_VOICE)
    rate = sb.get("rate", DEFAULT_RATE)
    tdir = os.path.join(out_dir, "tts")
    os.makedirs(tdir, exist_ok=True)
    manifest = {"voice": voice, "scenes": {}}
    cards = sb.get("cards", {})
    extra = [{"id": k, "say": cards[k]} for k in ("intro_say", "outro_say") if cards.get(k)]
    for sc in extra + sb["scenes"]:
        if not sc.get("say"):
            continue
        path = os.path.join(tdir, f"{sc['id']}.mp3")
        words = await synth(sc["say"], voice, sc.get("rate", rate), path)
        manifest["scenes"][sc["id"]] = {"file": path, "dur": duration(path), "words": words}
        print(f"{sc['id']}: {manifest['scenes'][sc['id']]['dur']:.1f}s")
    total = sum(s["dur"] for s in manifest["scenes"].values())
    print(f"narration total: {total:.0f}s")
    json.dump(manifest, open(os.path.join(tdir, "manifest.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
