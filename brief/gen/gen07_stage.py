"""The stage of lesson gen-07: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the cellar of your fruit shop, after a pipe broke. The labels fell off the crates.
  The people      Oswald, who tidies the cellar, and Celia, who bakes a pie with your apples.
  The stake       Celia's pie goes to a birthday, and one wrong thing from the cellar spoils it.
  The search      what can you still do with a crate when nobody knows what it is for?
  The first fix   Oswald calls it "a crate for anything" and throws things in. A hammer lands between the apples.
  The turn        "one kind, and I do not know which" is not "anything": take out, never put in.
  The return      Celia looks at each apple, and the pie is good. Which list of yours lost its label?

What each object is in code: the crate with no label is a `List<*>`, the drawer is a `MutableList<Any?>`, the old box is a raw `List` from Java, the shelf
shows three declarations, and the hammer is the number in a list of names.
Each number in the text below is a number of the lesson text.

How code is said: `List<*>` is "a list with a star", `Any?` is "Any, with a question mark", `clear()` is "clear".

The crate is in the middle. Oswald is at the upper left, the shelf or the door guard at the upper right, Celia at the lower right, and the drawer or the old box at the lower left.
"""

# "req" is a thing that comes out, "kill" is a wrong thing that goes in, "ping" is a question

OSWALD = {"shirt": "yellow", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "right"}
CELIA = {"shirt": "violet", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cellar. A crate with no label stands in the middle. A man tidies at the left, a woman waits for apples at the right, and a "
           "shelf with crates is at the back.",
    "legend": [["a thing comes out", "req"], ["a wrong thing goes in", "kill"], ["a question", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "oswald": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Oswald", "opts": OSWALD},
        "crate": {"kind": "FruitCrate", "at": [0, 0], "phone": [0, 0], "name": "Crate", "opts": {"label": "", "tone": "white", "goods": ["apple", "apple", "apple"]}},
        "guard": {"kind": "SignDoor", "at": [0, 13], "phone": [-1, 9], "name": "Door guard", "tag": "over", "opts": {"signs": ["label?"]}},
        "celia": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Celia", "opts": CELIA},
        "drawer": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Odds and ends", "opts": {"label": "any", "tone": "blue", "goods": ["hammer", "note", "stone"]}},
        "old": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Old box", "opts": {"old": True, "goods": ["hammer"]}},
    },
    "links": {
        "oc": ["oswald", "crate"], "cc": ["crate", "celia"], "gc": ["guard", "crate", {"variant": "dashed"}],
        "dc": ["drawer", "crate", {"variant": "dashed"}], "bc": ["old", "crate", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the star
            "part": 0,
            "title": "The label is gone: take things out, and put nothing in",
            "chips": ["`List<?> items`", "One kind, and it is unknown", "add is closed, clear is not"],
            "show": ["oswald", "crate", "guard", "celia", "drawer"],
            "beats": [
                {"say": "At night, a pipe broke in your cellar. In the morning, the labels are on the floor, and Oswald sighs.",
                 "mark": ["oswald", "crate"]},
                {"say": "Upstairs, Celia waits for apples, because she bakes a birthday pie. What can he still do with this crate?",
                 "mark": ["celia"], "move": [["cc", "ping", 900, "back"]]},
                {"say": "He can take one thing out and look at it, he can count, and he can empty the crate.",
                 "mark": ["crate"], "notes": [["left", "emptied 2 names and 3 weights", "mint"]]},
                {"say": "But he must not put anything in, because it can be the wrong kind.",
                 "mark": ["oswald"], "move": [["oc", "kill", 300, "back"]], "notes": [["right", "unlabeled.add(\"Eureka\"): prohibited", "danger"]]},
                {"say": "In the code, the lost label is a star. It says: one type, and I do not know which.",
                 "mark": ["crate"]},
            ],
        },
        {   # chapter 2, part 2: the declaration decides
            "part": 1,
            "title": "No label, but the shape of the thing still tells you something",
            "chips": ["`Fruit peek(Dispenser<?> d)`", "The bound stays", "Nothing fits for a write"],
            "show": ["oswald", "crate", "guard", "celia", "drawer"],
            "beats": [
                {"say": "Does Oswald know nothing at all? He can look at what kind of thing lost the label.",
                 "mark": ["oswald"]},
                {"say": "A fruit machine with no label still gives fruit. It cannot give a shoe.",
                 "mark": ["crate"], "move": [["cc", "req", 1500]], "notes": [["left", "Dispenser<*> gives a Fruit: Gala", "mint"]]},
                {"say": "A bin with no label is worse. It may be for apples or for glass, so you can drop nothing into it.",
                 "mark": ["drawer"], "notes": [["right", "Bin<*> takes Nothing", "danger"]]},
                {"say": "In the code, the declaration decides what the star allows. With a bound, a read gives you the bound.",
                 "mark": ["guard"]},
                {"say": "For a write, the type is Nothing, and no value has that type. Oswald finds this too strict.",
                 "mark": ["oswald"]},
            ],
        },
        {   # chapter 3, part 3: Any? and star are opposites. The first fix, and the turn
            "part": 2,
            "title": "Anything may go in is not the same as nobody knows",
            "chips": ["`List<Object>` or `List<?>`", "One takes all, one takes none", "List<Any?> looks open"],
            "callout": ["next", "Rule", "Any means: put in what you like. A star means: put in nothing."],
            "show": ["oswald", "crate", "guard", "celia", "drawer"],
            "beats": [
                {"say": "He says: no label, so it is for anything. And he wants to write that on the crate, as on the drawer with the odd things.",
                 "mark": ["oswald", "drawer"], "move": [["dc", "ping", 3300]]},
                {"say": "Stop! The drawer is made for anything: a hammer, a paper, a stone.",
                 "mark": ["drawer"], "notes": [["left", "drawer = [pencil, 3, null, price tag]", "plain"]]},
                {"say": "The crate was made for one thing, and Celia still counts on it. You only do not know which.",
                 "mark": ["crate", "celia"]},
                {"say": "In the code, a mutable list of `Any` takes each value, and it refuses a list of names. A star takes that list, and no value.",
                 "voice": "In the code, a mutable list of Any takes each value, and it refuses a list of names. A star takes that list, and no value.",
                 "mark": ["guard"], "set": {"guard": {"state": "stop"}}, "notes": [["right", "addPriceTag(varieties): refused", "danger"]]},
                {"say": "So Oswald puts his pen away.", "mark": ["oswald"]},
            ],
        },
        {   # chapter 4, part 4: raw types
            "part": 3,
            "title": "The old box has no guard, and a hammer goes to the pie",
            "chips": ["`void addRaw(List list)`", "Raw means: do not check", "It fails at a later read"],
            "show": ["oswald", "crate", "guard", "celia", "old"],
            "set": {"crate": {"label": "names", "tone": "green", "goods": ["apple"]}},
            "beats": [
                {"say": "Behind the stairs is an old box. It never had a label, and the guard does not even look up.",
                 "mark": ["old", "guard"], "set": {"guard": {"state": "open"}}},
                {"say": "Somebody empties it into a good crate, with a hammer in it. Nobody hears it.",
                 "mark": ["crate"], "set": {"crate": {"goods": ["apple", "hammer"]}}, "move": [["bc", "kill", 600]], "notes": [["left", "varieties = [Gala, 42]", "sand"]]},
                {"say": "Celia reaches into the crate for her second apple. It is very hard.",
                 "mark": ["celia"], "move": [["cc", "kill", 900]], "notes": [["right", "varieties[1]: ClassCastException", "danger"]]},
                {"say": "In the code, this is a raw type from Java. It says: do not check, and a star says: I do not know.",
                 "mark": ["old"]},
                {"say": "So when a raw list comes to you, give it a star at the door. Then the guard wakes up.",
                 "mark": ["guard"], "set": {"old": {"label": ""}, "guard": {"state": "stop"}}},
            ],
        },
        {   # chapter 5, part 5: check the list, then each element. The return
            "part": 4,
            "title": "First check the crate, then look at each thing in it",
            "chips": ["`note instanceof List<?> list`", "Check each element too", "A cast that only looks good"],
            "show": ["oswald", "crate", "guard", "celia", "old"],
            "set": {"crate": {"label": "", "tone": "white", "goods": ["apple", "hammer", "apple"]}, "old": {"label": ""}},
            "beats": [
                {"say": "Celia still needs apples. May she trust a crate after one look at the top?",
                 "mark": ["celia"], "move": [["cc", "ping", 400, "back"]]},
                {"say": "Not in this cellar, because one apple on top says nothing about the rest.",
                 "mark": ["crate"]},
                {"say": "So Oswald takes out each thing, one by one. Apple, good, hammer, away, apple, good.",
                 "mark": ["oswald"], "set": {"crate": {"goods": ["apple", "apple"]}}, "notes": [["left", "weights = [180, 150]", "mint"]]},
                {"say": "In the code, check the list with a star, and then check each element. A cast of the full list only warns, and fails later.",
                 "mark": ["crate"], "notes": [["right", "as List<Int>, then sum: ClassCastException", "danger"]]},
                {"say": "The pie is warm, and there is no metal in it. Which list in your code lost its label?",
                 "mark": ["celia"], "move": [["cc", "req", 200]]},
            ],
        },
    ],
}
