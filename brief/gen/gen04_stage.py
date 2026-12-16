"""The stage of lesson gen-04: one story in four chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the sidewalk in front of your fruit shop, with a machine that gives fruit.
  The people      Homer, who fills the machine, and Zelda, a girl with one coin.
  The stake       Zelda has one coin, and she wants a piece of fruit for her way to school.
  The search      may an apple machine have the sign "fruit"?
  The first fix   people ask for a slot, to give fruit back. A lemon comes in, and the next one gets it.
  The turn        no slot: lever only. With that promise, the sign is true.
  The return      the machine is empty one morning, because the promise was never "always full". Homer fills it, and Zelda has her apple.

What each object is in code: the machine is a producer, the lever is a method that returns `T`, the slot is a method that takes `T`, the sign is the type
argument, and the side door is `clear`.
Each number in the text below is a number of the lesson text.

How code is said: `out` is "out", `Dispenser<Apple>` is "a dispenser of apples", `clear()` is "clear".

The machine is in the middle. The apples are at the upper left, Homer at the upper right, Zelda at the lower right, and the lemons or the list at the lower left.
"""

# "req" is a piece of fruit, "kill" is a lemon in the wrong place, "ping" is a coin or a question

HOMER = {"shirt": "orange", "skin": "deep", "hair": "#8a8f99", "face": "left"}
ZELDA = {"shirt": "yellow", "skin": "light", "hair": "#a5632f", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric sidewalk. A red machine with a lever stands in the middle and shows apples behind a window. A man fills it, a girl waits "
           "with a coin, and crates with fruit are around it.",
    "legend": [["fruit", "req"], ["a lemon in the wrong place", "kill"], ["a coin or a question", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "apples": {"kind": "FruitCrate", "at": [-13, 0], "phone": [-9, 1], "name": "Stock", "opts": {"label": "apples", "tone": "red", "goods": ["apple", "apple", "apple", "apple", "apple"]}},
        "machine": {"kind": "FruitMachine", "at": [0, 0], "phone": [0, 0], "name": "Machine", "opts": {"sign": "apples"}},
        "homer": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Homer", "tag": "over", "opts": HOMER},
        "zelda": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Zelda", "opts": ZELDA},
        "lemons": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Lemons", "opts": {"label": "lemons", "goods": ["lemon", "lemon", "lemon"]}},
        "list": {"kind": "RuleCard", "at": [0, -13], "phone": [1, -9], "name": "Price list", "opts": {"word": "fruit", "lines": 3}},
    },
    "links": {
        "am": ["apples", "machine"], "mz": ["machine", "zelda"], "hm": ["homer", "machine", {"variant": "dashed"}],
        "lm": ["lemons", "machine"], "tm": ["list", "machine", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: covariance
            "part": 0,
            "title": "An apple machine can have the sign fruit: you only pull",
            "chips": ["`Dispenser<out T>`", "The arrow goes the same way", "With no out, it is refused"],
            "show": ["apples", "machine", "homer", "zelda", "lemons"],
            "beats": [
                {"say": "Zelda has one coin, and she looks for a fruit machine on her way to school. Yours says apples.",
                 "mark": ["zelda"], "move": [["mz", "ping", 3800, "back"]]},
                {"say": "Can Homer write fruit on it? Think of all that she can do: she pulls the lever, and something drops out.",
                 "mark": ["homer", "machine"], "set": {"machine": {"out": "apple"}}, "move": [["hm", "ping", 600]]},
                {"say": "It is always an apple, and each apple is a fruit. So the new sign is true, and nothing can go wrong.",
                 "mark": ["machine"], "set": {"machine": {"sign": "fruit"}}, "move": [["mz", "req", 1200]]},
                {"say": "In the code, this is a producer. You write out before `T`, and a dispenser of apples passes as a dispenser of fruit.",
                 "voice": "In the code, this is a producer. You write out before T, and a dispenser of apples passes as a dispenser of fruit.",
                 "mark": ["machine"], "notes": [["left", "with out: apple total 330 g", "mint"], ["right", "with no out: type mismatch", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: positions. The first fix fails
            "part": 1,
            "title": "Someone wants a slot, and the next child gets a lemon",
            "chips": ["`void consume(T item)`", "T only where values come out", "T as a parameter"],
            "callout": ["next", "Rule", "With out, a T can come out of the class. It cannot come in."],
            "show": ["apples", "machine", "homer", "zelda", "lemons"],
            "set": {"machine": {"sign": "fruit", "out": None}},
            "beats": [
                {"say": "Then a man asks: can I also give fruit back? Homer is a kind man, so he cuts a slot into the front.",
                 "mark": ["homer", "machine"], "set": {"machine": {"slot": True}}},
                {"say": "The sign says fruit, so the man puts a lemon in. He did nothing wrong.",
                 "mark": ["lemons"], "set": {"machine": {"goods": ["apple", "apple", "lemon", "apple", "apple", "apple"]}}, "move": [["lm", "kill", 1300]]},
                {"say": "But inside, this is still the apple machine. The next child pulls the lever for an apple, and makes a very sour face.",
                 "mark": ["zelda"], "set": {"machine": {"out": "lemon"}}, "move": [["mz", "kill", 3400]], "notes": [["left", "consume(T): T occurs in 'in' position", "danger"]]},
                {"say": "In the code, out is a promise: lever only, no slot. The compiler stops each parameter of type `T` that outside code can reach.",
                 "voice": "In the code, out is a promise: lever only, no slot. The compiler stops each parameter of type T that outside code can reach.",
                 "mark": ["machine"], "notes": [["right", "produce(): T is correct", "mint"]]},
                {"say": "Homer closes the slot.", "mark": ["homer"], "set": {"machine": {"slot": False, "out": None, "goods": ["apple", "apple", "apple", "apple", "apple", "apple"]}}},
            ],
        },
        {   # chapter 3, part 3: List<out E>
            "part": 2,
            "title": "You use such a machine each day: a list that you only read",
            "chips": ["`List<? extends Fruit>`", "List<out E>: read only", "MutableList<Fruit> is strict"],
            "show": ["apples", "machine", "homer", "zelda", "list"],
            "set": {"machine": {"sign": "fruit"}},
            "beats": [
                {"say": "Where else is there a lever and no slot? Look at the price list on your wall.",
                 "mark": ["list"]},
                {"say": "People read it, and nobody writes on it. So a list of apples can hang at the place for fruit.",
                 "mark": ["list", "apples"], "move": [["tm", "ping", 1500]]},
                {"say": "In the code, the Kotlin list is declared with out. So a function that only reads takes your apples too.",
                 "mark": ["list"], "notes": [["left", "totalWeight(apples) = 330", "mint"]]},
                {"say": "The mutable list has a slot, so it wants the exact word.",
                 "mark": ["machine"], "notes": [["right", "totalWeightMutable(apples): refused", "danger"]]},
                {"say": "A Java neighbour reads your sign too. Kotlin writes a wildcard for him.",
                 "mark": ["homer"]},
            ],
        },
        {   # chapter 4, part 4: out is not read-only, and the return
            "part": 3,
            "title": "No slot does not mean always full: Homer has the key",
            "chips": ["`view.clear()`", "out limits what goes in", "The list can still change"],
            "show": ["apples", "machine", "homer", "zelda", "list"],
            "set": {"machine": {"sign": "fruit"}, "apples": {"goods": ["apple"]}},
            "beats": [
                {"say": "On Friday, Zelda comes with her coin, pulls the lever, and nothing drops.",
                 "mark": ["zelda", "machine"], "set": {"machine": {"goods": [], "key": True}}, "move": [["mz", "ping", 700, "back"]]},
                {"say": "How can that be, with no slot? Homer has a key to the side door, and he took the apples out to clean it.",
                 "mark": ["homer"], "move": [["hm", "ping", 2700]]},
                {"say": "In the code, clear uses no `T`, so it is correct in a class with out.",
                 "voice": "In the code, clear uses no T, so it is correct in a class with out.",
                 "mark": ["machine"], "notes": [["left", "took Gala, 1 left", "plain"], ["right", "after clear: 0 left", "danger"]]},
                {"say": "Out keeps the wrong fruit away. It does not keep the right fruit in.",
                 "mark": ["apples"]},
                {"say": "Homer fills it, and she runs to school with an apple. In your code, which type has a lever and no slot?",
                 "mark": ["zelda"], "set": {"machine": {"goods": ["apple", "apple", "apple", "apple", "apple", "apple"], "key": False, "out": "apple"}}, "move": [["mz", "req", 900]]},
            ],
        },
    ],
}
