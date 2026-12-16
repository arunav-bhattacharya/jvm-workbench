"""The stage of lesson mem-01: one story in four chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/mem-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your storage warehouse on a hill, with a hall, a desk and a room for plans.
  The people      Norma, who runs it, Liam, who packs the boxes, and the families of the village.
  The stake       a flood comes tonight, and the things of the families need a dry place.
  The search      the hall is full too early. Where does the space go?
  The first fix   a larger hall. Now each shelf number is two times as long, and the boxes grow with it.
  The turn        Norma looks at the label of one box. A smaller label gives space to all of them.
  The return      the last family is in. How many small objects does your program hold, and who counted them?

What each object is in code: the hall is the heap, a box is an object, its label is the header, the white filler is the gap, a shelf number is a
reference, the list on Norma's desk is a thread stack, the plans are the classes in metaspace.
Each number in the text below is a number of the lesson text.

How code is said: `new` is a word, metaspace is a word, "compact object headers" are words.

The plans, Norma and the box stand on one line. The hall is at the upper right, and the families are at the lower left.
"""

# "req" is a box on its way, "msg" is a shelf number, "kill" is a box that has no place

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric warehouse. A woman at a desk stands between a cabinet with plans and one large open box. "
           "A hall with rows of boxes is at the back, and a group of families waits at the front.",
    "legend": [["a box", "req"], ["a shelf number", "msg"], ["a box with no place", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "plans": {"kind": "PlanRoom", "at": [-13, 0], "phone": [-8, 0], "name": "Plans", "tag": "over"},
        "norma": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Norma", "opts": {"shirt": "yellow", "skin": "mid", "hair": "#8d8790", "glasses": True}},
        "box": {"kind": "BigBox", "at": [13, 0], "phone": [8, 0], "name": "One box", "opts": {"gap": True}},
        "hall": {"kind": "BoxHall", "at": [0, 13], "phone": [0, 8], "name": "Hall", "tag": "over", "opts": {"boxes": 8}},
        "families": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Families"},
    },
    "links": {
        "pn": ["plans", "norma"], "nh": ["norma", "hall"], "nb": ["norma", "box"], "fn": ["families", "norma"],
    },
    "steps": [
        {   # chapter 1, part 1: the areas of the process
            "part": 0,
            "title": "A flood comes tonight, and the families need a dry place",
            "chips": ["`-Xmx` limits only the heap", "The heap, the stacks, metaspace", "No room next to the heap"],
            "show": ["plans", "norma", "box", "hall", "families"],
            "beats": [
                {"say": "A flood comes tonight. The families bring their things to your warehouse, and Norma must find a place for them.",
                 "mark": ["families"], "move": [["fn", "req", 2200], ["fn", "req", 3000]]},
                {"say": "Each box goes to the hall. In the code, the hall is the heap, and each `new` puts one object there.",
                 "voice": "Each box goes to the hall. In the code, the hall is the heap, and each new object goes there.",
                 "mark": ["hall"], "move": [["nh", "req", 500], ["nh", "req", 1300]]},
                {"say": "On her desk, Norma has only a list of shelf numbers. The desk is the stack of a thread, and a number is a reference.",
                 "mark": ["norma"], "move": [["nh", "msg", 5200, "back"]]},
                {"say": "The plans are metaspace: one for each kind of box.",
                 "mark": ["plans"]},
                {"say": "So the warehouse is larger than its hall. And the hall fills fast.",
                 "mark": ["hall"], "set": {"hall": {"boxes": 12}}, "notes": [["left", "-Xmx256m, and the process has 417 MB", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the size of an object
            "part": 1,
            "title": "One small thing, and a box that is much larger",
            "chips": ["header + fields, then up to 8", "Each object has a label", "Many small objects"],
            "show": ["plans", "norma", "box", "hall", "families"],
            "set": {"hall": {"boxes": 12}},
            "beats": [
                {"say": "Liam packs the boxes, so Norma opens one of them. First she sees the label.",
                 "mark": ["box"], "move": [["nb", "msg", 2200]]},
                {"say": "In the code, the label is the header of the object. It has 12 bytes, also when the box is empty.",
                 "voice": "In the code, the label is the header of the object. It has twelve bytes, also when the box is empty.",
                 "mark": ["box"], "notes": [["left", "new Object(): 16 bytes, no field", "danger"]]},
                {"say": "Then come the things of the family: the fields. And then white paper, because each box must fill full shelf places of 8 bytes.",
                 "voice": "Then come the things of the family: the fields. And then white paper, because each box must fill full shelf places of eight bytes.",
                 "mark": ["box"], "notes": [["right", "a thumbnail: 12 + 22, then up to 40", "plain"]]},
                {"say": "For one box, that is nothing. For a list of small numbers, it is most of the hall.",
                 "mark": ["hall"], "set": {"hall": {"boxes": 16, "gaps": True, "full": True}}},
                {"say": "Norma has an easy answer: a larger hall.", "mark": ["norma"]},
            ],
        },
        {   # chapter 3, part 3: compressed references. The first fix that fails
            "part": 2,
            "title": "The larger hall is there, and the boxes grow",
            "chips": ["`-Xmx31g`, and not `-Xmx40g`", "A short number for each place", "A step at 32 GB"],
            "callout": ["warn", "Careful", "From a heap of 32 GB, each reference takes 8 bytes and not 4."],
            "show": ["plans", "norma", "box", "hall", "families"],
            "set": {"hall": {"boxes": 12, "gaps": True}},
            "beats": [
                {"say": "She opens the wall, and the hall is larger. But now the old short shelf numbers cannot reach the last shelves.",
                 "mark": ["hall"], "move": [["nh", "msg", 3800]]},
                {"say": "So each number must be two times as long, also in the boxes. They grow, and the hall is full again.",
                 "mark": ["hall"], "set": {"hall": {"boxes": 16, "full": True}}, "notes": [["left", "40 GB: 29% more heap, lists 24% larger", "danger"]]},
                {"say": "The families still wait in the rain, and the money is gone.",
                 "mark": ["families"], "move": [["fn", "kill", 600]]},
                {"say": "In the code, the step is at 32 GB. Under it, a reference has 4 bytes, and above it, it has 8.",
                 "voice": "In the code, the step is at thirty-two gigabytes. Under it, a reference has four bytes, and above it, it has eight.",
                 "mark": ["norma"], "notes": [["right", "stay under 32 GB: 4 bytes", "mint"]]},
                {"say": "So she closes the wall, and she looks at the label again.", "mark": ["box"]},
            ],
        },
        {   # chapter 4, part 4: compact object headers. The turn, and the return
            "part": 3,
            "title": "A smaller label on each box, and the last family is in",
            "chips": ["`-XX:+UseCompactObjectHeaders`", "The label shrinks from 12 to 8", "A library that counts bytes"],
            "show": ["plans", "norma", "box", "hall", "families"],
            "set": {"hall": {"boxes": 12, "gaps": True}},
            "beats": [
                {"say": "The label has two parts: notes, and the number of the plan. Norma writes the two on one small card.",
                 "mark": ["box", "plans"], "move": [["pn", "msg", 2400]]},
                {"say": "In the code, these are compact object headers. One flag makes the header 8 bytes.",
                 "voice": "In the code, these are compact object headers. One flag makes the header eight bytes.",
                 "mark": ["box"], "set": {"box": {"label": 8, "gap": False}}, "notes": [["left", "a thumbnail: from 40 to 32 bytes", "mint"]]},
                {"say": "Many boxes are smaller now. Some stay as they are, because a box always fills full shelf places.",
                 "mark": ["hall"], "set": {"hall": {"boxes": 16, "gaps": False, "small": True, "full": False}}, "notes": [["right", "a map with a million entries: 17% less", "mint"]]},
                {"say": "So it helps when you have many small objects, and it does little for one large array.",
                 "mark": ["norma"]},
                {"say": "Liam carries in the last box, and the rain can come. Which small objects fill the hall in your program?",
                 "mark": ["families"], "move": [["fn", "req", 300], ["nh", "req", 1800]]},
            ],
        },
    ],
}
