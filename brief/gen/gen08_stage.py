"""The stage of lesson gen-08: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-08.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the label room of your fruit shop, where the labels come off before a crate goes to the shelf.
  The people      Inga, who takes the labels off, and Clement, who looks for the apples on the shelf at night.
  The stake       a horse waits for its apples, and it cannot eat a lemon.
  The search      on the shelf, all crates are equal. How does Clement find the apples?
  The first fix   Clement reads the label on the shelf. There is none, and he takes the wrong crate.
  The turn        write the word on a note before the label comes off, and pin the note to the job.
  The return      the horse has its apples. But the note has space for one word only.

What each object is in code: the label is the type argument, Inga is the compiler, the shelf is the running program, the stamp is `inline` with `reified`,
and the note is the class.
Each number in the text below is a number of the lesson text.

How code is said: `List<Apple>` is "a list of apples", `inline` is "inline", `reified` is "reified", `Class<T>` is "a class object".

The crate is in the middle. Inga is at the upper left, the stamp at the upper right, Clement at the lower right, and the second crate or the note at the lower left.
"""

# "req" is a crate or an apple, "kill" is the wrong thing, "ping" is a question, "write" is a note with a word

INGA = {"shirt": "teal", "skin": "light", "hair": "#e0b050", "bun": True, "face": "right"}
CLEMENT = {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric label room. A crate with the label apples stands in the middle. A woman takes the label off, a stamp stands at the back, "
           "and a man with a job waits at the right.",
    "legend": [["fruit", "req"], ["the wrong thing", "kill"], ["a question", "ping"], ["a note", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "inga": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Inga", "opts": INGA},
        "crate": {"kind": "FruitCrate", "at": [0, 0], "phone": [0, 0], "name": "Crate", "opts": {"label": "apples", "tone": "red", "goods": ["apple", "apple", "apple"]}},
        "stamp": {"kind": "StampPress", "at": [0, 13], "phone": [-1, 9], "name": "Note stamp", "tag": "over", "opts": {"grey": True}},
        "clement": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Clement", "opts": CLEMENT},
        "other": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Next crate", "opts": {"label": "lemons", "goods": ["lemon", "lemon", "lemon"]}},
        "note": {"kind": "RuleCard", "at": [0, -13], "phone": [1, -9], "name": "Note", "opts": {"word": "apple", "tone": "green", "lines": 1}},
    },
    "links": {
        "ic": ["inga", "crate"], "cc": ["crate", "clement"], "sc": ["stamp", "crate", {"variant": "dashed"}],
        "oc": ["other", "crate", {"variant": "dashed"}], "nc": ["note", "crate", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: erasure. The first fix fails
            "part": 0,
            "title": "Inga reads each label, and then she takes it off",
            "chips": ["`names.get(0)`", "The compiler erases the label", "The cast passes"],
            "show": ["inga", "crate", "stamp", "clement", "other"],
            "beats": [
                {"say": "Each crate comes with a label. Inga reads it, checks the fruit, and takes the label off before it goes to the shelf.",
                 "mark": ["inga", "crate"], "move": [["ic", "ping", 2300]]},
                {"say": "That saves space, and by day nobody minds. At night, Clement comes for a horse that eats only apples.",
                 "mark": ["clement"], "set": {"crate": {"label": None}, "other": {"label": None}}},
                {"say": "He asks the shelf: which crate is for apples? The shelf says: they are all crates.",
                 "mark": ["crate", "other"], "move": [["cc", "ping", 300, "back"]], "notes": [["left", "same class: true (ArrayList)", "sand"]]},
                {"say": "He takes one and hopes, and the horse spits out a lemon.",
                 "mark": ["clement"], "move": [["cc", "kill", 300]], "notes": [["right", "names[0]: ClassCastException", "danger"]]},
                {"say": "In the code, the label is the type argument, and Inga is the compiler. This is type erasure.",
                 "mark": ["inga"]},
            ],
        },
        {   # chapter 2, part 2: inline and reified. The turn
            "part": 1,
            "title": "Before the label goes, stamp its word on a note",
            "chips": ["`inline fun <reified T> isA`", "The body is copied to the call", "inline alone is not enough"],
            "show": ["inga", "crate", "stamp", "clement", "note"],
            "set": {"crate": {"label": "apples"}, "note": {"word": "?", "tone": "grey"}},
            "beats": [
                {"say": "The next night, Inga has an idea. The word is still there for one moment, before she pulls the label off.",
                 "mark": ["inga", "crate"]},
                {"say": "So she stamps it on a note, and pins the note to Clement's job: apple.",
                 "mark": ["stamp", "note"], "set": {"stamp": {"on": True, "grey": False, "word": "apple"}, "note": {"word": "apple", "tone": "green"}}, "move": [["sc", "write", 700]]},
                {"say": "Now the crate can be as bare as it likes. He holds the note next to each fruit, and keeps the apples.",
                 "mark": ["clement"], "set": {"crate": {"label": None}}, "move": [["cc", "req", 3200]], "notes": [["left", "apples: [Gala, Fuji]", "mint"]]},
                {"say": "In the code, inline copies the function to the call, where the type is still known. Reified puts the class into that copy.",
                 "mark": ["stamp"], "notes": [["right", "javap: instanceof Apple", "plain"]]},
                {"say": "You need the two words.", "mark": ["note"]},
            ],
        },
        {   # chapter 3, part 3: the caller must know the class
            "part": 2,
            "title": "The label is already gone, so there is nothing to stamp",
            "chips": ["`countOf(items, Lemon.class)`", "The caller knows the class", "An ordinary T is empty"],
            "show": ["inga", "crate", "stamp", "clement", "note"],
            "set": {"crate": {"label": None}, "note": {"word": "?", "tone": "grey"}, "stamp": {"grey": True}},
            "beats": [
                {"say": "On another night, a new helper is at the door, and he pulls the label off first. Then he runs to the stamp.",
                 "mark": ["crate", "stamp"]},
                {"say": "The stamp comes down on the note, and the note is empty. What can it copy?",
                 "mark": ["note"], "notes": [["left", "Cannot use 'T' as reified", "danger"]]},
                {"say": "In the code, a function with an ordinary `T` lost the class already. It cannot call a reified function with it.",
                 "voice": "In the code, a function with an ordinary T lost the class already. It cannot call a reified function with it.",
                 "mark": ["stamp"]},
                {"say": "Two ways are open. Each helper keeps the stamp, or somebody writes the word by hand.",
                 "mark": ["inga", "note"], "set": {"note": {"word": "apple", "tone": "green"}}, "move": [["nc", "write", 3200]], "notes": [["right", "countOf<Apple>(delivery) = 2", "mint"]]},
                {"say": "The second way also works for a guest.", "mark": ["clement"]},
            ],
        },
        {   # chapter 4, part 4: Class<T> for Java callers
            "part": 3,
            "title": "A guest with no stamp brings his own card",
            "chips": ["`defaultOf(Apple.class)`", "One core, one short wrapper", "Java cannot call the wrapper"],
            "callout": ["next", "Rule", "Put the work in a function with a Class. The reified function only calls it."],
            "show": ["inga", "crate", "stamp", "clement", "note"],
            "set": {"crate": {"label": None}, "stamp": {"grey": True}},
            "beats": [
                {"say": "A driver from the Java shop comes in. He has no stamp, and he cannot see yours.",
                 "mark": ["stamp"], "notes": [["left", "<Apple>defaultOf(): cannot be applied", "danger"]]},
                {"say": "So Inga does the work at the counter, for everybody who brings a card with a word.",
                 "mark": ["inga", "note"], "move": [["nc", "write", 2600]], "notes": [["right", "defaultOf(Apple.class): Gala", "mint"]]},
                {"say": "Your own people still use the stamp. It writes the card, and goes to the same counter.",
                 "mark": ["stamp"], "set": {"stamp": {"grey": False, "word": "apple", "on": True}}, "move": [["sc", "write", 700]]},
                {"say": "In the code, the card is a class object. The core takes it as a parameter, and the reified function is a wrapper of one line.",
                 "mark": ["note"]},
                {"say": "The card looks good. But how much fits on it?", "mark": ["note"]},
            ],
        },
        {   # chapter 5, part 5: the outer class only, and the return
            "part": 4,
            "title": "The note has space for one word, and the rest is lost",
            "chips": ["`List.class`", "Only the outer class", "A list of numbers too"],
            "show": ["inga", "crate", "stamp", "clement", "note"],
            "set": {"crate": {"label": None, "goods": ["note", "note", "note"]}, "stamp": {"on": True, "grey": False, "word": "list"}, "note": {"word": "list", "tone": "green"}},
            "beats": [
                {"say": "Clement wants more now: bring me a list of names. The note says only: list.",
                 "mark": ["clement", "note"], "move": [["cc", "ping", 500, "back"]]},
                {"say": "He gets each list in the room, the names and the numbers, and nobody warns him.",
                 "mark": ["crate"], "move": [["cc", "kill", 600]], "notes": [["left", "[[180, 150], [Gala]]", "sand"]]},
                {"say": "In the code, a reified type is the outer class only. The word inside is gone, so it fails at the read.",
                 "mark": ["note"], "notes": [["right", "the read: ClassCastException", "danger"]]},
                {"say": "For the full label, you need a better note.",
                 "mark": ["stamp"]},
                {"say": "For apples, one word is enough. The horse eats from Clement's hand: in your code, who still knows the class?",
                 "mark": ["clement"], "set": {"crate": {"goods": ["apple", "apple", "apple"]}, "note": {"word": "apple"}, "stamp": {"word": "apple"}}, "move": [["cc", "req", 800]]},
            ],
        },
    ],
}
