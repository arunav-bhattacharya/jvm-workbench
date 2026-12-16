"""The stage of lesson fp-02: one story in four chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/fp-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your amusement park, on the first day of a new roller coaster.
  The people      Marvin, the guard at the gate, and Jenny, a girl who is small and who wants to ride.
  The stake       each ride has different rules, and no child must get into the wrong car.
  The search      one thick book of rules for all rides. Marvin reads it, and the line gets long.
  The first fix   he learns the rules by heart, and mixes the rides.
  The turn        each rule is a card, and a ride is a ring with cards. A new ride is a new ring, and nobody writes a new book.
  The return      Jenny grew, the same card says yes, and the count of the day is right. Which list of ifs in your code is a ring of cards?

What each object is in code: a card is a function value, the ring is a list of functions, the yellow note on a card is a captured value,
the board with the count is a captured variable, and the guards are threads.
Each number in the text below is a number of the lesson text.

How code is said: lambda is "lambda", `var` is "var".

Marvin is in the middle, the ring of cards at the upper left, the line of guests at the lower left, the roller coaster at the upper right,
the count at the lower right.
"""

# "req" is a guest who goes through, "kill" is a guest who must not go, or a lost count, "mine" is a card

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric amusement park with a red roller coaster. A guard stands in the middle, with a ring of cards next to him. "
           "A line of guests waits, with a small girl in front. A board shows the count of the day.",
    "legend": [["a guest who goes in", "req"], ["a no, or a lost count", "kill"], ["a card", "mine"]],
    "view": {"wide": [-350, -222, 700, 440], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -202], "phone": [0, -202]},
        "right": {"wide": [196, -202], "phone": [0, -171]},
    },
    "things": {
        "ring": {"kind": "CardRing", "at": [-13, 0], "phone": [-9, 0], "name": "Card ring", "opts": {"cards": 3, "word": "height"}},
        "marvin": {"kind": "Visitor", "at": [0, 0], "phone": [0, 0], "name": "Marvin", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "cap": "#e0762f", "face": "left"}},
        "jenny": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Jenny", "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "bun": True, "face": "right"}},
        "line": {"kind": "Crowd", "at": [0, -13], "phone": [2, -10], "name": "Guests", "opts": {"people": 5}},
        "ride": {"kind": "RollerCoaster", "at": [0, 13], "phone": [0, 8], "name": "Roller coaster"},
        "count": {"kind": "Tally", "at": [13, 0], "phone": [9, 0], "name": "Count", "opts": {"total": "0"}},
    },
    "links": {
        "rm": ["ring", "marvin"],
        "jm": ["jenny", "marvin"],
        "lm": ["line", "marvin"],
        "mr": ["marvin", "ride"],
        "mc": ["marvin", "count"],
    },
    "steps": [
        {   # chapter 1, part 1: a function is a value
            "part": 0,
            "title": "Each rule is a card, and each ride has its own ring",
            "chips": ["`(Dish) -> Problem?`", "A check is a value in a list", "One long method with ifs"],
            "show": ["ring", "marvin", "jenny", "ride"],
            "set": {"ring": {"cards": 1, "word": "rules"}},
            "beats": [
                {"say": "A new roller coaster opens in your park today, and Jenny wants to be first. Is she tall enough?",
                 "mark": ["jenny"]},
                {"say": "Marvin, your guard, has one thick book for all rides. He turns the pages, and the line gets long.",
                 "mark": ["marvin"]},
                {"say": "So you write each rule on a card, for example the height. Each ride gets its own ring.",
                 "mark": ["ring"], "set": {"ring": {"cards": 3, "word": "height"}}, "notes": [["right", "everyone, Sam, Alex: three lists", "mint"]]},
                {"say": "The first card stops Jenny. She comes back next year.".replace("next year", "when she is taller"), "mark": ["jenny"], "move": [["jm", "req", 100], ["jm", "kill", 1500, "back"]],
                 "notes": [["left", "the first check that fails wins", "plain"]]},
                {"say": "In the code, a card is a function, and the ring is a list. How do you write such a card?", "mark": ["ring"]},
            ],
        },
        {   # chapter 2, part 2: four forms
            "part": 1,
            "title": "Four ways to write one card",
            "chips": ["A lambda, or `::isTooSlow`", "Four forms, one type", "A return in a lambda"],
            "show": ["ring", "marvin", "line", "ride"],
            "set": {"ring": {"cards": 4, "word": "height"}},
            "beats": [
                {"say": "You write a short rule directly on the card. That is a lambda.",
                 "mark": ["ring"], "notes": [["left", "{ minutes -> minutes > 60 }", "plain"]]},
                {"say": "Some rules already hang on the wall, with a name. Then the card gives only the name.",
                 "mark": ["marvin"], "move": [["rm", "mine", 2500]], "notes": [["right", "::isTooSlow, Guest::waits", "plain"]]},
                {"say": "In the code, this is a reference. All forms have the same type, so Marvin reads each card in the same way.",
                 "mark": ["ring"]},
                {"say": "One small trap: the last line of a lambda is its answer, and a plain `return` does not compile there.",
                 "voice": "One small trap: the last line of a lambda is its answer, and a plain return does not compile there.",
                 "mark": ["ring"], "notes": [["left", "'return' is prohibited here", "danger"]]},
                {"say": "Cards are cheap, you think. Then you look into the bin.", "mark": ["marvin"]},
            ],
        },
        {   # chapter 3, part 3: capture
            "part": 2,
            "title": "A card with a note on it is a new card each time",
            "chips": ["`{ it + extra }` captures", "A captured value is a field", "Millions of new objects"],
            "callout": ["insight", "Remember", "A lambda that captures nothing was one object for all calls. A lambda that captures makes a new object each time."],
            "show": ["ring", "marvin", "line", "ride"],
            "set": {"ring": {"cards": 1, "word": "height"}},
            "beats": [
                {"say": "It is full of cards with yellow notes. On a rainy day, a rule is different, so it gets a note.",
                 "mark": ["ring"], "set": {"ring": {"note": True}}},
                {"say": "A card with no note stays on the ring, all day.",
                 "mark": ["marvin"], "set": {"ring": {"note": False}}, "move": [["rm", "mine", 800]], "notes": [["left", "no capture: the same object", "mint"]]},
                {"say": "But each note needs its own card, and after the guest the card goes into the bin.",
                 "mark": ["ring"], "set": {"ring": {"note": True}}, "move": [["rm", "mine", 300], ["rm", "mine", 1500], ["rm", "mine", 2700]],
                 "notes": [["right", "a capture: a new object", "danger"]]},
                {"say": "In the code, the note is a value from outside the lambda. A new object keeps it in a field.", "mark": ["ring"]},
                {"say": "In a hot loop, this counts. And what if the note is a number that changes?", "mark": ["marvin"]},
            ],
        },
        {   # chapter 4, part 4: a captured var, and the return
            "part": 3,
            "title": "Four guards write on one board, and guests disappear",
            "chips": ["`var total` in a lambda", "All of them share one box", "Two threads, one lost count"],
            "show": ["ring", "marvin", "line", "ride", "count"],
            "set": {"marvin": {"name": "Guards"}, "line": {"people": 6}},
            "beats": [
                {"say": "Then the card says only: the number is on the board.",
                 "mark": ["count"], "move": [["mc", "ping", 2400]], "set": {"count": {"total": "41"}}},
                {"say": "Four guards count with such a card. Two of them read forty-one, the two write forty-two, and one guest is lost.",
                 "mark": ["marvin"], "move": [["mc", "kill", 3200], ["mc", "kill", 3600]], "set": {"count": {"total": "42"}}, "notes": [["left", "1,000,000 expected, 347,057 counted", "danger"]]},
                {"say": "In the code, a captured `var` is one box, and all threads share it. It is not local any more.",
                 "voice": "In the code, a captured var is one box, and all threads share it. It is not local any more.", "mark": ["count"]},
                {"say": "So each guard counts for himself, and in the evening you add the four numbers. Jenny is tall now, and she rides.",
                 "mark": ["count", "ride"], "set": {"ride": {"car": 1}}, "notes": [["right", "each task has its own var: 1,000,000", "mint"]]},
                {"say": "In your code, which lambda changes a variable outside it?", "mark": ["ring"]},
            ],
        },
    ],
}
