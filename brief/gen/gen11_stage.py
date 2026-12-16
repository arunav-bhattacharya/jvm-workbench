"""The stage of lesson gen-11: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-11.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the back door of your fruit shop, with a board of bells.
  The people      Petra, who takes in the deliveries, and Wilf, who paints the apple signs from a high ladder.
  The stake       each wrong bell brings Wilf down from his ladder, and the signs are not dry for the market.
  The search      how does Wilf come down for an apple, and only for an apple?
  The first fix   put Wilf on the common bell and hope. A lemon comes, and he paints it on the apple sign.
  The turn        a small door with a check, in front of Wilf. The board stays as it is.
  The return      the last drawer with a wrong label is closed, and Wilf paints in peace.

What each object is in code: a delivery note is an `Either`, the glass case is the half interface that reads, the board is the event bus, Wilf is a
listener, the small door is the adapter, and the cabinet is the container with typed keys.
Each number in the text below is a number of the lesson text.

How code is said: `Either` is "Either", `Right` is "right", `Key<T>` is "a typed key", `out` is "out".

The board or the cabinet is in the middle. Petra is at the upper left, the door or the case at the upper right, Wilf at the lower right, and the delivery at the lower left.
"""

# "req" is an apple, "kill" is a thing in the wrong place, "ping" is a question, "write" is a note

PETRA = {"shirt": "red", "skin": "light", "hair": "#a5632f", "bun": True, "face": "right"}
WILF = {"shirt": "violet", "skin": "deep", "hair": "#8a8f99", "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back door of a shop. A board with bells stands in the middle. A woman takes in a delivery at the left, a sign painter "
           "waits at the right, and a crate is in front.",
    "legend": [["fruit", "req"], ["in the wrong place", "kill"], ["a question", "ping"], ["a note", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "petra": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Petra", "opts": PETRA},
        "board": {"kind": "BellBoard", "at": [0, 0], "phone": [0, 0], "name": "Bell board", "opts": {}},
        "drawers": {"kind": "DrawerWall", "at": [0, 0], "phone": [0, 0], "name": "Cabinet", "opts": {"words": ["kinds", "piece", "total"]}},
        "slip": {"kind": "RuleCard", "at": [0, 13], "phone": [-1, 9], "name": "Note", "tag": "over", "opts": {"word": "good", "tone": "green", "lines": 1}},
        "case": {"kind": "GlassCase", "at": [0, 13], "phone": [-1, 9], "name": "Glass case", "tag": "over", "opts": {"label": "look", "goods": ["apple", "lemon", "pear"]}},
        "door": {"kind": "SignDoor", "at": [0, 13], "phone": [-1, 9], "name": "Small door", "tag": "over", "opts": {"signs": ["apple?"]}},
        "wilf": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Wilf", "opts": WILF},
        "crate": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Delivery", "opts": {"label": None, "goods": ["apple", "apple", "apple"]}},
    },
    "links": {
        "pb": ["petra", "board"], "bw": ["board", "wilf"], "sb": ["slip", "board", {"variant": "dashed"}], "kb": ["case", "board", {"variant": "dashed"}],
        "db": ["door", "board", {"variant": "dashed"}], "cb": ["crate", "board"],
        "pd": ["petra", "drawers"], "dw": ["drawers", "wilf"], "kd": ["slip", "drawers", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: Either
            "part": 0,
            "title": "A note says good or bad, and a good one needs no new paper",
            "chips": ["`sealed interface Either<L, R>`", "Right is Either<Nothing, R>", "Java makes a new object"],
            "show": ["petra", "board", "slip", "wilf", "crate"],
            "beats": [
                {"say": "Tomorrow is the market, and Wilf paints the apple signs on a high ladder. Petra takes in a delivery.",
                 "mark": ["wilf", "petra"], "move": [["cb", "req", 4300]]},
                {"say": "For each crate, she writes a note with one of two things: a problem, or the weight.",
                 "mark": ["slip"], "move": [["sb", "write", 1200]]},
                {"say": "The office wants the problems in other words. The good notes have no problem on them, so she keeps them.",
                 "mark": ["slip", "petra"], "notes": [["left", "Kotlin: same object? true", "mint"], ["right", "Java: same object? false", "sand"]]},
                {"say": "In the code, the note is an either, and the good side has the type Nothing for the problem. With out, the same object fits each type.",
                 "mark": ["slip"]},
                {"say": "The crate may go in.", "mark": ["crate"]},
            ],
        },
        {   # chapter 2, part 2: the half that reads
            "part": 1,
            "title": "Who only counts gets the glass, and not the key",
            "chips": ["`interface DisplayCase<T>`", "The half that only gives", "A full store stays strict"],
            "show": ["petra", "board", "case", "wilf", "crate"],
            "beats": [
                {"say": "Then a man comes to count the stock. Does he need the key to the store?",
                 "mark": ["case"]},
                {"say": "No, he only looks. Petra shows him everything behind glass: suppliers, crates, all with the same eyes.",
                 "mark": ["petra", "case"], "move": [["kb", "ping", 1200]], "notes": [["left", "printAll: item 2, item 7, item c-1", "mint"]]},
                {"say": "With the key, he can put a crate between the suppliers, and nobody finds it there.",
                 "mark": ["crate"], "notes": [["right", "Storeroom<Item<Long>, Long>: refused", "danger"]]},
                {"say": "In the code, put the functions that only give a `T` into their own interface, and write out there. The full type has no out.",
                 "voice": "In the code, put the functions that only give a T into their own interface, and write out there. The full type has no out.",
                 "mark": ["case"]},
                {"say": "Wilf needs less than that: only one bell, when an apple comes.",
                 "mark": ["wilf"]},
            ],
        },
        {   # chapter 3, part 3: the adapter. The first fix fails, then the turn
            "part": 2,
            "title": "One lemon rings for Wilf, and it lands on the apple sign",
            "chips": ["`type.isInstance(item)`", "A check before the listener", "A cast of the listener"],
            "callout": ["next", "Rule", "Put a check in front of the listener, and store the check. Do not cast."],
            "show": ["petra", "board", "door", "wilf", "crate"],
            "beats": [
                {"say": "The board rings for each fruit. Petra says: put Wilf on it, so far only apples came.",
                 "mark": ["petra", "board"], "set": {"board": {"ring": [0]}}, "move": [["cb", "req", 1500]]},
                {"say": "Then it rings for a lemon. Wilf climbs down, takes it, and has a yellow apple on his sign.",
                 "mark": ["wilf"], "set": {"crate": {"goods": ["lemon", "lemon"]}, "board": {"ring": [2]}}, "move": [["bw", "kill", 1900]], "notes": [["left", "with the cast: ClassCastException", "danger"]]},
                {"say": "So they build a small door in front of him. Only an apple goes through.",
                 "mark": ["door"], "set": {"door": {"state": "stop"}, "board": {"ring": []}}, "move": [["db", "ping", 2700, "back"]], "notes": [["right", "the lemon: no line from Wilf", "mint"]]},
                {"say": "In the code, the board is an event bus, and the door is an adapter. It takes each fruit, checks the class, and calls the listener.",
                 "mark": ["door"]},
            ],
        },
        {   # chapter 4, part 4: typed keys
            "part": 3,
            "title": "The label on the drawer says the name, and what is in it",
            "chips": ["`record Key<T>(name, type)`", "The key gives the type back", "One name, two facts"],
            "show": ["petra", "drawers", "slip", "wilf", "crate"],
            "set": {"slip": {"word": "kinds", "tone": "blue", "lines": 1}, "crate": {"goods": ["apple", "apple", "apple"]}},
            "beats": [
                {"say": "Back on the ladder, Wilf asks: which apples are they, and how much do they weigh?",
                 "mark": ["wilf"], "move": [["dw", "ping", 1200, "back"]]},
                {"say": "Petra keeps such facts in a cabinet. Each label has two things on it: the name of the fact, and what is in the drawer.",
                 "mark": ["petra", "drawers"], "set": {"drawers": {"open": 0, "goods": ["note"]}}, "notes": [["left", "varieties = [Gala, Fuji], total = 330 g", "mint"]]},
                {"say": "So Wilf knows before he opens it: a list of names.",
                 "mark": ["drawers"], "move": [["dw", "write", 900]]},
                {"say": "In the code, this is a typed key. The container has one cast inside, and it is safe, because key and value go in together.",
                 "mark": ["slip"]},
                {"say": "Two drawers can have the name weights, and still they are two.",
                 "mark": ["drawers"], "notes": [["right", "equal keys? false", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: no out on a key, and the return
            "part": 4,
            "title": "A label that fits everything lets a number into the names",
            "chips": ["`Key<? extends T> key`", "A key must be exact", "It compiles, then it fails"],
            "show": ["petra", "drawers", "slip", "wilf", "crate"],
            "set": {"slip": {"word": "any", "tone": "red", "lines": 1}, "crate": {"goods": ["apple", "apple", "apple"]}, "drawers": {"open": 0, "goods": ["note"]}},
            "beats": [
                {"say": "A helper wants to be quick. He makes the labels loose, so that names can also be read as anything.",
                 "mark": ["slip"], "move": [["kd", "write", 2000]]},
                {"say": "Now a number is also anything, and it goes into the drawer for the names. Nobody stops it.",
                 "mark": ["drawers"], "set": {"drawers": {"goods": ["stone"], "bad": 0}}, "move": [["pd", "kill", 1200]], "notes": [["left", "42 is in the place of the varieties", "sand"]]},
                {"say": "Wilf reaches in for the names, with paint on his brush.",
                 "mark": ["wilf"], "move": [["dw", "kill", 700]], "notes": [["right", "the read: ClassCastException", "danger"]]},
                {"say": "In the code, the compiler accepts out on this key. But the key also controls a write, so write no out.",
                 "mark": ["slip"], "set": {"slip": {"word": "kinds", "tone": "blue"}}},
                {"say": "Petra writes the exact label again, and the signs are dry by evening. Which type of yours only gives?",
                 "mark": ["petra", "wilf"], "set": {"drawers": {"goods": ["note"], "bad": None}}},
            ],
        },
    ],
}
