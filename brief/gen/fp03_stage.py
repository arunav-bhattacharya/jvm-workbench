"""The stage of lesson fp-03: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/fp-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your observatory on a hill, on the only night of a comet.
  The people      Myra, who leads the night, and Duncan, who works at the telescope.
  The stake       the comet passes one time, and clouds come and go.
  The search      Myra wants a picture. If it fails, Duncan must try again, and she has no time to tell him each time.
  The first fix   she gives him a ready picture of last night, and asks him to try again with it. Nothing to try.
  The turn        she gives him a card with the work on it. He can do it one time, or three times.
  The return      the third try has the comet. Which loop stands three times in your code, with one line that is different?

What each object is in code: the card is a lambda, Duncan is the higher-order function, the telescope is a slow call that can fail, the notebook is
the cache of `memoize`, and the order of the two lenses is the order of `andThen`.
Each number in the text below is a number of the lesson text.

How code is said: `andThen` is "and then" with the word "function" next to it, `memoize` is "memoize", `inline` is "inline".

Duncan is in the middle, Myra at the lower left, the card at the upper left, the telescope at the upper right, a board or a notebook at the lower right.
"""

# "req" is an order or a picture, "kill" is a try that fails, "mine" is a card, "slow" is a long search

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric observatory at night. A man stands in the middle between a card on a stand and a large telescope. "
           "A woman waits in front. A notebook or a board is at the right side.",
    "legend": [["an order or a picture", "req"], ["a try that fails", "kill"], ["a card", "mine"], ["a slow search", "slow"]],
    "view": {"wide": [-350, -226, 700, 450], "phone": [-170, -240, 340, 480]},
    "slots": {
        "left": {"wide": [-196, -206], "phone": [0, -222]},
        "right": {"wide": [196, -206], "phone": [0, -193]},
    },
    "things": {
        "card": {"kind": "NoteCard", "at": [-13, 0], "phone": [-8, 0], "name": "The card", "tag": "over", "opts": {"title": "picture", "rows": ["open", "wait", "click"]}},
        "duncan": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Duncan", "opts": {"shirt": "green", "skin": "light", "hair": "#a5632f", "face": "right"}},
        "myra": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Myra", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right"}},
        "scope": {"kind": "Telescope", "at": [0, 13], "phone": [-1, 9], "name": "Telescope"},
        "photo": {"kind": "NoteCard", "at": [13, 0], "phone": [9, 0], "name": "Picture", "opts": {"title": "picture", "blank": True, "color": "#a9c9ea"}},
        "book": {"kind": "LogBook", "at": [13, 0], "phone": [9, -1], "name": "Notebook", "opts": {"label": "stars", "lines": 0}},
        "desk": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Duncan", "opts": {"shirt": "green", "skin": "light", "hair": "#a5632f", "item": "papers"}},
    },
    "links": {
        "cd": ["card", "duncan"],
        "md": ["myra", "duncan"],
        "ds": ["duncan", "scope"],
        "dp": ["duncan", "photo"],
        "ck": ["card", "desk"],
        "mk": ["myra", "desk"],
        "ks": ["desk", "scope"],
        "kb": ["desk", "book"],
        "kp": ["desk", "photo"],
    },
    "steps": [
        {   # chapter 1, part 1: pass in the work
            "part": 0,
            "title": "Give him the card, and not the picture",
            "chips": ["`retry(3) { site.fetch(…) }`", "The loop calls the work", "Work that is not safe to repeat"],
            "callout": ["tip", "Rule", "Retry only work that is safe to do again."],
            "show": ["card", "duncan", "myra", "scope"],
            "set": {"scope": {"cloud": True}, "card": {"blank": True, "rows": [], "title": "last night"}},
            "beats": [
                {"say": "Tonight a comet passes your observatory, one time only. Clouds come and go, and Myra wants a picture.",
                 "mark": ["scope"]},
                {"say": "First she gives Duncan a picture, and says: try three times. He looks at it, and there is nothing to try.",
                 "mark": ["duncan"], "move": [["md", "req", 600]], "notes": [["left", "retryValue: timeout before the loop", "danger"]]},
                {"say": "So she gives him a card with the work on it. A cloud, and again a cloud, and then the comet.",
                 "mark": ["scope"], "set": {"card": {"blank": False, "rows": ["open", "wait", "click"], "title": "picture"}, "scope": {"cloud": False, "star": True}},
                 "move": [["cd", "mine", 300], ["ds", "kill", 2600], ["ds", "kill", 3900], ["ds", "req", 5200]], "notes": [["right", "retry: calls: 3", "mint"]]},
                {"say": "In the code, the card is a lambda. Duncan is `retry`, a function that takes a function.",
                 "voice": "In the code, the card is a lambda. Duncan is retry, a function that takes a function.", "mark": ["card", "duncan"]},
                {"say": "Can he also give a card back?", "mark": ["myra"]},
            ],
        },
        {   # chapter 2, part 2: return a function
            "part": 1,
            "title": "Set the star now, and the time later",
            "chips": ["`gramsFor(\"honey\")`", "It waits for the rest", "A wrong name found at midnight"],
            "show": ["card", "duncan", "myra", "scope"],
            "set": {"card": {"title": "star", "rows": ["honey", "…", ""]}},
            "beats": [
                {"say": "He can. He fills in the star at sunset, and the card waits for the time.",
                 "mark": ["card"], "notes": [["left", "gramsFor(\"honey\")(250): 355", "plain"]]},
                {"say": "He looks up the star at once. If the name is wrong, he sees it at sunset, with tea in his hand.",
                 "mark": ["duncan"], "move": [["ds", "req", 400]], "notes": [["right", "gramsFor(\"sand\"): an error now", "mint"]]},
                {"say": "If he looks it up only with the time, the same mistake comes at midnight, under the comet.",
                 "mark": ["scope"], "move": [["ds", "kill", 2600]], "notes": [["left", "gramsForLate: an error at the last call", "danger"]]},
                {"say": "In the code, a function gives back a function. It keeps the first argument, and it waits for the second one.",
                 "mark": ["card"]},
                {"say": "Two such cards can also become one.", "mark": ["myra"]},
            ],
        },
        {   # chapter 3, part 3: composition
            "part": 2,
            "title": "First zoom and then cut, or the comet is gone",
            "chips": ["`first andThen second`", "Left to right, one result", "A wrong order with no error"],
            "show": ["card", "duncan", "myra", "scope", "photo"],
            "set": {"card": {"title": "steps", "rows": ["zoom", "less light", "cut"]}, "scope": {"star": True}},
            "beats": [
                {"say": "Each picture goes through three steps: zoom in, take light away, and cut it to the size of the frame.",
                 "mark": ["card"], "move": [["dp", "req", 1500]]},
                {"say": "Duncan cuts first one night. He zooms after that, and the picture is too large for its frame.",
                 "mark": ["photo"], "set": {"photo": {"mark": "bad"}}, "notes": [["left", "cap first: 270 g, and the bag has 250", "danger"]]},
                {"say": "With a small picture, nobody sees the mistake.", "mark": ["myra"], "notes": [["left", "100 g: 135 and 135, no difference", "danger"]]},
                {"say": "In the code, the function `andThen` joins two functions into one. Read it from left to right.",
                 "voice": "In the code, the function and then joins two functions into one. Read it from left to right.",
                 "mark": ["card"], "set": {"photo": {"mark": "ok"}}, "notes": [["right", "cap last: 300, 270, 250", "mint"]]},
                {"say": "Then Myra asks for the same star again.", "mark": ["myra"]},
            ],
        },
        {   # chapter 4, part 4: memoize
            "part": 3,
            "title": "His notebook is right for stars, and wrong for clouds",
            "chips": ["`memoize(slowLookup)`", "One search for each star", "An answer that was true before"],
            "show": ["card", "desk", "myra", "scope", "book"],
            "set": {"card": {"title": "star", "rows": ["where?", "", ""]}},
            "beats": [
                {"say": "He searched for it one hour ago, and each search is slow. Now he writes each place in a notebook.",
                 "mark": ["book"], "set": {"book": {"lines": 2}}, "move": [["ks", "slow", 600], ["kb", "req", 3600]], "notes": [["left", "plain: 5 lookups, 275 ms", "plain"]]},
                {"say": "The next time, he opens the notebook, and the telescope can rest.", "mark": ["desk"], "move": [["kb", "ping", 900]],
                 "notes": [["right", "memoized: 2 lookups, 110 ms", "mint"]]},
                {"say": "Then he writes down the clouds too. He reads: clear sky, and Myra stands in the rain.",
                 "mark": ["myra"], "set": {"scope": {"cloud": True}}, "notes": [["left", "eggsIn: says 6, and 2 are there", "danger"]]},
                {"say": "In the code, `memoize` keeps the answers in a map. Keep them only for a pure function, because stars stay and clouds do not.",
                 "voice": "In the code, memoize keeps the answers in a map. Keep them only for a pure function, because stars stay and clouds do not.",
                 "mark": ["book"]},
                {"say": "And what do all these cards cost?", "mark": ["card"]},
            ],
        },
        {   # chapter 5, part 5: inline, and the return
            "part": 4,
            "title": "For a small job, she says it, and writes no card",
            "chips": ["`inline fun measured(block)`", "Body and lambda are copied", "A return that leaves too much"],
            "show": ["card", "duncan", "myra", "scope", "photo"],
            "set": {"card": {"title": "lamp", "rows": ["turn it", "down", ""]}, "scope": {"star": True}},
            "beats": [
                {"say": "One sheet for each. For a small job, such as a lamp, Myra writes no card, and does it herself.",
                 "mark": ["myra"], "set": {"card": {"mark": "bad"}}, "notes": [["left", "a lambda object: 56 bytes for each call", "plain"]]},
                {"say": "In the code, `inline` copies the function and the lambda into the caller. No object is left.",
                 "voice": "In the code, inline copies the function and the lambda into the caller. No object is left.", "mark": ["myra"], "notes": [["right", "inline: 0 bytes", "mint"]]},
                {"say": "But a `return` in it leaves the full function. Myra says stop for the lamp, and the night is over.",
                 "voice": "But a return in it leaves the full function. Myra says stop for the lamp, and the night is over.", "mark": ["duncan"], "move": [["md", "kill", 3000]]},
                {"say": "In the morning, the third try hangs on the wall, with the comet.", "mark": ["photo"], "set": {"photo": {"mark": "ok", "rows": ["", "comet", ""]}}, "move": [["dp", "req", 300]]},
                {"say": "Which loop is in your code three times, with one different line? Make that line a card.", "mark": ["myra"]},
            ],
        },
    ],
}
