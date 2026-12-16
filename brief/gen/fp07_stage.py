"""The stage of lesson fp-07: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/fp-07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your glass works, where a vase goes from the sand to the oven and to the pipe.
  The people      Boris, who mixes the sand, and Lydia, who blows the glass.
  The stake       a museum wants a vase tomorrow, and some evening a mixture is bad.
  The search      Boris throws the bad mixture on the floor and shouts. Who heard it?
  The first fix   Lydia listens at the door. She catches each shout, also the one that says: stop the work.
  The turn        a bad mixture becomes a red note. The note goes along the line, and past the oven.
  The return      the museum gets its vase, and Boris reads his notes. Which failure in your code does nobody see?

What each object is in code: Boris, the oven and Lydia are the steps, a red note is an error as a value, a shout is an exception, the shout
"stop the work" is the cancel of a coroutine, and the door of the house is the edge of the program.
Each number in the text below is a number of the lesson text.

How code is said: `sealed` is "sealed", `runCatching` is "run catching", `andThen` is "and then" with the word "function" next to it.

The oven is in the middle, Boris at the upper left, Lydia at the lower right, the museum man at the lower left, and a card at the upper right.
"""

# "req" is glass on its way, "kill" is a red note, "ping" is a shout

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric glass works. A brick oven with a fire stands in the middle. A man mixes sand at the left side. "
           "A woman waits for the hot glass at the right, and a customer stands in front.",
    "legend": [["glass on its way", "req"], ["a red note", "kill"], ["a shout", "ping"]],
    "view": {"wide": [-350, -206, 700, 440], "phone": [-170, -220, 340, 460]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "boris": {"kind": "WorkTable", "at": [-13, 0], "phone": [-8, 0], "name": "Boris", "opts": {"shirt": "blue", "skin": "light", "hair": "#a5632f", "item": "sand"}},
        "oven": {"kind": "GlassOven", "at": [0, 0], "phone": [0, 0], "name": "Oven"},
        "man": {"kind": "Waiter", "at": [0, -13], "phone": [0, -9], "name": "Museum man", "opts": {"manager": True, "skin": "mid", "hair": "#3b2a20"}},
        "lydia": {"kind": "WorkTable", "at": [13, 0], "phone": [10, -2], "name": "Lydia", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left", "item": "none"}},
        "vase": {"kind": "GlassVase", "at": [13, 0], "phone": [9, 0], "name": "The vase"},
        "card": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 10], "name": "Reasons", "tag": "over", "opts": {"title": "bad mix", "rows": ["too old", "too little", "no sand"], "color": "#f2a48a"}},
        "shop": {"kind": "Telephone", "at": [0, 13], "phone": [0, 9], "name": "Sand shop", "tag": "over"},
    },
    "links": {
        "bo": ["boris", "oven"],
        "ol": ["oven", "lydia"],
        "ov": ["oven", "vase"],
        "mo": ["man", "oven"],
        "oc": ["oven", "card"],
        "os": ["oven", "shop"],
    },
    "steps": [
        {   # chapter 1, part 1: a sealed result
            "part": 0,
            "title": "Boris shouts in an empty room, and nobody knows why",
            "chips": ["`sealed interface TakeResult`", "A failure is a return value", "An else that hides a new case"],
            "show": ["boris", "oven", "man", "lydia"],
            "beats": [
                {"say": "A museum wants a glass vase from you tomorrow. Boris mixes the sand, the oven melts it, and Lydia blows the glass.",
                 "mark": ["man"], "move": [["bo", "req", 3400], ["ol", "req", 5000]]},
                {"say": "Sometimes the sand is bad. Then Boris shouts, and goes home.",
                 "mark": ["boris"], "move": [["bo", "ping", 2400]], "notes": [["left", "an exception: the signature says nothing", "danger"]]},
                {"say": "So you give him a list of the bad cases that can occur. Now he writes one of them on a red note, and gives it on.",
                 "mark": ["card"], "add": ["card"], "notes": [["right", "invalid, past best before, not enough", "mint"]]},
                {"say": "In the code, the list is a sealed type. If you add a case, each `when` without it stops the build.",
                 "voice": "In the code, the list is a sealed type. If you add a case, each when without it stops the build.", "mark": ["card"]},
                {"say": "And where does the red note go?", "mark": ["oven"]},
            ],
        },
        {   # chapter 2, part 2: andThen
            "part": 1,
            "title": "The red note goes past the oven, and nobody heats it",
            "chips": ["`check(b).andThen(::mix)`", "An error skips the next steps", "A step that runs all the same"],
            "show": ["boris", "oven", "man", "vase", "card"],
            "beats": [
                {"say": "It goes along the same line as the glass. But the oven does not touch a red note, and the note comes out at the end.",
                 "mark": ["oven"], "move": [["bo", "kill", 600], ["ov", "kill", 3600]], "set": {"vase": {"note": "too old"}}, "notes": [["left", "Err(BowlTooSmall): no bake", "danger"]]},
                {"say": "Good sand takes the same way, and comes out as a vase.", "mark": ["vase"], "set": {"vase": {"note": ""}}, "move": [["bo", "req", 100], ["ov", "req", 1400]],
                 "notes": [["right", "check, mix, bake: Ok", "mint"]]},
                {"say": "In the code, the function `andThen` joins the steps. After the first error, no later step runs.",
                 "voice": "In the code, the function and then joins the steps. After the first error, no later step runs.", "mark": ["oven"]},
                {"say": "So you read the line once, from left to right, and not one `if` is in it.",
                 "voice": "So you read the line once, from left to right, and not one if is in it.", "mark": ["boris"]},
                {"say": "But some machines still shout. Lydia wants to catch that too.", "mark": ["man"]},
            ],
        },
        {   # chapter 3, part 3: runCatching
            "part": 2,
            "title": "She catches each shout, also the one that says stop",
            "chips": ["`runCatching { delay(1_000) }`", "It catches the cancel too", "Work after the stop"],
            "callout": ["warn", "Rule", "In a coroutine, throw the CancellationException again. It is an order to stop, and not a failure."],
            "show": ["boris", "oven", "man", "lydia"],
            "beats": [
                {"say": "She puts a net at the door of the oven room. Each shout falls into it, and becomes a note.",
                 "mark": ["lydia"], "move": [["ol", "ping", 2400]]},
                {"say": "Then the museum calls: we do not want the vase. You shout: stop the work.",
                 "mark": ["man"], "move": [["mo", "ping", 3000]]},
                {"say": "That falls into the net too. Lydia puts the note on the heap, and blows the next vase.",
                 "mark": ["lydia"], "move": [["bo", "req", 2600], ["ol", "req", 4000]], "notes": [["left", "placing the order anyway", "danger"]]},
                {"say": "In the code, the net is `runCatching`, and it catches all. The order to stop is a `CancellationException`, so throw that one again.",
                 "voice": "In the code, the net is run catching, and it catches all. The order to stop is a cancellation exception, so throw that one again.",
                 "mark": ["oven"], "notes": [["right", "if (it is CancellationException) throw it", "mint"]]},
                {"say": "The museum calls again, and wants two things on the vase.", "mark": ["man"]},
            ],
        },
        {   # chapter 4, part 4: fail fast or accumulate
            "part": 3,
            "title": "For a form, show all mistakes, and not only the first",
            "chips": ["`either` or `zipOrAccumulate`", "Stop at the first, or collect", "Two letters for two mistakes"],
            "show": ["boris", "oven", "man", "lydia", "card"],
            "set": {"card": {"title": "order", "rows": ["size: -5", "unit: oz", ""], "name": "Order form"}},
            "beats": [
                {"say": "He sends a form with a size and a unit, and the two are wrong.", "mark": ["card"], "set": {"card": {"mark": "bad"}}},
                {"say": "You write back: the size is wrong. He corrects it, and the next day you write: the unit is wrong too.",
                 "mark": ["man"], "move": [["mo", "kill", 600, "back"], ["mo", "kill", 4200, "back"]], "notes": [["left", "fail fast: InvalidAmount(-5)", "danger"]]},
                {"say": "The third time, he does not write at all. So check the full form, and send one letter.",
                 "mark": ["card"], "notes": [["right", "accumulate: the two errors", "mint"]]},
                {"say": "In the code, `zipOrAccumulate` runs all checks and collects the errors. For steps that need each other, stop at the first one.",
                 "voice": "In the code, zip or accumulate runs all checks and collects the errors. For steps that need each other, stop at the first one.",
                 "mark": ["oven"]},
                {"say": "One helper still shouts, and it is not yours.", "mark": ["boris"]},
            ],
        },
        {   # chapter 5, part 5: the edge, and the return
            "part": 4,
            "title": "At the door, one shout becomes a note, and the fire alarm stays",
            "chips": ["`Either.catch { }.mapLeft { }`", "Change one exception at the edge", "A bug that looks like a note"],
            "show": ["boris", "oven", "man", "vase", "shop"],
            "beats": [
                {"say": "It is the sand shop. When it is closed, its telephone shouts at you, and that you expect.",
                 "mark": ["shop"], "move": [["os", "ping", 1200, "back"]]},
                {"say": "So at your door, this one shout becomes a note: shop closed, try later.", "mark": ["shop"], "notes": [["right", "SocketTimeoutException -> ShopClosed", "mint"]]},
                {"say": "A fire alarm stays a fire alarm. Do not write it on a note.",
                 "mark": ["oven"], "set": {"oven": {"fire": 2}}, "notes": [["left", "IllegalStateException: throw it on", "danger"]]},
                {"say": "In the code, change only the exception that you expect into a value. All others go on, because they are bugs.",
                 "mark": ["boris"], "set": {"oven": {"fire": 1}}},
                {"say": "The vase stands in the museum now. In your code, which function can fail, and does not say it?",
                 "mark": ["man", "vase"], "move": [["ov", "req", 100]]},
            ],
        },
    ],
}
