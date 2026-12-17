"""The stage of lesson pat-02, one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your locksmith's shop, next to a river with boats.
  The people      Cedric, the locksmith, and Toni, who lives on a boat.
  The stake       a thief comes to the boats, and Toni needs a lock that holds.
  The search      who picks the lock: the customer, or the locksmith?
  The first fix   "for an order that we do not know, give a lock of paper". It is quiet, and the boat is open.
  The turn        no rule for the unknown orders: each new kind stops the work, and a bad order gets an answer.
  The return      lock and key come from one maker, the key turns, and Toni sleeps. Which `default` is in your factory?

What each object is in code: Toni is the code that uses an object, Cedric is the factory, a lock is the object, the paper lock is the fake
of a test, the order form is the input, and the maker of a lock and its key is an abstract factory.
Each number in the text below is a number of the lesson text.

How code is said: `List.of` is "list of", `new` is "new", `default` is "default", `switch` is "switch", `Supplier` is "supplier", `parse` is "parse".

Cedric is in the middle, between the orders and Toni. The locks are at the upper right, and the boat is at the lower left.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pat02_uml import factory_method, abstract_factory
# the "In the code" beat of a chapter shows the UML class diagram of its pattern in place of the shop (key "uml" of the
# step; the beat names the ids that it marks)
UML_FM = {"svg": factory_method(True, mark=()), "phone": factory_method(False, mark=())}
UML_AF = {"svg": abstract_factory(True, mark=()), "phone": abstract_factory(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric locksmith's shop. A locksmith stands behind his bench in the middle. An order form is on one side, and a customer with a boat is on the other side.",
    "legend": [["an order", "req"], ["a lock", "back"], ["a wrong lock", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "form": {"kind": "OrderPaper", "at": [-13, 0], "phone": [-9, 1], "name": "Order form", "tag": "over", "opts": {"lines": 2}},
        "ced": {"kind": "LockBench", "at": [0, 0], "phone": [0, 0], "name": "Cedric", "opts": {"lock": "steel", "shirt": "orange", "skin": "light", "hair": "#8d8d93", "glasses": True}},
        "toni": {"kind": "Person", "at": [13, 0], "phone": [9, -1], "name": "Toni", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "lock": {"kind": "BigLock", "at": [0, 13], "phone": [-1, 9], "name": "Lock", "tag": "over", "opts": {"m": "#8fa6c0"}},
        "boat": {"kind": "SailBoat", "at": [0, -13], "phone": [1, -9], "name": "Toni's boat", "opts": {"mat": {"top": "#f0796d", "side": "#b84a40"}}},
    },
    "links": {
        "fc": ["form", "ced"],
        "ct": ["ced", "toni"],
        "cl": ["ced", "lock"],
        "bc": ["boat", "ced", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Toni asks for a lock, and Cedric picks the correct one",
            "chips": ["`List.of(...)`, `valueOf`", "A name, and a choice of class", "A constructor with no name"],
            "show": ["form", "ced", "toni", "lock", "boat"],
            "beats": [
                {"say": "A thief walks along the river at night. Toni lives on a boat there, so she comes to your shop.",
                 "mark": ["toni"]},
                {"say": "She knows no names of locks. She says: a lock for my boat door, please.",
                 "mark": ["toni"], "move": [["ct", "req", 2800, "back"]]},
                {"say": "Cedric turns to the wall, and he picks one that is good against water.",
                 "mark": ["ced"], "move": [["cl", "back", 1300, "back"]]},
                {"say": "In the code, Cedric is a factory: a method that makes an object, and that can choose its class.",
                 "mark": ["ced"]},
                {"say": "In the JDK, `List.of` gave two classes. But who tells Cedric what to pick?",
                 "voice": "In the J D K, list of gave two classes. But who tells Cedric what to pick?",
                 "mark": ["lock"], "notes": [["left", "List.of(1): List12", "plain"], ["right", "List.of(1, 2, 3): ListN", "plain"]]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "For a test, Cedric has a paper lock, and Toni asks as before",
            "chips": ["`Supplier<Messenger>`", "A function picks the class", "One subclass for each lock"],
            "show": ["form", "ced", "toni", "lock", "boat"],
            "uml": UML_FM,
            "beats": [
                {"say": "You do. In the morning, you tell him which lock to give, and Toni asks as before.",
                 "mark": ["ced"]},
                {"say": "For a test of the shop, you say: take the one of paper.",
                 "mark": ["ced"], "set": {"ced": {"lock": "paper"}, "lock": {"paper": True, "m": "#fff3d6", "name": "Paper lock"}}, "move": [["cl", "req", 2600, "back"]]},
                {"say": "The old book has a full new locksmith for each kind of lock. That works, and it costs a class each time.",
                 "mark": ["ced"], "notes": [["left", "a subclass for each kind", "danger"]]},
                {"say": "In the code, one function is sufficient. You pass in the constructor, and the shop calls it.",
                 "mark": ["ced"], "notes": [["right", "a function: no new class", "mint"]], "uml": ["notices.messengers", "notices.orderLeft"]},
                {"say": "The paper lock stays on the wall after the test. That is a bad place for it.",
                 "mark": ["lock"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "An order that nobody knows gets the lock of paper",
            "chips": ["A `switch` with no `default`", "The compiler finds the new case", "A `default` that gives a fake"],
            "callout": ["next", "Rule", "Write no `default` in the `switch` of a factory."],
            "show": ["form", "ced", "toni", "lock", "boat"],
            "beats": [
                {"say": "Your helper writes a rule for the wall: for each order that we do not know, take the last one.",
                 "mark": ["form"]},
                {"say": "Then comes a new kind of order, for a boat gate. Nobody knows it, so Toni gets the paper lock.",
                 "mark": ["toni"], "set": {"ced": {"lock": "paper"}, "lock": {"paper": True, "m": "#fff3d6", "name": "Paper lock"}}, "move": [["fc", "req", 400], ["cl", "kill", 1900, "back"], ["ct", "kill", 4000]]},
                {"say": "No alarm, no message. At night, the gate of her boat is open.",
                 "mark": ["boat"], "set": {"boat": {"lamp": "off"}}, "notes": [["left", "default: the wrong object, no error", "danger"]]},
                {"say": "In the code, the rule is the `default` of a `switch`. Without it, the build stops at the new case.",
                 "voice": "In the code, the rule is the default of a switch. Without it, the build stops at the new case.",
                 "mark": ["form"], "notes": [["right", "no default: the build stops", "mint"]]},
                {"say": "So you remove the rule. And what does Cedric do with an order that makes no sense?",
                 "mark": ["ced"], "set": {"ced": {"lock": "steel"}, "lock": {"paper": False, "m": "#8fa6c0", "name": "Lock"}}},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "A bad order gets an answer, and nobody shouts",
            "chips": ["`sealed interface SlotResult`", "Each answer has a type", "An exception for a typing error"],
            "show": ["form", "ced", "toni", "lock", "boat"],
            "beats": [
                {"say": "Toni wants the lock on her boat by a fixed hour. She writes: Friday, 23.",
                 "voice": "Toni wants the lock on her boat by a fixed hour. She writes: Friday, twenty-three.",
                 "mark": ["form"], "move": [["fc", "req", 3300]]},
                {"say": "Before, Cedric shouted at such a form, and the work of the full shop stopped.",
                 "mark": ["ced"], "move": [["fc", "kill", 900, "back"]]},
                {"say": "Now he gives one of three answers: yes, no such day, or not at this hour.",
                 "mark": ["ced"], "move": [["ct", "back", 900]], "notes": [["left", "Ok: an hour from 8 to 19", "mint"], ["right", "BadHour: 23 is not from 8 to 19", "sand"]]},
                {"say": "In the code, the answer is a sealed result. The compiler makes sure that the caller looks at each type.",
                 "mark": ["toni"]},
                {"say": "She writes a better hour, and the lock comes. But the key in the bag is from a different maker.",
                 "mark": ["toni"], "set": {"lock": {"k": "#f0796d"}}},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "Lock and key come from one maker, and the key turns",
            "chips": ["`interface CourierServices`", "One choice for a full set", "A pair that does not match"],
            "show": ["form", "ced", "toni", "lock", "boat"],
            "uml": UML_AF,
            "beats": [
                {"say": "Cedric has two makers, and he picked the lock from one and the key from the other. It does not turn.",
                 "mark": ["lock"], "set": {"lock": {"k": "#f0796d"}}, "move": [["cl", "kill", 3200, "back"]], "notes": [["left", "two factories: a wrong pair", "danger"]]},
                {"say": "So he chooses only one time: the maker. Then lock and key come out of one box.",
                 "mark": ["lock"], "set": {"lock": {"m": "#8fc07a", "k": "#8fc07a"}}, "move": [["cl", "back", 2300, "back"]]},
                {"say": "In the code, this is an abstract factory: one interface that makes each object of a set.",
                 "mark": ["ced"], "uml": ["af", "mb", "mt"]},
                {"say": "A new maker costs one line. A third thing in the box changes each maker.",
                 "mark": ["lock"], "notes": [["right", "a new method: 2 errors", "sand"]]},
                {"say": "The thief comes back, and the boat is closed. In your code, which `default` gives a lock of paper?",
                 "voice": "The thief comes back, and the boat is closed. In your code, which default gives a lock of paper?",
                 "mark": ["boat"], "set": {"boat": {"lamp": "on"}}, "move": [["ct", "back", 700]]},
            ],
        },
    ],
}
