"""The stage of lesson gen-09: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-09.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the office of your fruit shop, with a cabinet of drawers. Each drawer has a word on it.
  The people      Norbert, who runs for the things, and Harriet, who writes the words.
  The stake       a customer wants her apples now, because her train leaves soon.
  The search      how much must be on the label, so that Norbert finds the right shelf?
  The first fix   one short word for each drawer. Then the shop gets a second shelf, and the new card throws the old one out.
  The turn        write the full label as the key: shelf of apples.
  The return      Norbert finds the apples, and the customer is on her train.

What each object is in code: the cabinet is a map, the short word is a `KClass`, the full label is a `KType`, the thick book is the library
kotlin-reflect, and the small box with a lid is a subclass with no name.
Each number in the text below is a number of the lesson text.

How code is said: `KClass` is "a Kotlin class object", `KType` is "a type object", `out` is "out", `null` is "null".

The cabinet is in the middle. Norbert is at the upper left, Harriet at the upper right, the thing at the lower right, and the card at the lower left.
"""

# "req" is a thing that is found, "kill" is the wrong thing, "ping" is a question, "write" is a word on a card

NORBERT = {"shirt": "green", "skin": "deep", "hair": "#2a211b", "face": "right"}
HARRIET = {"shirt": "pink", "skin": "light", "hair": "#8a8f99", "bun": True, "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office. A cabinet with three drawers stands in the middle. A man looks for something at the left, a woman writes cards at "
           "the back, and a crate is at the right.",
    "legend": [["a thing", "req"], ["the wrong thing", "kill"], ["a question", "ping"], ["a word on a card", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "norbert": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Norbert", "opts": NORBERT},
        "wall": {"kind": "DrawerWall", "at": [0, 0], "phone": [0, 0], "name": "Cabinet", "opts": {"words": ["scale", "stamp", "shelf"]}},
        "harriet": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Harriet", "tag": "over", "opts": HARRIET},
        "shelf": {"kind": "FruitCrate", "at": [13, 0], "phone": [8, 0], "name": "Shelf", "opts": {"label": None, "goods": ["apple", "apple", "apple"]}},
        "card": {"kind": "RuleCard", "at": [0, -13], "phone": [1, -9], "name": "Card", "opts": {"word": "shelf", "tone": "blue", "lines": 0}},
    },
    "links": {
        "nw": ["norbert", "wall"], "ws": ["wall", "shelf"], "hw": ["harriet", "wall", {"variant": "dashed"}], "cw": ["card", "wall", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: KClass and KType
            "part": 0,
            "title": "One short word, or the full label: two different cards",
            "chips": ["`String.class`", "A class, or a full type", "A short word loses a lot"],
            "show": ["norbert", "wall", "harriet", "shelf", "card"],
            "beats": [
                {"say": "A customer wants her apples, and her train leaves soon. Norbert runs to the office, to the cabinet with the drawers.",
                 "mark": ["norbert", "wall"], "move": [["nw", "ping", 3400]]},
                {"say": "Harriet writes the cards. She likes one short word: shelf.",
                 "mark": ["harriet", "card"], "move": [["hw", "write", 1500]]},
                {"say": "A full label says more: a shelf of apples, and perhaps it is empty.",
                 "mark": ["shelf"], "notes": [["left", "typeOf: arguments: 1, nullable: true", "mint"]]},
                {"say": "In the code, the short word is a Kotlin class object. The full label is a type object, and only code that says type of can write it.",
                 "mark": ["card"], "notes": [["right", "List<String>::class: refused", "danger"]]},
                {"say": "A thing in your hand has no label. Can it tell you at least its short word?",
                 "mark": ["norbert"]},
            ],
        },
        {   # chapter 2, part 2: KClass<out T>
            "part": 1,
            "title": "Ask a thing what it is, and you learn: some kind of fruit",
            "chips": ["`Class<? extends Fruit> c`", "A value gives an out class", "null has no class"],
            "show": ["norbert", "wall", "harriet", "shelf", "card"],
            "set": {"card": {"word": "fruit?", "tone": "grey"}},
            "beats": [
                {"say": "It can. Norbert holds it up and asks: what are you, and it says: apple.",
                 "mark": ["norbert", "shelf"], "notes": [["left", "Gala: Apple, Eureka: Lemon", "mint"]]},
                {"say": "But before he asks, what can Harriet write down? Only this: some kind of fruit.",
                 "mark": ["harriet", "card"], "move": [["hw", "write", 2800]]},
                {"say": "When she copies a word from the list, she knows it exactly.",
                 "mark": ["harriet"]},
                {"say": "In the code, a class that you ask from a value has an out in its type. A class that you write by its name is exact.",
                 "mark": ["card"], "notes": [["right", "KClass<Fruit> = fruit::class: refused", "danger"]]},
                {"say": "And if Norbert's hand is empty? Nothing answers, because null has no class.",
                 "mark": ["norbert"]},
            ],
        },
        {   # chapter 3, part 3: check, cast, java
            "part": 2,
            "title": "Hold the card next to the thing, and it tells you yes or no",
            "chips": ["`c.isInstance(fruit)`", "A real check, a real cast", "Int has two classes"],
            "show": ["norbert", "wall", "harriet", "shelf", "card"],
            "set": {"card": {"word": "apple", "tone": "green"}},
            "beats": [
                {"say": "What is a card with one word good for? Norbert holds it next to a thing.",
                 "mark": ["norbert", "card"]},
                {"say": "An apple fits, and a lemon does not. The card does not guess, it looks.",
                 "mark": ["shelf"], "notes": [["left", "isInstance: true, safeCast to Lemon: null", "mint"]]},
                {"say": "The Java shop has the same card on its own paper.",
                 "mark": ["card"], "move": [["cw", "write", 900]]},
                {"say": "In the code, the class object is in the program, so its cast is a real check. A cast to a bare `T` checks nothing.",
                 "voice": "In the code, the class object is in the program, so its cast is a real check. A cast to a bare T checks nothing.",
                 "mark": ["card"]},
                {"say": "Only one word has two cards: the whole number. One is for the small number, and one for the object.",
                 "mark": ["harriet"], "notes": [["right", "int, and class java.lang.Integer", "sand"]]},
            ],
        },
        {   # chapter 4, part 4: kotlin-reflect
            "part": 3,
            "title": "For more than a word, you need the thick book",
            "chips": ["`kotlin-reflect`", "Names need no library", "It fails at run time"],
            "show": ["norbert", "wall", "harriet", "shelf", "card"],
            "set": {"card": {"word": "book", "tone": "red", "lines": 3}},
            "beats": [
                {"say": "Norbert wants to know more. What parts does the scale have, and who makes it?",
                 "mark": ["norbert"], "move": [["nw", "ping", 1200]]},
                {"say": "The cabinet is silent. Harriet points to a thick book, and the book is not in the house.",
                 "mark": ["harriet", "card"], "notes": [["left", "KotlinReflectionNotSupportedError", "danger"]]},
                {"say": "Nobody told him before. He learned it now, with his hand in the empty place.",
                 "mark": ["card"]},
                {"say": "In the code, the book is the library Kotlin reflect. Your code compiles without it, and the call fails when it runs.",
                 "mark": ["card"], "notes": [["right", "the jar has about 3.8 MB", "plain"]]},
                {"say": "For names and checks, you do not need it. For the apples, the cabinet is enough, or so he thinks.",
                 "mark": ["wall"]},
            ],
        },
        {   # chapter 5, part 5: the KType key. The first fix fails, then the turn
            "part": 4,
            "title": "Two shelves, one word: the lemons throw the apples out",
            "chips": ["`byType.put(type, apples)`", "The full type is the key", "The second one replaces"],
            "callout": ["next", "Rule", "A key with one word is for a plain type. Use the full type when it has an argument."],
            "show": ["norbert", "wall", "harriet", "shelf", "card"],
            "set": {"card": {"word": "shelf", "tone": "blue", "lines": 0}, "wall": {"words": ["scale", "stamp", "shelf"]}},
            "beats": [
                {"say": "He pulls the drawer with the word shelf, and runs. At the shelf are lemons!",
                 "mark": ["norbert", "shelf"], "set": {"wall": {"open": 2, "goods": [None, None, "note"]}, "shelf": {"goods": ["lemon", "lemon", "lemon"]}}, "move": [["ws", "kill", 2600]],
                 "notes": [["left", "by class: cards = 1", "danger"]]},
                {"say": "The shop has two shelves since Monday. Harriet wrote shelf one more time, and the new card took the place of the old one.",
                 "mark": ["harriet"]},
                {"say": "Now she writes the full label on each drawer.",
                 "mark": ["wall"], "set": {"wall": {"words": ["scale", "apples", "lemons"], "open": None}}, "move": [["hw", "write", 900]], "notes": [["right", "by type: cards = 2", "mint"]]},
                {"say": "In the code, the key is the type object, and it has the type argument in it. Ask with exactly the same type, or you get null.",
                 "mark": ["wall"]},
                {"say": "Norbert runs again.", "mark": ["norbert"]},
            ],
        },
        {   # chapter 6, part 6: the super type token, and the return
            "part": 5,
            "title": "The Java shop writes its label on the lid of a tiny box",
            "chips": ["`new TypeRef<Shelf<Apple>>(){}`", "A declaration keeps its type", "Without the braces: no type"],
            "show": ["norbert", "wall", "harriet", "shelf", "card"],
            "set": {"wall": {"words": ["scale", "apples", "lemons"]}, "card": {"word": "lid", "tone": "green", "lines": 2}, "shelf": {"goods": ["apple", "apple", "apple"]}},
            "beats": [
                {"say": "The Java shop has a cabinet too, but nobody there can write a full label.",
                 "mark": ["wall"]},
                {"say": "They found a trick. A thing loses its label, but a lid keeps its print.",
                 "mark": ["card"]},
                {"say": "So they make a tiny empty box, only for its lid, and read the words from there.",
                 "mark": ["card"], "move": [["cw", "write", 700]], "notes": [["left", "token: java.util.List<java.lang.String>", "mint"]]},
                {"say": "In the code, two braces make a subclass with no name. Its declaration keeps the type argument, and the token reads it.",
                 "mark": ["card"], "notes": [["right", "in a generic method: java.util.List<T>", "sand"]]},
                {"say": "The train whistles, and the customer sits in it with her apples. Which map of yours has a key with one word?",
                 "mark": ["norbert", "shelf"], "move": [["ws", "req", 900]]},
            ],
        },
    ],
}
