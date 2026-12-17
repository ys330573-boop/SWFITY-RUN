# -*- coding: utf-8 -*-
"""The runner game (MG1) for HI03H11_L01_S03 — the HI02H11_L02_S02 hand-off's «मात्रा रनर» (its slide 19),
re-pointed at द्वित्व व्यंजन.

Two levels, exactly the SME's two word-pair tables (review deck slides 19 and 20). In each pair the first word
has a द्वित्व व्यंजन (the right portal) and the second is its look-alike without one (the wrong portal).
"""

LEVEL_PAIRS = [
    # deck slide 19
    [("बच्चा", "bachcha", "बकरी", "bakri"), ("छत्ता", "chhatta", "अंडा", "anda"),
     ("बिल्ली", "billi", "बिजली", "bijli"), ("डिब्बा", "dibba", "डिबिया", "dibiya"),
     ("गुल्लक", "gullak", "गेंद", "gend"), ("चम्मच", "chammach", "चमक", "chamak"),
     ("शक्कर", "shakkar", "शहर", "shahar")],
    # deck slide 20
    [("मक्का", "makka", "मटर", "matar"), ("सिक्का", "sikka", "छतरी", "chhatri"),
     ("लड्डू", "laddoo", "जलेबी", "jalebi"), ("गुब्बारा", "gubbara", "गुड़िया", "gudiya"),
     ("पत्ता", "patta", "पतंग", "patang"), ("कुत्ता", "kutta", "कुरता", "kurta")],
]

# Level 2, 2nd hint: each word's picture is assets/Images/obj_<id>.png; until that file exists the emoji is shown
PIC_EMOJI = {"makka": "🌽", "matar": "🫛", "sikka": "🪙", "chhatri": "☂️", "laddoo": "🟠", "jalebi": "🥨",
             "gubbara": "🎈", "gudiya": "🪆", "patta": "🍃", "patang": "🪁", "kutta": "🐕", "kurta": "👕"}

# the goal board (MG1) and the goal line spoken with it: [highlighted part, the rest]
GOAL_BOARD = ["एक जैसे जुड़े व्यंजन", " वाले शब्द पकड़िए।"]   # [s03-mg-vyanjan] user 2026-12-16: the board says व्यंजन, not अक्षर
GOAL_BOARD_L2 = ["एक साथ जुड़े व्यंजन", " वाले चित्र पकड़िए।"]   # [s03-mg-l2board] user 2026-12-17: level 2 (the picture cards) board
GOAL = "एक जैसे जुड़े अक्षर वाले शब्द पकड़िए।"   # the spoken goal line, as recorded (its clip is unchanged)
# the game's own lines (same ids as the hand-off, so its code is untouched); the आप register throughout
LINES = {
    "goal_u": GOAL,            # level 1
    "goal_uu": GOAL,           # level 2 — the same goal: both tables ask for the द्वित्व word
    "level_next": "वाह! अब इस लेवल को पार कीजिए।",
    "right": "शाबाश!",
    "wrong": "फिर से देखिए।",
    "correct_is": "सही शब्द है",
    "level_up": "बहुत बढ़िया!",
    "retry": "कोई बात नहीं, फिर से कोशिश कीजिए।",
    "win": "शाबाश! आपने सारे शब्द पकड़ लिए!",
    "tut_lane": "उँगली दाएँ या बाएँ सरकाइए, और रास्ता बदलिए।",
    "tut_jump": "उँगली ऊपर सरकाइए, और कूदिए!",
    "tut_slide": "उँगली नीचे सरकाइए, और नीचे से फिसलिए!",
    "tut_go": "बहुत बढ़िया! अब खेल शुरू करते हैं।",
    "hit": "अरे! ध्यान से।",
}

MG_PROMPT = "अब एक खेल! द्वित्व व्यंजन वाले शब्द पकड़िए।"


def clips():
    """id -> text for every runner voice clip"""
    out = dict(LINES)
    for lv in LEVEL_PAIRS:
        for (w, i, x, j) in lv:
            out[i] = w
            out[j] = x
    return out


def is_dvitva(w):
    """a consonant, the virama, the same consonant"""
    for k in range(len(w) - 2):
        if w[k + 1] == "्" and w[k] == w[k + 2]:
            return True
    return False


for lv in LEVEL_PAIRS:
    for (w, i, x, j) in lv:
        assert is_dvitva(w) and not is_dvitva(x), (w, x)

for (w, i, x, j) in LEVEL_PAIRS[1]:
    assert i in PIC_EMOJI and j in PIC_EMOJI, (i, j)
