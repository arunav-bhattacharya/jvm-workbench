"""The stage of lesson co-07: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the attic of your grandmother's house, under the roof.
  The people      Sally, who reads an old diary to the others, and Luke, who types. Betty checks each line. You lead the work.
  The stake       your grandmother has her birthday on Sunday, and her lost diary must be a clean book on that day.
  The search      the work is too slow. Which of the two people makes it slow?
  The first fix   a shelf between Sally and Luke, so Sally can read ahead. She does, and the book is not ready one minute sooner.
  The turn        the position of a step decides what it moves and what it catches, so each step gets its correct place.
  The return      Sunday: the book is ready, and a second reader starts again at the top. Which flow in your code runs two times?

What each object is in code: the diary is the source, Sally is the body of `flow { }`, a line is a value, Betty is `filter` and
`map`, Luke is the collector, the shelf is the buffer of `flowOn`, and the lamp is `onCompletion`. Each number in the text below is a
number of the lesson text.

How code is said: `flow { }` is "flow", `emit` is "emit", `flowOn` is "flow on", `withContext` is "with context", `catch` is
"catch", `onCompletion` is "on completion", `take(3)` is "take", ms is "milliseconds".

The line of work goes from the upper left to the lower right: the diary or Sally, the step in the middle, and Luke.
"""

# "req" is a line of the diary, "back" is a line that went through a step, "ping" is a wait, "kill" is a failure

SALLY = {"shirt": "orange", "skin": "light", "hair": "#a5632f", "bun": True, "face": "right"}
LUKE = {"shirt": "blue", "skin": "deep", "hair": "#1f1a17", "face": "left", "lines": 0}
BETTY = {"shirt": "green", "skin": "mid", "hair": "#2a211b", "glasses": True, "face": "left", "sign": "Check"}
YOU = {"shirt": "yellow", "skin": "light", "hair": "#5a3a24", "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric attic. An old diary lies at the upper left, and Sally stands in the middle. Luke sits behind a typewriter at "
           "the lower right.",
    "legend": [["a line", "req"], ["a checked line", "back"], ["a wait", "ping"], ["a failure", "kill"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {
        "left": {"wide": [-196, -170], "phone": [0, -178]},
        "right": {"wide": [196, -170], "phone": [0, -147]},
        "low": {"wide": [0, 190], "phone": [0, 176]},
    },
    "things": {
        "diary": {"kind": "Ledger", "at": [-13, 0], "phone": [-8, 0], "name": "Diary", "tag": "over", "opts": {"rows": 12}},
        "sally": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Sally", "opts": SALLY},
        "luke": {"kind": "Typist", "at": [13, 0], "phone": [8, 0], "name": "Luke", "opts": LUKE},
        "betty1": {"kind": "Typist", "at": [0, -13], "phone": [0, -8], "name": "Betty", "opts": dict(SALLY, shirt="green", skin="mid", hair="#2a211b", bun=False, glasses=True, lines=0)},
        "reader": {"kind": "CountTable", "at": [-13, 0], "phone": [-8, 0], "name": "Sally", "opts": dict(SALLY, stack=[4, 3], work=True)},
        "betty": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Betty", "opts": BETTY},
        "shelf": {"kind": "LetterTray", "at": [0, 0], "phone": [0, 0], "name": "Shelf of 64", "opts": {"letters": 0}},
        "lamp": {"kind": "FloorLamp", "at": [0, 13], "phone": [0, 8], "name": "Strong lamp", "tag": "over"},
        "you": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "You", "opts": YOU},
    },
    "links": {
        "ds": ["diary", "sally"], "sl": ["sally", "luke"], "sb": ["sally", "betty1"],
        "rb": ["reader", "betty"], "bl": ["betty", "luke"],
        "rs": ["reader", "shelf"], "hl": ["shelf", "luke"],
        "yc": ["you", "shelf", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: a cold flow
            "part": 0,
            "title": "Sally reads the diary from the top for each listener",
            "chips": ["`flow { emit(item) }`", "A run for each collector", "Each run asks the source again"],
            "show": ["diary", "sally", "luke"],
            "set": {"sally": {"hold": "none"}},
            "beats": [
                {"say": "Under the roof of your grandmother's house, you find her lost diary. Her birthday is on Sunday, and she must get it as a clean book.",
                 "mark": ["diary"]},
                {"say": "Sally can read it. But she says nothing, because nobody listens.",
                 "mark": ["sally"],
                 "notes": [["left", "built; nothing fetched yet", "plain"]]},
                {"say": "Then Luke sits down to type, and Sally starts on page one. In the code, Sally is a flow, and Luke is its collector.",
                 "mark": ["luke"], "set": {"luke": {"lines": 3}}, "move": [["ds", "req", 1200], ["sl", "req", 2400]],
                 "notes": [["right", "first collect: 3 pages", "plain"]]},
                {"say": "Betty wants a copy too. Sally goes back to the top, and reads it all again.",
                 "mark": ["betty1"], "add": ["betty1"], "move": [["ds", "req", 1500], ["sb", "req", 2700]],
                 "notes": [["low", "second collect: 3 pages again", "sand"]]},
                {"say": "That is a cold flow. So you keep one typist.", "mark": ["sally"], "remove": ["betty1"], "notes": [["low", "a cold flow shares nothing", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: emit waits
            "part": 1,
            "title": "Sally says one line, and then she waits for Luke",
            "chips": ["`emit(item)`", "The two take turns", "Their times add up"],
            "show": ["diary", "sally", "luke"],
            "set": {"luke": {"lines": 0}},
            "beats": [
                {"say": "Sally reads one line. Then she is silent, until Luke types the last word.",
                 "mark": ["sally"], "set": {"luke": {"lines": 1}}, "move": [["sl", "req", 500], ["sl", "ping", 2400]],
                 "notes": [["right", "emit returned after 126 ms", "plain"]]},
                {"say": "Nobody gave her that rule. In the code, `emit` returns only when the collector is done with the value.",
                 "voice": "Nobody gave her that rule. In the code, emit returns only when the collector is done with the value.",
                 "mark": ["sally"]},
                {"say": "So Luke never gets too many lines, and you write no code for it.",
                 "mark": ["luke"], "set": {"luke": {"lines": 2}}, "move": [["sl", "req", 600]]},
                {"say": "And if Luke needs only two lines, Sally closes the book. She does not read the third line.",
                 "mark": ["diary"],
                 "notes": [["low", "take(2): the producer made 2 of 3 items", "mint"]]},
                {"say": "It is calm, but while Luke types, Sally does nothing. And some lines are not good for the book.",
                 "mark": ["luke"]},
            ],
        },
        {   # chapter 3, part 3: operators
            "part": 2,
            "title": "Betty checks one line, and Luke types it before the next one",
            "chips": ["`.filter { }.map { }`", "One value goes through all steps", "No terminal operator, no run"],
            "show": ["reader", "betty", "luke"],
            "set": {"luke": {"lines": 0}},
            "beats": [
                {"say": "So Betty sits down between them. She stops a bad line, and she writes a good one in clean words.",
                 "mark": ["betty"],
                 "notes": [["left", "filter, then map", "sand"]]},
                {"say": "The first line is good. It goes through the two steps, and Luke types it.",
                 "mark": ["luke"], "set": {"luke": {"lines": 1}}, "move": [["rb", "req", 300], ["bl", "back", 2200]]},
                {"say": "Only then does Sally read the second line. That one is a mistake, and it stops at Betty.",
                 "mark": ["betty"], "move": [["rb", "kill", 1500]],
                 "notes": [["low", "emit -40: it stopped at the filter", "danger"]]},
                {"say": "So no pile grows on Betty's table. In the code, one coroutine does all the steps, one value after the other.",
                 "mark": ["betty"],
                 "notes": [["low", "one value, all the steps", "mint"]]},
                {"say": "But Sunday comes near, and Sally now finds pages that she can hardly read.", "mark": ["reader"]},
            ],
        },
        {   # chapter 4, part 4: flowOn
            "part": 3,
            "title": "Sally moves to the reading room, and Luke stays at his table",
            "chips": ["`.flowOn(Dispatchers.IO)`", "It moves the steps above it", "`emit` inside `withContext`"],
            "show": ["reader", "betty", "luke", "lamp"],
            "set": {"luke": {"lines": 1}, "lamp": {"on": False}},
            "beats": [
                {"say": "The ink is pale. Sally looks and looks at the page, and everybody stops with her.",
                 "mark": ["reader"],
                 "notes": [["left", "readLine() blocks", "danger"]]},
                {"say": "She takes the page to the room with the strong lamp, and calls each line through the wall. Luke cannot work like that.",
                 "mark": ["lamp"], "set": {"lamp": {"on": True}}, "move": [["rb", "kill", 4200]],
                 "notes": [["low", "Flow invariant is violated", "danger"]]},
                {"say": "So you draw a line on the floor: `flowOn`. The work before the line goes to the other room.",
                 "voice": "So you draw a line on the floor: flow on. The work before the line goes to the other room.",
                 "mark": ["reader"], "move": [["rb", "req", 3800]],
                 "notes": [["left", "read, parse: on a worker thread", "mint"], ["low", "format, save: on main", "mint"]]},
                {"say": "The work after the line stays here. Luke never moves, because the collector keeps its own thread.",
                 "mark": ["betty", "luke"], "set": {"luke": {"lines": 2}}, "move": [["bl", "back", 1800]]},
                {"say": "Two rooms, two people at work: now it must be faster.", "mark": ["luke"]},
            ],
        },
        {   # chapter 5, part 5: the buffer, the first fix that fails
            "part": 4,
            "title": "Sally fills a shelf with lines, and the book is not faster",
            "chips": ["`flowOn` adds a buffer", "The source runs ahead", "A buffer does not speed up a save"],
            "show": ["reader", "shelf", "luke"],
            "beats": [
                {"say": "At the door between the rooms, you put a shelf. It has a place for 64 lines.",
                 "voice": "At the door between the rooms, you put a shelf. It has a place for sixty-four lines.",
                 "mark": ["shelf"]},
                {"say": "Now Sally waits for nobody. When Luke types his first line, she is at line 66.",
                 "voice": "Now Sally waits for nobody. When Luke types his first line, she is at line sixty-six.",
                 "mark": ["reader"], "set": {"shelf": {"letters": 3}, "luke": {"lines": 1}}, "move": [["rs", "req", 400], ["rs", "req", 900], ["rs", "req", 1400], ["hl", "req", 2600]],
                 "notes": [["left", "saved line 1: the reader read 66", "plain"]]},
                {"say": "Then the shelf is full, and she waits again. The book takes the same time as before.",
                 "mark": ["shelf"], "move": [["rs", "ping", 800]],
                 "notes": [["low", "200 lines: 2645 ms, and then 2747 ms", "danger"]]},
                {"say": "Luke is the slow side, and a full shelf does not make his fingers faster.",
                 "mark": ["luke"]},
                {"say": "It is good that you find that out before Sunday. Then Sally shouts from the other room.", "mark": ["reader"]},
            ],
        },
        {   # chapter 6, part 6: catch
            "part": 5,
            "title": "A page is torn, and you catch only what falls from above",
            "chips": ["`.catch { emit(Aborted) }`", "It sees only the steps above it", "The collector fails below it"],
            "callout": ["warn", "Rule", "Put `catch` below the steps that can fail."],
            "show": ["reader", "shelf", "luke", "you"],
            "set": {"shelf": {"name": "catch", "letters": 1}, "luke": {"lines": 2}},
            "beats": [
                {"say": "A page is torn after two lines. You stand by the shelf, and you catch the bad news before Luke gets it.",
                 "mark": ["you"], "move": [["rs", "kill", 600], ["yc", "ping", 3000]],
                 "notes": [["left", "IOException after 2 values", "danger"]]},
                {"say": "You give Luke one last line, the end is missing, and he finishes the page in peace.",
                 "mark": ["luke"], "set": {"luke": {"lines": 3}}, "move": [["hl", "back", 800]],
                 "notes": [["low", "collect ABORTED, and a normal return", "mint"]]},
                {"say": "Then Luke's own paper tears. You do not catch that, because he works below you.",
                 "mark": ["luke"], "set": {"luke": {"torn": True, "lines": 2}}, "move": [["hl", "kill", 500, "back"]],
                 "notes": [["low", "the caller got the exception", "danger"]]},
                {"say": "If you must catch that too, the typing must come before you. In the code, the save moves into `onEach`, above `catch`.",
                 "voice": "If you must catch that too, the typing must come before you. In the code, the save moves into on each, above catch.",
                 "mark": ["you"], "set": {"luke": {"torn": False, "lines": 3}}},
                {"say": "One small thing is left: who turns off the lamp?", "mark": ["you"]},
            ],
        },
        {   # chapter 7, part 7: onCompletion, and the return
            "part": 6,
            "title": "The lamp goes off at each end, good or bad",
            "chips": ["`.onCompletion { cause -> }`", "One call for each type of end", "`retry` starts at the top"],
            "show": ["reader", "shelf", "luke", "lamp"],
            "set": {"shelf": {"name": "Shelf", "letters": 2}, "luke": {"lines": 3}},
            "beats": [
                {"say": "The work can end in many ways: the last page, a torn page, or an early stop.",
                 "mark": ["reader"],
                 "notes": [["left", "five ends, one onCompletion", "plain"]]},
                {"say": "The lamp goes off after each of them. In the code, that is `onCompletion`, and it gets the cause.",
                 "voice": "The lamp goes off after each of them. In the code, that is on completion, and it gets the cause.",
                 "mark": ["lamp"], "set": {"lamp": {"on": False}, "shelf": {"letters": 0}},
                 "notes": [["low", "a normal end: cause = null", "mint"]]},
                {"say": "It repairs nothing. If you try again, Sally starts at the top, and Luke gets the first line two times.",
                 "mark": ["luke"], "move": [["rs", "req", 2600], ["hl", "req", 4200]],
                 "notes": [["low", "retry(1): value 1 came two times", "danger"]]},
                {"say": "On Sunday, grandmother holds the clean book. She asks Sally to read it to her too.",
                 "mark": ["diary"], "remove": ["reader", "shelf", "lamp"], "add": ["diary", "sally"], "set": {"luke": {"lines": 4}},
                 "notes": [["left", "a new collector", "plain"], ["low", "a new run, from the top", "mint"]]},
                {"say": "So Sally starts again on page one. Which flow in your code does its work two times?",
                 "mark": ["sally"], "move": [["ds", "req", 600]]},
            ],
        },
    ],
}
