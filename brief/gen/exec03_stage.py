"""The stage of lesson exec-03: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-03.py reads STAGE and writes it as the key "stage" of the record.

The scene is the analogy of the lesson: a kitchen with four chopping boards and one oven. A cook is a thread, a chopping
board is a core of the processor, and the oven is the thing that a thread waits for (a slow web service, a database). One
step for each part of the lesson, in the order of the parts. Each number in the text below is a number of the lesson text.
The cinema of part 3 is the oven here, with the same numbers: 2 arrive each minute, and each one stays 5 minutes.

The kitchen is the kitchen of exec-01 and exec-02: the same cooks, and the same rail in the middle. Cooks 3 and 4 have a
link to the oven, and cooks 1 and 2 have a link to the rail.
"""

# packets: "req" is an order, "slow" is a dish for the oven, "back" is a dish that is done
OVEN3, OVEN4 = "o3", "o4"                # from a cook to the oven; "back" moves a packet from the oven
TAKE1, TAKE2 = "r1", "r2"                # from the rail to a cook

B = {"station": "board"}
COOK1 = {**B, "skin": "light", "hair": "#5a3a24", "face": "right"}
COOK2 = {**B, "skin": "deep", "hair": "#1f1a17", "face": "left", "glasses": True}
COOK3 = {**B, "skin": "mid", "hair": "#2a211b", "face": "right"}
COOK4 = {**B, "skin": "light", "hair": "#a5632f", "face": "left"}
N = {"station": "none"}
CROWD = ["n1", "n2", "n3", "n4", "n5"]
CHOP = {"state": "work"}
WAIT = {"state": "idle", "order": ""}

STAGE = {
    "labels": ["What limits the work?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen. A large oven with a window stands at the back. Four cooks with white hats stand at four "
           "chopping boards in front of it. The two outer cooks have a link to the oven.",
    "legend": [["an order", "req"], ["a dish for the oven", "slow"], ["a dish that is done", "back"]],
    "view": {"wide": [-350, -232, 700, 382], "phone": [-170, -262, 340, 478]},
    "slots": {
        "top": {"wide": [0, -212], "phone": [0, -242]},
        "left": {"wide": [-232, -112], "phone": [0, 158]},
        "right": {"wide": [232, -112], "phone": [0, 188]},
    },
    "things": {
        "oven": {"kind": "Oven", "at": [-7, 7], "phone": [-10, 10], "name": "Oven", "tag": "over"},
        "rail": {"kind": "Rail", "at": [0, 0], "phone": [1, -1], "name": "Order rail"},
        "c1": {"kind": "Cook", "at": [0, -9], "phone": [1, -9], "name": "Cook 1", "opts": COOK1},
        "c2": {"kind": "Cook", "at": [9, 0], "phone": [9, -1], "name": "Cook 2", "opts": COOK2},
        "c3": {"kind": "Cook", "at": [-7, -9], "phone": [-10, 2], "name": "Cook 3", "opts": COOK3},
        "c4": {"kind": "Cook", "at": [9, 7], "phone": [-2, 10], "name": "Cook 4", "opts": COOK4},
        "c5": {"kind": "Cook", "at": [0, 0], "phone": [1, -1], "opts": {**N, "skin": "mid", "hair": "#8a8f99", "face": "right"}},
        # the cooks who wait for the oven, with no board
        "n1": {"kind": "Cook", "at": [3, -3], "phone": [3, -3], "opts": {**N, "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "n2": {"kind": "Cook", "at": [1, -5], "phone": [1, -5], "opts": {**N, "skin": "light", "hair": "#5a3a24", "face": "right"}},
        "n3": {"kind": "Cook", "at": [5, -1], "phone": [5, -1], "opts": {**N, "skin": "mid", "hair": "#3b2a20", "face": "left"}},
        "n4": {"kind": "Cook", "at": [5, -7], "phone": [5, -7], "opts": {**N, "skin": "mid", "hair": "#a5632f", "face": "right"}},
        "n5": {"kind": "Cook", "at": [7, -5], "phone": [7, -5], "opts": {**N, "skin": "light", "hair": "#1f1a17", "face": "left"}},
    },
    "links": {
        "o3": ["c3", "oven", {"heads": "end"}],
        "o4": ["c4", "oven", {"heads": "end"}],
        "r1": ["rail", "c1", {"heads": "end"}],
        "r2": ["rail", "c2", {"heads": "end"}],
    },
    "steps": [
        {   # part 1: work that only computes
            "part": 0,
            "title": "A fifth cook at four chopping boards only waits",
            "chips": ["The cores of the processor", "One thread keeps one core busy", "More threads, and no gain"],
            "show": ["c1", "c2", "c3", "c4"],
            "set": {"c1": CHOP, "c2": CHOP, "c3": CHOP, "c4": CHOP},
            "beats": [
                {"say": "This kitchen has four chopping boards, and the cooks only chop. Do more cooks chop faster?",
                 "mark": ["c1", "c2"],
                 "notes": [["top", "work that only computes: CPU-bound", "sand"]]},
                {"say": "Four cooks keep four boards busy. A fifth cook comes, and waits for a board.",
                 "add": ["c5"], "mark": ["c5"],
                 "notes": [["top", "four boards, and five cooks", "danger"]]},
                {"say": "A board is a core of the processor. With 12 cores, 12 threads took 70 to 79 ms, and 48 threads took 77 to 89 ms.",
                 "voice": "A board is a core of the processor. With twelve cores, forty-eight threads were not faster than twelve threads.",
                 "mark": ["c5"],
                 "notes": [["left", "12 threads: 70 to 79 ms", "mint"], ["right", "48 threads: 77 to 89 ms", "danger"]]},
                {"say": "So for work that only computes, use one thread for each core. But what if a cook must wait?",
                 "remove": ["c5"], "mark": ["c3", "c4"],
                 "notes": [["top", "one thread for each core", "mint"]]},
            ],
        },
        {   # part 2: work that waits
            "part": 1,
            "title": "While the dishes bake, ten cooks can share one board",
            "chips": ["The wait of each task", "1 + 180 / 20 = 10 for each core", "Cores with nothing to do"],
            "show": ["oven", "c3", "c4"],
            "beats": [
                {"say": "Now each dish needs one minute on the board, and then nine minutes in the oven.",
                 "set": {"oven": {"dishes": 2}},
                 "mark": ["oven"], "move": [["o3", "slow", 2600], ["o4", "slow", 3200]],
                 "notes": [["top", "work that waits: I/O-bound", "sand"]]},
                {"say": "The cook waits, and the board does nothing. One thread for each core left most cores idle.",
                 "mark": ["c3", "c4"],
                 "notes": [["top", "12 threads: 1.5 of 12 cores busy", "danger"]]},
                {"say": "So send more cooks. Nine wait for the oven, one chops, and the board is always busy.",
                 "add": CROWD, "set": {"c3": CHOP, "c4": CHOP, "oven": {"dishes": 9}},
                 "mark": ["c3", "c4"], "move": [["o3", "slow", 1600], ["o4", "slow", 2600], ["o3", "back", 4000, "back"], ["o4", "back", 4800, "back"]],
                 "notes": [["top", "120 threads: 9.4 of 12 cores busy", "mint"]]},
                {"say": "The rule is one, plus the oven time divided by the board time: here, ten threads.",
                 "mark": ["oven"],
                 "notes": [["top", "1 + 180 ms / 20 ms = 10 for each core", "mint"]]},
                {"say": "How many dishes bake now?", "mark": ["oven"]},
            ],
        },
        {   # part 3: Little's law
            "part": 2,
            "title": "Two dishes each minute, for 5 minutes, put ten in the oven",
            "chips": ["The arrivals and the time inside", "L = λ x W", "More arrive than leave"],
            "callout": ["next", "Rule", "Multiply the arrival rate by the time inside. The result is the number of requests inside."],
            "show": ["oven", "c3", "c4"],
            "set": {"c3": CHOP, "c4": CHOP},
            "beats": [
                {"say": "Each minute, two dishes go into the oven, and each dish stays 5 minutes. Guess the number inside.",
                 "voice": "Each minute, two dishes go into the oven, and each dish stays five minutes. Guess the number inside.",
                 "set": {"oven": {"dishes": 2}},
                 "mark": ["oven"], "move": [["o3", "slow", 0], ["o4", "slow", 300], ["o3", "slow", 2200], ["o4", "slow", 2500], ["o3", "slow", 4200], ["o4", "slow", 4500]],
                 "notes": [["left", "2 arrive in a minute", "plain"], ["right", "each one stays 5 minutes", "plain"]]},
                {"say": "It is ten: two in a minute, times five minutes. That is Little's law.",
                 "set": {"oven": {"dishes": 10, "count": "10"}},
                 "mark": ["oven"],
                 "notes": [["top", "Little's law: 2 x 5 = 10 inside", "mint"]]},
                {"say": "It also counts requests: 400 in a second, 250 ms each, keep 100 inside.",
                 "voice": "It also counts requests: four hundred in a second, a quarter of a second each, keep one hundred inside.",
                 "set": {"oven": {"count": "100"}},
                 "mark": ["oven"],
                 "notes": [["left", "400 requests in a second", "plain"], ["right", "250 ms each", "plain"], ["top", "400 x 0.25 = 100 inside", "mint"]]},
                {"say": "If each request holds one thread, 100 threads are busy. Does a real pool obey this law?",
                 "voice": "If each request holds one thread, one hundred threads are busy. Does a real pool obey this law?",
                 "mark": ["c3", "c4"],
                 "notes": [["top", "100 requests inside: 100 busy threads", "plain"]]},
            ],
        },
        {   # part 4: check the law on a pool
            "part": 3,
            "title": "Twice the cooks end twice the dishes, if the oven has room",
            "chips": ["The time on a thread", "Threads / time = requests in a second", "A time from the code, not measured"],
            "show": ["oven", "c3", "c4"],
            "set": {"oven": {"dishes": 2}},
            "beats": [
                {"say": "A cook stands at the oven until the dish is done. So divide the cooks by the time of one dish.",
                 "mark": ["c3", "c4"], "move": [["o3", "slow", 0], ["o4", "slow", 300], ["o3", "back", 3000, "back"], ["o4", "back", 3300, "back"]],
                 "notes": [["top", "threads / time = requests in a second", "sand"]]},
                {"say": "Twice the cooks must then end twice the dishes. The test agrees, up to 20 threads.",
                 "voice": "Twice the cooks must then end twice the dishes. The test agrees, up to twenty threads.",
                 "add": ["c1", "c2", "rail"], "set": {"oven": {"dishes": 4}},
                 "mark": ["c1", "c2"], "move": [["r1", "req", 0], ["r2", "req", 400]],
                 "notes": [["left", "10 threads: 174 in a second", "mint"], ["right", "20 threads: 345 in a second", "mint"]]},
                {"say": "But measure the time. The code says 50 ms, and each request held its thread for 57 ms.",
                 "voice": "But measure the time. The code says fifty milliseconds, and each request held its thread for fifty-seven.",
                 "mark": ["oven"],
                 "notes": [["top", "50 ms in the code, 57 ms on the thread", "danger"]]},
                {"say": "With the time from the code, each prediction was too high. Next, the oven gets full.",
                 "mark": ["oven"],
                 "notes": [["top", "the error: 14 to 20 percent", "danger"]]},
            ],
        },
        {   # part 5: the smallest limit of the path
            "part": 4,
            "title": "An oven with ten places makes the extra cooks wait",
            "chips": ["The smallest limit of the path", "10 connections, so 174 in a second", "More threads only make a longer line"],
            "show": ["oven", "c3", "c4"],
            "set": {"oven": {"dishes": 10}},
            "beats": [
                {"say": "The kitchen is slow, so the manager doubles the cooks. But this oven has only ten places.",
                 "set": {"oven": {"count": "10"}},
                 "mark": ["oven"],
                 "notes": [["top", "10 connections to the database", "sand"]]},
                {"say": "Ten dishes bake. The other cooks stand in a line and hold cold food.",
                 "add": CROWD, "mark": ["n1"],
                 "notes": [["top", "the extra threads wait for a connection", "danger"]]},
                {"say": "20 threads ended 173 requests in a second. 40 threads ended 174.",
                 "voice": "Twenty threads ended one hundred seventy-three requests in a second. Forty threads ended one more.",
                 "mark": ["n1"],
                 "notes": [["left", "20 threads: 173 in a second", "plain"], ["right", "40 threads: 174 in a second", "danger"]]},
                {"say": "The full oven is often the connection pool of a database. Find the smallest limit first.",
                 "mark": ["oven"],
                 "notes": [["top", "the smallest limit is the real limit", "mint"]]},
                {"say": "And what if one slow dish takes all the cooks?", "mark": ["oven"]},
            ],
        },
        {   # part 6: the bulkhead
            "part": 5,
            "title": "A limit of 4 at the oven keeps the other cooks free",
            "chips": ["A limit for each slow service", "A `Semaphore` with 4 permits", "28 of 40 payments refused"],
            "show": ["oven", "rail", "c1", "c2", "c3", "c4"],
            "beats": [
                {"say": "Two kinds of orders arrive: quick pages, and payments that wait for a slow bank.",
                 "set": {"rail": {"orders": ["P", "H", "P", "H", "P", "H"]}},
                 "mark": ["rail"],
                 "notes": [["left", "P: a payment, 500 ms", "plain"], ["right", "H: a history page, 10 ms", "plain"], ["top", "one pool of 8 threads", "plain"]]},
                {"say": "Soon each cook waits with a payment. The pages never need the bank, and only 18 of 100 are fast.",
                 "voice": "Soon each cook waits with a payment. The pages never need the bank, and only eighteen of one hundred are fast.",
                 "set": {"c1": {"order": "P"}, "c2": {"order": "P"}, "c3": {"order": "P"}, "c4": {"order": "P"}, "oven": {"dishes": 8}, "rail": {"orders": ["H", "H", "H", "H", "H", "H"]}},
                 "mark": ["oven"], "move": [["o3", "slow", 0], ["o4", "slow", 400]],
                 "notes": [["top", "8 threads wait for the bank", "danger"]]},
                {"say": "Now the oven takes only four payments at one time. Other cooks stay free, and each page is fast.",
                 "set": {"oven": {"dishes": 4, "limit": "4"}, "c1": {"order": "H", "state": "work"}, "c2": {"order": "H", "state": "work"}, "rail": {"orders": ["H", "H"]}},
                 "mark": ["c1", "c2"], "move": [["r1", "req", 3000], ["r2", "req", 3400], ["r1", "req", 4800], ["r2", "req", 5200]],
                 "notes": [["top", "4 permits: 100 of 100 pages are fast", "mint"]]},
                {"say": "That limit is a bulkhead, like a wall inside a ship. The price: it refused 28 of 40 payments.",
                 "voice": "That limit is a bulkhead, like a wall inside a ship. The price: it refused twenty-eight of forty payments.",
                 "mark": ["oven"],
                 "notes": [["top", "a bulkhead: 4 permits for the bank", "mint"], ["left", "28 of 40 payments refused", "danger"]]},
            ],
        },
    ],
}
