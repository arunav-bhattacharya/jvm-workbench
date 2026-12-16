"""The stage of lesson ksp-07: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/ksp-07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your canal, where people live in house boats, with one list of all boats at the gate.
  The people      Ned, who writes the list, and Viola, who comes with a new boat.
  The stake       if a boat burns, the fire boat reads the list. A boat that is not on it gets no help.
  The search      the list was correct for months, and one day it has one name only.
  The first fix   Ned writes the full list again by hand. It is correct, until the next new boat comes.
  The turn        the list says that it comes from all boats, so each change sends Ned to all of them.
  The return      a boat burns, it is the boat of Viola, and her name is on the list. What occurs to your list after one new file?

What each object is in code: the boats are the source files, a boat with light is a dirty file, the list is an aggregating output, a card for one boat
is an isolating output, Ned is the processor, and the paper in the morning is a processor option.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", `Dependencies` is "dependencies".

Ned is in the middle, the canal at the lower right, the list at the upper right, the fire house at the upper left, Viola or you at the lower left.
"""

# "req" is Ned on his way, "mine" is a new paper, "kill" is a list that is wrong, "ping" is a question

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric canal with house boats at the right side. A man writes a list at a table in the middle, and the list stands behind him. "
           "A house is at the left side, and a woman waits in front.",
    "legend": [["Ned goes", "req"], ["a new paper", "mine"], ["a wrong list", "kill"], ["a question", "ping"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "fire": {"kind": "House", "at": [-13, 0], "phone": [-8, 0], "name": "Fire house"},
        "ned": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Ned", "opts": {"shirt": "green", "skin": "light", "hair": "#8d8d93", "item": "papers"}},
        "viola": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Viola", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "you": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "You", "opts": {"shirt": "blue", "skin": "mid", "hair": "#3b2a20", "face": "right"}},
        "canal": {"kind": "CanalBoats", "at": [13, 0], "phone": [7, 0], "name": "The canal"},
        "list": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 10], "name": "The list", "tag": "over", "opts": {"title": "boats", "rows": ["red", "blue", "green"]}},
    },
    "links": {
        "fn": ["fire", "ned"],
        "vn": ["viola", "ned"],
        "yn": ["you", "ned"],
        "nc": ["ned", "canal"],
        "nl": ["ned", "list"],
    },
    "steps": [
        {   # chapter 1, part 1: dirty files
            "part": 0,
            "title": "Ned walks only to the boat that changed",
            "chips": ["`Dependencies(false, file)`", "Only dirty files are read", "KSP believes what you write"],
            "show": ["fire", "ned", "you", "canal", "list"],
            "beats": [
                {"say": "People live in boats on your canal. If one burns, the fire boat reads the list at the gate.",
                 "mark": ["fire"]},
                {"say": "Ned writes one card for each boat, and the list of all boats. Each morning, he walks only to boats that changed.",
                 "mark": ["canal"], "set": {"canal": {"lit": [2]}}, "move": [["nc", "req", 4600]]},
                {"say": "The blue boat has a new lamp, so he writes one new card. The others sleep.", "mark": ["ned"], "notes": [["right", "Dirty / All: 25.00%", "mint"]]},
                {"say": "In the code, these are the dirty files, and KSP gives your processor only those.",
                 "voice": "In the code, these are the dirty files, and K S P gives your processor only those.", "mark": ["ned"]},
                {"say": "Each card says from which boat it comes, and nobody checks that. And the list?", "mark": ["list"]},
            ],
        },
        {   # chapter 2, part 2: aggregating
            "part": 1,
            "title": "The list comes from all boats, so one change wakes them all",
            "chips": ["`aggregating = true`", "Any file can change the list", "Each edit costs all its files"],
            "show": ["fire", "ned", "you", "canal", "list"],
            "beats": [
                {"say": "The list is different, because it comes from everybody. So Ned writes on it: from all boats.", "mark": ["list"], "set": {"list": {"title": "from all"}}},
                {"say": "When one boat changes, he walks to all of them, and writes the full list again.",
                 "mark": ["canal"], "set": {"canal": {"lit": [1, 2, 3]}}, "move": [["nc", "req", 500], ["nl", "mine", 2900]], "notes": [["left", "one edit: four dirty files", "plain"]]},
                {"say": "That is a long walk for one lamp. But the list is always full, and a new boat is on it at once.",
                 "mark": ["ned"], "notes": [["right", "Rug.kt is new: five names", "mint"]]},
                {"say": "In the code, the list is an aggregating output, and a card is an isolating one. The two can come from the same processor.", "mark": ["list"]},
                {"say": "Then summer comes, and Ned wants to walk less.", "mark": ["ned"]},
            ],
        },
        {   # chapter 3, part 3: a list of one
            "part": 2,
            "title": "Viola comes with a new boat, and the list has one name",
            "chips": ["`Dependencies(false, *files)`", "A new file sends nobody", "Wrong only after an edit"],
            "callout": ["warn", "Rule", "If an output is correct after a clean build and wrong after an edit, its Dependencies are wrong."],
            "show": ["fire", "ned", "viola", "canal", "list"],
            "beats": [
                {"say": "He writes on the list only the boats that he knows. At first, that works.", "mark": ["list"], "set": {"list": {"title": "from 3"}}},
                {"say": "Then Viola comes with a new boat. Nothing sends Ned to the others, so he walks to her boat only.",
                 "mark": ["viola", "canal"], "set": {"canal": {"boats": 4, "fresh": True, "lit": [4]}}, "move": [["nc", "req", 3400]], "notes": [["left", "Dirty / All: 12.50%", "plain"]]},
                {"say": "And he writes a new list with all boats that he saw today: one.",
                 "mark": ["list"], "set": {"list": {"title": "boats", "rows": ["Viola"], "mark": "bad"}}, "move": [["nl", "kill", 900]], "notes": [["right", "MovingDayList: [Mirror]", "danger"]]},
                {"say": "Nobody sees it, until a different boat burns and is not on the list.", "mark": ["fire"]},
                {"say": "In the code, the build is green. A clean build writes the full list again, and that hides the mistake.", "mark": ["ned"]},
            ],
        },
        {   # chapter 4, part 4: no file, or all files
            "part": 3,
            "title": "No boat on the paper, or the full canal each day",
            "chips": ["`Dependencies.ALL_FILES`", "Two more choices", "One test finds only one of them"],
            "show": ["fire", "ned", "viola", "canal", "list"],
            "set": {"canal": {"boats": 4, "fresh": True}},
            "beats": [
                {"say": "It can be worse. Ned writes no boat at all on the list, so for the office it belongs to nobody.",
                 "mark": ["list"], "set": {"list": {"title": "from ..", "rows": ["red", "blue", "Viola"]}}},
                {"say": "Then somebody paints the bridge, and the list is gone.", "mark": ["list"], "set": {"list": {"title": "gone", "rows": [], "blank": True}}, "notes": [["left", "no file: Unresolved reference", "danger"]]},
                {"say": "Or he writes: from everything. Now he walks the full canal each day, and the list is always correct.",
                 "mark": ["canal"], "set": {"canal": {"lit": [1, 2, 3, 4]}, "list": {"title": "from all", "rows": ["red", "blue", "Viola"]}}, "move": [["nc", "req", 2800]], "notes": [["right", "ALL_FILES: correct, never fast", "plain"]]},
                {"say": "In the code, you have four choices. A test with one edit does not see the difference, so add a new file too.", "mark": ["ned"]},
                {"say": "And what is the name of this list?", "mark": ["viola"]},
            ],
        },
        {   # chapter 5, part 5: a processor option
            "part": 4,
            "title": "A small paper in the morning tells Ned the name",
            "chips": ["`arg(\"movemate.listName\", …)`", "A key and a text from the build", "The option is missing"],
            "show": ["fire", "ned", "you", "canal", "list"],
            "set": {"canal": {"boats": 4, "fresh": True}, "list": {"title": "?", "rows": ["red", "blue", "Viola"]}},
            "beats": [
                {"say": "Ned cannot know it. One canal calls it the moving list, and the next one calls it the packing list.", "mark": ["list"]},
                {"say": "So you give him a small paper in the morning, with the name on it.",
                 "mark": ["you"], "move": [["yn", "mine", 900], ["nl", "mine", 2900]], "set": {"list": {"title": "moving"}}, "notes": [["right", "movemate.listName = MovingDayList", "mint"]]},
                {"say": "If the paper is missing, he does not guess. He tells you which paper he needs, and where you put it.",
                 "mark": ["ned"], "move": [["yn", "ping", 3000, "back"]], "notes": [["left", "needs the option movemate.listName", "danger"]]},
                {"say": "In the code, this is a processor option: a key and a text. Start the key with the name of your project.", "mark": ["ned"]},
                {"say": "One day, you change the name on the paper, and nothing occurs.", "mark": ["you"]},
            ],
        },
        {   # chapter 6, part 6: the option as an input, and the return
            "part": 5,
            "title": "The paper is in an envelope, so Ned stays in bed",
            "chips": ["`@get:Input val value`", "Gradle must see the value", "UP-TO-DATE, with an old value"],
            "show": ["fire", "ned", "viola", "canal", "list"],
            "set": {"canal": {"boats": 4, "fresh": True}, "list": {"title": "moving", "rows": ["red", "blue", "Viola"]}},
            "beats": [
                {"say": "The new paper was in a closed envelope. Ned saw the same envelope, and stayed in bed.",
                 "mark": ["ned"], "notes": [["left", "a lambda: UP-TO-DATE", "danger"]]},
                {"say": "So put the paper open on his table. He sees the new word, and he walks.", "mark": ["ned"], "move": [["nc", "req", 2600]], "notes": [["right", "@get:Input: the task runs", "mint"]]},
                {"say": "In the code, an option must be an input of the task. Gradle cannot look into a lambda.", "mark": ["ned"]},
                {"say": "That night, the boat of Viola burns. Her name is on the list, and the fire boat comes in time.",
                 "mark": ["viola", "list"], "set": {"canal": {"lit": [4]}, "fire": {"smoke": True}}, "move": [["fn", "req", 4600], ["nc", "req", 6000]]},
                {"say": "In your project, what occurs to a list of all classes when you add one new file?", "mark": ["list"]},
            ],
        },
    ],
}
