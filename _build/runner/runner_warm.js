  /* boot() runs after this script and the landing can be re-entered, so poll briefly rather than
     racing a single frame — the same belt-and-braces matraHLSoon uses. */
  /* [r77] THE GAME'S ART ARRIVES BEFORE THE GAME DOES. On a first visit the runner used to start
     fetching everything the moment its page mounted, and drew its code-only first draft until the
     files landed. Ten seconds after this page has loaded, the files the game's first frame is made
     of - plus its music and voice - are fetched quietly, one after another, into the browser cache. */
  (function warmRunner(){
    /* [r126] AT THE GAME'S OWN ADDRESSES, AND ALL OF IT. r124 gave the game's pictures a version
       (`?v=`) so a device cannot keep old art - but this warm-up still fetched the plain names, a
       different address, so it warmed nothing and the game downloaded everything as it opened
       (Yasir: "it still shows the previous version for 2-3 seconds"). It now asks for exactly what
       the game asks for: every picture it loads (the list is written in by the build from the game's
       own art table), the video it will play, and its music - one file at a time, low priority, so
       it never competes with the lesson's own voice. The pictures are kept, decoded, until the game
       has started. */
    const D = "assets/MatraRunner/";
    const ART_V = "__MR_ART_V_STAMP__", AUD_V = "__MR_AUDIO_V_STAMP__";
    const imgs = "__MR_ART_LIST__".split(",").filter(Boolean);
    const vid = (()=>{ try{ const v = document.createElement("video");
                       return v.canPlayType('video/webm; codecs="vp9"') ? "bg_valley.webm" : "bg_valley.mp4"; }
                     catch(e){ return "bg_valley.mp4"; } })();
    window.__mrWarm = [];
    const start = ()=>{
      /* [s03-preload] user 2026-12-23: and the rest the game asks for as it opens - Swiftee (character.svg), the level-2
         word pictures (rn_*, at the lesson's stamped address), every voice line, the right / wrong sounds */
      const st = window.S03_STAMP || (u => u);
      const q = imgs.map(f => ({ img:true, url: D + f + "?v=" + ART_V }))
        .concat([{ img:true, url: D + "character.svg?v=" + ART_V }])
        .concat("__MR_RN_LIST__".split(",").filter(Boolean).map(f => ({ img:true, url: st("assets/Images/" + f) })))
        .concat([{ url: D + vid + "?v=" + ART_V }, { url: D + "bgm_game.ogg?v=" + AUD_V }])
        .concat("__MR_VOICE_LIST__".split(",").filter(Boolean).map(f => ({ url: D + "voice/" + f + "?v=" + AUD_V })))
        .concat(["sfx_fb_correct.ogg", "sfx_fb_incorrect.ogg"].map(f => ({ url: "assets/Audio/" + f + "?v=" + AUD_V })));
      let i = 0;
      (function next(){ if(i >= q.length) return;
        const it = q[i++];
        if(it.img){ const im = new Image(); im.decoding = "async"; window.__mrWarm.push(im);
                    const go = ()=> setTimeout(next, 30);
                    im.onload = im.onerror = go; im.src = it.url; return; }
        fetch(it.url, { priority:"low" }).then(r => r.blob()).catch(()=>{}).then(()=> setTimeout(next, 60)); })();
    };
    /* [r126] after the cover, and after the lesson's own first clips have had a head start */
    const arm = ()=> (window.__afterCover || (f => f()))(()=> setTimeout(start, 6000));
    if(document.readyState === "complete") arm(); else window.addEventListener("load", arm);
  })();
