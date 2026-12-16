"""The stage of lesson perf-02: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/perf-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your fish and chips shop at the sea, next to the pier of the last boat.
  The people      Hattie, who cooks, and Kenny, who must catch the boat to his island.
  The stake       the last boat leaves soon, and Kenny wants to eat before it goes.
  The search      Hattie is good, so why does one fish take so long?
  The first fix   she tries to copy a full page of the book onto her card. It does not fit, because it also tells what to do in a fire.
  The turn        she puts the text for the fire on a page of its own. Now all is on one card, and she sees which steps she can leave out.
  The return      Kenny eats on the boat. Which hot method of yours has a long text for a case that nearly never comes?

What each object is in code: Hattie is C2, the book holds the methods of your program, her card is one piece of machine code,
the bottles are the types that came to a call, and the press is an intrinsic.
Each number in the text below is a number of the lesson text.

Hattie is in the middle, between the book and Kenny. The boat is at the upper right, and the thing of the chapter is in front.
"""

# "req" is an order, "back" is fish and chips, "write" is a text that goes onto the card, "kill" is a step back to the book

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric fish and chips shop. A woman with a striped apron stands behind a counter with a fryer. An open book, a small ship on the water, and a man who waits are around her.",
    "legend": [["an order", "req"], ["fish and chips", "back"], ["a text for the card", "write"], ["a step back to the book", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "book": {"kind": "RecipeBook", "at": [-13, 0], "phone": [-8, 0], "name": "Book", "tag": "over"},
        "hattie": {"kind": "FryCook", "at": [0, 0], "phone": [0, 0], "name": "Hattie", "opts": {"fish": True}},
        "kenny": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Kenny", "opts": {"shirt": "yellow", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "boat": {"kind": "Ship", "at": [0, 13], "phone": [0, 8], "name": "Last boat", "tag": "over", "opts": {"load": True}},
        "card": {"kind": "StepCard", "at": [0, -13], "phone": [0, -8], "name": "Hattie's card"},
        "fry": {"kind": "ChipPress", "at": [0, -13], "phone": [0, -8], "name": "Chip press"},
        "sauce": {"kind": "SauceTray", "at": [0, -13], "phone": [0, -8], "name": "Sauces"},
        "rice": {"kind": "Burner", "at": [0, -13], "phone": [0, -8], "name": "Pot of rice"},
    },
    "links": {
        "hb": ["hattie", "book"],
        "hk": ["hattie", "kenny"],
        "kb": ["kenny", "boat", {"variant": "dashed"}],
        "hc": ["card", "hattie"],
        "hf": ["fry", "hattie"],
        "hs": ["sauce", "hattie"],
        "hr": ["rice", "hattie"],
    },
    "steps": [
        {   # chapter 1, part 1: inlining: copy a small method into its caller. The stake
            "part": 0,
            "title": "Page twelve does not fit on her card, because of a fire",
            "chips": ["`check(words)`", "C2 copies small methods", "The error text counts too"],
            "show": ["book", "hattie", "kenny", "boat", "card"],
            "beats": [
                {"say": "Kenny orders fish. His boat is the last one tonight, and it leaves soon.",
                 "mark": ["kenny"], "move": [["hk", "req", 1200, "back"]]},
                {"say": "Hattie's card says: make the batter of page twelve. So she runs to the book each time.",
                 "mark": ["hattie"], "move": [["hb", "req", 900], ["hb", "req", 2200, "back"]]},
                {"say": "She tries to copy the page. It is too long, because half of it says what to do in a fire.",
                 "mark": ["card"], "move": [["hb", "write", 700, "back"], ["hc", "kill", 2400, "back"]],
                 "notes": [["left", "check (49 bytes): too big", "danger"]]},
                {"say": "So she puts the text for the fire on a page of its own. Now the batter fits.",
                 "mark": ["card"], "move": [["hc", "write", 900, "back"]],
                 "notes": [["right", "shortCheck (21 bytes): inline", "mint"]]},
                {"say": "In the code, the fire is the text of your exception, and the copy has the name inlining.",
                 "mark": ["book"]},
            ],
        },
        {   # chapter 2, part 2: what C2 can do after the copy
            "part": 1,
            "title": "With both texts on one card, she sees that she needs no bowl",
            "chips": ["`new Range(low, high)`", "After the copy, C2 sees it all", "The object can go away"],
            "show": ["book", "hattie", "kenny", "boat", "card"],
            "set": {"hattie": {"bowl": True}},
            "beats": [
                {"say": "The page says: put the batter in a bowl. The card says: take it out again.",
                 "mark": ["card"]},
                {"say": "Now both lines are under each other, and Hattie laughs. She puts it directly on the fish, with no bowl.",
                 "mark": ["hattie"], "set": {"hattie": {"bowl": False}}},
                {"say": "In the code, the bowl is an object for two numbers. C2 saw that it never leaves the method, so it did not make it.",
                 "voice": "In the code, the bowl is an object for two numbers. C two saw that it never leaves the method, so it did not make it.",
                 "mark": ["card"],
                 "notes": [["left", "not inlined: 32.0 bytes a call", "danger"], ["right", "inlined: 0.0 bytes a call", "mint"]]},
                {"say": "The call itself costs little. The real gain is what she can leave out.",
                 "mark": ["hattie"]},
                {"say": "The fish is in the oil. Which sauce does Kenny want?",
                 "mark": ["kenny"]},
            ],
        },
        {   # chapter 3, part 3: C2 bets on the types it has seen at each call
            "part": 2,
            "title": "Two bottles stand ready, and for the third she must walk",
            "chips": ["`b.millis()`", "One or two types: copied in", "Three types: a slow lookup"],
            "show": ["book", "hattie", "kenny", "boat", "sauce"],
            "beats": [
                {"say": "Nearly all guests take the red sauce. So the bottle stands next to her hand, and she only looks: red?",
                 "mark": ["sauce"]},
                {"say": "A second one finds its place too. Two looks, and still no walk.",
                 "mark": ["sauce"], "set": {"sauce": {"n": 2}},
                 "notes": [["left", "one type: 764 to 877 ns", "mint"]]},
                {"say": "With a third one, she gives up, and walks to the shelf.",
                 "mark": ["hattie"], "set": {"sauce": {"n": 3}}, "move": [["hb", "req", 900], ["hb", "req", 2300, "back"]],
                 "notes": [["right", "three types: 4,150 to 4,542 ns", "danger"]]},
                {"say": "In the code, the sauces are the types at one call. The word final does not help, because C2 must still ask which class comes.",
                 "voice": "In the code, the sauces are the types at one call. The word final does not help, because C two must still ask which class comes.",
                 "mark": ["sauce"]},
                {"say": "This counts in a loop with millions of laps. Kenny takes red, but he does not want chips.",
                 "mark": ["kenny"]},
            ],
        },
        {   # chapter 4, part 4: when a bet loses: uncommon traps and deoptimization
            "part": 3,
            "title": "Kenny wants rice, and her card has no line for it",
            "chips": ["`if (folded[i])`, never true", "C2 leaves the branch out", "Then it comes, and C2 starts again"],
            "show": ["book", "hattie", "kenny", "boat", "rice"],
            "beats": [
                {"say": "Nobody ever asked for rice. So her card says only: put the chips next to the fish.",
                 "mark": ["hattie"]},
                {"say": "She does not guess. She puts the card away, takes the book, and goes on from the exact line where she was.",
                 "mark": ["book"], "move": [["hk", "req", 400, "back"], ["hb", "kill", 1700]],
                 "notes": [["left", "unstable_if: made not entrant", "sand"]]},
                {"say": "Kenny gets his rice. She lost two steps, and not the order.",
                 "mark": ["rice"], "move": [["hr", "back", 800]]},
                {"say": "In the code, that is a deoptimization. Then the compiler makes a new card, and the rice is on it.",
                 "mark": ["hattie"], "move": [["hc", "write", 900, "back"]],
                 "notes": [["right", "phase 2: new code after 4 ms", "mint"]]},
                {"say": "But when the same card goes away each hour, look at it. Outside, the boat gives a signal.",
                 "mark": ["boat"]},
            ],
        },
        {   # chapter 5, part 5: intrinsics: JDK methods with ready machine code. The return
            "part": 4,
            "title": "She does not cut the potatoes by hand, so he is on the boat",
            "chips": ["Your own loop over bytes", "`Arrays.equals` has ready code", "Use the method of the JDK"],
            "callout": ["next", "Rule", "In hot code, call the method of the JDK, and keep the rare text out."],
            "show": ["book", "hattie", "kenny", "boat", "fry"],
            "beats": [
                {"say": "Kenny says: some chips too, please, for the trip. A new cook takes a knife now.",
                 "mark": ["kenny"], "move": [["hk", "req", 900, "back"]]},
                {"say": "Hattie pulls the lever of the press, one time. Somebody built this machine for one job only.",
                 "mark": ["fry"], "move": [["hf", "back", 900]]},
                {"say": "In the code, that is an intrinsic. The JVM does not compile this method, it puts ready machine code in its place.",
                 "mark": ["fry"],
                 "notes": [["left", "own loop, 64 KB: 19 to 41 microseconds", "danger"], ["right", "Arrays.equals: 2.3 to 4.1", "mint"]]},
                {"say": "The boat leaves, and Kenny eats his fish in the wind.",
                 "mark": ["boat"], "set": {"hattie": {"cone": True, "fish": False}}, "move": [["hk", "back", 400], ["kb", "back", 1800]]},
                {"say": "Which hot method of yours has a long text for a case that nearly never comes?",
                 "mark": ["hattie"]},
            ],
        },
    ],
}
