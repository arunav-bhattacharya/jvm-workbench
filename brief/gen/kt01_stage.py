"""The stage of lesson kt-01: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/kt-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the hall of your town choir, on the day of the big concert, with one master book on a table at the back.
  The people      Gloria, who sings the solo, and Edgar, who plays the organ. You lead the choir.
  The stake       at each refrain, Gloria walks to the book, and the quiet hall hears her shoes.
  The search      what does each walk need? A slip with her own line, and the way to the book and back.
  The first fix   a full copy in her folder. It works, until you correct the master book and her folder has the old note.
  The turn        a copy with a few lines only: start, her own line, end. For the rest, she nods to Edgar.
  The return      the concert starts, Gloria stands still, and nobody hears a shoe. Which inline function in your code is long?

What each object is in code: Gloria is a caller, the master book is the function, her own line is the lambda, the slip is the lambda object,
the folder is the code of the caller, the notice board is a list of listeners, the boy in the tower is a different thread, and Edgar is the
helper with `@PublishedApi internal`.
Each number in the text below is a number of the lesson text.

How code is said: JIT is "J I T", `return@forEach` is "return at for each", `@PublishedApi` is "published A P I".

Gloria is in the middle. The master book is at the upper left, the hall in front of her at the lower left, and the place that a chapter needs
is at the upper right.
"""

# "req" is a walk to the book, "mine" is a line of the song that goes to a paper, "ping" is a sound, "kill" is a wrong note or a stop

GLORIA = {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric concert hall. A singer stands behind a music stand in the middle. One large book lies on a table at the back, "
           "and people listen in front of her. An organ or a notice board stands at the right side.",
    "legend": [["a walk to the book", "req"], ["a line of the song", "mine"], ["a sound", "ping"], ["a stop, or a wrong note", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "book": {"kind": "MasterBook", "at": [-13, 0], "phone": [-8, 0], "name": "Master book"},
        "gloria": {"kind": "SongStand", "at": [0, 0], "phone": [0, 0], "name": "Gloria", "opts": GLORIA},
        "hall": {"kind": "Crowd", "at": [0, -13], "phone": [0, -9], "name": "The hall", "opts": {"people": 5}},
        "edgar": {"kind": "PipeOrgan", "at": [0, 13], "phone": [0, 8], "name": "Edgar", "tag": "over"},
        "board": {"kind": "WallBoard", "at": [0, 13], "phone": [0, 8], "name": "Notice board", "tag": "over", "opts": {"rows": ["", ""]}},
        "boy": {"kind": "Visitor", "at": [0, 13], "phone": [0, 8], "name": "Boy in the tower", "tag": "over",
                "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "face": "left", "cap": "#4f8fd0"}},
        "clock": {"kind": "Stopwatch", "at": [13, 0], "phone": [8, 0], "name": "Your clock"},
        "choir": {"kind": "Crowd", "at": [13, 0], "phone": [8, 0], "name": "The choir", "opts": {"people": 4, "from": 3}},
    },
    "links": {
        "gb": ["gloria", "book"],
        "gh": ["gloria", "hall"],
        "ge": ["gloria", "edgar"],
        "gn": ["gloria", "board"],
        "gt": ["gloria", "boy"],
    },
    "steps": [
        {   # chapter 1, part 1: what inline does
            "part": 0,
            "title": "Gloria walks to the book, and the hall hears her shoes",
            "chips": ["`inline fun timed(block)`", "The compiler makes a copy", "More code in each caller"],
            "show": ["book", "gloria", "hall", "edgar"],
            "set": {"gloria": {"rows": ["old", "old"], "slip": True}},
            "beats": [
                {"say": "Tonight is the big concert of your choir, and Gloria sings the solo. Each refrain is in one master book, at the back.",
                 "mark": ["gloria"], "set": {"gloria": {"sing": True}}},
                {"say": "So at each refrain, she walks there. She takes a slip, the lambda object, because one line is her own.",
                 "mark": ["book"], "set": {"gloria": {"sing": False}}, "move": [["gb", "req", 700], ["gb", "mine", 3200]]},
                {"say": "The hall hears her shoes.", "mark": ["hall"], "move": [["gh", "ping", 200]],
                 "notes": [["left", "not inline: an object and a call", "danger"]]},
                {"say": "You copy the refrain into her folder, with her own line in the middle. No walk, no slip.",
                 "mark": ["gloria"], "links": {"gb": "hide"}, "set": {"gloria": {"rows": ["copy", "copy", "own", "copy"], "slip": False}},
                 "notes": [["right", "inline: no object, no call", "mint"]]},
                {"say": "In the code, this is `inline`: function and lambda are in the caller. Is that always faster?",
                 "voice": "In the code, this is inline: function and lambda are in the caller. Is that always faster?",
                 "mark": ["gloria"]},
            ],
        },
        {   # chapter 2, part 2: measure it
            "part": 1,
            "title": "With one slip she learns the refrain, and with four she walks",
            "chips": ["`sumPlain` and `sumInline`", "The JIT compiler copies too", "A copy that gives no speed"],
            "show": ["book", "gloria", "hall", "edgar", "clock"],
            "set": {"gloria": {"rows": ["old", "old"], "slip": True}},
            "beats": [
                {"say": "You take the time. With one slip, all the evening, Gloria soon knows the refrain by heart.",
                 "mark": ["clock"], "move": [["gb", "req", 2600]]},
                {"say": "She stays at her place, and you copied nothing. In the code, the JIT compiler makes this copy while the program runs.",
                 "voice": "She stays at her place, and you copied nothing. In the code, the J I T compiler makes this copy while the program runs.",
                 "mark": ["gloria"], "links": {"gb": "hide"}, "set": {"gloria": {"slip": False, "sing": True}},
                 "notes": [["left", "one lambda: 0.7 ns, with and without inline", "plain"]]},
                {"say": "Then she gets four different slips. She mixes them, and walks to the book again, about ten times as slow.",
                 "mark": ["book"], "links": {"gb": "solid"}, "set": {"gloria": {"slip": True, "sing": False}}, "move": [["gb", "req", 1600], ["gb", "req", 2900], ["gb", "req", 4200]],
                 "notes": [["right", "four lambdas, not inline: 4.8 to 5.3 ns", "danger"]]},
                {"say": "So copy a small refrain that many singers use, each with a different line. Then Gloria writes a word into her folder.",
                 "mark": ["gloria"]},
            ],
        },
        {   # chapter 3, part 3: a non-local return
            "part": 2,
            "title": "The word stop in her folder ends the full song",
            "chips": ["`return`, `return@forEach`", "The lambda is her own code", "A song that ends too early"],
            "callout": ["next", "Rule", "In an inlined lambda, return leaves the full function. Write return@forEach to leave only the lambda."],
            "show": ["book", "gloria", "hall", "edgar"],
            "links": {"gb": "hide"},
            "set": {"gloria": {"rows": ["copy", "copy", "own", "copy"]}},
            "beats": [
                {"say": "She wants to leave out one line, so she writes: stop. In the rehearsal, she reads stop, and the song is at its end.",
                 "mark": ["gloria"], "set": {"gloria": {"rows": ["copy", "copy", "stop", "copy"]}}, "move": [["gh", "kill", 5200]]},
                {"say": "Edgar looks up from his organ. Nobody sings the rest.", "mark": ["edgar"],
                 "notes": [["left", "return: the full function ends", "danger"]]},
                {"say": "On a slip, such a word ends only the slip. But this is her own folder, so her stop ends the song.",
                 "mark": ["gloria"]},
                {"say": "In the code, `return` in an inlined lambda leaves the full function. `return@forEach` goes on with the next line.",
                 "voice": "In the code, return in an inlined lambda leaves the full function. Return at for each goes on with the next line.",
                 "mark": ["gloria"], "notes": [["right", "return@forEach: only this line ends", "mint"]]},
                {"say": "She corrects it. And then somebody asks for her line.", "mark": ["hall"], "set": {"gloria": {"rows": ["copy", "copy", "own", "copy"]}}},
            ],
        },
        {   # chapter 4, part 4: noinline
            "part": 3,
            "title": "A line for the notice board must stay on its own paper",
            "chips": ["`noinline listener`", "This lambda stays an object", "The build stops without it"],
            "show": ["book", "gloria", "hall", "board"],
            "links": {"gb": "hide"},
            "set": {"gloria": {"rows": ["copy", "copy", "own", "copy"]}},
            "beats": [
                {"say": "It is for the encore. You want to hang the line on the notice board, and use it later.",
                 "mark": ["board"], "move": [["gn", "mine", 2000]]},
                {"say": "But her line is ink in her folder now. You cannot hang ink on a nail.", "mark": ["gloria"]},
                {"say": "So this one line stays a slip, and all the others go into the folder.",
                 "mark": ["board"], "set": {"gloria": {"slip": True}, "board": {"rows": ["", "encore"]}}, "move": [["gn", "mine", 600]],
                 "notes": [["right", "noinline: one lambda stays an object", "mint"]]},
                {"say": "In the code, this is `noinline`. You need it to keep a lambda in a list or in a field.",
                 "voice": "In the code, this is noinline. You need it to keep a lambda in a list or in a field.",
                 "mark": ["gloria"]},
                {"say": "One more line is for a boy, and he sings it when Gloria is gone.", "mark": ["gloria"], "set": {"gloria": {"slip": False}}},
            ],
        },
        {   # chapter 5, part 5: crossinline
            "part": 4,
            "title": "The boy sings later, so his line must not say stop",
            "chips": ["`crossinline task`", "A different thread calls it", "A return with no function left"],
            "show": ["book", "gloria", "hall", "boy"],
            "links": {"gb": "hide"},
            "set": {"gloria": {"rows": ["copy", "copy", "own", "copy"]}},
            "beats": [
                {"say": "The boy stands in the tower. He sings the echo, some moments after the song.",
                 "mark": ["boy"], "move": [["gt", "mine", 800]]},
                {"say": "What if his line says: stop the song? The song is over, and Gloria drinks her tea.",
                 "mark": ["gloria"], "move": [["gt", "kill", 1600, "back"]],
                 "notes": [["left", "a return here has no function to leave", "danger"]]},
                {"say": "So you permit his line only with a promise: it has no stop in it.", "mark": ["boy"],
                 "notes": [["right", "crossinline: no return in this lambda", "mint"]]},
                {"say": "In the code, this is `crossinline`. A different object or thread calls the lambda, and the compiler forbids the `return`.",
                 "voice": "In the code, this is crossinline. A different object or thread calls the lambda, and the compiler forbids the return.",
                 "mark": ["boy"]},
                {"say": "All papers are ready. One hour before the concert, you find a wrong note.", "mark": ["book"], "set": {"book": {"bad": True}}},
            ],
        },
        {   # chapter 6, part 6: the old copy
            "part": 5,
            "title": "You correct the book, and Gloria still sings the old note",
            "chips": ["A new jar with version 2", "The caller runs its old copy", "A fix that never arrives"],
            "show": ["book", "gloria", "hall", "choir"],
            "links": {"gb": "hide"},
            "set": {"gloria": {"rows": ["copy", "stop", "own", "copy"]}, "book": {"bad": True}},
            "beats": [
                {"say": "You correct it in the master book. The singers of the choir look into the book, so they sing it right.",
                 "mark": ["book", "choir"], "set": {"book": {"bad": False, "fix": True, "label": "v2"}}, "notes": [["right", "not inline: v2", "mint"]]},
                {"say": "Gloria opens her folder, and sings the old note.", "mark": ["gloria"], "set": {"gloria": {"sing": True}}, "move": [["gh", "kill", 1300]],
                 "notes": [["left", "inline: still v1", "danger"]]},
                {"say": "In the code, a caller has the copy from the day of its build. A new library does not reach it, until you build the caller again.",
                 "mark": ["gloria"], "set": {"gloria": {"sing": False}}},
                {"say": "So you take a pen, and you correct her folder too. With long pages and many folders, that is a long evening.",
                 "mark": ["gloria"], "set": {"gloria": {"rows": ["copy", "copy", "own", "copy"]}}},
                {"say": "Can the copy be shorter?", "mark": ["book"]},
            ],
        },
        {   # chapter 7, part 7: PublishedApi, and the return
            "part": 6,
            "title": "The folder has three lines, and Edgar plays the rest",
            "chips": ["`@PublishedApi internal`", "A small copy calls a helper", "A long body in each caller"],
            "show": ["book", "gloria", "hall", "edgar"],
            "links": {"gb": "hide"},
            "set": {"gloria": {"rows": ["copy", "copy", "own", "copy"]}, "book": {"fix": True, "label": "v2"}},
            "beats": [
                {"say": "It can. You leave three lines in the folder: the start, her own line and the end.",
                 "mark": ["gloria"], "set": {"gloria": {"rows": ["copy", "own", "nod"]}}},
                {"say": "For the rest, she nods to Edgar. The notes are in his book, so a correction there changes no folder.",
                 "mark": ["edgar"], "move": [["ge", "req", 900]], "set": {"edgar": {"play": True}}},
                {"say": "In the code, Edgar is a helper with `@PublishedApi internal`. Each copy can call him, and other code cannot.",
                 "voice": "In the code, Edgar is a helper with published A P I internal. Each copy can call him, and other code cannot.",
                 "mark": ["edgar"], "notes": [["right", "the helper has no copy", "mint"]]},
                {"say": "The concert starts. The refrain comes, Gloria stands still, and nobody hears a shoe.",
                 "mark": ["hall"], "set": {"gloria": {"sing": True}}, "move": [["gh", "ping", 2600]]},
                {"say": "In your code, which inline function is long?", "mark": ["gloria"]},
            ],
        },
    ],
}
