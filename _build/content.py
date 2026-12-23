# -*- coding: utf-8 -*-
"""HI03H11_L01_S03 · द्वित्व व्यंजन — the card, rebuilt to the SME review deck (HI03H11_L01_S03_ReviewDeck.pptx,
Bindu Gupta's edits of 2026-12-08) on the HI03H11_L01_S02 engine ("The island" layout + round-3 quest).

What the deck asks for, slide by slide (deck slide -> card slide):
  3  Landing          VO rewritten; the four pearls carry their pictures («चित्र के साथ दिखाने हैं»)
  5  T1 (was T2)      moved FIRST; VO rewritten (पता/पत्ता, पका/पक्का)
  6  T2 (was T1)      VO rewritten; only बिल्ली and मक्का are voiced -> two cards
  7  T3               sentence «अम्मा ने बच्चे को गुब्बारा दिया।», 3 targets, new heading + VO
     T4               DELETED in the deck
  9 10 G1 G2          new heading, hint ladder rewritten (hint 2 = the three words only)
  11 G3               now a PICTURE screen: बिल्ली picture, options बिल्ली / बिली / बल्ली
  12 13 G4 G5         tap one whole double consonant (म्म ल्ल क्क) to complete च_च / गु_क
     G6               DELETED in the deck
  14 G6 (was G7)      per-card praise and per-card hint-3 lines
  15 16 G7 G8         (were G10 G11) moved BEFORE the word hunts
  17 18 G9 G10        (were G8 G9) new sentences: पप्पू…रसगुल्ला खाया। / मुन्ना…गत्ते के डिब्बे में…
  19 20 MG1          the SME's word-pair tables -> the runner game (the round-3 quest was removed)
  21 CEL              «शाबाश! आज तो कमाल कर दिया!»
"""

AUD = {}    # audio id -> spoken text (Hindi). Every id here must exist as assets/Audio/<id>.ogg.


def vo(id_, text):
    AUD[id_] = text
    return id_


def name(word, id_):
    """the word's own clip (just the word)"""
    return vo(id_, word)


# ------------------------------------------------------------------ word clips (just the word)
N = {}
for w, i in [("पता", "pata"), ("पत्ता", "patta"), ("पका", "paka"), ("पक्का", "pakka"),
             ("बिल्ली", "billi"), ("मक्का", "makka"), ("अम्मा", "amma"), ("बच्चे", "bachche"),
             ("लड्डू", "laddoo"), ("कमल", "kamal"), ("चप्पल", "chappal"), ("ब्रश", "brush"),
             ("ट्रक", "truck"), ("पतंग", "patang"), ("गुब्बारा", "gubbara"), ("बिली", "bili"),
             ("बल्ली", "balli"), ("चम्मच", "chammach"), ("गुल्लक", "gullak"),
             ("बत्तख", "battakh"), ("उल्लू", "ullu"), ("भुट्टा", "bhutta"), ("बत्ती", "batti"),
             ("लट्टू", "lattu"), ("पिल्ला", "pilla"), ("मिट्टी", "mitti"), ("शक्कर", "shakkar"),
             ("रस्सी", "rassi"), ("गुड्डा", "gudda"), ("बल्ला", "balla"), ("पप्पू", "pappu"),
             ("रसगुल्ला", "rasgulla"), ("मुन्ना", "munna"), ("गत्ते", "gatte"), ("डिब्बे", "dibbe"),
             ("डिब्बा", "dibba"), ("कुत्ता", "kutta"), ("सिक्का", "sikka"), ("डंडा", "danda"),
             ("छत्ता", "chhatta"), ("पंखा", "pankha")]:
    N[w] = name(w, "vo_name_" + i)

# ------------------------------------------------------------------ top level
CARD = {
    "version": "0.2",
    "skill_code": "HI03H11_L01_S03",
    "lo_code": "HI03H11_L01",
    "grade": "03",
    "attribute": "H11",
    "skill_type": "CORE",
    "medium": "hi",
    "title": {"hi": "एक साथ जुड़े व्यंजन",   # [s03-cover-title] user 2026-12-15; [s03-cover-title-v2] 2026-12-16 the client's new words
              "en": "Double consonants (द्वित्व व्यंजन)"},
    "subtitle_hi": "",
    "theme": "toybox",
    "look": "moti",
    "skill_description_hi": "द्वित्व व्यंजन (एक ही व्यंजन का दोहराव) वाले शब्द पढ़ता और पहचानता है।",
    "landing_audio": vo("vo_landing",
                        "नमस्ते दोस्त! मैं हूँ स्विफ्टी। आज हम शब्दों में एक साथ आने वाले व्यंजन पढ़ेंगे और पहचानेंगे।"),
    # SME (deck slide 3): «चित्र के साथ दिखाने हैं» — each pearl carries its picture
    "landing_hero": {"kind": "moti", "cells": [
        {"word": "पत्ता", "img": "obj_patta"}, {"word": "बिल्ली", "img": "obj_billi"},
        {"word": "गुब्बारा", "img": "obj_gubbara"}, {"word": "चम्मच", "img": "obj_chammach"}]},
    "phase_transition_audio": {"tutorial": "vo_pt_tutorial", "guided": "vo_pt_guided", "practice": "vo_pt_practice"},
    "phase_transition_title": {"tutorial": "चलिए, शुरू करें!", "guided": "चलिए, साथ में करें!",
                               "practice": "अब आपकी बारी!", "independent": "अब आपकी बारी!"},
    "scaffold_rules": {"nudge_timeout_ms": {"guided": 6000, "practice": 8000}, "idle_hint_ms": 14000, "idle_vo_replay_ms": 14000,   # [s03-idle14] user 2026-12-15: every idle VO after 14 s of quiet
                       "max_attempts": 3, "hand_on_attempt": 3, "reveal_on_attempt": 3, "silent_after_reveal": True},
    "signals_expected": ["slide_entered", "slide_completed", "train_tap_first_try", "pick_conj_first_try",
                         "matra_sort_item", "matra_sort_first_try", "word_hunt_found", "word_hunt_complete",
                         "sentence_complete", "answer_wrong", "hint_shown",
                         "idle_cue", "phase_transition", "mini_game_done", "lesson_completed"],
}
AUD["vo_pt_tutorial"] = "चलिए, शुरू करें!"     # kept clips (the kit's gate lines)

S = []   # slides

# ------------------------------------------------------------------ T1 · एक बार या दो बार? (deck slide 5, moved first)
S.append({"id": "T1", "phase": "tutorial", "eis": "iconic", "type": "NAAM_MEET", "prompt_hi": "एक बार या दो बार?",
          "audio": {"prompt": vo("vo_t1_prompt", "आइए, सुनें कि एक ही व्यंजन दो बार आने से शब्द कैसे बदलता है।")},
          "data": {"cards": [   # [s03-hl-letter] user 2026-12-13: only the letter lights - त / त्त, क / क्क (not the matra)
              {"cat": "एक त", "hide_cat": True, "word": "पता", "img": "obj_pata", "intro": vo("vo_t1_i1", "पता। मुझे अपने घर का पता मालूम है।"), "emoji": "📍", "hl": "त",
               "audio": vo("vo_t1_c1", "इस शब्द को देखिए, पता। इसमें त एक बार है।")},
              {"cat": "दो त", "hide_cat": True, "word": "पत्ता", "img": "obj_patta", "intro": vo("vo_t1_i2", "पत्ता। पेड़ से एक पत्ता गिरा।"), "emoji": "🍃", "hl": "त्त",
               "audio": vo("vo_t1_c2", "जब पता शब्द में एक आधा त और एक पूरा त आता है, तो शब्द बनता है, पत्ता।")},
              {"cat": "एक क", "hide_cat": True, "word": "पका", "img": "obj_paka", "intro": vo("vo_t1_i3", "पका। मैंने पका हुआ आम खाया।"), "emoji": "🥭", "hl": "क",
               "audio": vo("vo_t1_c3", "अब इस शब्द को देखिए, पका। इसमें क एक बार है।")},
              {"cat": "दो क", "hide_cat": True, "word": "पक्का", "img": "obj_pakka", "intro": vo("vo_t1_i4", "पक्का। मेरा घर पक्का है।"), "emoji": "🧱", "hl": "क्क",
               "audio": vo("vo_t1_c4", "जब पका शब्द में एक आधा क और एक पूरा क आता है, तो शब्द बनता है, पक्का।")}],
              }})   # the deck's T1 VO has no rule line

# ------------------------------------------------------------------ T2 · द्वित्व व्यंजन (deck slide 6): two voiced cards
S.append({"id": "T2", "phase": "tutorial", "eis": "iconic", "type": "NAAM_MEET", "prompt_hi": "द्वित्व व्यंजन",
          "audio": {"prompt": vo("vo_t2_prompt", "आइए, देखें कि किसी शब्द में एक ही व्यंजन दो बार कैसे आता है।"),
                    # [s03-t2-tapagain] user recordings 2026-12-17 (batch 42: c2-c4 and the four word clips): after बिल्ली and मक्का, with the hand; the child taps each card to hear it again
                    "tapagain": vo("vo_t2_tapagain", "हर एक शब्द पर टैप कीजिए और फिर से सुनिए।")},
          "data": {"cards": [
              {"cat": "ल्ल", "hide_cat": True, "word": "बिल्ली", "name_audio": vo("vo_t2_w_billi", "बिल्ली"), "img": "obj_billi", "emoji": "🐈", "hl": "ल्ल",   # [s03-no-eq] user 2026-12-13: no «ल् + ल = ल्ल» chip
               "audio": vo("vo_t2_c1", "बिल्ली शब्द में एक बार आधा ल और एक बार पूरा ल आता है।")},   # [s03-t2-c1trim] user 2026-12-17: «फिर से सुनिए, बिल्ली» cut off the recording
              {"cat": "क्क", "hide_cat": True, "word": "मक्का", "name_audio": vo("vo_t2_w_makka", "मक्का"), "img": "obj_makka", "emoji": "🌽", "hl": "क्क",
               "audio": vo("vo_t2_c2", "मक्का शब्द में एक बार आधा क और एक बार पूरा क आता है।")},
              # [s03-t2-4] user 2026-12-14: after the corn, two more cards - डिब्बा and कुत्ता (4 in all; आगे only after the last)
              {"cat": "ब्ब", "hide_cat": True, "word": "डिब्बा", "name_audio": vo("vo_t2_w_dibba", "डिब्बा"), "img": "obj_dibba_t2", "emoji": "📦", "hl": "ब्ब",
               "audio": vo("vo_t2_c3", "डिब्बा शब्द में एक बार आधा ब और एक बार पूरा ब आता है।")},
              {"cat": "त्त", "hide_cat": True, "word": "कुत्ता", "name_audio": vo("vo_t2_w_kutta", "कुत्ता"), "img": "obj_kutta_t2", "emoji": "🐕", "hl": "त्त",
               "audio": vo("vo_t2_c4", "कुत्ता शब्द में एक बार आधा त और एक बार पूरा त आता है।")}],
              }})   # the deck's T2 VO has no rule line

# ------------------------------------------------------------------ T3 · word hunt demo (deck slide 7)
S.append({"id": "T3", "phase": "tutorial", "eis": "symbolic", "type": "WORD_HUNT",
          "prompt_hi": "वाक्य में एक जैसे जुड़े अक्षर देखिए।",
          "audio": {"prompt": vo("vo_t3_prompt", "आइए, इस वाक्य में एक जैसे जुड़े अक्षर वाले शब्द ढूँढें।"),
                    "line": vo("vo_t3_line", "अम्मा ने बच्चे को गुब्बारा दिया।"),   # [s03-t3-gubbara] user 2026-12-14
                    "summary": vo("vo_t3_summary",
                                  "इस वाक्य में तीन शब्द ऐसे हैं, जिनमें एक जैसे जुड़े अक्षर हैं: अम्मा, बच्चे और गुब्बारा।")},
          "data": {"tokens": [
              {"w": "अम्मा", "cat": "म्म", "t": True, "audio": N["अम्मा"]}, {"w": "ने"},
              {"w": "बच्चे", "cat": "च्च", "t": True, "audio": N["बच्चे"]}, {"w": "को"},
              {"w": "गुब्बारा", "cat": "ब्ब", "t": True, "audio": N["गुब्बारा"]}, {"w": "दिया।"}],
              "auto": True,
              "demo": [{"i": 0, "audio": vo("vo_t3_d1", "अम्मा, इसमें म दो बार है।")},
                       {"i": 2, "audio": vo("vo_t3_d2", "बच्चे, इसमें च दो बार है।")},
                       {"i": 4, "audio": vo("vo_t3_d3", "गुब्बारा, इसमें ब दो बार है।")}],
              "scene_img": "scn_amma_gubbara", "scene_emoji": "🎈"}})


# ------------------------------------------------------------------ G1 G2 · tap the word (deck slides 9, 10)
def tap_words(id_, words, target, letter):
    k = id_.lower()
    return {"id": id_, "phase": "guided", "eis": "symbolic", "type": "TRAIN_TAP",
            "prompt_hi": "एक जैसे जुड़े व्यंजन वाले शब्द पर टैप कीजिए।",
            "audio": {"prompt": vo("vo_g1_prompt", "जिस सीपी के शब्द में एक ही व्यंजन दो बार है, उस पर टैप कीजिए।"),
                      "hint1": vo("vo_g1_hint1", "देखिए, किस शब्द में एक ही व्यंजन दो बार दिख रहा है।"),
                      "hint3": vo("vo_%s_hint3" % k, "%s में %s दो बार है। यह सही शब्द है, इसपर टैप कीजिए।" % (target, letter)),
                      "correct": vo("vo_%s_correct" % k, "शाबाश! %s में %s दो बार है।" % (target, letter))},
            "data": {"target": target, "hint3_hand": True, "stagger": True,   # [s03-g12-hand] user 2026-12-23 «G1 और G2 में आंसर शो होने पर हैंड नज दिखा दो» (replaces [s03-g12-nohand] of the same day)
                     "coaches": [dict({"word": w, "correct": w == target, "audio": N[w]}, **TAP_PICS.get(w, {})) for w in words]}}


# [s03-g12-pics] user 2026-12-14: a picture above each word on G1 / G2. ट्रक: the user's truck picture
# ("Colorful Cartoon Dump Truck.png", cleaned and trimmed) - obj_truck; the earlier train art is kept as obj_train
TAP_PICS = {"कमल": {"img": "obj_kamal", "emoji": "🪷"}, "चप्पल": {"img": "obj_chappal", "emoji": "🩴"},
            "ब्रश": {"img": "obj_brush", "emoji": "🪥"}, "पंखा": {"img": "obj_pankha", "emoji": "🪭"}, "ट्रक": {"img": "obj_truck", "emoji": "🚚"},
            "पतंग": {"img": "obj_patang", "emoji": "🪁"}, "गुब्बारा": {"img": "obj_gubbara", "emoji": "🎈"}}


S.append(tap_words("G1", ["कमल", "चप्पल", "पंखा"], "चप्पल", "प"))   # [s03-g1-pankha] user 2026-12-17: पंखा (their picture + recording) for ब्रश
S.append(tap_words("G2", ["ट्रक", "पतंग", "गुब्बारा"], "गुब्बारा", "ब"))
S[-1]["audio"]["prompt"] = "vo_g1_prompt"; S[-1]["audio"]["hint1"] = "vo_g1_hint1"   # the same two lines

# ------------------------------------------------------------------ G3 · picture -> word (deck slide 11)
S.append({"id": "G3", "phase": "guided", "eis": "symbolic", "type": "TRAIN_TAP",
          "prompt_hi": "चित्र देखिए और सही शब्द पर टैप कीजिए।",
          "audio": {"prompt": vo("vo_g3_prompt", "दिए गए चित्र के लिए सही शब्द पर टैप कीजिए।"),
                    "hint1": vo("vo_g3_hint1", "चित्र ध्यान से देखिए और शब्दों को पढ़िए।"),
                    "hint3": vo("vo_g3_hint3", "बिल्ली शब्द में दो बार ल आता है। यह सही शब्द है, इसपर टैप कीजिए।"),
                    "correct": vo("vo_g3_correct", "शाबाश! बिल्ली शब्द में दो बार ल है।")},
          "data": {"target": "बिल्ली", "hint3_hand": True, "stagger": True,
                   "stim_img": "obj_billi", "stim_emoji": "🐈",
                   "coaches": [{"word": w, "correct": w == "बिल्ली", "audio": N[w]} for w in ["बिल्ली", "बिली", "बल्ली"]]}})

# ------------------------------------------------------------------ G4 G5 · complete the word (deck slides 12, 13)
CONJ = {"म्म": vo("vo_conj_mm", "म्म"), "ल्ल": vo("vo_conj_ll", "ल्ल"), "क्क": vo("vo_conj_kk", "क्क")}


def pick(id_, word, pre, post, conj, img, emoji, half, opts):
    k = id_.lower()
    return {"id": id_, "phase": "guided", "eis": "enactive", "type": "PICK_CONJ",
            "prompt_hi": "चित्र देखकर शब्द पूरा कीजिए।",
            "audio": {"prompt": vo("vo_g4_prompt", "चित्र देखिए और सही व्यंजन चुनकर शब्द पूरा कीजिए।"),
                      "hint1": vo("vo_g4_hint1", "चित्र का नाम बोलकर देखिए और सही व्यंजन चुनिए।"),
                      "hint3": vo("vo_g4_hint3", "यह सही उत्तर है, इसपर टैप कीजिए।"),
                      "correct": vo("vo_%s_correct" % k,
                                    "शाबाश! आधा %s और पूरा %s लगाने से शब्द बना %s।" % (half, half, word))},
            "data": {"word": word, "pre": pre, "post": post, "conj": conj, "img": img, "emoji": emoji,
                     "word_audio": N[word], "hint3_hand": True,
                     "options": [{"t": o, "audio": CONJ[o]} for o in opts]}}


S.append(pick("G4", "चम्मच", "च", "च", "म्म", "obj_chammach", "🥄", "म", ["म्म", "ल्ल", "क्क"]))
S.append(pick("G5", "गुल्लक", "गु", "क", "ल्ल", "obj_gullak_g5", "🏺", "ल", ["क्क", "म्म", "ल्ल"]))   # [s03-g5-pic] user 2026-12-14: the terracotta gullak
S[-1]["audio"].update({"prompt": "vo_g4_prompt", "hint1": "vo_g4_hint1", "hint3": "vo_g4_hint3"})

# ------------------------------------------------------------------ G6 · sort त्त / ल्ल / ट्ट (deck slide 14)
# [s03-g6-chhatta] user 2026-12-16: बत्तख -> छत्ता (the user's beehive picture, obj_chhatta)
SORT = [("छत्ता", "tta", "obj_chhatta", "🐝", "त"), ("उल्लू", "lla", "obj_ullu", "🦉", "ल"),
        ("बत्ती", "tta", "obj_batti", "💡", "त"), ("पिल्ला", "lla", "obj_pilla", "🐶", "ल")]
# [s03-g6-two] user 2026-12-14: the ट्ट box and its words (भुट्टा, लट्टू) are removed - two boxes, four words
ROM = {"छत्ता": "chhatta", "बत्तख": "battakh", "उल्लू": "ullu", "भुट्टा": "bhutta", "बत्ती": "batti", "लट्टू": "lattu", "पिल्ला": "pilla"}
S.append({"id": "G6", "phase": "guided", "eis": "enactive", "type": "TRAIN_SORT", "prompt_hi": "हर शब्द को सही डिब्बे में डालिए।",   # [s03-g6-text] user 2026-12-15 (was «सीपी»)
          "audio": {"prompt": vo("vo_g6_prompt", "जिन शब्दों में त दो बार है, उन्हें इस डिब्बे में डालिए। जिन शब्दों में ल दो बार है, उन्हें इस डिब्बे में डालिए।"),   # [s03-g6-vo2] user recording 2026-12-17
                    "hint1": vo("vo_g6_hint1", "फिर से पढ़िए। हर शब्द को सही सीपी में डालिए।"),
                    "hint2": vo("vo_g6_hint2", "ध्यान से देखिए, कौन-सा व्यंजन दो बार आया है?")},
          "data": {"kind": "word", "shuffle": False, "hint3_hand": True,
                   "bins": [{"key": "tta", "label": "त्त"}, {"key": "lla", "label": "ल्ल"}],
                   "cards": [{"bin": b, "word": w, "img": im, "emoji": em, "audio": N[w],
                              "reveal": vo("vo_rev_g6_" + ROM[w], "%s में %s दो बार आया है। इसे %s वाली सीपी में डालिए।" % (w, l, l)),
                              "correct": vo("vo_ok_g6_" + ROM[w], "शाबाश! %s शब्द में एक आधा %s और एक पूरा %s है।" % (w, l, l))}
                             for (w, b, im, em, l) in SORT]}})


# ------------------------------------------------------------------ G7 G8 · complete the sentence (deck slides 15, 16)
def sent(id_, pre, post, answer, scene, scene_emoji, opts, hint3, hint2_words, hint2_text=None):
    k = id_.lower()
    a = {"prompt": vo("vo_g7_prompt", "चित्र देखकर सही शब्द चुनकर वाक्य पूरा कीजिए। शब्द को खाली जगह में डालिए।"),
         "hint1": vo("vo_g7_hint1", "फिर से देखिए। चित्र देखकर सही शब्द चुनकर वाक्य पूरा कीजिए।"),
         "hint3": vo("vo_%s_hint3" % k, hint3),
         "correct": vo("vo_%s_correct" % k, "शाबाश! %s%s%s" % (pre, answer, post))}
    if hint2_text:
        a["hint2"] = vo("vo_%s_hint2" % k, hint2_text)
    d = {"sentence_pre": pre, "sentence_post": post, "answer": answer, "hint3_hand": True,   # [s03-g78-hand] user 2026-12-16: the revealed answer gets the tapping hand
         "scene_img": scene, "scene_emoji": scene_emoji,
         "options": [{"word": w, "img": im, "emoji": em, "audio": N[w]} for (w, im, em, r) in opts]}
    # [s03-g78-hint2-words] user 2026-12-16: a wrong answer never reads the whole sentence (G7 and G8) - Hint 2 reads
    # the three option words only, so the per-option sentence clips (vo_sent_*) are needed only without hint2_words
    if not hint2_words:
        for o, (w, im, em, r) in zip(d["options"], opts):
            o["sent"] = vo("vo_sent_%s_%s" % (k, r), "%s%s%s" % (pre, w, post))
    if hint2_words:
        d["hint2_words"] = True
    d["tap_to_fill"] = True   # [s03-g78-tap] user 2026-12-15: a TAP on the right card fills the blank; [s03-g78-taponly] no drag
    return {"id": id_, "phase": "guided", "eis": "symbolic", "type": "SENTENCE_COMPLETE",
            "prompt_hi": "सही शब्द चुनकर वाक्य पूरा कीजिए।", "audio": a, "data": d}


# G7: «Hint 2: मिट्टी, शक्कर, रस्सी» — the three words, nothing after
S.append(sent("G7", "मैंने दूध में ", " डाली।", "शक्कर", "scn_doodh_shakkar_v2", "🥛",   # [s03-g7] user 2026-12-15: new picture, पत्ता for मिट्टी
              [("पत्ता", "obj_patta", "🍃", "patta"), ("शक्कर", "obj_shakkar", "🍬", "shakkar"), ("रस्सी", "obj_rassi", "🪢", "rassi")],
              "चित्र में दूध में शक्कर डाली जा रही है। शक्कर शब्द पर टैप कीजिए।", True,
              "सोचिए, इनमें से किसे दूध में मिलाया जा सकता है।"))   # [s03-g7-hint2vo] user recording 2026-12-17: after the three words
# G8: «Hint 2: the sentence with each option previewed, then: गुड्डा · लड्डू · बल्ला»
S.append(sent("G8", "राजू के हाथ में ", " है।", "बल्ला", "scn_raju_balla", "🏏",
              [("बल्ला", "obj_balla", "🏏", "balla"), ("डिब्बा", "obj_dibba_t2", "📦", "dibba"), ("डंडा", "obj_danda", "🥢", "danda")],   # [s03-g8-opts] user 2026-12-15
              "चित्र में राजू के हाथ में बल्ला है। बल्ला शब्द पर टैप कीजिए।", True,
              "देखिए, राजू के हाथ में क्या है।"))   # [s03-g8-hint2vo] user recording 2026-12-17: after the three words   # [s03-g78-hint2-words] like G7
S[-1]["audio"].update({"prompt": "vo_g7_prompt", "hint1": "vo_g7_hint1"})
# [s03-g78-demo] the hand-tap demo (data.demo "auto" / "on_wrong") is OFF: user 2026-12-15 «remove the hand nudge animation
# hint, no need». The code stays in ref_layer.js / build.py and does nothing without the flag.

# ------------------------------------------------------------------ G9 · word hunt (deck slide 17)
S.append({"id": "G9", "phase": "guided", "eis": "enactive", "type": "WORD_HUNT",
          "prompt_hi": "एक जैसे जुड़े व्यंजन वाले शब्दों पर टैप कीजिए।",   # [s03-g910-newvo] user 2026-12-22: new instruction + recording (G9 and G10)
          "audio": {"prompt": vo("vo_g9_prompt", "एक जैसे जुड़े व्यंजन वाले शब्दों पर टैप कीजिए।"),
                    # [s03-g910-idle] user 2026-12-16: the idle reminder says only this line, not the sentence again
                    "idle": vo("vo_g9_prompt", "एक जैसे जुड़े व्यंजन वाले शब्दों पर टैप कीजिए।"),   # [s03-g910-idle2] user 2026-12-16: the idle repeat is the opening prompt
                    "line": vo("vo_g9_line", "पप्पू ने प्यार से रसगुल्ला खाया।"),
                    "hint1": vo("vo_g9_hint1", "फिर से पढ़िए। देखिए कौन-से शब्द में एक ही व्यंजन दो बार आया है।"),
                    "correct": vo("vo_g9_correct", "शाबाश! आपने दोनों शब्द ढूँढ लिए।")},
          "data": {"tokens": [
              {"w": "पप्पू", "cat": "प्प", "t": True, "audio": N["पप्पू"],
               "reveal": vo("vo_rev_g9_pappu", "पप्पू में प दो बार आया है। पप्पू शब्द पर टैप कीजिए।")},
              {"w": "ने"}, {"w": "प्यार"}, {"w": "से"},
              {"w": "रसगुल्ला", "cat": "ल्ल", "t": True, "audio": N["रसगुल्ला"],
               "reveal": vo("vo_rev_g9_rasgulla", "रसगुल्ला में ल दो बार आया है। रसगुल्ला शब्द पर टैप कीजिए।")},
              {"w": "खाया।"}],
              "hint2_hl": False,   # [s03-g9-wrongwiggle] user 2026-12-16: a wrong tap only wiggles (was True)    # SME: «Hint 2 — पप्पू, रसगुल्ला शब्द को highlight करेंगे»
              "hint3_hand": True, "scene_img": "scn_pappu_mithai", "scene_emoji": "🍬"}})

# ------------------------------------------------------------------ G10 · story hunt (deck slide 18)
S.append({"id": "G10", "phase": "guided", "eis": "enactive", "type": "WORD_HUNT",
          "prompt_hi": "एक जैसे जुड़े व्यंजन वाले शब्दों पर टैप कीजिए।",   # [s03-g910-newvo] user 2026-12-22: new instruction + recording (G9 and G10)
          "audio": {"prompt": vo("vo_g10_prompt", "एक जैसे जुड़े व्यंजन वाले शब्दों पर टैप कीजिए।"),
                    # [s03-g910-idle] user 2026-12-16: the idle reminder says only this line, not the sentence again
                    "idle": vo("vo_g10_prompt", "एक जैसे जुड़े व्यंजन वाले शब्दों पर टैप कीजिए।"),   # [s03-g910-idle2] user 2026-12-16: the idle repeat is the opening prompt
                    "line": vo("vo_g10_line", "मुन्ना के पास एक प्यारी बिल्ली है। वह गत्ते के डिब्बे में खेलती है।"),
                    "hint1": vo("vo_g10_hint1", "फिर से पढ़िए। द्वित्व व्यंजन वाले शब्द ढूँढिए।"),
                    "hint2": vo("vo_g10_hint2", "द्वित्व व्यंजन में एक ही व्यंजन एक साथ दो बार आता है।"),
                    "correct": vo("vo_g10_correct", "शाबाश! आपने कहानी के सारे द्वित्व व्यंजन वाले शब्द ढूँढ लिए।")},
          "data": {"tokens": [
              {"w": "मुन्ना", "cat": "न्न", "t": True, "audio": N["मुन्ना"],
               "reveal": vo("vo_rev_g10_munna", "मुन्ना में न दो बार आया है। मुन्ना शब्द पर टैप कीजिए।")},
              {"w": "के"}, {"w": "पास"}, {"w": "एक"}, {"w": "प्यारी"},
              {"w": "बिल्ली", "cat": "ल्ल", "t": True, "audio": N["बिल्ली"],
               "reveal": vo("vo_rev_g10_billi", "बिल्ली में ल दो बार आया है। बिल्ली शब्द पर टैप कीजिए।")},
              {"w": "है।"}, {"br": True}, {"w": "वह"},
              {"w": "गत्ते", "cat": "त्त", "t": True, "audio": N["गत्ते"],
               "reveal": vo("vo_rev_g10_gatte", "गत्ते में त दो बार आया है। गत्ते शब्द पर टैप कीजिए।")},
              {"w": "के"},
              {"w": "डिब्बे", "cat": "ब्ब", "t": True, "audio": N["डिब्बे"],
               "reveal": vo("vo_rev_g10_dibbe", "डिब्बे में ब दो बार आया है। डिब्बे शब्द पर टैप कीजिए।")},
              {"w": "में"}, {"w": "खेलती"}, {"w": "है।"}],
              "hint3_hand": True, "scene_img": "scn_munna_dibba", "scene_emoji": "🐈"}})

# (round-3 quest R0-R5, screens 14-23, removed 2026-12-11 at the user's request)

# ------------------------------------------------------------------ MG1 · the runner game (deck slides 19, 20)
# The HI02H11_L02_S02 hand-off's slide-19 game, «मात्रा रनर», re-pointed at द्वित्व: two levels, the SME's two
# word-pair tables (see runner_content.py). The whole screen is the game; it ends itself and moves on.
import runner_content  # noqa: E402
S.append({"id": "MG1", "phase": "independent", "eis": "enactive", "type": "MINI_GAME",
          "prompt_hi": runner_content.MG_PROMPT,
          "audio": {"prompt": vo("vo_mg_prompt", runner_content.MG_PROMPT)},
          "data": {"title": "द्वित्व रनर"}})

# ------------------------------------------------------------------ CEL (deck slide 21): no text on the page
S.append({"id": "CEL", "phase": "independent", "eis": "iconic", "type": "CELEBRATION", "prompt_hi": "",
          "audio": {"prompt": vo("vo_cel_prompt", "शाबाश! आज तो कमाल कर दिया!")}, "data": {}})

CARD["slides"] = S
CARD["phase_distribution"] = {p: sum(1 for s in S if s["phase"] == p) for p in ("tutorial", "guided", "independent")}

# pictures used anywhere (the emoji is the fallback if a picture fails to load)
EMOJI = {"obj_billi": "🐈", "obj_dibba": "📦", "obj_makka": "🌽", "obj_pata": "📍", "obj_patta": "🍃", "obj_paka": "🥭",
         "obj_pakka": "🧱", "obj_chammach": "🥄", "obj_gullak": "🐷", "obj_gullak_g5": "🏺", "obj_rassi": "🪢", "obj_mitti": "🪴",
         "obj_battakh": "🦆", "obj_chhatta": "🐝", "obj_ullu": "🦉", "obj_bhutta": "🌽", "obj_batti": "💡", "obj_lattu": "🪀", "obj_pilla": "🐶",
         "obj_shakkar": "🍬", "obj_gudda": "🧸", "obj_laddoo": "🟠", "obj_balla": "🏏", "obj_danda": "🥢", "scn_amma_laddoo": "🟠", "scn_amma_gubbara": "🎈", "scn_doodh_shakkar_v2": "🥛",
         "scn_pappu_mithai": "🍬", "scn_munna_dibba": "🐈", "scn_doodh_shakkar": "🥛", "scn_raju_balla": "🏏"}
CARD["_emoji_fallback"] = EMOJI
