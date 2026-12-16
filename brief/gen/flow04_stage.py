"""The stage of lesson flow-04: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/flow-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your sushi bar on a full evening, with a belt between the cook and the guests.
  The people      Naomi, who makes the plates, and Warren, a guest with a telephone. You own the bar.
  The stake       Warren paid for 200 plates, his telephone rings, and Naomi stands still next to him.
  The search      what does Naomi wait for? For a hand of Warren, and then for a free place on the belt.
  The first fix   a bin for the oldest plate, so that Naomi never waits. Warren gets 11 plates, and he paid for 200.
  The turn        one question before each rule: what does one lost plate cost? Paid plates wait, and free plates to taste can go.
  The return      the telephone rings again. Naomi works, and each paid plate comes. Which value can you lose in your code?

What each object is in code: Naomi is the producer, the belt is the channel of `buffer`, its sign is the number of places, Warren is the
collector, the bin is an overflow policy that loses a value, and the cloth is the cleanup of a cancelled block.
Each number in the text below is a number of the lesson text.

How code is said: `buffer(10)` is "a buffer of ten", `conflate` is "conflate", `DROP_OLDEST` is "drop oldest", `SUSPEND` is "suspend",
`collectLatest` is "collect latest", `cancellable()` is "cancellable".

Naomi, the belt and Warren stand on one line. The bin is at the lower left, and the rule of the belt is at the upper right.
"""

# "req" is a plate on its way, "kill" is a plate that is lost or not wanted, "ping" is a wait or a word

WARREN = {"shirt": "#bfe3b4", "skin": "light", "hair": "#8d8d93", "glasses": True, "look": -1}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric sushi bar. A cook stands at her board, a belt with plates runs in the middle, and a guest sits at the end of the belt. "
           "A bin and a board with the rule stand at the sides.",
    "legend": [["a plate", "req"], ["a wait", "ping"], ["a lost plate", "kill"]],
    "view": {"wide": [-350, -206, 700, 440], "phone": [-170, -220, 340, 464]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 214], "phone": [0, 228]},
    },
    "things": {
        "naomi": {"kind": "Cook", "at": [-13, 0], "phone": [-8, 0], "name": "Naomi", "opts": {"station": "board", "shirt": "orange", "skin": "mid", "hair": "#2a211b", "face": "right"}},
        "belt": {"kind": "SushiBelt", "at": [0, 0], "phone": [0, 0], "name": "Belt", "opts": {"sign": "10"}},
        "warren": {"kind": "BarGuest", "at": [13, 0], "phone": [0, -9], "name": "Warren", "opts": WARREN},
        "bin": {"kind": "Bin", "at": [0, -13], "phone": [9, 0], "name": "Bin"},
        "rule": {"kind": "WallBoard", "at": [0, 13], "phone": [0, 9], "name": "Rule: belt is full", "tag": "over", "opts": {"rows": ["cook", "waits"]}},
    },
    "links": {
        "nb": ["naomi", "belt"],
        "bw": ["belt", "warren"],
        "nw": ["naomi", "warren"],
        "bb": ["belt", "bin"],
    },
    "steps": [
        {   # chapter 1, part 1: buffer(n)
            "part": 0,
            "title": "Naomi goes 11 plates ahead, and then the belt is full",
            "chips": ["`buffer(10)`", "n in the channel, 1 outside", "A producer that stands still"],
            "show": ["naomi", "warren", "bin", "rule"],
            "set": {"warren": {"plate": True}, "rule": {"rows": ["", ""]}},
            "beats": [
                {"say": "It is a full evening in your sushi bar. Warren paid for 200 plates, and now his telephone rings.",
                 "voice": "It is a full evening in your sushi bar. Warren paid for two hundred plates, and now his telephone rings.",
                 "mark": ["warren"], "set": {"warren": {"phone": True}}},
                {"say": "He talks, and he holds plate 1. Naomi stands next to him, and cannot make the next one.",
                 "voice": "He talks, and he holds plate one. Naomi stands next to him, and cannot make the next one.",
                 "mark": ["naomi"], "move": [["nw", "ping", 2600, "back"]]},
                {"say": "So you buy a belt. She puts each plate on it, and goes back to her board.",
                 "mark": ["belt"], "add": ["belt"], "links": {"nw": "hide"}, "set": {"belt": {"plates": 4}, "naomi": {"state": "work"}}, "move": [["nb", "req", 1400], ["nb", "req", 2600]]},
                {"say": "In the code, the belt is `buffer(10)`: a second coroutine, and a channel with ten places. She goes 11 plates ahead.",
                 "voice": "In the code, the belt is a buffer: a second coroutine, and a channel with ten places. She goes eleven plates ahead.",
                 "mark": ["belt"], "set": {"belt": {"plates": 10}},
                 "notes": [["left", "no buffer: 0 ahead", "danger"], ["right", "buffer(10): 11 ahead", "mint"]]},
                {"say": "Ten are on the belt, and one is in his hand. And then?", "mark": ["belt"]},
            ],
        },
        {   # chapter 2, part 2: the overflow policies. The first fix that fails
            "part": 1,
            "title": "The bin keeps Naomi fast, and Warren loses 189 plates",
            "chips": ["`BufferOverflow`", "Wait, or lose a value", "Values that a person paid for"],
            "callout": ["next", "Rule", "Select the policy by the cost of one lost value."],
            "show": ["naomi", "belt", "warren", "bin", "rule"],
            "links": {"nw": "hide"},
            "set": {"belt": {"plates": 10}, "warren": {"plate": True, "phone": True}},
            "beats": [
                {"say": "Then the belt is full, and Naomi stands still again. You do not want that, so you write a new rule.",
                 "mark": ["naomi"], "move": [["nb", "ping", 1600]]},
                {"say": "When the belt is full, the oldest plate goes into the bin. Now she never waits.",
                 "mark": ["bin"], "set": {"rule": {"rows": ["oldest", "in bin"]}, "naomi": {"state": "work"}, "bin": {"ticket": "X"}}, "move": [["nb", "req", 500], ["bb", "kill", 1900], ["nb", "req", 3000], ["bb", "kill", 4200]]},
                {"say": "Warren puts the telephone away, and he counts. He paid for 200 plates, and he gets 11.",
                 "voice": "Warren puts the telephone away, and he counts. He paid for two hundred plates, and he gets eleven.",
                 "mark": ["warren"], "set": {"warren": {"phone": False, "sad": True}},
                 "notes": [["left", "DROP_OLDEST: 189 of 200 are lost", "danger"]]},
                {"say": "In the code, the rule is the overflow policy. A paid plate needs `SUSPEND`: the cook waits, and nothing is lost.",
                 "voice": "In the code, the rule is the overflow policy. A paid plate needs suspend: the cook waits, and nothing is lost.",
                 "mark": ["rule"], "set": {"rule": {"rows": ["cook", "waits"]}, "bin": {"ticket": ""}, "warren": {"sad": False}}, "notes": [["right", "SUSPEND: all 200 come", "mint"]]},
                {"say": "But is a lost plate always bad?", "mark": ["bin"]},
            ],
        },
        {   # chapter 3, part 3: conflate
            "part": 2,
            "title": "For a free taste, only the newest plate counts",
            "chips": ["`conflate()`", "One place, the newest value", "A policy with no number"],
            "show": ["naomi", "belt", "warren", "bin", "rule"],
            "links": {"nw": "hide"},
            "set": {"belt": {"plates": 1, "places": 1, "sign": "1", "name": "Taste belt"}, "rule": {"rows": ["oldest", "in bin"]}},
            "beats": [
                {"say": "It is not. Naomi also makes free plates to taste, and nobody wants an old one.",
                 "mark": ["naomi"]},
                {"say": "For these, you buy a belt with one place. A new plate replaces the plate that waits there.",
                 "mark": ["belt"], "move": [["nb", "req", 1200], ["bb", "kill", 2600]]},
                {"say": "In the code, this is `conflate`. Warren is on the telephone, so he tastes only the first plate and the last one.",
                 "voice": "In the code, this is conflate. Warren is on the telephone, so he tastes only the first plate and the last one.",
                 "mark": ["warren"], "set": {"warren": {"plate": True}}, "move": [["bw", "req", 5200]], "notes": [["left", "of 200 values: 1 and 200", "mint"]]},
                {"say": "Your order form has a trap. A rule that loses plates, with no number, also gives one place.",
                 "mark": ["rule"], "notes": [["right", "DROP_OLDEST with no size: 1 place", "danger"]]},
                {"say": "So always write the number of places. Do two belts give you more?", "mark": ["belt"]},
            ],
        },
        {   # chapter 4, part 4: fusion
            "part": 3,
            "title": "You order two belts, and the builder brings one",
            "chips": ["`buffer(10).buffer(20)`", "Two sizes become one size", "A last rule for the full belt"],
            "show": ["naomi", "belt", "warren", "bin", "rule"],
            "links": {"nw": "hide"},
            "set": {"belt": {"plates": 8}},
            "beats": [
                {"say": "For the next party, you order a belt with 10 places, and directly after it a belt with 20.",
                 "voice": "For the next party, you order a belt with ten places, and directly after it a belt with twenty.",
                 "mark": ["belt"]},
                {"say": "The builder brings one belt with 30. In the code, this is fusion: buffers in sequence use one channel.",
                 "voice": "The builder brings one belt with thirty. In the code, this is fusion: buffers in sequence use one channel.",
                 "mark": ["belt"], "set": {"belt": {"sign": "30", "plates": 10}}, "notes": [["left", "10 + 20: one channel with 30", "mint"]]},
                {"say": "Then a helper writes the rule for the free plates at the end. Now it counts for the full belt.",
                 "mark": ["rule"], "set": {"rule": {"rows": ["oldest", "in bin"]}, "belt": {"sign": "1", "plates": 1, "places": 1}}},
                {"say": "Warren gets two of his paid plates, and the bin gets all the others.",
                 "mark": ["bin"], "set": {"bin": {"ticket": "X"}}, "move": [["bb", "kill", 1500], ["bb", "kill", 2900]],
                 "notes": [["right", "buffer(10).conflate(): 2 of 200", "danger"]]},
                {"say": "So write the size and the rule in one call. And then Warren gets impatient.",
                 "mark": ["warren"], "set": {"rule": {"rows": ["cook", "waits"]}, "belt": {"sign": "30", "places": 10, "plates": 8}, "bin": {"ticket": ""}}},
            ],
        },
        {   # chapter 5, part 5: collectLatest
            "part": 4,
            "title": "Warren leaves his plate, and Naomi waits for his cloth",
            "chips": ["`collectLatest { }`", "Cancel, clean up, then start", "A long cleanup, a late value"],
            "show": ["naomi", "warren", "bin", "rule"],
            "set": {"warren": {"half": True}, "rule": {"rows": ["newest", "first"], "name": "Warren's wish"}},
            "beats": [
                {"say": "He sits next to Naomi now, with no belt. When a new plate comes, he leaves the old one half eaten.",
                 "mark": ["warren"], "move": [["nw", "req", 2900]]},
                {"say": "But first he must wipe his place, and Naomi holds the new plate until it is clean.",
                 "mark": ["naomi"], "set": {"warren": {"half": False, "wipe": True}}, "move": [["nw", "ping", 2400, "back"]]},
                {"say": "In the code, this is `collectLatest`. A new value cancels the old block, and then it waits for the cleanup.",
                 "voice": "In the code, this is collect latest. A new value cancels the old block, and then it waits for the cleanup.",
                 "mark": ["warren"], "notes": [["left", "the wipe: 50 ms", "plain"]]},
                {"say": "So the third plate comes late. A long cleanup makes each plate late.",
                 "mark": ["naomi"], "notes": [["right", "emit 3 at 350 ms, and not at 300", "danger"]], "set": {"warren": {"wipe": False, "half": True}}},
                {"say": "Use this only for food that he can leave. Then Warren lifts his hand: stop.", "mark": ["warren"]},
            ],
        },
        {   # chapter 6, part 6: a cancel behind a buffer, and the return
            "part": 5,
            "title": "After the stop of Warren, nine more plates come from the belt",
            "chips": ["`buffer().cancellable()`", "The channel gives its values", "Work after a cancel"],
            "show": ["naomi", "belt", "warren", "bin", "rule"],
            "links": {"nw": "hide"},
            "set": {"belt": {"plates": 9}, "warren": {"plate": True}},
            "beats": [
                {"say": "At the belt, he does the same at plate 3. Naomi stops, but the belt brings him 9 more plates.",
                 "voice": "At the belt, he does the same at plate three. Naomi stops, but the belt brings him nine more plates.",
                 "mark": ["belt"], "set": {"belt": {"plates": 5}}, "move": [["bw", "kill", 3600], ["bw", "kill", 4900]],
                 "notes": [["left", "buffer(10): 9 values after the cancel", "danger"]]},
                {"say": "In the code, a cancel is a mark on the job. The loop at the belt does not look at it, and Warren makes no pause.",
                 "mark": ["warren"]},
                {"say": "With `cancellable()`, somebody looks before each plate. Then no plate comes after the stop.",
                 "voice": "With cancellable, somebody looks before each plate. Then no plate comes after the stop.",
                 "mark": ["belt"], "notes": [["right", "with cancellable(): 0 after the cancel", "mint"]]},
                {"say": "The next evening, his telephone rings again. Naomi works, the belt holds, and each paid plate comes.",
                 "mark": ["naomi"], "set": {"naomi": {"state": "work"}, "warren": {"phone": True}, "belt": {"plates": 8}}, "move": [["nb", "req", 2400], ["nb", "req", 3600]]},
                {"say": "In your code, which value can you lose? The answer selects the rule.", "mark": ["rule"]},
            ],
        },
    ],
}
