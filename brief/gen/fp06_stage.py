"""The stage of lesson fp-06: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/fp-06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your clock repair shop, with a tall clock that was the clock of a grandfather.
  The people      Leonard and Judy, who both work on the clock, and Sharon, who wants it back on Sunday.
  The stake       Sharon comes for her clock, and she gets a piece of paper.
  The search      both people did good work. What did each of them give back?
  The first fix   Sharon calls both, and asks them to be careful. Next time, she gets a paper again.
  The turn        before you give the clock away, ask one thing: what comes back?
  The return      Sunday, and the clock strikes in her room. Which of your blocks gives back the wrong thing?

What each object is in code: the clock is the value, Leonard is `apply` and `also`, who give the value back, Judy is `let`, `run` and `with`, who
give the result of the block back, and the empty hook is a null.
Each number in the text below is a number of the lesson text.

How code is said: the five functions are said as words, `takeIf` is "take if", `requireNotNull` is "require not null".

The clock is in the middle, Leonard at the upper left, Judy at the upper right, Sharon at the lower left, and the paper or the hook at the lower right.
"""

# "req" is the clock on its way, "mine" is a paper, "kill" is the wrong thing, "ping" is a question

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric clock repair shop. A tall wooden clock stands in the middle, between two people at their work tables. "
           "A woman waits in front for her clock, and a card stands at the right side.",
    "legend": [["the clock", "req"], ["a paper", "mine"], ["the wrong thing", "kill"], ["a question", "ping"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "leonard": {"kind": "WorkTable", "at": [-13, 0], "phone": [-8, 0], "name": "Leonard", "opts": {"shirt": "green", "skin": "light", "hair": "#8d8d93", "glasses": True, "item": "gears"}},
        "clock": {"kind": "TallClock", "at": [0, 0], "phone": [0, 0], "name": "The clock"},
        "sharon": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Sharon", "opts": {"shirt": "orange", "skin": "mid", "hair": "#5b3a24", "bun": True, "face": "right"}},
        "judy": {"kind": "WorkTable", "at": [0, 13], "phone": [0, 8], "name": "Judy", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "item": "papers"}},
        "card": {"kind": "NoteCard", "at": [13, 0], "phone": [8, 1], "name": "Order card", "opts": {"title": "question", "rows": ["what", "comes", "back?"]}},
        "hook": {"kind": "KeyRack", "at": [13, 0], "phone": [8, 1], "name": "Hooks", "opts": {"keys": ["*", ""]}},
    },
    "links": {
        "lc": ["leonard", "clock"],
        "jc": ["judy", "clock"],
        "sc": ["sharon", "clock"],
        "ck": ["clock", "card"],
        "ch": ["clock", "hook"],
    },
    "steps": [
        {   # chapter 1, part 1: what comes back
            "part": 0,
            "title": "Leonard gives the clock back, and Judy gives a paper",
            "chips": ["`let run with also apply`", "The value, or a new result", "The result that you did not want"],
            "show": ["leonard", "clock", "sharon", "judy"],
            "set": {"clock": {"go": False}},
            "beats": [
                {"say": "Sharon brings the clock of her grandfather to your shop. It stopped, and she wants it back on Sunday.",
                 "mark": ["sharon"]},
                {"say": "Leonard repairs it and brings you the clock. It works.", "mark": ["leonard"], "set": {"clock": {"go": True, "clean": True}}, "move": [["lc", "req", 900]],
                 "notes": [["left", "apply, also: the value comes back", "mint"]]},
                {"say": "Judy looks into the same clock, and brings you a paper with its age. The clock stays on her table.",
                 "mark": ["judy"], "move": [["jc", "ping", 400], ["jc", "mine", 2400, "back"]], "notes": [["right", "let, run, with: the result of the block", "plain"]]},
                {"say": "In the code, these are the scope functions. Each one runs a block with one value, and only some of them give the value back.",
                 "mark": ["clock"]},
                {"say": "Then Sharon comes, and you give her the paper.", "mark": ["sharon"], "set": {"clock": {"paper": "1890"}}, "move": [["sc", "kill", 1800, "back"]]},
            ],
        },
        {   # chapter 2, part 2: two questions
            "part": 1,
            "title": "Two questions on the order card, and one person is left",
            "chips": ["`apply` to set, `let` to change", "What comes back? Who does it?", "also, and a copy that is lost"],
            "show": ["leonard", "clock", "sharon", "judy", "card"],
            "set": {"clock": {"clean": True}},
            "beats": [
                {"say": "She is not happy. So each order now has a card with two questions.", "mark": ["card"]},
                {"say": "First: what must come back? For the clock you go to Leonard, and for an answer to Judy.",
                 "mark": ["leonard", "judy"], "notes": [["left", "the same value: apply, also", "plain"], ["right", "a new result: let, run, with", "plain"]]},
                {"say": "Second: does he work on the clock, or does he give it to a third person?",
                 "mark": ["card"], "set": {"card": {"rows": ["back?", "who does", "it?"]}}},
                {"say": "In the code, the block has the value as `this`, or it has it as `it`.",
                 "voice": "In the code, the block has the value with the name this, or with the name it.", "mark": ["clock"],
                 "notes": [["left", "this: apply, run, with", "plain"], ["right", "it: also, let", "plain"]]},
                {"say": "And often the best card is an empty one: make a plain call, with a good name.", "mark": ["card"], "set": {"card": {"blank": True, "rows": []}}},
            ],
        },
        {   # chapter 3, part 3: exactly one time
            "part": 2,
            "title": "The serial number goes on the form, exactly one time",
            "chips": ["`also { label1 = it.label }`", "The block runs one time", "Your own also has no contract"],
            "show": ["leonard", "clock", "sharon", "judy", "card"],
            "set": {"clock": {"clean": True}, "card": {"title": "form", "rows": ["number:", "", ""]}},
            "beats": [
                {"say": "The form for Sharon has one line for the number in the clock. You write in ink, so only one time.",
                 "mark": ["card"]},
                {"say": "Leonard opens the clock and writes the number down. He opens each clock one time, and everybody in town knows it.",
                 "mark": ["leonard"], "move": [["lc", "ping", 300], ["ck", "mine", 2200]], "set": {"card": {"rows": ["number:", "450", ""]}}},
                {"say": "In the code, the line is a `val`, and you set it in the block of `also`. The compiler permits it, because the library promises: exactly one time.",
                 "voice": "In the code, the line is a val, and you set it in the block. The compiler permits it, because the library promises: exactly one time.",
                 "mark": ["card"], "notes": [["right", "a contract: EXACTLY_ONCE", "mint"]]},
                {"say": "A new helper with no such promise does not get the ink.", "mark": ["judy"], "notes": [["left", "plainAlso: cannot be initialized", "danger"]]},
                {"say": "Still, good people make mistakes.", "mark": ["sharon"]},
            ],
        },
        {   # chapter 4, part 4: four bugs
            "part": 3,
            "title": "The clock is there, and you order a second one",
            "chips": ["`?.let { … } ?: run { … }`", "The left block can give null", "Two blocks run, not one"],
            "callout": ["warn", "Rule", "The operator ?: looks at the result of the left block, and not at your value. If the block can give null, write if and else."],
            "show": ["leonard", "clock", "sharon", "judy", "card"],
            "set": {"clock": {"clean": True}, "card": {"title": "order", "rows": ["clock?", "if not:", "buy one"]}},
            "beats": [
                {"say": "Your card says: if the clock is there, put it on the list. If not, buy a new one.", "mark": ["card"]},
                {"say": "Judy wants to list it, but it is on the list already. So she comes back with empty hands.",
                 "mark": ["judy"], "move": [["jc", "ping", 400], ["jc", "kill", 4200, "back"]]},
                {"say": "You see empty hands, and you buy a second clock.", "mark": ["card"], "set": {"card": {"mark": "bad"}}, "notes": [["left", "no dish open, downloading a suggestion", "danger"]]},
                {"say": "In the code, the right side runs when the left side gives null.", "mark": ["clock"]},
                {"say": "So for an if and an else, write `if` and `else`. But how do you look at an empty hook?",
                 "voice": "So for an if and an else, write if and else. But how do you look at an empty hook?", "mark": ["sharon"],
                 "notes": [["right", "if (open != null) ... else ...", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: null tools, and the return
            "part": 4,
            "title": "An empty hook needs no box around it",
            "chips": ["`x?.f()`, `x ?: d`, `takeIf`", "A null is only an empty place", "!! gives no message"],
            "show": ["leonard", "clock", "sharon", "judy", "hook"],
            "set": {"clock": {"clean": True}},
            "beats": [
                {"say": "You look at the hook: a key, or no key.", "mark": ["hook"]},
                {"say": "If it is empty, you take the spare key, or you stop and say which key is missing.",
                 "mark": ["hook"], "move": [["ch", "ping", 400]], "notes": [["right", "flour has no amount", "mint"]]},
                {"say": "In the code, `?:` gives a default or leaves the function. `requireNotNull` stops with your words.",
                 "voice": "In the code, one small operator gives a default or leaves the function. Require not null stops with your words.",
                 "mark": ["clock"], "notes": [["left", "!!: NullPointerException: null", "danger"]]},
                {"say": "On Sunday, the clock stands in the room of Sharon. It strikes three, and she keeps the paper too.",
                 "mark": ["sharon"], "move": [["sc", "req", 500, "back"]]},
                {"say": "In your code, look at one `also` and one `let`. What comes back, and who uses it?",
                 "voice": "In your code, look at one scope function. What comes back, and who uses it?", "mark": ["leonard"]},
            ],
        },
    ],
}
