"""The stage of lesson ksp-09: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/ksp-09.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your new house, some days before you move in.
  The people      Fern, who draws, Gary, who builds, and Amos, an old carpenter who reads only his own language.
  The stake       you want one more window, and the truck with your bed is on its way.
  The search      Fern draws a room next to the house, but no drawing opens your wall.
  The first fix   she draws the full house again. Now there are two houses with one address.
  The turn        ask first what the job is. A window is for Gary, a plan is for Fern, and a stair can be for Amos.
  The return      you look out of the new window. Which tool in your build changes a class that you wrote?

What each object is in code: the house is your class, Gary is a compiler plugin, Fern is KSP, Amos is an annotation processor for Java, the copies of
the plans are the stubs of kapt, and a walk through the rooms is reflection.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", kapt is "kapt".

The house is in the middle, Fern at the upper left, you at the lower left, Amos at the upper right, Gary or the plan at the lower right.
"""

# "req" is work at the house, "mine" is a plan, "kill" is work that fails, "ping" is a look

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric building site. A new brick house stands in the middle. A woman draws plans at a table at the left side. "
           "An old carpenter has a table at the right, and the owner waits in front.",
    "legend": [["work at the house", "req"], ["a plan", "mine"], ["work that fails", "kill"], ["a look", "ping"]],
    "view": {"wide": [-350, -206, 700, 454], "phone": [-170, -220, 340, 480]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "fern": {"kind": "WorkTable", "at": [-13, 0], "phone": [-8, 0], "name": "Fern", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "item": "papers"}},
        "house": {"kind": "NewHouse", "at": [0, 0], "phone": [0, 0], "name": "Your house", "opts": {"roof": True}},
        "you": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "You", "opts": {"shirt": "blue", "skin": "mid", "hair": "#3b2a20", "face": "right"}},
        "amos": {"kind": "WorkTable", "at": [0, 13], "phone": [-1, 9], "name": "Amos", "opts": {"shirt": "green", "skin": "light", "hair": "#c9ced6", "glasses": True, "item": "lamp"}},
        "plan": {"kind": "NoteCard", "at": [13, 0], "phone": [9, 0], "name": "The plan", "opts": {"title": "rooms", "rows": ["kitchen", "bath", "bed"]}},
        "gary": {"kind": "WorkTable", "at": [13, 0], "phone": [9, -1], "name": "Gary", "opts": {"shirt": "orange", "skin": "mid", "hair": "#a5632f", "item": "gears"}},
    },
    "links": {
        "fh": ["fern", "house"],
        "yh": ["you", "house"],
        "ah": ["amos", "house"],
        "hp": ["house", "plan"],
        "gh": ["gary", "house"],
    },
    "steps": [
        {   # chapter 1, part 1: reflection or generated code
            "part": 0,
            "title": "Walk through the rooms, or hang a plan at the door",
            "chips": ["`type.declaredFields`", "Look each time, or write once", "Slow is not always a problem"],
            "show": ["fern", "house", "you", "plan", "amos"],
            "beats": [
                {"say": "The truck with your bed comes soon, and each helper asks where the rooms are.", "mark": ["you"]},
                {"say": "You can walk through the house with each one. Or Fern draws one plan, and you hang it at the door.",
                 "mark": ["plan"], "move": [["yh", "ping", 400], ["hp", "mine", 4200]]},
                {"say": "For one helper, walk. For a large team, the plan is faster, and its mistakes show early.", "mark": ["fern"]},
                {"say": "In the code, the walk is reflection, and the plan is generated code. Reflection took three to seven times as long.",
                 "mark": ["house"], "notes": [["left", "one card: 288 ns with reflection", "danger"], ["right", "one card: 47 ns with generated code", "mint"]]},
                {"say": "Then you look at the dark kitchen. You want one more window.", "mark": ["you"]},
            ],
        },
        {   # chapter 2, part 2: a compiler plugin
            "part": 1,
            "title": "Fern draws a room next to the house, and Gary opens the wall",
            "chips": ["all-open, no-arg", "KSP adds, a plugin changes", "Two classes with one name"],
            "show": ["fern", "house", "you", "gary", "amos"],
            "beats": [
                {"say": "Fern can draw a small room next to your house. She cannot put a window into your wall.",
                 "mark": ["fern"], "move": [["fh", "mine", 900]], "set": {"house": {"shed": True}}},
                {"say": "She tries, and draws the full house again. Now the town has two houses with one address, and it says no.",
                 "mark": ["house"], "move": [["fh", "kill", 1500]], "notes": [["left", "Redeclaration: data class Lamp", "danger"]]},
                {"say": "So you call Gary. He opens the wall, and the window is in the house.",
                 "mark": ["gary"], "move": [["gh", "req", 2000]], "set": {"house": {"window": True}}, "notes": [["right", "all-open, no-arg, serialization", "mint"]]},
                {"say": "In the code, Gary is a compiler plugin, and he can change your class. KSP can only add new files.",
                 "voice": "In the code, Gary is a compiler plugin, and he can change your class. K S P can only add new files.", "mark": ["house"]},
                {"say": "But your old plan does not show that window. Who makes the stairs?", "mark": ["you"]},
            ],
        },
        {   # chapter 3, part 3: kapt
            "part": 2,
            "title": "Amos reads only his own language, so somebody copies each plan",
            "chips": ["`kapt(\"…-compiler\")`", "A Java copy of each class", "One old tool, and all the copies"],
            "show": ["fern", "house", "you", "amos", "plan"],
            "set": {"house": {"window": True, "shed": True}, "plan": {"title": "copy", "rows": ["kitchen", "bath", "bed"], "color": "#a9c9ea", "name": "The copies"}},
            "beats": [
                {"say": "Amos does, and nobody in town makes better ones. But he reads only plans in his own language.", "mark": ["amos"]},
                {"say": "So somebody copies each plan for him, room by room. The rooms with no stairs get a copy too.",
                 "mark": ["plan"], "move": [["hp", "mine", 400], ["hp", "mine", 1600], ["hp", "mine", 2800]]},
                {"say": "In the code, Amos is an annotation processor for Java, and kapt writes the copies. They are called stubs, and have no real code.",
                 "mark": ["house"], "notes": [["left", "stubs: Ladder, Lamp, NonExistentClass", "plain"]]},
                {"say": "For one small stair, you pay for all the copies.", "mark": ["plan"], "notes": [["right", "one kapt processor: all the stubs", "danger"]]},
                {"say": "Can he learn to read the new plans?", "mark": ["amos"]},
            ],
        },
        {   # chapter 4, part 4: move to KSP
            "part": 3,
            "title": "His daughter reads the new plans, and you measure both stairs",
            "chips": ["`kapt(…)` becomes `ksp(…)`", "Each call has a partner", "The last kapt stays"],
            "show": ["fern", "house", "you", "amos", "plan"],
            "set": {"house": {"window": True, "shed": True}, "plan": {"title": "order", "rows": ["stairs", "by: Amos", ""], "name": "The order"}},
            "beats": [
                {"say": "He says no, but his daughter can. So for most stairs, you change one name on the order.",
                 "mark": ["plan"], "set": {"plan": {"rows": ["stairs", "by: her", ""], "mark": "ok"}}},
                {"say": "For your own special stair, somebody translates the work, step by step. Then you put the two stairs next to each other.",
                 "mark": ["amos"], "move": [["ah", "req", 3800]], "notes": [["right", "the same, byte for byte: true", "mint"]]},
                {"say": "In the code, a library needs one new line in the build file. Your own processor needs a new call for each old one.",
                 "mark": ["fern"], "notes": [["left", "find, check, report, read, write", "plain"]]},
                {"say": "The copies stop only when Amos has no job left in this house.", "mark": ["amos"]},
                {"say": "Then your brother sees the house, and he wants it two times.", "mark": ["you"]},
            ],
        },
        {   # chapter 5, part 5: many platforms
            "part": 4,
            "title": "One house in the mountains, one at the sea, and two orders",
            "chips": ["`add(\"kspJvm\", …)`", "One KSP task for each target", "One platform has no class"],
            "show": ["fern", "house", "you", "amos", "plan"],
            "set": {"house": {"window": True}, "plan": {"title": "orders", "rows": ["mountain", "sea", ""], "name": "The orders"}},
            "beats": [
                {"say": "One is in the mountains, and one is at the sea. Each place has its own building site.", "mark": ["you"]},
                {"say": "Fern needs one order for each site. One order with no place on it does not start her.",
                 "mark": ["fern"], "move": [["fh", "mine", 1200]], "notes": [["left", "'ksp' is deprecated in Multiplatform", "danger"]]},
                {"say": "In the code, each platform has its own compile. So give the processor to each target, with its own line.",
                 "mark": ["plan"], "notes": [["right", "add(\"kspJvm\", ...), add(\"kspJs\", ...)", "mint"]]},
                {"say": "If the plan is missing only at the sea, do not look at Fern. Look at the orders.", "mark": ["plan"], "set": {"plan": {"rows": ["mountain", "", ""]}}},
                {"say": "You know all these people now. Whom do you call first?", "mark": ["amos"]},
            ],
        },
        {   # chapter 6, part 6: three questions, and the return
            "part": 5,
            "title": "Three questions at the garden gate, and the first yes wins",
            "chips": ["plugin, reflection, KSP, kapt", "Stop at the first yes", "A choice by speed alone"],
            "callout": ["next", "Rule", "Must it change your class? Is it a small job? Can KSP do it? Ask in this order, and stop at the first yes."],
            "show": ["fern", "house", "you", "amos", "gary"],
            "set": {"house": {"window": True}},
            "beats": [
                {"say": "First: must somebody open your wall? Then call Gary, because nobody else can do it.", "mark": ["gary"], "move": [["gh", "req", 2600]], "notes": [["left", "1. change a class: a plugin", "plain"]]},
                {"say": "Second: is it one small job? Then look yourself, and call nobody.", "mark": ["you"], "move": [["yh", "ping", 1600]], "notes": [["left", "2. a small job: reflection", "plain"]]},
                {"say": "Third: can Fern draw it? Then take Fern, and Amos only if nobody else makes his stair.",
                 "mark": ["fern", "amos"], "notes": [["right", "3. KSP, and kapt at the end", "mint"]]},
                {"say": "In the code, the job decides, and not the speed.", "mark": ["house"]},
                {"say": "Smoke comes from your chimney, and you look out of the new window. In your build, which tool changes a class that you wrote?",
                 "mark": ["house", "you"], "set": {"house": {"smoke": True}}},
            ],
        },
    ],
}
