"""The stage of lesson pat-03, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your party hire company, which lends tables, chairs and glasses.
  The people      Bridget, who writes the forms, and Greg, who drives the round.
  The stake       a box of glasses must come today, and the form does not say it.
  The search      which forms can be wrong, and who looks at them before Greg drives?
  The first fix   a copy of a good form. Two parties share one list on the board, and one change is in both.
  The turn        each form has its own printed list, and the check is in the form, not at the desk.
  The return      the last form goes out: each box has its word, and each copy passes the check. Which copy goes around your check?

What each object is in code: a tick is an argument, Bridget's pad is a builder, the stamp is the compact constructor or `init`, the board is
a list that a field points to, and the machine is `copy()`.
Each number in the text below is a number of the lesson text.

How code is said: `init` is "init", `copy()` is "copy", `@DslMarker` is "D S L marker", `driver` is "driver", `of` is "of".

The form is in the middle, between Bridget and Greg. The list of the party is at the upper right, and the machine is at the lower left.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pat03_uml import builder, prototype
# the "In the code" beat of a chapter shows the UML class diagram of its pattern in place of the desk (key "uml" of the
# step; the beat names the ids that it marks)
UML_B = {"svg": builder(True, mark=()), "phone": builder(False, mark=())}
UML_P = {"svg": prototype(True, mark=()), "phone": prototype(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office of a party hire company. A paper form with boxes to tick stands between a clerk with a stamp and a driver with a van.",
    "legend": [["a form", "req"], ["a copy", "mine"], ["a wrong order", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "bri": {"kind": "StampDesk", "at": [-13, 0], "phone": [-9, 1], "name": "Bridget", "opts": {"shirt": "purple", "skin": "mid", "hair": "#3b2a20", "bun": True, "paper": False}},
        "form": {"kind": "TickForm", "at": [0, 0], "phone": [0, 0], "name": "Form"},
        "greg": {"kind": "Van", "at": [13, 0], "phone": [9, -1], "name": "Greg's van"},
        "board": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "List on the board", "tag": "over", "opts": {"rows": ["tables", "", ""]}},
        "copy": {"kind": "CopyMachine", "at": [0, -13], "phone": [1, -9], "name": "Copy machine"},
    },
    "links": {
        "bf": ["bri", "form"],
        "fg": ["form", "greg"],
        "fb": ["form", "board"],
        "cf": ["copy", "form", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "One tick is in the wrong box, and the glasses come late",
            "chips": ["`new OldLabel(..., true, ...)`", "The position gives the meaning", "A label that is wrong, no error"],
            "show": ["bri", "form", "greg"],
            "beats": [
                {"say": "Your company lends tables, chairs and glasses. A box of glasses must be at a party today.",
                 "mark": ["greg"]},
                {"say": "Bridget wants two ticks on the form: fragile, and fast. The form has a row of empty boxes, and no words.",
                 "mark": ["form"], "move": [["bf", "req", 900]]},
                {"say": "She puts the second tick one box too early. Greg reads fragile, this way up, and he drives there last.",
                 "mark": ["form"], "set": {"form": {"ticks": [0, 0, 1, 1, 0, 0, 0], "bad": True}}, "move": [["fg", "kill", 3600]], "notes": [["left", "7 arguments: one true is too early", "danger"]]},
                {"say": "In the code, a tick is a `true` in a row of arguments. In Kotlin, you write its name.",
                 "voice": "In the code, a tick is a true in a row of arguments. In Kotlin, you write its name.",
                 "mark": ["form"], "set": {"form": {"ticks": [0, 0, 1, 0, 1, 0, 0], "bad": False, "names": True}}, "notes": [["right", "named arguments: in each order", "mint"]]},
                {"say": "And what can a Java team do?",
                 "mark": ["bri"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "Bridget collects the wishes, and the stamp checks each form",
            "chips": ["`.copies(2).build()`", "The record has the rules", "A way around the check"],
            "callout": ["next", "Rule", "Put each rule into the type, and not into the builder."],
            "show": ["bri", "form", "greg"],
            "set": {"form": {"names": True}},
            "uml": UML_B,
            "beats": [
                {"say": "She takes a pad. On the telephone, a customer tells her one wish after the other, and she writes them down.",
                 "mark": ["bri"]},
                {"say": "At the end, she makes one form from the pad. In the code, the pad is a builder.",
                 "mark": ["form"], "set": {"form": {"ticks": [0, 0, 1, 0, 1, 0, 0], "names": True}}, "move": [["bf", "req", 1400]], "uml": ["builder"]},
                {"say": "Where does the check go? Not on the pad, because some forms come by a different way.",
                 "mark": ["bri"]},
                {"say": "So each form gets its stamp when it is made. In the code, the stamp is the compact constructor of a record.",
                 "mark": ["form"], "set": {"form": {"stamp": True}}, "move": [["bf", "req", 700]], "notes": [["left", "build(), new, wither: one check", "mint"], ["right", "a wither with -1: refused", "sand"]], "uml": ["product.DeliveryRequest"]},
                {"say": "Then Greg comes with a list that has a list in it.",
                 "mark": ["greg"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "One line in the wrong block gives the full round a wrong driver",
            "chips": ["`@DslMarker annotation class`", "The outer builder is in scope", "A line that changes two levels"],
            "show": ["bri", "form", "greg"],
            "set": {"form": {"names": True, "stamp": True, "ticks": [1, 0, 1, 0, 0, 0, 0]}},
            "beats": [
                {"say": "His round has one driver and many stops. Each stop has its own small form, inside the large one.",
                 "mark": ["greg"]},
                {"say": "Bridget writes a note in the block of a stop. But the pen goes to the large form, and the driver changes.",
                 "mark": ["form"], "set": {"form": {"bad": True, "note": "oops"}}, "move": [["bf", "kill", 2600]], "notes": [["left", "Round(driver=oops, ...)", "danger"]]},
                {"say": "In the code, the round is a small language of lambdas. In the inner block, both builders listen.",
                 "mark": ["form"]},
                {"say": "With `@DslMarker`, only the nearest one listens. The same line stops the build.",
                 "voice": "With D S L marker, only the nearest one listens. The same line stops the build.",
                 "mark": ["bri"], "set": {"form": {"bad": False, "note": ""}}, "notes": [["right", "with the marker: a compiler error", "mint"]]},
                {"say": "The round is correct now. And the next customer wants the same party.",
                 "mark": ["greg"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "Two forms, one board: the new glasses are in both parties",
            "chips": ["`c1.withId(\"c2\")`", "The copy has the same address", "A change in an object you own"],
            "show": ["bri", "form", "greg", "board", "copy"],
            "set": {"form": {"names": True, "stamp": True, "ticks": [1, 0, 1, 0, 0, 0, 0]}, "board": {"rows": ["tables", "", ""]}},
            "uml": UML_P,
            "beats": [
                {"say": "So she puts the form into the copy machine, and she writes a new name on the copy.",
                 "mark": ["copy"], "move": [["cf", "mine", 1300]]},
                {"say": "On the form is the line: the list is on the board. The second customer also wants glasses, so she writes them there.",
                 "mark": ["board"], "set": {"board": {"rows": ["tables", "!glasses", ""]}}, "move": [["fb", "req", 3600]]},
                {"say": "Now the first party gets glasses too. Nobody asked for them.",
                 "mark": ["form"], "move": [["fb", "kill", 500, "back"]], "notes": [["left", "c2.items().add(...): c1 changes too", "danger"]]},
                {"say": "In the code, a copy has its own fields. But a field has only the address of the list, so the two share it.",
                 "mark": ["board"], "uml": ["cart.items", "hm", "mlist"]},
                {"say": "That is a shallow copy. How can she copy a form safely?",
                 "mark": ["copy"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "The model form has a printed list that nobody can change",
            "chips": ["`tags = List.copyOf(tags)`", "Share it, or make a new list", "A caller that keeps the list"],
            "show": ["bri", "form", "greg", "board", "copy"],
            "set": {"form": {"names": True, "stamp": True, "ticks": [1, 0, 1, 0, 0, 0, 0]}, "board": {"rows": ["tables", "", ""], "name": "Printed list"}},
            "beats": [
                {"say": "She makes one model form, with a printed list on it. Nobody can write on that one.",
                 "mark": ["form"]},
                {"say": "Each copy can share the print, and that costs nothing.",
                 "mark": ["copy"], "move": [["cf", "mine", 400], ["cf", "mine", 1500]]},
                {"say": "A customer with an extra wish gets a new print. The model stays as it was.",
                 "mark": ["board"], "set": {"board": {"rows": ["tables", "!chairs", ""]}}, "notes": [["left", "the template has no change", "mint"], ["right", "withTag(...): a new list", "mint"]]},
                {"say": "In the code, the print is an unmodifiable copy of the list. The old list of the caller is not in it.",
                 "mark": ["form"]},
                {"say": "It is a good week. But one copy comes out of the machine, and it has no stamp.",
                 "mark": ["copy"], "move": [["cf", "kill", 1700]]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "A copy goes around the desk, so the check goes into the paper",
            "chips": ["`init { require(...) }`", "`copy()` calls the constructor", "A check only in the factory"],
            "show": ["bri", "form", "greg", "board", "copy"],
            "set": {"form": {"names": True, "stamp": True, "ticks": [0, 0, 1, 0, 1, 0, 0]}, "board": {"rows": ["tables", "", ""], "name": "Printed list"}},
            "beats": [
                {"say": "Bridget checked each form at her desk. The machine is behind the desk, and it asks nobody.",
                 "mark": ["copy"], "set": {"form": {"stamp": False, "bad": True}}, "move": [["cf", "kill", 2800]]},
                {"say": "In the code, the desk is a factory with a check. The method `copy()` of a data class goes around it.",
                 "voice": "In the code, the desk is a factory with a check. The method copy of a data class goes around it.",
                 "mark": ["bri"], "notes": [["left", "copy(): no check, a wrong value", "danger"]]},
                {"say": "So the check goes into the paper. In the code, that is the block `init`, and each copy runs it.",
                 "voice": "So the check goes into the paper. In the code, that is the block init, and each copy runs it.",
                 "mark": ["form"], "set": {"form": {"stamp": True, "bad": False}}, "notes": [["right", "init: copy() with -1 is refused", "mint"]]},
                {"say": "The next glasses go out. Each box has its word, the list is in print, and they come in time.",
                 "mark": ["greg"], "move": [["fg", "req", 1500]]},
                {"say": "In your code, which copy goes around the check?",
                 "mark": ["copy"]},
            ],
        },
    ],
}
