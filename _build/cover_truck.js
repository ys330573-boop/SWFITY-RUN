  /* [s03-cover-truck] user 2026-12-15 picked variant 2 of the cover demo («ट्रक से सामान गिरा»): a toy truck drives across
     the cover card from right to left; at each card's place it gives a little bump and tosses a word card out of its bed;
     the card spins, bounces 2-3 times on the ground and settles in a row; then each card hops and its word lights up.
     Only the INSIDE of the cover changes - the card panel, the 3D title, Play, Swifty and the speaker are untouched.
     SFX (procedural, through the engine's voice AudioContext, silent when muted / off the cover): a horn as the truck
     comes in, its engine rumble panning right to left, a pop on each toss, a thud + boing on landing, a note per hop. */
  /* [s03-cover-vo] user 2026-12-15 «animation complete -> then the VO -> when the VO ends, Play»: the boot loader waits on
     this promise before the greeting (build.py [s03-cover-vo]); resolved when the cards have done their hops. A 12 s
     watchdog resolves it whatever happens, so the greeting (and with it Play) can never be held back for good. */
  /* [s03-cover-tap] user 2026-12-23 «Vercel link पर glitch; screen load होने के बाद मैं टैप करूँ तो animation + SFX + music
     अपने आप चलें, कोई hand nudge नहीं»: a fresh link has no user gesture yet, so the browser kept the truck's SFX and the
     greeting silent while the animation already ran. Now the cover waits, still, for the first tap anywhere (or a key):
     that tap unlocks audio and starts the truck; the greeting and Play follow as before. No hint, no hand. */
  let _s03CoverDone = () => {}, _s03Tapped = () => {};
  window.S03_COVER_WAIT = new Promise(r => { _s03CoverDone = r; });
  window.S03_COVER_BUSY = false;
  window.S03_TAP_WAIT = new Promise(r => { _s03Tapped = r; });
  (function(){
    const first = () => {
      window.removeEventListener("pointerdown", first, true); window.removeEventListener("keydown", first, true);
      if(document.querySelector(".s03-tcov:not(.s03-still)")) window.S03_COVER_BUSY = true;   /* this tap only starts the cover */
      setTimeout(_s03CoverDone, 12000);                    /* watchdog from the tap: the greeting is never held for good */
      _s03Tapped();
    };
    window.addEventListener("pointerdown", first, true); window.addEventListener("keydown", first, true);
  })();
  window.S03_TRUCKCOV = function(el, hero){
    const card = el.closest(".sg-card") || el;
    card.querySelectorAll(".s03-tcov").forEach(n => n.remove());
    const W = 1229;                                     /* the cover card (ref_layer.css (1)): 1229 x 646 */
    const XS = [269.5, 499.5, 729.5, 959.5];            /* card centres; the row ends 20 px above Play (y 494) */
    const CW = 200, CH = 220, BOT = 478;                /* card size, the ground line under the cards (the grass edge, y 482) */
    const TW = 340, TH = Math.round(TW * 354 / 640), TTOP = 548 - TH;   /* the truck, on the sandy road (y 500-551) */
    const COL = [["#4FAE22", "#93DC5C", "#E4F7CD"], ["#EC4B8A", "#FF94BD", "#FFE2EE"],
                 ["#F2A000", "#FFCF4D", "#FFF1C9"], ["#9452D6", "#C495F2", "#F0E2FF"]];
    const wrap = document.createElement("div");
    wrap.className = "s03-tcov";
    const cards = (hero.cells || []).slice(0, 4).map((c, i) => {
      const sh = document.createElement("div");
      sh.className = "s03-tshadow"; sh.style.left = (XS[i] - 85) + "px"; sh.style.top = (BOT - 12) + "px";
      const d = document.createElement("div");
      d.className = "s03-tcard";
      d.style.left = (XS[i] - CW / 2) + "px"; d.style.top = (BOT - CH) + "px";
      d.style.setProperty("--c", COL[i][0]); d.style.setProperty("--l", COL[i][1]); d.style.setProperty("--p", COL[i][2]);
      d.innerHTML = '<div class="s03-twin">' + imgOrEmoji(c.img, c.emoji, "s03-timg", "s03-temoji") +
                    '<div class="s03-tpill">' + c.word + "</div></div>";
      wrap.appendChild(sh); wrap.appendChild(d);
      return { d, sh, x: XS[i] };
    });
    const truck = document.createElement("div");
    truck.className = "s03-truck";
    truck.style.width = TW + "px"; truck.style.height = TH + "px"; truck.style.top = TTOP + "px";
    truck.innerHTML = '<div class="s03-tbob"><div class="s03-tbump">' + imgOrEmoji("obj_truck", "🚚", "s03-ttruck", "s03-temoji") + "</div></div>";
    wrap.appendChild(truck);
    card.appendChild(wrap);
    el.classList.add("show");
    const still = (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) || !wrap.animate;
    if(still){ wrap.classList.add("s03-still"); _s03CoverDone(); return; }

    /* ---- sound ---- */
    const onCover = () => document.body.classList.contains("is-start");
    const AC = () => { try{ if((typeof isMuted !== "undefined" && isMuted) || !onCover()) return null; return _resumeVoiceAudio(); }catch(e){ return null; } };
    const sweep = (type, f0, f1, dur, vol, delay) => { const c = AC(); if(!c) return;
      const t = c.currentTime + (delay || 0), o = c.createOscillator(), g = c.createGain();
      o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.015); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g).connect(c.destination); o.start(t); o.stop(t + dur + 0.03); };
    const sHorn = () => [0, 0.21].forEach(d => { sweep("square", 466, 466, 0.15, 0.03, d); sweep("square", 587, 587, 0.15, 0.025, d); });
    const sPop = () => { sweep("sine", 360, 980, 0.13, 0.11); sweep("triangle", 720, 1500, 0.09, 0.03, 0.02); };
    const sLand = k => { sweep("sine", 150, 55, 0.15, 0.24 * k); sweep("triangle", 240, 520, 0.2, 0.06 * k, 0.02); };
    const sNote = f => { sweep("sine", f, f * 1.01, 0.28, 0.08); sweep("sine", f * 2, f * 2, 0.18, 0.025); };
    const rumble = ms => { const c = AC(); if(!c) return () => {};
      const t = c.currentTime, end = t + ms / 1000;
      const o = c.createOscillator(), lfo = c.createOscillator(), lg = c.createGain(), f = c.createBiquadFilter(), g = c.createGain();
      o.type = "sawtooth"; o.frequency.value = 58; lfo.frequency.value = 9; lg.gain.value = 7;
      f.type = "lowpass"; f.frequency.value = 330;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.07, t + 0.5);
      g.gain.setValueAtTime(0.07, end - 0.7); g.gain.exponentialRampToValueAtTime(0.0001, end);
      lfo.connect(lg).connect(o.frequency); o.connect(f).connect(g);
      if(c.createStereoPanner){ const p = c.createStereoPanner(); p.pan.setValueAtTime(0.8, t); p.pan.linearRampToValueAtTime(-0.8, end); g.connect(p).connect(c.destination); }
      else g.connect(c.destination);
      o.start(t); lfo.start(t); o.stop(end + 0.05); lfo.stop(end + 0.05);
      return () => { try{ const n = c.currentTime; g.gain.cancelScheduledValues(n); g.gain.setValueAtTime(Math.max(g.gain.value, 0.0001), n);
        g.gain.exponentialRampToValueAtTime(0.0001, n + 0.25); o.stop(n + 0.3); lfo.stop(n + 0.3); }catch(e){} }; };

    /* ---- motion: a toss with gravity, then bounces (y 0 = standing on the ground line), as keyframes ---- */
    const DT = 1 / 60;
    const T = (x, y, r, s, sx, sy) => ({ opacity: 1, transform: "translate(" + x.toFixed(1) + "px," + y.toFixed(1) + "px) rotate(" + r.toFixed(1) +
      "deg) scale(" + (s * (sx || 1)).toFixed(3) + "," + (s * (sy || 1)).toFixed(3) + ")" });
    const squash = (f, x, r, k) => [[1 + .16 * k, 1 - .2 * k], [1 + .1 * k, 1 - .12 * k], [1 - .03 * k, 1 + .05 * k], [1, 1]]
      .forEach(([a, b]) => f.push(T(x, 0, r, 1, a, b)));
    const toss = (x0, y0, vy, r0) => {
      const g = 3200, e = .42, f = [], hits = [], TT = (-vy + Math.sqrt(vy * vy - 2 * g * y0)) / g;
      for(let t = 0; t < TT; t += DT){
        const p = t / TT, y = y0 + vy * t + g * t * t / 2;
        f.push(T(x0 * (1 - p), y, r0 * Math.pow(1 - p, 2), .45 + .55 * p));   /* grows through the whole flight: small out of the bed, full size on landing */
      }
      hits.push(f.length * DT * 1000); squash(f, 0, 0, 1);
      let v = (vy + g * TT) * e, k = .6;
      while(v > 160){
        const tb = 2 * v / g, wob = (Math.random() < .5 ? -1 : 1) * 5 * k;
        for(let t = 0; t < tb; t += DT) f.push(T(0, Math.min(0, -v * t + g * t * t / 2), wob * Math.sin(Math.PI * t / tb), 1));
        hits.push(f.length * DT * 1000); squash(f, 0, 0, k); v *= e; k *= .55;
      }
      f.push(T(0, 0, 0, 1));
      return { f, dur: f.length * DT * 1000, hits };
    };
    const dust = (x, y, n, big) => { for(let i = 0; i < n; i++){
      const d = document.createElement("div"); d.className = "s03-tdust"; d.style.left = (x - 11) + "px"; d.style.top = (y - 14) + "px"; wrap.appendChild(d);
      const dir = (i - (n - 1) / 2) / ((n - 1) / 2 || 1);
      d.animate([{ transform: "translate(0,0) scale(.4)", opacity: .95 },
                 { transform: "translate(" + (dir * 70 * big) + "px," + (-18 - Math.random() * 18) + "px) scale(" + (1.3 * big) + ")", opacity: 0 }],
                { duration: 520, easing: "ease-out", fill: "forwards" }).finished.then(() => d.remove()).catch(() => {});
    } };

    const timers = [];
    const later = (ms, fn) => timers.push(setTimeout(() => { if(wrap.isConnected) fn(); }, ms));
    const go = () => {
      window.S03_COVER_BUSY = true;
      const X0 = W + 30, X1 = -TW - 40, DUR = 3800, V = (X0 - X1) / DUR, BED = TW * .66, START = 400;
      const bob = truck.querySelector(".s03-tbob"), bump = truck.querySelector(".s03-tbump");
      truck.animate([{ transform: "translateX(" + X0 + "px)" }, { transform: "translateX(" + X1 + "px)" }],
                    { duration: DUR, delay: START, easing: "linear", fill: "both" });
      const bobA = bob.animate([{ transform: "translateY(0)" }, { transform: "translateY(-4px) rotate(-.6deg)" }, { transform: "translateY(0)" }],
                               { duration: 260, iterations: Math.ceil((DUR + START) / 260) });
      let stopRumble = () => {};
      later(START, () => { sHorn(); stopRumble = rumble(DUR); });
      const watch = setInterval(() => { if(!onCover() || !wrap.isConnected){ stopRumble(); clearInterval(watch); } }, 200);
      later(START + DUR + 400, () => clearInterval(watch));
      for(let t = START + 200; t < START + DUR - 200; t += 190) later(t, () => {
        const q = (performance.now() - t0 - START) / DUR, x = X0 + (X1 - X0) * q; if(x > -TW && x < W) dust(x + TW * .8, 544, 2, .6); });
      const t0 = performance.now();
      [3, 2, 1, 0].forEach(i => {
        const cd = cards[i]; if(!cd) return;
        const launchX = cd.x - 70, tl = START + (X0 + BED - launchX) / V;
        later(tl - 60, () => bump.animate([{ transform: "translateY(0)" }, { transform: "translateY(-12px) rotate(1.6deg)", offset: .35 }, { transform: "translateY(0)" }],
                                          { duration: 320, easing: "ease-out" }));
        later(tl, sPop);
        /* [s03-cover-fix] user 2026-12-15 «items look like they come out from below»: the card starts ON TOP of the bed (its bottom
           at the bed's top edge, in front of the truck) and pops up out of it */
        const kf = toss(launchX - cd.x, Math.round(TTOP + TH * .24) - BOT, -650, -30 + Math.random() * 10);
        cd.d.animate(kf.f, { duration: kf.dur, delay: tl, fill: "forwards" });
        kf.hits.forEach((h, k) => later(tl + h, () => {
          if(k === 0){ sLand(1); dust(cd.x, BOT, 6, 1.1); cd.sh.animate([{ opacity: 0, transform: "scale(.5)" }, { opacity: 1, transform: "scale(1)" }], { duration: 300, fill: "forwards" }); }
          else { sLand(.35); dust(cd.x, BOT, 3, .6); }
        }));
      });
      /* all landed: each card hops and its word lights up, a rising note per card */
      const NOTES = [523, 659, 784, 1047];
      later(START + DUR + 1300 + 3 * 220 + 520 + 250, () => { window.S03_COVER_BUSY = false; _s03CoverDone(); });   /* the last hop has landed */
      cards.forEach((cd, i) => later(START + DUR + 1300 + i * 220, () => {
        sNote(NOTES[i]);
        cd.d.animate([{ transform: "translateY(0) scale(1)" }, { transform: "translateY(-26px) scale(1.06)", offset: .45 },
                      { transform: "translateY(0) scale(1.04,.95)", offset: .8 }, { transform: "translateY(0) scale(1)" }],
                     { duration: 520, easing: "ease-in-out", composite: "add" });
        const pill = cd.d.querySelector(".s03-tpill");
        if(pill) pill.animate([{}, { background: "#FF8A00", color: "#fff", offset: .4 }, { background: "#FF8A00", color: "#fff", offset: .7 }, {}], { duration: 900 });
      }));
    };
    /* [s03-after-loader] as the old rope: the entrance starts when the boot loader is gone (body.loaded) */
    const goTap = () => window.S03_TAP_WAIT.then(go);      /* [s03-cover-tap] the truck starts on the child's first tap */
    if(document.body.classList.contains("loaded")) goTap();
    else { const mo = new MutationObserver(() => { if(document.body.classList.contains("loaded")){ mo.disconnect(); goTap(); } });
           mo.observe(document.body, { attributes: true, attributeFilter: ["class"] }); }
  };

  /* [s03-cover-svg-title] user 2026-12-16: design 1 «कैंडी ग्लॉसी» + a little more gap between the words. Drawn as SVG text
     (stroke-linejoin round, so the thick rims stay round). Layers, back to front: soft shadow · white rim (one for the whole
     title) · navy plate with its own depth (one) · per word: the 3D depth (edge → mid → deep, sampled from the reference),
     the solid face, a light bevel top-left, a soft shade bottom-right. Waits for Baloo 2 800 before measuring. */
  window.S03_TITLE_SVG = function(host, words){
    const NS = "http://www.w3.org/2000/svg";
    const COL = [
      {f:"#FE4FA2", hi:"#FFB8DD", e:"#FD0C78", m:"#D60559", d:"#8A0234"},
      {f:"#FEF102", hi:"#FFFBA8", e:"#FFB601", m:"#E07A00", d:"#9A3A00"},
      {f:"#86F901", hi:"#D8FF8A", e:"#06AE00", m:"#008000", d:"#004A02"},
      {f:"#FE9A00", hi:"#FFD9A0", e:"#FF6503", m:"#E23A02", d:"#9A1000"}];
    const NAVY = "#0D2571", NAVYD = "#081A55";
    const o = {fs:110, pad:30, gap:22, thick:2, navy:8, navyDepth:10, white:6, whiteDepth:3, ext:10, bev:[2.5,4], bevBlur:0, bevOp:.7, shadeOp:.35};
    const mix = (a, b, t) => { const p = x => [1,3,5].map(i => parseInt(x.substr(i,2),16)), A = p(a), B = p(b);
      return "#" + A.map((v,i) => Math.round(v + (B[i]-v)*t).toString(16).padStart(2,"0")).join(""); };
    const el = (n, a, parent) => { const e = document.createElementNS(NS, n); for(const k in a) e.setAttribute(k, a[k]); if(parent) parent.appendChild(e); return e; };
    const draw = () => {
      const old = host.querySelector("svg.s03-tsvg"); if(old) old.remove();
      const svg = el("svg", {class:"s03-tsvg", "aria-hidden":"true", "text-rendering":"geometricPrecision", "shape-rendering":"geometricPrecision"}); host.appendChild(svg);
      const defs = el("defs", {}, svg), fs = o.fs, uid = "s03t";
      const S = {"stroke-linejoin":"round", "stroke-linecap":"round"};
      const txt = (w, x, y, extra) => { const t = el("text", Object.assign({x, y, "font-family":"'Baloo 2', 'Noto Sans Devanagari', sans-serif", "font-weight":800, "font-size":fs}, extra || {})); t.textContent = w; return t; };
      const widths = words.map(w => { const t = txt(w, 0, 0); svg.appendChild(t); const b = t.getBBox(); svg.removeChild(t); return b.width; });
      let x = o.pad; const pos = [];
      words.forEach((w, i) => { pos.push(Math.round(x)); x += widths[i] + o.gap; });
      /* [s03-title-sharp] whole-pixel geometry and centring (no translateX(-50%) with a fractional width): the old
         -423.73 px offset put every edge on a half pixel, and the stage's 1.44x scale then smeared it */
      const W = Math.round(x - o.gap + o.pad), H = Math.round(fs * 1.75), base = Math.round(fs * 1.12);
      svg.style.marginLeft = (-Math.round(W / 2)) + "px";
      svg.setAttribute("width", W); svg.setAttribute("height", H); svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      const layer = () => el("g", {}, svg);
      /* [s03-title-sharp] NO svg filters anywhere: a filtered layer can be rasterised at 1x and then scaled by the stage
         (1.44x on a 1920 screen) - that was the blur. The drop shadow is a plain see-through copy, the bevel is crisp. */
      let L = layer(); L.setAttribute("opacity", ".18");
      words.forEach((w, i) => L.appendChild(txt(w, pos[i], base + o.navyDepth + o.ext + 4, Object.assign({fill:"#0A2A6A", stroke:"#0A2A6A", "stroke-width":2*(o.thick+o.navy+o.white)}, S))));
      L = layer();
      words.forEach((w, i) => { for(let d = 0; d <= o.navyDepth + o.ext + o.whiteDepth; d += 1) L.appendChild(txt(w, pos[i], base + d, Object.assign({fill:"#FFFFFF", stroke:"#FFFFFF", "stroke-width":2*(o.thick+o.navy+o.white)}, S))); });
      L = layer();
      words.forEach((w, i) => { for(let d = 0; d <= o.navyDepth + o.ext; d += 1){ const c = d > o.ext ? NAVYD : NAVY; L.appendChild(txt(w, pos[i], base + d, Object.assign({fill:c, stroke:c, "stroke-width":2*(o.thick+o.navy)}, S))); } });
      words.forEach((w, i) => {
        const c = COL[i % COL.length], g = el("g", {}, svg), id = uid + i;
        for(let d = o.ext; d >= 1; d -= 1){ const t = d / o.ext, col = t < .35 ? mix(c.e, c.m, t/.35) : mix(c.m, c.d, (t-.35)/.65);
          g.appendChild(txt(w, pos[i], base + d, Object.assign({fill:col, stroke:col, "stroke-width":2*o.thick}, S))); }
        g.appendChild(txt(w, pos[i], base, Object.assign({fill:c.f, stroke:c.f, "stroke-width":2*o.thick}, S)));
        const m = el("mask", {id:"m"+id, maskUnits:"userSpaceOnUse", x:0, y:0, width:W, height:H}, defs);
        m.appendChild(txt(w, pos[i], base, Object.assign({fill:"#fff", stroke:"#fff", "stroke-width":2*o.thick}, S)));
        m.appendChild(txt(w, pos[i] + o.bev[0], base + o.bev[1], Object.assign({fill:"#000", stroke:"#000", "stroke-width":2*o.thick}, S)));
        el("rect", {x:0, y:0, width:W, height:H, fill:c.hi, opacity:o.bevOp}, el("g", {mask:"url(#m"+id+")"}, g));
        const m2 = el("mask", {id:"n"+id, maskUnits:"userSpaceOnUse", x:0, y:0, width:W, height:H}, defs);
        m2.appendChild(txt(w, pos[i], base, Object.assign({fill:"#fff", stroke:"#fff", "stroke-width":2*o.thick}, S)));
        m2.appendChild(txt(w, pos[i] - 2, base - 3, Object.assign({fill:"#000", stroke:"#000", "stroke-width":2*o.thick}, S)));
        el("rect", {x:0, y:0, width:W, height:H, fill:c.e, opacity:o.shadeOp}, el("g", {mask:"url(#n"+id+")"}, g));
      });
    };
    try{ draw(); }catch(e){}
    if(document.fonts && document.fonts.load) document.fonts.load("800 40px 'Baloo 2'", "एक").then(() => { try{ draw(); }catch(e){} }, () => {});
  };
