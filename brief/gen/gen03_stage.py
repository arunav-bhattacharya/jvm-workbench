"""The stage of lesson gen-03: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your fruit shop, with one crate of apples that you lend to a helper.
  The people      Minnie, who sorts the fruit, and Lloyd, who can eat no lemons.
  The stake       a lemon makes Lloyd ill, so he takes only from the crate of apples.
  The search      an apple is a fruit. So why is a crate of apples not a crate of fruit?
  The first fix   Minnie glues a second label on the crate. Nothing fails, until Lloyd bites.
  The turn        the danger is not the read, it is the hand that puts in. Close the crate with glass, and the label is true.
  The return      Lloyd takes an apple from the glass case. Which function of yours only looks?

What each object is in code: the crate is a list, the word on its label is the type argument, the second label is an unchecked cast, the steel box is a
Java array, and the glass case is a read-only list.
Each number in the text below is a number of the lesson text.

How code is said: `MutableList<Fruit>` is "a mutable list of fruit", `List<Fruit>` is "a list of fruit".

The crate is in the middle. Minnie is at the upper left, the guard or the glass case at the upper right, Lloyd at the lower right, and the lemons at the lower left.
"""

# "req" is an apple, "kill" is a lemon in the wrong place, "ping" is a question, "back" is an apple that goes out

MINNIE = {"shirt": "violet", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "right"}
LLOYD = {"shirt": "teal", "skin": "light", "hair": "#a5632f", "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric scene in a fruit shop. A crate with the label apples stands in the middle. A woman sorts fruit at the left, a man waits "
           "at the right, and a crate with lemons is in front.",
    "legend": [["an apple", "req"], ["a lemon", "kill"], ["a question", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "minnie": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Minnie", "opts": MINNIE},
        "crate": {"kind": "FruitCrate", "at": [0, 0], "phone": [0, 0], "name": "Your crate", "opts": {"label": "apples", "tone": "red", "goods": ["apple", "apple", "apple"]}},
        "guard": {"kind": "SignDoor", "at": [0, 13], "phone": [-1, 9], "name": "Door guard", "tag": "over", "opts": {"signs": ["label?"]}},
        "case": {"kind": "GlassCase", "at": [0, 13], "phone": [-1, 9], "name": "Glass case", "tag": "over", "opts": {"label": "fruit", "goods": ["apple", "apple", "apple"]}},
        "lloyd": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Lloyd", "opts": LLOYD},
        "lemons": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Lemons", "opts": {"label": "lemons", "goods": ["lemon", "lemon", "lemon", "lemon"]}},
        "maybe": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Box or nothing", "opts": {"label": "apples?", "goods": ["empty"]}},
    },
    "links": {
        "mc": ["minnie", "crate"], "cl": ["crate", "lloyd"], "gc": ["guard", "crate", {"variant": "dashed"}], "cg": ["crate", "case"],
        "ec": ["lemons", "crate"], "yc": ["maybe", "crate", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: class and type
            "part": 0,
            "title": "The same wood, two labels: the label says what may be in it",
            "chips": ["`String` and `String?`", "One class, many types", "The reverse is not safe"],
            "show": ["minnie", "crate", "guard", "lloyd", "maybe"],
            "beats": [
                {"say": "Lloyd loves apples, but a lemon makes him ill. So he takes only from the crate of apples.",
                 "mark": ["lloyd"], "move": [["cl", "req", 4200]]},
                {"say": "All your crates are the same wood. Only the labels are different, and one of them says: an apple, or nothing.",
                 "mark": ["crate", "maybe"]},
                {"say": "Can you give a full crate to somebody who expects an apple or nothing? Yes, nothing can go wrong.",
                 "mark": ["maybe"], "notes": [["left", "String? = String: compiles", "mint"]]},
                {"say": "The other way, the crate is perhaps empty.",
                 "mark": ["lloyd"], "notes": [["right", "String = String?: refused", "danger"]]},
                {"say": "In the code, the wood is the class, and the label is the type. Before you lend a crate, ask: can an allowed use go wrong?",
                 "mark": ["guard"], "move": [["gc", "ping", 900]]},
            ],
        },
        {   # chapter 2, part 2: invariance
            "part": 1,
            "title": "Minnie wants a crate of fruit, and yours has only apples",
            "chips": ["`List<Fruit> view = apples;`", "Read is safe, add is not", "Apple is a Fruit, so what?"],
            "show": ["minnie", "crate", "guard", "lloyd", "lemons"],
            "beats": [
                {"say": "Minnie needs a crate of fruit for one hour. You want to lend her yours: each apple is a fruit.",
                 "mark": ["minnie", "crate"]},
                {"say": "She looks into it and sees fruit. All is well.",
                 "mark": ["crate"], "move": [["mc", "ping", 300]]},
                {"say": "Then she finds a lemon on the floor, and puts it in. And a lemon is a fruit.",
                 "mark": ["minnie"], "move": [["mc", "kill", 2600]]},
                {"say": "In the code, a mutable list of apples is not a mutable list of fruit. This rule is invariance, and the guard stops it at the door.",
                 "mark": ["guard"], "set": {"guard": {"state": "stop"}}, "notes": [["left", "expected List<Fruit>, actual List<Apple>", "danger"]]},
                {"say": "Minnie looks at the guard, and then at a pot of glue.",
                 "mark": ["minnie"]},
            ],
        },
        {   # chapter 3, part 3: the unchecked cast. The first fix fails
            "part": 2,
            "title": "A second label with glue, and a lemon that nobody sees",
            "chips": ["`(List<Fruit>) (List<?>) apples`", "One crate, two labels", "It fails at a later read"],
            "callout": ["next", "Rule", "Do not cast one list type to another. The failure only moves to a later read."],
            "show": ["minnie", "crate", "guard", "lloyd", "lemons"],
            "beats": [
                {"say": "She glues fruit over your label. The guard frowns, but he lets it through with a warning.",
                 "mark": ["crate", "guard"], "set": {"crate": {"label": "fruit", "tone": "green"}}, "notes": [["left", "w: Unchecked cast", "sand"]]},
                {"say": "The lemon goes in. No bell, no noise, nothing.",
                 "mark": ["crate"], "set": {"crate": {"goods": ["apple", "apple", "lemon"]}}, "move": [["ec", "kill", 300]]},
                {"say": "In the evening, the light is off. Lloyd puts his hand into his crate, as each day, and he bites.",
                 "mark": ["lloyd"], "set": {"crate": {"label": "apples", "tone": "red"}}, "move": [["cl", "kill", 2800]],
                 "notes": [["right", "apples[1]: ClassCastException", "danger"]]},
                {"say": "In the code, it is one list with two names. The add is silent, and the read fails, in a line with no mistake.",
                 "mark": ["crate"]},
                {"say": "Can a crate not notice it itself?", "mark": ["crate"]},
            ],
        },
        {   # chapter 4, part 4: Java arrays
            "part": 3,
            "title": "A steel box lets you lend it, and rings when a lemon comes",
            "chips": ["`Fruit[] anyFruit = crate;`", "The JVM checks each store", "It fails when you run it"],
            "show": ["minnie", "crate", "guard", "lloyd", "lemons"],
            "set": {"crate": {"steel": True, "goods": ["apple", "apple"]}},
            "beats": [
                {"say": "Some old boxes can. They are steel, and each one knows what it was made for.",
                 "mark": ["crate"]},
                {"say": "The guard lets you lend it as a box of fruit. Minnie drops the lemon, and the box rings and throws it back.",
                 "mark": ["guard", "crate"], "set": {"crate": {"bell": True}}, "move": [["ec", "kill", 2800, "back"]],
                 "notes": [["left", "anyFruit[0]: ArrayStoreException", "danger"]]},
                {"say": "That is better, because Lloyd is safe. But it rings in front of the customers.",
                 "mark": ["lloyd"], "notes": [["right", "crate[0] is still Gala", "mint"]]},
                {"say": "In the code, this is a Java array. It keeps its element type, so the JVM can check late, and a list cannot.",
                 "mark": ["crate"]},
                {"say": "So is there a crate that you can always lend?", "mark": ["minnie"]},
            ],
        },
        {   # chapter 5, part 5: the read-only list. The turn and the return
            "part": 4,
            "title": "Behind glass, a case of apples is a case of fruit",
            "chips": ["`List<? extends Fruit>`", "Only values come out", "add does not compile"],
            "show": ["minnie", "crate", "case", "lloyd", "lemons"],
            "set": {"crate": {"steel": False, "bell": False, "goods": ["apple", "apple", "apple"]}},
            "beats": [
                {"say": "Look at the lemon again. The look into the crate did no harm, only the hand that put something in.",
                 "mark": ["lemons"]},
                {"say": "So you put glass around the apples. Everybody can look, and nobody can add.",
                 "mark": ["case"], "move": [["cg", "req", 500]], "notes": [["left", "display.add(lemon): does not compile", "danger"]]},
                {"say": "Now write fruit on the case. It is true for as long as you like.",
                 "mark": ["case"]},
                {"say": "In the code, a Kotlin list has no add, so a list of apples is also a list of fruit. Java uses a wildcard.",
                 "mark": ["case"], "notes": [["right", "val display: List<Fruit> = crate", "mint"]]},
                {"say": "Lloyd eats his apple with closed eyes. Which function of yours takes a crate, and only looks?",
                 "mark": ["lloyd"], "move": [["cl", "req", 400]]},
            ],
        },
    ],
}
