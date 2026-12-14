# HI03H11_L01_S03 · द्वित्व व्यंजन — implementation status

## 2026-12-11 · rebuilt to the SME review deck, on the S02 ("The island") engine
**Source:** `HI03H11_L01_S03_ReviewDeck.pptx`, with Bindu Gupta's edits of 2026-12-08. **Layout and UX:** the HI03H11_L01_S02
engine (the file9 chrome: white option cards, the yellow → Next pill, the carousel teach screen, the round-3 quest «जादुई पुस्तक की खोज»).
**Rebuild:** `python -I _build/build.py`. The card is `_build/content.py`, the CSS layer is `_build/s03.css`, and the voice is made with
`_build/gen_vo.py`, which only voices new or changed lines. **The earlier build is kept** in `_backup_before_SME_deck/`.

| # | id | mechanic | what the deck asked for |
|---|---|---|---|
| L | landing | moti | new greeting VO; the four pearls now show pictures (पत्ता बिल्ली लड्डू चम्मच) |
| 1 | T1 | NAAM_MEET carousel | moved first: पता → पत्ता, पका → पक्का, with the new VO |
| 2 | T2 | NAAM_MEET carousel | only बिल्ली and मक्का, as ल् + ल = ल्ल and क् + क = क्क; new VO |
| 3 | T3 | WORD_HUNT demo | «अम्मा ने बच्चे को लड्डू दिया।» (new picture `scn_amma_laddoo`) |
| – | T4 | — | deleted in the deck |
| 4–5 | G1–G2 | TRAIN_TAP | new heading and hint lines; the words pop in one by one |
| 6 | G3 | TRAIN_TAP + picture | बिल्ली picture; बिल्ली / बिली / बल्ली |
| 7–8 | G4–G5 | PICK_CONJ | tap म्म / ल्ल / क्क to finish च_च and गु_क |
| – | G6 (old) | — | the द्वित्व / अलग sort was deleted in the deck |
| 9 | G6 | TRAIN_SORT (3 bins) | त्त / ल्ल / ट्ट, with the praise and hint-3 line for each card |
| 10–11 | G7–G8 | SENTENCE_COMPLETE | moved before the word hunts: शक्कर, बल्ला |
| 12 | G9 | WORD_HUNT | «पप्पू ने प्यार से रसगुल्ला खाया।»; Hint 2 highlights the words still to find |
| 13 | G10 | WORD_HUNT | «मुन्ना के पास एक प्यारी बिल्ली है। वह गत्ते के डिब्बे में खेलती है।» (new picture `scn_munna_dibba`) |
| ~~14–23~~ | ~~R0–R5~~ | **REMOVED 2026-12-11 (no longer needed)** — was the round-3 quest | built from the deck's word-pair tables: forest (त्त ल्ल ब्ब क्क trees), river (शक्कर, गुब्बारा), village (पत्ता vs पतंग, कुत्ता vs कुरता), cave (fix चमच बिली मका डिबा), finale |
| 14 | MG1 | MINI_GAME (runner) | the HI02H11_L02_S02 hand-off's slide-19 game «मात्रा रनर», re-pointed at द्वित्व: **Level 1 = deck slide 19's pairs (7), Level 2 = deck slide 20's pairs (6)**; the right portal is the द्वित्व word, the wrong one its look-alike |
| 15 | CEL | CELEBRATION | «शाबाश! आज तो कमाल कर दिया!», with no text on the screen |

**Decisions to confirm with the SME**
- T3: the on-screen sentence is «अम्मा ने बच्चे को लड्डू दिया।», but the deck's VO line says «…चम्मच से खीर खिलाई।». The build uses the on-screen sentence for both.
- G5: the deck's praise VO was a copy of चम्मच's line. It now says «…शब्द बना गुल्लक।».
- T1/T2 have no rule line, because the deck's VO lists none.
- The quest's content is our reading of the deck's two word-pair tables. The deck does not lay the round out screen by screen.
- **Voice:** the new and changed lines are placeholders in the offline Kalpana voice, like the rest. The lone conjunct clips (म्म, क्क, ब्बा …) need an ear-check.

**Verified:** a Playwright playthrough runs from the landing to CEL, with wrong answers on 9 screens to exercise the hints. It found 0 console errors. Every slide was also screenshotted on its own (`?slide=N`).

**2026-12-11 (later) · the hand-off's runner game and `?dev=1` tool** (github.com/CodeWithPiyush0/HI02H11_L02_S02_DEV_HANDOFF)
- **MG1 runner.** The game's code, styles, art, music and two feedback sounds are copied UNCHANGED from the hand-off
  into `_build/runner/` and `assets/MatraRunner/`, so all of its behaviour comes with it, including its numbered QA
  fixes (r36–r134). That covers the full-screen game, the 3-step tutorial, the obstacles, the hearts, a missed pair
  coming back and being read aloud, the celebration, the game ending itself, and the cache stamps. `_build/build_runner.py`
  changes only the content, and asserts each change:
  - **the words:** the SME's two pair tables;
  - **the medallion:** reads «द्वित्व»;
  - **the goal line:** «द्वित्व व्यंजन वाले शब्द पकड़िए।»;
  - **after a miss:** the द्वित्व cluster lights up (it was the ु / ू matra).
  The game's 40 clips are in the lesson's placeholder voice (`_build/gen_runner_vo.py`). The lesson music steps out on this page, because the game has its own music.
- **One fix the tables needed:** a missed pair returns on the pair of portals already waiting, and that used to drop
  the waiting pair. The picker now offers every pair until it is caught, so all 7 / all 6 are asked.
- **The lesson moves on by itself after the game**, as in the hand-off: there, every screen from page 6 auto-advances
  (`_autoAdvance`). This engine shows an आगे button instead, and the full-screen game would cover it, so the
  win card (or the game's 6-minute safety timer) now hands over to the celebration on its own, half a second later.
- **`?dev=1` / `?nav=1`:** the slide navigator (⌂ ⏮ ◀ list ▶ ⏭) now cancels a phase transition that is still running when you jump (hand-off r77).
  The «engine ready · slides=N» banner is back, as in the hand-off, and the end-of-lesson signal check writes into it.
  The navigator also sits ABOVE the round gate and the full-screen game now. At the hand-off's z-index both covered it,
  so its buttons could not be clicked during a gate or during the game. Checked with real clicks: ▶ during a gate
  lands on the chosen page with the gate cancelled, ▶ in the game leaves it (game removed), and ◀ starts it again.
- **After the quest was removed:** `quest_item` and `quest_stage_complete` were taken out of `signals_expected`, because
  no screen sends them any more. **Checked on the 15-screen build:**
  - a full playthrough ran landing → T1 … G10 → MG1 → CEL with 0 console errors, and `lesson_completed` fired;
  - a steered runner test caught all 7 + 6 words, and after the win the lesson moved on to CEL by itself.

**2026-12-11 (later) · Disney 2D art.** The 25 pictures on the landing and pages 1–13 now come from `Images_Disney2D.zip`
(the same file names, see `IMAGES_PAGES_1-13.md`). The object pictures were trimmed to their drawing, and the scenes
stay 800 × 800. The old flat art is in `_backup_images_flat/`. The pages were checked with screenshots and showed no load errors.

---

**2026-12-13 · the layout and QA behaviour of HI03H11_L01_S01** (github.com/Prashantkumar12345678/Bindu-aur-Chandrabindu @2c13779)
Every number was measured on that build's 1333 x 750 stage. The code is in `_build/ref_port.py` and `_build/ref_s01/`.
The FLN animation kit is vendored unchanged; the rest is a layer written for this engine's classes.

- **Layout:**
  - cover card 1229 x 646 (52 px in, 8 px white rim, radius 40); the rope and tags are scaled evenly to fit it;
  - teach blue box 1229 x 646 (52 px in);
  - teach thumbnail box 300 x 330 (5 px #C3C9D2, radius 30, pastel), pictures unchanged;
  - practice picture and sentence boxes: 4 px #CFE0F7, radius 24, soft shadow;
  - option cards: 3 px #CFE3FA, radius 14; right / wrong / hint keep their colours;
  - question line 36 px, shrinking to fit a long line.
- **Page backgrounds:** the meadow (`bg_g2_meadow.webp`) behind the picking and sorting screens (G1–G6); plain
  #F2F7FA behind the sentence screens (G7–G10); white behind the teach screens. The 16:9 ratio and the responsive
  fit were already the same.
- **Cover:**
  - the kit's drifting stars, sparkles and bubbles, with tap-to-burst, the glow and a hole measured over the card
    (on the plain cover background); the stars drift on the end screen too;
  - Play stays hidden while the greeting plays, then pops in, pulses and plays `sfx_pop`;
  - on press, its own sound gets 0.45 s alone before the gate's whoosh.
- **Read-along:** the word being said lights (orange, a little bigger) in sync with the voice. This covers the
  sentence lines on T3/G9/G10 word by word, a named word on a card or option, and «शाबाश! चप्पल…».
  The timings come from the voice's own word boundaries (`_build/gen_word_times.py`, 117/117 clips). No pre-answer
  line lights an answer; only G8 hint 2 reads the options one by one, as the reference's hint 2 does.
- **Voice while a line plays:** आगे / Play are grey and cannot be pressed. आगे stays hidden until it has first been
  shown in colour (body.hi03-vo).
- **The voice of another screen** (heard when stepping with `?dev=1`, e.g. G10's line on MG1, G9's on the cover,
  G3's prompt on G4):
  - say()'s 9 s safety net used to run the old page's next step after a jump;
  - TRAIN_TAP / PICK_CONJ / SENTENCE_COMPLETE timer chains and NAAM_MEET's later() had no page check.
  Every chain now stops when its page is left. ⌂ used to show the cover over a still-talking page; it now reloads the
  cover clean.
- **`?dev=1`:** the reference's «16:9» mask button (blacks out everything outside the stage; remembered).
- **End screen:** already the reference's (the same celebration kit, its jump-then-speak wrapper and byte-identical
  sprite sheets); now with the drifting stars too. (The reference's own end screen shows a broken image for its
  first ~4 s, when its mascot art is lazy-loaded; this one does not.)
- **Checked:**
  - a full playthrough, 0 console errors;
  - screenshots at 1280x720, 1024x768, 1920x1080 and 844x390;
  - cover and end-screen frame sequences;
  - a randomised dev-nav jump test over file:// and http: no foreign voice;
  - a read-along trace (T3, G9: each word lit for exactly its stretch of the clip).
- `REFERENCE_PORT_PROMPT.md` is a reusable prompt for doing the same with another reference repo.

## Earlier build (2026-12-01)

**Stage:** first build, **review deck (hand-drawn art, placeholder voice)** ready: `HI03H11_L01_S03_Built_Review.pptx`
(title, overview, 17 pages, 2 gates, DRAFT speaker notes, each marked PLACEHOLDER).
- **Pictures: 32/32 hand-drawn** flat-vector art (no key needed): `_art/svg/<key>.svg`, rendered with `scripts/render_svg_art.py <bundle>`. No text in any picture. They are not AI-generated; they can be swapped for Gemini art later.
- **Voice: 176/176 placeholder clips** made with the offline Windows voice Microsoft Kalpana, using `_art/kalpana_vo.ps1`.
  Every clip is an ear-check / replace item.
- Why: the `GEMINI_KEY` is still refused as "reported as leaked" (checked 2026-12-01).

**Content source:** `../../scripts/build_skill_HI03H11_L01_S03.py` on `akshar_sangam_lib.py`.
**Engine:** `engine_local/patch_moti.py`, copied from HI03H11_L01_S02 (JOIN_BUILD + equation chip).
**Separate mastery check (idea, not built):** `MASTERY_GAME_IDEA.md`.

## SME decisions (2026-12-01) — applied
- **No «ज़ोर देकर पढ़िए» line.** It is removed from T1, T2 and G3. A build guard fails if «ज़ोर» appears in any spoken or on-screen line.
- **No च्छ / द्ध / ट्ठ-type words** (बुद्धि, चिट्ठी). Only the SAME consonant written twice counts. A build guard enforces this.
- **Only easy, everyday words.** Removed: गदा/गद्दा, टट्टू, तगड़ा, ताज़ी, छत्ता, छल्ला, छप्पर, टक्कर, गत्ता, पत्तल.
  Added instead: पका/पक्का, बचा/बच्चा, बत्ती, पिल्ला, गुड्डा, प्यारी.
- **Mastery game: 12/12, with hints that move the child forward.** See `MASTERY_GAME_IDEA.md`.

## Many words, little repetition
- **31 different easy द्वित्व words.** The S02 build used about 6.
- **No word appears on more than two screens.** The build's variety guard enforces this.
- **Word bank:** अम्मा · उल्लू · कुत्ता · गन्ना · गुड्डा · गुब्बारा · गुल्लक · चप्पल · चम्मच · डिब्बा · पक्का · पत्ता ·
  पत्तियों · पत्ते · पप्पू · पिल्ला · बच्चा · बत्तख · बत्ती · बल्ला · बिल्ली · भुट्टा · मक्का · मिट्टी · मुन्ना · रसगुल्ला ·
  रस्सी · लट्टू · लड्डू · शक्कर · सच्चा.
- **Contrast words:**
  - plain: पता · पका · बचा · बाजा · कमल · पतंग
  - conjunct: पक्षी · ब्रश · ट्रक · बस्ता · प्याज़ · स्कूल · प्यार · प्यारी

## Flow (16 slides: tutorial 4 · guided 11 · independent 1)
| # | id | mechanic | content |
|---|---|---|---|
| 2 | T1 | NAAM_MEET + equation | ल्+ल बिल्ली · ब्+ब डिब्बा · त्+त कुत्ता · क्+क मक्का |
| 3 | T2 | NAAM_MEET (contrast) | पता / पत्ता · पका / पक्का: once vs twice |
| 4 | T3 | WORD_HUNT demo | «बच्चा सच्चा है। / अम्मा पक्का आम लाई।» (the curriculum's words) |
| 5 | T4 | WORD_HUNT demo | «पक्षी पत्ते पर बैठा है।»: पक्षी shown as «द्वित्व नहीं» |
| 6–7 | G1–G2 | TRAIN_TAP | चप्पल vs कमल/ब्रश · गुब्बारा vs ट्रक/पतंग |
| 8 | G3 | TRAIN_TAP (listen) | spoken «बच्चा»: बच्चा / बाजा / बचा |
| 9–10 | G4–G5 | JOIN_BUILD | च[म्+म]च चम्मच · गु[ल्+ल]क गुल्लक |
| 11 | G6 | TRAIN_SORT | द्वित्व vs अलग-अलग व्यंजन: रस्सी मिट्टी गन्ना / बस्ता प्याज़ स्कूल |
| 12 | G7 | TRAIN_SORT 3-way | त्त / ल्ल / ट्ट: बत्तख बत्ती · उल्लू पिल्ला · भुट्टा लट्टू |
| 13 | G8 | WORD_HUNT | «पप्पू ने प्यार से / रसगुल्ला और लड्डू खाए।» |
| 14 | G9 | WORD_HUNT (story) | «मुन्ना के पास एक प्यारी बिल्ली है। / वह पत्तियों में खेलती है।» |
| 15–16 | G10–G11 | SENTENCE_COMPLETE | शक्कर (vs मिट्टी, रस्सी) · बल्ला (vs गुड्डा, लड्डू) |
| 17 | CEL | CELEBRATION | the independent round is the developer's job |

## Verified (browser, placeholders)
- All 16 slides mount with 0 JS errors.
- G3 was driven by hand in the first version (पका wrong, पक्का right). The pair is now बचा / बच्चा, on the same module.
  The JOIN_BUILD module is the same one already verified in S02.
- `_verify_assets.py`: audio 176/176 present. The 32 missing images are the only FAIL.
- **Fixed in self-review:** in G8, «खाए।» wrapped onto a line of its own. The sentence is now split into two lines.

## To finish (once a working key is set)
1. Write `_art/_art_manifest.json` and `_art/_scene_spec.json` for the 32 images (26 cut-outs + 6 scenes), then run
   `gen_objects.py` / `keep_largest.py` / `gen_art.py --no-key`.
2. Quarantine the placeholder `vo_*.ogg` (keep `vo_pt_guided`, `vo_pt_practice`), then run
   `gen_tts.py card.json --ext ogg --voice Leda`.
3. Re-capture, then run `_make_notes.py` and `make_ppt.py`.


## Game.html — the mastery check, built (2026-12-01)
`Game.html` is one self-contained file (246 KB). Images are embedded, and the voice is the browser's Hindi speech.
It needs no other file and no server. It is built from `_game/Game.src.html` by `_game/make_game.py`.
- It implements `MASTERY_GAME_IDEA.md` «जुड़वाँ अक्षर की खोज»: 12 items in strands A–D, shuffled within each strand, with all-new easy words.
- Each correct answer opens one of 12 locks on a chest.
- **Hints:** 1st wrong → shake + hint1; 2nd → spoken clue; 3rd → glow + dim the rest + hand, then wait for the tap.
  The child always moves on. Praise plays only after a first-try answer.
- **Mastery = 12/12 first try with no hint.** The child sees no score.
  A «शिक्षक के लिए» button on the end screen shows:
  - first-try counts per strand;
  - the words that needed help;
  - the misconception flags;
  - which lesson screens to replay.
- Signals `mastery_item` / `mastery_result` go out via `postMessage` and the console.
- **Played through in the browser:**
  - one run with hints → 10/12, NOT YET, both flags raised, replay screens listed;
  - one perfect run → 12/12, «शाबाश! संदूक खुल गया!».
- **Review:** `Game.html?review` adds a toolbar: jump to any item, Hint 1/2/3, the end screens and the teacher panel.
  A subtitle shows every spoken line.
  `Game_Review.pptx` has 20 slides with DRAFT notes, built by `_game/make_game_review.py` (needs the bundle served on :8833).
- The three Strand-D pictures (raw mango, torn page, pumpkin) are hand-drawn inline.

## Open / for the SME
1. Is it OK that the lesson uses the moti look?
2. `MASTERY_GAME_IDEA.md`:
   - Are non-word decoys (कचा, पना, कदू) OK?
   - Are the listening pairs easy enough?
