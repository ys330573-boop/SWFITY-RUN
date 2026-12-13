# -*- coding: utf-8 -*-
"""The word timings of every voiced line, for the read-along highlight (a word lights while it is said).

  python -I _build/gen_word_times.py

The lines are re-synthesised with the voice tts.ps1 used (Microsoft Kalpana) and the voice's own word
boundaries are read (tts_words.ps1). A clip is only given timings when the re-synthesis is as long as the
.ogg on disk (within 40 ms), so a clip voiced some other way - or later replaced by a studio recording -
silently gets none rather than wrong ones. Writes _build/word_times.json: {clip id: [[start_ms, end_ms, word], ...]}.
"""
import json, os, subprocess, sys, tempfile, wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import content  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
AUDIO = os.path.join(ROOT, "assets", "Audio")
PUNCT = "।॥,.!?;:\"'‘’“”()-–—"


def dur_ms(path):
    with wave.open(path, "rb") as w:
        return int(w.getnframes() * 1000 / w.getframerate())


def main():
    items = [(i, t) for i, t in sorted(content.AUD.items()) if t and os.path.exists(os.path.join(AUDIO, i + ".ogg"))]
    tmp = tempfile.mkdtemp(prefix="wt_")
    lst = os.path.join(tmp, "list.tsv")
    with open(lst, "w", encoding="utf8") as f:
        for i, t in items:
            f.write(i + "\t" + t + "\n")
    ps = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]
    subprocess.run(ps + [os.path.join(HERE, "tts_words.ps1"), lst, os.path.join(tmp, "words.tsv")], check=True, capture_output=True)
    subprocess.run(ps + [os.path.join(HERE, "tts.ps1"), lst, tmp], check=True, capture_output=True)
    text = dict(items)
    out, skipped = {}, []
    for line in open(os.path.join(tmp, "words.tsv"), encoding="utf-8-sig"):
        line = line.rstrip("\n")
        if not line:
            continue
        cid, _, spec = line.partition("\t")
        try:
            ours = dur_ms(os.path.join(AUDIO, cid + ".ogg"))
            again = dur_ms(os.path.join(tmp, cid + ".wav"))
        except Exception:
            skipped.append(cid); continue
        if abs(ours - again) > 40:
            skipped.append(cid); continue
        cues = []
        for c in filter(None, spec.split(";")):
            s, pos, n = (int(x) for x in c.split(","))
            w = text[cid][pos:pos + n].strip(PUNCT + " ")
            if w:
                cues.append([s, w])
        words = []
        for k, (s, w) in enumerate(cues):
            e = cues[k + 1][0] if k + 1 < len(cues) else min(ours, s + 900)
            words.append([s, max(s + 120, e - 30), w])
        if words:
            out[cid] = words
    json.dump(out, open(os.path.join(HERE, "word_times.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("timed", len(out), "of", len(items), "clips; skipped (length differs / not voiced here):", len(skipped))
    if skipped:
        print("  ", " ".join(skipped))


if __name__ == "__main__":
    main()
