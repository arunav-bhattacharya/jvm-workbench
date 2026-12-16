"""The stage of lesson rx-07: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/rx07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your fish hall at the harbour, with a cold store, a table and a yard.
  The people      Wilma, who sorts the fish, and Patsy, who cooks for the harbour feast.
  The stake       the feast is tonight, and its money pays for a new lifeboat. Patsy needs fresh fish.
  The search      how much fish can Wilma take, and who must wait when it is too much?
  The first fix   the yard behind the hall: there is always room. Then the sun comes up, and the old fish smell.
  The turn        ask two questions: can this source wait? If not, what does one lost item cost?
  The return      the town eats, and the lifeboat is paid. In your code, where do the items wait, and how many have room there?

What each object is in code: the cold store is a source that obeys `request`, the boats are a source that cannot slow down, Wilma is the
operator in the middle, Patsy is the subscriber, the yard is a buffer, the vans are the service that `flatMap` calls.
Each number in the text below is a number of the lesson text.

How code is said: `request` is a word, `limitRate` is "limit rate", `onBackpressureLatest` is "on backpressure latest",
`onBackpressureBuffer` is "on backpressure buffer", `flatMap` is "flat map".

The boats, Wilma and Patsy stand on one line. The cold store is at the upper right. The bin, the yard or the vans are at the lower left.
"""

# "ping" is a request, "req" is a box of fish, "kill" is a loss or a refusal

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric fish hall at a harbour. A fishing boat, a woman at a table with ice and fish, and a cook stand on one line. "
           "A cold store with boxes is at the back.",
    "legend": [["a request", "ping"], ["a box of fish", "req"], ["a loss", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "boats": {"kind": "Ship", "at": [-13, 0], "phone": [-8, 0], "name": "Fishing boat", "tag": "over", "opts": {"load": True}},
        "wilma": {"kind": "FishTable", "at": [0, 0], "phone": [0, 0], "name": "Wilma", "opts": {"shirt": "yellow", "skin": "light", "hair": "#8d8790", "bun": True}},
        "patsy": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Patsy", "opts": {"shirt": "pink", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "cold": {"kind": "FishBoxes", "at": [0, 13], "phone": [0, 8], "name": "Cold store", "tag": "over", "opts": {"cold": True, "boxes": 8}},
        "bin": {"kind": "Bin", "at": [0, -13], "phone": [0, -8], "name": "Bin"},
        "yard": {"kind": "FishBoxes", "at": [0, -13], "phone": [0, -8], "name": "Yard", "opts": {"boxes": 2}},
        "vans": {"kind": "Van", "at": [0, -13], "phone": [0, -8], "name": "Van firm"},
    },
    "links": {
        "bw": ["boats", "wilma"], "cw": ["cold", "wilma"], "wp": ["wilma", "patsy"], "wb": ["wilma", "bin"], "wy": ["wilma", "yard"], "wv": ["wilma", "vans"],
    },
    "steps": [
        {   # chapter 1, part 1: request(n)
            "part": 0,
            "title": "Patsy cooks for a new lifeboat, and Wilma calls for fish",
            "chips": ["`request(2)`", "A number that goes to the source", "A caller that asks for all"],
            "show": ["boats", "wilma", "patsy", "cold", "bin"],
            "beats": [
                {"say": "Tonight is the harbour feast, and its money pays for a new lifeboat. Patsy cooks, and needs fresh fish.",
                 "mark": ["patsy"]},
                {"say": "In your fish hall, Wilma has one table with ice. She asks the cold store for two boxes, and two boxes come.",
                 
                 "mark": ["wilma"], "move": [["cw", "ping", 3300, "back"], ["cw", "req", 5200], ["cw", "req", 5900]]},
                {"say": "In the code, this call is `request`. The number goes up to the source, and the source sends no more than that.",
                 "voice": "In the code, this call is request. The number goes up to the source, and the source sends no more than that.",
                 "mark": ["cold"], "notes": [["left", "concatMap asks for 1, then 1, then 1", "plain"]]},
                {"say": "Each operator on the way can change the number. So look at it first.",
                 "mark": ["wilma"], "notes": [["right", "take(3) asks for 3", "plain"]]},
                {"say": "But Patsy is in a hurry, and she shouts: bring all of it!", "mark": ["patsy"]},
            ],
        },
        {   # chapter 2, part 2: limitRate
            "part": 1,
            "title": "All the boxes come at one time, and the fish lie on the floor",
            "chips": ["`.limitRate(100)`", "Many small requests", "One request with no limit"],
            "show": ["boats", "wilma", "patsy", "cold", "bin"],
            "beats": [
                {"say": "The cold store obeys, and it sends every box. The table is full, and the fish lie on the floor.",
                 "mark": ["wilma"], "set": {"wilma": {"fish": 4, "over": True, "sad": True}, "cold": {"boxes": 0}}, "move": [["cw", "req", 300], ["cw", "req", 800], ["cw", "req", 1300], ["cw", "req", 1800]], "notes": [["left", "1 request, and it has no limit", "danger"]]},
                {"say": "In the code, `blockLast` asks like Patsy: with no limit. A database then reads everything.",
                 "voice": "In the code, block last asks like Patsy: with no limit. A database then reads everything.",
                 "mark": ["patsy"]},
                {"say": "So Wilma stands between them, and `limitRate` is her rule. Patsy wants all, and Wilma asks for small parts.",
                 "voice": "So Wilma stands between them, and limit rate is her rule. Patsy wants all, and Wilma asks for small parts.",
                 "mark": ["wilma"], "set": {"wilma": {"fish": 2, "over": False, "sad": False}, "cold": {"boxes": 8}}, "move": [["cw", "ping", 5000, "back"]]},
                {"say": "When most of a part is gone, she calls for the next one. All the boxes arrive, and the floor stays clean.",
                 "mark": ["wilma"], "move": [["wp", "req", 600], ["cw", "ping", 1500, "back"], ["cw", "req", 3000]], "notes": [["right", "limitRate(100): 100, then 75, 75", "mint"]]},
                {"say": "The cold store can wait for a call. The boats cannot.", "mark": ["boats"]},
            ],
        },
        {   # chapter 3, part 3: a loss policy. The turn
            "part": 2,
            "title": "The boats do not wait, and Wilma must choose",
            "chips": ["`onBackpressureLatest()`", "A source that cannot slow down", "A loss that nobody sees"],
            "show": ["boats", "wilma", "patsy", "cold", "bin"],
            "beats": [
                {"say": "The boats come in, and they unload. They do not ask Wilma if she has room.",
                 "mark": ["boats"], "set": {"wilma": {"fish": 4}}, "move": [["bw", "req", 900], ["bw", "req", 1500], ["bw", "req", 2100]]},
                {"say": "In the code, a sensor or a timer is such a source. With no rule for it, the stream ends with an error.",
                 "mark": ["boats"], "notes": [["left", "no rule: an error at reading 1", "danger"]]},
                {"say": "So ask one question: what does one lost item cost?", "mark": ["wilma"]},
                {"say": "For the temperature of the sea, keep only the latest. A count of the seagulls can go into the bin.",
                 
                 "mark": ["bin"], "move": [["wb", "kill", 4800]], "notes": [["right", "Latest, Drop, or a Buffer with a size", "mint"]]},
                {"say": "But a box for the feast is an order, and must not go away in silence. So where can it wait?",
                 "mark": ["patsy"]},
            ],
        },
        {   # chapter 4, part 4: a buffer with no size. The first fix that fails
            "part": 3,
            "title": "The yard has room for everything, and then the sun comes up",
            "chips": ["`onBackpressureBuffer(10)`", "A buffer with a size", "Items wait, and memory fills"],
            "callout": ["warn", "Careful", "`onBackpressureBuffer()` with no size hides the problem in memory."],
            "show": ["boats", "wilma", "patsy", "cold", "yard"],
            "beats": [
                {"say": "Wilma puts the boxes in the yard behind the hall. It always has room, nothing is lost, and everybody is happy.",
                 "mark": ["yard"], "set": {"yard": {"boxes": 5}}, "move": [["bw", "req", 300], ["wy", "req", 1400], ["bw", "req", 2100], ["wy", "req", 3200]]},
                {"say": "Then the sun comes up. The pile grows and grows, and Patsy gets the oldest fish first.",
                 "mark": ["yard", "patsy"], "set": {"yard": {"boxes": 12, "smell": True}, "patsy": {"sad": True}}, "move": [["wy", "req", 900], ["wy", "req", 1500], ["wy", "req", 2100]], "notes": [["left", "after 500 ms: 511 items wait", "danger"]]},
                {"say": "In the code, this is a buffer with no size. It shows no error, and the source is as fast as before.",
                 "mark": ["boats"]},
                {"say": "So give the yard a size. When it is full, an error comes, and a person can act on it.",
                 "mark": ["yard"], "set": {"yard": {"boxes": 4, "smell": False}, "patsy": {"sad": False}}, "notes": [["right", "a size of 10: the error is visible", "mint"]]},
                {"say": "Now the fresh fish must go out to the kitchens.", "mark": ["wilma"]},
            ],
        },
        {   # chapter 5, part 5: the limit of flatMap, and the return
            "part": 4,
            "title": "Too many orders at one time, and the van firm says no",
            "chips": ["`.flatMap(book, 20)`", "The limit of the other side", "256 open calls, if you say nothing"],
            "show": ["boats", "wilma", "patsy", "cold", "vans"],
            "beats": [
                {"say": "Wilma orders all the vans at the same time. The firm takes twenty orders, and it refuses the others.",
                 "mark": ["vans"], "move": [["wv", "req", 900], ["wv", "req", 1400], ["wv", "req", 1900], ["wv", "kill", 5200, "back"], ["wv", "kill", 5800, "back"]], "notes": [["left", "no limit: 180 of 200 refused", "danger"]]},
                {"say": "In the code, `flatMap` opens 256 calls when you give no number.",
                 "voice": "In the code, flat map opens two hundred and fifty-six calls when you give no number.",
                 "mark": ["wilma"]},
                {"say": "So give it the number of the firm. Then each box gets a van.",
                 "mark": ["vans"], "move": [["wv", "req", 2600], ["wv", "back", 4200, "back"], ["wv", "req", 5300]], "notes": [["right", "a limit of 20: 200 of 200 accepted", "mint"]]},
                {"say": "That limit also goes up to the cold store. It sends only as fast as the vans drive.",
                 "mark": ["cold"], "move": [["cw", "ping", 900, "back"]]},
                {"say": "The town eats, and the lifeboat is paid. In your code, where do the items wait, and how many have room there?",
                 "mark": ["patsy"], "move": [["wp", "req", 300]]},
            ],
        },
    ],
}
