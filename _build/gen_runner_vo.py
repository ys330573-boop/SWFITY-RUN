# -*- coding: utf-8 -*-
"""Voice the runner game's clips (assets/MatraRunner/voice/<id>.ogg) with the lesson's voice (Kalpana).
Only new or changed clips are made: _build/runner_vo_manifest.json remembers the text of each.
    python -I _build/gen_runner_vo.py
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import runner_content  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
OUT = os.path.join(ROOT, "assets", "MatraRunner", "voice")
os.makedirs(OUT, exist_ok=True)
MAN = os.path.join(HERE, "runner_vo_manifest.json")
man = json.load(open(MAN, encoding="utf-8")) if os.path.exists(MAN) else {}
want = runner_content.clips()
todo = {i: t for i, t in want.items() if man.get(i) != t or not os.path.exists(os.path.join(OUT, i + ".ogg"))}
print("runner clips:", len(want), "to voice:", len(todo))
if todo:
    tmp = tempfile.mkdtemp()
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for i, t in todo.items():
            f.write(i + "\t" + t + "\n")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    os.path.join(HERE, "tts.ps1"), lst, tmp], check=True, capture_output=True)
    for i in todo:
        src = os.path.join(tmp, i + ".wav")
        # the same container as every other clip in this lesson: 16 kHz mono PCM, named .ogg
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ar", "16000", "-ac", "1",
                        "-c:a", "pcm_s16le", "-f", "wav", os.path.join(OUT, i + ".ogg")], check=True)
        man[i] = todo[i]
# drop clips no longer used
for f in os.listdir(OUT):
    if f.endswith(".ogg") and f[:-4] not in want:
        os.remove(os.path.join(OUT, f)); man.pop(f[:-4], None); print("removed", f)
json.dump(man, open(MAN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done")
