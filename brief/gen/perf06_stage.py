"""The stage of lesson perf-06: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/perf-06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your candy kitchen, on the day before a feast.
  The people      Vicky, who leads the kitchen, and Jasper, who cooks the sugar.
  The stake       the boxes must be full tonight, and at noon not one of them is ready.
  The search      where does the day of Jasper go? He works all the time, and he does not know it himself.
  The first fix   Vicky looks only when he puts the spoon down. So she blames the wrong thing.
  The turn        she looks at any moment, also when he waits, and she sorts her notes by name. The widest strip is the recipe.
  The return      he reads the recipe one time, and the boxes are full. What is the widest box of your own service?

What each object is in code: Vicky is the profiler, one look is a sample, Jasper is the thread, what he does is the stack,
the board with the strips is the flame graph, and the cart with the sugar is a slow call.
Each number in the text below is a number of the lesson text.

Jasper is in the middle, between Vicky and the boxes. The sugar is at the upper right, and the thing of the chapter is in front.
"""

# "req" is a look of Vicky, "write" is a note, "back" is a full box, "kill" is a time with no work

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric candy kitchen. A person with a red cap stands behind a table with a pan and sweets. A woman looks at him from the side. A pot on a stove and a parcel with a string are near the table.",
    "legend": [["one look", "req"], ["a note", "write"], ["a full box", "back"], ["a time with no work", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "vicky": {"kind": "Visitor", "at": [-13, 0], "phone": [-8, 0], "name": "Vicky", "tag": "over", "opts": {"shirt": "purple", "skin": "light", "hair": "#8a4b2a", "bun": True, "glasses": True, "face": "right"}},
        "jasper": {"kind": "CandyTable", "at": [0, 0], "phone": [0, 0], "name": "Jasper", "opts": {"sweets": 2}},
        "boxes": {"kind": "Parcel", "at": [13, 0], "phone": [8, 0], "name": "Feast boxes", "opts": {"empty": True}},
        "sugar": {"kind": "Burner", "at": [0, 13], "phone": [0, 8], "name": "Sugar pot", "tag": "over"},
        "tally": {"kind": "Tally", "at": [0, -13], "phone": [0, -8], "name": "Her marks", "opts": {"marks": 0}},
        "spoon": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Her notes", "opts": {"rows": [{}, {}, {}]}},
        "board": {"kind": "FlameBoard", "at": [0, -13], "phone": [0, -8], "name": "Strips of paper"},
        "cart": {"kind": "FarmCart", "at": [0, -13], "phone": [0, -8], "name": "Sugar cart"},
        "bin": {"kind": "Bin", "at": [0, -13], "phone": [0, -8], "name": "Waste bin"},
        "cam": {"kind": "Camera", "at": [0, -13], "phone": [0, -8], "name": "Better camera"},
    },
    "links": {
        "vj": ["vicky", "jasper"],
        "jb": ["jasper", "boxes"],
        "sj": ["sugar", "jasper"],
        "tj": ["tally", "jasper", {"variant": "dashed"}],
        "nj": ["spoon", "jasper", {"variant": "dashed"}],
        "bj": ["board", "jasper", {"variant": "dashed"}],
        "cj": ["cart", "jasper"],
        "wj": ["bin", "jasper"],
        "mj": ["cam", "jasper", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: a profiler is a loop that counts stacks. The stake
            "part": 0,
            "title": "Vicky does not ask Jasper, she looks and makes a mark",
            "chips": ["`readingSeconds(Document d)`", "Do not add a timer", "Look many times, and count"],
            "show": ["vicky", "jasper", "boxes", "sugar", "tally"],
            "beats": [
                {"say": "Tomorrow is the feast, and each box must be full tonight. It is noon, and no box is ready.",
                 "mark": ["boxes"]},
                {"say": "Jasper works all the time. Ask him what takes so long, and he says: all of it.",
                 "mark": ["jasper"]},
                {"say": "So Vicky looks through the door, again and again. Each time she makes one mark for what he does.",
                 "mark": ["vicky"], "set": {"tally": {"marks": 5}}, "move": [["vj", "req", 600], ["tj", "write", 1500, "back"], ["vj", "req", 2600], ["tj", "write", 3400, "back"]]},
                {"say": "In the code, that is a sampling profiler. One look is a stack, and equal stacks get one count.",
                 "mark": ["tally"],
                 "notes": [["left", "400 samples", "plain"], ["right", "String.split: 33.0%", "sand"]]},
                {"say": "At one o'clock, she has her first answer. It is wrong.",
                 "mark": ["vicky"]},
            ],
        },
        {   # chapter 2, part 2: safepoint bias
            "part": 1,
            "title": "She sees him only when he puts the spoon down",
            "chips": ["`Thread.getStackTrace()`", "A thread stops at some places only", "The wrong method gets the blame"],
            "show": ["vicky", "jasper", "boxes", "sugar", "spoon"],
            "beats": [
                {"say": "The kitchen has an old rule: never disturb a cook with a spoon. So Vicky waits until he puts it down.",
                 "mark": ["vicky"], "move": [["vj", "req", 1800]]},
                {"say": "In each note, he puts a spoon down. So she blames the spoon.",
                 "mark": ["spoon"],
                 "notes": [["left", "getStackTrace(): split 95.7%", "danger"]]},
                {"say": "In the code, this is safepoint bias. The sample says where the thread stopped, and not where it was.",
                 "mark": ["jasper"]},
                {"say": "She breaks the rule, and looks at any moment. Now he stirs, he wraps, and he reads.",
                 "mark": ["vicky"], "move": [["vj", "req", 500], ["vj", "req", 1300], ["vj", "req", 2300]],
                 "notes": [["right", "JFR: split 63.3%, copyOf 36.2%", "mint"]]},
                {"say": "Both lists agree on the larger job. And now she has a pile of notes.",
                 "mark": ["spoon"]},
            ],
        },
        {   # chapter 3, part 3: the flame graph
            "part": 2,
            "title": "She sorts the notes, and the widest strip is the recipe",
            "chips": ["`String.format` at the left", "Wide means many samples", "Left to right is the alphabet"],
            "callout": ["next", "Rule", "Read the width, and not the order."],
            "show": ["vicky", "jasper", "boxes", "sugar", "board"],
            "beats": [
                {"say": "She cuts the notes into strips, and puts equal ones side by side. A strip lies on the job that asked for it.",
                 "mark": ["board"]},
                {"say": "Do not read it from the left, as a day. The order is the alphabet.",
                 "mark": ["board"]},
                {"say": "Look for the wide ones.",
                 "mark": ["board"], "set": {"board": {"hot": 5}},
                 "notes": [["left", "Pattern.compile: 29.3%", "sand"]]},
                {"say": "In the code, this is a flame graph. Go down from a wide box to the first box with your own code.",
                 "mark": ["board"],
                 "notes": [["right", "readingSeconds itself: 0.2%", "plain"]]},
                {"say": "The strip says: he reads the recipe again for each sweet. But why did he stand still at two?",
                 "mark": ["jasper"], "set": {"jasper": {"card": True}}},
            ],
        },
        {   # chapter 4, part 4: CPU or wall: work or wait
            "part": 3,
            "title": "At two he stood still, and her notes do not have it",
            "chips": ["`askStore()` answers after 8 ms", "One profile sees only work", "The second one sees the wait too"],
            "show": ["vicky", "jasper", "boxes", "sugar", "cart"],
            "beats": [
                {"say": "Vicky made marks for cooks who work. Jasper waited for the sugar cart, so he got no mark.",
                 "mark": ["jasper"], "set": {"jasper": {"wait": True}}},
                {"say": "The children do not care who worked. They only see an empty box.",
                 "mark": ["boxes"]},
                {"say": "So she makes a second list, with a mark for each look, also for a man who waits.",
                 "mark": ["vicky"], "move": [["vj", "req", 600], ["cj", "kill", 2000]],
                 "notes": [["left", "cpu: work 100%", "plain"], ["right", "wall: askStore 87%, work 13%", "danger"]]},
                {"say": "In the code, the first is a CPU profile, and the second is a wall profile. A user feels the second one.",
                 "voice": "In the code, the first is a C P U profile, and the second is a wall profile. A user feels the second one.",
                 "mark": ["cart"]},
                {"say": "She calls the cart for an earlier hour. Then she falls over the waste bin.",
                 "mark": ["vicky"]},
            ],
        },
        {   # chapter 5, part 5: samples of memory: who makes the garbage
            "part": 4,
            "title": "The waste bin is full of recipe paper",
            "chips": ["`jdk.ObjectAllocationSample`", "The width is now bytes", "One more look at the same lines"],
            "show": ["vicky", "jasper", "boxes", "sugar", "bin"],
            "beats": [
                {"say": "The bin is full again, and somebody must empty it each hour. What is in it?",
                 "mark": ["bin"]},
                {"say": "She looks at each paper, and writes down who threw it away.",
                 "mark": ["vicky"], "move": [["wj", "write", 900, "back"]]},
                {"say": "In the code, this is an allocation profile. A sample is a new object, and the width is bytes.",
                 "mark": ["bin"],
                 "notes": [["left", "Pattern.compile: 28.7% of the bytes", "sand"]]},
                {"say": "It is the same job again. Jasper prints the recipe for each sweet, reads it, and throws it away.",
                 "mark": ["jasper"], "set": {"jasper": {"card": True}}, "move": [["wj", "kill", 900, "back"]]},
                {"say": "The strips and the bin agree. Is there more, under the floor?",
                 "mark": ["bin"]},
            ],
        },
        {   # chapter 6, part 6: async-profiler. The return
            "part": 5,
            "title": "A better camera sees the cellar, and the boxes are full",
            "chips": ["`asprof -d 5 -f cpu.html <pid>`", "It sees the JVM and the system", "Start with JFR"],
            "show": ["vicky", "jasper", "boxes", "sugar", "cam"],
            "beats": [
                {"say": "A friend brings a camera. It sees the cooks, and also the pipes under the kitchen.",
                 "mark": ["cam"], "move": [["mj", "req", 800]]},
                {"say": "In the code, that is async-profiler. It also shows the code of the JVM and of the operating system.",
                 "mark": ["cam"],
                 "notes": [["left", "samples for 5 seconds, then cpu.html", "plain"]]},
                {"say": "But the first answer was good enough. Jasper reads the recipe one time, and puts it on the wall.",
                 "mark": ["jasper"], "set": {"jasper": {"sweets": 8}}},
                {"say": "At ten at night, the last box is full. Vicky closes it with a red string.",
                 "mark": ["boxes"], "set": {"boxes": {"empty": False}}, "move": [["jb", "back", 500]]},
                {"say": "What is the widest box of your own service, and did you look?",
                 "mark": ["vicky"]},
            ],
        },
    ],
}
