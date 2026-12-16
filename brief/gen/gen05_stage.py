"""The stage of lesson gen-05: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the yard behind your fruit shop, with boxes for old fruit.
  The people      Hope, who sorts the old fruit, and Dudley, who cooks apple sauce for a school.
  The stake       the school gets its sauce at noon, and one lemon makes all of it sour.
  The search      Hope asks for a box for apples, and the yard has only a box for all fruit. May she use it?
  The first fix   "then each box can be each box": a lemon falls into the sauce pot.
  The turn        ask what a thing does: does it take from you, or does it give to you? The direction decides.
  The return      the sauce is sweet at noon. Which parameter of yours only takes?

What each object is in code: the green box is a consumer, the blue pot is a consumer for apples only, the scales are a comparator, the crate of old
apples is a producer, and the small door at the bottom is a method that returns `T`.
Each number in the text below is a number of the lesson text.

How code is said: `in` is "in", `Bin<Fruit>` is "a bin of fruit", `T` is "T", PECS is not said.

The box is in the middle. The old apples are at the upper left, Hope at the upper right, Dudley at the lower right, and the pot or the scales at the lower left.
"""

# "req" is a piece of fruit, "kill" is a lemon in the wrong place, "ping" is a question, "back" is an answer

HOPE = {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}
DUDLEY = {"shirt": "orange", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric yard. A green box for old fruit stands in the middle with an open lid. A crate of old apples is at the left. A woman "
           "sorts the fruit, and a man waits at the right. A blue pot is in front.",
    "legend": [["fruit goes in", "req"], ["a lemon in the wrong place", "kill"], ["a question", "ping"], ["an answer", "back"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "apples": {"kind": "FruitCrate", "at": [-13, 0], "phone": [-9, 1], "name": "Old apples", "opts": {"label": "apples", "tone": "red", "goods": ["brown", "apple", "brown"]}},
        "bin": {"kind": "CompostBox", "at": [0, 0], "phone": [0, 0], "name": "Old fruit box", "opts": {"sign": "fruit", "goods": ["brown", "lemon"]}},
        "hope": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Hope", "tag": "over", "opts": HOPE},
        "dudley": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Dudley", "opts": DUDLEY},
        "pot": {"kind": "CompostBox", "at": [0, -13], "phone": [1, -9], "name": "Sauce pot", "opts": {"sign": "apples", "tone": "blue", "goods": ["apple", "apple"]}},
        "scales": {"kind": "PairScale", "at": [0, -13], "phone": [1, -9], "name": "Scales", "opts": {"card": "fruit"}},
    },
    "links": {
        "ab": ["apples", "bin"], "hb": ["hope", "bin", {"variant": "dashed"}], "db": ["dudley", "bin", {"variant": "dashed"}],
        "pb": ["bin", "pot", {"variant": "dashed"}], "sb": ["scales", "bin", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: contravariance. The first fix fails at its end
            "part": 0,
            "title": "She asks for an apple box, and the box for all fruit is right",
            "chips": ["`Bin<? super Apple>`", "The arrow turns around", "A lemon in the apple pot"],
            "show": ["apples", "bin", "hope", "dudley", "pot"],
            "beats": [
                {"say": "Dudley cooks apple sauce for a school, and it must be sweet at noon. Hope throws the old apples away.",
                 "mark": ["dudley", "hope"]},
                {"say": "She asks for a box for apples. The yard has only a box for all fruit, and that is even better: it takes her apples too.",
                 "mark": ["bin"], "move": [["ab", "req", 3400]], "notes": [["left", "throwOut(apples, compost): 180 g, 150 g", "mint"]]},
                {"say": "So may each box take the place of each box? A boy tries it, and drops a lemon into the sauce pot.",
                 "mark": ["pot"], "set": {"pot": {"goods": ["apple", "lemon"]}}, "move": [["pb", "kill", 3600]], "notes": [["right", "Bin<Fruit> = appleBin: refused", "danger"]]},
                {"say": "In the code, a bin of fruit passes as a bin of apples, and not the other way. You write in before `T`.",
                 "voice": "In the code, a bin of fruit passes as a bin of apples, and not the other way. You write in before T.",
                 "mark": ["bin"]},
            ],
        },
        {   # chapter 2, part 2: Comparator
            "part": 1,
            "title": "One pair of scales puts the apples in order, and the lemons",
            "chips": ["`Comparator<? super Apple>`", "It takes two values in", "Comparator<Apple> is strict"],
            "show": ["apples", "bin", "hope", "dudley", "scales"],
            "set": {"scales": {"left": "apple", "right": "apple", "low": "left"}},
            "beats": [
                {"say": "Dudley empties the pot, and starts again. Now he wants the light apples first.",
                 "mark": ["dudley"]},
                {"say": "Must he buy scales for apples? The old ones say fruit, and they take two apples in.",
                 "mark": ["scales"], "notes": [["left", "byWeight: Fuji 150 g, Gala 180 g", "mint"]]},
                {"say": "After lunch, they weigh lemons. The scales do not change, because they only take, and they never give a fruit back.",
                 "mark": ["scales"], "set": {"scales": {"left": "lemon", "right": "lemon"}}},
                {"say": "In the code, this is a comparator of fruit. It is a Java interface, with no in on it, so you write the in at the use.",
                 "mark": ["scales"], "notes": [["right", "Comparator<Apple> = byWeight: refused", "danger"]]},
                {"say": "What if a thing takes and gives?", "mark": ["hope"]},
            ],
        },
        {   # chapter 3, part 3: function types
            "part": 2,
            "title": "Take more than you must, and give exactly what you promise",
            "chips": ["`(Fruit) -> String`", "Wide in, narrow out", "A worker who takes less"],
            "show": ["apples", "bin", "hope", "dudley", "scales"],
            "set": {"scales": {"left": "apple", "right": None, "low": "left"}},
            "beats": [
                {"say": "Hope does the two. You give her an apple, and she gives you a card with the price.",
                 "mark": ["hope"], "move": [["hb", "req", 1300, "back"], ["hb", "back", 3500]]},
                {"say": "You looked for somebody who does apples. She does each fruit, so she is right for the job.",
                 "mark": ["hope", "apples"]},
                {"say": "You wanted any paper back. She gives a price card, and that is also right.",
                 "mark": ["scales"], "notes": [["left", "price card for Fuji", "mint"]]},
                {"say": "In the code, a function type has in on its parameter, and out on its result. A function of fruit passes as a function of apples.",
                 "mark": ["hope"]},
                {"say": "Somebody who does only apples is wrong for fruit: you will bring him a lemon.",
                 "mark": ["dudley"], "notes": [["right", "expected (Fruit), actual (Apple)", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: positions with in
            "part": 3,
            "title": "Dudley wants a small door in the box, and he gets a lemon",
            "chips": ["`T peek();`", "T only where values go in", "T as a result"],
            "callout": ["next", "Rule", "With in, a T can go into the type. It cannot come out."],
            "show": ["apples", "bin", "hope", "dudley", "pot"],
            "set": {"pot": {"goods": ["apple", "apple"]}},
            "beats": [
                {"say": "The pot needs one more apple. Dudley looks at the box, and cuts a small door at the bottom.",
                 "mark": ["dudley"], "set": {"bin": {"hole": True}}},
                {"say": "Hope told him that this is her apple box. So he puts his hand in, and pulls out half a lemon.",
                 "mark": ["bin", "dudley"], "move": [["db", "kill", 3400, "back"]]},
                {"say": "Nobody lied. It is an apple box for the hand that puts in, and not for the hand that takes out.",
                 "mark": ["bin"]},
                {"say": "In the code, in is a promise: open top, no door. The compiler stops each member that gives a `T` out.",
                 "voice": "In the code, in is a promise: open top, no door. The compiler stops each member that gives a T out.",
                 "mark": ["bin"], "set": {"bin": {"hole": False}}, "notes": [["left", "peek(): T occurs in 'out' position", "danger"], ["right", "drop(item: T) is correct", "mint"]]},
                {"say": "So where may he take from?", "mark": ["dudley"]},
            ],
        },
        {   # chapter 5, part 5: producer extends, consumer super. The turn and the return
            "part": 4,
            "title": "One gives and one takes: ask for the direction first",
            "chips": ["`? extends T` or `? super T`", "From gives, to takes", "A lemon into a list of apples"],
            "show": ["apples", "bin", "hope", "dudley", "pot"],
            "set": {"apples": {"goods": ["apple", "apple", "apple"]}},
            "beats": [
                {"say": "From the crate. It gives, and the box takes: look at the hand, and you know the rule.",
                 "mark": ["apples", "bin"], "move": [["ab", "req", 1500]]},
                {"say": "A thing that gives may be more exact: apples, where you wanted fruit. A thing that takes may be wider.",
                 "mark": ["apples", "bin"]},
                {"say": "In the code, a producer gets extends, and a consumer gets super. In Kotlin, the same two words are out and in.",
                 "mark": ["hope"], "notes": [["left", "copyInto: [Eureka, Gala, Fuji]", "mint"], ["right", "fruit into a List<Apple>: refused", "danger"]]},
                {"say": "And if it gives and takes, use the plain `T`.",
                 "voice": "And if it gives and takes, use the plain T.",
                 "mark": ["pot"]},
                {"say": "At noon, the sauce is sweet, and a small boy asks for more. Which parameter of yours only takes?",
                 "mark": ["dudley"]},
            ],
        },
    ],
}
