# Prompt: make my game look and behave exactly like a reference repo

Paste the prompt below into Claude Code, opened in the folder of the game you want to change. Fill in the two
`<…>` lines first. It asks Claude to report the differences first; you then answer which ones to implement.

---

```text
REFERENCE (copy its UI and behaviour from here): <https://github.com/…/reference-repo>
MY GAME (change this one):                       <path or repo of my game, e.g. D:\2\HI03H11_L01_S03_Dvitva_Vyanjan>

Goal: my game must LOOK and BEHAVE exactly like the reference: the same UI structure, box sizes, ratios,
responsive scheme, animations, triggers and QA fixes. My game's CONTENT and CONCEPT stay as they are: the words,
pictures, voice lines, screen order and mechanics. Do not copy the reference's content, and do not change my
thumbnails or pictures, only the boxes and panels around them.

STEP 1: COMPARE, DON'T CHANGE ANYTHING YET
1. Clone the reference into a temp folder and run both games locally over http (and once from file://).
2. Take screenshots of every screen of both at 1280x720, 1024x768, 1920x1080 and 844x390 (a phone in landscape),
   and frame-by-frame sequences (every 1 s) of the cover page and the end screen.
3. Measure, in stage px (the 1333x750 design stage, divide by --scale), every box on each screen type:
   position, width x height, border width and colour, radius, background, box-shadow, font size.
4. Read the reference's own change notes in its code ([HI03] user …, [rNN], QA …): they explain why each rule exists.
5. Give me a table: item | my game now (numbers) | reference (numbers). Cover at least the checklist below. Then stop
   and wait for me to choose which rows to implement.

CHECKLIST (compare every row)
A. Screen and ratio
   - stage 1333x750 (16:9), contain-fit inside the phone's safe area (notch), scaled UP to fill, no crop, no stretch
   - what the bands outside the 16:9 show (the page colour or picture of each screen type: white on teach
     screens, a picture on practice screens, the blue sky on the cover)
   - the "turn your phone" card when held upright (and the sound waits while it is up); fullscreen and landscape
     on Play on a phone browser
B. Cover page
   - cover card size, margin, rim, radius, shadow (e.g. 1229x646, 52 px in, 8 px white inset rim, radius 40)
   - the FLN animation kit sky: drifting stars, sparkles and bubbles, tap-to-burst, glow, the hole cut over the card
     (measured from the card's real rect), the plain background art without painted-in stars
   - the Swifty GIF (animated webp), its place and size; the VO/speaker icon and what a tap on it does
   - the Play button: hidden while the greeting plays, pops in and pulses when it ends, a pop sound when it
     appears; on press its own sound plays ~0.45 s alone before the gate's whoosh; greyed while a replay plays
C. Teach screens (tutorial)
   - the blue box: size and position (e.g. 1229x646, 52 px in), border, radius, grid background
   - the thumbnail box (picture + word card): size and ratio (e.g. 300x330), border, radius, pastel colour, shadow
   - where the आगे button sits; it is hidden or grey while a voice line plays, and in colour only after it
D. Practice screens
   - the question band (position, height, font size, e.g. 36 px; a long line shrinks to fit)
   - picture boxes, sentence boxes and option cards: border, radius, background, foot shadow;
     the right / wrong / hint states must keep their own colours
   - the page background per screen type
E. Word highlight
   - the word being spoken lights up (orange, a little bigger) in sync with the voice: sentence read-along word
     by word, a named word on a card or option, hint 2 reading the options one by one. Use real word timings
     (from the TTS word boundaries, or measured), not guesses
   - check that no pre-answer line (prompt, line, hint 1) lights the answer
F. End screen
   - the celebration: Swifty jumps first, then speaks with lip-sync (the celebration kit and its 3 sprite sheets),
     the sunburst, the confetti burst, the drifting stars, the arrow button, the end sound
G. Dev tool (?dev=1 / ?nav=1, never shown to children)
   - the navigator ⌂ ⏮ ◀ list ▶ ⏭ plus the «16:9» mask button (remembered), the «engine ready · slides=N»
     banner, the end-of-lesson signal check
   - a jump cancels a phase gate in flight; ⌂ reloads the cover clean
   - the navigator sits above the gate and any full-screen game (z-index), so it can always be clicked
H. Voice hygiene
   - jumping with the dev tool (fast ◀ ▶ and dropdown jumps) must never let a voice line of the screen you left
     play on the new one: guard every say() chain, timer chain and hint timer with a per-mount counter
   - no two voice lines at once; the lesson music ducks under voice and is silent on a game screen with its own music
I. The reference's QA bug list / fixed issues: list which apply to my game and confirm each is fixed in mine.

STEP 2: IMPLEMENT (only the rows I choose)
- Copy the reference's self-contained blocks (an animation kit, the celebration kit, a game) UNCHANGED into
  separate files, with a header naming the repo, commit and line numbers. Adapt only by patches outside them.
- Put the rest in a separate layer (CSS file + JS file) written for MY game's class names, loaded last, and
  apply engine edits as asserted string patches in the build script (each anchor must match exactly once).
  Never hand-edit the built HTML.
- Copy only the reference assets needed (e.g. star SVGs, plain cover background, page backgrounds).
- Someone else may edit the same files while you work: re-read a file before editing it and never undo
  their changes.

STEP 3: TEST (show me the results)
- A full playthrough from the cover to the end screen, answering like a child (with some deliberate mistakes):
  0 console errors, 0 failed requests (404), every expected signal fired.
- Screenshots of every screen at 1280x720, 1024x768 and 844x390, compared with the reference's.
- Cover and end screen frame sequences: stars drifting, the Play pop, the jump-then-speak celebration.
- A randomised dev-tool jump test (file:// and http) that flags any audible voice clip not belonging to the
  screen on show; it must report nothing.
- A read-along trace: which word is lit every 100 ms while a sentence line plays.
- Update the README / status doc: what changed, what was checked, and the decisions left for the SME.
```

---

**टिप्स**
- एक बार में एक ही reference दीजिए। दो repos की चीज़ें मिलानी हों तो हर row के आगे लिखिए कि वह किस repo से लेनी है।
- STEP 1 की table आने पर नंबर से जवाब दीजिए, जैसे «A, B, C1–C3, E, G, H करो; D का background मत बदलो»।
- Thumbnail या picture बदलनी हो तो उसे अलग से साफ़ लिखिए। यह prompt pictures को जानबूझकर नहीं छूता।
