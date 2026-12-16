"""The stage of lesson fp-05: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/fp-05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your lost property office at a large station, one hour before a concert.
  The people      Isaac, who lost his violin, and Melvin and Joyce, who search the shelves.
  The stake       Isaac must play tonight, and his train leaves soon.
  The search      Melvin carries all things from the shelf to the desk, then he sorts them, then he looks.
  The first fix   he runs. It is still all the things.
  The turn        Joyce takes one thing, asks all her questions about it, and stops when the answer is yes.
  The return      Isaac has his violin, and he plays on the platform. Which chain in your code needs only the first one?

What each object is in code: the shelf is the source, Melvin is a chain on a `List`, Joyce is a sequence, the boxes from the trains are the pages of
a slow source, and the large scale is one operation such as `sumOf`.
Each number in the text below is a number of the lesson text.

How code is said: `asSequence` is "as sequence", `yield` is "yield", `sumOf` is "sum of".

Melvin or Joyce is in the middle, the shelf at the upper left, Isaac at the lower left, the heap, the boxes or the scale at the right.
"""

# "req" is a thing from the shelf, "heavy" is a load with all things, "ping" is a question

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric lost property office. A shelf full of lost things stands at the left side, and a person works at a table in the middle. "
           "A man waits in front for his violin. Boxes or a scale are at the right side.",
    "legend": [["one thing", "req"], ["a load with all things", "heavy"], ["a question", "ping"], ["a second search", "kill"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "shelf": {"kind": "FoundShelf", "at": [-13, 0], "phone": [-8, 0], "name": "Shelf", "tag": "over", "opts": {"find": True}},
        "melvin": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Melvin", "opts": {"shirt": "green", "skin": "light", "hair": "#8d8d93", "item": "none"}},
        "joyce": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Joyce", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "item": "none"}},
        "isaac": {"kind": "Person", "at": [0, -13], "phone": [1, -10], "name": "Isaac", "opts": {"shirt": "blue", "skin": "mid", "hair": "#3b2a20", "glasses": True, "face": "right"}},
        "heap": {"kind": "FoundShelf", "at": [13, 0], "phone": [7, 1], "name": "Sorted things", "opts": {"full": 0, "sign": "sorted"}},
        "boxes": {"kind": "Conveyor", "at": [13, 0], "phone": [8, 0], "name": "Boxes from trains"},
        "scale": {"kind": "CheeseTable", "at": [13, 0], "phone": [8, 0], "name": "Large scale", "opts": {"value": "0", "cheese": 0, "person": False, "knife": False}},
    },
    "links": {
        "sm": ["shelf", "melvin"],
        "mh": ["melvin", "heap"],
        "im": ["isaac", "melvin"],
        "sj": ["shelf", "joyce"],
        "ij": ["isaac", "joyce"],
        "bj": ["boxes", "joyce"],
        "js": ["joyce", "scale"],
    },
    "steps": [
        {   # chapter 1, part 1: a list chain
            "part": 0,
            "title": "Melvin carries all the things, and one violin is enough",
            "chips": ["`book.map { }.filter { }`", "Each step does all elements", "1,000,000 calls for one hit"],
            "show": ["shelf", "melvin", "isaac", "heap"],
            "beats": [
                {"say": "Isaac lost his violin in a train, and he plays tonight. He stands in your lost property office, and looks at the clock.",
                 "mark": ["isaac"]},
                {"say": "Melvin wants to do it well. He takes all things from the shelf and writes a note for each one.",
                 "mark": ["melvin"], "move": [["sm", "heavy", 1800]], "set": {"shelf": {"full": 0, "find": False}, "melvin": {"item": "papers"}}},
                {"say": "Then he puts all brown things on a second shelf. Only then he looks at the first one, the violin.",
                 "mark": ["heap"], "move": [["mh", "heavy", 600]], "set": {"heap": {"full": 1}}, "notes": [["left", "List chain: 1,000,000 calls", "danger"]]},
                {"say": "In the code, this is a chain on a list. Each step does its work for all elements.",
                 "mark": ["melvin"], "notes": [["right", "necessary: 518 calls", "plain"]]},
                {"say": "How does Joyce do it?", "mark": ["isaac"]},
            ],
        },
        {   # chapter 2, part 2: a sequence
            "part": 1,
            "title": "Joyce takes one thing, asks all her questions, and stops",
            "chips": ["`book.asSequence()`", "One element through all steps", "A sort needs all of them"],
            "show": ["shelf", "joyce", "isaac", "boxes"],
            "beats": [
                {"say": "She takes one thing from the shelf. It is not brown, so she puts it back, and takes the next one.",
                 "mark": ["joyce"], "move": [["sj", "req", 200], ["sj", "kill", 2200, "back"], ["sj", "req", 4000]]},
                {"say": "The violin is brown, so she stops. The other things stay where they are.",
                 "mark": ["joyce"], "set": {"joyce": {"item": "violin"}, "shelf": {"find": False}}, "move": [["sj", "req", 100]], "notes": [["left", "Sequence chain: 518 calls", "mint"]]},
                {"say": "In the code, the function `asSequence` makes a plan. Nothing runs until somebody asks for a result, such as the first one.",
                 "voice": "In the code, the function as sequence makes a plan. Nothing runs until somebody asks for a result, such as the first one.",
                 "mark": ["joyce"]},
                {"say": "One question spoils it: which thing is the smallest? For that, she must hold each one in her hand.",
                 "mark": ["shelf"], "notes": [["right", "sortedBy: it reads all 1,000,000", "danger"]]},
                {"say": "And what if the things are not on the shelf yet?", "mark": ["isaac"]},
            ],
        },
        {   # chapter 3, part 3: sequence { }
            "part": 2,
            "title": "The next box comes only when she asks for it",
            "chips": ["`sequence { yieldAll(page) }`", "The block waits at each yield", "A source with no end"],
            "show": ["shelf", "joyce", "isaac", "boxes"],
            "set": {"shelf": {"full": 1, "find": False}},
            "beats": [
                {"say": "Each train brings a box, and somebody must drive to the platform for it. That is slow.", "mark": ["boxes"]},
                {"say": "So Joyce orders one box. Only when it is empty, she orders the next one.",
                 "mark": ["joyce"], "move": [["bj", "ping", 200, "back"], ["bj", "req", 1300], ["bj", "ping", 3200, "back"], ["bj", "req", 4300]]},
                {"say": "The violin is in the second box, so nobody drives for the third.", "mark": ["joyce"], "set": {"joyce": {"item": "violin"}},
                 "notes": [["right", "two pages fetched, and no third one", "mint"]]},
                {"say": "In the code, a `sequence` block makes the elements. At each `yield` it stops, and it goes on when you ask again.",
                 "voice": "In the code, a sequence block makes the elements. At each yield it stops, and it goes on when you ask again.", "mark": ["boxes"]},
                {"say": "It needs no second thread. But a block with no end stops only if you stop, and then your boss calls.",
                 "mark": ["joyce"], "notes": [["left", "no takeIf and no take: no end", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: the second read
            "part": 3,
            "title": "Your boss asks a second question, and she starts again",
            "chips": ["`weights.sum()`, then `count()`", "Each read runs the chain again", "A service that you pay twice"],
            "show": ["shelf", "joyce", "isaac", "scale"],
            "set": {"shelf": {"find": False}},
            "beats": [
                {"say": "He wants the weight of all things. Joyce weighs one after the other, and tells him.",
                 "mark": ["scale"], "set": {"scale": {"value": "sum"}}, "move": [["sj", "req", 1800], ["js", "req", 3000]]},
                {"say": "Then he asks how many there are. She did not write it down, so she weighs all of them again.",
                 "mark": ["joyce"], "set": {"scale": {"value": "count"}}, "move": [["sj", "kill", 2600], ["js", "kill", 3800]], "notes": [["left", "sum and count: six weigh lines for three", "danger"]]},
                {"say": "In the code, a sequence is a plan, and not a tray with results. Each question runs the plan from the start.",
                 "mark": ["joyce"]},
                {"say": "A Java stream permits only one question. If you need the result two times, put it in a list.",
                 "mark": ["scale"], "notes": [["right", "Java: IllegalStateException", "plain"]]},
                {"say": "For the weight of all, is she the right person at all?", "mark": ["isaac"]},
            ],
        },
        {   # chapter 5, part 5: one operation, and the return
            "part": 4,
            "title": "For the weight of all things, use one large scale",
            "chips": ["`batches.sumOf { it.grams }`", "One loop and no list", "A sequence that never stops early"],
            "callout": ["next", "Rule", "First look for one operation. Take a sequence only if the end can stop early, or if an element is slow to make."],
            "show": ["shelf", "joyce", "isaac", "scale"],
            "set": {"shelf": {"find": False}},
            "beats": [
                {"say": "No. Nobody can stop early here, because each thing counts.", "mark": ["scale"]},
                {"say": "So you roll the full shelf onto one large scale, and you read one number.",
                 "mark": ["scale"], "set": {"scale": {"value": "all"}}, "move": [["js", "heavy", 900]], "notes": [["right", "sumOf: 24 bytes, under one ms", "mint"]]},
                {"say": "In the code, this is `sumOf`. A list chain makes two new lists for the same answer, and a sequence makes objects.",
                 "voice": "In the code, this is sum of. A list chain makes two new lists for the same answer, and a sequence makes objects.",
                 "mark": ["joyce"], "notes": [["left", "filter, map, sum: 26,524,512 bytes", "danger"]]},
                {"say": "Isaac has his violin, and his train is late. So he plays on the platform, and nobody looks at the clock.",
                 "mark": ["isaac"], "set": {"joyce": {"item": "violin"}}, "move": [["ij", "req", 800, "back"]]},
                {"say": "In your code, which chain on a list needs only the first hit?", "mark": ["shelf"]},
            ],
        },
    ],
}
