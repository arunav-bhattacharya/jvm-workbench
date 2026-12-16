"""The stage of lesson mem-02: one story in four chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/mem-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your vineyard, on the last day of the harvest.
  The people      Andy with his team of pickers, and Teresa, who has the scale.
  The stake       the frost comes tonight, and these grapes pay the team for the full year.
  The search      the pickers run, and the work stops again and again. Who fills the tub?
  The first fix   a basket for each picker. The picking is fast now, so the tub is full even sooner.
  The turn        Teresa weighs before and after each part of the work, and she finds paper and ribbons.
  The return      the last vine is empty before the frost. Which line of your program wraps each grape?

What each object is in code: a picker is a thread, a basket is a TLAB, the tub is eden, a full tub starts a garbage collection, the scale is the
counter of allocated bytes, a grape in a gift box is a boxed value.
Each number in the text below is a number of the lesson text.

How code is said: `new` is a word, TLAB is said letter by letter, eden is a word, "escape analysis" are words, `Long` is "a long object".

The vines, the pickers and Teresa stand on one line. The tub is at the upper right, and the crate for the shop is at the lower left.
"""

# "mine" is a bunch of grapes, "kill" is a stop

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric vineyard. Three pickers stand between a row of vines and a woman with a scale. "
           "A large wooden tub is at the back, and a crate of grapes is at the front.",
    "legend": [["a bunch of grapes", "mine"], ["a stop", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "vines": {"kind": "VineRow", "at": [-13, 0], "phone": [-8, 0], "name": "Vines", "tag": "over"},
        "team": {"kind": "PickerTeam", "at": [0, 0], "phone": [0, 0], "name": "Andy's team", "opts": {"fill": 1}},
        "teresa": {"kind": "GrapeScale", "at": [13, 0], "phone": [8, 0], "name": "Teresa", "opts": {"shirt": "pink", "skin": "deep", "hair": "#2a211b", "bun": True}},
        "tub": {"kind": "GrapeTub", "at": [0, 13], "phone": [0, 9], "name": "Tub", "tag": "over", "opts": {"level": 1}},
        "crate": {"kind": "GrapeCrate", "at": [0, -13], "phone": [0, -8], "name": "Crate"},
    },
    "links": {
        "vt": ["vines", "team"], "tb": ["team", "tub"], "ts": ["team", "teresa"], "tc": ["team", "crate"],
    },
    "steps": [
        {   # chapter 1, part 1: the TLAB. The first fix
            "part": 0,
            "title": "The frost comes tonight, and the pickers wait at the tub",
            "chips": ["`new`, in three small steps", "A piece of the heap per thread", "All threads at one shared place"],
            "show": ["vines", "team", "teresa", "tub", "crate"],
            "beats": [
                {"say": "It is the last day of the harvest, and the frost comes tonight. These grapes pay Andy's team for the full year.",
                 "mark": ["vines"], "move": [["vt", "mine", 2600]]},
                {"say": "Each picker runs to the tub with each bunch, and there they wait for each other.",
                 "mark": ["tub"], "move": [["tb", "mine", 400], ["tb", "mine", 900], ["tb", "mine", 1400]], "notes": [["left", "no TLAB: more than 6.9 seconds", "danger"]]},
                {"say": "So everyone gets a basket, and a picker walks only when it is full.",
                 "mark": ["team"], "set": {"team": {"baskets": True, "fill": 2}}, "move": [["vt", "mine", 1900], ["tb", "mine", 5000]], "notes": [["right", "with a TLAB: 93 to 103 ms", "mint"]]},
                {"say": "In the code, the basket is a TLAB: a piece of the heap for one thread. The tub is eden, for all threads.",
                 "mark": ["team", "tub"]},
                {"say": "They pick like the wind now. So the tub is full even sooner.",
                 "mark": ["tub"], "set": {"tub": {"level": 4}}},
            ],
        },
        {   # chapter 2, part 2: count the bytes. The turn
            "part": 1,
            "title": "The tub is full again, and Teresa takes the scale",
            "chips": ["`currentThreadAllocatedBytes`", "Read it before and after", "The first run pays for the setup"],
            "show": ["vines", "team", "teresa", "tub", "crate"],
            "set": {"team": {"baskets": True, "fill": 2}, "tub": {"level": 4}},
            "beats": [
                {"say": "When the tub is full, all the pickers stop until it is empty. In the code, a full eden starts a garbage collection.",
                 "mark": ["tub"], "move": [["tb", "kill", 1200, "back"]]},
                {"say": "Nobody knows who fills it. So Teresa weighs the basket before one part of the work, and again after it.",
                 "mark": ["teresa"], "set": {"tub": {"level": 1}, "teresa": {"grapes": True}}, "move": [["ts", "mine", 2500]]},
                {"say": "In the code, the JVM has such a scale for each thread. The difference is what your code allocated.",
                 "mark": ["teresa"], "notes": [["right", "an array of 1 MB: 1,048,592 bytes", "plain"]]},
                {"say": "Weigh two times, and use the second result. The first one also has the weight of the new basket.",
                 "mark": ["team"], "notes": [["left", "first run 7,456 bytes, second run 0", "danger"]]},
                {"say": "And on one row, the scale says zero.", "mark": ["vines"]},
            ],
        },
        {   # chapter 3, part 3: escape analysis
            "part": 2,
            "title": "Andy eats a grape, and the scale says zero",
            "chips": ["`KPoint(i, i + 1)` in a loop", "The object never leaves", "A test that needs 0 bytes"],
            "callout": ["tip", "Good to know", "Keep the small object in your code, and let the compiler remove it."],
            "show": ["vines", "team", "teresa", "tub", "crate"],
            "set": {"team": {"baskets": True, "fill": 1}, "tub": {"level": 2}},
            "beats": [
                {"say": "On that row, Andy eats each grape on the spot. It never comes into a basket, so the scale never sees it.",
                 "mark": ["team"], "move": [["vt", "mine", 900]]},
                {"say": "In the code, the compiler does this for a small object that never leaves its method. Its name is escape analysis.",
                 "mark": ["vines"], "notes": [["right", "a million points: 0 bytes", "mint"]]},
                {"say": "The code still says `new`, and nothing arrives on the heap.",
                 "voice": "The code still says new, and nothing arrives on the heap.",
                 "mark": ["tub"]},
                {"say": "But not in the first hour. Until the compiler knows the loop, each grape goes into the basket.",
                 "mark": ["team"], "set": {"team": {"fill": 3}}, "move": [["vt", "mine", 1900], ["vt", "mine", 2500]], "notes": [["left", "round 0: 10,137,816 bytes", "danger"]]},
                {"say": "So no test may need the zero. And who fills the tub?", "mark": ["tub"], "set": {"tub": {"level": 4}}},
            ],
        },
        {   # chapter 4, part 4: boxes, copies and strings; and the return
            "part": 3,
            "title": "Each grape has its own gift box, and nobody asked for it",
            "chips": ["`LongArray`, or a `HashMap`", "Hidden objects with no `new`", "A box around each number"],
            "show": ["vines", "team", "teresa", "tub", "crate"],
            "set": {"team": {"baskets": True, "fill": 2}, "tub": {"level": 4}, "crate": {"wrapped": True}},
            "beats": [
                {"say": "Teresa weighs the crate for the shop, and she laughs. Each grape is in a gift box, with a ribbon.",
                 "mark": ["crate"], "notes": [["left", "a map with boxes: 1,209,912 bytes", "danger"]]},
                {"say": "In the code, that is a map with numbers as objects. It makes boxes in lines that do not say `new`.",
                 "voice": "In the code, that is a map with numbers as objects. It makes boxes in lines that do not say new.",
                 "mark": ["crate"]},
                {"say": "So put the grapes into the crate as they are: an array of plain numbers.",
                 "mark": ["crate"], "set": {"crate": {"wrapped": False}, "tub": {"level": 1}}, "move": [["tc", "mine", 900], ["tc", "mine", 1500]], "notes": [["right", "a long[500]: about 4,000 bytes", "mint"]]},
                {"say": "Copies and strings hide too. Weigh first, change one line, and weigh again.",
                 "mark": ["teresa"]},
                {"say": "The tub has room, and the last vine is empty before the frost. Which line of your program wraps each grape?",
                 "mark": ["vines"], "set": {"vines": {"grapes": 0}}},
            ],
        },
    ],
}
