# -*- coding: utf-8 -*-
"""Assemble HI03H11_L01_S03.html: the HI03H11_L01_S02 ("The island") engine + this lesson's card.

    python -I _build/build.py          (from the lesson folder or anywhere)

Inputs:  _build/base_engine_S02.html  the S02 engine, untouched copy
         _build/content.py            the card, written to the SME review deck
         _build/vo_meta.json          measured VO facts (M1 cue, celebration lip-sync track)
Outputs: HI03H11_L01_S03.html, card.json
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import content  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

html = open(os.path.join(HERE, "base_engine_S02.html"), encoding="utf-8").read()
meta = json.load(open(os.path.join(HERE, "vo_meta.json"), encoding="utf-8"))


def patch(old, new, count=1):
    global html
    n = html.count(old)
    if n != count:
        raise SystemExit("patch anchor found %d times (want %d): %r" % (n, count, old[:90]))
    html = html.replace(old, new)


# ------------------------------------------------------------------ the card
card = json.loads(json.dumps(content.CARD, ensure_ascii=False))
for s in card["slides"]:
    if s["id"] == "M1":
        s["data"]["cue_ms"]["forest"] = meta["m1_forest_cue_ms"]

m = re.search(r'<script type="application/json" id="cardData">(.*?)</script>', html, re.S)
s02 = json.loads(m.group(1))
end_anim = s02["end_anim"]
end_anim["vo"] = "vo_cel_prompt"
end_anim["track"] = meta["cel_track"]
card["end_anim"] = end_anim

aud_dir = os.path.join(ROOT, "assets", "Audio")
img_dir = os.path.join(ROOT, "assets", "Images")
audio_ids = sorted(set(content.AUD) | {"vo_pt_tutorial", "vo_pt_guided", "vo_pt_practice", "vo_pt_independent"})
missing = [i for i in audio_ids if not os.path.exists(os.path.join(aud_dir, i + ".ogg"))]
if missing:
    raise SystemExit("missing audio: %s" % missing)
images = sorted(f[:-4] for f in os.listdir(img_dir) if f.endswith(".png"))
card["assets"] = {
    "audio": {i: "assets/Audio/%s.ogg" % i for i in audio_ids},
    "audio_text": dict(sorted(content.AUD.items())),
    "image": {k: "assets/Images/%s.png" % k for k in images},
    "audio_ext": "ogg",
    "img_ext": "png",
}
# every picture the card names must exist (the emoji fallback is for a failed load, not a missing file)
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("img", "scene_img", "stim_img") and v and v not in images:
                raise SystemExit("missing image: %s" % v)
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
walk(card["slides"]); walk(card["landing_hero"])

# [s03-ref] the read-along: each clip's word timings (gen_word_times.py), only for clips the card plays
import ref_port  # noqa: E402
card["word_times"] = {k: v for k, v in ref_port.word_times().items() if k in card["assets"]["audio"]}

card_json = json.dumps(card, ensure_ascii=False)
html = html[:m.start(1)] + card_json.replace("</", "<\\/") + html[m.end(1):]
with open(os.path.join(ROOT, "card.json"), "w", encoding="utf-8") as f:
    json.dump(card, f, ensure_ascii=False, indent=2)

# ------------------------------------------------------------------ the page title (S02 carried a stale one)
html = re.sub(r"<title>.*?</title>", "<title>SwiftPAL · HI03H11_L01_S03 · अक्षर संगम</title>", html, count=1, flags=re.S)

# no favicon file ships: an empty inline icon stops the browser's automatic /favicon.ico request (a console 404)
if 'rel="icon"' not in html:
    patch("<title>SwiftPAL", '<link rel="icon" href="data:,">\n<title>SwiftPAL')

# ------------------------------------------------------------------ NAAM_MEET: the equation chip (T2: ल् + ल = ल्ल)
# [s03-rowline] user 2026-12-15: G3's options बिल्ली / बिली / बल्ली did not sit on one line - each word is alone in its
# card, so the engine ink-centred it on its own, and बिल्ली (its ्ल hangs below the line) went 11px lower. Option words
# (.tr-word) now take the sentence-word rule: one shared baseline, centred on the body of a plain letter (क).
patch("""  const _inRow = (!!_row && _row.querySelectorAll(".ink-glyph").length > 1) || span.classList.contains("wh-txt");""",
      """  const _inRow = (!!_row && _row.querySelectorAll(".ink-glyph").length > 1) || span.classList.contains("wh-txt") || span.classList.contains("tr-word");""")
patch("""  if(span.classList.contains("wh-txt")){
    const _ref = _inkCtx.measureText("क");""",
      """  if(span.classList.contains("wh-txt") || span.classList.contains("tr-word")){   /* [s03-rowline] */
    const _ref = _inkCtx.measureText("क");""")

# [s03-rowline] ...and the real cause: G3's cards pop in with scale(.3 -> 1), and the word was centred while its card
# was still small - the engine divided by the page's --scale only, so a mid-pop card got a wrong shift for good.
# Divide by the box's ACTUAL on-screen scale (its painted height over its layout height) instead.
patch("""  const boxCenter = br.top + br.height/2;
  const inkCenter = baseScreen + ((d - a)/2) * scale;   // screen px
  const dy = (boxCenter - inkCenter) / scale;           // css px to move glyph down""",
      """  const boxCenter = br.top + br.height/2;
  const _rs = (box.offsetHeight > 4) ? (br.height / box.offsetHeight) : scale;   /* [s03-rowline] true scale, mid-animation too */
  const inkCenter = baseScreen + ((d - a)/2) * _rs;     // screen px
  const dy = (boxCenter - inkCenter) / _rs;             // css px to move glyph down""")

patch("""          '<span class="nm-eq nm-eq-solo"><b class="ink-glyph">' + c.cat + "</b></span>" +""",
      """          /* [s03-eq] SME deck p.6: «एक बार आधा ल और एक बार पूरा ल» — the card can show the sum, ल् + ल = ल्ल */
          (c.parts ? '<span class="nm-eq nm-eq-parts"><span class="ink-glyph">' + c.parts[0] + '</span><i>+</i>' +
                     '<span class="ink-glyph">' + c.parts[1] + '</span><i>=</i><b class="ink-glyph">' + c.cat + "</b></span>"
                   : '<span class="nm-eq nm-eq-solo"' + (c.hide_cat ? ' style="display:none"' : '') +   /* [s03-nocat] user 2026-12-11: no «एक त / दो त» pill on T1 */
                     '><b class="ink-glyph">' + c.cat + "</b></span>") +""")

# ------------------------------------------------------------------ TRAIN_TAP: the picture to name (G3)
patch("""        dropZone: false
      });
      state.ownsAudio = true;
      state.replayAudio = ()=> say(A(slide, "prompt"), ()=>{});
      setNavActive(false);
      const wordOf = (i)=> train.coaches[i].body.querySelector(".tr-word");""",
      """        dropZone: false
      });
      /* [s03-stim] SME deck p.11: «दिए गए चित्र के लिए सही शब्द» — the picture sits above the three shells */
      if(d.stim_img || d.stim_emoji){
        const st = document.createElement("div");
        st.className = "tt-stim";
        st.innerHTML = imgOrEmoji(d.stim_img, d.stim_emoji, "tt-simg", "tt-semoji");
        train.wrap.parentNode.insertBefore(st, train.wrap);
        train.wrap.classList.add("tt-has-stim");
      }
      state.ownsAudio = true;
      state.replayAudio = ()=> say(A(slide, "prompt"), ()=>{});
      setNavActive(false);
      const wordOf = (i)=> train.coaches[i].body.querySelector(".tr-word");""")

# ------------------------------------------------------------------ WORD_HUNT: Hint 2 lights the words still to find (G9)
patch("""        hint2: (k, i, done)=>{
          const t = d.tokens[i] || {};
          const c = chips[i]; if(c) c.classList.add("is-reading");""",
      """        hint2: (k, i, done)=>{
          const t = d.tokens[i] || {};
          /* [s03-hl2] SME deck p.17: «Hint 2 — पप्पू, रसगुल्ला शब्द को highlight करेंगे» */
          if(d.hint2_hl){ targets.forEach(x => { if(!isFound(x)) chips[x].classList.add("wh-hl2"); });
                          if(typeof sfxSparkle === "function") sfxSparkle(); }
          const c = chips[i]; if(c) c.classList.add("is-reading");""")
patch("""        const c = chips[i], p = pearls[found];
        c.classList.add("wh-hit");""",
      """        const c = chips[i], p = pearls[found];
        c.classList.remove("wh-hl2");
        c.classList.add("wh-hit");""")

# ------------------------------------------------------------------ the moti landing: pearls carry their pictures
patch("""      p.innerHTML = '<span class="ink-glyph">' + c.word + "</span>";
      m.appendChild(p);""",
      """      /* [s03-pearl-pic] SME deck p.3: «चित्र के साथ दिखाने हैं» */
      if(c.img || c.emoji){ p.classList.add("ml-has-pic");
        p.innerHTML = '<span class="ml-pic">' + imgOrEmoji(c.img, c.emoji, "ml-img", "ml-emoji") + "</span>" +
                      '<span class="ink-glyph">' + c.word + "</span>"; }
      else p.innerHTML = '<span class="ink-glyph">' + c.word + "</span>";
      m.appendChild(p);""")

# ------------------------------------------------------------------ cover: wooden tags on a rope + 3D title (user's scheme 4)
# The rope runs edge to edge across the panel; the 4 tags swing in one by one. The tags sit left and right of
# the play button (x 487-627, y 304-444 in the 1114 x 456 card), so nothing covers it.
patch("""    const m = document.createElement("div");
    m.className = "ml-mala";
    m.innerHTML = '<svg class="ml-thread" viewBox="0 0 1000 120" preserveAspectRatio="none" aria-hidden="true">' +""",
      """    /* [s03-cover-tags] scheme 4: the rope edge to edge, wooden tags that swing in one by one */
    if(window.S03_TAGS){ (window.S03_TRUCKCOV || window.S03_TAGS)(el, hero); const t0 = document.getElementById("sgTitle"); if(t0) window.S03_TITLE3D(t0);
      const box0 = el.closest && el.closest(".sg-content"); if(box0) box0.classList.add("has-hero", "s03-tags-land"); return; }
    const m = document.createElement("div");
    m.className = "ml-mala";
    m.innerHTML = '<svg class="ml-thread" viewBox="0 0 1000 120" preserveAspectRatio="none" aria-hidden="true">' +""")
patch("""  /* ================================================================ the moti LANDING */""",
      """  /* [s03-cover-tags] the cover: a 3D title and wooden tags on a rope (the user's scheme 4) */
  window.S03_TITLE3D = function(t){
    const txt = (t.dataset.s03t || t.textContent || "").trim(); if(!txt) return;
    if(t.dataset.s03t === txt && t.querySelector(".t3w")) return;
    t.dataset.s03t = txt; t.classList.add("s03-t3d");
    const words = txt.split(/\\s+/), n = words.length;
    t.innerHTML = words.map((w, i) => {
      const r = n > 1 ? (-5 + 10 * i / (n - 1)) : 0;
      return '<span class="t3w t3c' + i + '" data-t="' + w + '" style="transform:rotate(' + r + 'deg)"><span class="t3f" data-t="' + w + '">' + w + "</span></span>";
    }).join(" ");
    if(window.S03_TITLE_SVG) window.S03_TITLE_SVG(t, words);   /* [s03-cover-svg-title] the drawn candy title (cover_truck.js) */
  };
  window.S03_TAGS = function(el, hero){
    const W = 1114, Y0 = 128, SAG = 180;            /* the rope: y(x) = Y0 + SAG * t(1-t), t = x / W */
    const XS = [250, 410, 704, 864];                 /* card centres: two left of the play button, two right */
    const ropeY = x => { const t = x / W; return Y0 + SAG * t * (1 - t); };
    const D = 'M-6 ' + Y0 + ' Q' + (W / 2) + ' ' + (Y0 + SAG / 2) + ' ' + (W + 6) + ' ' + Y0;
    const wrap = document.createElement("div");
    wrap.className = "s03-tags";
    /* [s03-rope] a twisted jute rope: a soft shadow, the brown core, light strands and dark grooves laid
       along it in short alternating dashes - read at this size as the twist of a real rope */
    wrap.innerHTML = '<svg class="s03-rope" viewBox="0 0 ' + W + ' 456" preserveAspectRatio="none" aria-hidden="true">' +
      /* [s03-rope-ribbon] user 2026-12-13 picked variation 4 of 5: a flat pastel pink satin ribbon - a soft shadow,
         the ribbon, a lighter band and a white sheen along its top, a deeper pink edge along its bottom */
      '<path d="' + D + '" transform="translate(0 3)" fill="none" stroke="rgba(190,90,130,.18)" stroke-width="14"/>' +
      '<path d="' + D + '" fill="none" stroke="#F5A9C8" stroke-width="12"/>' +
      '<path d="' + D + '" transform="translate(0 -2)" fill="none" stroke="#FBD0E1" stroke-width="5"/>' +
      '<path d="' + D + '" transform="translate(0 -3.5)" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="1.6"/>' +
      '<path d="' + D + '" transform="translate(0 5)" fill="none" stroke="#E68AB0" stroke-width="1.4"/>' +
      '</svg>';
    const still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const anims = [];
    (hero.cells || []).slice(0, 4).forEach((c, i) => {
      const x = XS[i], tg = document.createElement("div");
      tg.className = "s03-tag";
      tg.style.left = (x - 52) + "px"; tg.style.top = Math.round(ropeY(x)) + "px";
      /* [s03-clip-fixed] user 2026-12-13: the clip holds its place on the rope; only the card below it swings.
         So the clip is OUTSIDE the swinging part: .s03-tag (clip + card) only slides along the rope, .s03-sway
         (the card) leans, swings and sways from the clip's grip */
      tg.innerHTML = '<span class="s03-clip"></span><div class="s03-sway"><div class="s03-board">' +
        '<span class="s03-pic">' + imgOrEmoji(c.img, c.emoji, "s03-img", "s03-emoji") + "</span>" +
        '<span class="s03-word ink-glyph">' + c.word + "</span></div></div>";
      wrap.appendChild(tg);
      const sway = tg.querySelector(".s03-sway");
      /* each card sways in its own breeze: a slightly different period and phase */
      sway.style.setProperty("--sw-d", (3.2 + i * 0.45) + "s");
      sway.style.setProperty("--sw-a", (i % 2 ? -1 : 1) * (1.6 + (i % 3) * 0.35) + "deg");
      if(still || !tg.animate){ sway.classList.add("s03-breeze"); return; }
      /* [s03-clothesline] slid in from the right edge ALONG the rope, like a shirt pushed along a line: while
         it moves its bottom trails behind (it leans back, more when fast), and when the clip stops it swings
         through, smaller each time, and the line gives a little under it */
      const x0 = W + 70, dist = x0 - x, travel = 900 + 900 * dist / W, settle = 1500, total = travel + settle;
      const kf = [], sw = [], N = 14;
      for(let k = 0; k <= N; k++){
        const q = k / N, e = 1 - Math.pow(1 - q, 3), v = 3 * Math.pow(1 - q, 2) / 3;   /* ease-out-cubic, its speed 0..1; leaning back = bottom trails right = a negative rotation */
        const cx = x0 - dist * e, off = (travel * q) / total;
        /* the clip and card slide together along the rope, the clip upright... */
        kf.push({ offset: off, opacity: q < 0.12 ? q / 0.12 : 1,
                  transform: "translate(" + (cx - x).toFixed(1) + "px," + (ropeY(cx) - ropeY(x)).toFixed(1) + "px)" });
        /* ...while the card hanging from it trails behind */
        sw.push({ offset: off, transform: "rotate(" + (-14 * v).toFixed(2) + "deg)" });
      }
      /* the clip has stopped (and stays exactly there): only the card swings through, smaller each time */
      kf.push({ offset: 1, opacity: 1, transform: "translate(0px,0px)" });
      [9, -6, 3.6, -2, 0.9, 0].forEach((r, k, arr) => {
        sw.push({ offset: (travel + settle * (k + 1) / arr.length) / total, transform: "rotate(" + r + "deg)" });
      });
      const opt = { duration: total, delay: 500 + i * 650, fill: "both", easing: "linear" };
      const an = tg.animate(kf, opt), sa = sway.animate(sw, opt);
      an.pause(); sa.pause(); anims.push(an, sa);   /* held (off the right edge) until the loading screen has gone */
      sa.finished.then(() => { sa.cancel(); sway.classList.add("s03-breeze"); }).catch(() => {});
    });
    const card = el.closest(".sg-card") || el;
    card.appendChild(wrap);
    el.classList.add("show");
    /* [s03-after-loader] the entrance starts when the boot loader is gone (body.loaded), so the child sees it all */
    const go = () => anims.forEach(a => { try{ a.play(); }catch(e){} });
    if(document.body.classList.contains("loaded")) go();
    else { const mo = new MutationObserver(() => { if(document.body.classList.contains("loaded")){ mo.disconnect(); go(); } });
           mo.observe(document.body, { attributes: true, attributeFilter: ["class"] }); }
  };

  /* ================================================================ the moti LANDING */""")
patch("""  $("sgTitle").textContent = (CARD.title.hi || "").split(/[:：(]/)[0].trim();""",
      """  $("sgTitle").textContent = (CARD.title.hi || "").split(/[:：(]/)[0].trim();
  try{ delete $("sgTitle").dataset.s03t; if(window.S03_TITLE3D && CARD.landing_hero && CARD.landing_hero.kind === "moti") window.S03_TITLE3D($("sgTitle")); }catch(e){}""")

# ------------------------------------------------------------------ [s03-cover-truck] user 2026-12-15: the cover's inside is
# the demo's variant 2 (a truck tosses the word cards, they bounce into a row) + SFX; S03_TAGS (the rope) stays as fallback
patch("""  /* ================================================================ the moti LANDING */""",
      open(os.path.join(HERE, "cover_truck.js"), encoding="utf-8").read() +
      """\n  /* ================================================================ the moti LANDING */""")

# ------------------------------------------------------------------ [s03-cover-vo] user 2026-12-15: the cover's order is
# animation -> greeting VO -> Play. The greeting waits for the truck animation (window.S03_COVER_WAIT, cover_truck.js);
# Play still appears when the greeting ends (the engine's own rule). A first tap during the animation only unlocks audio.
patch("""        document.body.classList.add("loaded");     // starts the .sg-acell pop chain
        playLanding();""",
      """        document.body.classList.add("loaded");     // starts the .sg-acell pop chain
        /* [s03-cover-vo] the greeting starts once the cover animation is over */
        ((document.querySelector(".s03-tcov:not(.s03-still)") && window.S03_COVER_WAIT) || Promise.resolve()).then(playLanding);""")
patch("""if(!_audible && !_greetingHeard) playLanding(); }, { once:true });""",
      """if(!_audible && !_greetingHeard && !window.S03_COVER_BUSY) playLanding(); }, { once:true });   /* [s03-cover-vo] mid-animation: the tap only unlocked audio */""")

# [s03-cover-tap] the speaker tapped before / during the cover animation only starts the cover (no greeting on top of it)
patch("""  const sgVo = $("sgVo"); if(sgVo) sgVo.onclick = (e)=>{ e.stopPropagation(); if(isPlaying) return; playLanding(); };""",
      """  const sgVo = $("sgVo"); if(sgVo) sgVo.onclick = (e)=>{ e.stopPropagation(); if(isPlaying || window.S03_COVER_BUSY) return; playLanding(); };""")

patch("""      _resumeVoiceAudio(); if(!isPlaying) playLanding(); return; }""",
      """      _resumeVoiceAudio(); if(!isPlaying && !window.S03_COVER_BUSY) playLanding(); return; }   /* [s03-cover-tap] */""")

# [s03-navhand-low] user 2026-12-23 «T1: Next का arrow hand के नीचे छिप रहा है - hand नीचे करो»: the hand on आगे points at the
# button's lower edge (24 px lower), so the arrow on the button stays visible; its x is unchanged
patch("""  nh.style.top  = ((r.top  - sw.top )/scale + r.height/scale/2 - 6) + "px";
  nh.classList.add("show","hint-glow");""",
      """  nh.style.top  = ((r.top  - sw.top )/scale + r.height/scale/2 + 18) + "px";   /* [s03-navhand-low] was - 6 */
  nh.classList.add("show","hint-glow");""")

# ------------------------------------------------------------------ [s03-g78-tap] user 2026-12-15: G7/G8 - a tap on the right
# card makes it FLY into the blank (an arc, shrinking and melting into it); then the word pops into the blank, the options fade
# and the sentence zooms ([s03-g78-done] in ref_layer.css). A drop on the blank fills it straight away, as before.
patch("""      const attempt = (el)=>{""",
      """      /* [s03-g78-tap] the tapped card flies along an arc into the blank, then the blank is filled */
      const flyIn = (el, then)=>{
        let went = false; const go = ()=>{ if(went) return; went = true; then(); };
        try{
          const r = el.getBoundingClientRect(), bz = blank.getBoundingClientRect();
          const k = (r.width / (el.offsetWidth || r.width)) || 1;
          const dx = (bz.left + bz.width / 2 - (r.left + r.width / 2)) / k, dy = (bz.top + bz.height / 2 - (r.top + r.height / 2)) / k;
          el.style.position = "relative"; el.style.zIndex = "60";
          const an = el.animate([
            { transform:"translate(0px,0px) scale(1)", opacity:1 },
            { transform:"translate(" + (dx * .5).toFixed(1) + "px," + (dy * .5 - 60).toFixed(1) + "px) scale(.9)", opacity:1, offset:.5 },
            { transform:"translate(" + (dx * .92).toFixed(1) + "px," + (dy * .92).toFixed(1) + "px) scale(.5)", opacity:.9, offset:.86 },
            { transform:"translate(" + dx.toFixed(1) + "px," + dy.toFixed(1) + "px) scale(.4)", opacity:0 }],
            { duration:560, easing:"cubic-bezier(.45,.05,.3,1)", fill:"forwards" });
          an.finished.then(go, go); setTimeout(go, 800);   /* never strand the answer */
        }catch(e){ go(); }
      };
      const attempt = (el, tapped)=>{""")
patch("""        if(el.dataset.word === d.answer){ settle(el); return; }""",
      """        if(el.dataset.word === d.answer){
          if(tapped && !(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches)){
            state.locked = true; flyIn(el, ()=> settle(el)); return; }   /* [s03-g78-tap] */
          settle(el); return; }""")
# [s03-g78-taponly] user 2026-12-15 «G7 and G8: tap trigger, remove the drag and drop» - the cards can no longer be dragged;
# a tap answers (the right card flies into the blank, a wrong one shakes and starts the hint ladder).
patch("""          makeDraggable(el, (zone)=>{
            if(!zone.classList.contains("sc-blank")) return;
            attempt(el);
          }, { onTap: ()=>{ hints.touch(); if(isPlaying) return; attempt(el); } });
          return;""",
      """          el.classList.add("s03-taponly");
          el.addEventListener("click", ()=>{ hints.touch(); if(isPlaying || state.locked || state.revealing) return; attempt(el, true); });   /* [s03-g78-taponly] */
          return;""")

# ------------------------------------------------------------------ [s03-g78-demo] user 2026-12-15: the answer shown once (a tap, since [s03-g78-taponly]),
# as an animation (S03_SC_DEMO in ref_layer.js). data.demo "auto" (G7): after the options have popped in, before the child's turn.
# data.demo "on_wrong" (G8): after the FIRST wrong answer, once its hint voice is over.
patch("""      const scShowAll = ()=>{ if(scDone) return; scDone = true; scOpts.forEach(x => x.classList.remove("q-hid")); state.revealing = false; hints.arm(); };""",
      """      const scShowAll = ()=>{ if(scDone) return; scDone = true; scOpts.forEach(x => x.classList.remove("q-hid")); state.revealing = false;
        /* [s03-g78-demo] G7: the drag shown once before the child's turn */
        if(d.demo === "auto" && window.S03_SC_DEMO && !state.locked){ setTimeout(()=> window.S03_SC_DEMO(wrap, d.answer, ()=> hints.arm()), 350); return; }
        hints.arm(); };""")
patch("""        hints.wrong("_", el);
      };""",
      """        hints.wrong("_", el);
        /* [s03-g78-demo] G8: after the first wrong answer, once its hint has been said, the drag is shown once */
        if(d.demo === "on_wrong" && !wrap.dataset.s03demo && window.S03_SC_DEMO){
          wrap.dataset.s03demo = "1";
          const t0 = Date.now();
          (function wait(){
            if(!wrap.isConnected || state.locked) return;
            if((isPlaying || state.revealing) && Date.now() - t0 < 15000){ setTimeout(wait, 150); return; }
            setTimeout(()=>{ if(wrap.isConnected && !state.locked && !isPlaying) window.S03_SC_DEMO(wrap, d.answer); }, 300);
          })();
        }
      };""")

# ------------------------------------------------------------------ [s03-g6-quiet + s03-g6-dragdemo] user 2026-12-16
# «जब ये ऑप्शंस आएंगे तो इनका VO नहीं आएगा» - after the prompt the cards pop in one by one with their sound, NOT naming
# themselves (tapping a card still says its word). «हैंड नज ... ड्रैग एंड ड्रॉप की आए ... गोस्ट कार्ड और हैंड दोनों एक साथ
# जाएं, और उस बीच कोई ड्रैग नहीं कर सकता» - Hint 3 shows S03_SORT_DEMO (ref_layer.js): a ghost of the held card with the
# hand on it is carried into its right bin; the bin glows as before; every drag is held while it runs.
# (the «not named» change itself sits in ref_port.py's [s03-g6-order] patch, which owns that code)
patch("""          k.classList.add("is-nudge");
          train.nudge(t.nudge, slide);""",
      """          k.classList.add("is-nudge");
          if(window.S03_SORT_DEMO && train.coaches[t.nudge]){ train.coaches[t.nudge].el.classList.add("is-nudge");
            window.S03_SORT_DEMO(host, k, train.coaches[t.nudge].el); }      /* [s03-g6-dragdemo] */
          else train.nudge(t.nudge, slide);""")

# [s03-g6-unnudge] user 2026-12-23 «G6: आंसर शो होने के बाद कार्ड ड्रैग-ड्रॉप कर दूँ तो वो डिब्बा ग्रीन हाइलाइटेड ही रहता है - ठीक होते ही
# नॉर्मल स्टेट पे आ जाए»: Hint 3 puts .is-nudge (the green ring) on the answer's box and nothing took it off, so the box stayed
# green after the card was in. Once the revealed card lands, every box and that card drop .is-nudge and look like the rest.
patch("""            if(revealFor === tile){ revealFor = null;
              [...tray.children].forEach(x => x.classList.remove("is-frozen")); }""",
      """            if(revealFor === tile){ revealFor = null;
              [...tray.children].forEach(x => x.classList.remove("is-frozen")); }
            if(wasRevealed || !host.querySelector(".ts-card.is-nudge:not(.snapped)")){   /* [s03-g6-unnudge] */
              tile.classList.remove("is-nudge");
              train.coaches.forEach(c => c && c.el && c.el.classList.remove("is-nudge")); }""")

# ------------------------------------------------------------------ [s03-g6-introdemo] user 2026-12-17
# «1st card with hand nudge ghost animation se box me dalte hue dikhna hai» - once the cards are in, the FIRST card is shown
# going into its box (S03_SORT_DEMO: ghost + hand, every press held), then the tray unlocks and the hints arm.
patch("""          if(i >= tiles.length){ state.revealing = false; hints.arm(); return; }
          const t = tiles[i++]; t.classList.remove("tr-seq-hidden");""",
      """          if(i >= tiles.length){
            const _go = ()=>{ if(!state.revealing) return; state.revealing = false; hints.arm(); };
            const _c0 = tiles[0], _bi = _c0 ? binIdx(_c0.dataset.bin) : -1;
            if(slide.id === "G6" && window.S03_SORT_DEMO && train.coaches[_bi]){            /* [s03-g6-introdemo] */
              setTimeout(()=> window.S03_SORT_DEMO(host, _c0, train.coaches[_bi].el, _go), 350); return; }
            _go(); return; }
          const t = tiles[i++]; t.classList.remove("tr-seq-hidden");""")
patch("""        hints.arm(); }, 16000);""", """        hints.arm(); }, slide.id === "G6" ? 26000 : 16000);   /* [s03-g6-introdemo] the longer intro (8 s voice + cards + demo) */""")

# ------------------------------------------------------------------ [s03-t2-tapagain] user 2026-12-17
# «जब बिल्ली और मक्का समझा देगी तब लास्ट में ये VO डालना है हैंड नज के साथ, बच्चा फिर से टैप करके वर्ड सुनेगा» - after T2's first
# pair the walk waits: the line plays with the hand on a card, the child taps each card and hears its word, then the walk goes on
# (S03_T2_TAPAGAIN in ref_layer.js).
patch("""              if(p >= lastPair){ later(200, done); return; }
              cards[a].classList.add("nm-c-gone"); cards[b].classList.add("nm-c-gone"); // both leave left""",
      """              const _on = ()=>{ if(p >= lastPair){ later(200, done); return; }
                cards[a].classList.add("nm-c-gone"); cards[b].classList.add("nm-c-gone"); later(MOVE, ()=> pair(p + 1)); };
              /* [s03-t2-tapagain] after EACH pair (बिल्ली-मक्का, डिब्बा-कुत्ता): the line + hand, the child taps both to hear them */
              if(A(slide, "tapagain") && window.S03_T2_TAPAGAIN && d.cards[a].name_audio && d.cards[b].name_audio){
                window.S03_T2_TAPAGAIN({ slide: slide, say: say, vo: clip(A(slide, "tapagain")), els: [cards[a], cards[b]],
                  names: [clip(d.cards[a].name_audio), clip(d.cards[b].name_audio)],
                  next: ()=>{ if(state.idx === mine) _on(); } });
                return;
              }
              if(p >= lastPair){ later(200, done); return; }
              cards[a].classList.add("nm-c-gone"); cards[b].classList.add("nm-c-gone"); // both leave left""")

# ------------------------------------------------------------------ G6 sort: highlight ONLY the double consonant (user 2026-12-14)
# «जब वो बोले कि ... आधा ल ... तो वो हाइलाइट हो, पल्सेट ना हो» - on a right drop (its line names आधा ल / पूरा ल) and on
# Hint 2, the card's ल्ल / त्त turns orange, the rest of the word stays navy; no w-glow, no pulse.
patch("""              if(lbl) hlWord(lbl, tile.dataset.bin, { glow:true });""",
      """              if(lbl){ if(window.S03_SORTHL) window.S03_SORTHL(lbl, tile.dataset.word); else hlWord(lbl, tile.dataset.bin, { glow:true }); }""")
patch("""          if(L) hlWord(L, k.dataset.bin, {});""",
      """          if(L){ if(d.kind === "word" && window.S03_SORTHL) window.S03_SORTHL(L, k.dataset.word); else hlWord(L, k.dataset.bin, {}); }""")
patch("""  /* ================================================================ the moti LANDING */""",
      """  /* [s03-g6] the sort card's double consonant in orange (the exact-ink painter from ref_layer.js), nothing else */
  window.S03_SORTHL = function(lbl, word){
    word = String(word || lbl.textContent || "");
    let conj = "";
    for(let k = 0; k + 2 < word.length; k++) if(word[k + 1] === "्" && word[k] === word[k + 2]){ conj = word.substr(k, 3); break; }
    if(!conj) return;
    lbl.classList.remove("w-glow", "hl-say");
    lbl.classList.add("s03-sorthl");
    const run = ()=>{ if(lbl.isConnected && window.S03_PAINTCONJ) window.S03_PAINTCONJ(lbl, word, conj); };
    requestAnimationFrame(run);
    setTimeout(run, 560);                       /* again once the card has landed in its shell */
  };

  /* ================================================================ the moti LANDING */""")

# ------------------------------------------------------------------ MG1: the hand-off's runner game (its slide 19)
import build_runner, runner_content  # noqa: E402
patch("  SlideModules.NAAM_MEET = {",
      "/* ==== [s03] the HI02H11_L02_S02 hand-off's runner game, folded in by _build/build_runner.py ==== */\n" +
      build_runner.js_all(runner_content) + "\n  SlideModules.NAAM_MEET = {")
# the lesson music steps out on the game's page (it has its own music) - the hand-off's r99
patch("  const to = (_bgmOn && !isMuted) ? (isPlaying ? BGM_DUCK : BGM_VOL) : 0;",
      "  /* [s03] silent on the runner game's page, which plays its own music (the hand-off's r99) */\n"
      "  const _onGame = (()=>{ try{ const s = CARD.slides[state.idx]; return !!(s && s.type === \"MINI_GAME\" &&\n"
      "                    !document.body.classList.contains(\"is-start\")); }catch(e){ return false; } })();\n"
      "  const to = (_bgmOn && !isMuted && !_onGame) ? (isPlaying ? BGM_DUCK : BGM_VOL) : 0;")
patch("  if(to === 0) setTimeout(()=>{ if(_bgm && !_bgmOn) try{ _bgm.pause(); }catch(e){} }, 320);",
      "  if(to === 0) setTimeout(()=>{ if(_bgm && (!_bgmOn || _onGame)) try{ _bgm.pause(); }catch(e){} }, 320);")
html, n_art = build_runner.stamp(html)
# [s03-mg-idle] user 2026-12-16 «मिनी गेम में गाइड (उँगली … सरकाइए) के बाद "एक जैसे जुड़े अक्षर वाले शब्द पकड़िए" वाले VO ओवरलैप
# कर रहे हैं». Measured: the lesson's idle reminder replayed «अब एक खेल! …» 14 s after its own line - its quiet clock does
# not hear the runner, which speaks through its own audio - so it landed on the tutorial lines and the runner's goal.
# The runner guides the child itself (tutorial, goal, per-gate words): no lesson idle replay on the game's page.
patch("""    if(!s || s.type === "CELEBRATION" || !IDLE_VO_PHASES.has(s.phase)){ stopIdleVo(); return; }""",
      """    if(!s || s.type === "CELEBRATION" || s.type === "MINI_GAME" || !IDLE_VO_PHASES.has(s.phase)){ stopIdleVo(); return; }   /* [s03-mg-idle] */""")
patch("""  if(!slide || slide.type === "CELEBRATION" || !IDLE_VO_PHASES.has(slide.phase)){ stopIdleVo(); return; }""",
      """  if(!slide || slide.type === "CELEBRATION" || slide.type === "MINI_GAME" || !IDLE_VO_PHASES.has(slide.phase)){ stopIdleVo(); return; }   /* [s03-mg-idle] */""")

# [s03-g78-ok-after-hint3] user 2026-12-16 «G7 / G8: 3 hint के बाद सही करने पर भी वाक्य का VO आना चाहिए»: on the
# sentence screens a win after Hint 3 also speaks the correct line (the full sentence), like a first-try win
patch("""        hints.stop();
        const unlock = ()=>{ setNavActive(true);
          $("navBtn").onclick = ()=> completeSlide(hints.total() === 0); };
        /* 3rd-attempt win celebrates but says nothing — the lesson-wide rule */
        if(hints.revealed()) setTimeout(unlock, 900);
        else say(A(slide, "correct"), unlock);
      };

      /* DRAG, NOT TAP.""",
      """        hints.stop();
        const unlock = ()=>{ setNavActive(true);
          $("navBtn").onclick = ()=> completeSlide(hints.total() === 0); };
        /* [s03-g78-ok-after-hint3] the correct line is spoken after Hint 3 too (user 2026-12-16) */
        say(A(slide, "correct"), unlock);
      };

      /* DRAG, NOT TAP.""")

# [s03-g910-idle] user 2026-12-16 «G9 / G10: इनएक्टिव में VO "एक साथ जुड़े व्यंजन वाले शब्दों पर टैप कीजिए" आए, वाक्य रिपीट
# नहीं»: a slide with an audio.idle clip says THAT on the quiet reminder; the 🔊 chip (state.replayAudio) is unchanged
patch("""    SwiftPAL.emit("idle_vo_replay", { slide_id: s.id, phase: s.phase });
    if(state.replayAudio) state.replayAudio(); else autoPlayChain(s);""",
      """    SwiftPAL.emit("idle_vo_replay", { slide_id: s.id, phase: s.phase });
    const _idleClip = (s.audio && s.audio.idle && typeof audioFor === "function") ? audioFor(s, "idle") : null;   // [s03-g910-idle]
    if(_idleClip) play(_idleClip, ()=>{});
    else if(state.replayAudio) state.replayAudio(); else autoPlayChain(s);""")

# [s03-spk-blue] user 2026-12-23 «T2: एनिमेशन चल रहा है पर VO नहीं, फिर भी स्पीकर फेड दिख रहा है - फेड तभी जब VO चले, बाकी समय नीला; सब
# स्क्रीन पर»: the speaker stayed grey for as long as ANY demo / reveal ran (state.demoRunning / state.revealing), even with no
# voice at all - T2 waits for the child's taps with demoRunning on, so it sat grey the whole time. Now a running sequence
# keeps it grey only across its short gaps (a voice ended < 2.5 s ago); with no voice for longer it turns blue.
patch("""    if(typeof state !== "undefined" && (state.demoRunning || state.revealing)){ setPlaying._spkT = setTimeout(spkFree, 200); return; }""",
      """    if(typeof state !== "undefined" && (state.demoRunning || state.revealing)
       && document.body.classList.contains("tut-page")   /* only the teach walks: on the activity pages a card pop-in / demo with no voice leaves it blue */
       && !window.__s03TapAgainSay && performance.now() - (window.__s03VoEnd || 0) < 2500){ setPlaying._spkT = setTimeout(spkFree, 200); return; }   /* [s03-spk-blue] */""")
patch("""  clearTimeout(setPlaying._spkT);
  if(on) document.body.classList.add("spk-busy");""",
      """  clearTimeout(setPlaying._spkT);
  if(!on) window.__s03VoEnd = performance.now();   /* [s03-spk-blue] when the last voice ended */
  if(on) document.body.classList.add("spk-busy");""")

# ------------------------------------------------------------------ ?dev=1 / ?nav=1: the hand-off's dev tool
# [r77] a jump cancels a phase transition in flight (its timers would mount the page IT was heading for on top)
patch("  const go = (i)=>{ i = Math.max(0, Math.min(i, CARD.slides.length - 1)); leaveStart(); mountSlide(i); sync(); };",
      "  /* [r77] a jump also cancels a phase transition in flight: its timers would otherwise mount the\n"
      "     page IT was heading for on top of the one just chosen */\n"
      "  const cancelGate = ()=>{ try{ _gateToken++; const g = $(\"phaseGate\"); if(g) g.classList.remove(\"show\");\n"
      "    $(\"stage\").classList.remove(\"blurred\", \"gating\"); document.body.classList.remove(\"gating\"); }catch(e){} };\n"
      "  const go = (i)=>{ i = Math.max(0, Math.min(i, CARD.slides.length - 1)); cancelGate(); leaveStart(); mountSlide(i); sync(); };")
# the banner, as in the hand-off: «engine ready · slides=N» under ?dev / ?nav (the end-of-lesson signal check
# already writes «✓ all expected signals fired» / «✗ missing signals» into it)
patch("""  // [no-banner] the "engine ready · slides=N" badge is gone (user, 2026-12-10); ?dev / ?nav still build the slide-jump nav
  if(new URLSearchParams(location.search).has("dev") || new URLSearchParams(location.search).has("nav")){
    buildDevNav();""",
      """  // dev banner if ?dev=1 — show empty initially (as the HI02H11_L02_S02 hand-off)
  if(new URLSearchParams(location.search).has("dev") || new URLSearchParams(location.search).has("nav")){
    if($("devBanner")){ $("devBanner").textContent = "engine ready · slides=" + CARD.slides.length; $("devBanner").className = "dev-banner show"; }
    buildDevNav();""")

# ------------------------------------------------------------------ [s03-ref] HI03H11_L01_S01's layout, cover stars, QA behaviour
ref_port.apply(html, patch)

# ------------------------------------------------------------------ this lesson's CSS, after everything else
css = open(os.path.join(HERE, "s03.css"), encoding="utf-8").read() + "\n" + build_runner.css() + "\n" + ref_port.css()
patch("</head>", "<style id=\"s03-overrides\">\n" + css + "\n</style>\n</head>")

# [s03-fb-sfx3] user 2026-12-23 «Bindu-aur-Chandrabindu रेपो वाले करेक्ट / इनकरेक्ट SFX मेरी फ़ाइल में» (replaces [s03-fb-sfx2]):
# that repo's screens play fbCorrect / fbWrong = sfx_fb_correct / sfx_fb_incorrect at its sfxFile default volume .55. This
# lesson's assets already held the very same two files (identical bytes), unused - the right / wrong sounds now play them.
# [s03-fb-sfx2] user 2026-12-23 «Chitra_Prashn रेपो वाले करेक्ट / इनकरेक्ट फीडबैक SFX मेरी फ़ाइल में»: the two files are now that
# repo's (HI03H04_L02_S01/assets/Audio/sfx_k_correct / sfx_k_wrong, which its PIC_QA screens play at .6 / .55), copied in as
# sfx_cp_correct / sfx_cp_wrong - new names, so a browser that cached the Visheshan files cannot keep playing them.
# [s03-fb-sfx] user 2026-12-23 «रेपो (Visheshan-grade-3) में जो राइट / रॉन्ग अटेम्प्ट का SFX है, वही यहाँ»: the engine's correct and
# wrong sounds were synthesized tones; now they are that lesson's files (sfx_k_correct / sfx_k_wrong, copied from its assets, at
# its volumes .6 / .55), decoded once and played on the voice context. The tone stays as the fallback if a file cannot play.
patch('const sfxCorrect   = ()=> _tone([660, 880, 1180], "sine", 0.42, 0.13);   // rising major arpeggio',
      'function _s03K(n, vol, fb){ try{ if(typeof isMuted !== "undefined" && isMuted) return; const c = _resumeVoiceAudio(); if(!c){ fb(); return; }\n'
      '  _loadVoiceBuffer("assets/Audio/" + n + "." + AUDIO_EXT).then(buf => { const s = c.createBufferSource(), g = c.createGain();\n'
      '    s.buffer = buf; g.gain.value = vol; s.connect(g).connect(c.destination); s.start(0); }).catch(fb); }catch(e){ try{ fb(); }catch(_){} } }   /* [s03-fb-sfx] */\n'
      'const sfxCorrect   = ()=> _s03K("sfx_fb_correct", .55, ()=> _tone([660, 880, 1180], "sine", 0.42, 0.13));   /* [s03-fb-sfx] */')
patch('const sfxWrongSoft = ()=> _tone([300, 235], "triangle", 0.20, 0.08);      // gentle, never harsh',
      'const sfxWrongSoft = ()=> _s03K("sfx_fb_incorrect", .55, ()=> _tone([300, 235], "triangle", 0.20, 0.08));   /* [s03-fb-sfx] */')

# [s03-audio-wake] user 2026-12-23 QA bug «जब मैं इनएक्टिव हो जाता हूँ तो आइकन्स और वॉल्यूम, नेक्स्ट स्लाइड वर्क नहीं करता - ना VO प्ले, ना
# SFX; जैसे आंसर शो करके इनएक्टिव रहूँ और आइकन पे क्लिक करूँ तो कुछ नहीं आता». Cause: when the tablet's screen sleeps, the system
# stops the voice AudioContext, and on waking it is "interrupted" (iPad / iPhone) or "suspended" and a script may not start it
# again until a tap. The engine only resumed a "suspended" context, and a clip started on a stopped context plays nothing and
# never ends - isPlaying stayed true, so vo-lock held: the speaker grey, Next and the answers dead, no SFX, for good.
# Reproduced by stopping the context and refusing resume(): one speaker tap locked the page for good. Now:
#  - any context that is not running (suspended OR interrupted) is resumed, on every tap / key (inside the gesture, with a
#    one-sample unlock for iOS) and whenever the page is shown again;
#  - a voice clip whose context is still stopped 0.75 s after it started plays through an <audio> element instead (or, if
#    the browser refuses that too, ends at once) - so a clip can never hold the lock; and a clip whose onended is lost ends
#    1 s after its length.
patch('if(c && c.state==="suspended" && !document.hidden) try{ const p=c.resume()',
      'if(c && (c.state==="suspended" || c.state==="interrupted") && !document.hidden) try{ const p=c.resume()')   # [s03-audio-wake]
patch("      if(_tabHeldCtx){ _tabHeldCtx = false; _resumeVoiceAudio(); }",
      "      _tabHeldCtx = false; _resumeVoiceAudio();   /* [s03-audio-wake] also a context the system stopped itself */")
patch("      source.onended=fire; currentVoiceSource=source;",
      """      source.onended=fire; currentVoiceSource=source;
      /* [s03-audio-wake] watchdog: a stopped context must not hold the lock */
      { const t0=c.currentTime, lenS=(_tw ? Math.max(0.01, Math.min(_tw[1],buffer.duration) - Math.max(0,Math.min(_tw[0],buffer.duration))) : buffer.duration);
        let stalled=0;
        const wd=()=>{ if(done || myGen!==_audioGen || currentVoiceSource!==source) return;
          if(c.state!=="running"){
            if(++stalled < 3){ _resumeVoiceAudio(); setTimeout(wd, 250); return; }
            try{ source.onended=null; source.stop(); }catch(e){} try{ source.disconnect(); }catch(e){}
            currentVoiceSource=null; htmlFallback(); return; }
          stalled=0;
          if(c.currentTime - t0 > lenS + 1){ try{ source.onended=null; source.stop(); }catch(e){} fire(); return; }
          setTimeout(wd, 250); };
        setTimeout(wd, 250); }""")
patch("/* [qa-ref] TAB-AWAY AUDIO:",
      """/* [s03-audio-wake] a tap or key wakes a context the system stopped (inside the gesture, as iOS requires) */
(function(){
  const wake = ()=>{ try{
    if(document.hidden || typeof _voiceAC === "undefined" || !_voiceAC) return;
    const c = _voiceAC; if(c.state === "running" || c.state === "closed") return;
    const p = c.resume(); if(p && p.catch) p.catch(()=>{});
    const s = c.createBufferSource(); s.buffer = c.createBuffer(1, 1, 22050); s.connect(c.destination); s.start(0);
  }catch(e){} };
  ["pointerdown", "touchstart", "touchend", "mousedown", "keydown", "click"].forEach(ev => document.addEventListener(ev, wake, true));
  window.addEventListener("pageshow", ()=>{ try{ _resumeVoiceAudio(); }catch(e){} });
  window.addEventListener("focus", ()=>{ try{ _resumeVoiceAudio(); }catch(e){} });
})();
/* [qa-ref] TAB-AWAY AUDIO:""")

# [s03-net-stall] user 2026-12-23 QA «live version (Vercel) में कभी-कभी पूरा VO रुक जाता है, स्पीकर कुछ नहीं करता, आगे-पीछे भी नहीं; लोकल में
# ठीक». Locally every clip comes off the disk; live, each is downloaded. A download that stalls (patchy Wi-Fi, the tablet sleeping
# mid-fetch) never settled: play() waited on it for good with the voice lock on (speaker dead, answers and Next dead), and every
# later play of that clip got the SAME stalled promise back - so that line never spoke again, and with a stuck connection no line
# did. Reproduced on the live link by holding one clip's download. Now a clip's download has 10 s, then one fresh retry (10 s,
# bypassing the cache); a failed load is forgotten (the engine already drops it), so the next play fetches anew. An <audio>
# fallback that has not started 8 s on ends the line instead of holding the lock. ([s03-spk-sure]'s stale-lock net still frees
# the page after 4 s while a download is pending.)
patch("""    const r=await fetch(src,{cache:"force-cache"});
    if(!r.ok) throw new Error("audio fetch failed: "+r.status);
    const b=await c.decodeAudioData(await r.arrayBuffer());""",
      """    /* [s03-net-stall] a download may not hang: 10 s, then one fresh try of 10 s */
    const _get=async(ms,mode)=>{ const ab=(typeof AbortController!=="undefined")?new AbortController():null;
      const tm=setTimeout(()=>{ try{ if(ab) ab.abort(); }catch(e){} }, ms);
      try{ const r=await fetch(src,ab?{cache:mode,signal:ab.signal}:{cache:mode});
        if(!r.ok) throw new Error("audio fetch failed: "+r.status);
        return await r.arrayBuffer(); }
      finally{ clearTimeout(tm); } };
    let _ab; try{ _ab=await _get(10000,"force-cache"); }catch(e){ _ab=await _get(10000,"reload"); }
    const b=await c.decodeAudioData(_ab);""")
patch("      a.onended=fire; a.onerror=onFail;",
      """      a.onended=fire; a.onerror=onFail;
      /* [s03-net-stall] an <audio> fallback that never starts must not hold the lock */
      setTimeout(()=>{ if(handled || myGen!==_audioGen || currentAudio!==a) return;
        if(a.currentTime > 0 || a.readyState >= 3) return;
        handled=true; try{ a.onended=null; a.onerror=null; a.pause(); }catch(e){} currentAudio=null; fire(); }, 8000);""")

# [s03-net-queue] the same QA bug, its main live-only cause (measured with a slow network, 2 s latency): at the start the engine
# downloads ALL 300 clips in the background, 6 at a time, so the line the child needs NOW queued behind them - the page held its
# voice lock (speaker, answers, Next dead) until it came, or until a net gave up and the line was lost. Locally every file is on
# the disk, so it never showed. Now the background warm-up runs 2 at a time, and waits while any line that is about to be spoken
# is still downloading (window.__s03PlayWait, kept by ref_layer.js [s03-spk-sure]), so that line goes first.
patch("const worker=async()=>{while(next<srcs.length){const src=srcs[next++];try{await _loadVoiceBuffer(src);}catch(e){}}};",
      "const worker=async()=>{while(next<srcs.length){ while((window.__s03PlayWait||0)>0) await new Promise(r=>setTimeout(r,150));   /* [s03-net-queue] */\n"
      "    const src=srcs[next++];try{await _loadVoiceBuffer(src);}catch(e){}}};")
patch("_audioWarmPromise=_initialAudioWarmPromise.then(()=>_warmAudioSources(rest,6));",
      "_audioWarmPromise=_initialAudioWarmPromise.then(()=>_warmAudioSources(rest,2));   /* [s03-net-queue] was 6 */")

# [s03-vo-sure] user 2026-12-23 «Vercel पर कभी-कभी speaker दबाने पर कुछ नहीं होता; VO रुक जाता है, speaker, answers और Next dead -
# screen wake / tab वापस आने या download stall के बाद». What the earlier nets ([s03-audio-wake], [s03-net-stall], [s03-spk-sure])
# still left open, fixed here without touching any UI, timing or flow:
#  1. a decode that never settles (the download came, decodeAudioData hangs) had no timeout: now 8 s, then the <audio> fallback;
#  2. the context watchdog counted a HIDDEN tab's deliberate suspend as "stopped" and switched to an <audio> element after
#     0.75 s - in the background, restarting the line; now it waits while hidden and gives a woken context 2 s to resume;
#  3. an <audio> fallback that started and then stalled mid-line (network) never ended: no progress for 8 s (tab visible,
#     not paused by the tab) ends the line;
#  4. the line can be ended the NORMAL way from outside (window.__s03VoFinish: stops the clip, runs its onEnd, so the page's
#     next step still happens) - the stale-lock net uses it instead of stopAudio(), which dropped the page's chain;
#  5. a line ended by a net that later finishes downloading never starts late (generation + done guard).
patch("""  let done=false; const fire=()=>{ if(done || myGen!==_audioGen)return; done=true; currentVoiceSource=null; currentAudio=null; _curVoMs=null; setPlaying(false); if(onEnd) onEnd(); };""",
      """  let done=false; const fire=()=>{ if(done || myGen!==_audioGen)return; done=true; currentVoiceSource=null; currentAudio=null; _curVoMs=null; setPlaying(false); if(onEnd) onEnd(); };
  /* [s03-vo-sure] end THIS line the normal way (its onEnd runs); a no-op once a newer play()/stopAudio() has run */
  window.__s03VoFinish=()=>{ if(done || myGen!==_audioGen) return false;
    try{ if(currentVoiceSource){ currentVoiceSource.onended=null; currentVoiceSource.stop(); currentVoiceSource.disconnect(); } }catch(e){}
    try{ if(currentAudio){ currentAudio.onended=null; currentAudio.onerror=null; currentAudio.pause(); } }catch(e){}
    fire(); return true; };""")
patch("""    const htmlFallback=()=>{
      if(myGen!==_audioGen)return;""",
      """    const htmlFallback=()=>{
      if(myGen!==_audioGen || done)return;   /* [s03-vo-sure] */""")
patch("""    _loadVoiceBuffer(src).then(buffer=>{
      if(myGen!==_audioGen)return;""",
      """    _loadVoiceBuffer(src).then(buffer=>{
      if(myGen!==_audioGen || done)return;   /* [s03-vo-sure] ended by a net while it downloaded: never start late */""")
patch("""    const b=await c.decodeAudioData(_ab);""",
      """    const b=await Promise.race([c.decodeAudioData(_ab), new Promise((_,rej)=>setTimeout(()=>rej(new Error("decode timeout")),8000))]);   /* [s03-vo-sure] */""")
patch("""          if(c.state!=="running"){
            if(++stalled < 3){""",
      """          if(c.state!=="running"){
            if(document.hidden){ stalled=0; setTimeout(wd, 400); return; }   /* [s03-vo-sure] the tab's own suspend: wait for it */
            if(++stalled < 8){""")
patch("""        handled=true; try{ a.onended=null; a.onerror=null; a.pause(); }catch(e){} currentAudio=null; fire(); }, 8000);""",
      """        handled=true; try{ a.onended=null; a.onerror=null; a.pause(); }catch(e){} currentAudio=null; fire(); }, 8000);
      /* [s03-vo-sure] started, then stalled mid-line: 8 s with no progress (tab visible, not paused by the tab) ends it */
      { let lastT=-1, still=0; const pw=setInterval(()=>{
          if(done || handled || myGen!==_audioGen || currentAudio!==a){ clearInterval(pw); return; }
          if(document.hidden || a.paused){ still=0; return; }
          if(a.currentTime!==lastT){ lastT=a.currentTime; still=0; return; }
          if((still+=1000) >= 8000){ clearInterval(pw); handled=true; try{ a.onended=null; a.onerror=null; a.pause(); }catch(e){} currentAudio=null; fire(); }
        }, 1000); }""")

# [s03-stale-page] user 2026-12-23 «live पर dev tool से दूसरी स्क्रीन पर जाता हूँ तो उस स्लाइड का VO सीधे नहीं चलता, अटकता / रुकता /
# glitch करता है; कभी-कभी, refresh पर ठीक». Reproduced (slow audio, random dev-nav jumps): a page's own chain keeps a few short
# timers between its lines (T3: say(line, ()=> setTimeout(step, 380)), finish after the summary, ...). A jump inside such a gap
# let the OLD page's timer fire on the NEW page: it played the old page's line (stopAudio() inside play() killed the new page's
# question and the chain hanging on it: options / hints / Next never came) or switched the new page's Next on. Live, slow
# downloads stretch those gaps, so it shows there. Now every setTimeout callback remembers the page it was set on; while it
# runs on a later page, play() and setNavActive(true) are no-ops for it. mountSlide() starts a fresh page context, so a timer
# that itself moves on (auto-advance, phase gate) still plays the new page's lines. setInterval, events and promises unchanged.
patch("""/* ---------- 3. AUDIO ---------- */
let isPlaying=false,""",
      """/* ---------- 3. AUDIO ---------- */
/* [s03-stale-page] the page a timer callback belongs to (null = not inside a timer callback, or a fresh page) */
window.__s03CbSeq = null;
(function(){
  const st = window.setTimeout;
  window.setTimeout = function(fn, ms){
    if(typeof fn !== "function") return st.apply(window, arguments);
    const seq = (typeof state !== "undefined" && state) ? (state.mountSeq || 0) : 0;
    const rest = Array.prototype.slice.call(arguments, 2);
    return st.call(window, function(){
      const prev = window.__s03CbSeq; window.__s03CbSeq = seq;
      try{ return fn.apply(this, rest); } finally { window.__s03CbSeq = prev; }
    }, ms);
  };
})();
function _s03Stale(){ try{ return window.__s03CbSeq !== null && typeof state !== "undefined" && window.__s03CbSeq !== (state.mountSeq || 0); }catch(e){ return false; } }
let isPlaying=false,""")
patch("""function play(src, onEnd){
  stopAudio(); setPlaying(true);""",
      """function play(src, onEnd){
  if(_s03Stale()) return;   /* [s03-stale-page] an earlier page's timer: its line is not this page's */
  stopAudio(); setPlaying(true);""")
patch("""function setNavActive(on){
  const btn = $("navBtn");""",
      """function setNavActive(on){
  if(on && _s03Stale()) return;   /* [s03-stale-page] */
  const btn = $("navBtn");""")
patch("""function mountSlide(idx){
  state.mountSeq = (state.mountSeq || 0) + 1;""",
      """function mountSlide(idx){
  state.mountSeq = (state.mountSeq || 0) + 1;
  window.__s03CbSeq = null;   /* [s03-stale-page] what runs from here on belongs to this page */""")

# [s03-idle-bg] user 2026-12-23 «inactive रहने पर idle VO / background audio शुरू होता है; उसी समय tab background, screen sleep,
# device lock या AudioContext suspend हो जाए तो VO नहीं सुनाई देता पर isPlaying / vo-lock / spk-busy अटके रहते हैं - speaker,
# answers, Next dead». The three idle voices (the engine's quiet reminder, the hint ladder's idle hint, the teach pages' «इस बटन
# पर टैप कीजिए») ran on wall-clock time, so they fired in a hidden tab / on a locked screen into a context the page itself had
# suspended. Now (no change to their timings or lines):
#  - window.__s03IdleOk(): page visible, window focused, voice context running, nothing speaking / revealing / demoing, no
#    line still downloading, and the child has touched the page since it last went away (hidden, pagehide, blur). All three
#    idle voices hold their quiet clock while it is false, so after a return the clock starts on the child's next touch;
#  - back on the page (visible / focus / pageshow): the context is resumed, then 1.5 s and 3.5 s later a lock with nothing
#    really sounding (no running clip, no playing <audio>, no download) ends the line the normal way; leftover grey classes
#    with no voice are taken off;
#  - a tap on a GREY speaker while no voice is really sounding (a dead lock) clears it and replays the page as its own tap
#    would; while a voice really plays the grey speaker still takes no tap, as before.
patch("""/* [qa-ref] LOCKS (QA): no pinch""",
      """/* [s03-idle-bg] idle voices only in the foreground; a return to the page clears a lock with no sound behind it */
(function(){
  let away = false, focused = true;
  const B = ()=> document.body;
  const ctxRun = ()=>{ try{ return !!(_voiceAC && _voiceAC.state === "running"); }catch(e){ return false; } };
  const live = ()=>{ try{
    if(currentVoiceSource && ctxRun()) return true;
    if(currentAudio && !currentAudio.paused && !currentAudio.ended) return true;
    if(window.speechSynthesis && speechSynthesis.speaking) return true;
  }catch(e){} return false; };
  const loading = ()=> (window.__s03PlayWait || 0) > 0;
  window.__s03VoLive = live;
  window.__s03IdleOk = ()=>{ try{
    return !away && focused && !document.hidden && ctxRun() && !isPlaying && !loading()
           && !(typeof state !== "undefined" && (state.revealing || state.demoRunning));
  }catch(e){ return false; } };
  function endStale(){ try{
    if(document.hidden) return;
    if(isPlaying){ if(!live() && !loading()){ if(!(window.__s03VoFinish && window.__s03VoFinish())) stopAudio(); } return; }
    const b = B(); if(!b) return;
    b.classList.remove("vo-lock", "vo-busy");
    if(b.classList.contains("spk-busy") && performance.now() - (window.__s03VoEnd || 0) > 1500
       && !(typeof state !== "undefined" && (state.revealing || state.demoRunning))) b.classList.remove("spk-busy");
  }catch(e){} }
  const gone = ()=>{ away = true; };
  const back = ()=>{ if(document.hidden) return; try{ _resumeVoiceAudio(); }catch(e){} setTimeout(endStale, 1500); setTimeout(endStale, 3500); };
  document.addEventListener("visibilitychange", ()=>{ if(document.hidden) gone(); else back(); });
  window.addEventListener("pagehide", gone);
  window.addEventListener("blur", ()=>{ focused = false; gone(); });
  window.addEventListener("focus", ()=>{ focused = true; back(); });
  window.addEventListener("pageshow", back);
  const touch = ()=>{ if(!document.hidden){ away = false; focused = true; } };
  ["pointerdown", "touchstart", "keydown"].forEach(ev => document.addEventListener(ev, touch, true));
  /* a tap on a grey speaker over a dead lock: clear it, then the speaker's own tap (replay, Next line, hint 3) */
  document.addEventListener("pointerdown", e => { try{
    const b = B(); if(!b || b.classList.contains("is-start") || typeof state === "undefined") return;
    if(!(isPlaying || b.classList.contains("spk-busy") || b.classList.contains("s03-spk-hold") || b.classList.contains("vo-lock"))) return;
    const x = e.clientX, y = e.clientY;
    const chip = [...document.querySelectorAll("#audioChip, #stage .tut-audio")].find(c => { const r = c.getBoundingClientRect();
      return r.width > 0 && getComputedStyle(c).display !== "none" && getComputedStyle(c).visibility !== "hidden"
             && x >= r.left && x <= r.right && y >= r.top && y <= r.bottom; });
    if(!chip) return;
    if(live() || loading() || state.locked || state.revealing || state.demoRunning) return;   /* a real voice / step: grey as before */
    if(isPlaying){ if(!(window.__s03VoFinish && window.__s03VoFinish())) stopAudio(); }
    if(isPlaying) return;                                       /* the page's next line has started: that is its voice */
    window.__spkIntro = false;
    b.classList.remove("spk-busy", "s03-spk-hold", "vo-lock", "vo-busy");
    try{ _resumeVoiceAudio(); }catch(_){}
    setTimeout(()=>{ try{ if(!isPlaying) chip.click(); }catch(_){} }, 0);
  }catch(err){} }, true);
})();
/* [qa-ref] LOCKS (QA): no pinch""")
patch("""    if(state.locked || state.hintActive || isPlaying || state.revealing || state.demoRunning){ _idleSince = 0; return; }""",
      """    if(state.locked || state.hintActive || isPlaying || state.revealing || state.demoRunning){ _idleSince = 0; return; }
    if(window.__s03IdleOk && !window.__s03IdleOk()){ _idleSince = 0; return; }   /* [s03-idle-bg] */""")
patch("""        if(isPlaying || state.revealing || state.demoRunning){ arm(); return; }""",
      """        if(isPlaying || state.revealing || state.demoRunning){ arm(); return; }
        if(window.__s03IdleOk && !window.__s03IdleOk()){ spentAt = 0; arm(); return; }   /* [s03-idle-bg] the clock restarts in the foreground */""")

out = os.path.join(ROOT, "HI03H11_L01_S03.html")
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(html)
# index.html: the same page, so a static host (Vercel) serves the game at "/" instead of a 404
with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8", newline="\n") as f:
    f.write(html)
print("wrote", out, len(html), "bytes;", len(card["slides"]), "slides;", len(audio_ids), "audio;", len(images), "images")
