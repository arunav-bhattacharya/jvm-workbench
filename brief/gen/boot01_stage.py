"""The stage of lesson boot-01: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/boot-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your corner shop, early in the morning, with a bus stop in front of it.
  The people      Peggy, who opens the shop, and Jake, who wants a cup of tea before his bus.
  The stake       the sign says "open", and Jake misses his bus, because the tea comes too late.
  The search      you stand next to Peggy, and you watch which boxes she opens, and when.
  The first fix   the coffee machine goes into a closed box. The shop opens sooner, and Jake's tea is still late.
  The turn        you take the time at Jake's hand, and not at the sign. Then Peggy makes one cup before she opens.
  The return      the next morning, Jake has his tea and his bus. Which box opens at each start of your service?

What each object is in code: the shop is a JVM, a box is a class, the work to set up a box is its static code, the coffee machine is an
HTTP client in a static field, the closed box is the holder class, the sign is the line `started in`, Jake's tea is the first 200, and
the space of the shop is the memory: the space in the contract is committed, the space in use is the RSS.
Each number in the text below is a number of the lesson text.

Peggy is in the middle, between the boxes and Jake. The thing that costs time, or measures it, is at the upper right.
"""

# "req" is a thing that Peggy takes or sets up, "back" is a thing that a customer gets, "ping" is a wish, "write" is a note or a time

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric corner shop. A woman stands behind a counter with a sign. Boxes with goods stand behind her, a man waits in front, "
           "and a large coffee machine stands at the side.",
    "legend": [["Peggy takes a thing", "req"], ["a customer gets it", "back"], ["a wish", "ping"], ["a time or a note", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "boxes": {"kind": "BoxHall", "at": [-13, 0], "phone": [-8, 0], "name": "Boxes", "tag": "over", "opts": {"boxes": 12}},
        "peggy": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Peggy", "opts": {"sign": "closed", "bad": True, "shirt": "purple", "skin": "light", "hair": "#b9b2aa", "bun": True, "glasses": True, "face": "left"}},
        "jake": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Jake", "opts": {"shirt": "orange", "skin": "mid", "hair": "#3b2a20", "face": "left"}},
        "door": {"kind": "ShopDoor", "at": [0, -13], "phone": [0, -8], "name": "Shop door", "opts": {"closed": True}},
        "shelf": {"kind": "ShopShelf", "at": [0, 14], "phone": [0, 9], "name": "Shelves", "tag": "over", "opts": {"goods": False}},
        "price": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Price list"},
        "coffee": {"kind": "CoffeeMachine", "at": [0, 13], "phone": [0, 8], "name": "Coffee machine", "tag": "over"},
        "shut": {"kind": "Parcel", "at": [0, 13], "phone": [0, 8], "name": "Closed box", "tag": "over"},
        "watch": {"kind": "Stopwatch", "at": [0, -13], "phone": [0, -8], "name": "Your stopwatch", "opts": {"value": 0.1}},
        "tea": {"kind": "TeaSet", "at": [0, -13], "phone": [0, -8], "name": "Tea", "opts": {"cups": 0}},
        "paper": {"kind": "Form", "at": [0, 14], "phone": [0, 9], "name": "Contract", "tag": "over"},
    },
    "links": {
        "bm": ["boxes", "peggy"], "ms": ["peggy", "jake"],
        "mh": ["peggy", "shelf"], "mp": ["price", "peggy", {"variant": "dashed"}],
        "mc": ["peggy", "coffee"], "mb": ["peggy", "shut"],
        "mw": ["peggy", "watch", {"variant": "dashed"}], "mt": ["tea", "peggy"],
        "mo": ["paper", "peggy", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: start-up is work on every launch. The stake
            "part": 0,
            "title": "Each morning the shop is empty, so Peggy opens each box again",
            "chips": ["The launch of a small program", "The JVM loads its classes", "All of it again at each start"],
            "show": ["boxes", "peggy", "jake", "door", "shelf"],
            "beats": [
                {"say": "It is seven in the morning, and your corner shop is dark. Jake wants a cup of tea, and his bus leaves soon.",
                 "mark": ["jake"], "move": [["ms", "ping", 3600, "back"]]},
                {"say": "Peggy puts on the lights. Then she opens box after box, and fills the shelves.",
                 "mark": ["peggy"], "set": {"shelf": {"goods": True}}, "move": [["bm", "req", 1500], ["mh", "req", 2600], ["bm", "req", 3400]],
                 "notes": [["left", "one small program: 804 classes", "sand"]]},
                {"say": "In the evening, all goes back into the boxes. The next morning, she starts from zero.",
                 "mark": ["boxes"], "set": {"shelf": {"goods": False}}, "move": [["mh", "req", 300, "back"], ["bm", "req", 1300, "back"]]},
                {"say": "In the code, the shop is a JVM, and each box is a class.",
                 "voice": "In the code, the shop is a JVM, and each box is a class.",
                 "mark": ["peggy", "boxes"],
                 "notes": [["right", "782 came ready from the JDK archive", "mint"]]},
                {"say": "Jake looks at his watch. Must she open so many?", "mark": ["jake"]},
            ],
        },
        {   # chapter 2, part 2: when static code runs
            "part": 1,
            "title": "A box costs little until Peggy uses the thing in it",
            "chips": ["`static { }` and `<clinit>`", "It runs at the first real use", "One call runs all of it"],
            "show": ["boxes", "peggy", "jake", "price", "coffee"],
            "beats": [
                {"say": "You watch her. When she only reads the name on a box, nothing happens.",
                 "mark": ["boxes"],
                 "notes": [["left", "B.class: loads, runs no static code", "mint"]]},
                {"say": "A price from her own list does not even need the box. She copied it long ago.",
                 "mark": ["price"], "move": [["mp", "back", 700]]},
                {"say": "But when she uses the thing in a box, she must set it up first. In the code, that work is the static code of the class.",
                 "mark": ["peggy"], "move": [["bm", "req", 600]],
                 "notes": [["right", "new G(): loads, and runs static code", "danger"]]},
                {"say": "It runs one time, at the first real use.", "mark": ["boxes"]},
                {"say": "And one box has a very large coffee machine. She sets it up each morning, before she opens the door.",
                 "mark": ["coffee"], "move": [["mc", "req", 900]]},
            ],
        },
        {   # chapter 3, part 3: the holder class. The first fix
            "part": 2,
            "title": "The coffee machine stays in its box, and the shop opens early",
            "chips": ["`Holder.DEPOT`", "The first caller pays, not the start", "The first caller waits for it"],
            "show": ["boxes", "peggy", "jake", "door", "coffee"],
            "beats": [
                {"say": "The machine needs its water, its pipes and its heat. Nobody asked for coffee this morning.",
                 "mark": ["coffee"], "set": {"coffee": {"on": True}}, "move": [["mc", "req", 800]],
                 "notes": [["left", "client in a static field: 187 to 193 ms", "danger"]]},
                {"say": "In the code, it is an HTTP client in a static field. Each start makes it, also when no request needs it.",
                 "mark": ["coffee"], "voice": "In the code, it is an HTTP client in a static field. Each start makes it, also when no request needs it."},
                {"say": "So Peggy puts it into a closed box of its own. She opens this box only when a customer asks for coffee.",
                 "mark": ["shut"], "remove": ["coffee"], "add": ["shut"], "move": [["mb", "req", 900]]},
                {"say": "That box is the holder class.", "mark": ["shut"],
                 "notes": [["right", "with a holder: 97 to 100 ms", "mint"]]},
                {"say": "The shop opens much sooner now. And Jake still misses his bus.",
                 "mark": ["jake"], "set": {"peggy": {"sign": "open", "bad": False}, "door": {"closed": False}}},
            ],
        },
        {   # chapter 4, part 4: three clocks. The turn
            "part": 3,
            "title": "The sign says open, and the tea comes much later",
            "chips": ["`started in 58 ms`", "Three clocks, three moments", "The log stops too early"],
            "callout": ["next", "Rule", "Measure from the launch to the first correct answer, from outside the process."],
            "show": ["boxes", "peggy", "jake", "watch", "shut"],
            "set": {"peggy": {"sign": "open", "bad": False}},
            "beats": [
                {"say": "Peggy does not understand it. Her notebook says that the shop was open in time.",
                 "mark": ["peggy"]},
                {"say": "So you take the time at three points. They are the lights, the sign, and the cup in Jake's hand.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.6}}, "move": [["mw", "write", 1600], ["mw", "write", 3200], ["mw", "write", 4800]],
                 "notes": [["left", "lights: 15 ms, sign: 58 ms", "sand"]]},
                {"say": "In the code, the sign is the line that says started. The cup is the first correct answer.",
                 "mark": ["jake"], "move": [["ms", "back", 3300]],
                 "notes": [["right", "the cup, the first 200: 95 ms", "danger"]]},
                {"say": "Jake cannot drink a sign. Only the third time counts, and one morning proves nothing, so you measure fifteen.",
                 "mark": ["watch"]},
                {"say": "But what does Peggy do between the sign and the cup?", "mark": ["peggy"]},
            ],
        },
        {   # chapter 5, part 5: the first request loads its own classes
            "part": 4,
            "title": "The first cup needs boxes that nobody opened before",
            "chips": ["The first request", "It loads its own classes", "The first user waits for them"],
            "show": ["boxes", "peggy", "jake", "tea", "shut"],
            "set": {"peggy": {"sign": "open", "bad": False}},
            "beats": [
                {"say": "She looks for the tea. Then for the pot, then for a cup, and each one is in a box that is still closed.",
                 "mark": ["peggy"], "move": [["bm", "req", 900], ["bm", "req", 2400], ["bm", "req", 3900]],
                 "notes": [["left", "request 1: 235 classes, 32.0 ms", "danger"]]},
                {"say": "The second customer gets tea at once, because all of it stands on the counter.",
                 "mark": ["tea"], "set": {"tea": {"cups": 2}}, "move": [["mt", "back", 700]],
                 "notes": [["right", "request 2: 0 classes, 1.4 ms", "mint"]]},
                {"say": "In the code, the first request loads its own classes, and a user pays for it.",
                 "mark": ["boxes"]},
                {"say": "So Peggy makes one cup for herself, before she turns the sign. That is a practice request.",
                 "mark": ["peggy"], "set": {"tea": {"cups": 1}}, "move": [["mt", "req", 600]]},
                {"say": "Now Jake gets his tea in time. Only the rent is left.", "mark": ["jake"], "move": [["ms", "back", 500]]},
            ],
        },
        {   # chapter 6, part 6: RSS, and the return
            "part": 5,
            "title": "You pay for the space in use, not for the space in the contract",
            "chips": ["`ps -o pid,rss,args`", "The RSS is the memory in RAM", "The heap is only one part"],
            "show": ["boxes", "peggy", "jake", "paper", "tea"],
            "set": {"peggy": {"sign": "open", "bad": False}, "tea": {"cups": 1}},
            "beats": [
                {"say": "Your contract gives you a large space, and Peggy uses one corner of it.",
                 "mark": ["paper"],
                 "notes": [["left", "committed: 614 MB, in RAM: 63 MB", "sand"]]},
                {"say": "In the code, the contract is the committed memory. The corner is the memory that the process uses now, and its name is RSS.",
                 "voice": "In the code, the contract is the committed memory. The corner is the memory that the process uses now, and its name is R S S.",
                 "mark": ["peggy"]},
                {"say": "The goods on the shelves are a small part of that corner. The counter and the lights need space too.",
                 "mark": ["boxes"], "notes": [["right", "the heap in use: 10 MB", "plain"]]},
                {"say": "The next morning, Jake drinks his tea at the bus stop, and the bus comes.",
                 "mark": ["jake"], "move": [["ms", "back", 400]]},
                {"say": "And in your service, which box opens at each start, although nobody asks for it?", "mark": ["boxes"]},
            ],
        },
    ],
}
