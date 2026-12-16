"""The stage of lesson rx-04: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/rx04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your gift shop at the harbour, where the ferry leaves soon.
  The people      Sandy, who packs the gift baskets, and Roger, who forgot the birthday of his wife.
  The stake       Roger needs a basket before the ferry leaves.
  The search      how does Sandy join the honey, the tea and the card into one basket?
  The first fix   all the honey first, and then the tea. New jars come and come, and she never gets to the tea.
  The turn        she starts all the calls at the same time, and she decides what an empty answer means.
  The return      Roger is on the ferry with his basket. In your code, which source can be empty?

What each object is in code: a shelf is one source, Sandy is the operator that joins the sources, the basket is the result, the board with the
price is `combineLatest`, the broken jar is the first error.
Each number in the text below is a number of the lesson text.

How code is said: `merge`, `concat` and `zip` are words, `combineLatest` is "combine latest", `Mono.zip` is "mono zip",
`zipDelayError` is "zip delay error".

The honey, Sandy and Roger stand on one line. The tea is at the upper right. The ferry (or the cards, or the price) is at the lower left.
"""

# "req" is a thing for the basket, "ping" is a call or a look, "kill" is a thing that is lost

SANDY = {"shirt": "orange", "skin": "mid", "hair": "#c98b45", "glasses": True, "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric gift shop at a harbour. Shelves with honey and tea stand around a table with a gift basket. "
           "A man waits at the right, and a small ferry lies on the water.",
    "legend": [["a thing for the basket", "req"], ["a call", "ping"], ["a loss", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "honey": {"kind": "GoodsShelf", "at": [-13, 0], "phone": [-8, 0], "name": "Source one", "opts": {"goods": "honey"}},
        "tea": {"kind": "GoodsShelf", "at": [0, 13], "phone": [0, 8], "name": "Source two", "opts": {"goods": "tea"}},
        "cards": {"kind": "GoodsShelf", "at": [0, -13], "phone": [0, -8], "name": "Source three", "opts": {"goods": "card", "sign": "cards"}},
        "sandy": {"kind": "GiftTable", "at": [0, 0], "phone": [0, 0], "name": "Sandy", "opts": SANDY},
        "roger": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Roger", "opts": {"shirt": "blue", "skin": "light", "hair": "#8a4b2a", "face": "left"}},
        "ferry": {"kind": "Ship", "at": [0, -13], "phone": [0, -8], "name": "Ferry"},
        "price": {"kind": "BidBoard", "at": [0, -13], "phone": [0, -8], "name": "Price", "opts": {"value": "30"}},
    },
    "links": {
        "hs": ["honey", "sandy"], "ts": ["tea", "sandy"], "cs": ["cards", "sandy"], "sr": ["sandy", "roger"], "sp": ["sandy", "price"],
    },
    "steps": [
        {   # chapter 1, part 1: four ways to join
            "part": 0,
            "title": "Roger needs a gift, and Sandy knows four ways to pack",
            "chips": ["`merge`, `concat`, `zip`", "When does an item come out?", "The wrong way to join two sources"],
            "show": ["honey", "tea", "sandy", "roger", "ferry"],
            "beats": [
                {"say": "Roger forgot the birthday of his wife, and the ferry to her leaves soon. He runs into your gift shop at the harbour.",
                 "mark": ["roger", "ferry"]},
                {"say": "Sandy has two shelves, honey and tea, and she can take each thing when it comes: `merge`.",
                 "voice": "Sandy has two shelves, honey and tea, and she can take each thing when it comes: merge.",
                 "mark": ["sandy"], "move": [["hs", "req", 2700], ["ts", "req", 3600]]},
                {"say": "Or she takes all the honey first, and then the tea: `concat`.",
                 "voice": "Or she takes all the honey first, and then the tea: concat.",
                 "mark": ["honey"], "move": [["hs", "req", 300], ["hs", "req", 1100], ["ts", "req", 2700]]},
                {"say": "Or each basket gets one jar and one box: `zip`. And the window shows the newest of each: `combineLatest`.",
                 "voice": "Or each basket gets one jar and one box: zip. And the window shows the newest of each: combine latest.",
                 "mark": ["sandy"], "set": {"sandy": {"honey": True, "tea": True}}, "notes": [["left", "zip: 3 pairs", "plain"], ["right", "merge and concat: 6 items", "plain"]]},
                {"say": "Two questions help. When does she go to a shelf, and when does a thing come out?", "mark": ["tea"]},
            ],
        },
        {   # chapter 2, part 2: merge and concat. The first fix that fails
            "part": 1,
            "title": "New honey comes all day, and Sandy never gets to the tea",
            "chips": ["`Flux.concat(a, b)`", "The second source starts late", "A first source with no end"],
            "callout": ["warn", "Careful", "Behind a source with no end, `concat` never starts the next source."],
            "show": ["honey", "tea", "sandy", "roger", "ferry"],
            "beats": [
                {"say": "For Roger, she selects `concat`: first the honey, and then the tea. It looks tidy.",
                 "voice": "For Roger, she selects concat: first the honey, and then the tea. It looks tidy.",
                 "mark": ["honey"], "set": {"sandy": {"honey": True}}, "move": [["hs", "req", 2400]]},
                {"say": "But the bees work all day, and new jars come and come. She never gets to the tea, and the ferry blows its horn.",
                 "mark": ["ferry"], "move": [["hs", "req", 600], ["hs", "req", 1500], ["hs", "req", 2400], ["hs", "req", 3300]], "notes": [["left", "concat: 33 from the first, 0 from the second", "danger"]]},
                {"say": "In the code, the first source has no end. So `concat` never subscribes to the second one.",
                 "voice": "In the code, the first source has no end. So concat never subscribes to the second one.",
                 "mark": ["tea"]},
                {"say": "With `merge`, she looks at the two shelves at the same time, and the tea comes too.",
                 "voice": "With merge, she looks at the two shelves at the same time, and the tea comes too.",
                 "mark": ["sandy"], "set": {"sandy": {"tea": True}}, "move": [["hs", "req", 2400], ["ts", "req", 2700]], "notes": [["right", "merge: all 3 from the second too", "mint"]]},
                {"say": "So use `concat` only when the first source ends. But Roger needs one thing from each shelf.",
                 "voice": "So use concat only when the first source ends. But Roger needs one thing from each shelf.",
                 "mark": ["roger"]},
            ],
        },
        {   # chapter 3, part 3: Mono.zip starts all calls at once
            "part": 2,
            "title": "Three calls at the same time, and one full basket",
            "chips": ["`Mono.zip(a, b, c)`", "All calls start at once", "Three waits in a row"],
            "show": ["honey", "tea", "cards", "sandy", "roger"],
            "beats": [
                {"say": "He wants honey, tea and a card. Sandy calls the three stores one after the other, and he looks at the clock.",
                 "mark": ["roger"], "move": [["hs", "ping", 1900, "back"], ["ts", "ping", 3400, "back"], ["cs", "ping", 4900, "back"]]},
                {"say": "Each call waits for the call before it, and the three times add up.",
                 "mark": ["sandy"], "notes": [["left", "one after the other: 634 ms", "danger"]]},
                {"say": "So she starts the three calls at the same time. The basket is ready with the slowest one.",
                 "mark": ["honey", "tea"], "set": {"sandy": {"honey": True, "tea": True, "card": True}}, "move": [["hs", "req", 900], ["ts", "req", 900], ["cs", "req", 900]], "notes": [["right", "Mono.zip: 303 ms", "mint"]]},
                {"say": "In the code, this is `Mono.zip`. It starts all the calls at once, and it gives one result with all the values.",
                 "voice": "In the code, this is mono zip. It starts all the calls at once, and it gives one result with all the values.",
                 "mark": ["sandy"]},
                {"say": "Roger smiles. Then one store says: we have no cards.", "mark": ["cards"], "set": {"cards": {"items": 0}, "sandy": {"card": False}}},
            ],
        },
        {   # chapter 4, part 4: an empty source
            "part": 3,
            "title": "One store has no cards, and the full basket is gone",
            "chips": ["`defaultIfEmpty(...)`", "Empty is not an error", "A result that goes with no word"],
            "show": ["honey", "tea", "cards", "sandy", "roger"],
            "set": {"cards": {"items": 0}, "sandy": {"honey": True, "tea": True}},
            "beats": [
                {"say": "That is no failure, only an empty answer. And the full basket is gone, with no word.",
                 "mark": ["sandy"], "set": {"sandy": {"empty": True}}, "move": [["cs", "kill", 600]], "notes": [["left", "Mono.zip result: null", "danger"]]},
                {"say": "Roger stands in front of an empty table. He asks what went wrong, and nobody can tell him.",
                 "mark": ["roger"], "set": {"roger": {"sad": True}}},
                {"say": "In the code, one empty source makes the zip complete empty. It also cancels the other calls.",
                 "mark": ["cards"], "move": [["hs", "kill", 3500], ["ts", "kill", 3500]]},
                {"say": "So decide what empty means before you zip. No card can be a plain white card, or it can be an error with a name.",
                 "mark": ["cards"], "notes": [["right", "defaultIfEmpty, or switchIfEmpty", "mint"]]},
                {"say": "With a white card, the basket is back. What does it cost?",
                 "mark": ["sandy"], "set": {"sandy": {"empty": False, "card": True}, "roger": {"sad": False}}},
            ],
        },
        {   # chapter 5, part 5: combineLatest
            "part": 4,
            "title": "The weight changes, and the price on the board must follow",
            "chips": ["`Flux.combineLatest(...)`", "The newest value of each", "An old price on the board"],
            "show": ["honey", "tea", "sandy", "roger", "price"],
            "set": {"sandy": {"honey": True, "tea": True, "card": True}},
            "beats": [
                {"say": "A board shows it: the weight of the basket times the price for one kilogram.",
                 "mark": ["price"], "move": [["sp", "req", 1500]]},
                {"say": "Roger takes more honey, and you change the price of the day. The board must follow each change.",
                 "mark": ["roger"], "move": [["hs", "req", 600]]},
                {"say": "With `zip`, it waits for a pair: the second weight with the second price. So Roger reads an old number.",
                 "voice": "With zip, it waits for a pair: the second weight with the second price. So Roger reads an old number.",
                 "mark": ["price"], "notes": [["left", "zip: never showed 33", "danger"]]},
                {"say": "With `combineLatest`, each new value goes out with the newest value of the other side.",
                 "voice": "With combine latest, each new value goes out with the newest value of the other side.",
                 "mark": ["price"], "set": {"price": {"value": "33"}}, "move": [["sp", "req", 900]], "notes": [["right", "combineLatest: each change", "mint"]]},
                {"say": "It shows nothing until each side has one value, so give it a first price. Then a jar falls.",
                 "mark": ["honey"], "set": {"honey": {"broken": True}}},
            ],
        },
        {   # chapter 6, part 6: the first error, and the return
            "part": 5,
            "title": "The jar breaks, and the first error ends the basket",
            "chips": ["`Mono.zipDelayError(...)`", "One error cancels the others", "Good results that are thrown away"],
            "show": ["honey", "tea", "sandy", "roger", "ferry"],
            "set": {"honey": {"broken": True}, "sandy": {"tea": True, "card": True}},
            "beats": [
                {"say": "Honey runs over the floor. In the code, the first error ends the zip and cancels the other calls.",
                 "mark": ["honey"], "move": [["hs", "kill", 1500], ["ts", "kill", 4300]], "notes": [["left", "Mono.zip: the error after 60 ms", "plain"]]},
                {"say": "For one gift, that is correct: a basket with no honey is no basket.",
                 "mark": ["sandy"]},
                {"say": "But a hotel wants many baskets, and the good ones still have a use. For that, use the form with delay error.",
                 "mark": ["tea"], "notes": [["right", "zipDelayError: the other call completes", "mint"]]},
                {"say": "Then each source completes first, and the error comes at the end.",
                 "mark": ["tea"], "move": [["ts", "req", 800], ["hs", "kill", 2700]]},
                {"say": "Sandy takes a new jar, and Roger is on the ferry with his basket. In your code, which source can be empty?",
                 "mark": ["ferry"], "set": {"honey": {"broken": False}, "sandy": {"honey": True, "ribbon": True}}, "move": [["hs", "req", 300], ["sr", "req", 1800]]},
            ],
        },
    ],
}
