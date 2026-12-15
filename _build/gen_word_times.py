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


def speech_span(path, step_ms=10):
    """(first, last) ms where the clip is audible: RMS over 10 ms windows against 8 % of the loudest"""
    import array, math
    with wave.open(path, "rb") as w:
        sr, n, sw, ch = w.getframerate(), w.getnframes(), w.getsampwidth(), w.getnchannels()
        a = array.array("h", w.readframes(n)) if sw == 2 else None
    if a is None:
        raise ValueError("not 16-bit")
    if ch > 1:
        a = a[::ch]
    win = max(1, int(sr * step_ms / 1000)); r = []
    for i in range(0, len(a), win):
        seg = a[i:i + win]; r.append(math.sqrt(sum(x * x for x in seg) / max(1, len(seg))))
    top = max(r) or 1; on = [j for j, v in enumerate(r) if v > top * 0.08]
    return (on[0] * step_ms, (on[-1] + 1) * step_ms) if on else (0, 0)


def pauses(path, step_ms=10, min_ms=60):
    """midpoints (ms) of the short silences inside the spoken part - the gaps between words"""
    import array, math
    with wave.open(path, "rb") as w:
        sr, n = w.getframerate(), w.getnframes(); a = array.array("h", w.readframes(n))
    win = max(1, int(sr * step_ms / 1000)); r = []
    for i in range(0, len(a), win):
        seg = a[i:i + win]; r.append(math.sqrt(sum(x * x for x in seg) / max(1, len(seg))))
    top = max(r) or 1; quiet = [v < top * 0.06 for v in r]
    s0, e0 = speech_span(path); out = []; j = s0 // step_ms
    while j < e0 // step_ms:
        if quiet[j]:
            k = j
            while k < len(quiet) and quiet[k]: k += 1
            if (k - j) * step_ms >= min_ms and k < e0 // step_ms: out.append((j + k) * step_ms // 2)
            j = k
        else:
            j += 1
    return out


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
    out, skipped, n_map = {}, [], 0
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
        # a clip that is NOT the voice re-synthesised (a studio / recorded take): its words are placed by mapping the
        # placeholder voice's spoken stretch onto the recording's (leading / trailing silence found on both), keeping
        # each word's share of the line. An estimate - good for the read-along highlight, not a forced alignment.
        def rate(path):
            with wave.open(path, "rb") as w:
                return w.getframerate()
        mapped = abs(ours - again) > 40 or rate(os.path.join(AUDIO, cid + ".ogg")) != rate(os.path.join(tmp, cid + ".wav"))
        if mapped:
            try:
                s1, e1 = speech_span(os.path.join(tmp, cid + ".wav"))
                s2, e2 = speech_span(os.path.join(AUDIO, cid + ".ogg"))
            except Exception:
                skipped.append(cid); continue
            if e1 <= s1 or e2 <= s2:
                skipped.append(cid); continue
            ks = (e2 - s2) / (e1 - s1)
            remap = lambda t, s1=s1, s2=s2, ks=ks: int(round(s2 + (t - s1) * ks))
        cues = []
        for c in filter(None, spec.split(";")):
            s, pos, n = (int(x) for x in c.split(","))
            w = text[cid][pos:pos + n].strip(PUNCT + " ")
            if w:
                cues.append([remap(s) if mapped else s, w])
        # (no snapping to pauses: a द्वित्व word has a silent hold INSIDE it - प्प, त्त - which a pause-snap mistakes for a word gap)
        words = []
        for k, (s, w) in enumerate(cues):
            last = min(ours, (e2 + 150) if mapped else s + 900)
            e = cues[k + 1][0] if k + 1 < len(cues) else max(s + 300, last)
            words.append([s, max(s + 120, e - 30), w])
        if words:
            out[cid] = words
            n_map += 1 if mapped else 0
    json.dump(out, open(os.path.join(HERE, "word_times.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("timed", len(out), "of", len(items), "clips (", n_map, "recorded clips mapped onto their recording ); skipped:", len(skipped))
    if skipped:
        print("  ", " ".join(skipped))


if __name__ == "__main__":
    main()
