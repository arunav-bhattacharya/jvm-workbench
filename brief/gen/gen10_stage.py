"""The stage of lesson gen-10: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-10.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the order desk of your fruit shop, with printed forms for gift boxes.
  The people      Sabrina, who fills in the forms, and Erwin, who packs the boxes.
  The stake       a grandmother has her birthday today, and she loves a red ribbon.
  The search      the form comes back from the scales, and the line for the ribbon is gone. Why?
  The first fix   copy the form and cut a corner. The wrong name on it is found only at the packing table.
  The turn        leave a gap for the name at the top, and let each form say itself who it is.
  The return      the box is at the door of the grandmother, with the red ribbon.

What each object is in code: the form is a builder, the gap at the top is the type parameter `B`, the empty note is null, the glass case is a
list with out, the crate with the label "none" is a `List<Nothing>`.
Each number in the text below is a number of the lesson text.

How code is said: `self()` is "self", `T & Any` is "T and Any", `Nothing` is "Nothing", `@UnsafeVariance` is "unsafe variance".

The form is in the middle. Sabrina is at the upper left, the gift box or the glass case at the upper right, Erwin at the lower right, and the copy or the lemon or the empty crate at the lower left.
"""

# "req" is a form that goes on, "kill" is a thing that goes wrong, "ping" is a question, "back" is an answer

SABRINA = {"shirt": "blue", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "right"}
ERWIN = {"shirt": "green", "skin": "light", "hair": "#a5632f", "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric order desk. A large printed form stands in the middle. A woman fills it in at the left, a man packs at the right, and a "
           "gift box is at the back.",
    "legend": [["a form or a fruit", "req"], ["a thing goes wrong", "kill"], ["a question", "ping"], ["an answer", "back"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "sabrina": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Sabrina", "opts": SABRINA},
        "form": {"kind": "RuleCard", "at": [0, 0], "phone": [0, 0], "name": "Form", "opts": {"word": "gift", "tone": "red", "lines": 3}},
        "gift": {"kind": "GiftBox", "at": [0, 13], "phone": [-1, 9], "name": "Gift box", "tag": "over", "opts": {"ribbon": "", "label": "1200 g"}},
        "case": {"kind": "GlassCase", "at": [0, 13], "phone": [-1, 9], "name": "Glass case", "tag": "over", "opts": {"label": "apples", "goods": ["apple", "apple", "apple"]}},
        "erwin": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Erwin", "opts": ERWIN},
        "copy": {"kind": "RuleCard", "at": [0, -13], "phone": [1, -9], "name": "Paper", "opts": {"word": "order", "tone": "grey", "lines": 2}},
        "none": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Empty crate", "opts": {"label": "nothing", "goods": []}},
        "lemon": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Lemon", "opts": {"label": None, "goods": ["lemon"]}},
    },
    "links": {
        "sf": ["sabrina", "form"], "fe": ["form", "erwin"], "gf": ["gift", "form", {"variant": "dashed"}], "kf": ["case", "form", {"variant": "dashed"}],
        "cf": ["copy", "form", {"variant": "dashed"}], "nf": ["none", "form", {"variant": "dashed"}], "lf": ["lemon", "form", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the recursive bound
            "part": 0,
            "title": "The form comes back from the scales, and the ribbon is gone",
            "chips": ["`Builder<B extends Builder<B>>`", "Each form writes its own name", "The chain loses ribbon"],
            "show": ["sabrina", "form", "gift", "erwin", "copy"],
            "beats": [
                {"say": "A grandmother has her birthday, and she loves a red ribbon. Sabrina fills in a gift form.",
                 "mark": ["sabrina", "gift"]},
                {"say": "The boy at the scales adds the weight. He hands it back and says: your order form.",
                 "mark": ["form"], "set": {"form": {"word": "order", "tone": "grey", "lines": 2}}, "move": [["sf", "req", 300], ["sf", "back", 3600, "back"]]},
                {"say": "An order form has no line for a ribbon! He does not know its real name.",
                 "mark": ["form"], "notes": [["left", "Unresolved reference 'ribbon'", "danger"]]},
                {"say": "So you print a gap at the top, and each form writes its own name there.",
                 "mark": ["form"], "set": {"form": {"word": "gift", "tone": "red", "lines": 3}}, "notes": [["right", "gift box, 1200 g, red ribbon", "mint"]]},
                {"say": "In the code, the form is a builder, and the gap is the type parameter `B`. Each setter returns that name.",
                 "voice": "In the code, the form is a builder, and the gap is the type parameter B. Each setter returns that name.",
                 "mark": ["form"]},
            ],
        },
        {   # chapter 2, part 2: abstract self() or a cast. The first fix fails
            "part": 1,
            "title": "A copied form with the old name, and who finds it",
            "chips": ["`protected abstract B self();`", "this and the name side by side", "A cast hides the mistake"],
            "callout": ["next", "Rule", "Write self as an abstract function. Let each subclass return this."],
            "show": ["sabrina", "form", "gift", "erwin", "copy"],
            "set": {"copy": {"word": "gift", "tone": "grey", "lines": 2}},
            "beats": [
                {"say": "Then somebody needs a form for boxes that people fetch. He copies the gift form, and forgets to change the name.",
                 "mark": ["copy"], "move": [["cf", "ping", 1800]]},
                {"say": "The desk only looks at the weight, and lets it through. At the table, Erwin looks for a ribbon on a paper bag.",
                 "mark": ["erwin"], "move": [["fe", "kill", 2700]], "notes": [["left", "with the cast: ClassCastException", "danger"]]},
                {"say": "What if each form must say itself who it is? Then the wrong name and the right form stand next to each other.",
                 "mark": ["form", "copy"]},
                {"say": "In the code, an abstract self returns this, and the compiler compares it with the name in the gap. A cast compares nothing.",
                 "mark": ["copy"], "notes": [["right", "expected GiftBoxBuilder: refused", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: T & Any
            "part": 2,
            "title": "No note from the family, so the box gets a kind word",
            "chips": ["`elvis(null, \"no note\")`", "T with null taken out", "A plain T can be null"],
            "show": ["sabrina", "form", "gift", "erwin", "copy"],
            "set": {"copy": {"word": "", "tone": "blue", "lines": 0}, "gift": {"ribbon": "red"}},
            "beats": [
                {"say": "Now the box has its ribbon. But the note for the grandmother is empty, and Erwin cannot print an empty note.",
                 "mark": ["gift", "copy"]},
                {"say": "So Sabrina makes a rule: take the note of the family, or a second one that is never empty.",
                 "mark": ["sabrina"], "move": [["cf", "ping", 900]], "notes": [["left", "first = Gala, shown = no note", "mint"]]},
                {"say": "With that rule, Erwin has something to print each time, and he does not ask.",
                 "mark": ["erwin"], "move": [["fe", "req", 900]]},
                {"say": "In the code, this result has the type `T & Any`. Read it as: T, with null taken out.",
                 "voice": "In the code, this result has the type T and Any. Read it as: T, with null taken out.",
                 "mark": ["copy"]},
                {"say": "Java does not check it, so a Java neighbour can still send you two empty notes.",
                 "mark": ["erwin"], "notes": [["right", "Java elvis(null, null): NPE", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: @UnsafeVariance
            "part": 3,
            "title": "You may point at the glass, but do not cut a slot into it",
            "chips": ["`@UnsafeVariance E`", "contains only compares", "add keeps the lemon"],
            "show": ["sabrina", "form", "case", "erwin", "lemon"],
            "beats": [
                {"say": "Sabrina stands at the glass case, points, and asks: do you have this one?",
                 "mark": ["sabrina", "case"], "move": [["kf", "ping", 3200, "back"]]},
                {"say": "She holds her own fruit against the glass. Somebody compares, says yes or no, and nothing goes in.",
                 "mark": ["case"], "notes": [["left", "contains(2.5): false", "mint"]]},
                {"say": "Then a man with a saw wants to be helpful. He cuts a slot, and now a lemon lies between the apples.",
                 "mark": ["case", "lemon"], "set": {"case": {"goods": ["apple", "lemon", "apple"]}}, "move": [["lf", "kill", 2900]], "notes": [["right", "apples.last(): ClassCastException", "danger"]]},
                {"say": "In the code, unsafe variance turns the check off at one place. Use it for a value that you compare, never for one that you keep.",
                 "mark": ["case"]},
                {"say": "Nobody checks it for you.", "mark": ["erwin"]},
            ],
        },
        {   # chapter 5, part 5: function types and alias
            "part": 4,
            "title": "Two helpers in a row, and the second one takes everything",
            "chips": ["`Function<? super B, C>`", "Wide in, exact out", "The reverse is refused"],
            "show": ["sabrina", "form", "gift", "erwin", "copy"],
            "set": {"gift": {"ribbon": "red"}, "copy": {"word": "grams", "tone": "blue", "lines": 1}},
            "beats": [
                {"say": "Two things are left: weigh the box, and print the weight. The scales give a whole number.",
                 "mark": ["gift", "copy"], "move": [["gf", "req", 1900]]},
                {"say": "Who can print it? Erwin's printer takes anything, so it also takes a whole number.",
                 "mark": ["erwin"], "move": [["fe", "req", 1600]], "notes": [["left", "pipeline(\"1.25\") = <1250>", "mint"]]},
                {"say": "So you put the two in a row, and nothing must change.",
                 "mark": ["form"]},
                {"say": "In the code, a function type has in on its parameter, and out on its result. Java writes wildcards.",
                 "mark": ["form"], "notes": [["right", "(String) for (Any): refused", "danger"]]},
                {"say": "Is the type too long? Give it a second name, an alias, and it is still the same type.",
                 "mark": ["copy"], "set": {"copy": {"word": "alias", "tone": "green"}}},
            ],
        },
        {   # chapter 6, part 6: Nothing, and the return
            "part": 5,
            "title": "An empty crate with the label nothing fits on each shelf",
            "chips": ["`Collections.emptyList()`", "Nothing is below each type", "Unit does not fit"],
            "show": ["sabrina", "form", "gift", "erwin", "none"],
            "set": {"gift": {"ribbon": "red"}},
            "beats": [
                {"say": "Erwin clears his table. One crate is left, and its label says: nothing.",
                 "mark": ["erwin", "none"]},
                {"say": "Is it right with the apples? Yes, and with the lemons too.",
                 "mark": ["none"], "move": [["nf", "req", 600]], "notes": [["left", "List<Nothing> is a List<Apple>", "mint"]]},
                {"say": "In the code, Nothing is a type with no values, and it fits in the place of each type. One empty list is enough for all.",
                 "mark": ["none"]},
                {"say": "A function that only throws has this type too.",
                 "mark": ["form"], "notes": [["right", "fail(...) gives Nothing, so grams is a Long", "plain"]]},
                {"say": "At four, a small box with a red ribbon stands on a birthday table. Which builder of yours forgets its own name?",
                 "mark": ["gift"]},
            ],
        },
    ],
}
