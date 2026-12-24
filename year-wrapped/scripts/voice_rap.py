#!/usr/bin/env python3
"""Record the roast rap with a natural-sounding voice, so it plays the same on every device.

Browser voices vary a lot: some phones and in-app viewers have none at all. This script renders
each rap line with Kokoro (an open, Apache-2.0 text-to-speech model that runs offline on the CPU),
and saves the audio and line timings to rap_voice.json. build_story.py embeds it in the page, which
then lines each recorded line up with the beat. If anything here fails, the page falls back to the
browser's own voice, so this step is optional.

  python3 voice_rap.py --dir DIR [--voice af_heart] [--speed 1.1]

First run installs kokoro-onnx with pip and downloads the model (about 120 MB) from GitHub into
~/.cache/year-wrapped-voice. Rendering takes roughly 1.5 seconds of computer time per second of rap.
"""
import argparse, base64, hashlib, io, json, os, subprocess, sys, urllib.request

CACHE = os.path.expanduser("~/.cache/year-wrapped-voice")
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = ("kokoro-v1.0.int8.onnx", "voices-v1.0.bin")
VOICES = {  # short name -> Kokoro voice
    "warm": "af_heart", "bright": "af_bella", "deep": "am_michael", "playful": "am_puck",
    "british": "bm_george", "british-warm": "bf_emma",
}


def text_hash(lines):
    return hashlib.sha1("\n".join(lines).encode("utf-8")).hexdigest()[:12]


def ensure_deps():
    try:
        import kokoro_onnx, soundfile, numpy  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "kokoro-onnx", "soundfile"],
                       check=True, stdout=subprocess.DEVNULL)
    os.makedirs(CACHE, exist_ok=True)
    for f in FILES:
        p = os.path.join(CACHE, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            tmp = p + ".part"
            urllib.request.urlretrieve(BASE + f, tmp)
            os.replace(tmp, p)


def trim(a, sr, thr=0.012):
    import numpy as np
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx):
        return a
    pad = int(0.03 * sr)
    return a[max(0, idx[0] - pad): min(len(a), idx[-1] + pad)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--voice", default="warm", help="warm, bright, deep, playful, british, british-warm, or a Kokoro voice id")
    ap.add_argument("--speed", type=float, default=1.1)
    a = ap.parse_args()

    content = json.load(open(os.path.join(a.dir, "content.json"), encoding="utf-8"))
    rap = content.get("roast_rap") or {}
    lines = [str(l).strip() for l in rap.get("lines", []) if str(l).strip()][:12]
    if not lines:
        sys.exit("no roast_rap lines in content.json; nothing to record")

    try:
        ensure_deps()
    except Exception as e:  # network or pip blocked: the page uses the browser voice instead
        print(f"SKIPPED: couldn't set up the voice model ({e}). The wrap will use the browser's voice.")
        return

    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(CACHE, FILES[0]), os.path.join(CACHE, FILES[1]))
    voice = VOICES.get(a.voice, a.voice)
    if voice not in k.get_voices():
        sys.exit(f"unknown voice {a.voice}; try one of {', '.join(VOICES)}")

    sr, parts, meta, t = 24000, [], [], 0.0
    gap = np.zeros(int(0.08 * sr), dtype=np.float32)
    for line in lines:
        audio, sr = k.create(line, voice=voice, speed=a.speed, lang="en-us")
        audio = trim(np.asarray(audio, dtype=np.float32), sr)
        peak = float(np.max(np.abs(audio))) or 1.0
        audio = audio * (0.89 / peak)
        meta.append({"s": round(t, 3), "d": round(len(audio) / sr, 3)})
        parts += [audio, gap]
        t += (len(audio) + len(gap)) / sr
    buf = io.BytesIO()
    sf.write(buf, np.concatenate(parts), sr, format="MP3", subtype="MPEG_LAYER_III")
    mp3 = buf.getvalue()

    durs = sorted(m["d"] for m in meta)
    med = durs[len(durs) // 2]
    bpm = int(max(74, min(96, round(240 / (med * 1.06)))))  # one line per bar for a typical line
    out = {"voice": voice, "bpm": bpm, "hash": text_hash(lines), "lines": meta,
           "mp3": base64.b64encode(mp3).decode("ascii")}
    with open(os.path.join(a.dir, "rap_voice.json"), "w", encoding="utf-8") as f:
        json.dump(out, f)
    print(f"OK recorded {len(lines)} lines with {voice}: {t:.1f} s of rap, beat {bpm} BPM, {len(mp3) // 1024} KB")


if __name__ == "__main__":
    main()
