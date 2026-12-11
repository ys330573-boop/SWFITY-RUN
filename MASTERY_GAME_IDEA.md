# Mastery game idea — HI03H11_L01_S03 · द्वित्व व्यंजन

**«जुड़वाँ अक्षर की खोज»** (Twin-Letter Hunt): a short check, separate from the lesson, that tells us
whether a child can now **read and recognise double consonants on their own**.

> Status: IDEA for SME review, not built. It reuses the lesson's mechanics; nothing new is needed in the engine.
> Updated to the SME's ruling of 2026-12-01:
> - **mastery = 12/12**;
> - **the child gets hints and is moved forward**;
> - **easy words only**;
> - **no «ज़ोर» line**;
> - **no च्छ / द्ध / ट्ठ-type words** (बुद्धि, चिट्ठी). Only the SAME consonant written twice counts.

## 1. What is checked
The skill row has two parts and two named mistakes. The check tests each of them separately:

| Strand | What the child must show | Mistake it catches |
|---|---|---|
| **A. पहचान** (recognise) | Picks the द्वित्व word from a set that also has a plain word and a conjunct word | (2) treats any conjunct (प्य, स्त, ट्र…) as द्वित्व |
| **B. सुनकर पहचानना** (hear the double) | Hears a word and picks it: is the letter there once or twice? | (1) reads the double as a single letter («सच्चा» → «सचा») |
| **C. कहाँ है?** (locate) | Taps the part of the word where the letter repeats | the curriculum's own interaction: «दोहराए गए व्यंजन पर टैप» |
| **D. वाक्य में पढ़ना** (read in context) | Completes a sentence; the right word has a double, and a decoy has the same letter once | (1), in real reading |

**12 items, 3 per strand. About 5 minutes.**

## 2. The game
**Story frame:** झुनझुन (the LO's monster) has a chest with 12 twin locks. Each item opens one lock, and the chest
opens at the end. There is no score, no timer and no stars on screen.

**Hints: the child is always moved forward.** Every item uses the lesson's ladder:
1. **1st wrong:** shake + «फिर से पढ़िए / फिर से सुनिए।»
2. **2nd wrong:** a spoken clue (e.g. «गदा में द एक बार है।»).
3. **3rd wrong:** glow the answer, lock the rest, show the hand, and wait for the child to tap it.

The child always finishes the item and goes on; nobody gets stuck.

**What is scored:** an item counts as **mastered only if it is answered right on the first try, with no hint.**
An item finished with any hint is recorded as "needed help".

**Fair to the child:**
- **Every word is NEW.** None of the lesson's 31 द्वित्व words appear, so memorising the lesson does not pass.
- **Easy, everyday words only.**
- **Answer positions are balanced** (left / middle / right equally) and the order is shuffled within each strand.
- **In Strand B the target is spoken, never written.** Only the options are shown.

## 3. Item bank (all new, all easy)

**Strand A: tap the द्वित्व word** (one द्वित्व, one plain, one conjunct)
| Options | Answer |
|---|---|
| हड्डी · हिरन · प्यास | हड्डी |
| दोस्त · कमरा · धक्का | धक्का |
| छतरी · छक्का · ट्रेन | छक्का |

**Strand B: listen and tap** (the word is spoken; two options differ only in once vs twice)
| Spoken | Options | Answer |
|---|---|---|
| चुन्नी | चुनी · चुन्नी · चाबी | चुन्नी |
| पत्ती | पति · पानी · पत्ती | पत्ती |
| गद्दा | गद्दा · गदा · गाड़ी | गद्दा |

**Strand C: tap where the letter repeats** (the word is split into akshara chips)
| Word (chips) | Tap |
|---|---|
| उ · त्त · र | त्त |
| दि · ल्ली | ल्ली |
| ह · ल्ला | ल्ला |

**Strand D: complete the sentence** (picture + sentence; the decoy is the same word with the letter once)
| Sentence | Options | Answer |
|---|---|---|
| आम अभी ___ है। | कचा · कच्चा · कछुआ | कच्चा |
| किताब का ___ फट गया। | पानी · पना · पन्ना | पन्ना |
| माँ ने ___ की सब्ज़ी बनाई। | कद्दू · कदू · कमल | कद्दू |

## 4. Result and what happens next
| Result | Decision | Next |
|---|---|---|
| **12 / 12 on the first try, no hints** | **Mastered** | Move on to the next skill |
| Anything less | **Not yet** | Replay only the lesson screens for each strand that needed help, then retake the check with a fresh item set |

Which lesson screens to replay for each strand:

| Strand | Lesson screens |
|---|---|
| A | G1, G2, G6 |
| B | T2, G3 |
| C | T1, G4, G5 |
| D | G10, G11 |

**Retake:** the developer keeps a second set of 12 new, easy words in the same four strands, so the child never
sees the same item twice.

**Mistake flags for the teacher dashboard:**
- **Misconception 2.** Raised when the child picks the **conjunct** option, on any try, in Strand A.
- **Misconception 1.** Raised when the child picks the **single-letter** form in Strand B or D.

## 5. Signals
- `mastery_item`: sent for every item, with `{slide_id, strand, word, first_try, hints_used, chosen_first, latency_ms, misconception_tag}`.
  `misconception_tag` is `conjunct_as_dvitva`, `single_for_double`, or none.
- `mastery_result`: sent once at the end, with `{first_try_correct, mastered: first_try_correct == 12, strands_needing_help, flags}`.

## 6. Build notes (for the developer)
| Strand | Module |
|---|---|
| A, B | `TRAIN_TAP` |
| C | `WORD_HUNT`, with akshara chips as tokens; one target per screen |
| D | `SENTENCE_COMPLETE` |

- All of these already exist in this lesson's engine_local, with the 3-rung hint ladder.
- The only addition is the scoring: an item is "mastered" when the slide reports `first_try:true` and no `hint_shown`.

**For the SME to confirm (open questions):**
1. Strand D uses non-words as decoys (कचा, पना, कदू) so the child must notice the missing double. Is that OK?
2. In Strand B, are चुनी / चुन्नी, पति / पत्ती, गदा / गद्दा easy enough as listening pairs?
