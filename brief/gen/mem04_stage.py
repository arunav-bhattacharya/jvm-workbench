"""The stage of lesson mem-04: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/mem-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your plant nursery in the spring, with trays of young plants and a glass house.
  The people      Flora, the gardener, Doug, who pays the bills, and the customers.
  The stake       the shop stops each time Flora cleans a tray. If the customers go, the nursery closes.
  The search      what makes a stop long, and what makes it short?
  The first fix   Doug gives an order: each stop must be shorter. But the floor is full, and the order makes no free place.
  The turn        look for the free squares, and give the plants more floor.
  The return      the customers go home with flowers. In your log, which line says that no square was free?

What each object is in code: the young tray is eden, the fresh tray is a survivor space, the glass house is the old generation, a flag is a
marked card, a square of the floor is a region, a large tree is a humongous object.
Each number in the text below is a number of the lesson text.

How code is said: eden is a word, G1 is "gee one", "write barrier" are words, `Evacuation Failure` is "evacuation failure",
humongous is a word.

The young plants, Flora and the customers stand on one line. The glass house is at the upper right. The fresh tray (or the floor) is at the
lower left.
"""

# "mine" is a plant that moves, "kill" is a plant that has no place, "msg" is an order

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric plant nursery. A gardener stands between a tray with young plants and a group of customers. "
           "A glass house with large plants is at the back, and a fresh tray is at the front.",
    "legend": [["a plant that moves", "mine"], ["an order", "msg"], ["a plant with no place", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "young": {"kind": "SeedTray", "at": [-13, 0], "phone": [-8, 0], "name": "Young plants", "tag": "over", "opts": {"live": 12, "dead": 0}},
        "flora": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Flora", "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "shop": {"kind": "Crowd", "at": [13, 0], "phone": [8, 0], "name": "Customers"},
        "glass": {"kind": "GreenHouse", "at": [0, 13], "phone": [0, 8], "name": "Glass house", "tag": "over", "opts": {"plants": 2}},
        "fresh": {"kind": "SeedTray", "at": [0, -13], "phone": [0, -8], "name": "Fresh tray", "opts": {"live": 0}},
        "floor": {"kind": "FloorPlots", "at": [0, -13], "phone": [0, -8], "name": "Floor", "opts": {"list": "yyo..oy...o."}},
    },
    "links": {
        "yf": ["young", "flora"], "ff": ["flora", "fresh"], "fl": ["flora", "floor"], "fg": ["flora", "glass"], "sf": ["shop", "flora"],
    },
    "steps": [
        {   # chapter 1, part 1: the generations
            "part": 0,
            "title": "Flora cleans a tray, and the customers wait",
            "chips": ["eden, survivor, old", "Most objects die young", "A cache of ten minutes"],
            "show": ["young", "flora", "shop", "glass", "fresh"],
            "beats": [
                {"say": "It is spring in your plant nursery, and the shop is full. But each time Flora cleans a tray, the shop stops.",
                 "mark": ["flora", "shop"]},
                {"say": "Doug, who pays the bills, is afraid. If the customers go, the nursery closes.",
                 "mark": ["shop"], "move": [["sf", "msg", 800]]},
                {"say": "Most of the young plants die soon. So Flora does not pick out the dead ones.",
                 "mark": ["young"], "set": {"young": {"live": 3, "dead": 9}}, "notes": [["left", "161 MB before, and 20 MB after", "plain"]]},
                {"say": "She moves the few that live into a fresh tray, and the old tray is free. The old ones go to the glass house.",
                 "mark": ["fresh"], "set": {"young": {"live": 0, "dead": 0}, "fresh": {"live": 3}, "glass": {"plants": 3}}, "move": [["yf", "mine", 300], ["ff", "mine", 1400], ["fg", "mine", 5200]]},
                {"say": "The tray is eden, and the glass house is the old generation.", "mark": ["glass"]},
            ],
        },
        {   # chapter 2, part 2: the cost of a collection
            "part": 1,
            "title": "The living plants make the stop long, and not the dead ones",
            "chips": ["Keep fewer objects alive", "A copy costs, garbage does not", "Many objects of a medium life"],
            "show": ["young", "flora", "shop", "glass", "fresh"],
            "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 3}},
            "beats": [
                {"say": "Doug thinks that the dead plants make the work. Flora laughs: she does not touch one of them.",
                 "mark": ["young"]},
                {"say": "With three living plants in the tray, the stop is short.",
                 "mark": ["fresh"], "set": {"fresh": {"live": 3}}, "move": [["yf", "mine", 300], ["ff", "mine", 1300]], "notes": [["right", "5 MB alive: about 3 ms", "mint"]]},
                {"say": "With a tray full of living plants, she walks and walks, and the customers look at the clock.",
                 "mark": ["shop"], "set": {"young": {"live": 12, "dead": 0}, "fresh": {"live": 9}}, "move": [["yf", "mine", 300], ["ff", "mine", 1100], ["yf", "mine", 1600], ["ff", "mine", 2400], ["yf", "mine", 2900], ["ff", "mine", 3700]], "notes": [["left", "200 MB alive: 57 to 92 ms", "danger"]]},
                {"say": "In the code, a collection copies the live objects. All threads stop, because a copy changes the address of an object.",
                 "mark": ["flora"]},
                {"say": "Does she also look through the glass house each time?", "mark": ["glass"]},
            ],
        },
        {   # chapter 3, part 3: the write barrier and the card table
            "part": 2,
            "title": "A small flag for each string, and a short walk",
            "chips": ["`old[i] = photo`", "The write barrier makes a note", "Each store of a reference pays"],
            "show": ["young", "flora", "shop", "glass", "fresh"],
            "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 5}},
            "beats": [
                {"say": "Some old plants hold a young one with a string. If Flora forgets it, she throws away a plant that lives.",
                 "mark": ["glass"]},
                {"say": "To look at each old plant takes all day. So she puts a flag there when she ties a string.",
                 "mark": ["flora"], "set": {"glass": {"flags": 1}}, "move": [["fg", "msg", 3500]]},
                {"say": "When she cleans a tray, she goes only to the flags.",
                 "mark": ["glass"], "set": {"glass": {"flags": 2}}, "notes": [["right", "10 stores: 277 cards, not 781,250", "mint"]]},
                {"say": "In the code, the flag is a marked card, and each store of a reference sets it. This is the write barrier.",
                 "mark": ["glass"]},
                {"say": "It costs a little each time, in all of your code. Then a large tree arrives.", "mark": ["flora"]},
            ],
        },
        {   # chapter 4, part 4: regions and humongous objects
            "part": 3,
            "title": "A floor of squares, and a tree that needs a full row",
            "chips": ["`-XX:G1HeapRegionSize`", "Each square can change its role", "An array over half a region"],
            "show": ["young", "flora", "shop", "glass", "floor"],
            "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 5, "flags": 2}},
            "beats": [
                {"say": "Flora paints squares on the floor. Each square is for young plants, or for old ones.",
                 "mark": ["floor"], "move": [["fl", "mine", 2600]]},
                {"say": "In the code, this is the collector G1, and a square is a region. It can clean only some of them.",
                 "voice": "In the code, this is the collector gee one, and a square is a region. It can clean only some of them.",
                 "mark": ["floor"], "notes": [["right", "a heap of 1 GB: regions of 1 MB", "plain"]]},
                {"say": "But the large tree does not fit into one square. It takes a full row, and nobody can use the rest of it.",
                 "mark": ["floor"], "set": {"floor": {"list": "yyo.tttto.y."}}, "notes": [["left", "3 MiB + 16 bytes: four regions", "danger"]]},
                {"say": "In the code, such an object is humongous. Read a large file in pieces, or make the squares larger.",
                 "mark": ["flora"]},
                {"say": "More plants come, and more. Then no square is free.",
                 "mark": ["floor"], "set": {"floor": {"list": "yyoyttttoyoy"}}},
            ],
        },
        {   # chapter 5, part 5: the cycle and evacuation failure. The first fix that fails, the turn and the return
            "part": 4,
            "title": "Doug orders shorter stops, and the floor is still full",
            "chips": ["`-Xmx1g`, and not a pause goal", "No free region for a copy", "`Evacuation Failure` in the log"],
            "callout": ["tip", "Good to know", "`Evacuation Failure` in a log: give more heap, or keep less alive."],
            "show": ["young", "flora", "shop", "glass", "floor"],
            "set": {"young": {"live": 9, "dead": 3}, "glass": {"plants": 6, "flags": 2}, "floor": {"list": "yyoyooyyoyoy"}},
            "beats": [
                {"say": "Flora has a living plant in her hand, and she finds no place for it. The shop stops.",
                 "mark": ["flora"], "move": [["yf", "mine", 500], ["fl", "kill", 2600]]},
                {"say": "So Doug gives an order: each stop must be shorter! Flora runs, and the floor is still full.",
                 "mark": ["shop"], "move": [["sf", "msg", 900]], "notes": [["left", "a goal of 20 ms: still 73 failures", "danger"]]},
                {"say": "In the code, that is a shorter pause goal. It makes no free region.", "mark": ["floor"]},
                {"say": "Then they open the wall, and the floor has more squares. Each plant that moves finds a place.",
                 "mark": ["floor"], "set": {"floor": {"rows": 4, "list": "yyo.oy..o...y..."}}, "move": [["fl", "mine", 3200]], "notes": [["right", "-Xmx1g: 0 failures", "mint"]]},
                {"say": "The customers go home with flowers. In your log, which line says that no square was free?",
                 "mark": ["shop"], "move": [["sf", "mine", 600, "back"]]},
            ],
        },
    ],
}
