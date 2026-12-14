# -*- coding: utf-8 -*-
"""Voice every line of content.AUD that is missing or whose text changed, with the same offline voice the lesson
already uses (Microsoft Kalpana, hi-IN, OneCore — placeholder voice, see IMPLEMENTATION_STATUS.md).

  python -I _build/gen_vo.py            (run from the bundle folder)

Clips are 16 kHz mono 16-bit WAV saved as .ogg, exactly like the existing placeholder clips.
Also writes _build/vo_meta.json: M1's «जंगल» cue and the celebration lip-sync track.
"""
import json, os, re, subprocess, sys, tempfile, wave, array, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import content  # noqa: E402

AUDIO = os.path.join(ROOT, "assets", "Audio")
MANIFEST = os.path.join(HERE, "vo_manifest.json")


def old_texts():
    """the text each clip was made from: our manifest, else the card the lesson shipped with"""
    if os.path.exists(MANIFEST):
        return json.load(open(MANIFEST, encoding="utf8"))
    s = open(os.path.join(ROOT, "_backup_before_SME_deck", "HI03H11_L01_S03.html"), encoding="utf8").read()
    m = re.search(r'<script type="application/json" id="cardData">(.*?)</script>', s, re.S)
    return json.loads(m.group(1))["assets"]["audio_text"]


def tts(items):
    """items: [(id, text)] -> wav files in a temp dir (Kalpana via WinRT)"""
    tmp = tempfile.mkdtemp(prefix="vo_")
    lst = os.path.join(tmp, "list.tsv")
    with open(lst, "w", encoding="utf8") as f:
        for i, t in items:
            f.write(i + "\t" + t + "\n")
    subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    os.path.join(HERE, "tts.ps1"), lst, tmp], check=True, capture_output=True)
    return tmp


def to_clip(src, dst):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ar", "16000", "-ac", "1",
                    "-c:a", "pcm_s16le", "-f", "wav", dst], check=True)


def samples(path):
    with wave.open(path, "rb") as w:
        n, sr = w.getnframes(), w.getframerate()
        a = array.array("h", w.readframes(n))
    return a, sr


def rms_bits(path, step_ms=25):
    a, sr = samples(path)
    win = int(sr * step_ms / 1000)
    r = []
    for i in range(0, len(a), win):
        seg = a[i:i + win]
        r.append(math.sqrt(sum(x * x for x in seg) / max(1, len(seg))) / 32768)
    top = max(r) or 1
    bits = ["1" if v > top * 0.12 else "0" for v in r]
    # close 1-2 step gaps inside a word, drop single-step blips
    s = "".join(bits)
    s = re.sub(r"(?<=1)0{1,2}(?=1)", lambda m: "1" * len(m.group(0)), s)
    s = re.sub(r"(?<=0)1(?=0)", "0", s)
    return s, int(len(a) * 1000 / sr)


def duration_ms(path):
    a, sr = samples(path)
    return int(len(a) * 1000 / sr)


def main():
    old = old_texts()
    want = dict(content.AUD)
    todo = [(i, t) for i, t in want.items()
            if not os.path.exists(os.path.join(AUDIO, i + ".ogg")) or old.get(i) != t]
    print("clips:", len(want), "to voice:", len(todo))
    # M1's cue: the zoom starts on «जंगल»; voice the line up to it and measure
    # (the quest - and its map line - was removed 2026-12-11: then the cue already in vo_meta.json is kept)
    m1 = want.get("vo_q_map")
    extra = [("__m1_prefix", m1[:m1.index("जंगल")])] if m1 and "जंगल" in m1 else []
    tmp = tts(todo + extra)
    for i, _ in todo:
        to_clip(os.path.join(tmp, i + ".wav"), os.path.join(AUDIO, i + ".ogg"))
        print("  voiced", i)
    if extra:
        pref = os.path.join(tmp, "__m1_prefix.16k.wav")
        to_clip(os.path.join(tmp, "__m1_prefix.wav"), pref)
        # the prefix clip ends with ~0.35 s of trailing silence the full line does not have at that point
        cue = max(0, duration_ms(pref) - 300)
    else:
        try: cue = json.load(open(os.path.join(HERE, "vo_meta.json"), encoding="utf8"))["m1_forest_cue_ms"]
        except Exception: cue = 0
    bits, ms = rms_bits(os.path.join(AUDIO, "vo_cel_prompt.ogg"))
    meta = {"m1_forest_cue_ms": cue, "cel_track": {"bits": bits, "step_ms": 25, "ms": ms},
            "durations": {i: duration_ms(os.path.join(AUDIO, i + ".ogg")) for i in want}}
    json.dump(meta, open(os.path.join(HERE, "vo_meta.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    merged = dict(old); merged.update(want)
    json.dump(merged, open(MANIFEST, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("m1 cue", cue, "ms; cel", ms, "ms")


if __name__ == "__main__":
    main()
