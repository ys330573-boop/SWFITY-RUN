# -*- coding: utf-8 -*-
"""[s03-ref] HI03H11_L01_S01's layout, cover animation and QA behaviour, folded into the build (called by build.py).

Reference: github.com/Prashantkumar12345678/Bindu-aur-Chandrabindu @2c13779, HI03H11_L01_S01/index.html.
  ref_s01/fln_kit.css, fln_kit.js   the reference's FLN animation kit (cover stars, tap-to-burst), vendored unchanged
  ref_s01/ref_layer.css, .js        the layout (cover card, blue box, thumbnail / picture / option boxes, 36 px line,
                                    page backgrounds), the read-along, the Play pop, the grey आगे while a line plays,
                                    the dev «16:9» mask - written for this engine's classes
  word_times.json                   each clip's word timings (gen_word_times.py), put in the card as word_times
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "ref_s01")


def _read(name):
    s = open(os.path.join(D, name), encoding="utf-8").read()
    for bad in ("</script", "</style"):
        if bad in s.lower():
            raise SystemExit("ref_port: %s contains %s" % (name, bad))
    return s


def css():
    return _read("fln_kit.css") + "\n" + _read("ref_layer.css")


def word_times():
    p = os.path.join(HERE, "word_times.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def asset_versions():
    """{"Audio/vo_x.ogg": "<10 hex>", "Images/obj_y.png": ...} - a hash of each file's bytes"""
    import hashlib
    root = os.path.join(os.path.dirname(HERE), "assets")
    out = {}
    for sub in ("Audio", "Images"):
        d = os.path.join(root, sub)
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if os.path.isfile(p):
                out[sub + "/" + f] = hashlib.sha1(open(p, "rb").read()).hexdigest()[:10]
    return out


def apply(html, patch):
    """patch(old, new) is build.py's asserted replace; returns nothing - build.py holds the html."""
    # the sky layer and its glow sit between the cover's background and the end screen's (ref body order)
    patch('<div class="start-bg" aria-hidden="true"></div>\n',
          '<div class="start-bg" aria-hidden="true"></div>\n'
          '<div class="sg-glow" aria-hidden="true"></div>\n'
          '<div class="sg-sky"  aria-hidden="true"></div>\n')
    # the kit and the layer run after the engine has booted (they hook play / stopAudio / mountSlide)
    patch("\nboot();\n",
          "\nboot();\n" + _read("fln_kit.js") + "\n" + _read("ref_layer.js") + "\n")
    # say(): a page's chain dies with the page. Its 9 s net ran the OLD page's next line after a jump - the
    # «voice of another screen» heard when stepping through with ?dev=1 (G10's line on MG1, G9's on the cover)
    patch("  function say(src, next){\n    let done = false;\n    const go = () => { if(done) return; done = true; if(next) next(); };",
          "  function say(src, next){\n    let done = false;\n"
          "    const _mine = state.mountSeq;   /* [s03-ref] the page this line belongs to */\n"
          "    const go = () => { if(done) return; done = true; if(_mine !== state.mountSeq) return; if(next) next(); };")
    patch("function mountSlide(idx){\n  state.idx = idx;",
          "function mountSlide(idx){\n  state.mountSeq = (state.mountSeq || 0) + 1;   /* [s03-ref] see say() */\n  state.idx = idx;")
    # ...and the timer chains that start a line or arm a page's hints without going through say(): each stops when its
    # page is left (G3's prompt was heard on G4 after a quick ▶ ▶; a left page's hints.arm() armed its hints on the next)
    patch("        let k = 0;\n        (function popNext(){\n          if(k >= train.coaches.length){",
          "        let k = 0; const _seqTT = state.mountSeq;   /* [s03-ref] */\n        (function popNext(){\n"
          "          if(_seqTT !== state.mountSeq) return;\n          if(k >= train.coaches.length){")
    patch("        let i = 0;\n        (function pop(){\n          if(i >= tiles.length){",
          "        let i = 0; const _seqPC = state.mountSeq;   /* [s03-ref] */\n        (function pop(){\n"
          "          if(_seqPC !== state.mountSeq) return;\n          if(i >= tiles.length){")
    patch("        let i = 0;\n        (function pop(){\n          if(scDone) return;",
          "        let i = 0; const _seqSC = state.mountSeq;   /* [s03-ref] */\n        (function pop(){\n"
          "          if(scDone || _seqSC !== state.mountSeq) return;")
    patch("const later = (ms, fn)=> setTimeout(()=>{ if(state.idx === mine && state.demoRunning) fn(); }, ms);",
          "const _seqNM = state.mountSeq, later = (ms, fn)=> setTimeout(()=>{ if(state.idx === mine && state.mountSeq === _seqNM && state.demoRunning) fn(); }, ms);   /* [s03-ref] */")
    # [HI03] user 2026-12-09 «play button ka sfx kyun nahi aa raha jab click karta hai»: the press sound and the gate's
    # whoosh began 16 ms apart and the whoosh buried it - the press sound gets ~0.45 s alone, as in the reference
    patch("      new Promise(resolve=>setTimeout(resolve, document.querySelector(\".sg-card.bb-land\") ? 520 : 0))]);",
          "      new Promise(resolve=>setTimeout(resolve, document.querySelector(\".sg-card.bb-land\") ? 520 : 0)),\n"
          "      new Promise(resolve=>setTimeout(resolve, 450))]);   /* [s03-ref] the Play sound alone first */")
    # [s03-hl-letter] user 2026-12-13 «highlight on the letter, not the matra»: a vowel sign that curls back over the
    # conjunct (the ी of बिल्ली) sits above the headline, where the conjunct has nothing - so everything above the
    # headline stays navy. The headline's top is found on the same raster the engine already draws, and placed on
    # the element through the font's own ascent (--cfTop, used by ref_layer.css)
    patch('          w.style.setProperty("--cfB", (pl + b * k).toFixed(2) + "px");',
          '          w.style.setProperty("--cfB", (pl + b * k).toFixed(2) + "px");\n'
          '          try{   /* [s03-halffull] where the half letter ends and the full one starts (ल्|ल of ल्ल): the full\n'
          '                    letter\'s own advance back from the conjunct\'s end, moved into the blank gap if one is near */\n'
          '            const _hl = w.dataset.cfB.slice(w.dataset.cfA.length), _last = _hl.charAt(_hl.length - 1);\n'
          '            const xm = xb - cx.measureText(_last).width;\n'
          '            const gm = (xm > xa && xm < xb) ? gap(xm) : null;\n'
          '            let m = (gm && gm[0] > a && (gm[0] + gm[1]) / 2 < b) ? (gm[0] + gm[1]) / 2 : xm;\n'
          '            if(m - a < (b - a) * .25) m = a + (b - a) * .45;   /* a fused glyph (त्त): its left part is the half letter */\n'
          '            w.style.setProperty("--cfM", (pl + Math.max(a, Math.min(b, m)) * k).toFixed(2) + "px");\n'
          '          }catch(e){}\n'
          '          try{   /* [s03-hl-letter] */\n'
          '            const cnt = []; let hb = -1, hc = 0;\n'
          '            for(let Y = 0; Y < H; Y++){ let c = 0; for(let X = 0; X < W; X++) if(ink(X, Y)) c++; cnt[Y] = c; if(c > hc){ hc = c; hb = Y; } }\n'
          '            let ht = hb; while(ht > 0 && cnt[ht - 1] > hc * .5) ht--;           // the headline\'s top row\n'
          '            const above = Math.round(fpx * 1.05) - ht;                          // ...in px above the baseline\n'
          '            const mm = cx.measureText(w.textContent), asc = mm.fontBoundingBoxAscent, desc = mm.fontBoundingBoxDescent;\n'
          '            const lhv = parseFloat(cs.lineHeight), lh = isNaN(lhv) ? asc + desc : lhv;\n'
          '            const by = (parseFloat(cs.paddingTop) || 0) + (lh - (asc + desc)) / 2 + asc;   // the element\'s baseline\n'
          '            w.style.setProperty("--cfTop", (by - above - 1).toFixed(2) + "px");\n'
          '          }catch(e){}')
    # [s03-t3] T3's demo step: the word, then its letter, an arrow and the letter pill, on the voice's clock (ref_layer.js)
    patch("""          if(c){
            c.classList.add("is-reading");
            c.classList.remove("wh-seq-hidden-hit", "wh-seq-hidden-not");
            const cat = c.querySelector(".wh-cat"); if(cat) cat.classList.remove("wh-seq-hidden");
            if(d.tokens[s.i].t && pearls[pk]){ pearls[pk++].classList.remove("wh-seq-hidden-on");
              if(typeof sfxPopSoft === "function") sfxPopSoft(); }
          }""",
          """          if(c && window.S03_T3STEP && d.tokens[s.i].cat){   /* [s03-t3] */
            const _pk = (d.tokens[s.i].t && pearls[pk]) ? pk++ : -1;
            window.S03_T3STEP(c, d.tokens[s.i], clip(s.audio), ()=>{ if(_pk >= 0){ pearls[_pk].classList.remove("wh-seq-hidden-on");
              if(typeof sfxPopSoft === "function") sfxPopSoft(); } });
          } else if(c){
            c.classList.add("is-reading");
            c.classList.remove("wh-seq-hidden-hit", "wh-seq-hidden-not");
            const cat = c.querySelector(".wh-cat"); if(cat) cat.classList.remove("wh-seq-hidden");
            if(d.tokens[s.i].t && pearls[pk]){ pearls[pk++].classList.remove("wh-seq-hidden-on");
              if(typeof sfxPopSoft === "function") sfxPopSoft(); }
          }""")
    # [s03-g6-order] user 2026-12-14 «G6: first the boxes, then the panel the words sit in, then the words one by one»
    patch("""      state.revealing = true;
      [...tray.children].forEach(t => t.classList.add("tr-seq-hidden"));
      say(A(slide, "prompt"), ()=>{
        const tiles = [...tray.children];
        let i = 0;
        (function step(){""",
          """      state.revealing = true;
      [...tray.children].forEach(t => t.classList.add("tr-seq-hidden"));
      /* [s03-g6-order] the panel waits until the boxes are in (tsEnter ends ~1.1 s), then rises in */
      tray.classList.add("s03-tray-wait");
      const _trayAt = performance.now() + 1200;
      setTimeout(()=> tray.classList.remove("s03-tray-wait"), 1200);
      say(A(slide, "prompt"), ()=>{
        const tiles = [...tray.children];
        let i = 0;
        const _wait = Math.max(0, _trayAt + 500 - performance.now());   /* the words only after the panel is up */
        setTimeout(()=> step(), _wait);
        function step(){""")
    patch("""          say(clip(t.dataset.audio),
              ()=> setTimeout(step, 160));
        })();
      });
      setTimeout(()=>{ state.revealing = false;
        [...tray.children].forEach(t => t.classList.remove("tr-seq-hidden"));""",
          """          setTimeout(step, 420);   /* [s03-g6-quiet] user 2026-12-16: the cards pop in, NOT naming themselves */
        }
      });
      setTimeout(()=>{ state.revealing = false; tray.classList.remove("s03-tray-wait");
        [...tray.children].forEach(t => t.classList.remove("tr-seq-hidden"));""")
    # [s03-assetv] user 2026-12-14 «T3 says लड्डू but the sentence says गुब्बारा»: the clip WAS re-voiced, but its file name
    # stayed the same and the voice loader fetches with cache:"force-cache" - so a browser that had the old clip kept
    # playing it. Every sound and picture now carries ?v=<a hash of its content>: a changed file is a new address.
    vmap = asset_versions()
    patch("</head>",
          "<script>/* [s03-assetv] content stamps for the lesson's sounds and pictures */\n"
          "window.S03_V = " + json.dumps(vmap, separators=(",", ":")) + ";\n"
          "(function(){ const V = window.S03_V, re = /(^|\\/)assets\\/(Audio|Images)\\/([^?#]+)$/;\n"
          "  window.S03_STAMP = function(u){ try{ const s = String(u), m = s.match(re); if(!m) return u;\n"
          "    const h = V[m[2] + '/' + m[3]]; return h ? s + '?v=' + h : u; }catch(e){ return u; } };\n"
          "  const f = window.fetch; if(f) window.fetch = function(u, o){ return f.call(this, typeof u === 'string' ? window.S03_STAMP(u) : u, o); };\n"
          "})();</script>\n</head>")
    patch('src="assets/Images/${imgKey}.${IMG_EXT}" alt="" `+',
          'src="${(window.S03_STAMP || (u=>u))("assets/Images/" + imgKey + "." + IMG_EXT)}" alt="" `+')
    # [s03-preload] user 2026-12-23 «एसेट्स पहले ही प्रीलोड हो जाएँ, लोडर वही रहे, थोड़ा जल्दी»: the landing's picture warm-up
    # fetched the PLAIN names while every screen asks for the stamped ones (?v=), so each screen downloaded its pictures
    # again as it opened - and the scene / stimulus pictures were not warmed at all. Now: the stamped addresses (the
    # very ones the screens use), scene_img / stim_img too, the two CSS page backgrounds (plain - CSS asks for those),
    # and the Image objects are kept so a fetch in flight is never dropped.
    patch('          if(typeof v === "string" && /^(img|image|image_id|recall_image_id)$/.test(k)',
          '          if(typeof v === "string" && /^(img|image|image_id|recall_image_id|scene_img|stim_img)$/.test(k)   /* [s03-preload] */')
    patch("""    keys.forEach(k => {
      const im = new Image();
      im.src = "assets/Images/" + k + "." + IMG_EXT;
      if(im.decode) im.decode().catch(()=>{});
    });""",
          """    window.__imgWarm = [];   /* [s03-preload] kept: GC can cancel an in-flight fetch */
    const _st = window.S03_STAMP || (u => u);
    [...[...keys].map(k => _st("assets/Images/" + k + "." + IMG_EXT)),
     "assets/Images/bg_sky_watercolor.webp", "assets/Images/bg_g2_meadow.webp"].forEach(src => {
      const im = new Image();
      im.src = src;
      if(im.decode) im.decode().catch(()=>{});
      window.__imgWarm.push(im);
    });""")
    # ...the few sounds no card names (Play, the round whoosh, Next, the confetti, the end) join the audio warm-up
    patch("  warmCardAudio();      // [31x] fetch+DECODE every clip into memory; first-slide clips prioritised",
          "  warmCardAudio();      // [31x] fetch+DECODE every clip into memory; first-slide clips prioritised\n"
          "  try{ (_audioWarmPromise || Promise.resolve()).then(()=> _warmAudioSources(   /* [s03-preload] */\n"
          "    [\"sfx_play\", \"sfx_gate_whoosh\", \"sfx_next\", \"sfx_confetti\", \"sfx_celebrate\", \"sfx_fb_correct\", \"sfx_fb_incorrect\"].map(id => \"assets/Audio/\" + id + \".\" + AUDIO_EXT), 2)); }catch(e){}")
    # ...and the loader's brand beat is a little shorter (1.6 s -> 1 s); the loader itself is unchanged
    patch("    const T0 = performance.now(), MIN_MS = 1600;",
          "    const T0 = performance.now(), MIN_MS = 1000;   /* [s03-preload] was 1600 */")
    # [s03-vo-rec] user 2026-12-14: the recorded VO. The round transitions' headline waits for the line to start in the
    # clip; the engine's numbers were the old kit clips' (guided waited 3.3 s). Measured from the files on every build.
    try:
        from gen_word_times import speech_span
        root = os.path.dirname(HERE)
        cue = {}
        for ph, cid in (("tutorial", "vo_pt_tutorial"), ("guided", "vo_pt_guided"), ("practice", "vo_pt_practice"),
                        ("independent", "vo_pt_independent")):
            p = os.path.join(root, "assets", "Audio", cid + ".ogg")
            try:
                cue[ph] = speech_span(p)[0]
            except Exception:
                cue[ph] = None
        old = {"tutorial": 49, "guided": 3337, "practice": 260, "independent": 1074}
        cue = {k: (v if v is not None else old[k]) for k, v in cue.items()}
        patch("const PHASE_GATE_CUE_MS = { tutorial:49, guided:3337, practice:260, independent:1074 };",
              "const PHASE_GATE_CUE_MS = { tutorial:%d, guided:%d, practice:%d, independent:%d };   /* [s03-vo-rec] measured */"
              % (cue["tutorial"], cue["guided"], cue["practice"], cue["independent"]))
    except ImportError:
        pass
    # [s03-t1-intro] user 2026-12-15: on T1 each card's picture line (vo_t1_i1..4, recorded) plays as the card comes in,
    # THEN the card's own line explains the word and its half letter (the letter lights at its pause, as before)
    patch("""      const speak = (k, next)=>{
        const src = clip(d.cards[k].audio);""",
          """      const speak = (k, next)=>{
        const _done = (speak._intro = speak._intro || {});   /* per visit: speak is made anew on every mount */
        if(d.cards[k].intro && !_done[k]){   /* [s03-t1-intro] the picture's own line first */
          _done[k] = true;
          say(clip(d.cards[k].intro), ()=> later(250, ()=> speak(k, next)));
          return;
        }
        const src = clip(d.cards[k].audio);""")
    # [s03-g6-50] user 2026-12-15 «G6: if even 50% of the card is over the box, the drop counts»: when the point under the
    # finger is not on a box, a sort card (.ts-card) still drops into the box that holds at least half of its area
    patch('    const zone = under?.closest?.(".dd-zone");',
          '    let zone = under?.closest?.(".dd-zone");\n'
          '    if(!zone && window.S03_ZONE50) zone = window.S03_ZONE50(tileEl);   /* [s03-g6-50] */', 2)
    # ?dev=1: the reference's «16:9» mask button; ⌂ reloads the cover clean (it used to show the cover OVER the page,
    # whose voice and timers carried on underneath it)
    patch('  land.onclick = ()=>{ const sg = $("startGate"); if(sg){ sg.classList.remove("hidden"); document.body.classList.add("is-start"); } };',
          '  /* [s03-ref] ⌂ = the cover, freshly: the page underneath (its voice, its timers) does not carry on */\n'
          '  land.onclick = ()=>{ try{ stopAudio(); }catch(e){} const q = new URLSearchParams(location.search); q.delete("slide");\n'
          '    location.href = location.pathname + "?" + q.toString(); };')
    patch("  bar.append(land, first, prev, sel, lbl, next, last);",
          '  /* [HI03] user 2026-12-08 «dev mode mein 16:9 screen chhod kar baaki black, laga bhi sakun aur hata bhi sakun»:\n'
          '     the «16:9» button blacks out everything outside the 16:9 stage; click again to remove. Remembered. */\n'
          '  const mask = mk("16:9", "black out everything outside the 16:9 screen (click again to remove)");\n'
          '  const mv = document.createElement("div"); mv.id = "dev169Mask"; document.body.appendChild(mv);\n'
          '  const setMask = (on)=>{ document.body.classList.toggle("dev-169", on); mask.classList.toggle("on", on);\n'
          '    try{ localStorage.setItem("dev169", on ? "1" : "0"); }catch(e){} };\n'
          '  mask.onclick = ()=> setMask(!document.body.classList.contains("dev-169"));\n'
          '  try{ if(localStorage.getItem("dev169") === "1") setMask(true); }catch(e){}\n'
          "  bar.append(land, first, prev, sel, lbl, next, last, mask);")
