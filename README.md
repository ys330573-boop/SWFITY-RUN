# SWFITY-RUN

**Live (Vercel):** the site root `/` opens the game (`index.html` is the same page as `HI03H11_L01_S03.html`; `python -I _build/build.py` writes both).

# HI03H11_L01_S03 · द्वित्व व्यंजन (एक ही व्यंजन का दोहराव)

Grade 3 Hindi · LO HI03H11_L01 अक्षर संगम · first build: hand-drawn art, placeholder voice.

**2026-12-11:** the game has been rebuilt to the SME review deck (Bindu Gupta's edits of 2026-12-08), on the
HI03H11_L01_S02 "island" engine and layout. The round-3 quest (old screens 14–23) has been removed. See the top section of `IMPLEMENTATION_STATUS.md`.
To rebuild, run `python -I _build/build.py`. The previous game is in `_backup_before_SME_deck/`.
`HI03H11_L01_S03.zip` is the current game (repackaged 2026-12-14).

- **HI03H11_L01_S03.html**: the game. Run `python -m http.server 8833` in this folder, then go to
  http://localhost:8833/HI03H11_L01_S03.html
  - **Screen 14 (MG1)** is the runner game «द्वित्व रनर», copied from the HI02H11_L02_S02 hand-off's slide-19 game.
    Level 1 uses the deck's slide-19 word pairs and Level 2 its slide-20 pairs. The game's art and voice are in
    `assets/MatraRunner/`. After the win the lesson moves on to the celebration by itself.
  - **Review tool:** add `?dev=1` (or `?nav=1`) to the address to get the slide navigator (⌂ ⏮ ◀ list ▶ ⏭)
    and the «engine ready» banner. Add `?slide=N` to open a screen; N counts from 0, so `?slide=13&dev=1` opens the runner (screen 14).
    The «16:9» button on the navigator blacks out everything outside the 16:9 screen; ⌂ reloads the cover.
- **HI03H11_L01_S03_ReviewDeck.pptx**: the SME review deck (17 pages + 2 gates, DRAFT speaker notes).
- **Game.html**: the mastery-check game «जुड़वाँ अक्षर की खोज», a single file. Double-click to open it in Chrome; no server is needed. Mastery = 12/12 first try; hints move the child forward. The «शिक्षक के लिए» button on the end screen shows the result.
- **MASTERY_GAME_IDEA.md**: a separate mastery-check game idea («जुड़वाँ अक्षर की खोज»), 12 items; mastery = 12/12, with hints moving the child forward; only new, easy words.
- **HI03H11_L01_S03.zip**: the CURRENT playable game (html + index.html + card.json + assets), repackaged 2026-12-14. The old zip (from before the SME deck) is `_backup_before_SME_deck/HI03H11_L01_S03_OLD_2026-12-11.zip`; do not use it, nor `_backup_before_SME_deck/HI03H11_L01_S03.html`, for review.
- **REFERENCE_PORT_PROMPT.md**: a reusable prompt to make a game look and behave like a reference repo (UI, ratios, responsive scheme, triggers, dev tool).
- **IMPLEMENTATION_STATUS.md**: the flow, the 31-word bank and the SME decisions of 2026-12-01, what was checked, and open questions.

The pictures are hand-drawn flat-vector art (made without the Gemini key). The voice is the offline Windows voice (Microsoft Kalpana).
is a placeholder until a working GEMINI_KEY is set.




## How to review Game.html
1. **Play it like a child:** double-click `Game.html`. It opens in Chrome; no server is needed.
2. **Review mode:** open `Game.html?review`. The easiest way is to drag Game.html into Chrome, then add `?review`
   to the end of the address. A toolbar appears:
   - ◀ ▶ jump to any of the 12 items;
   - Hint 1 / Hint 2 / Hint 3 show each hint;
   - «12/12 अंत» / «अभ्यास अंत» / «शिक्षक» show the end screens and the teacher panel;
   - a subtitle shows every spoken line.
3. **Write feedback** in **Game_Review.pptx**: one slide per screen (20). Each slide's speaker notes list the
   on-screen text, the spoken line, the options, the answer, the decoys and all three hints. Write your
   recommendation under the DRAFT line in the notes, the same way as the lesson's review deck.
