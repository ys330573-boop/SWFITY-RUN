# -*- coding: utf-8 -*-
"""The NEW VO manifest: only the lines that still need a real voice.

  python -I _build/gen_vo_manifest_new.py   ->  VO_Manifest_NEW_HI03H11_L01_S03.xlsx (lesson folder)

Every clip the lesson plays (the same list as gen_vo_manifest.py: the card's clips, the runner game's lines, the engine's
idle line) is checked on disk:
  - a 16 kHz WAV saved as .ogg is the robotic placeholder (Microsoft Kalpana, made by gen_vo.py)
    -> it is listed: it still needs the real voice;
  - the lesson's own voice (24 kHz WAV saved as .ogg, or a real Ogg) -> not listed (counted on the «Summary» sheet);
  - a missing file -> listed as missing.
Sheet «To record»: S.No · Audio ID · File to deliver · Hindi script (spoken exactly) · Plays on · Placeholder length (s) ·
Notes. Sheet «Summary»: the counts.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
import gen_vo_manifest as base  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side  # noqa: E402

OUT = os.path.join(ROOT, "VO_Manifest_NEW_HI03H11_L01_S03.xlsx")

# lines whose words no longer match the screen - fix the script before recording (QA 2026-12-16)
NOTES = {
    "vo_g1_prompt": "QA: says «सीपी» but the screen shows plain cards - confirm the wording before recording",
    "vo_g6_prompt": "QA: says «सीपी» but the screen shows boxes (heading: «डिब्बे») - confirm the wording before recording",
    "vo_g6_hint1": "QA: says «सीपी» but the screen shows boxes - confirm the wording before recording",
    "vo_rev_g6_battakh": "QA: says «सीपी» but the screen shows boxes - confirm the wording before recording",
    "vo_rev_g6_batti": "QA: says «सीपी» but the screen shows boxes - confirm the wording before recording",
    "vo_rev_g6_ullu": "QA: says «सीपी» but the screen shows boxes - confirm the wording before recording",
    "vo_rev_g6_pilla": "QA: says «सीपी» but the screen shows boxes - confirm the wording before recording",
    "vo_g7_prompt": "QA: ends «खाली जगह में डालिए» but G7/G8 are tap-only now - confirm the wording before recording",
}


def kind(path):
    """[s03-vo-kind] 2026-12-16: the robotic placeholder is the Kalpana voice gen_vo.py makes - 16 kHz mono WAV. The
    lesson's own voice (the 24 kHz clips, the narrator the user supplied) is also stored as WAV-in-.ogg, so the file
    type alone does not tell them apart: the sample rate does."""
    import wave
    if not os.path.exists(path):
        return "missing"
    head = open(path, "rb").read(64)
    if head[:4] == b"OggS":
        return "recorded"
    try:
        with wave.open(path, "rb") as w:
            return "robotic" if w.getframerate() == 16000 else "recorded"
    except Exception:
        return "robotic"


def main():
    rows = base.collect_rows()
    todo, done = [], []
    for _, cid, text, where, d in rows:
        if cid.startswith("runner/"):
            rel = "assets/MatraRunner/voice/%s.ogg" % cid.split("/", 1)[1]
        else:
            rel = "assets/Audio/%s.ogg" % cid
        k = kind(os.path.join(ROOT, rel))
        (done if k == "recorded" else todo).append((cid, rel, text, where, d, k))

    wb = Workbook(); ws = wb.active; ws.title = "To record"
    head = ["S.No", "Audio ID", "File to deliver", "Hindi script (spoken exactly)", "Plays on",
            "Placeholder length (s)", "Notes"]
    ws.append(head)
    thin = Side(style="thin", color="FFBFBFBF"); box = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c in ws[1]:
        c.font = Font(name="Arial", size=11, bold=True, color="FFFFFFFF")
        c.fill = PatternFill("solid", fgColor="FF1F4E79")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = box
    ws.row_dimensions[1].height = 30
    warn = PatternFill("solid", fgColor="FFFFF2CC")
    for n, (cid, rel, text, where, d, k) in enumerate(todo, 1):
        note = NOTES.get(cid, "")
        if k == "missing":
            note = ("FILE MISSING. " + note).strip()
        ws.append([n, cid, rel, text, where, d if k != "missing" else None, note])
        r = ws.max_row
        for col, (h, wrap, font) in enumerate([("center", False, Font(name="Arial", size=10)),
                                               ("left", False, Font(name="Arial", size=10)),
                                               ("left", False, Font(name="Arial", size=9, color="FF555555")),
                                               ("left", True, Font(name="Nirmala UI", size=11)),
                                               ("left", True, Font(name="Arial", size=10)),
                                               ("center", False, Font(name="Arial", size=10)),
                                               ("left", True, Font(name="Arial", size=10, color="FF9C5700"))], 1):
            c = ws.cell(r, col)
            c.alignment = Alignment(horizontal=h, vertical="center", wrap_text=wrap)
            c.font = font; c.border = box
            if note:
                c.fill = warn
        ws.cell(r, 6).number_format = "0.00"
    for col, w in zip("ABCDEFG", (7, 26, 40, 66, 32, 13, 44)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:G%d" % ws.max_row

    sm = wb.create_sheet("Summary")
    lesson = [t for t in todo if not t[0].startswith("runner/")]
    runner = [t for t in todo if t[0].startswith("runner/")]
    for line in [
        ("Lesson HI03H11_L01_S03 · VO still to record", ""),
        ("Clips the game plays", len(rows)),
        ("Still robotic placeholder (to record)", sum(1 for t in todo if t[5] == "robotic")),
        ("   lesson screens (assets/Audio)", len(lesson)),
        ("   runner game (assets/MatraRunner/voice)", len(runner)),
        ("Missing files", sum(1 for t in todo if t[5] == "missing")),
        ("Already a real recording (not listed)", len(done)),
        ("Lines to check before recording (yellow rows)", sum(1 for t in todo if t[0] in NOTES)),
        ("", ""),
        ("Delivery", "one .ogg per row, named exactly as «File to deliver»; the script is spoken exactly as written"),
    ]:
        sm.append(list(line))
    sm.column_dimensions["A"].width = 46; sm.column_dimensions["B"].width = 90
    sm["A1"].font = Font(name="Arial", size=12, bold=True)
    wb.save(OUT)
    print("wrote", OUT, "-", len(todo), "to record (lesson %d, runner %d);" % (len(lesson), len(runner)),
          "already recorded:", [t[0] for t in done] or "none")


if __name__ == "__main__":
    main()
