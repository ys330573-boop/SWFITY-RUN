  SlideModules.MINI_GAME = {
    mount(host, slide){
      const d = slide.data || {};
      newVoEpoch();
      state.ownsAudio = true;
      setNavActive(false);

      /* [r37] THE WHOLE SCREEN IS THE GAME.
         Yasir: "I don't want any other thing on the screen, only game will be played on the
         screen." So the header band goes for the length of this slide - the engine already has
         `.stage.no-band` for screens that own their whole canvas - and the game is built
         straight into the slide host. No frame, no second document: the markup below is the
         game's own, the stylesheet is its own (confined to .mr-root by the embed step), and the
         script is its own, running in this page. */
      const stg = document.querySelector(".stage");
      if(stg) stg.classList.add("no-band", "mg-full");

      const root = document.createElement("div");
      root.className = "mr-root mr-fullscreen";
      root.innerHTML = MATRA_RUNNER_HTML;
      /* [r54] PARENTED TO <body>, not to the slide.
         Yasir: "we don't need any bar on the left, right, top, down ... it should play in the
         entire screen". The lesson's stage is a fixed 1333x750 box scaled to fit, so anything
         inside it is letterboxed by construction - and `position:fixed` cannot escape it
         either, because a transformed ancestor becomes the containing block for fixed
         descendants. Out here the game measures the viewport and fills it. It is removed by
         hand on the way out, since clearHost() can no longer reach it. */
      document.body.appendChild(root);

      /* [r50] THE GAME IS ON SCREEN BEFORE THE INSTRUCTION, not after it.
         Yasir: "we don't need play button, as soon as we enter the page the game starts with a
         small intro." It used to boot in the voice-over's callback, which meant the child spent
         the whole clip looking at an unpainted canvas and then had to find a button. Now it
         boots on arrival and holds itself at a crawl - she runs, the road moves, the level card
         names the matra - and the clip's callback releases it to full speed. */
      let stop = null, done = false, watch = 0;

      /* [r37] TEARDOWN ON THE WAY OUT, not on a timer. The poll below is a backstop for exits
         this screen does not control; the ordinary exit runs it at the exact moment of leaving,
         because a 400ms lag is 400ms of the lesson's header sitting on top of a still-running
         game. */
      const teardownNow = ()=>{
        clearInterval(watch);
        if(stg) stg.classList.remove("no-band", "mg-full");
        /* the music lives in an AudioContext, which outlives the DOM and the rAF loop */
        try{ if(window.MR_audioStop) window.MR_audioStop(); }catch(e){}
        if(stop){ try{ stop(); }catch(e){} stop = null; }
        if(root && root.parentNode) root.parentNode.removeChild(root);
      };

      const finish = (why)=>{
        if(done) return;
        done = true;
        SwiftPAL.emit("mini_game_done", { slide_id: slide.id, phase: slide.phase, value: true,
                                          reason: why, latency_ms: Date.now() - state.slideStart });
        $("navBtn").onclick = ()=>{ teardownNow(); completeSlide(true); };
        setNavActive(true);          /* from page 6 on, this is what carries the lesson onward */
      };

      /* [r37] THE WAY ONWARD, BUILT INTO THE GAME'S OWN HUD.
         While this was an iframe the game posted a message and a little bridge script drew this
         button. Merged, there is no frame and no message to post - and the bridge was gated on
         being embedded, so it would never have run again. It is drawn here instead, styled with
         the game's own `.mute` class so it belongs to the HUD rather than looking like the
         lesson reaching in.
         It is not decoration: a runner has no natural finishing moment, and from page 6 there is
         no आगे button, so without this a child could not leave screen 18 at all. */
      /* [r54] NO BUTTON. There was an आगे key in the game's own HUD, because a runner has no
         natural finishing moment and from page 6 the lesson has no आगे of its own. Yasir wants
         nothing to press, so the game now ends itself - the last level rolls into the win card -
         and this listens for that instead of offering an escape.
         The long timer is not a button in disguise: it is the guarantee that a game which
         somehow never finishes cannot trap a child on the last-but-one screen of a lesson. */
      const addWayOut = ()=>{
        const win = root.querySelector("#scWin");
        if(win) new MutationObserver(()=>{
          if(win.classList.contains("on")) setTimeout(()=> finish("win"), 600);   /* [r125] was 2600 */
        }).observe(win, { attributes:true, attributeFilter:["class"] });
        setTimeout(()=> finish("timeout"), 6*60*1000);
      };

      stop = bootMatraRunner();
      addWayOut();
      const release = ()=>{
        if(CARD.slides[state.idx] !== slide) return;
        try{ if(window.MR_begin) window.MR_begin(); }catch(e){}
      };
      say(A(slide, "prompt"), release);
      setTimeout(release, 7000);    /* a missing or refused clip must not hold the game back */

      /* LEAVING HAS TO TAKE THE GAME WITH IT. Its loop and its window listeners outlive the DOM
         that is thrown away on navigation, so they are handed back deliberately. */
      watch = setInterval(()=>{
        if(CARD.slides[state.idx] === slide) return;
        teardownNow();
      }, 150);
    }
  };

