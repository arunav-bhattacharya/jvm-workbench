"""The stage of lesson cap5-01, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap5-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the kitchen of your old house, on the evening before your family moves.
  The people      Grant, your uncle with the truck, and Felicity, your sister, who packs.
  The stake       tomorrow at seven, the crew is in the street, and the new tenant waits for the house.
  The search      who needs whom, and what comes first?
  The first fix   a plan in the order in which you think of things. The driver is above the route, and the plan does not work.
  The turn        you ask from the top, and you write from the bottom. Each line stands under all that it needs.
  The return      in the evening the plan shows that a driver is missing, and you call Grant. Which mistake does your program find only in the morning?

What each object is in code: you at the table are the processor, a card is a factory, the sheet is the generated component, the truck is a
singleton, and a tape roll is a new object for each request.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", `@Inject` is "inject", `@Singleton` is "singleton", `null` is "null".

The kitchen table is in the middle, Felicity is at the upper left, and the truck is at the lower right. The sheet is at the upper right, and the boxes are at the lower left.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen on the evening before a move. A person at a table with papers is in the middle. A sister stands on one side, a truck is on the other side, and a parcel is in front.",
    "legend": [["a question", "req"], ["an answer or a new line", "mine"], ["a problem", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "fel": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Felicity", "tag": "over", "opts": {"shirt": "pink", "skin": "light", "hair": "#a5632f", "bun": True, "face": "right"}},
        "you": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "You", "opts": {"label": "plan", "item": "papers", "shirt": "blue", "skin": "light", "hair": "#3b2a20"}},
        "truck": {"kind": "LoadTruck", "at": [13, 0], "phone": [9, -1], "name": "Grant's truck", "opts": {"load": "box", "fill": 2}},
        "sheet": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 9], "name": "Sheet for tomorrow", "tag": "over", "opts": {"title": "plan", "blank": True}},
        "box": {"kind": "Parcel", "at": [0, -13], "phone": [1, -9], "name": "Boxes and tape", "opts": {"label": "toys"}},
    },
    "links": {
        "fy": ["fel", "you"],
        "yt": ["you", "truck"],
        "ys": ["you", "sheet"],
        "by": ["box", "you", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "One truck for all, and a new tape roll for each packer",
            "chips": ["`@Inject`, `@Singleton`, `@Component`", "The constructor says the needs", "Two trucks by accident"],
            "show": ["fel", "you", "truck", "sheet", "box"],
            "beats": [
                {"say": "Tomorrow your family moves. This evening, you sit at the kitchen table, and you write the plan on one sheet.",
                 "mark": ["you"], "move": [["ys", "req", 3300]]},
                {"say": "Uncle Grant's truck needs a driver, and the driver needs the route. One truck is sufficient for all.",
                 "mark": ["truck"], "move": [["yt", "req", 1500]]},
                {"say": "Felicity packs, and each packer needs a tape roll of her own. If two share one, somebody always waits.",
                 "mark": ["fel"], "move": [["by", "mine", 2300]], "notes": [["left", "tape rolls made: 2", "plain"]]},
                {"say": "In the code, each class says in its constructor what it needs. The truck has the word `@Singleton`, and the tape has not.",
                 "voice": "In the code, each class says in its constructor what it needs. The truck has the word singleton, and the tape has not.",
                 "mark": ["you"], "notes": [["right", "one truck for the whole day: true", "mint"]]},
                {"say": "And how do you get one driver?",
                 "mark": ["truck"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "You write one small card for each person and each thing",
            "chips": ["`DriverFactory.create(route)`", "One class, one factory", "A card that makes nothing alone"],
            "show": ["fel", "you", "truck", "sheet", "box"],
            "beats": [
                {"say": "You write a card for each of them. The card of the driver says: give me a route, and I give you a driver.",
                 "mark": ["you"], "move": [["ys", "mine", 3800]]},
                {"say": "Nothing more is on it. Where the route comes from is not its problem.",
                 "mark": ["sheet"], "set": {"sheet": {"blank": False, "title": "driver", "rows": ["needs:", "route", ""]}}},
                {"say": "For a person who does not open the door, you cannot write a card. You note it at once.",
                 "mark": ["fel"], "notes": [["left", "a private constructor: refused", "sand"]]},
                {"say": "In the code, the card is a factory. A processor writes it in the build, from the constructor.",
                 "mark": ["you"], "notes": [["right", "7 classes: 7 factories", "mint"]]},
                {"say": "Seven cards are on the table. Which one do you use first?",
                 "mark": ["box"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "You ask from the top, and you write from the bottom",
            "chips": ["`visit(dependency); plan.add(b)`", "The deepest need is line one", "A name that comes two times"],
            "show": ["fel", "you", "truck", "sheet", "box"],
            "beats": [
                {"say": "You start with the full day, and you ask what it needs. It needs the crew, and the crew needs the truck.",
                 "mark": ["you"], "move": [["yt", "req", 3600]]},
                {"say": "The truck needs the driver, and the driver needs the route. The route needs nothing.",
                 "mark": ["truck"], "move": [["yt", "mine", 4200]]},
                {"say": "So you write the route on line one. On the way back, you write the driver, then the truck, and the day is last.",
                 "mark": ["sheet"], "set": {"sheet": {"blank": False, "title": "plan", "rows": ["1 route", "2 driver", "3 truck"]}}, "move": [["ys", "mine", 1600]], "notes": [["left", "7 lines, and the day is last", "mint"]]},
                {"say": "In the code, this walk is a depth-first walk, and the sheet is the component. It is a normal file that you can read.",
                 "mark": ["sheet"]},
                {"say": "Is the order so important?",
                 "mark": ["fel"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "A line can read only what is above it",
            "chips": ["`val driver = Driver(route)`", "The compiler reads from the top", "A function that hides the order"],
            "show": ["fel", "you", "truck", "sheet", "box"],
            "beats": [
                {"say": "Felicity writes her own plan. The driver is on line one, and the route is on line two.",
                 "mark": ["fel"], "set": {"sheet": {"blank": False, "title": "plan", "rows": ["1 driver", "2 route", "3 truck"], "mark": "bad"}}, "move": [["fy", "req", 1800]]},
                {"say": "At seven, the driver asks: where do I go? The compiler sees that, and it stops the build.",
                 "mark": ["sheet"], "notes": [["left", "Variable 'route' must be initialized", "mint"]]},
                {"say": "But she can hide it: ask me in the morning. Then nobody sees the problem before the driver stands there.",
                 "mark": ["truck"], "move": [["yt", "kill", 4300]], "notes": [["right", "through a function: null at run time", "danger"]]},
                {"say": "In the code, the order of the walk is also the order of the lines. So keep it.",
                 "mark": ["you"], "set": {"sheet": {"rows": ["1 route", "2 driver", "3 truck"], "mark": "ok"}}},
                {"say": "At nine, your mother changes something.",
                 "mark": ["fel"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "One change in a card, and not all cards are new",
            "chips": ["`Dependencies(true, file)`", "Each output names its sources", "A source that you forget"],
            "show": ["fel", "you", "truck", "sheet", "box"],
            "beats": [
                {"say": "The driver must also bring a ladder. Do you write all seven cards again?",
                 "mark": ["you"], "set": {"sheet": {"blank": False, "title": "driver", "rows": ["needs:", "route", "ladder"]}}},
                {"say": "No, only the card of the driver, and the cards that look at him. The card for the tape stays.",
                 "mark": ["box"], "notes": [["left", "5 files read, 4 factories written", "plain"]]},
                {"say": "The sheet is different. Each change can add a line to it, so you write it again each time.",
                 "mark": ["sheet"], "set": {"sheet": {"title": "plan", "rows": ["1 route", "2 driver", "3 truck"]}}, "move": [["ys", "mine", 3500]], "notes": [["right", "the component: each time", "sand"]]},
                {"say": "In the code, you tell KSP where each file comes from. If a new file can change the output, say that too.",
                 "voice": "In the code, you tell K S P where each file comes from. If a new file can change the output, say that too.",
                 "mark": ["you"]},
                {"say": "It is ten o'clock. One last look at the sheet.",
                 "mark": ["sheet"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "In the evening you see that nobody drives",
            "chips": ["`logger.error(message, parameter)`", "The build finds the hole", "A mistake at seven in the morning"],
            "callout": ["next", "Rule", "Let the build find a missing class."],
            "show": ["fel", "you", "truck", "sheet", "box"],
            "beats": [
                {"say": "You read the sheet from the top, and you stop. The truck needs a driver, and nobody said that he comes.",
                 "mark": ["sheet"], "set": {"sheet": {"blank": False, "title": "plan", "rows": ["1 route", "driver?", "3 truck"], "mark": "bad"}}, "notes": [["left", "Truck needs Driver: nobody provides it", "mint"]]},
                {"say": "With no sheet, you see that in the street, with the crew around you.",
                 "mark": ["truck"], "notes": [["right", "no check: found at run time", "danger"]]},
                {"say": "Now it is only a telephone call. Uncle Grant laughs, and he says yes.",
                 "mark": ["truck"], "move": [["yt", "req", 600], ["yt", "mine", 2600, "back"]]},
                {"say": "In the code, the build finds the missing class, and gives the line. The price: in the morning, the plan cannot change.",
                 "mark": ["you"], "set": {"sheet": {"rows": ["1 route", "2 driver", "3 truck"], "mark": "ok"}}},
                {"say": "Which mistake does your program find only when it starts?",
                 "mark": ["fel"]},
            ],
        },
    ],
}
