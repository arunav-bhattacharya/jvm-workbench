"""The stage of lesson ksp-03: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/ksp-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       a customs house at a border in the mountains.
  The people      Dean, the officer, and Larry, who drives a truck full of crates.
  The stake       the snow comes this evening, and Larry must be over the mountain before that.
  The search      Dean reads the papers from the top down, and one word on a crate means nothing to him.
  The first fix   a colleague writes down only the name, and forgets the small mark for an empty crate.
  The turn        he looks the word up one time, and he finds each value by its name.
  The return      the bar goes up before the snow. Where in your code do you print a type with its name only?

What each object is in code: the papers are the tree of declarations, the word book is `resolve()`, the mark for an empty crate is the question mark
of a type, the sticker is an annotation, the truck from the next country is a Java class, and the list of the young officer is a visitor.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", `resolve` is "resolve".

Dean is in the middle, the truck at the upper left, Larry at the lower left, the bar at the upper right, the word book or the sticker at the lower right.
"""

# "req" is a paper, "ping" is a look, "kill" is a wrong answer

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric customs house at a border. An officer reads papers at a table in the middle. A truck is at the left side, and its driver waits in front. "
           "A small guard house with a red and white bar is at the right.",
    "legend": [["a paper", "req"], ["a look", "ping"], ["a wrong answer", "kill"]],
    "view": {"wide": [-350, -206, 700, 444], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "truck": {"kind": "Van", "at": [-13, 0], "phone": [-9, 0], "name": "Truck"},
        "dean": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Dean", "opts": {"shirt": "green", "skin": "light", "hair": "#8d8d93", "glasses": True, "item": "papers"}},
        "larry": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Larry", "opts": {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "bar": {"kind": "BorderBar", "at": [0, 13], "phone": [0, 9], "name": "The bar", "opts": {"sign": "stop"}},
        "papers": {"kind": "NoteCard", "at": [13, 0], "phone": [8, 0], "name": "The papers", "opts": {"title": "truck", "rows": ["crate", "- mirror", "- plant"]}},
        "words": {"kind": "LogBook", "at": [13, 0], "phone": [8, 0], "name": "Word book", "opts": {"label": "words", "lines": 2}},
    },
    "links": {
        "td": ["truck", "dean"],
        "ld": ["larry", "dean"],
        "db": ["dean", "bar"],
        "dp": ["dean", "papers"],
        "dw": ["dean", "words"],
    },
    "steps": [
        {   # chapter 1, part 1: the tree
            "part": 0,
            "title": "Dean reads the papers from the top down",
            "chips": ["`KSFile`, `KSClassDeclaration`", "A tree of names", "The calculation is not in it"],
            "show": ["truck", "dean", "larry", "bar", "papers"],
            "beats": [
                {"say": "Larry has a truck full of crates, and the snow comes this evening. The bar at your border stays down until Dean reads his papers.",
                 "mark": ["larry"]},
                {"say": "Dean does not open a crate. He reads: the truck, then each crate, then each thing in it.",
                 "mark": ["papers"], "move": [["ld", "req", 100], ["dp", "ping", 2400]]},
                {"say": "The papers give names and types. They do not say what a thing does.", "mark": ["dean"]},
                {"say": "In the code, KSP gives you a tree. A file holds classes, and a class holds properties and functions.",
                 "voice": "In the code, K S P gives you a tree. A file holds classes, and a class holds properties and functions.",
                 "mark": ["papers"], "notes": [["right", "a file, a class, a property", "plain"], ["left", "widthCm * heightCm: not in the tree", "plain"]]},
                {"say": "Then Dean finds a word that he does not know.", "mark": ["dean"]},
            ],
        },
        {   # chapter 2, part 2: print a type
            "part": 1,
            "title": "He looks up the word one time, and copies the small mark",
            "chips": ["`param.type.resolve()`", "The name, arguments, null mark", "The name only loses the mark"],
            "show": ["truck", "dean", "larry", "bar", "words"],
            "beats": [
                {"say": "One crate says: litres. Dean does not guess, he looks into his thick word book.",
                 "voice": "One crate says: liters. Dean does not guess, he looks into his thick word book.",
                 "mark": ["words"], "move": [["dw", "ping", 2200]]},
                {"say": "That takes time, so he does it only when he must, and one time for each word.", "mark": ["dean"], "notes": [["right", "resolve(): an expensive call", "plain"]]},
                {"say": "Some words have a small mark behind them: this crate can be empty. His colleague writes the word, and forgets the mark.",
                 "mark": ["bar"], "move": [["db", "kill", 4600]], "notes": [["left", "name only: String, and not String?", "danger"]]},
                {"say": "In the code, the text of a type has three parts: the name, the arguments, and the mark for null.",
                 "mark": ["dean"], "notes": [["right", "Map<String, List<Int?>>?", "mint"]]},
                {"say": "And what is the red sticker on the crate?", "mark": ["truck"]},
            ],
        },
        {   # chapter 3, part 3: annotation arguments
            "part": 2,
            "title": "The sticker has three lines, and Larry wrote two",
            "chips": ["`it.name?.asString() == name`", "Find each value by its name", "The order can change"],
            "show": ["truck", "dean", "larry", "bar", "papers"],
            "set": {"papers": {"title": "sticker", "rows": ["care", "pack with", "stack"], "color": "#f2a48a", "name": "The sticker"}},
            "beats": [
                {"say": "It tells people how to carry the crate. It has three lines, and Larry wrote two of them.",
                 "mark": ["papers"]},
                {"say": "The third one is printed. So Dean writes: nobody chose this, it is the standard.",
                 "mark": ["dean"], "notes": [["right", "stackable=true (default)", "mint"]]},
                {"say": "He does not count the lines. On the next sticker they have a different order, so he looks for the word.",
                 "mark": ["papers"], "set": {"papers": {"rows": ["pack with", "care", "stack"]}}, "move": [["dp", "ping", 2600]], "notes": [["left", "by position: the wrong value", "danger"]]},
                {"say": "In the code, find each value of an annotation by its name. A class in it comes as a type, and not as a Java class.",
                 "mark": ["dean"]},
                {"say": "Then a truck comes from the next country.", "mark": ["truck"], "set": {"truck": {"mat": "orange"}}},
            ],
        },
        {   # chapter 4, part 4: a Java class
            "part": 3,
            "title": "The papers of the next country do not say if a crate is empty",
            "chips": ["`origin=JAVA`, `String!`", "The same calls, three differences", "primaryConstructor is null"],
            "callout": ["insight", "Remember", "The exclamation mark means: Kotlin does not know if this value can be null. The Java file did not say it."],
            "show": ["truck", "dean", "larry", "bar", "papers"],
            "set": {"truck": {"mat": "orange"}, "papers": {"title": "papers", "rows": ["crate", "label", "weight"], "color": "#a9c9ea"}},
            "beats": [
                {"say": "Its papers are correct, and different. In that country, nobody writes the mark for an empty crate.",
                 "mark": ["papers"], "move": [["td", "req", 600]]},
                {"say": "So Dean cannot know it. He writes his own mark behind the word: we do not know.", "mark": ["dean"], "set": {"papers": {"rows": ["crate", "label !", "weight"]}},
                 "notes": [["right", "label: String!", "plain"]]},
                {"say": "And where his papers have a first page, these have none. He takes the first one that he finds.",
                 "mark": ["papers"], "notes": [["left", "primaryConstructor: null", "danger"]]},
                {"say": "In the code, KSP reads the Java files of your module too. The calls are the same, and the answers have these differences.",
                 "voice": "In the code, K S P reads the Java files of your module too. The calls are the same, and the answers have these differences.", "mark": ["dean"]},
                {"say": "Now the line of trucks is long. Dean needs help.", "mark": ["larry"]},
            ],
        },
        {   # chapter 5, part 5: a visitor, and the return
            "part": 4,
            "title": "A young officer gets a list, and stops at the first page",
            "chips": ["`KSVisitorVoid(apiFeatures)`", "One function for each type", "It does not go down by itself"],
            "show": ["truck", "dean", "larry", "bar", "papers"],
            "set": {"papers": {"title": "list", "rows": ["truck: ..", "crate: ..", "thing: .."], "color": "#b9dfb0", "name": "His list"}},
            "beats": [
                {"say": "A young officer comes. His list says what to do for a truck and for a crate.", "mark": ["papers"]},
                {"say": "He reads the truck, and stops. Nobody told him to go on to the crates.",
                 "mark": ["truck"], "move": [["td", "kill", 900]], "notes": [["left", "an empty function visits nothing", "danger"]]},
                {"say": "In the code, this is a visitor, with one function for each type of node. You send it down to the children yourself.",
                 "mark": ["papers"], "notes": [["right", "declarations.forEach { it.accept(...) }", "mint"]]},
                {"say": "For one class, plain functions are enough. The bar goes up, and Larry is over the mountain before the snow.",
                 "mark": ["bar", "larry"], "set": {"bar": {"open": True, "sign": "go"}}},
                {"say": "Where in your code do you print a type with its name only?", "mark": ["dean"]},
            ],
        },
    ],
}
