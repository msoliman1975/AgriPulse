#!/usr/bin/env python3
"""Assemble one demo clip: intro card + recorded screens + outro card,
with the voice-over placed per scene and Arabic captions burned in.

Usage: python3 scripts/demo-video/compose.py <storyboard.json> <out_dir>
  (after tts.py, record.cjs and cards.cjs have run into <out_dir>)

Writes <out_dir>/<clip_id>.mp4 (1920x1080, H.264, 30 fps) and <clip_id>.ar.srt.
"""
import json
import os
import re
import subprocess
import sys

W, H, FPS = 1920, 1080, 30
FONTS = os.path.expanduser("~/.fonts")
PUNCT = re.compile(r"[،,.؟?!:؛…]$")
MAX_WORDS, MAX_CHARS = 9, 52


def sh(cmd):
    print("+", " ".join(cmd[:6]), "...")
    subprocess.run(cmd, check=True)


def chunk_scene(text, words, offset):
    """Split a scene's narration into caption lines timed by its word boundaries.

    Captions use the script's own tokens (with punctuation). Each token is timed
    by mapping its character position onto the TTS word list, which survives
    numbers or symbols that the voice reads as several words."""
    toks = text.split()
    if not toks or not words:
        return []
    tot_t = sum(len(t) for t in toks)
    tot_w = sum(len(w["w"]) for w in words)
    cum_w, acc = [], 0
    for w in words:
        cum_w.append(acc / tot_w)
        acc += len(w["w"])

    def time_at(frac):
        i = max(j for j, c in enumerate(cum_w) if c <= frac + 1e-9)
        return words[i]["t"]

    out, cur, acc, start = [], [], 0, None
    for i, tok in enumerate(toks):
        if start is None:
            start = time_at(acc / tot_t)
        cur.append(tok)
        acc += len(tok)
        line = " ".join(cur)
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        left = len(toks) - i - 1
        if nxt is None:
            brk = True
        elif 0 < left <= 2 and len(line) + sum(len(t) + 1 for t in toks[i + 1:]) <= MAX_CHARS + 12:
            brk = False  # keep a 1-2 word tail on this line instead of orphaning it
        else:
            brk = (
                len(cur) >= MAX_WORDS
                or len(line) + 1 + len(nxt) > MAX_CHARS
                or (PUNCT.search(tok) and len(cur) >= 3)
            )
        if brk:
            out.append([offset + start, line])
            cur, start = [], None
    end = offset + words[-1]["t"] + words[-1]["d"] + 0.3
    res = []
    for k, (t, line) in enumerate(out):
        e = out[k + 1][0] - 0.05 if k + 1 < len(out) else end
        res.append((t, e, line))
    return res


def ts_ass(t):
    h, r = divmod(max(t, 0), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ts_srt(t):
    ms = int(round(max(t, 0) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main(sb_path, out_dir):
    sb = json.load(open(sb_path, encoding="utf-8"))
    man = json.load(open(os.path.join(out_dir, "tts", "manifest.json"), encoding="utf-8"))["scenes"]
    tl = json.load(open(os.path.join(out_dir, "timeline.json")))
    clip = sb["id"]
    total = tl["total"]

    # 1. screens: variable-rate frames -> constant 30 fps 1080p
    frames = tl["frames"]
    # A size change mid-stream (screencast vs screenshot frames) breaks the
    # concat filter graph; bring every frame to the recording's full size.
    full = (tl["view"]["width"] * tl["scale"], tl["view"]["height"] * tl["scale"])
    from PIL import Image

    for fr in frames:
        with Image.open(fr["file"]) as im:
            if im.size != full:
                im.convert("RGB").resize(full, Image.LANCZOS).save(fr["file"], quality=92)
    lst = os.path.join(out_dir, "frames.ffconcat")
    with open(lst, "w") as f:
        f.write("ffconcat version 1.0\n")
        for i, fr in enumerate(frames):
            t = 0.0 if i == 0 else fr["t"]
            nxt = frames[i + 1]["t"] if i + 1 < len(frames) else total
            f.write(f"file '{os.path.abspath(fr['file'])}'\nduration {max(nxt - t, 0.001):.4f}\n")
        f.write(f"file '{os.path.abspath(frames[-1]['file'])}'\n")

    # 2. captions for the body
    cues = []
    for sc in tl["scenes"]:
        src = next(s for s in sb["scenes"] if s["id"] == sc["id"])
        if src.get("say") and sc["id"] in man:
            cues += chunk_scene(src.get("caption", src["say"]), man[sc["id"]]["words"], sc["start"])
    ass = os.path.join(out_dir, "body.ass")
    with open(ass, "w", encoding="utf-8") as f:
        f.write(
            "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
            "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, "
            "Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: Cap,Noto Sans Arabic,48,&H00FFFFFF,&H00FFFFFF,&H70141A14,&H00000000,1,0,0,0,100,100,0,0,3,"
            "16,0,2,160,160,54,-1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
        )
        for s, e, line in cues:
            f.write(f"Dialogue: 0,{ts_ass(s)},{ts_ass(e)},Cap,,0,0,0,,{line}\n")

    # 3. body: video + per-scene narration
    body = os.path.join(out_dir, "body.mp4")
    inputs, delays = ["-f", "concat", "-safe", "0", "-i", lst], []
    k = 1
    for sc in tl["scenes"]:
        if sc["id"] in man:
            inputs += ["-i", man[sc["id"]]["file"]]
            ms = int(sc["start"] * 1000)
            delays.append(f"[{k}:a]aresample=48000,adelay={ms}|{ms}[a{k}]")
            k += 1
    # Three passes (video, audio, mux): one graph mixing the frame stream with
    # many delayed audio inputs stalls for tens of minutes; apart they take seconds.
    mix = ";".join(d.replace(f"[{i}:a]", f"[{i - 1}:a]", 1) for i, d in enumerate(delays, 1)) + ";"
    mix += "".join(f"[a{i}]" for i in range(1, k))
    mix += f"amix=inputs={k - 1}:normalize=0,apad,atrim=0:{total:.3f},aformat=channel_layouts=stereo[aout]"
    # A phone recording is a tall portrait: shown at 900 px high, centred on
    # the brand green, leaving the bottom band free for the captions.
    fit = (
        f"scale=-2:900:flags=lanczos,setsar=1,pad={W}:{H}:(ow-iw)/2:24:color=0x1f3f1c"
        if tl.get("device") == "phone"
        else f"scale={W}:{H}:flags=lanczos"
    )
    vf = (
        f"{fit},fps={FPS},format=yuv420p,"
        f"ass={ass}:shaping=complex:fontsdir={FONTS},fade=t=in:st=0:d=0.4"
    )
    body_v = os.path.join(out_dir, "body_v.mp4")
    body_a = os.path.join(out_dir, "body_a.m4a")
    sh(["ffmpeg", "-y", "-loglevel", "error", *inputs[:6], "-vf", vf, "-t", f"{total:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", body_v])
    sh(["ffmpeg", "-y", "-loglevel", "error", *inputs[6:], "-filter_complex", mix,
        "-map", "[aout]", "-c:a", "aac", "-b:a", "192k", body_a])
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", body_v, "-i", body_a, "-map", "0:v", "-map", "1:a",
        "-c", "copy", "-t", f"{total:.3f}", body])

    # 4. cards (voiced if the storyboard gives intro_say / outro_say)
    def card(kind):
        png = os.path.join(out_dir, f"card-{kind}.png")
        key = f"{kind}_say"
        dur = 3.5
        a_in = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        af = "[1:a]atrim=0:{d}[a]"
        if key in man:
            dur = max(dur, man[key]["dur"] + 1.2)
            a_in = ["-i", man[key]["file"]]
            af = "[1:a]aresample=48000,adelay=500|500,apad,atrim=0:{d},aformat=channel_layouts=stereo[a]"
        out = os.path.join(out_dir, f"card-{kind}.mp4")
        sh(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", png, *a_in,
            "-filter_complex",
            f"[0:v]scale={W}:{H},format=yuv420p,fade=t=in:st=0:d=0.5,fade=t=out:st={dur - 0.5}:d=0.5[v];"
            + af.format(d=dur),
            "-map", "[v]", "-map", "[a]", "-t", f"{dur}", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-c:a", "aac", "-b:a", "192k", out])
        return out, dur

    intro, intro_d = card("intro")
    outro, _ = card("outro")

    # 5. join + loudness
    final = os.path.join(out_dir, f"{clip}.mp4")
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", intro, "-i", body, "-i", outro, "-filter_complex",
        "[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a];[a]loudnorm=I=-16:TP=-1.5:LRA=11[an]",
        "-map", "[v]", "-map", "[an]", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", final])

    with open(os.path.join(out_dir, f"{clip}.ar.srt"), "w", encoding="utf-8") as f:
        for i, (s, e, line) in enumerate(cues, 1):
            f.write(f"{i}\n{ts_srt(s + intro_d)} --> {ts_srt(e + intro_d)}\n{line}\n\n")
    print("wrote", final)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
