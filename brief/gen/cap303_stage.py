"""The stage of lesson cap3-03, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap3-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your olive oil press, at harvest, with a front door and a side door.
  The people      Miriam, a farmer of the village, and Wesley, a truck driver from a far town.
  The stake       the olives must go into the press today, and Wesley does not know the words of the village.
  The search      how can two people with two languages use one press, with the same rules?
  The first fix   a side door with no scale. A paper with a wrong weight comes through, and you pay for olives that do not exist.
  The turn        the side door gets a form in his words, and the form goes to the same scale as all the others.
  The return      the oil runs, and the two of them taste it at one table. Which door of your library has no check?

What each object is in code: the press is your library, Miriam is Kotlin code, Wesley is Java code, the plan on the wall is the block of the DSL, the
scale is the constructor of `Weight`, and the form at the side door is the facade.
Each number in the text below is a number of the lesson text.

How code is said: `on` is "on", `@DslMarker` is "D S L marker", `return` is "return", `@JvmName` is "J V M name".

The press is in the middle, Miriam is at the upper left and Wesley's truck is at the lower right. The plan or the scale is at the upper right, and the side door is at the lower left.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric olive oil press. A large wooden tub stands in the middle. A farmer with a cart is on one side, and a truck is on the other side. A plan hangs on a board.",
    "legend": [["olives", "req"], ["an answer or money", "back"], ["a problem", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "mir": {"kind": "FarmCart", "at": [-13, 0], "phone": [-9, 1], "name": "Miriam", "tag": "over", "opts": {"shirt": "green", "skin": "mid", "hair": "#3b2a20", "bun": True, "load": 3}},
        "press": {"kind": "GrapeTub", "at": [0, 0], "phone": [0, 0], "name": "Oil press", "opts": {"level": 1}},
        "wes": {"kind": "LoadTruck", "at": [13, 0], "phone": [9, -1], "name": "Wesley's truck", "opts": {"load": "box", "fill": 3}},
        "plan": {"kind": "ClipForm", "at": [0, 13], "phone": [-1, 9], "name": "Plan of the day", "tag": "over", "opts": {"main": ["wash", "press", "fill"]}},
        "scale": {"kind": "Scales", "at": [0, 13], "phone": [-1, 9], "name": "Scale", "tag": "over"},
        "side": {"kind": "FrontDoor", "at": [0, -13], "phone": [1, -9], "name": "Door", "tag": "over", "opts": {"open": True}},
        "desk": {"kind": "WorkTable", "at": [0, -13], "phone": [1, -9], "name": "Wesley's form", "opts": {"label": "form", "item": "papers", "shirt": "blue", "skin": "light", "hair": "#a5632f"}},
    },
    "links": {
        "mp": ["mir", "press"],
        "wp": ["wes", "press"],
        "pp": ["plan", "press", {"variant": "dashed"}],
        "sp": ["scale", "press"],
        "dp": ["side", "press"],
        "fp": ["desk", "press"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "The plan of the day starts all machines, or none",
            "chips": ["`subscriptions { on<...> { } }`", "Write first, and start at the end", "Three machines with no switch"],
            "show": ["mir", "press", "wes", "plan", "side"],
            "beats": [
                {"say": "It is harvest in your village, and Miriam brings the first olives. They must go into the press today.",
                 "mark": ["mir"], "move": [["mp", "req", 3000]]},
                {"say": "In the morning, you start the machines one by one. After the third, a key is missing.",
                 "mark": ["press"], "notes": [["left", "start at once: 4 handlers stay", "danger"]]},
                {"say": "Three machines run, and nobody is there. So now you write the plan first, and you start nothing.",
                 "mark": ["plan"], "set": {"plan": {"main": ["wash", "press", "key?"], "bad": 2}}},
                {"say": "If the plan is complete, one switch starts all of it. In the code, `on` only writes into a list.",
                 "voice": "If the plan is complete, one switch starts all of it. In the code, on only writes into a list.",
                 "mark": ["plan"], "set": {"plan": {"main": ["wash", "press", "fill"], "bad": None}}, "move": [["pp", "req", 700]], "notes": [["right", "a block that fails: 0 handlers", "mint"]]},
                {"say": "The plan has a smaller plan in it, and that is a trap.",
                 "mark": ["plan"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "A line in the small plan goes to the large plan by accident",
            "chips": ["`@DslMarker annotation class`", "The nearest builder only", "A line in the wrong group"],
            "show": ["mir", "press", "wes", "plan", "side"],
            "beats": [
                {"say": "On the large plan is a small one, for the washing. You write one more line on it.",
                 "mark": ["plan"], "set": {"plan": {"main": ["wash", "press", ""], "top": ["wash", "clock"]}}},
                {"say": "But the small plan has no place for it. So the pen goes to the large plan, and nobody tells you.",
                 "mark": ["plan"], "set": {"plan": {"main": ["wash", "clock", ""], "bad": 1}}, "notes": [["left", "load=1, and not 2", "danger"]]},
                {"say": "In the evening, one number is wrong, and no light was red.",
                 "mark": ["press"]},
                {"say": "In the code, each plan is a builder. With `@DslMarker`, a line goes to the nearest one, or the build stops.",
                 "voice": "In the code, each plan is a builder. With D S L marker, a line goes to the nearest one, or the build stops.",
                 "mark": ["plan"], "set": {"plan": {"main": ["wash", "press", ""], "bad": None}}, "notes": [["right", "with the marker: a compiler error", "mint"]]},
                {"say": "The press runs well. Then a truck from a far town stops.",
                 "mark": ["wes"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "Wesley sees the same house, and half of the doors have no name",
            "chips": ["`@JvmStatic`, `@JvmOverloads`", "Look at the class files", "Names that Java cannot write"],
            "show": ["mir", "press", "wes", "side", "plan"],
            "beats": [
                {"say": "Wesley wants oil from his olives too. But he does not know the words of the village.",
                 "mark": ["wes"], "move": [["wp", "req", 2300]]},
                {"say": "Miriam says only: the same as always. Wesley must say all five words.",
                 "mark": ["mir"], "move": [["mp", "req", 900]]},
                {"say": "One door has a sign that he cannot read. One door is not there at all for him.",
                 "mark": ["side"], "set": {"side": {"open": False}}, "notes": [["left", "4 normal lines, 0 compile", "danger"]]},
                {"say": "In the code, Miriam is Kotlin, and Wesley is Java. Java sees only the class files, with no default values.",
                 "mark": ["wes"], "notes": [["right", "an overload or an annotation for each", "mint"]]},
                {"say": "So walk around the house as he does, and hang up signs. But be careful with the side door.",
                 "mark": ["side"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "A side door with no scale pays for olives that do not exist",
            "chips": ["`JavaEvents.collected(id, grams)`", "The facade calls the constructor", "A fast door with no check"],
            "callout": ["next", "Rule", "Give Java plain values, and call the constructor."],
            "show": ["mir", "press", "wes", "scale", "desk"],
            "beats": [
                {"say": "At the front door, each bag goes over the scale. A weight below zero cannot come in.",
                 "mark": ["scale"], "move": [["sp", "req", 2300]]},
                {"say": "For Wesley, you open a fast side door with no scale. He reads a number from his paper, and you pay.",
                 "mark": ["wes"], "move": [["wp", "req", 1600], ["wp", "kill", 4300, "back"]], "notes": [["left", "@JvmName: -200 cents for -5,000 g", "danger"]]},
                {"say": "The number was below zero. So you paid for olives that do not exist.",
                 "mark": ["press"]},
                {"say": "Now he fills in a form with simple words, and the form goes to the same scale. In the code, that is a facade.",
                 "mark": ["desk"], "move": [["fp", "req", 2800]], "notes": [["right", "facade: the wrong weight is refused", "mint"]]},
                {"say": "The rules are the same. But can he speak as fast as Miriam?",
                 "mark": ["wes"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "Each language gets its own short words, for one press",
            "chips": ["`inline fun <reified E> on(...)`", "Two short forms, one function", "A `return` with no place to go"],
            "show": ["mir", "press", "wes", "plan", "desk"],
            "set": {"plan": {"main": ["press", "them", "go home"], "bad": 2}},
            "beats": [
                {"say": "Miriam says one word, and the press knows the rest. Wesley gets one short line on his form.",
                 "mark": ["mir"], "move": [["mp", "req", 900], ["fp", "req", 3500]]},
                {"say": "Behind the two, one person does the work. So a new rule is in one place.",
                 "mark": ["press"], "notes": [["left", "on(type, handler): one core", "mint"]]},
                {"say": "Miriam also leaves a note for the night: press them, and then go home. But she left hours ago.",
                 "mark": ["plan"], "move": [["pp", "kill", 3000]]},
                {"say": "In the code, that note is a lambda with a `return`. It runs later, so the word crossinline forbids it.",
                 "voice": "In the code, that note is a lambda with a return. It runs later, so the word crossinline forbids it.",
                 "mark": ["plan"], "notes": [["right", "crossinline: no return from outside", "mint"]]},
                {"say": "Then a colleague walks through the press, and he asks why.",
                 "mark": ["press"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "A colleague asks why, and you have an answer for each door",
            "chips": ["`Handler<in E>`, value classes", "A rule, or your own decision", "A choice with no reason"],
            "show": ["mir", "press", "wes", "plan", "desk"],
            "beats": [
                {"say": "Why is the second scale not at the side door? Some answers are short: the house has no other place for it.",
                 "mark": ["press"]},
                {"say": "Other answers are a decision. If most people come from far away, you make the side door the front door.",
                 "mark": ["desk"], "notes": [["left", "most callers are Java: use records", "sand"]]},
                {"say": "And one answer is honest. The book of old bags has no last page, and it must get one.",
                 "mark": ["plan"], "notes": [["right", "DropDuplicates: today, no limit", "sand"]]},
                {"say": "In the evening, the oil runs. Miriam and Wesley taste it with bread at one table.",
                 "mark": ["mir"], "set": {"press": {"level": 4}}},
                {"say": "In your library, which door has no check?",
                 "mark": ["desk"]},
            ],
        },
    ],
}
