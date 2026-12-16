# -*- coding: utf-8 -*-
"""The VO recording list for the studio, in the format of VO_Manifest_HI03H11_L01_S01.xlsx.

  python -I _build/gen_vo_manifest.py      ->  VO_Manifest_HI03H11_L01_S03.xlsx (lesson folder)

One sheet, «Recording list»: S.No · Audio ID · Hindi script (spoken exactly) · Plays on · Duration (s).
Read from the BUILT card (card.json), so it lists exactly what the lesson plays:
  - every clip the card names (landing, the round transitions, each page, the end screen), with the pages that
    play it, in the order a child first hears it;
  - the runner game's own lines (assets/MatraRunner/voice, from runner_content.clips()), on the game's page;
  - the engine lines not tied to one page (the teach screens' idle «इस बटन पर टैप कीजिए।»).
Durations are read from the files (16 kHz WAV saved as .ogg). Clips the engine code mentions for other lessons but
this lesson never plays are not listed.
"""
import json, os, re, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
import runner_content  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side  # noqa: E402

OUT = os.path.join(ROOT, "VO_Manifest_HI03H11_L01_S03.xlsx")
AUDIO = os.path.join(ROOT, "assets", "Audio")
RUNNER = os.path.join(ROOT, "assets", "MatraRunner", "voice")
# the round transitions: the engine's titles (PHASE_GATE_TITLE) are what the kit clips say
GATE_TEXT = {"vo_pt_tutorial": "चलिए, शुरू करें!", "vo_pt_guided": "चलिए, साथ में करें!",
             "vo_pt_practice": "अब आपकी बारी!", "vo_pt_independent": "अब आपकी बारी!"}
GATE_PHASE = {"tutorial": "vo_pt_tutorial", "guided": "vo_pt_guided", "independent": "vo_pt_independent", "practice": "vo_pt_practice"}
ENGINE = [("vo_nav_nudge", "इस बटन पर टैप कीजिए।")]   # ref_layer.js: the teach screens' idle line (T1-T3)


def dur(path):
    try:
        with wave.open(path, "rb") as w:
            return round(w.getnframes() / w.getframerate(), 2)
    except Exception:
        pass
    try:   # a real Ogg (the engine kit's transition clips): ask ffprobe
        import subprocess
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True, timeout=20).stdout.strip()
        return round(float(out), 2) if out else None
    except Exception:
        return None


def collect_rows():
    """[(order, audio id, Hindi text, plays on, duration)] - every clip the lesson plays, in the order a child hears it.
    Runner clips have the id «runner/<name>». (Also used by gen_vo_manifest_new.py.)"""
    card = json.load(open(os.path.join(ROOT, "card.json"), encoding="utf-8"))
    text = dict(card["assets"].get("audio_text", {}))
    text.update(GATE_TEXT)
    slides = card["slides"]
    # where each clip plays: (order key, label)
    plays = {}
    def at(cid, key, label):
        plays.setdefault(cid, [])
        if label not in [l for _, l in plays[cid]]:
            plays[cid].append((key, label))
    at(card.get("landing_audio") or "vo_landing", -1, "Start screen")
    # the transitions: before the first page of each new round
    seen = set(); tno = 0
    for i, s in enumerate(slides):
        ph = s.get("phase")
        rnd = {"practice": "independent"}.get(ph, ph)
        if rnd in seen or s.get("type") == "CELEBRATION":
            continue
        seen.add(rnd); tno += 1
        cid = GATE_PHASE.get(ph)
        if cid:
            at(cid, i - 0.5, "Transition %d (before page %d)" % (tno, i + 1))
    ids = set(card["assets"]["audio"])
    for i, s in enumerate(slides):
        label = "Page %d (%s)" % (i + 1, s["id"])
        if s.get("type") == "CELEBRATION":
            label = "End screen (page %d, %s)" % (i + 1, s["id"])
        blob = json.dumps(s, ensure_ascii=False)
        for cid in sorted(ids):
            m = re.search(r'["/]' + re.escape(cid) + r'(["\.])', blob)
            if m:
                at(cid, i + m.start() / 1e7, label)      # within a page: the order the page's data names them
    ev = (card.get("end_anim") or {}).get("vo")
    if ev:
        ci = next((i for i, s in enumerate(slides) if s.get("type") == "CELEBRATION"), len(slides) - 1)
        at(ev, ci, "End screen (page %d, %s)" % (ci + 1, slides[ci]["id"]))
    rows = []
    for cid, where in plays.items():
        where.sort()
        rows.append((where[0][0], cid, text.get(cid, ""), ", ".join(l for _, l in where), dur(os.path.join(AUDIO, cid + ".ogg"))))
    rows.sort(key=lambda r: (r[0], r[1]))
    # the runner game's own lines, on its page
    mg = next((i for i, s in enumerate(slides) if s.get("type") == "MINI_GAME"), None)
    if mg is not None:
        for cid, t in runner_content.clips().items():
            rows.append((mg + 0.9, "runner/" + cid, t, "Page %d (%s) - runner game" % (mg + 1, slides[mg]["id"]),
                         dur(os.path.join(RUNNER, cid + ".ogg"))))
    rows.sort(key=lambda r: r[0])
    for cid, t in ENGINE:
        rows.append((10 ** 6, cid, t, "Engine (any page, not tied to one)", dur(os.path.join(AUDIO, cid + ".ogg"))))
    unused = sorted(i for i in ids if i not in plays)   # in the card's asset list, but no page plays them: not recorded
    if unused:
        print("not listed (no page plays them):", " ".join(unused))
    return rows


def main():
    rows = collect_rows()

    # ------------------------------------------------------------------ the workbook (the S01 manifest's look)
    wb = Workbook(); ws = wb.active; ws.title = "Recording list"
    head = ["S.No", "Audio ID", "Hindi script (spoken exactly)", "Plays on", "Duration (s)"]
    ws.append(head)
    thin = Side(style="thin", color="FFBFBFBF"); box = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c in ws[1]:
        c.font = Font(name="Arial", size=11, bold=True, color="FFFFFFFF")
        c.fill = PatternFill("solid", fgColor="FF1F4E79")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = box
    ws.row_dimensions[1].height = 24
    for n, (_, cid, t, where, d) in enumerate(rows, 1):
        ws.append([n, cid, t, where, d])
        r = ws.max_row
        for col, (h, wrap, font) in enumerate([("center", False, Font(name="Arial", size=10)),
                                               ("left", False, Font(name="Arial", size=10)),
                                               ("left", True, Font(name="Nirmala UI", size=11)),
                                               ("left", True, Font(name="Arial", size=10)),
                                               ("center", False, Font(name="Arial", size=10))], 1):
            c = ws.cell(r, col)
            c.alignment = Alignment(horizontal=h, vertical="center", wrap_text=wrap)
            c.font = font; c.border = box
        ws.cell(r, 5).number_format = "0.00"
    for col, w in zip("ABCDE", (7, 30, 70, 34, 13)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:E%d" % ws.max_row
    wb.save(OUT)
    miss_t = [r[1] for r in rows if not r[2]]
    miss_d = [r[1] for r in rows if r[4] is None]
    print("wrote", OUT, "-", len(rows), "clips;", "no text:", miss_t or "none", "; no duration:", miss_d or "none")


if __name__ == "__main__":
    main()
