"""The stage of lesson pat-01, one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your pie shop, on its opening day.
  The people      Alfie, one of the eight clerks, and Florence, a customer.
  The stake       Florence hears two prices for one pie.
  The search      all clerks must read one price list. Who writes it, and when?
  The first fix   "if the wall is empty, write the list". Eight clerks look together, and the shop has eight lists.
  The turn        a room with one door: one clerk writes, and the others wait at the door.
  The return      each clerk gets the one list in the morning, and Florence hears one price. Who takes a value from a wall in your code?

What each object is in code: a clerk is a thread, the wall is a static field, the room is a class that the JVM initializes, the van is an
object with a lazy field, and the hand of the clerk is a constructor parameter.
Each number in the text below is a number of the lesson text.

How code is said: `null` is "null", `volatile` is "volatile", `by lazy` is "by lazy", `main` is "main", JDK is "J D K".

The clerks are in the middle, between the pies and Florence. The place of the list is at the upper right.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pat01_uml import singleton, holder, pass_in
# the "In the code" beat of a chapter shows the UML class diagram of its part in place of the shop (key "uml" of the
# step; the beat names the ids that it marks)
UML_1 = {"svg": singleton(True, mark=()), "phone": singleton(False, mark=())}
UML_2 = {"svg": holder(True, mark=()), "phone": holder(False, mark=())}
UML_4 = {"svg": pass_in(True, mark=()), "phone": pass_in(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric pie shop. Eight clerks stand in the middle, between a counter with pies and a customer. A board for the price list stands behind them.",
    "legend": [["a look at the list", "req"], ["the list", "back"], ["a wrong price", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "pies": {"kind": "PieCounter", "at": [-13, 0], "phone": [-9, 1], "name": "Alfie", "opts": {"shirt": "green", "skin": "mid", "hair": "#2a211b"}},
        "clerks": {"kind": "Crowd", "at": [0, 0], "phone": [0, 0], "name": "Eight clerks", "opts": {"people": 8}},
        "flo": {"kind": "Person", "at": [13, 0], "phone": [9, -1], "name": "Florence", "opts": {"shirt": "pink", "skin": "light", "hair": "#8d8d93", "bun": True, "glasses": True, "face": "left"}},
        "wall": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Wall", "tag": "over", "opts": {"rows": ["", "", ""]}},
        "room": {"kind": "ListRoom", "at": [0, 13], "phone": [-1, 9], "name": "Room with one door", "tag": "over"},
        "van": {"kind": "Van", "at": [0, 13], "phone": [-1, 9], "name": "Pie van", "tag": "over"},
        "key": {"kind": "KeyRack", "at": [0, -13], "phone": [1, -9], "name": "Key", "opts": {"keys": ["*"]}},
    },
    "links": {
        "cw": ["clerks", "wall"],
        "cr": ["clerks", "room"],
        "cv": ["clerks", "van"],
        "fc": ["clerks", "flo"],
        "pc": ["pies", "clerks"],
        "kc": ["key", "clerks", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Two clerks tell Florence two prices for one pie",
            "chips": ["`Integer.valueOf(127)`", "A name for a known solution", "A big class for a small need"],
            "show": ["pies", "clerks", "flo", "wall"],
            "beats": [
                {"say": "It is the opening day of your pie shop. Florence asks two clerks for a price, and she hears two.",
                 "mark": ["flo"], "move": [["fc", "req", 2600, "back"], ["fc", "kill", 5200]]},
                {"say": "So you say to Alfie: one price list for all.",
                 "mark": ["pies"]},
                {"say": "He knows what you mean. In the code, such a short name is a pattern: a problem that comes back, and its solution.",
                 "mark": ["pies"]},
                {"say": "The JDK uses them too. It shares one object for 127, and for 128 it makes two.",
                 "voice": "The J D K uses them too. It shares one object for one hundred twenty-seven, and for one hundred twenty-eight it makes two.",
                 "mark": ["wall"], "notes": [["left", "127 == 127: true, one object", "mint"], ["right", "128 == 128: false, two objects", "plain"]]},
                {"say": "The name of this one is singleton. But who writes the list, and when?",
                 "mark": ["wall"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "Eight clerks look at an empty wall, and each one writes a list",
            "chips": ["`if (racy == null)`", "Two threads read `null`", "A test that finds nothing"],
            "show": ["pies", "clerks", "flo", "wall"],
            "uml": UML_1,
            "beats": [
                {"say": "The list takes time, so nobody writes it too early. Your rule: if the wall is empty, write the list.",
                 "mark": ["wall"]},
                {"say": "Then eight customers come together. Eight clerks look at the wall, and for each of them it is empty.",
                 "mark": ["clerks"], "move": [["cw", "req", 1800], ["cw", "req", 2600], ["cw", "req", 3400]]},
                {"say": "So each one writes a list, and now the shop has eight.",
                 "mark": ["wall"], "set": {"wall": {"rows": ["list 1", "!list 2", "!list 3"], "torn": True}}, "move": [["cw", "kill", 300], ["cw", "kill", 1100]], "notes": [["left", "8 threads: 8 price lists", "danger"]]},
                {"say": "In the code, the clerks are threads, and the empty wall is `null`. They look, and they write later.",
                 "voice": "In the code, the clerks are threads, and the empty wall is null. They look, and they write later.",
                 "mark": ["clerks"], "uml": ["a", "b", "single.racy"]},
                {"say": "On a quiet day, the rule works, so a short test finds nothing. The wall needs a door.",
                 "mark": ["wall"], "notes": [["right", "fast load: 130 of 1,000 rounds fail", "danger"]]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "A room with one door: one clerk writes, and the others wait",
            "chips": ["`Holder.INSTANCE`", "One thread builds the object", "An object that comes too early"],
            "callout": ["next", "Rule", "Let the JVM or a lock promise the one instance."],
            "show": ["pies", "clerks", "flo", "room"],
            "uml": UML_2,
            "beats": [
                {"say": "So you build a room with one door. One clerk goes in and writes the list, and the others wait.",
                 "mark": ["room"], "move": [["cr", "req", 2800]]},
                {"say": "Then the door opens, and all read the same list.",
                 "mark": ["room"], "set": {"room": {"open": True, "list": True}}, "move": [["cr", "back", 600, "back"], ["cr", "back", 1500, "back"]], "notes": [["left", "8 threads: 1 price list", "mint"]]},
                {"say": "In the code, the room is a class. The JVM initializes a class one time, and it keeps the door for you.",
                 "mark": ["room"], "uml": ["holder", "holder.INSTANCE"]},
                {"say": "The short form is an enum. A holder, a room in the room, also waits until a clerk wants the list.",
                 "mark": ["room"], "notes": [["right", "holder, currency(): builds nothing", "mint"]]},
                {"say": "But your vans drive out, and each van needs its own list.",
                 "mark": ["pies"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "A clerk looks into the van two times, and then with a key",
            "chips": ["`private volatile ... table`", "A second look, under the lock", "A load that runs 8 times"],
            "show": ["pies", "clerks", "flo", "van", "key"],
            "beats": [
                {"say": "Each van has its own prices for the districts. One room for the full shop cannot help here.",
                 "mark": ["van"]},
                {"say": "So each van has a box with a lock. If the list is in the box, the clerk reads it and takes no key.",
                 "mark": ["van"], "move": [["cv", "req", 2600], ["cv", "back", 4000, "back"]]},
                {"say": "If the box is empty, he takes the key, and then he looks again. Perhaps a different clerk was faster.",
                 "mark": ["key"], "move": [["kc", "req", 1300], ["cv", "req", 3200]]},
                {"say": "In the code, this is double-checked locking with `volatile`. In Kotlin, you write `by lazy`.",
                 "voice": "In the code, this is double-checked locking with volatile. In Kotlin, you write by lazy.",
                 "mark": ["van"], "notes": [["left", "by lazy, default: ran 1 time", "mint"], ["right", "PUBLICATION: ran 8 times", "danger"]]},
                {"say": "Then the evening comes, and Alfie wants to test a sale.",
                 "mark": ["pies"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "Alfie tests a sale, and the next test gets the wrong price",
            "chips": ["`new OrderPricer(prices)`", "The need is in the constructor", "A change that stays"],
            "callout": ["next", "Rule", "Make one instance in `main`, and pass it in."],
            "show": ["pies", "clerks", "flo", "room"],
            "set": {"room": {"open": True, "list": True}},
            "uml": UML_4,
            "beats": [
                {"say": "He writes a price of one cent on the list. Nobody puts the old price back.",
                 "mark": ["room"], "move": [["cr", "kill", 1500]]},
                {"say": "The next test expects 900, and it gets 2. The test did not change, and the list did.",
                 "voice": "The next test expects nine hundred, and it gets two. The test did not change, and the list did.",
                 "mark": ["clerks"], "move": [["cr", "kill", 900, "back"]], "notes": [["left", "one global list: 900, and then 2", "danger"]]},
                {"say": "So in the morning, you give the one list to each clerk. Nobody goes to look for it.",
                 "mark": ["clerks"], "move": [["cr", "back", 800, "back"], ["cr", "back", 1700, "back"]], "notes": [["right", "passed in: 900 each time", "mint"]]},
                {"say": "In the code, `main` makes the object, and each constructor gets it.",
                 "voice": "In the code, main makes the object, and each constructor gets it.",
                 "mark": ["clerks"], "uml": ["main", "new", "pricer.OrderPricer"]},
                {"say": "Florence comes back, and each clerk says the same price. In your code, who takes a value from a wall that all can change?",
                 "mark": ["flo"], "move": [["fc", "back", 1300]]},
            ],
        },
    ],
}
