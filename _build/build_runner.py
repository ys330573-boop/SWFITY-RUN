# -*- coding: utf-8 -*-
"""Fold the hand-off's runner game (HI02H11_L02_S02 «मात्रा रनर», its slide 19: MG1 · MINI_GAME) into this lesson.

The sources in _build/runner/ are copied UNCHANGED from the hand-off (CodeWithPiyush0/HI02H11_L02_S02_DEV_HANDOFF,
4_ENGINE/train_modules.js and train_styles.css), so every fix and behaviour it carries comes with it. This file
applies the only changes this lesson needs, each one asserted so a changed source fails the build loudly:

  · the words: two levels, the SME's two word-pair tables (deck slides 19 and 20), the द्वित्व word is the right
    portal and its look-alike the wrong one (was: छोटी उ / बड़ी ऊ word pools and a same-word matra-swap pair)
  · the goal is a wooden board «एक जैसे जुड़े अक्षर वाले शब्द पकड़िए।» that comes down only while that line is spoken
  · after a miss, the word cards light their द्वित्व cluster (was the ु / ू matra) - the hand-off's r134
  · this engine has no newVoEpoch(); the lesson music steps out on the game's page (hand-off r99)
"""
import hashlib, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, "runner")


def _read(name):
    return open(os.path.join(SRC, name), encoding="utf-8").read()


def _sub(text, old, new, count=1, what=""):
    n = text.count(old)
    if n != count:
        raise SystemExit("runner patch '%s': anchor found %d times (want %d): %r" % (what, n, count, old[:80]))
    return text.replace(old, new)


def runner_js(rc):
    js = _read("runner_embed.js")
    # 1 · the word bank -> the SME's two pair tables
    a = js.index('const U  = "\\u0941";')
    b = js.index("const ONLY_UU = ")
    b = js.index("\n", b) + 1
    pairs = [[[w, i, x, j] for (w, i, x, j) in lv] for lv in rc.LEVEL_PAIRS]
    js = js[:a] + (
        '/* [s03] द्वित्व व्यंजन. The two levels are the SME\'s two word-pair tables (review deck slides 19 and 20):\n'
        '   [द्वित्व word, its id, the look-alike word, its id]. U / UU now name the two levels, so every place the\n'
        '   game asks "which target is this" still works unchanged. */\n'
        'const U  = "L1";\n'
        'const UU = "L2";\n'
        "const LEVEL_PAIRS = " + json.dumps(pairs, ensure_ascii=False) + ";\n"
        "const LEVEL_IDS = [].concat.apply([], LEVEL_PAIRS.map(lv => [].concat.apply([], lv.map(p => [p[1], p[3]]))));\n"
        "/* the cluster that makes a word द्वित्व: a consonant, the virama, the same consonant (and its matra) */\n"
        "const DV_RE = /([\\u0915-\\u0939\\u0958-\\u095F])\\u094D\\1[\\u093E-\\u094C\\u0902\\u0901]?/;\n"
        "/* the goal board's line: [the highlighted words, the rest] */\n"
        "const DV_BOARD = " + json.dumps(rc.GOAL_BOARD, ensure_ascii=False) + ";\n"
        "const DV_BOARD2 = " + json.dumps(getattr(rc, "GOAL_BOARD_L2", rc.GOAL_BOARD), ensure_ascii=False) + ";   /* [s03-mg-l2board] level 2 */\n"
        "/* [s03-l2pics] user 2026-12-14: on the SECOND table (level 2) the cards show the words' PICTURES; after a\n"
        "   wrong portal the text comes - on that pair once chosen, and on the same pair when it comes back. */\n"
        "const S03_L2PIC = {};\n"
        "LEVEL_PAIRS[1].forEach(p => [p[1], p[3]].forEach(id => { const im = new Image();\n"
        "  im.src = (window.S03_STAMP || (u => u))('assets/Images/rn_' + id + '.png'); S03_L2PIC[id] = im; }));\n"
        "function S03_RPIC(g, w){\n"
        "  if(!g || g.target !== UU || (g.err || 0) >= 1) return null;\n"
        "  if(g.done && g.chosenLane !== g.okLane) return null;\n"
        "  const im = S03_L2PIC[w.id]; return (im && im.complete && im.naturalWidth) ? im : null;\n"
        "}\n"
    ) + js[b:]
    # 2 · the spoken lines
    a = js.index("const LINES = {")
    b = js.index("};", a) + 2
    js = js[:a] + "const LINES = " + json.dumps(rc.LINES, ensure_ascii=False, indent=1) + ";" + js[b:]
    # 3 · the levels: one per table, as many portals as the table has pairs
    a = js.index("const LEVELS = [")
    b = js.index("];", a) + 2
    js = js[:a] + (
        "const LEVELS = [\n"
        '  {name:"1", target:U,  gates:%d, speed:0.155, easy:true },\n'
        '  {name:"2", target:UU, gates:%d, speed:0.170, easy:true }\n'
        "];" % (len(rc.LEVEL_PAIRS[0]), len(rc.LEVEL_PAIRS[1]))) + js[b:]
    # 4 · the clips it decodes at boot
    a = js.index("const ids = Object.keys(LINES).concat(POOL_U.map")
    b = js.index(";", js.index("NO_TWIN.indexOf", a)) + 1
    js = js[:a] + "const ids = Object.keys(LINES).concat(LEVEL_IDS);   /* [s03] every word of both tables */" + js[b:]
    # 5 · a pair of portals: the next unused pair of this level's table
    a = js.index("function makeGateWords(target){")
    b = js.index("\n}\n", a) + 3
    js = js[:a] + (
        "function makeGateWords(target){\n"
        "  /* [s03] every pair of the level's table until it is caught, in a fresh order. Not 'not yet shown':\n"
        "     a missed pair comes back through repeatQuestion(), which puts it on the pair of portals already\n"
        "     waiting - so the pair that was waiting there must come round again later, or it is never asked\n"
        "     (with the hand-off's large random pools that loss never showed; with a fixed table of 7 it does) */\n"
        "  const lv = LEVEL_PAIRS[target === UU ? 1 : 0];\n"
        "  const lvi = target === UU ? 1 : 0;\n"
        "  const caught = G.caught.filter(c => c.lv === lvi).map(c => c.t);\n"
        "  const waiting = G.gates.filter(g => !g.done).map(g => (g.words.find(w => w.ok) || {}).id);\n"
        "  const open = lv.filter(p => caught.indexOf(p[0]) < 0 && waiting.indexOf(p[1]) < 0);\n"
        "  const free = open.filter(p => G.usedWords.indexOf(p[1]) < 0);\n"
        "  const src = free.length ? free : (open.length ? open : lv);\n"
        "  const p = src[Math.floor(Math.random()*src.length)];\n"
        "  G.usedWords.push(p[1]);\n"
        "  const set = [{t:p[0], id:p[1], ok:true},{t:p[2], id:p[3], ok:false}];\n"
        "  if(Math.random()<0.5) set.reverse();\n"
        "  return set;\n"
        "}\n") + js[b:]
    # the swapped-matra twin pair (फूल / फुल) has no द्वित्व counterpart: the tables are the content
    a = js.index("function makePairWords(target){")
    b = js.index("\n}\n", a) + 3
    js = js[:a] + "/* [s03] makePairWords (the same word with its matra swapped) is not used: every pair is the SME's */\n" + js[b:]
    js = _sub(js, "  const words = q >= L.gates - 2 ? makePairWords(G.target) : makeGateWords(G.target);",
              "  const words = makeGateWords(G.target);   /* [s03] every pair is from the SME's table - no swapped-matra twin */",
              what="spawnGate words")
    # 6 · the medallion
    js = _sub(js, '  chip.className = "matra " + (isU?"u":"uu");\n'
                  '  chip.innerHTML = "<em>"+(isU?"उ":"ऊ")+"</em><span>"+(isU?U:UU)+"</span>";',
              '  chip.className = "matra dv " + (isU?"u":"uu");\n'
              '  /* [s03] a wooden board with the goal line, not the round medallion */\n'
              '  chip.innerHTML = "<i class=\\"dv-leaf\\">🌿</i><em><b>" + (isU ? DV_BOARD : DV_BOARD2)[0] + "</b>" + (isU ? DV_BOARD : DV_BOARD2)[1] + "</em><i class=\\"dv-flower\\">🌼</i>";',
              what="medallion")
    # 6b · the board comes down only while the goal line is spoken, then goes back up
    js = _sub(js, '''function chipIn(target){
  const h = document.getElementById("hang"); if(!h) return;
  setGoal(target);
  h.classList.remove("out", "in"); void h.offsetWidth; h.classList.add("in");
}
function chipOut(){
  const h = document.getElementById("hang"); if(!h) return;
  h.classList.remove("in", "out"); void h.offsetWidth; h.classList.add("out");
}''', '''/* [s03] the goal board does not hang through the level: it comes down when the goal line starts,
   and goes back up when the line ends (dvBoard, driven from VOICE). chipIn only sets its text. */
function chipIn(target){ setGoal(target); }
function chipOut(){ dvBoard(false); }
let DV_UP = true, DV_T = 0;
function dvBoard(down, holdMs){
  const h = document.getElementById("hang"); if(!h) return;
  clearTimeout(DV_T);
  if(down){
    if(holdMs) DV_T = setTimeout(function(){ dvBoard(false); }, holdMs);
    if(!DV_UP) return;
    DV_UP = false; setGoal();
    h.classList.remove("out", "in"); void h.offsetWidth; h.classList.add("in");
  } else {
    if(DV_UP) return;
    DV_UP = true;
    h.classList.remove("in", "out"); void h.offsetWidth; h.classList.add("out");
  }
}
const DV_IS_GOAL = function(id){ return id === "goal_u" || id === "goal_uu"; };''', what="board in/out")
    js = _sub(js, "    if(this.mode < 2){ if(gate) gate.heard = true; return; }",
              "    if(this.mode < 2){ if(gate) gate.heard = true; if(DV_IS_GOAL(id)) dvBoard(true, 3800); return; }   /* [s03] muted: the board alone */",
              what="board when muted")
    js = _sub(js, "      if(it.onStart){ try{ it.onStart(); }catch(e){} }     /* [r115] e.g. light the orb being read */",
              "      if(it.onStart){ try{ it.onStart(); }catch(e){} }     /* [r115] e.g. light the orb being read */\n"
              "      if(DV_IS_GOAL(it.id)) dvBoard(true);                 /* [s03] the goal board comes down with its line */",
              what="board on goal start")
    js = _sub(js, "      if(fired || tok !== this.tok) return; fired = true;\n",
              "      if(fired || tok !== this.tok) return; fired = true;\n"
              "      if(DV_IS_GOAL(it.id)) DV_T = setTimeout(function(){ dvBoard(false); }, 700);   /* [s03] and goes up after it */\n",
              what="board on goal end")
    js = _sub(js, "    const cut = this.queue.concat(this.cur ? [this.cur] : []);\n",
              "    const cut = this.queue.concat(this.cur ? [this.cur] : []);\n"
              "    if(this.cur && DV_IS_GOAL(this.cur.id)) dvBoard(false);   /* [s03] a cut goal line takes its board away */\n",
              what="board on clear")
    js = _sub(js, '  const t = G.target===U ? "उ ( ु )" : "ऊ ( ू )";', '  const t = "द्वित्व व्यंजन";', what="over tip")
    # 7 · after a miss, light the द्वित्व cluster of each card (the hand-off's r134 lit the ु / ू)
    a = js.index("  if((g.err || 0) >= 1){\n    const by = ccy + (asc - desc)/2, left = ccx - tw/2;")
    b = js.index("\n  }\n", js.index("ctx.restore();", a)) + 4
    js = js[:a] + (
        "  if((g.err || 0) >= 1){\n"
        "    /* [s03] from the first mistake on, the द्वित्व cluster (त्ता, ल्ली, म्म ...) is drawn again in the highlight\n"
        "       orange, clipped to its own advance; the look-alike word has none and stays as it is */\n"
        "    const by = ccy + (asc - desc)/2, left = ccx - tw/2;\n"
        "    const mt = DV_RE.exec(w.t);\n"
        "    if(mt){\n"
        "      const x0 = left + ctx.measureText(w.t.slice(0, mt.index)).width - fs*0.04;\n"
        "      const x1 = left + ctx.measureText(w.t.slice(0, mt.index + mt[0].length)).width + fs*0.04;\n"
        "      ctx.save();\n"
        "      ctx.beginPath(); ctx.rect(x0, ccy - ch/2, x1 - x0, ch); ctx.clip();\n"
        "      ctx.fillStyle = \"#FF8A00\";\n"
        "      ctx.fillText(w.t, ccx, by);\n"
        "      ctx.restore();\n"
        "    }\n"
        "  }\n") + js[b:]
    # 7b · [s03-l2pics] user 2026-12-14: level 2's cards show the PICTURE (a taller, squarer card); after a wrong
    #      portal - on that pair once chosen, and when it comes back - the text again (S03_RPIC decides)
    js = _sub(js, "  const padX = H0*0.62, ch = H0*1.85;",
        "  const _pic = S03_RPIC(g, w);                         /* [s03-l2pics] level 2: the picture, until a mistake */\n"
        "  const padX = H0*0.62, ch = _pic ? H0*3.3 : H0*1.85;", what="l2 pic size")
    js = _sub(js, "  const cw = Math.max(tw + padX*2, ch*1.25);",
        "  const cw = _pic ? ch*1.12 : Math.max(tw + padX*2, ch*1.25);", what="l2 pic width")
    js = _sub(js, '  ctx.fillStyle = "#5a2a08";\n  ctx.fillText(w.t, ccx, ccy + (asc - desc)/2);',
        '  if(_pic){                                             /* [s03-l2pics] the picture on the cream face */\n'
        '    const iw = cw - bw*2 - ch*0.14, ih = ch - bw*2 - ch*0.14, k = Math.min(iw / _pic.naturalWidth, ih / _pic.naturalHeight);\n'
        '    ctx.drawImage(_pic, ccx - _pic.naturalWidth*k/2, ccy - _pic.naturalHeight*k/2, _pic.naturalWidth*k, _pic.naturalHeight*k);\n'
        '  } else {\n'
        '  ctx.fillStyle = "#5a2a08";\n  ctx.fillText(w.t, ccx, ccy + (asc - desc)/2);\n'
        '  }', what="l2 pic draw")
    # 8 · Level 2, 2nd hint (user, 2026-12-11): after the SECOND mistake on a pair, each word's picture appears
    #     with it - a tile in the card's own frame above the word. The picture is assets/Images/obj_<id>.png,
    #     loaded the first time it is needed; if the file is not there yet, the tile shows the word's emoji.
    js = _sub(js, "  /* the wrong one she took goes dull */\n  if(chosen && !w.ok){",
        "  /* [s03-pic-hint] Level 2, 2nd hint: the word's picture in a tile above its card */\n"
        "  /* [s03-l2-textpic] user 2026-12-14: from the FIRST mistake (and on the pair just chosen wrongly) the text comes WITH its picture */\n"
        "  if(g.target === UU && ((g.err || 0) >= 1 || (g.done && g.chosenLane !== g.okLane))) drawPicHint(w, ccx, ccy, ch, rr, bw);\n"
        "  /* the wrong one she took goes dull */\n  if(chosen && !w.ok){", what="pic hint call")
    emoji = json.dumps(rc.PIC_EMOJI, ensure_ascii=False)
    js = _sub(js, "function drawOrb(g, i, img, p, y){",
        "/* [s03-pic-hint] the pictures for the 2nd hint (Level 2). Loaded on first use; a missing file -> its emoji */\n"
        "const PIC_EMOJI = " + emoji + ";\n"
        "const PIC_IMG = {};\n"
        "function picFor(id){\n"
        "  let e = PIC_IMG[id];\n"
        "  if(!e){ e = PIC_IMG[id] = { ok:false, bad:false, im:new Image() };\n"
        "    e.im.onload = () => { e.ok = true; }; e.im.onerror = () => { e.bad = true; };\n"
        "    e.im.src = (window.S03_STAMP || (u => u))(\"assets/Images/rn_\" + id + \".png\"); }   /* [s03-l2-textpic] the level-2 art, all 12 */\n"
        "  return e;\n"
        "}\n"
        "function drawPicHint(w, ccx, ccy, ch, rr, bw){\n"
        "  const ts = ch*1.55, gap = ch*0.14, tcy = ccy - ch/2 - gap - ts/2;\n"
        "  ctx.save();\n"
        "  ctx.shadowColor = \"rgba(70,35,5,.35)\"; ctx.shadowBlur = ch*0.18; ctx.shadowOffsetY = ch*0.06;\n"
        "  roundRect(ccx - ts/2, tcy - ts/2, ts, ts, rr);\n"
        "  const fg = ctx.createLinearGradient(0, tcy - ts/2, 0, tcy + ts/2);\n"
        "  fg.addColorStop(0, \"#f2a85a\"); fg.addColorStop(1, \"#d9823a\");\n"
        "  ctx.fillStyle = fg; ctx.fill();\n"
        "  ctx.restore();\n"
        "  ctx.lineWidth = Math.max(1, bw*0.28); ctx.strokeStyle = \"#8f4f1c\";\n"
        "  roundRect(ccx - ts/2, tcy - ts/2, ts, ts, rr); ctx.stroke();\n"
        "  roundRect(ccx - ts/2 + bw, tcy - ts/2 + bw, ts - bw*2, ts - bw*2, rr*0.7);\n"
        "  ctx.fillStyle = \"#fffaf0\"; ctx.fill();\n"
        "  /* the little stalk that joins the tile to its card */\n"
        "  ctx.fillStyle = \"#d9823a\"; ctx.fillRect(ccx - bw*0.6, tcy + ts/2 - 1, bw*1.2, gap + 2);\n"
        "  const e = picFor(w.id), inner = ts - bw*2 - ts*0.12;\n"
        "  if(e.ok){\n"
        "    const k = Math.min(inner / e.im.width, inner / e.im.height), dw = e.im.width*k, dh = e.im.height*k;\n"
        "    ctx.drawImage(e.im, ccx - dw/2, tcy - dh/2, dw, dh);\n"
        "  } else if(e.bad && PIC_EMOJI[w.id]){\n"
        "    ctx.save(); ctx.textAlign = \"center\"; ctx.textBaseline = \"middle\";\n"
        "    ctx.font = (inner*0.78) + 'px \"Segoe UI Emoji\",\"Noto Color Emoji\",\"Apple Color Emoji\",sans-serif';\n"
        "    ctx.fillText(PIC_EMOJI[w.id], ccx, tcy + inner*0.04); ctx.restore();\n"
        "  }\n"
        "}\n"
        "function drawOrb(g, i, img, p, y){", what="pic hint fn")
    for gone in ("POOL_U", "POOL_UU", "ONLY_U", "hasUU("):
        if gone in js.replace("// ", ""):
            left = [l for l in js.splitlines() if gone in l and not l.strip().startswith(("/*", "*", "//"))]
            if left:
                raise SystemExit("runner: %s still referenced: %s" % (gone, left[:2]))
    return js


def minigame_js():
    js = _read("runner_minigame.js")
    js = _sub(js, "      newVoEpoch();\n",
              '      if(typeof newVoEpoch === "function") newVoEpoch();   /* [s03] the hand-off engine\'s; this one has none */\n',
              what="newVoEpoch")
    # the lesson's music steps out for the game (it has its own) and comes back after it - the hand-off's r99
    js = _sub(js, "      document.body.appendChild(root);\n",
              "      document.body.appendChild(root);\n"
              '      if(typeof bgmUpdate === "function") bgmUpdate();   /* [s03] the lesson music fades out on this page */\n',
              what="bgm out")
    js = _sub(js, "        if(root && root.parentNode) root.parentNode.removeChild(root);\n",
              "        if(root && root.parentNode) root.parentNode.removeChild(root);\n"
              '        if(typeof bgmUpdate === "function") setTimeout(bgmUpdate, 0);   /* [s03] ...and back */\n',
              what="bgm back")
    # The hand-off's lesson moves on BY ITSELF from page 6 (setNavActive -> _autoAdvance, which calls the
    # button's own handler 80 + 420 ms later and hides आगे). This engine has no auto-advance, and its
    # आगे sits UNDER the full-screen game (z 10 vs 2147483000), so without this the win card - or the
    # 6-minute safety timer - would leave the child on a screen with nothing to press.
    js = _sub(js, "        setNavActive(true);          /* from page 6 on, this is what carries the lesson onward */\n",
              "        setNavActive(true);          /* from page 6 on, this is what carries the lesson onward */\n"
              "        /* [s03] ...and here it carries it on by itself, as the hand-off's _autoAdvance does */\n"
              "        setTimeout(()=>{\n"
              "          if(CARD.slides[state.idx] !== slide) return;   /* already moved on (dev nav) */\n"
              "          const go = $(\"navBtn\").onclick;\n"
              "          if(typeof go === \"function\") go.call($(\"navBtn\"));\n"
              "        }, 500);\n",
              what="auto-advance")
    return js


def stamp(html):
    mr = os.path.join(ROOT, "assets", "MatraRunner")
    aud = os.path.join(ROOT, "assets", "Audio")
    h = hashlib.sha1()
    files = [os.path.join(mr, "voice", f) for f in sorted(os.listdir(os.path.join(mr, "voice"))) if f.endswith(".ogg")]
    files += [os.path.join(mr, "bgm_game.ogg"), os.path.join(aud, "sfx_fb_correct.ogg"),
              os.path.join(aud, "sfx_fb_incorrect.ogg")]
    for f in files:
        if not os.path.exists(f):
            raise SystemExit("runner: missing " + f)
        h.update(os.path.basename(f).encode("utf-8")); h.update(open(f, "rb").read())
    html = html.replace("__MR_AUDIO_V_STAMP__", h.hexdigest()[:12])
    a = hashlib.sha1()
    for f in sorted(os.listdir(mr)):
        p = os.path.join(mr, f)
        if os.path.isfile(p):
            a.update(f.encode("utf-8")); a.update(open(p, "rb").read())
    if "__MR_ART_V_STAMP__" not in html:
        raise SystemExit("runner: art stamp placeholder missing")
    html = html.replace("__MR_ART_V_STAMP__", a.hexdigest()[:12])
    src = _read("runner_embed.js")
    art = sorted(set(re.findall(r'\[\s*\\?"([\w.-]+\.webp)\\?"\s*,\s*\d+\s*\]', src) +
                     re.findall(r'"--mr-ui-[\w-]+"\s*:\s*"([\w.-]+\.webp)"', src) + ["panel3.webp"]))
    art = [f for f in art if os.path.isfile(os.path.join(mr, f))]
    if html.count("__MR_ART_LIST__") != 1 or len(art) < 20:
        raise SystemExit("runner warm-up list: placeholder %d, %d files" % (html.count("__MR_ART_LIST__"), len(art)))
    html = html.replace("__MR_ART_LIST__", ",".join(art))
    # [s03-preload] the voice lines and the level-2 pictures for the warm-up (runner_warm.js)
    voice = sorted(f for f in os.listdir(os.path.join(mr, "voice")) if f.endswith(".ogg"))
    rn = sorted(f for f in os.listdir(os.path.join(ROOT, "assets", "Images")) if f.startswith("rn_") and f.endswith(".png"))
    for ph, lst in (("__MR_VOICE_LIST__", voice), ("__MR_RN_LIST__", rn)):
        if html.count(ph) != 1:
            raise SystemExit("runner warm-up: placeholder %s x%d" % (ph, html.count(ph)))
        html = html.replace(ph, ",".join(lst))
    return html, len(art)


def css():
    return (_read("runner_frame.css") + "\n" + _read("runner_embed.css") + "\n"
            "/* [s03] the medallion carries a word, «द्वित्व», not a single sign */\n"
            ".mr-root .matra.dv em{font-size:var(--mr-badge-dv, .78em);letter-spacing:-.01em;white-space:nowrap}\n" + _GOAL_BOARD_CSS)


# [s03] THE GOAL BOARD (variation 1 of _preview/runner_banner_variations.html): a wide wooden board on two
# ropes, cream face, the key words orange, a leaf and a flower. It drops in with a swing while the goal line
# is spoken and is pulled back up after it (dvBoard in the runner's JS). The round medallion art is not used.
_GOAL_BOARD_CSS = """
.mr-root .hang .rope,.mr-root .hang .rope-ring{display:none}
.mr-root .hang .hang-sw{animation:dvSway 3.2s ease-in-out infinite}
.mr-root .hang.in{animation:dvIn 1.1s cubic-bezier(.3,1.45,.5,1) both}
.mr-root .hang.out{animation:hangOut .55s cubic-bezier(.55,0,.8,.2) both}
.mr-root .hang .matra.dv{position:relative;width:auto;height:auto;margin-top:2.1em;font-size:1.45em;
  padding:.42em 1.25em .48em;white-space:nowrap;color:#4A2511;
  background:linear-gradient(180deg,#FFF6E2,#F6E3BF);border:.32em solid #C07A35;border-radius:.5em;
  box-shadow:inset 0 0 0 .07em #8F4F1C,0 0 0 .07em #8F4F1C,0 .3em .5em rgba(60,25,5,.45);filter:none}
.mr-root .hang .matra.dv em{font-family:"Baloo 2",var(--font, sans-serif);font-size:1em;font-weight:800;line-height:1.25;letter-spacing:0}
.mr-root .hang .matra.dv em b{color:#E8590C;font-weight:800}
.mr-root .hang .matra.dv::before,.mr-root .hang .matra.dv::after{content:"";position:absolute;top:-2.5em;width:.16em;height:2.2em;
  border-radius:.08em;background:repeating-linear-gradient(160deg,#C9A36A 0 .14em,#8C6A3A .14em .26em);
  box-shadow:0 0 0 .02em #6b4a22}
.mr-root .hang .matra.dv::before{left:22%}
.mr-root .hang .matra.dv::after{right:22%}
.mr-root .hang .matra.dv i.dv-leaf,.mr-root .hang .matra.dv i.dv-flower{position:absolute;font-style:normal;font-size:.95em;line-height:1}
.mr-root .hang .matra.dv i.dv-leaf{left:-.55em;top:-.6em;transform:rotate(-20deg)}
.mr-root .hang .matra.dv i.dv-flower{right:-.5em;bottom:-.55em}
@keyframes dvIn{0%{transform:translate(-50%,-110%)}60%{transform:translate(-50%,4%)}100%{transform:translate(-50%,0)}}
@keyframes dvSway{0%,100%{transform:rotate(-1.6deg)}50%{transform:rotate(1.6deg)}}
@media (prefers-reduced-motion:reduce){.mr-root .hang .hang-sw{animation:none}}
"""



def js_all(rc):
    code = runner_js(rc) + "\n" + minigame_js() + "\n" + _read("runner_warm.js") + "\n"
    for bad in ("</script", "</style"):
        if bad in code.lower():
            raise SystemExit("runner: a literal %s would end the page's script early" % bad)
    return code
