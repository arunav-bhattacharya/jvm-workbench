"""The stage of lesson cap5-02, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap5-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your school trip to the sea, on the evening before.
  The people      Janice, the teacher, and Oswald, who drives the bus.
  The stake       forty children stand at the gate tomorrow, and the bus must go to the sea.
  The search      what can be wrong in a plan, and how do you see it before the morning?
  The first fix   see what occurs in the morning. One mistake shouts, one goes round with no end, and one takes a wrong road and says nothing.
  The turn        Janice calls each person in the evening, and she keeps a finger on the names that she is on the way through.
  The return      the bus goes the correct road, and the children see the sea. Which two objects of one type have no name in your code?

What each object is in code: Janice is the processor, her calls are the walk, the list of names is the path, the two roads are two bindings for one
type, and the envelope is a module.
Each number in the text below is a number of the lesson text.

How code is said: `@Provides` is "provides", `@Named` is "named", `@Inject` is "inject".

Janice is in the middle, the class is at the upper left, and the bus is at the lower right. The list of names is at the upper right, and the map is at the lower left.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric school office on the evening before a trip. A teacher with a telephone is in the middle. Children are on one side, and a yellow bus is on the other side. A map stands in front.",
    "legend": [["a question", "req"], ["an answer", "back"], ["a problem", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "kids": {"kind": "Crowd", "at": [-13, 0], "phone": [-9, 1], "name": "The class", "opts": {"people": 6}},
        "jan": {"kind": "CallDesk", "at": [0, 0], "phone": [0, 0], "name": "Janice", "opts": {"talk": True, "shirt": "green", "skin": "mid", "hair": "#3b2a20", "bun": True, "glasses": True}},
        "bus": {"kind": "SchoolBus", "at": [13, 0], "phone": [9, -1], "name": "Oswald's bus", "opts": {"driver": True}},
        "path": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 9], "name": "Names on the way", "tag": "over", "opts": {"title": "calls", "blank": True}},
        "env": {"kind": "MapEnvelope", "at": [0, -13], "phone": [1, -9], "name": "Envelope", "opts": {"label": "road"}},
        "map": {"kind": "StreetMap", "at": [0, -13], "phone": [1, -9], "name": "Two roads"},
    },
    "links": {
        "kj": ["kids", "jan"],
        "jb": ["jan", "bus"],
        "jp": ["jan", "path"],
        "jm": ["jan", "map"],
        "je": ["jan", "env"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Three mistakes in one plan, and one of them says nothing",
            "chips": ["`RunTimeMistakesDemo`", "Missing, circle, two of one type", "The mistake with no error"],
            "show": ["kids", "jan", "bus", "path", "map"],
            "beats": [
                {"say": "Tomorrow your school goes to the sea. Janice, the teacher, has a plan, and three things can be wrong.",
                 "mark": ["jan"], "move": [["jb", "req", 3900]]},
                {"say": "If no driver comes, you see it at the gate. If two people wait for each other, all stand there until noon.",
                 "mark": ["kids"], "notes": [["left", "missing: IllegalStateException", "danger"], ["right", "circle: StackOverflowError", "danger"]]},
                {"say": "The third one is the worst. Two roads are on the map, and nobody said which one.",
                 "mark": ["map"], "move": [["jm", "req", 2300]]},
                {"say": "The bus takes one, and nobody sees an error. In the code, the second route replaced the first one.",
                 "mark": ["bus"], "move": [["jm", "kill", 1700]]},
                {"say": "So Janice looks for all three this evening.",
                 "mark": ["jan"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "Nobody drives, and Janice knows who needs him",
            "chips": ["`path.joinToString(\" needs \")`", "The path of the walk", "A message with no way in it"],
            "show": ["kids", "jan", "bus", "path", "map"],
            "beats": [
                {"say": "She calls the bus company, and they say: we have no driver. Is that enough for you?",
                 "mark": ["bus"], "set": {"bus": {"driver": False}}, "move": [["jb", "req", 700], ["jb", "kill", 2700, "back"]]},
                {"say": "You also want to know who asks for him. So she writes each name on a card before the next call.",
                 "mark": ["path"], "set": {"path": {"blank": False, "rows": ["trip", "class", "bus"]}}, "move": [["jp", "req", 4200]]},
                {"say": "Now she can read the full way: the trip needs the class, then the bus, and then a driver.",
                 "mark": ["path"], "notes": [["left", "Crew needs Truck needs Driver", "mint"]]},
                {"say": "In the code, the card is the path of the walk, and the message goes to the line that asks.",
                 "mark": ["jan"], "notes": [["right", "Missing.kt:8", "plain"]]},
                {"say": "They find Oswald. But he has a question too.",
                 "mark": ["bus"], "set": {"bus": {"driver": True}}},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "Oswald waits for the bus, and the bus waits for Oswald",
            "chips": ["`if (key in path)`", "Ready first, then the path", "Two users of one thing"],
            "callout": ["next", "Rule", "First ask: is it ready? Then ask: is it on the path?"],
            "show": ["kids", "jan", "bus", "path", "map"],
            "beats": [
                {"say": "He says: I come when the bus picks me up. And the company says: the bus comes when he drives it.",
                 "mark": ["bus"], "move": [["jb", "kill", 1500, "back"], ["jb", "kill", 4300]]},
                {"say": "A tired Janice calls the two of them until midnight, and nobody is nearer to the sea.",
                 "mark": ["jan"], "notes": [["left", "no check: 1,024 stack frames", "danger"]]},
                {"say": "But the bus is on her card already, and that call is still open. So it is a circle, and she stops.",
                 "mark": ["path"], "set": {"path": {"blank": False, "rows": ["bus", "Oswald", "bus"], "mark": "bad"}}, "notes": [["right", "Truck needs Driver needs Truck", "mint"]]},
                {"say": "In the code, look first in the list of what is ready. Two people who need one map are not a circle.",
                 "mark": ["map"]},
                {"say": "The map itself comes from a shop.",
                 "mark": ["map"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "The map comes from a shop, so it goes into an envelope",
            "chips": ["`@Provides fun highway(): Route`", "A module builds what is not yours", "A library with no annotation"],
            "show": ["kids", "jan", "bus", "path", "map"],
            "beats": [
                {"say": "Each thing of the school has a label: how you get it. But the map is from a shop.",
                 "mark": ["map"], "move": [["jm", "kill", 4200]]},
                {"say": "So Janice puts it into an envelope, and she writes the label on the envelope.",
                 "mark": ["env"], "add": ["env"], "remove": ["map"], "move": [["je", "back", 1500]]},
                {"say": "When the bus asks for a road, the envelope answers. For the plan, it is one more name on the list.",
                 "mark": ["bus"], "move": [["jb", "req", 800, "back"], ["je", "req", 2300]]},
                {"say": "In the code, the envelope is a module, and a function in it has the word `@Provides`. The walk does not change.",
                 "voice": "In the code, the envelope is a module, and a function in it has the word provides. The walk does not change.",
                 "mark": ["jan"], "notes": [["left", "a module is an object: no build first", "plain"]]},
                {"say": "And in that envelope are two roads.",
                 "mark": ["env"], "set": {"env": {"maps": 2, "label": "2 roads"}}},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "Two roads need two names, or the plan stops",
            "chips": ["`@Named(\"highway\") Route`", "The name is a part of the key", "A typing error in a name"],
            "show": ["kids", "jan", "bus", "path", "env"],
            "set": {"env": {"maps": 2, "label": "2 roads"}},
            "beats": [
                {"say": "One is the highway, and one is the small road along the hills. Both are only a road in the plan.",
                 "mark": ["env"]},
                {"say": "Now the plan does not choose one. It says: this road comes two times, so give each one a name.",
                 "mark": ["jan"], "move": [["je", "kill", 900]], "notes": [["left", "Route is provided twice", "mint"]]},
                {"say": "The bus takes the highway. The parents, who come later, take the back roads.",
                 "mark": ["bus"], "move": [["je", "back", 700, "back"], ["jb", "req", 2200]], "notes": [["right", "highway 42 min, back roads 51", "plain"]]},
                {"say": "In the code, the name is a part of the question. If you write it with an error, nobody provides it, and the build says so.",
                 "mark": ["path"], "set": {"path": {"blank": False, "rows": ["highway", "back roads", ""]}}},
                {"say": "It is late. How many calls are left?",
                 "mark": ["kids"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "One evening shows all mistakes, and the morning is quiet",
            "chips": ["`logger.error(...)`, and go on", "All mistakes in one build", "An exception at the first one"],
            "show": ["kids", "jan", "bus", "path", "env"],
            "set": {"env": {"maps": 2, "label": "2 roads"}},
            "beats": [
                {"say": "A bad evening stops at the first problem. You repair it, start again, and find the next one.",
                 "mark": ["jan"]},
                {"say": "Janice writes each problem down, and then she makes the next call. At ten, she has a list with three lines.",
                 "mark": ["path"], "set": {"path": {"blank": False, "title": "3 errors", "rows": ["driver", "circle", "two roads"]}}, "move": [["jp", "req", 3700]], "notes": [["left", "one build: 3 errors", "mint"]]},
                {"say": "In the code, the error goes to the log, and the walk goes on. An exception stops all the rest.",
                 "mark": ["jan"]},
                {"say": "In the morning, Oswald opens the door, and the bus takes the highway. The first child shouts: the sea!",
                 "mark": ["bus"], "set": {"bus": {"kids": True}, "path": {"title": "calls", "rows": ["all ok", "", ""], "mark": "ok"}, "kids": {"people": 3}}, "move": [["kj", "req", 800]]},
                {"say": "In your code, which two things of one type have no name?",
                 "mark": ["env"]},
            ],
        },
    ],
}
