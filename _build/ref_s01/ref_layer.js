/* [s03-wrap-keep] user 2026-12-23 «live पर VO ग्लिच / पूरा VO बंद; dev tool से आगे-पीछे जाने पर ग्लिच» - found: the parts below that wrap the
   engine's play() and mountSlide() each looked for its OWN mark on the outermost function and, not seeing it, wrapped again;
   no wrapper carried the others' marks, so two or more of them took turns for good (~38 wraps a second on play, ~21 on
   mountSlide). The chain grew without end: ~900 layers after 5 s, ~7,200 after 2 min, and at ~4 min every play() threw
   «Maximum call stack size exceeded» - no voice anywhere; long before that each voice restarted the read-along / cue
   highlights hundreds of times and each page change ran every layer's work. Every wrapper now passes on the marks of the
   function it wraps (as [s03-spk-sure] already did), so each part wraps once and the chain stays a few layers deep. */
window.__s03Inherit = function(w, old){ try{ Object.keys(old).forEach(k => { try{ if(!(k in w)) w[k] = old[k]; }catch(e){} }); }catch(e){} return w; };
/* ============================================================== [s03-ref] HI03H11_L01_S01's QA behaviour, for this engine
   Ported from github.com/Prashantkumar12345678/Bindu-aur-Chandrabindu @2c13779 (HI03H11_L01_S01/index.html); each part
   names the place it comes from. Runs after the engine and the FLN kit (fln_kit.js). Every part is wrapped so a throw
   here can never take the lesson down. */
(function(){
  "use strict";
  const guard = (fn)=>{ try{ fn(); }catch(e){ try{ console.warn("[s03-ref]", e && e.message); }catch(_){} } };

  /* ---- [r28] the hole in the sky sits on the cover card, measured (ref _fitSkyHole, index.html 7735) ---- */
  function fitSkyHole(){
    const card = document.querySelector(".sg-card"), sky = document.querySelector(".sg-sky");
    if(!card || !sky) return;
    const r = card.getBoundingClientRect();
    if(!r.width || !r.height) return;          // gate hidden: leave the last good values in place
    const bleed = 12;
    sky.style.setProperty("--sg-hole-w", (r.width  + bleed * 2) + "px");
    sky.style.setProperty("--sg-hole-h", (r.height + bleed * 2) + "px");
    sky.style.setProperty("--sg-hole-x", (r.left - bleed) + "px");
    sky.style.setProperty("--sg-hole-y", (r.top  - bleed) + "px");
  }
  window._fitSkyHole = fitSkyHole;
  window.addEventListener("resize", ()=> guard(fitSkyHole));
  if(window.visualViewport) window.visualViewport.addEventListener("resize", ()=> guard(fitSkyHole));
  window.addEventListener("load", ()=> guard(fitSkyHole));
  [0, 300, 900, 2000, 4000].forEach(ms => setTimeout(()=> guard(fitSkyHole), ms));   // the card eases in

  /* ---- [r98/r103] the cover's Play button appears once the greeting is over, with a pop (ref index.html 22582) ---- */
  guard(function playButtonAppears(){
    const hook = ()=>{
      const b = document.getElementById("sgBtn"); if(!b) return false;
      let held = false, ob = null;
      const chk = ()=>{
        const waiting = b.disabled || b.classList.contains("sg-waiting");
        if(waiting){ held = true; return; }
        if(!held) return;
        if(ob){ ob.disconnect(); ob = null; }
        if(!b.classList.contains("lt-play-shown")){ b.classList.add("lt-play-shown");
          /* [HI03] user 2026-12-09 «play button ka sfx jab aata hai»: a pop as the button comes up */
          if(typeof playSfx === "function" && document.body.classList.contains("is-start")) playSfx("sfx_pop"); }
      };
      ob = new MutationObserver(chk);
      ob.observe(b, { attributes:true, attributeFilter:["class", "disabled"] });
      chk();
      return true;
    };
    if(!hook()) document.addEventListener("DOMContentLoaded", hook);
  });

  /* ---- [HI03] QA 12-08 #1 #3 #6: while a voice line plays (and 1.2 s after) body.hi03-vo is on; आगे is marked
     .hi03-seen once it has been shown in colour (ref index.html 7782) ---- */
  guard(function(){
    let lastOn = 0;
    setInterval(()=>{
      const now = performance.now(), on = (typeof isPlaying !== "undefined" && isPlaying);
      if(on) lastOn = now;
      /* [s03-spk-repo] (Bindu-aur-Chandrabindu BUG_01 / BUG_06): from a speaker tap until its voice has started (at most
         6 s) count as busy too, so आगे is grey from the tap itself, not only once the voice starts */
      const ra = window.__hi03ReplayAt;
      if(ra && (on || now - ra > 6000)) window.__hi03ReplayAt = 0;
      const busy = on || (lastOn && now - lastOn < 1200) || !!window.__hi03ReplayAt;
      if(document.body && document.body.classList.contains("hi03-vo") !== !!busy) document.body.classList.toggle("hi03-vo", !!busy);
      const nb = document.getElementById("navBtn");
      if(nb){ if(!nb.classList.contains("active")) nb.classList.remove("hi03-seen");
              else if(!busy) nb.classList.add("hi03-seen"); }
    }, 60);
  });

  /* ---- (7) the page behind each screen (ref 12-08): the meadow behind the picking / sorting screens, the plain light
     page behind the sentence screens, white behind the teach screens ---- */
  const MEADOW = { TRAIN_TAP:1, PICK_CONJ:1, TRAIN_SORT:1 }, PLAIN = { SENTENCE_COMPLETE:1, WORD_HUNT:1 };
  function pageFor(slide){
    const b = document.body; if(!b) return;
    b.classList.remove("s03-bg-meadow", "s03-bg-plain");
    if(!slide || slide.phase === "tutorial") return;
    if(MEADOW[slide.type]) b.classList.add("s03-bg-meadow");
    else if(PLAIN[slide.type]) b.classList.add("s03-bg-plain");
  }

  /* ---- (6) the question line at 36 px: a line too long for the band steps down until it fits (never below 26) ---- */
  function fitBand(){
    const t = document.getElementById("promptText"); if(!t) return;
    t.style.fontSize = "";
    const box = t.parentElement; if(!box || !t.textContent) return;
    let fs = parseFloat(getComputedStyle(t).fontSize) || 36;
    const room = ()=> box.clientWidth - (t.offsetLeft - box.offsetLeft) - 24;
    let guardN = 0;
    while(t.scrollWidth > room() && fs > 26 && guardN++ < 20){ fs -= 1; t.style.fontSize = fs + "px"; }
  }

  /* ---- READ-ALONG: the word being said lights (ref 12-03 hl-say: orange, a touch bigger) ----
     CARD.word_times[clip] = [[start_ms, end_ms, word], ...], read from the voice's own word boundaries
     (_build/gen_word_times.py). While a clip plays, each word lights on screen for exactly its own stretch of the
     clip. The clock is the clip's: a Web Audio source's start moment (__swcAt, set by the celebration wrapper's
     AudioBufferSourceNode.start hook) or the <audio> element's currentTime when opened as a file. */
  const WT = (typeof CARD !== "undefined" && CARD.word_times) || {};
  const PUNCT = /[।॥,.!?;:"'‘’“”()\-–—\s]/g;
  const norm = (s)=> (s || "").replace(PUNCT, "");
  const LEAF = ".ink-glyph, .tr-word, .wh-txt, .nm-word, .sc-optlbl, .tr-cardlbl";
  /* on screen for real: laid out, not in the question band, and neither it nor any box around it is hidden or faded
     out (a card waiting for its turn is opacity 0 on an ancestor) */
  function visible(el){
    if(!el.isConnected || el.offsetParent === null) return false;
    if(el.closest(".prompt-band")) return false;
    for(let n = el; n && n.id !== "stage"; n = n.parentElement){
      const cs = getComputedStyle(n);
      if(cs.visibility === "hidden" || cs.display === "none" || parseFloat(cs.opacity) < 0.15) return false;
    }
    return true;
  }
  /* a span holding several words (the sentence around a blank) is split once into one span per word */
  function splitWords(el){
    if(el.dataset.s03rw || el.children.length) return;
    const txt = el.textContent; if(!/\S\s+\S/.test(txt)) return;
    el.dataset.s03rw = "1";
    el.innerHTML = txt.split(/(\s+)/).map(p => /\S/.test(p) ? '<span class="s03-rw">' + p.replace(/[&<>]/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;" })[c]) + "</span>" : p).join("");
  }
  function candidates(){
    const st = document.getElementById("stage"); if(!st) return [];
    st.querySelectorAll(".sc-pre, .sc-post").forEach(splitWords);
    const out = [];
    st.querySelectorAll(LEAF + ", .s03-rw").forEach(el => {
      if(el.querySelector(".s03-rw")) return;            // its words are lit one by one instead
      if(el.classList.contains("ink-glyph") && el.querySelector(".tr-word, .wh-txt, .nm-word")) return;
      /* [s03-hl-letter] user 2026-12-13: on the T1/T2 cards only the letter lights (त / त्त, क / क्क), never the whole word */
      if(el.closest(".nm-word")) return;
      if(visible(el)) out.push(el);
    });
    return out;
  }
  let RA = null;
  function raClear(){ document.querySelectorAll("#stage .hl-say").forEach(e => e.classList.remove("hl-say")); }
  function raStop(){ if(RA){ RA.dead = true; RA = null; } raClear(); }
  function raStart(src){
    raStop();
    const id = String(src || "").split("/").pop().split("?")[0].replace(/\.[a-z0-9]+$/i, "");
    const times = WT[id]; if(!times || !times.length) return;
    const gen = (typeof _audioGen !== "undefined") ? _audioGen : null;
    /* the i-th «के» of the line lights the i-th «के» on screen */
    const occ = {}; const plan = times.map(([s, e, w]) => { const k = norm(w); occ[k] = (occ[k] || 0); return { s, e, k, n: occ[k]++ }; });
    const me = RA = { dead:false };
    let lit = null;
    /* [s03-ra-fix] user 2026-12-15 «on a wrong answer the hint VO lights words that are not what it is saying» (G9/G10):
       read-along lit ANY on-screen word equal to ANY word in ANY clip - so a hint «फिर से पढ़िए…» lit the sentence's «से»,
       a prompt «कहानी में…» lit the story's «में», and Hint 2 (which replays the sentence) lit every word although the
       SME's Hint 2 lights only the target words. Now:
         (1) nothing lights while a hint / reveal rung is running (the engine marks it .hint-locked) - the rung's own
             visuals (is-reading, hint2_hl, the reveal glow) are the only highlight then;
         (2) a clip lights words only if it READS the screen: at least 80 % of its words (counting repeats) are on screen.
             Prompts, hints, praise and feedback that merely mention a screen word light nothing;
         (3) the n-th «के» of a line lights the n-th «के» on screen, or nothing - never the last one again. */
    const hintOn = ()=> !!document.querySelector("#stage .hint-locked");
    let reads = null;                                    // decided once, when the first word is due (the screen is up)
    const readsScreen = ()=>{
      const have = {};
      candidates().forEach(el => { const k = norm(el.textContent); if(k) have[k] = (have[k] || 0) + 1; });
      const words = plan.filter(x => x.k);
      if(!words.length) return false;
      const hit = words.filter(x => (have[x.k] || 0) > x.n).length;
      return hit / words.length >= 0.8;
    };
    (function tick(){
      if(me.dead) return;
      const live = (typeof _audioGen === "undefined" || _audioGen === gen) && (typeof isPlaying === "undefined" || isPlaying);
      if(!live){ if(RA === me) raStop(); return; }
      if(hintOn()){ if(lit){ raClear(); lit = null; } requestAnimationFrame(tick); return; }
      let t = null;
      try{
        if(typeof currentVoiceSource !== "undefined" && currentVoiceSource && currentVoiceSource.__swcAt != null)
          t = performance.now() - currentVoiceSource.__swcAt;
        else if(typeof currentAudio !== "undefined" && currentAudio && !currentAudio.paused && currentAudio.currentTime > 0)
          t = currentAudio.currentTime * 1000;
      }catch(e){}
      let want = null;
      if(t != null){ const p = plan.find(x => t >= x.s && t < x.e); if(p) want = p; }
      if(want && reads === null) reads = readsScreen();
      if(reads === false){ if(RA === me) raStop(); return; }   /* (2) not a reading of the screen: stay dark */
      if(want !== lit){
        raClear(); lit = want;
        if(want){
          const els = candidates().filter(el => norm(el.textContent) === want.k);
          const el = els[want.n];                         /* (3) */
          if(el) el.classList.add("hl-say");
        }
      }
      requestAnimationFrame(tick);
    })();
  }

  /* ---- [s03-bin-say] user 2026-12-15 «G6: when the voice says त्त the त्त box is highlighted, its letters too, with a light
     pulse; when it says ल्ल, the ल्ल box». On a sort screen, a spoken word equal to a bin's label (.tr-label) lights that
     bin (.s03-bin-say: orange rim and fill, orange letter tab - ref_layer.css) from the word's start for a comfortable
     stretch: at least 1.1 s, but never into the next bin's word, so the two never overlap. Over that stretch the bin
     pulses twice, gently (scale 1 -> 1.04 -> 1 -> 1.025 -> 1), ending exactly at its own size. Driven by the clip's clock,
     like the read-along; a stop / page change clears it. ---- */
  let BIN = null;
  function binClear(){ document.querySelectorAll("#stage .s03-bin-say").forEach(e => e.classList.remove("s03-bin-say")); }
  function binStop(){ if(BIN){ BIN.dead = true; BIN.timers.forEach(clearTimeout); BIN = null; } binClear(); }
  function binStart(src){
    const coaches = [...document.querySelectorAll("#stage .tr-coach")].filter(c => c.querySelector(".tr-label"));
    if(!coaches.length) return;
    const id = String(src || "").split("/").pop().split("?")[0].replace(/\.[a-z0-9]+$/i, "");
    const times = WT[id]; if(!times || !times.length) return;
    const byLabel = {}; coaches.forEach(c => { const k = norm(c.querySelector(".tr-label").textContent); if(k) byLabel[k] = c; });
    const hits = times.map(([s0, e0, w]) => ({ s: s0, e: e0, c: byLabel[norm(w)] })).filter(x => x.c);
    if(!hits.length) return;                             /* a clip with no bin word leaves a running highlight to finish */
    binStop();
    hits.forEach((h, i) => { const nx = hits[i + 1]; h.end = Math.max(h.e, h.s + 1100); if(nx) h.end = Math.min(h.end, nx.s - 40); });
    const me = BIN = { dead:false, timers:[] };
    const gen = (typeof _audioGen !== "undefined") ? _audioGen : null;
    const still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let t0 = null;
    (function wait(){                                    /* find the clip's own start moment, then schedule on it */
      if(me.dead) return;
      if(typeof _audioGen !== "undefined" && _audioGen !== gen){ binStop(); return; }
      try{
        if(typeof currentVoiceSource !== "undefined" && currentVoiceSource && currentVoiceSource.__swcAt != null) t0 = currentVoiceSource.__swcAt;
        else if(typeof currentAudio !== "undefined" && currentAudio && !currentAudio.paused && currentAudio.currentTime > 0) t0 = performance.now() - currentAudio.currentTime * 1000;
      }catch(e){}
      if(t0 == null){ requestAnimationFrame(wait); return; }
      const now = performance.now() - t0;
      hits.forEach(h => {
        const on = Math.max(0, h.s - now), dur = Math.max(300, h.end - Math.max(h.s, now));
        if(h.end <= now) return;
        me.timers.push(setTimeout(()=>{
          if(me.dead || !h.c.isConnected) return;
          binClear(); h.c.classList.add("s03-bin-say");
          if(!still && h.c.animate) h.c.animate([{ scale:"1" }, { scale:"1.04", offset:.25 }, { scale:"1", offset:.5 }, { scale:"1.025", offset:.75 }, { scale:"1" }],
                                                { duration: dur, easing:"ease-in-out" });
          me.timers.push(setTimeout(()=>{ if(!me.dead) h.c.classList.remove("s03-bin-say"); }, dur));
        }, on));
      });
    })();
  }

  /* ---- [s03-t3-sumpulse] user 2026-12-16 «T3: आख़िर में जब वो बोलती है अम्मा, बच्चे, गुब्बारा - तब इन्हें हल्का-हल्का पल्स करना, VO के
     सीक्वेंस में». The summary clip names the three words at the end; each word's chip gives ONE soft pulse (scale 1 → 1.06 → 1)
     exactly while its word is spoken. The moments are measured on the recording itself (its loudness envelope: अम्मा 5.58-6.00 s,
     बच्चे 6.50-7.03 s, गुब्बारा 7.42-8.17 s), not the approximate word table. Scheduled on the clip's own clock; a new clip or a
     page change cancels it. ---- */
  const SUMPULSE = { vo_t3_summary: [[5580, 6000, "अम्मा"], [6500, 7030, "बच्चे"], [7420, 8170, "गुब्बारा"]],
    /* [s03-g6-boxpulse] user 2026-12-17 «VO के साथ एक-एक box pulsate होगा»: the user's recording «जिन शब्दों में त दो बार है, उन्हें इस
       डिब्बे में डालिए। जिन शब्दों में ल दो बार है, …» - the त्त box beats from «त दो बार» to «डालिए» (1.34-3.94 s), then the ल्ल box
       (5.28-7.82 s); timings from the recording (word-aligned). box:true = a .tr-coach found by its label. */
    vo_g6_prompt: [[1340, 3940, "त्त", true], [5280, 7820, "ल्ल", true]] };
  let SP = null;
  function spStop(){ if(SP){ SP.dead = true; SP.timers.forEach(t => { if(t && t.a){ try{ t.a.cancel(); }catch(e){} } else clearTimeout(t); }); SP = null; } }
  function spStart(src){
    const id = String(src || "").split("/").pop().split("?")[0].replace(/\.[a-z0-9]+$/i, "");
    const list = SUMPULSE[id]; if(!list) return;                     /* other sounds (sfx, names) leave a running pulse alone */
    spStop();
    if(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const chips = [...document.querySelectorAll("#stage .wh-w")];
    const boxes = [...document.querySelectorAll("#stage .tr-coach")];
    const boxOf = w => boxes.find(b => { const l = b.querySelector(".tr-car, .tr-label, .tr-lbl") || b; return norm(l.textContent).indexOf(norm(w)) >= 0; });
    const hits = list.map(([s0, e0, w, box]) => box ? ({ s: s0, e: e0, box: true, c: boxOf(w) }) : ({ s: s0, e: e0, c: chips.find(c => { const t = c.querySelector(".wh-txt"); return norm(t ? t.textContent : c.textContent).indexOf(norm(w)) === 0; }) }))   /* the ink painter repeats the word inside its chip */.filter(h => h.c && h.c.animate);
    if(!hits.length) return;
    const me = SP = { dead:false, timers:[] };
    const gen = (typeof _audioGen !== "undefined") ? _audioGen : null;
    let t0 = null;
    (function wait(){
      if(me.dead) return;
      if(typeof _audioGen !== "undefined" && _audioGen !== gen){ spStop(); return; }
      try{
        if(typeof currentVoiceSource !== "undefined" && currentVoiceSource && currentVoiceSource.__swcAt != null) t0 = currentVoiceSource.__swcAt;
        else if(typeof currentAudio !== "undefined" && currentAudio && !currentAudio.paused && currentAudio.currentTime > 0) t0 = performance.now() - currentAudio.currentTime * 1000;
      }catch(e){}
      if(t0 == null){ requestAnimationFrame(wait); return; }
      const now = performance.now() - t0;
      hits.forEach(h => {
        if(h.e <= now) return;
        const dur = Math.max(650, h.e - h.s + 120);
        me.timers.push(setTimeout(()=>{
          if(me.dead || !h.c.isConnected) return;
          if(typeof _audioGen !== "undefined" && _audioGen !== gen) return;   /* the clip was replaced: no late pulse */
          if(h.box){ const n = Math.max(1, Math.round((h.e - h.s) / 850));            /* a soft beat every ~.85 s through the phrase */
            const a = h.c.animate([{ scale:"1" }, { scale:"1.045", offset:.5 }, { scale:"1" }], { duration: (h.e - h.s) / n, iterations: n, easing:"ease-in-out" });
            me.timers.push({ a }); return; }
          h.c.animate([{ scale:"1" }, { scale:"1.06", offset:.45 }, { scale:"1" }], { duration: dur, easing:"ease-in-out" });
        }, Math.max(0, h.s - now)));
      });
    })();
  }

  /* hook the engine's one voice entry point and its page mount */
  guard(function(){
    if(typeof window.play === "function" && !window.play.__s03ra){
      const _play = window.play;
      window.play = window.__s03Inherit(function(src){ const r = _play.apply(this, arguments); guard(()=> raStart(src)); guard(()=> binStart(src)); guard(()=> spStart(src)); return r; }, _play);
      window.play.__s03ra = true;
    }
    if(typeof window.stopAudio === "function" && !window.stopAudio.__s03ra){
      const _stop = window.stopAudio;
      window.stopAudio = function(){ guard(raStop); return _stop.apply(this, arguments); };   /* [s03-bin-say] a bin highlight finishes its short stretch even across the engine's stop-before-play; a page change ends it */
      window.stopAudio.__s03ra = true;
    }
    if(typeof window.mountSlide === "function" && !window.mountSlide.__s03ra){
      const _mount = window.mountSlide;
      window.mountSlide = window.__s03Inherit(function(idx){
        guard(raStop); guard(binStop); guard(spStop);
        const r = _mount.apply(this, arguments);
        guard(()=> pageFor(CARD.slides[idx]));
        guard(fitBand); setTimeout(()=> guard(fitBand), 60); setTimeout(()=> guard(fitBand), 600);
        return r;
      }, _mount);
      window.mountSlide.__s03ra = true;
    }
    /* a page mounted before these hooks existed (?slide=N mounts inside boot()) gets its page now */
    if(typeof state !== "undefined" && !document.body.classList.contains("is-start")) guard(()=>{ pageFor(CARD.slides[state.idx]); fitBand(); });
    if(window.document && document.fonts && document.fonts.ready) document.fonts.ready.then(()=> guard(fitBand));
    window.addEventListener("resize", ()=> guard(fitBand));
    /* the landing and the end screen have their own page colour. Only touch the class when it is there:
       classList.remove() rewrites the attribute even when nothing changes, which would wake this observer
       again - for ever (the ref's warning at its play-button observer) */
    new MutationObserver(()=> guard(()=>{
      const b = document.body, c = b.classList;
      if((c.contains("is-start") || c.contains("is-end")) && (c.contains("s03-bg-meadow") || c.contains("s03-bg-plain")))
        c.remove("s03-bg-meadow", "s03-bg-plain");
    })).observe(document.body, { attributes:true, attributeFilter:["class"] });
  });
})();

/* ---- [HI03] the reference's idle nudge on teach screens (ref index.html 20475, user 2026-12-09 «idle pe screen mein T1 se
   T6 mein bole "is button pe tap kijiye"»; the QA 2026-12-08 #5 «T2 par idle VO nahi hai» fix in this lesson's form - its
   T1-T3 are watch-only, so the quiet that needs a voice is the one after आगे has come up): once आगे is up in colour and
   nothing is playing, 14 s with no tap or key says «इस बटन पर टैप कीजिए।» with the hand on आगे, again after every further
   14 s of quiet ([s03-idle14] user 2026-12-15; was 10 s). While that line plays, body.hi03-navnudge keeps आगे in colour and pressable. ---- */
(function(){
  const guard = (fn)=>{ try{ fn(); }catch(e){ try{ console.warn("[nav-idle]", e && e.message); }catch(_){} } };
  const NUDGE_ID = "vo_nav_nudge";
  const NUDGE_SRC = "assets/Audio/" + NUDGE_ID + ".ogg";
  let quietSince = 0, nudgeAt = -1;
  const touch = ()=>{ if(quietSince) quietSince = performance.now(); };
  ["pointerdown", "keydown"].forEach(ev => document.addEventListener(ev, touch, true));
  setInterval(()=> guard(()=>{
    if(typeof CARD === "undefined" || typeof state === "undefined") return;
    const sl = CARD.slides[state.idx], nb = document.getElementById("navBtn"), b = document.body;
    const playing = (typeof isPlaying !== "undefined" && isPlaying);
    if(b && b.classList.contains("hi03-navnudge") && (state.idx !== nudgeAt || (!b.classList.contains("hi03-vo") && !playing)))
      b.classList.remove("hi03-navnudge");
    const ok = !!(sl && sl.phase === "tutorial" && nb && nb.classList.contains("active") && nb.classList.contains("hi03-seen")
               && b && !b.classList.contains("is-start") && !b.classList.contains("hi03-vo") && !playing && !state.locked
               && !(window.__s03IdleOk && !window.__s03IdleOk()));   /* [s03-idle-bg] not in the background / before the next touch */
    if(!ok){ quietSince = 0; return; }
    /* [s03-idle14] the 14 s run from the moment the voice stopped: body.hi03-vo lingers 1.2 s after every line, so the
       quiet clock starts 1.2 s back */
    if(!quietSince){ quietSince = performance.now() - 1200; return; }
    if(performance.now() - quietSince < 14000) return;   /* [s03-idle14] user 2026-12-15: 14 s (was 10 s) */
    quietSince = 0;
    nudgeAt = state.idx; b.classList.add("hi03-navnudge");
    /* [s03-nonavhand] user 2026-12-23 «नेक्स्ट बटन पे हैंड की नीड नहीं, रिमूव कर दो»: the idle line plays, with no hand on आगे */
    play(NUDGE_SRC, ()=>{});   /* [s03-spk-repo] as in Bindu-aur-Chandrabindu: the hand stays on आगे after the line, until a tap */
  }), 200);
  if(document.getElementById("navBtn")) document.getElementById("navBtn").addEventListener("click", ()=>{ quietSince = 0; guard(()=>{ if(typeof stopNudge === "function") stopNudge(); }); }, true);
})();

/* ==== [s03-t3] user 2026-12-14: T3's demo, one word at a time, on the voice's own clock (CARD.word_times):
     «अम्मा» is said    -> the word is highlighted orange (no pulse)
     «म (दो बार)» is said -> only its double consonant stays orange in the word, an animated arrow comes below it,
                           then the letter pill («म्म») below the arrow
   window.S03_T3STEP(chip, token, clipSrc, reveal) is called by the WORD_HUNT demo (ref_port.py). ==== */
(function(){
  "use strict";
  /* [s03-t3-draw] user 2026-12-14: the arrow DRAWS itself, like a pen - the shaft top to bottom, then the head - once,
     then stays still (no bob, no pulse). pathLength=1 lets a 1-long dash be "drawn" by its offset going 1 -> 0. */
  const ARROW = '<svg viewBox="0 0 30 38" aria-hidden="true">' +
                '<path class="ar-shaft" pathLength="1" d="M15 3 V32" fill="none" stroke="#FF8A00" stroke-width="5" stroke-linecap="round"/>' +
                '<path class="ar-head" pathLength="1" d="M5 23 L15 34 L25 23" fill="none" stroke="#FF8A00" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  let _cx = null;
  /* orange over the conjunct alone: its start / end in the word, measured with the word's own font; above the
     headline stays navy (a े / ि sign over the conjunct belongs to the matra) */
  function paintConj(t, word, conj){
    const at = word.indexOf(conj); if(at < 0) return;
    const cs = getComputedStyle(t), cx = (_cx = _cx || document.createElement("canvas").getContext("2d", { willReadFrequently:true }));
    const font = cs.fontWeight + " " + cs.fontSize + " " + cs.fontFamily; cx.font = font;
    const full = cx.measureText(word).width; if(!full) return;
    const pl = parseFloat(cs.paddingLeft) || 0, pr = parseFloat(cs.paddingRight) || 0;
    const k = (t.clientWidth - pl - pr) / full || 1;
    const a = cx.measureText(word.slice(0, at)).width, b = cx.measureText(word.slice(0, at + conj.length)).width;
    t.style.setProperty("--cfA", (pl + a * k).toFixed(2) + "px");
    t.style.setProperty("--cfB", (pl + b * k).toFixed(2) + "px");
    try{
      const fpx = parseFloat(cs.fontSize) || 40, W = Math.ceil(full) + 8, H = Math.ceil(fpx * 1.5), cv = cx.canvas;
      cv.width = W; cv.height = H; cx.font = font; cx.clearRect(0, 0, W, H); cx.fillStyle = "#000"; cx.textBaseline = "alphabetic";
      cx.fillText(word, 0, Math.round(fpx * 1.05));
      const px = cx.getImageData(0, 0, W, H).data, cnt = []; let hb = -1, hc = 0;
      for(let Y = 0; Y < H; Y++){ let c = 0; for(let X = 0; X < W; X++) if(px[(Y * W + X) * 4 + 3] > 60) c++; cnt[Y] = c; if(c > hc){ hc = c; hb = Y; } }
      let ht = hb; while(ht > 0 && cnt[ht - 1] > hc * .5) ht--;
      const above = Math.round(fpx * 1.05) - ht, mm = cx.measureText(word), asc = mm.fontBoundingBoxAscent, desc = mm.fontBoundingBoxDescent;
      const lhv = parseFloat(cs.lineHeight), lh = isNaN(lhv) ? asc + desc : lhv;
      /* an inline element's background box is the font's content area (its top = the ascent above the baseline) */
      const by = cs.display === "inline" ? asc : (parseFloat(cs.paddingTop) || 0) + (lh - (asc + desc)) / 2 + asc;
      t.style.setProperty("--cfTop", (by - above - 1).toFixed(2) + "px");
    }catch(e){}
    /* EXACT, when it can be done: the letter's own ink = the word drawn up to the end of the letter («लड्ड») minus
       the word up to its start («ल»). A stacked conjunct (ड्ड) with its ू right under it, or a े / ी over it, cannot
       be told apart by straight cuts - by ink it can. An orange copy of the word shows through that ink only; the
       word itself stays navy. Falls back to the cut gradient above if anything is missing. */
    try{
      /* [s03-deep] room on every side of the word: a deep ू / ु under a stacked conjunct (उल्लू, लड्डू), a tall ि / ै, a left
         overhang - whatever falls outside the mask box disappears (the ू of उल्लू lost its hook) */
      const fpx = parseFloat(cs.fontSize) || 40, PADX = Math.ceil(fpx * 0.4), W = Math.ceil(full) + PADX + Math.ceil(fpx * 1.2),   /* a ू / ु / ृ curl overhangs the word's right edge */ H = Math.ceil(fpx * 2.6), base = Math.round(fpx * 1.5);
      /* [s03-sharp] the masks at the screen's real pixel density (device pixels x the stage scale), drawn into a W x H
         (CSS px) mask box - a 1x mask stretched on a sharp screen made the orange / navy join soft and fringed */
      const _k = (t.getBoundingClientRect().width / (t.offsetWidth || 1)) || 1;
      const R = Math.max(1, Math.min(4, Math.round((window.devicePixelRatio || 1) * _k * 2) / 2));
      const WR = Math.ceil(W * R), HR = Math.ceil(H * R);
      const draw = (s)=>{ const c2 = document.createElement("canvas"); c2.width = WR; c2.height = HR; const g = c2.getContext("2d", { willReadFrequently:true });
        g.scale(R, R); g.font = font; g.fillStyle = "#000"; g.textBaseline = "alphabetic"; g.fillText(s, PADX, base); return { c: c2, d: g.getImageData(0, 0, WR, HR).data }; };
      const A = draw(word.slice(0, at)), B = draw(word.slice(0, at + conj.length));
      const img = { data: new Uint8ClampedArray(WR * HR * 4) };
      const inA = (X, Y)=>{ for(let dy = -1; dy <= 1; dy++) for(let dx = -1; dx <= 1; dx++){ const x = X + dx, y = Y + dy;
        if(x >= 0 && y >= 0 && x < WR && y < HR && A.d[(y * WR + x) * 4 + 3] > 40) return true; } return false; };   // A grown by 1 device px: no orange fringe
      let n = 0;
      for(let Y = 0; Y < HR; Y++) for(let X = 0; X < WR; X++){
        const i = (Y * WR + X) * 4, a = B.d[i + 3];
        if(a > 0 && !inA(X, Y)){ img.data[i + 3] = a; n++; }
      }
      if(!n) throw 0;
      /* [s03-t3-clean] the word itself is transparent; a navy copy shows through «everything but the letter», an orange
         copy through «the letter» (its area grown by 1 device px); the two masks add up to exactly 1 at every pixel */
      const D = new Uint8ClampedArray(WR * HR);
      for(let Y = 0; Y < HR; Y++) for(let X = 0; X < WR; X++){
        let m = 0; for(let dy = -1; dy <= 1; dy++) for(let dx = -1; dx <= 1; dx++){ const x = X + dx, y = Y + dy;
          if(x >= 0 && y >= 0 && x < WR && y < HR){ const v = img.data[(y * WR + x) * 4 + 3]; if(v > m) m = v; } }
        D[Y * WR + X] = m;
      }
      /* [s03-matra-stem] a ू / ु hanging under the conjunct grows out of its last letter's stem: cut at the baseline it reads as
         a stray hook (उल्लू). Above the columns where the matra hangs, the bottom 0.16 em of the stem goes to the matra's
         colour, so it reads as a whole ू. */
      try{
        const F = draw(word), baseR = Math.round(base * R), lift = Math.round(fpx * 0.16 * R);
        const cols = [];
        for(let X = 0; X < WR; X++){
          for(let Y = baseR + Math.round(2 * R); Y < HR; Y++){ const i = (Y * WR + X) * 4; if(F.d[i + 3] > 60 && B.d[i + 3] < 30){ cols.push(X); break; } }
        }
        if(cols.length){
          const x0 = Math.min.apply(null, cols), x1 = Math.max.apply(null, cols);
          for(let X = x0; X <= x1; X++) for(let Y = baseR - lift; Y <= baseR + Math.round(2 * R); Y++) if(Y >= 0 && Y < HR) D[Y * WR + X] = 0;
        }
      }catch(e){}
      const maskURL = (inv)=>{ const c3 = document.createElement("canvas"); c3.width = WR; c3.height = HR; const g3 = c3.getContext("2d"), d3 = g3.createImageData(WR, HR);
        for(let j = 0; j < WR * HR; j++){ const v = inv ? 255 - D[j] : D[j]; d3.data[j * 4] = d3.data[j * 4 + 1] = d3.data[j * 4 + 2] = 255; d3.data[j * 4 + 3] = v; }
        g3.putImageData(d3, 0, 0); return 'url("' + c3.toDataURL() + '")'; };
      const asc = cx.measureText(word).fontBoundingBoxAscent;
      const copy = (cls, url)=>{ let ov = t.querySelector("." + cls);
        if(!ov){ ov = document.createElement("span"); ov.className = "s03-conj-ov " + cls; ov.setAttribute("aria-hidden", "true"); t.appendChild(ov); }
        ov.textContent = word;
        ov.style.cssText = "-webkit-mask-image:" + url + ";mask-image:" + url + ";-webkit-mask-size:" + W + "px " + H + "px;mask-size:" + W + "px " + H + "px;" +
                           "-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;left:0px;top:0px;";
        return ov; };
      const ovs = [copy("s03-cv-navy", maskURL(true)), copy("s03-cv-orange", maskURL(false))];
      t.classList.add("s03-conj-x"); t.classList.remove("s03-conj");
      /* lay each copy exactly on the word (measured where the texts are drawn), and its mask on its own text:
         the copy's baseline = its text's top + the font's ascent */
      const textRect = (el)=>{ const n = [...el.childNodes].find(x => x.nodeType === 3); if(!n) return null;
        const r = document.createRange(); r.selectNodeContents(n); return r.getBoundingClientRect(); };
      /* [s03-settle] measured with x and y scales apart (a landing card is squashed, not just scaled), and measured
         again once any landing / pop animation has settled - a mask placed mid-squash sat off the word */
      const place = ()=>{
        if(!t.isConnected) return;
        const tb = t.getBoundingClientRect();
        const sx = t.offsetWidth ? ((tb.width / t.offsetWidth) || 1) : 1, sy = t.offsetHeight ? ((tb.height / t.offsetHeight) || 1) : 1;
        const rw = textRect(t);
        ovs.forEach(ov => {
          ov.style.left = "0px"; ov.style.top = "0px";
          const ro = textRect(ov); if(!rw || !ro) return;
          ov.style.left = ((rw.left - ro.left) / sx).toFixed(2) + "px";
          ov.style.top  = ((rw.top  - ro.top)  / sy).toFixed(2) + "px";
          const ob = ov.getBoundingClientRect(), ro2 = textRect(ov);
          if(ro2){ const p2 = ((ro2.left - ob.left) / sx - PADX).toFixed(2) + "px " + ((ro2.top - ob.top) / sy + asc - base).toFixed(2) + "px";
                   ov.style.webkitMaskPosition = p2; ov.style.maskPosition = p2; }
        });
      };
      place();
      [350, 900, 1600].forEach(ms => setTimeout(place, ms));
      return;
    }catch(e){}
    t.classList.add("s03-conj");
  }
  window.S03_PAINTCONJ = paintConj;   /* [s03-g6] used by G6's sort cards too (build.py S03_SORTHL) */
  window.S03_T3STEP = function(c, tok, src, reveal){
    const seq = state.mountSeq, alive = ()=> state.mountSeq === seq && c.isConnected;
    const t = c.querySelector(".wh-txt"), cat = c.querySelector(".wh-cat");
    let ar = c.querySelector(".wh-arrow");
    if(!ar && cat){ ar = document.createElement("span"); ar.className = "wh-arrow"; ar.innerHTML = ARROW; c.insertBefore(ar, cat); }
    c.classList.add("is-reading");                                   // the word, as it is said: orange
    /* when the letter is said («इसमें म दो बार है»): the cue in the clip's word timings, else 45% in */
    const id = String(src || "").split("/").pop().replace(/\.[a-z0-9]+$/i, "");
    const wt = (CARD.word_times || {})[id] || [], one = (tok.cat || "").charAt(0);
    const cue = wt.find(w => w[2] === one), end = wt.length ? wt[wt.length - 1][1] : 2400;
    const at = cue ? cue[0] : Math.round(end * .45);
    setTimeout(()=>{ if(!alive()) return;
      c.classList.remove("is-reading", "wh-seq-hidden-hit", "wh-seq-hidden-not");
      if(t && tok.cat) paintConj(t, (tok.w || "").replace(/[।,?!]/g, ""), tok.cat);
      if(ar) ar.classList.add("on");
      setTimeout(()=>{ if(!alive()) return;
        if(cat) cat.classList.remove("wh-seq-hidden");
        if(reveal) reveal(); }, 700);   /* [s03-t3-draw] after the arrow has drawn itself (.65 s) */
    }, at);
  };
})();

/* ==== [s03-g910] G9 / G10: the words at the largest size (<= 58 px) that keeps every sentence on one line ==== */
(function(){
  "use strict";
  function fitWH(){
    const st = document.querySelector("#stage:not(.tut) .wh-stage.wh-has-scene"); if(!st) return;
    const card = st.querySelector(".wh-card"), lines = [...st.querySelectorAll(".wh-line")]; if(!card || !lines.length) return;
    let fs = 58; st.style.setProperty("--fs", fs + "px");
    const room = ()=> card.clientWidth - 32;
    let n = 0; while(lines.some(l => l.scrollWidth > room()) && fs > 28 && n++ < 40){ fs -= 1; st.style.setProperty("--fs", fs + "px"); }
    /* [s03-g10-eqh] the picture box as tall as the words card beside it */
    st.style.setProperty("--s03-cardh", card.offsetHeight + "px");
  }
  window.S03_FITWH = fitWH;
  const later = ()=> [0, 80, 400, 1200].forEach(ms => setTimeout(()=>{ try{ fitWH(); }catch(e){} }, ms));
  if(typeof window.mountSlide === "function" && !window.mountSlide.__s03wh){
    const _m = window.mountSlide;
    window.mountSlide = window.__s03Inherit(function(){ const r = _m.apply(this, arguments); later(); return r; }, _m);
    window.mountSlide.__s03wh = true;
  }
  later();
  if(document.fonts && document.fonts.ready) document.fonts.ready.then(later);
  window.addEventListener("resize", later);
})();

/* ==== [s03-g6-50] G6: a sort card drops into the box that holds at least half of its area (the finger may be outside it) ==== */
window.S03_ZONE50 = function(tile){
  if(!tile || !tile.classList || !tile.classList.contains("ts-card")) return null;
  const t = tile.getBoundingClientRect(), area = t.width * t.height; if(!area) return null;
  let best = null, bestA = 0;
  document.querySelectorAll("#stage .dd-zone").forEach(z => {
    if(z.classList.contains("filled")) return;
    const r = z.getBoundingClientRect();
    const w = Math.min(t.right, r.right) - Math.max(t.left, r.left), h = Math.min(t.bottom, r.bottom) - Math.max(t.top, r.top);
    const a = (w > 0 && h > 0) ? w * h : 0;
    if(a > bestA){ bestA = a; best = z; }
  });
  return bestA >= area * 0.5 ? best : null;
};

/* ==== [s03-nm-cardlit] T1 / T2: the card whose word is being SPOKEN pulses (ref_layer.css [s03-nm-cardpulse2], no colour).
   [s03-nm-wordonly] user 2026-12-16 «पूरा सेंटेंस चले तब तक नहीं - जब वो वर्ड बोले पता, तब तक हाईलाइट हो, फिर पक्का बोले तो उस
   टाइम»: a card is lit only while ITS OWN word sounds in ITS OWN clip (the card's intro vo_t1_iN or its line c.audio), on the
   clip's clock (CARD.word_times - the same timings as the read-along); each light lasts as long as the word, at least 0.9 s from its start (one full pulse). ==== */
(function(){
  "use strict";
  const WT = (typeof CARD !== "undefined" && CARD.word_times) || {};
  const norm = (x)=> String(x || "").replace(/[।॥,.!?\s"'“”‘’]/g, "");
  let clipId = "";
  const until = new Map();                     // card element -> time (ms, performance.now) its light ends
  function hook(){
    if(typeof window.play !== "function" || window.play.__s03word) return;
    const op = window.play;
    const w = function(src){
      try{ clipId = String(src || "").split("/").pop().split("?")[0].replace(/\.[a-z0-9]+$/i, ""); }catch(e){ clipId = ""; }
      return op.apply(this, arguments);
    };
    window.__s03Inherit(w, op); w.__s03word = true; window.play = w;
  }
  function clock(){
    try{
      if(typeof currentVoiceSource !== "undefined" && currentVoiceSource && currentVoiceSource.__swcAt != null)
        return performance.now() - currentVoiceSource.__swcAt;
      if(typeof currentAudio !== "undefined" && currentAudio && !currentAudio.paused && currentAudio.currentTime > 0)
        return currentAudio.currentTime * 1000;
    }catch(e){}
    return null;
  }
  hook(); setTimeout(hook, 0); setTimeout(hook, 1500);
  setInterval(()=>{
    try{
      hook();
      const sl = (typeof CARD !== "undefined" && typeof state !== "undefined") ? CARD.slides[state.idx] : null;
      const cards = (sl && sl.data && sl.data.cards) || [];
      const els = document.querySelectorAll("#stage .nm-card");
      const playing = (typeof isPlaying !== "undefined" && isPlaying);
      const t = playing ? clock() : null, now = performance.now();
      els.forEach((el, i) => {
        const c = cards[i];
        let speak = false;
        if(c && t != null && (clipId === c.intro || clipId === c.audio)){
          const want = norm(c.word);
          speak = (WT[clipId] || []).some(([s0, e0, w]) => norm(w) === want && t >= s0 - 60 && t <= e0 + 120);
        }
        /* a light starts with the word and ends with it; a short word still gets one full pulse (0.9 s from its start) */
        if(speak && !el.classList.contains("s03-nm-lit")) until.set(el, now + 900);
        const on = speak || (until.get(el) || 0) > now;
        if(el.classList.contains("s03-nm-lit") !== on) el.classList.toggle("s03-nm-lit", on);
      });
    }catch(e){}
  }, 50);
})();

/* ==== [s03-nm-smooth] user 2026-12-16 «पल्स स्मूथ नहीं, एकदम अटक जाता है - स्लोली स्लोली अपनी जगह पे फिक्स हो»: the T1 / T2 card
   pulse is drawn here, every frame, on the card's own `scale` (its slide glide uses `transform`, so it is untouched).
   scale = 1 + 5 % x strength x (1 - cos(phase)) / 2: the wave starts AT rest (no jump), strength eases up in ~0.25 s while
   .s03-nm-lit is on and back down in ~0.5 s after, and the wave keeps rolling while it fades, so the card glides back to
   its place instead of snapping. One beat = 0.9 s. Reduced motion: no pulse. ==== */
(function(){
  "use strict";
  const AMP = 0.05, BEAT = 900, UP = 250, DOWN = 500;
  const st = new WeakMap();                // card -> { amp, ph }
  const calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let last = performance.now();
  function frame(now){
    const dt = Math.min(64, now - last); last = now;
    try{
      document.querySelectorAll("#stage .nm-car .nm-card").forEach(el => {
        if(el.classList.contains("s03-ip")) return;              /* [s03-idle-pulse] owns this card's scale while it pulses */
        let s = st.get(el); if(!s){ s = { amp:0, ph:0 }; st.set(el, s); }
        const lit = !calm && el.classList.contains("s03-nm-lit") && !el.closest(".quest");
        if(lit && s.amp < 0.001) s.ph = 0;                       // a fresh light starts its wave at rest
        s.amp = lit ? Math.min(1, s.amp + dt / UP) : Math.max(0, s.amp - dt / DOWN);
        if(s.amp > 0){ s.ph += dt / BEAT * Math.PI * 2; }
        const k = s.amp * s.amp * (3 - 2 * s.amp);               // smoothstep: soft start and soft landing
        const v = s.amp > 0 ? 1 + AMP * k * (1 - Math.cos(s.ph)) / 2 : 1;
        const txt = v === 1 ? "" : v.toFixed(4);
        if(el.style.scale !== txt) el.style.scale = txt;
      });
    }catch(e){}
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();

/* ==== [s03-vo-lock-all] user 2026-12-15 «जब भी VO चलता है (idle repeat भी), ड्रैग/टैप वाले कार्ड जैसे हैं वैसे ही रहें, बस ड्रैग
   और क्लिक न हों - हमेशा». The engine's body.vo-lock is a CSS DENYLIST that does not name this lesson's mechanics
   (.tr-coach, .pc-tile/.jb-tile, .sc-opt, .ts-card, .wh-w, MG1 parts…), and its drag gate lets go after 4 s. This is one
   capture-phase gate for the whole stage: while a voice plays, a press that STARTS on a game element is swallowed
   (pointerdown / mousedown / touchstart and the same press's click). Nothing visual changes. Kept reachable: the replay
   chips, Next (it has its own grey vo-busy state), the mascot. One decision per press, made at pointerdown - so a
   card's own speak-on-press clip can never block the very press that started it. Safety: the lock never outlives the
   clip's own length + 1.5 s (20 s if that is unknown), so a stalled clip can't leave a dead screen. ==== */
(function(){
  "use strict";
  const FREE = ".audio-chip, .tut-audio, .nav-btn, .mascot-wrap, .sg-vo, .start-gate";
  function voLive(){
    if(typeof isPlaying === "undefined" || !isPlaying) return false;
    let dur = 0;
    try{
      if(currentVoiceSource && currentVoiceSource.buffer) dur = currentVoiceSource.buffer.duration;
      else if(currentAudio && isFinite(currentAudio.duration)) dur = currentAudio.duration;
    }catch(e){}
    const cap = dur ? dur * 1000 + 1500 : 20000;
    return (typeof _voStart === "undefined") || (Date.now() - _voStart) < cap;
  }
  let dec = 0, at = 0;                     // 0 none · 1 allow · 2 block
  function decide(e){
    const t = e.target;
    if(!t || !t.closest || !t.closest("#stage") || t.closest(FREE)) return 1;
    return voLive() ? 2 : 1;
  }
  function gate(e){
    const now = Date.now();
    let d;
    if(e.type === "pointerdown" || !dec || now - at > (e.type === "click" ? 1500 : 400)){ d = decide(e); if(e.type === "pointerdown" || e.type === "touchstart"){ dec = d; at = now; } }
    else d = dec;
    if(d === 2){ e.stopImmediatePropagation(); if(e.cancelable) e.preventDefault(); }
  }
  ["pointerdown","mousedown","click"].forEach(t => document.addEventListener(t, gate, true));
  document.addEventListener("touchstart", gate, {capture:true, passive:false});
})();

/* ==== [s03-g78-cue] user 2026-12-15 «G7 / G8: जब VO बोले "चित्र देखकर" तो चित्र हल्का-सा हाईलाइट हो, फिर "वाक्य पूरा कीजिए" पर
   वाक्य हाईलाइट हो» - and [s03-cue-all] the same on every screen whose layout has the box the voice names (G3, G4/G5, G9, G10).
   While a clip says a phrase from the table below, the box it names lights softly (.s03-sc-cue, ref_layer.css). A rule is a
   phrase from a word in `from` to the first word in `to` within `within` words after it; with no `to`, the `from` word alone.
   On the clip's own clock (CARD.word_times), like the read-along; each light stays up at least 0.9 s. A page change or a new
   clip clears it. ==== */
(function(){
  "use strict";
  const guard = (fn)=>{ try{ fn(); }catch(e){ try{ console.warn("[cue]", e && e.message); }catch(_){} } };
  const WT = (typeof CARD !== "undefined" && CARD.word_times) || {};
  const norm = (s)=> String(s || "").replace(/[।॥,.!?\s]/g, "");
  const RULES = {
    /* G7 G8: «चित्र देखकर …» the picture, «वाक्य पूरा कीजिए» the sentence */
    SENTENCE_COMPLETE: [
      /* [s03-g78-cue-sentonly] user 2026-12-16: only the sentence box lights on G7/G8, not the picture */
      { from:["वाक्य"], to:["कीजिए"], within:3, sel:".sc-card" }],
    /* G3 (the picture round only - G1/G2 have no picture): «दिए गए चित्र के लिए» / «चित्र ध्यान से देखिए» the picture,
       «सही शब्द पर टैप कीजिए» / «शब्दों को पढ़िए» the three word cards */
    TRAIN_TAP: [
      { from:["चित्र"], to:["लिए", "देखिए", "देखकर"], within:4, sel:".tt-stim .tt-simg", need:".tt-stim" },
      { from:["सही"], to:["कीजिए"], within:4, sel:".tr-coach .tr-car", need:".tt-stim" },
      { from:["शब्दों"], to:["पढ़िए"], within:3, sel:".tr-coach .tr-car", need:".tt-stim" }],
    /* G4 G5: «चित्र देखिए» / «चित्र का नाम बोलकर देखिए» the picture, «सही व्यंजन चुनकर / चुनिए» the letter cards,
       «शब्द पूरा कीजिए» the word */
    PICK_CONJ: [
      { from:["चित्र"], to:["देखिए", "देखकर"], within:4, sel:".jb-pic" },
      { from:["सही"], to:["चुनकर", "चुनिए"], within:3, sel:".pc-tile" },
      { from:["शब्द"], to:["कीजिए"], within:2, sel:".jb-word" }],
    /* G9 G10: «वाक्य पढ़िए» / «कहानी पढ़िए» / «फिर से पढ़िए» the sentence (story) box. T3's «इस वाक्य में …» matches nothing. */
    WORD_HUNT: [
      { from:["वाक्य", "कहानी"], to:["पढ़िए"], within:1, sel:".wh-card", need:".wh-scene" }
      /* [s03-g10-wrongwiggle] user 2026-12-16: a wrong tap only wiggles - no orange card on «फिर से पढ़िए» */]
  };
  let CUE = null;
  function clear(){ document.querySelectorAll("#stage .s03-sc-cue").forEach(e => e.classList.remove("s03-sc-cue")); }
  function stop(){ if(CUE){ CUE.dead = true; CUE = null; } clear(); }
  function clock(){
    try{
      if(typeof currentVoiceSource !== "undefined" && currentVoiceSource && currentVoiceSource.__swcAt != null)
        return performance.now() - currentVoiceSource.__swcAt;
      if(typeof currentAudio !== "undefined" && currentAudio && !currentAudio.paused && currentAudio.currentTime > 0)
        return currentAudio.currentTime * 1000;
    }catch(e){}
    return null;
  }
  function start(src){
    stop();
    const sl = (typeof CARD !== "undefined" && typeof state !== "undefined") ? CARD.slides[state.idx] : null;
    const rules = sl && RULES[sl.type]; if(!rules) return;
    const id = String(src || "").split("/").pop().split("?")[0].replace(/\.[a-z0-9]+$/i, "");
    const t = WT[id]; if(!t || !t.length) return;
    const w = t.map(x => norm(x[2]));
    const spans = [];
    rules.forEach(r => {
      if(r.need && !document.querySelector("#stage " + r.need)) return;
      for(let i = 0; i < w.length; i++){
        if(r.from.indexOf(w[i]) < 0) continue;
        let j = -1;
        for(let k = i + 1; k <= Math.min(w.length - 1, i + r.within); k++) if(r.to.indexOf(w[k]) >= 0){ j = k; break; }
        if(j < 0) continue;
        spans.push({ sel:r.sel, s:t[i][0], e:Math.max(t[j][1], t[i][0] + 900) });
        break;
      }
    });
    if(!spans.length) return;
    const me = CUE = { dead:false };
    const gen = (typeof _audioGen !== "undefined") ? _audioGen : null;
    (function tick(){
      if(me.dead) return;
      const live = (typeof _audioGen === "undefined" || _audioGen === gen) && (typeof isPlaying === "undefined" || isPlaying);
      if(!live){ if(CUE === me) stop(); return; }
      const now = clock();
      if(now != null){
        const on = new Set();
        spans.forEach(sp => { if(now >= sp.s && now < sp.e) document.querySelectorAll("#stage " + sp.sel).forEach(el => on.add(el)); });
        spans.forEach(sp => document.querySelectorAll("#stage " + sp.sel).forEach(el => el.classList.toggle("s03-sc-cue", on.has(el))));
      }
      requestAnimationFrame(tick);
    })();
  }
  guard(function(){
    if(typeof window.play === "function" && !window.play.__s03cue){
      const _play = window.play;
      window.play = window.__s03Inherit(function(src){ const r = _play.apply(this, arguments); guard(()=> start(src)); return r; }, _play);
      window.play.__s03cue = true;
    }
    if(typeof window.mountSlide === "function" && !window.mountSlide.__s03cue){
      const _mount = window.mountSlide;
      window.mountSlide = window.__s03Inherit(function(){ guard(stop); return _mount.apply(this, arguments); }, _mount);
      window.mountSlide.__s03cue = true;
    }
  });
})();

/* ==== [s03-g78-demo] user 2026-12-15 (since [s03-g78-taponly]: a TAP, not a drag) «सही शब्द को खाली जगह में डालने का ड्रैग-एंड-ड्रॉप एक बार एनिमेशन में दिखाना है: पहले वाले
   (G7) में अपने-आप, दूसरे वाले (G8) में तब जब बच्चा गलत करे». S03_SC_DEMO(stage, done): a ghost copy of the right card, with the
   hand on it, is pressed, lifted, carried along an arc to the blank, dropped there and fades; the real card waits dimmed in its
   place and comes back. Nothing is answered - the child still has to do it. Input is held while it runs (~2.6 s). ==== */
window.S03_SC_DEMO = function(stage, answer, done){
  let ended = false;
  const finish = ()=>{ if(ended) return; ended = true;
    try{ if(typeof state !== "undefined"){ state.demoRunning = false; state.revealing = false; } }catch(e){}
    if(ghost) ghost.remove(); if(hand) hand.remove(); if(real) real.classList.remove("s03-demo-src");
    if(done) done(); };
  let ghost = null, hand = null, real = null;
  try{
    if(!stage || !stage.isConnected) return finish();
    real = [...stage.querySelectorAll(".sc-opt")].find(x => x.dataset.word === answer);
    const blank = stage.querySelector(".sc-blank");
    if(!real || !blank) return finish();
    if(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) return finish();
    if(typeof state !== "undefined"){ state.demoRunning = true; state.revealing = true; }
    if(getComputedStyle(stage).position === "static") stage.style.position = "relative";
    const sr = stage.getBoundingClientRect(), rr = real.getBoundingClientRect(), br = blank.getBoundingClientRect();
    const k = (sr.width / (stage.offsetWidth || sr.width)) || 1;            /* the page's on-screen scale */
    const x0 = (rr.left - sr.left) / k, y0 = (rr.top - sr.top) / k, w = rr.width / k, h = rr.height / k;
    const dx = (br.left + br.width / 2 - (rr.left + rr.width / 2)) / k, dy = (br.top + br.height / 2 - (rr.top + rr.height / 2)) / k;
    ghost = real.cloneNode(true);
    ghost.classList.remove("q-pop", "q-hid", "is-reading", "is-nudge", "sc-shake");
    ghost.classList.add("s03-demo-ghost");
    Object.assign(ghost.style, { position:"absolute", left:x0 + "px", top:y0 + "px", width:w + "px", height:h + "px", margin:"0", zIndex:"70", pointerEvents:"none" });
    stage.appendChild(ghost);
    hand = document.createElement("img");
    hand.src = "assets/UI/nudge_hand_new.svg"; hand.alt = ""; hand.className = "s03-demo-hand";
    /* the fingertip is at (39%, 6%) of the 96x120 picture: put it on the card's centre */
    const hx = x0 + w / 2 - 37, hy = y0 + h / 2 - 7;
    Object.assign(hand.style, { position:"absolute", left:hx + "px", top:hy + "px", width:"96px", height:"120px", zIndex:"71", pointerEvents:"none" });
    stage.appendChild(hand);
    /* [s03-g78-taponly] the demo shows a TAP now: the hand comes to the card and taps it; the card then flies along an arc
       into the blank (as a real tap does), and fades there */
    const T = (x, y, sc)=> "translate(" + x.toFixed(1) + "px," + y.toFixed(1) + "px) scale(" + sc + ")";
    const handKf = [
      { transform:T(30, 40, 1), opacity:0, offset:0 },
      { transform:T(0, 0, 1), opacity:1, offset:.16 },
      { transform:T(0, 0, .86), opacity:1, offset:.26 },               /* tap */
      { transform:T(0, 0, 1), opacity:1, offset:.34 },
      { transform:T(0, 0, 1), opacity:1, offset:.52 },
      { transform:T(0, 10, 1), opacity:0, offset:.66 },
      { transform:T(0, 10, 1), opacity:0, offset:1 }];
    const ghostKf = [
      { transform:T(0, 0, 1), opacity:0, offset:0 },
      { transform:T(0, 0, 1), opacity:0, offset:.25 },
      { transform:T(0, 0, .94), opacity:1, offset:.28 },
      { transform:T(0, 0, 1), opacity:1, offset:.34 },
      { transform:T(dx * .5, dy * .5 - 60, .9), opacity:1, offset:.54 },
      { transform:T(dx, dy, .75), opacity:1, offset:.72 },                 /* lands in the blank */
      { transform:T(dx, dy, .75), opacity:1, offset:.88 },
      { transform:T(dx, dy, .75), opacity:0, offset:1 }];
    const opt = { duration:2600, easing:"ease-in-out", fill:"forwards" };
    const a1 = ghost.animate(ghostKf, opt);
    const a2 = hand.animate(handKf, opt);
    setTimeout(()=>{ if(real) real.classList.add("s03-demo-src"); }, 2600 * .3);
    Promise.all([a1.finished, a2.finished]).then(finish, finish);
    setTimeout(finish, 3200);                        /* never strand the screen */
  }catch(e){ finish(); }
};

/* ==== [s03-g6-dragdemo] user 2026-12-16 «हैंड नज की एनिमेशन ड्रैग एंड ड्रॉप की आए ... गोस्ट कार्ड और हैंड नज दोनों एक साथ जाएं, और उस बीच
   कोई ड्रैग नहीं कर सकता». S03_SORT_DEMO(host, card, coach): the hand comes onto the held card and presses it; a ghost copy lifts
   and, WITH the hand on it, travels along an arc into the right bin, settles there and fades with the hand. The real card waits
   dimmed in the tray and is NOT placed - the child still drags it. While it runs (~2.9 s) every press on the stage is swallowed
   and the tray takes no pointer. Played again only after it has ended. ==== */
window.S03_SORT_DEMO = function(host, card, coach, onDone){   /* [s03-g6-introdemo] onDone: called once, when it has ended (or could not run) */
  if(window.S03_SORT_DEMO.busy){ if(onDone) setTimeout(onDone, 0); return; }
  let ended = false, ghost = null, hand = null;
  const block = e => { const t = e.target; if(t && t.closest && t.closest("#stage") && !t.closest(".audio-chip, .tut-audio, .nav-btn")){
    e.stopImmediatePropagation(); if(e.cancelable) e.preventDefault(); } };
  const EV = ["pointerdown", "mousedown", "touchstart", "click"];
  const finish = ()=>{ if(ended) return; ended = true; window.S03_SORT_DEMO.busy = false;
    EV.forEach(t => document.removeEventListener(t, block, true));
    if(host) host.classList.remove("s03-demo-lock");
    if(ghost) ghost.remove(); if(hand) hand.remove(); if(card) card.classList.remove("s03-demo-src");
    if(onDone){ const f = onDone; onDone = null; try{ f(); }catch(e){} } };
  try{
    if(!host || !card || !coach || !host.isConnected){ finish(); return; }
    if(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches){ finish(); return; }
    window.S03_SORT_DEMO.busy = true;
    EV.forEach(t => document.addEventListener(t, block, {capture:true, passive:false}));
    host.classList.add("s03-demo-lock");
    if(getComputedStyle(host).position === "static") host.style.position = "relative";
    /* [s03-g6-demofix] user 2026-12-16 «हैंड नज ... बॉक्स में से दूसरे बॉक्स में जा रहा है - कार्ड से जाए»: Hint 3 fires right after
       the wrong drop, while the card is still GLIDING BACK from the wrong bin to the tray - measuring it then started the ghost
       and the hand inside the wrong bin. Now the demo waits until the card is at rest in its tray slot (4 still frames,
       at most 1.2 s), and measures it there. */
    let last = null, still = 0; const t0 = performance.now();
    (function wait(){
      if(ended) return;
      const r = card.getBoundingClientRect();
      if(last && Math.abs(r.left - last.left) < .5 && Math.abs(r.top - last.top) < .5) still++; else still = 0;
      last = r;
      if(still < 4 && performance.now() - t0 < 1200){ requestAnimationFrame(wait); return; }
      try{ run(); }catch(e){ finish(); }
    })();
    setTimeout(finish, 1200 + 2900 + 800);                            /* never strand the screen */
  }catch(e){ finish(); }
  function run(){
    const target = coach.querySelector(".tr-body") || coach;
    const sr = host.getBoundingClientRect(), rr = card.getBoundingClientRect(), br = target.getBoundingClientRect();
    const k = (sr.width / (host.offsetWidth || sr.width)) || 1;
    const x0 = (rr.left - sr.left) / k, y0 = (rr.top - sr.top) / k, w = rr.width / k, h = rr.height / k;
    const dx = (br.left + br.width / 2 - (rr.left + rr.width / 2)) / k, dy = (br.top + br.height / 2 - (rr.top + rr.height / 2)) / k;
    ghost = card.cloneNode(true);
    ghost.classList.remove("is-nudge", "is-reading", "is-frozen", "tr-idlecue", "tr-seq-hidden");
    ghost.classList.add("s03-demo-ghost");
    Object.assign(ghost.style, { position:"absolute", left:x0 + "px", top:y0 + "px", width:w + "px", height:h + "px", margin:"0",
      zIndex:"70", pointerEvents:"none", transform:"none", transition:"none" });
    host.appendChild(ghost);
    hand = document.createElement("img");
    hand.src = "assets/UI/nudge_hand_new.svg"; hand.alt = ""; hand.className = "s03-demo-hand";
    const hx = x0 + w / 2 - 37, hy = y0 + h / 2 - 7;                  /* fingertip (39%, 6%) on the card's centre */
    Object.assign(hand.style, { position:"absolute", left:hx + "px", top:hy + "px", width:"96px", height:"120px", zIndex:"71", pointerEvents:"none" });
    host.appendChild(hand);
    const T = (x, y, sc, r)=> "translate(" + x.toFixed(1) + "px," + y.toFixed(1) + "px) scale(" + sc + ")" + (r ? " rotate(" + r + "deg)" : "");
    const lift = -Math.max(60, Math.abs(dy) * .25);                   /* the arc's rise */
    /* one shared timeline: 0-.16 hand arrives · .16-.26 press · .26-.34 lift · .34-.74 carried together · .74-.84 drop · .84-1 fade */
    const handKf = [
      { transform:T(40, 50, 1), opacity:0, offset:0 },
      { transform:T(0, 0, 1), opacity:1, offset:.16 },
      { transform:T(0, 0, .88), opacity:1, offset:.24 },
      { transform:T(0, -6, .92), opacity:1, offset:.34 },
      { transform:T(dx * .5, dy * .5 + lift - 6, .92), opacity:1, offset:.54 },
      { transform:T(dx, dy - 6, .92), opacity:1, offset:.74 },
      { transform:T(dx, dy, .9), opacity:1, offset:.82 },
      { transform:T(dx + 18, dy + 26, 1), opacity:0, offset:.94 },
      { transform:T(dx + 18, dy + 26, 1), opacity:0, offset:1 }];
    const ghostKf = [
      { transform:T(0, 0, 1), opacity:0, offset:0 },
      { transform:T(0, 0, 1), opacity:0, offset:.2 },
      { transform:T(0, 0, .96), opacity:1, offset:.24 },
      { transform:T(0, -6, 1.06, -3), opacity:1, offset:.34 },
      { transform:T(dx * .5, dy * .5 + lift - 6, 1.06, -3), opacity:1, offset:.54 },
      { transform:T(dx, dy - 6, .88, -2), opacity:1, offset:.74 },
      { transform:T(dx, dy + 4, .8), opacity:1, offset:.82 },
      { transform:T(dx, dy + 4, .82), opacity:.85, offset:.9 },
      { transform:T(dx, dy + 4, .82), opacity:0, offset:1 }];
    const D = 2900, opt = { duration:D, easing:"ease-in-out", fill:"forwards" };
    const a1 = ghost.animate(ghostKf, opt), a2 = hand.animate(handKf, opt);
    setTimeout(()=>{ if(!ended && card) card.classList.add("s03-demo-src"); }, D * .24);
    Promise.all([a1.finished, a2.finished]).then(finish, finish);
  }
};

/* ==== [s03-t2-navhide] user 2026-12-16 «T2 पर नेक्स्ट बटन तब आए जब T2 पूरी हो जाए - लास्ट VO खत्म होने पर, उससे पहले ग्लिच हो
   रहा है»: on T2 the grey placeholder pill (shown under the teach screens before आगे is live) is hidden, so the button
   appears once, in colour, after the last line - not grey -> gone -> colour. body.s03-t2 marks the page (ref_layer.css). ==== */
(function(){
  "use strict";
  const mark = (i)=>{
    try{
      const s = (typeof CARD !== "undefined") ? CARD.slides[i] : null;
      const on = !!(s && s.id === "T2");
      if(document.body && document.body.classList.contains("s03-t2") !== on) document.body.classList.toggle("s03-t2", on);
    }catch(e){}
  };
  /* set BEFORE the page mounts, so the grey pill never shows even for a frame; the interval is the safety net */
  function hook(){
    if(typeof window.mountSlide !== "function" || window.mountSlide.__s03t2) return;
    const om = window.mountSlide;
    const w = function(i){ mark(i); return om.apply(this, arguments); };
    window.__s03Inherit(w, om); w.__s03t2 = true; window.mountSlide = w;
  }
  hook(); setTimeout(hook, 0); setTimeout(hook, 1500);
  setInterval(()=>{ hook(); if(typeof state !== "undefined") mark(state.idx); }, 60);
})();

/* ==== [s03-t2-tapagain] user 2026-12-17 «जब बिल्ली और मक्का समझा देगी तब लास्ट में ये VO डालना है हैंड नज के साथ, बच्चा फिर से टैप
   करके वर्ड सुनेगा». T2's walk pauses after its first pair: «हर एक शब्द पर टैप कीजिए और फिर से सुनिए» plays with the hand on the
   first card; each tap on a card says its word (the card pulses); the hand moves on to the card not yet heard. When both have
   been heard the walk continues (डिब्बा, कुत्ता). No tap for 12 s: the line again (this also keeps the engine's 25 s
   stall-net, which counts silent time, from skipping ahead). Taps while a voice plays are held by [s03-vo-lock-all]. ==== */
window.S03_T2_TAPAGAIN = function(o){
  const mine = state.idx, seq = state.mountSeq;
  const alive = ()=> state.idx === mine && state.mountSeq === seq && !ended;
  let ended = false, last = Date.now(), busy = false;
  const left = o.els.slice();
  const hand = ()=>{ try{ if(left.length && typeof handOnAnswer === "function") handOnAnswer(left[0], o.slide); }catch(e){} };
  const end = ()=>{ if(ended) return; ended = true; clearInterval(iv);
    if(window.__s03TapAgainSay && window.__s03TapAgainSay.idx === mine) window.__s03TapAgainSay = null;
    o.els.forEach((el, i) => { el.removeEventListener("click", taps[i]); el.classList.remove("s03-tapagain"); });
    try{ stopNudge(); }catch(e){} };
  const taps = o.els.map((el, i) => function(){
    if(!alive() || busy || (typeof isPlaying !== "undefined" && isPlaying)) return;
    busy = true; last = Date.now();
    const k = left.indexOf(el); if(k >= 0) left.splice(k, 1);
    try{ stopNudge(); }catch(e){}
    try{ el.animate([{ scale:"1" }, { scale:"1.05", offset:.4 }, { scale:"1" }], { duration:700, easing:"ease-in-out" }); }catch(e){}
    o.say(o.names[i], ()=>{
      busy = false; last = Date.now();
      if(!alive()) return;
      if(left.length){ hand(); return; }
      end(); setTimeout(()=>{ if(state.idx === mine && state.mountSeq === seq) o.next(); }, 500);
    });
  });
  o.els.forEach((el, i) => { el.classList.add("s03-tapagain"); el.addEventListener("click", taps[i]); });
  /* [s03-spk-blue] while it waits for the taps the speaker is blue; a tap on it says the line again with the hand */
  const spk = ()=>{ if(!alive() || busy || (typeof isPlaying !== "undefined" && isPlaying)) return;
    last = Date.now(); o.say(o.vo, ()=>{ last = Date.now(); if(alive()) hand(); }); hand(); };
  spk.idx = mine; window.__s03TapAgainSay = spk;
  const iv = setInterval(()=>{
    if(!alive()){ end(); return; }
    if(!busy && !(typeof isPlaying !== "undefined" && isPlaying) && Date.now() - last > 12000){
      last = Date.now(); o.say(o.vo, ()=>{ last = Date.now(); }); hand(); }
  }, 500);
  hand();
  o.say(o.vo, ()=>{ last = Date.now(); if(alive()) hand(); });
};

/* ==== [s03-halffull] user 2026-12-22 «T1 और T2 में जब वो बोले कि आधा क, तो वहाँ आधा क हाईलाइट हो, फिर बोले क तो पूरा»: while a
   card's own line plays, its word's conjunct lights in two steps (ref_layer.css [s03-halffull]). The times are the clips'
   own (ms from the clip's start, faster_whisper word starts on the recordings, 2026-12-22):
     half  from «आधा …»                 the half letter (ल् of ल्ल)
     full  from «पूरा …»                the full letter (ल); T1's takes never say «पूरा» («…आधा त और जुड़ जाता है, तो शब्द बनता
                                        है, पत्ता») so there the half stays until the word itself is said and the whole
                                        conjunct lights as before (whole)
   When the clip ends (or is cut off) the word goes back to how it was. ==== */
(function(){
  "use strict";
  const STEPS = {
    vo_t1_c2: { half:1760, whole:4680 },  vo_t1_c4: { half:1920, whole:5020 },
    vo_t2_c1: { half:2380, full:3840 },   vo_t2_c2: { half:2280, full:4120 },
    vo_t2_c3: { half:2280, full:3920 },   vo_t2_c4: { half:2060, full:3900 }
  };
  let clipId = "";
  function hook(){
    if(typeof window.play !== "function" || window.play.__s03hf) return;
    const op = window.play;
    const w = function(src){
      try{ clipId = String(src || "").split("/").pop().split("?")[0].replace(/\.[a-z0-9]+$/i, ""); }catch(e){ clipId = ""; }
      return op.apply(this, arguments);
    };
    window.__s03Inherit(w, op); w.__s03hf = true; window.play = w;
  }
  function clock(){
    try{
      if(typeof currentVoiceSource !== "undefined" && currentVoiceSource && currentVoiceSource.__swcAt != null)
        return performance.now() - currentVoiceSource.__swcAt;
      if(typeof currentAudio !== "undefined" && currentAudio && !currentAudio.paused && currentAudio.currentTime > 0)
        return currentAudio.currentTime * 1000;
    }catch(e){}
    return null;
  }
  function set(w, cls){
    const h = cls === "s03-half", f = cls === "s03-full";
    if(w.classList.contains("s03-half") !== h) w.classList.toggle("s03-half", h);
    if(w.classList.contains("s03-full") !== f) w.classList.toggle("s03-full", f);
  }
  hook(); setTimeout(hook, 0); setTimeout(hook, 1500);
  setInterval(()=>{
    try{
      hook();
      const sl = (typeof CARD !== "undefined" && typeof state !== "undefined") ? CARD.slides[state.idx] : null;
      const cards = (sl && sl.type === "NAAM_MEET" && sl.data && sl.data.cards) || [];
      const playing = (typeof isPlaying !== "undefined" && isPlaying);
      const t = playing ? clock() : null;
      document.querySelectorAll("#stage .nm-card").forEach((el, i) => {
        const w = el.querySelector(".nm-word.nm-cf"); if(!w) return;
        const c = cards[i], s = STEPS[clipId];
        let cls = "";
        if(c && s && t != null && c.audio === clipId){
          if(s.full != null && t >= s.full) cls = "s03-full";
          else if(t >= s.half && (s.whole == null || t < s.whole)) cls = "s03-half";
        }
        set(w, cls);
      });
    }catch(e){}
  }, 40);
})();


/* ==== [s03-idle-pulse] user 2026-12-22 «जब भी इनएक्टिविटी हो - यूज़र 5-6 सेकंड में कुछ न करे - तो जितने भी क्लिक होने वाले ऑप्शन हैं
   (सही हों या गलत) वो सब एक साथ हल्के से पल्स होते रहें, कोई ओवरलैप न करे; पूरे गेम में». After 6 s with no press, no key and no
   voice, every option the child can tap or drag right now (its pointer is live: cursor pointer / grab, pointer-events on) beats
   gently, ALL ON ONE WAVE (one shared phase, so they rise and fall together). 4 % at most, so neighbours never touch.
   It eases in, keeps beating until the child acts, and eases back to rest the moment a press, a key or a voice comes
   (no snap). Never while a voice plays, a hint / reveal / demo runs, or the input is locked. Not the replay chip, Next,
   or Swifty - only the answer options. Reduced motion: nothing. ==== */
(function(){
  "use strict";
  const IDLE = 6000, AMP = 0.04, BEAT = 1300, UP = 450, DOWN = 300;
  const SEL = "#stage .tr-coach.is-tappable, #stage .jb-tile, #stage .tr-card.ts-card, #stage .sc-opt, #stage .wh-w, #stage .nm-card.s03-tapagain, #stage .tt-opt, #stage .pc-tile";
  const calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let lastAct = performance.now(), amp = 0, ph = 0, last = performance.now(), list = [], listAt = 0;
  const on = new Set();
  const act = ()=>{ lastAct = performance.now(); };
  ["pointerdown", "keydown", "touchstart", "wheel"].forEach(ev => document.addEventListener(ev, act, true));
  function busy(){
    try{
      if(typeof isPlaying !== "undefined" && isPlaying) return true;
      const b = document.body;
      if(b.classList.contains("hi03-vo") || b.classList.contains("vo-lock")) return true;
      if(typeof state !== "undefined" && state && (state.revealing || state.demoRunning || state.locked)) return true;
      if(document.querySelector("#stage .hint-locked, #stage .dragging, #stage.quest")) return true;
      const g = document.getElementById("startGate");
      if(g && g.getClientRects().length && getComputedStyle(g).visibility !== "hidden") return true;   // the title screen is up
    }catch(e){}
    return false;
  }
  function live(el){
    if(!el.isConnected || !el.offsetParent) return false;
    const cs = getComputedStyle(el);
    if(cs.pointerEvents === "none" || cs.visibility === "hidden" || +cs.opacity < 0.2) return false;
    return cs.cursor === "pointer" || cs.cursor === "grab";
  }
  function release(el){ el.classList.remove("s03-ip"); el.style.scale = ""; }
  function frame(now){
    const dt = Math.min(64, now - last); last = now;
    try{
      if(busy()) lastAct = now;                                   // a voice / hint / lock: the 6 s start again after it
      if(now - listAt > 250){ listAt = now; list = calm ? [] : [...document.querySelectorAll(SEL)].filter(live); }
      const want = !calm && list.length > 0 && (now - lastAct) >= IDLE;
      if(want && amp < 0.001) ph = 0;                              // a fresh pulse starts its wave at rest
      amp = want ? Math.min(1, amp + dt / UP) : Math.max(0, amp - dt / DOWN);
      if(amp > 0) ph += dt / BEAT * Math.PI * 2;
      const k = amp * amp * (3 - 2 * amp);
      const v = 1 + AMP * k * (1 - Math.cos(ph)) / 2;
      const txt = amp > 0 ? v.toFixed(4) : "";
      const keep = new Set(amp > 0 ? list : []);
      on.forEach(el => { if(!keep.has(el)){ release(el); on.delete(el); } });
      keep.forEach(el => {
        if(!on.has(el)){ on.add(el); el.classList.add("s03-ip"); }
        if(el.style.scale !== txt) el.style.scale = txt;
      });
    }catch(e){}
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  window.S03_IDLEPULSE = { now: ()=>{ lastAct = performance.now() - IDLE; }, state: ()=>({ amp, n: on.size, idle: performance.now() - lastAct }) };
})();

/* ==== [s03-hand-when-live] user 2026-12-22 «हैंड नज तब आए जब कोई भी आइटम क्लिकेबल हो - VO खत्म होते ही, जब वो क्लिकेबल हो रहा है तभी
   हैंड नज वहां पे आए; पूरे गेम में». Every engine hand (#nudgeHand: hint 3, T2's tap-again, the Next nudge, the travel hand) is
   placed as before but stays INVISIBLE until the thing it points at can really be pressed: no voice playing, no demo running,
   no hint lock, its pointer live. Then it fades in where it was put. If a voice starts again it hides, and comes back when
   that voice ends. आगे counts as pressable whenever it is active and live (its idle line keeps it pressable while it speaks).
   The G6 drag demo (ghost card + hand) also waits for the voice to end before it starts. ==== */
(function(){
  "use strict";
  let tgt = null;
  function wrap(name, pick){
    const f = window[name]; if(typeof f !== "function" || f.__s03hw) return;
    const w = function(){ try{ tgt = pick(arguments); }catch(e){} const r = f.apply(this, arguments); check(); return r; };   /* hidden in the same frame */
    w.__s03hw = true; window[name] = w;
  }
  function hook(){
    wrap("pointNudgeAt", a => a[0]);
    wrap("travelNudge", a => a[0]);
    wrap("nudgeNavBtn", () => document.getElementById("navBtn"));
    /* [s03-nonavhand] never a hand on आगे, by any route */
    if(typeof window.pointNudgeAt === "function" && !window.pointNudgeAt.__s03nonav){
      const pn = window.pointNudgeAt;
      const w = function(el){ if(el && (el.id === "navBtn" || (el.closest && el.closest("#navBtn")))) return; return pn.apply(this, arguments); };
      w.__s03nonav = true; w.__s03hw = true; window.pointNudgeAt = w;
    }
    if(typeof window.nudgeNavBtn === "function" && !window.nudgeNavBtn.__s03nonav){
      if(window.nudgeNavBtn.__s03hw) window.S03_NAVHAND = window.nudgeNavBtn;   /* [s03-navhand-idle] kept for the idle hand below */
      const w = function(){}; w.__s03nonav = true; w.__s03hw = true; window.nudgeNavBtn = w;
    }
    const sd = window.S03_SORT_DEMO;
    if(typeof sd === "function" && !sd.__s03hw){
      const w = function(host, card, coach, onDone){
        const self = this, args = arguments, t0 = performance.now();
        /* the hint's voice is started just AFTER this call: look again a beat later, then wait for it to end */
        function go(){
          const playing = (typeof isPlaying !== "undefined" && isPlaying);
          if(playing && performance.now() - t0 < 20000){ setTimeout(go, 120); return; }
          if(!host || !host.isConnected){ if(onDone) onDone(); return; }
          sd.apply(self, args);
        }
        setTimeout(go, 250);
      };
      w.__s03hw = true; window.S03_SORT_DEMO = w;
    }
  }
  hook(); setTimeout(hook, 0); setTimeout(hook, 1500);
  function live(el){
    if(!el || !el.isConnected) return false;
    const nav = el.id === "navBtn" ? el : (el.closest && el.closest("#navBtn"));
    if(nav) return nav.classList.contains("active") && !nav.disabled && getComputedStyle(nav).pointerEvents !== "none";
    if(typeof isPlaying !== "undefined" && isPlaying) return false;
    if(window.S03_SORT_DEMO && window.S03_SORT_DEMO.busy) return false;
    /* (not state.demoRunning: T2's walk keeps it on while it waits for the taps) */
    if(el.closest && el.closest(".hint-locked, .s03-demo-lock")) return false;
    return getComputedStyle(el).pointerEvents !== "none";
  }
  function check(){
    try{
      const nh = document.getElementById("nudgeHand"); if(!nh) return;
      const wait = nh.classList.contains("show") && !live(tgt);
      if(nh.classList.contains("s03-hand-wait") !== wait) nh.classList.toggle("s03-hand-wait", wait);
    }catch(e){}
  }
  setInterval(()=>{ hook(); check(); }, 40);
  /* the moment the hand is switched on, decide - so it never flashes for a frame over a voice */
  (function obs(){
    const nh = document.getElementById("nudgeHand");
    if(!nh || typeof MutationObserver !== "function"){ setTimeout(obs, 300); return; }
    new MutationObserver(check).observe(nh, { attributes:true, attributeFilter:["class"] });
  })();
})();

/* ==== [s03-navhand-idle] user 2026-12-23 «नेक्स्ट बटन जब एबल होता है तब यूज़र कुछ ना करे तो 2 या 3 सेकंड बाद हैंड नज आ जाए»
   (replaces [s03-nonavhand] of the same day, which took the hand off आगे): once आगे is up in colour and pressable, nothing is
   playing and no other hand is out, 2.5 s with no tap or key puts the engine's hand on आगे (nudgeNavBtn, kept by the hook
   above as S03_NAVHAND, so [s03-hand-when-live] still hides it whenever आगे cannot be pressed). It stays until आगे is tapped
   or the page changes; if something else takes it away (the speaker, a new voice), it comes back after the next 2.5 s of quiet.
   Not on the runner game's page (the game covers आगे and moves on by itself). ==== */
(function(){
  "use strict";
  const QUIET = 2500;
  let quietSince = 0, idx = -1;
  const reset = ()=>{ quietSince = 0; };
  ["pointerdown", "keydown"].forEach(ev => document.addEventListener(ev, reset, true));
  setInterval(()=>{
    try{
      if(typeof CARD === "undefined" || typeof state === "undefined" || typeof window.S03_NAVHAND !== "function") return;
      if(state.idx !== idx){ idx = state.idx; quietSince = 0; }
      const sl = CARD.slides[state.idx], nb = document.getElementById("navBtn"), nh = document.getElementById("nudgeHand"), b = document.body;
      const playing = (typeof isPlaying !== "undefined" && isPlaying);
      const ok = !!(sl && sl.type !== "MINI_GAME" && nb && nh && b && nb.classList.contains("active") && !nb.disabled
                 && getComputedStyle(nb).pointerEvents !== "none" && !b.classList.contains("is-start") && !b.classList.contains("hi03-vo")
                 && !playing && !state.locked && !state.hintActive && !nh.classList.contains("show"));
      if(!ok){ quietSince = 0; return; }
      if(!quietSince){ quietSince = performance.now(); return; }
      if(performance.now() - quietSince < QUIET) return;
      quietSince = 0;
      window.S03_NAVHAND();
    }catch(e){}
  }, 150);
})();


/* ==== [s03-spk-repo] user 2026-12-23 «QA bugs: स्पीकर और नेक्स्ट बटन के ट्रिगर Bindu-aur-Chandrabindu रेपो जैसे करो; गेम के मैकेनिक्स कुछ
   नहीं बदलने»: the speaker / Next / Swifty triggers of that repo (HI03H11_L01_S01), nothing else.
   - SPEAKER GREY = DEAF (its BUG_09 / BUG_07 / BUG_16): besides the voice + 0.7 s the engine already greys it for, the speaker
     is grey from the first frame of a page until the page's opening voice is over (something spoken, then 0.7 s of quiet;
     a page that says nothing lets go after 8 s), after the right answer until the next page, and from the आगे tap until the
     next page is up. body.s03-spk-hold (ref_layer.css).
   - A SPEAKER TAP (its BUG_01 / BUG_12): आगे is grey from the tap (body.hi03-vo, above) and the hand on आगे goes away.
     On a teach page whose आगे is already up the speaker says «इस बटन पर टैप कीजिए।» with आगे grey and no hand. Once hint 3
     has put the hand on the answer, the speaker says that last line (hint 3) again, the hand coming back when it ends
     (its BUG_11). Otherwise the page's own replay runs as before.
   - SWIFTY (its BUG_06): the sad (try-again) face stays for the whole wrong-answer moment - the buzz, the hint line, any
     read-out - and turns back to her normal face 0.25 s after it is over (after 3 s if nothing is said). ==== */
(function(){
  "use strict";
  const NAV_SRC = "assets/Audio/vo_nav_nudge.ogg";
  const H3 = /(_hint3|^vo_rev_)/;
  let voQuiet = 0;
  let page = null, heard = false, openAt = 0, quietSince = 0, leaving = -1, sadAt = 0, sadHeard = false, h3 = null, h3Idx = -1;
  window.__spkIntro = false;
  const B = ()=> document.body;
  const playing = ()=> (typeof isPlaying !== "undefined" && isPlaying);
  function hold(on){ const b = B(); if(b && b.classList.contains("s03-spk-hold") !== on) b.classList.toggle("s03-spk-hold", on); }
  function hook(){
    if(typeof window.play === "function" && !window.play.__s03spk){
      const op = window.play;
      const w = function(src){
        try{ const id = String(src || "").split("/").pop().split("?")[0].replace(/\.[a-z0-9]+$/i, "");
             if(H3.test(id) && typeof state !== "undefined"){ h3 = src; h3Idx = state.idx; } }catch(e){}
        return op.apply(this, arguments); };
      window.__s03Inherit(w, op); w.__s03spk = true; window.play = w;
    }
    if(typeof window.mountSlide === "function" && !window.mountSlide.__s03spk){
      const om = window.mountSlide;
      const w = function(){ try{ window.__spkIntro = true; hold(true); }catch(e){} return om.apply(this, arguments); };
      window.__s03Inherit(w, om); w.__s03spk = true; window.mountSlide = w;
    }
  }
  hook(); setTimeout(hook, 0); setTimeout(hook, 1500);
  setInterval(()=>{
    try{
      hook();
      if(typeof state === "undefined") return;
      const now = performance.now();
      const seq = playing() || !!state.revealing || !!state.demoRunning;
      const vo = playing();                                         /* [s03-spk-blue] grey = a voice, not a silent demo */
      if(state.slideStart !== page){ page = state.slideStart; heard = false; openAt = now; quietSince = 0; voQuiet = 0; window.__spkIntro = page != null; }
      if(seq){ quietSince = 0; } else if(!quietSince) quietSince = now;
      if(vo){ voQuiet = 0; heard = true; } else if(!voQuiet) voQuiet = now;
      const settled = !vo && now - voQuiet >= 700;
      if(window.__spkIntro && ((heard && settled) || (!heard && now - openAt > 8000))) window.__spkIntro = false;
      hold(!!(window.__spkIntro || state.locked || leaving === state.idx));
      /* Swifty back to normal when the wrong-answer moment is over */
      if(typeof swMood !== "undefined" && swMood === "tryagain"){
        if(!sadAt){ sadAt = now; sadHeard = false; }
        if(seq) sadHeard = true;
        if((sadHeard && !seq && now - quietSince >= 250) || (!sadHeard && now - sadAt > 3000)){
          sadAt = 0; if(typeof setSwMood === "function") setSwMood("point");
        }
      } else sadAt = 0;
    }catch(e){}
  }, 80);
  const stop = e => { e.stopImmediatePropagation(); if(e.cancelable) e.preventDefault(); };
  document.addEventListener("click", e => {
    try{
      const t = e.target, b = B();
      if(!t || !t.closest || typeof state === "undefined") return;
      if(t.closest("#navBtn")){                                   /* leaving this page: the speaker stays grey till the next one */
        const nb = document.getElementById("navBtn");
        if(nb && nb.classList.contains("active") && !nb.disabled) leaving = state.idx;
        return;
      }
      const chip = t.closest("#audioChip, .audio-chip, .tut-audio");
      if(!chip || chip.closest("#startGate")) return;
      if(b.classList.contains("spk-busy") || b.classList.contains("s03-spk-hold") || playing()){ stop(e); return; }
      const sl = (typeof CARD !== "undefined") ? CARD.slides[state.idx] : null, nb = document.getElementById("navBtn");
      window.__hi03ReplayAt = performance.now();
      const nh = document.getElementById("nudgeHand");
      if(sl && sl.phase === "tutorial" && nb && nb.classList.contains("active")){   /* [s03-tspk-nav] user 2026-12-23: a finished teach page's speaker says «इस बटन पर टैप कीजिए।» */
        stop(e); b.classList.remove("hi03-navnudge");
        if(typeof stopNudge === "function") stopNudge();
        if(typeof play === "function") play(NAV_SRC, ()=>{});
        return;
      }
      if(typeof window.__s03TapAgainSay === "function" && window.__s03TapAgainSay.idx === state.idx){
        stop(e); window.__s03TapAgainSay(); return;                 /* [s03-spk-blue] T2 waiting for taps: its line again */
      }
      if(h3 && h3Idx === state.idx && nh && (nh.classList.contains("show") || document.querySelector("#stage .is-nudge")) && !state.locked){   /* [s03-g12-nohand] G1/G2 show the answer with no hand */
        stop(e);                                                    /* the hand stays; [s03-hand-when-live] hides it while it speaks */
        if(typeof play === "function") play(h3, ()=>{});
        return;
      }
      if(typeof stopNudge === "function") stopNudge();              /* the page's own replay; the hand goes */
      /* [s03-spk-dead] user 2026-12-23 «कभी-कभी स्पीकर दबाने पर कुछ नहीं होता»: the engine's replay silently refuses while a page is
         still bringing its options in (state.revealing - G4, G7, G8 right after the question) or runs a silent demo, though the
         speaker is blue there (no voice). Then the speaker says the page's question itself, so a blue speaker always speaks. */
      if(state.revealing || state.demoRunning || (state.ownsAudio && !state.replayAudio)){
        const src = (sl && typeof audioFor === "function") ? (audioFor(sl, "prompt") || audioFor(sl, "instruction")) : null;
        if(src && typeof play === "function"){ stop(e); state.audioReplays = (state.audioReplays || 0) + 1; play(src, ()=>{}); }
        return;
      }
    }catch(err){}
  }, true);
})();

/* ==== [s03-spk-sure] user 2026-12-23 QA «काफ़ी देर पेज पर रहकर, VO चलते समय स्पीकर आइकन 3-4 बार दबाने के बाद उस आइकन से VO आना ही बंद
   हो जाता है, पूरी फ़ाइल में» (video: G4, the speaker blue, taps on it, no voice, the speaker never turns grey - so no clip was even
   started). Not reproduced here (fast taps, long idle, idle repeats, normal autoplay rules: every tap spoke), so two nets that
   hold whatever swallowed it:
   1. A tap on a BLUE speaker (no voice, no grey hold) that has not started a clip within 0.3 s plays the page's line itself:
      on a finished teach page the Next line, after Hint 3 the hint-3 line still on screen, otherwise the page's question.
   2. A stale lock: isPlaying on with no clip behind it (no Web Audio source, no <audio>, no speech) for 4 s is cleared with
      stopAudio(), so the speaker, the answers and Next can never stay dead behind a voice that is not there. ==== */
(function(){
  "use strict";
  let lastPlay = 0, lastSrc = null;
  function hook(){
    const op = window.play;
    if(typeof op !== "function" || op.__s03sure) return;
    const w = function(src){ lastPlay = performance.now(); lastSrc = src || null;
      /* [s03-net-queue] a line that still has to download goes first: the background warm-up waits for it */
      try{ if(src && typeof _voiceBuffers !== "undefined" && !_voiceBuffers.has(src) && typeof _loadVoiceBuffer === "function"){
        window.__s03PlayWait = (window.__s03PlayWait || 0) + 1;
        const back = ()=>{ window.__s03PlayWait = Math.max(0, (window.__s03PlayWait || 1) - 1); };
        _loadVoiceBuffer(src).then(back, back); } }catch(e){}
      return op.apply(this, arguments); };
    Object.keys(op).forEach(k => { try{ w[k] = op[k]; }catch(e){} });     /* keep the other wrappers' marks */
    w.__s03sure = true; window.play = w;
  }
  hook(); setTimeout(hook, 0); setTimeout(hook, 1600);
  const playing = ()=> (typeof isPlaying !== "undefined" && isPlaying);
  function lineFor(){
    try{
      const sl = CARD.slides[state.idx], nb = document.getElementById("navBtn");
      if(sl && sl.phase === "tutorial" && nb && nb.classList.contains("active")) return "assets/Audio/vo_nav_nudge.ogg";
      if(sl && document.querySelector("#stage .is-nudge") && typeof audioFor === "function"){
        const h = audioFor(sl, "hint3") || null; if(h) return h; }
      return (sl && typeof audioFor === "function") ? (audioFor(sl, "prompt") || audioFor(sl, "instruction")) : null;
    }catch(e){ return null; }
  }
  document.addEventListener("click", e => {
    try{
      hook();
      const t = e.target, b = document.body;
      const chip = t && t.closest && t.closest("#audioChip, .audio-chip, .tut-audio");
      if(!chip || chip.closest("#startGate") || typeof state === "undefined") return;
      if(playing() || b.classList.contains("spk-busy") || b.classList.contains("s03-spk-hold")) return;   /* grey: taps are meant to do nothing */
      const tap = performance.now(), idx = state.idx;
      setTimeout(()=>{
        try{
          if(state.idx !== idx || lastPlay >= tap || playing()) return;
          const src = lineFor(); if(!src) return;
          if(typeof SwiftPAL !== "undefined") SwiftPAL.emit("speaker_rescue", { slide_id: (CARD.slides[idx] || {}).id });
          play(src, ()=>{});
        }catch(err){}
      }, 300);
    }catch(err){}
  }, true);
  let staleSince = 0;
  /* [s03-vo-sure] a stale lock ends the line the normal way (its onEnd runs, so the page goes on); stopAudio() only if that is gone */
  function finish(){ try{ if(!(typeof window.__s03VoFinish === "function" && window.__s03VoFinish()) && typeof stopAudio === "function") stopAudio(); }catch(e){} }
  /* [s03-vo-sure] a tap while the lock has had no clip behind it for 1.5 s (and nothing is downloading) frees it at once */
  document.addEventListener("pointerdown", ()=>{ try{
    if(!staleSince || performance.now() - staleSince < 1500) return;
    if(lastSrc && typeof _voiceLoads !== "undefined" && _voiceLoads.has(lastSrc)) return;
    staleSince = 0; finish(); }catch(e){} }, true);
  setInterval(()=>{
    try{
      hook();
      const none = playing() && !(typeof currentVoiceSource !== "undefined" && currentVoiceSource)
                   && !(typeof currentAudio !== "undefined" && currentAudio)
                   && !(window.speechSynthesis && speechSynthesis.speaking);
      if(!none){ staleSince = 0; return; }
      if(!staleSince){ staleSince = performance.now(); return; }
      /* [s03-net-stall] while this line is still downloading (a slow live network) it gets 12 s, not 4 */
      let cap = 4000; try{ if(lastSrc && typeof _voiceLoads !== "undefined" && _voiceLoads.has(lastSrc)) cap = 12000; }catch(e){}
      if(performance.now() - staleSince > cap){ staleSince = 0; finish(); }
    }catch(e){}
  }, 250);
})();
