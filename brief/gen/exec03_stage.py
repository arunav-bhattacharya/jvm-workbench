"""The stage of lesson exec-03: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your bakery, on a Sunday morning.
  The people      Lily and Theo at the oven, Ines and Jonas at the other boards, and more bakers when you hire them.
  The stake       the line of customers goes out to the street, and you must know how many bakers to hire.
  The search      a board is full or empty: the bakers only cut, or they wait for the oven.
  The first fix   more bakers: a fifth one waits for a board, and twice the bakers wait in front of a full oven.
  The turn        count before you hire (Little's law), find the smallest limit, and give the slow cakes a limit of their own.
  The return      the next Sunday, the line moves.

What each object is in code: a baker is a thread, a board is a core of the processor, a tray is a request, and the oven is
the thing that a thread waits for: a slow web service in parts 2 to 4, the 10 connections of a database in part 5, and the
bank of the payments in part 6. A wedding cake is a payment, and a sandwich is a history page. Each number in the text
below is a number of the lesson text. The cinema of part 3 is the oven here, with the same numbers: 2 arrive each minute,
and each one stays 5 minutes.

The bakery has the places of exec-01 and exec-02, with the same rail in the middle. Lily and Theo have a link to the oven,
and Ines and Jonas have a link to the rail.
"""

# packets: "req" is an order, "slow" is a tray for the oven, "back" is a tray that is done
OVEN3, OVEN4 = "o3", "o4"                # from a baker to the oven; "back" moves a packet from the oven
TAKE1, TAKE2 = "r1", "r2"                # from the rail to a baker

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
    "alt": "An isometric bakery. A large oven with a window stands at the back. Four bakers with white hats stand at four "
           "boards in front of it. Lily and Theo, the two outer bakers, have a link to the oven.",
    "legend": [["an order", "req"], ["a tray for the oven", "slow"], ["a tray that is done", "back"]],
    "view": {"wide": [-350, -232, 700, 382], "phone": [-170, -262, 340, 478]},
    "slots": {
        "top": {"wide": [0, -212], "phone": [0, -242]},
        "left": {"wide": [-232, -112], "phone": [0, 158]},
        "right": {"wide": [232, -112], "phone": [0, 188]},
    },
    "things": {
        "oven": {"kind": "Oven", "at": [-7, 7], "phone": [-10, 10], "name": "Oven", "tag": "over"},
        "rail": {"kind": "Rail", "at": [0, 0], "phone": [1, -1], "name": "Order rail"},
        "c1": {"kind": "Cook", "at": [0, -9], "phone": [1, -9], "name": "Ines", "opts": COOK1},
        "c2": {"kind": "Cook", "at": [9, 0], "phone": [9, -1], "name": "Jonas", "opts": COOK2},
        "c3": {"kind": "Cook", "at": [-7, -9], "phone": [-10, 2], "name": "Lily", "opts": COOK3},
        "c4": {"kind": "Cook", "at": [9, 7], "phone": [-2, 10], "name": "Theo", "opts": COOK4},
        "c5": {"kind": "Cook", "at": [0, 0], "phone": [1, -1], "opts": {**N, "skin": "mid", "hair": "#8a8f99", "face": "right"}},
        # the bakers who wait for the oven, with no board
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
        {   # chapter 1, part 1: the bakers only cut
            "part": 0,
            "title": "A fifth baker at four boards only waits",
            "chips": ["The cores of the processor", "One thread keeps one core busy", "More threads, and no gain"],
            "show": ["c1", "c2", "c3", "c4"],
            "set": {"c1": CHOP, "c2": CHOP, "c3": CHOP, "c4": CHOP},
            "beats": [
                {"say": "It is Sunday morning in your bakery, and the line goes out to the street. How many bakers do you need?",
                 "mark": ["c3", "c4"],
                 "notes": [["top", "how many threads?", "plain"]]},
                {"say": "Four bakers cut dough at four boards. You hire a fifth baker, and he waits for a board.",
                 "add": ["c5"], "mark": ["c5"],
                 "notes": [["top", "four boards, and five bakers", "danger"]]},
                {"say": "In the code, a baker is a thread, and a board is a core of the processor.",
                 "mark": ["c1", "c2"],
                 "notes": [["left", "a baker is a thread", "sand"], ["right", "a board is a core", "sand"]]},
                {"say": "On 12 cores, 12 threads took 70 to 79 ms, and 48 threads took 77 to 89 ms.",
                 "voice": "On twelve cores, forty-eight threads were not faster than twelve threads.",
                 "mark": ["c5"],
                 "notes": [["left", "12 threads: 70 to 79 ms", "mint"], ["right", "48 threads: 77 to 89 ms", "danger"]]},
                {"say": "So for work that only computes, use one thread for each core. But your bread also needs the oven.",
                 "remove": ["c5"], "mark": ["c1", "c2"],
                 "notes": [["top", "CPU-bound: one thread for each core", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the bakers wait for the oven
            "part": 1,
            "title": "While the bread bakes, ten bakers can share one board",
            "chips": ["The wait of each task", "1 + 180 / 20 = 10 for each core", "Cores with nothing to do"],
            "show": ["oven", "c3", "c4"],
            "beats": [
                {"say": "Each loaf needs one minute on the board, and then nine minutes in the oven.",
                 "set": {"oven": {"dishes": 2}},
                 "mark": ["oven"], "move": [["o3", "slow", 2400], ["o4", "slow", 3000]],
                 "notes": [["top", "work that waits: I/O-bound", "sand"]]},
                {"say": "Lily and Theo wait at the oven, and their boards are empty. In the test, only 1.5 of 12 cores were busy.",
                 "voice": "Lily and Theo wait at the oven, and their boards are empty. In the test, most of the twelve cores had no work.",
                 "mark": ["c3", "c4"],
                 "notes": [["top", "12 threads: 1.5 of 12 cores busy", "danger"]]},
                {"say": "So you send more bakers. Nine wait for the oven, one cuts, and the board is always busy.",
                 "add": CROWD, "set": {"c3": CHOP, "c4": CHOP, "oven": {"dishes": 9}},
                 "mark": ["c3", "c4"], "move": [["o3", "slow", 1600], ["o4", "slow", 2600], ["o3", "back", 3800, "back"], ["o4", "back", 4400, "back"]],
                 "notes": [["top", "120 threads: 9.4 of 12 cores busy", "mint"]]},
                {"say": "The rule is one, plus the oven time divided by the board time: here, ten threads for each core.",
                 "mark": ["oven"],
                 "notes": [["top", "1 + 180 ms / 20 ms = 10 for each core", "mint"]]},
                {"say": "But how full is the oven at that time?", "mark": ["oven"]},
            ],
        },
        {   # chapter 3, part 3: count the trays inside
            "part": 2,
            "title": "Two trays each minute, for 5 minutes, put ten in the oven",
            "chips": ["The arrivals and the time inside", "L = λ x W", "More arrive than leave"],
            "callout": ["next", "Rule", "Multiply the arrival rate by the time inside. The result is the number of requests inside."],
            "show": ["oven", "c3", "c4"],
            "set": {"c3": CHOP, "c4": CHOP},
            "beats": [
                {"say": "Now Lily and Theo bake rolls. Each minute, two trays go into the oven, and each tray stays 5 minutes.",
                 "voice": "Now Lily and Theo bake rolls. Each minute, two trays go into the oven, and each tray stays five minutes.",
                 "set": {"oven": {"dishes": 2}},
                 "mark": ["oven"], "move": [["o3", "slow", 0], ["o4", "slow", 300], ["o3", "slow", 2200], ["o4", "slow", 2500], ["o3", "slow", 4200], ["o4", "slow", 4500]],
                 "notes": [["left", "2 arrive in a minute", "plain"], ["right", "each one stays 5 minutes", "plain"]]},
                {"say": "So ten trays are inside: two in a minute, times five minutes. That is Little's law.",
                 "set": {"oven": {"dishes": 10, "count": "10"}},
                 "mark": ["oven"],
                 "notes": [["top", "Little's law: 2 x 5 = 10 inside", "mint"]]},
                {"say": "In the code, a tray is a request. 400 in a second, 250 ms each, keep 100 inside.",
                 "voice": "In the code, a tray is a request. Four hundred in a second, a quarter of a second each, keep one hundred inside.",
                 "set": {"oven": {"count": "100"}},
                 "mark": ["oven"],
                 "notes": [["left", "400 requests in a second", "plain"], ["right", "250 ms each", "plain"], ["top", "400 x 0.25 = 100 inside", "mint"]]},
                {"say": "If each request holds one thread, 100 threads are busy. So can you also count your bakers before you hire them?",
                 "voice": "If each request holds one thread, one hundred threads are busy. So can you also count your bakers before you hire them?",
                 "mark": ["c3", "c4"],
                 "notes": [["top", "100 requests inside: 100 busy threads", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: the count, with a measured time
            "part": 3,
            "title": "Twice the bakers end twice the trays, if the oven has room",
            "chips": ["The time on a thread", "Threads / time = requests in a second", "A time from the code, not measured"],
            "show": ["oven", "c3", "c4"],
            "set": {"oven": {"dishes": 2}},
            "beats": [
                {"say": "Each baker stands at the oven until the tray is done. So divide the bakers by the time of one tray.",
                 "mark": ["c3", "c4"], "move": [["o3", "slow", 0], ["o4", "slow", 300], ["o3", "back", 2800, "back"], ["o4", "back", 3100, "back"]],
                 "notes": [["top", "threads / time = requests in a second", "sand"]]},
                {"say": "Twice the bakers must then end twice the trays. The test agrees, up to 20 threads.",
                 "voice": "Twice the bakers must then end twice the trays. The test agrees, up to twenty threads.",
                 "add": ["c1", "c2", "rail"], "set": {"oven": {"dishes": 4}},
                 "mark": ["c1", "c2"], "move": [["r1", "req", 0], ["r2", "req", 400]],
                 "notes": [["left", "10 threads: 174 in a second", "mint"], ["right", "20 threads: 345 in a second", "mint"]]},
                {"say": "But use a real clock. The code says 50 ms, and each request held its thread for 57 ms.",
                 "voice": "But use a real clock. The code says fifty milliseconds, and each request held its thread for fifty-seven.",
                 "mark": ["oven"],
                 "notes": [["top", "50 ms in the code, 57 ms on the thread", "danger"]]},
                {"say": "With the time from the code, each count was 14 to 20 percent too high.",
                 "voice": "With the time from the code, each count was fourteen to twenty percent too high.",
                 "mark": ["oven"],
                 "notes": [["top", "the error: 14 to 20 percent", "danger"]]},
                {"say": "So you hire twice the bakers for the next Sunday. Does the line get shorter?",
                 "mark": ["rail"],
                 "notes": [["top", "from 20 to 40 threads", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: the oven is full
            "part": 4,
            "title": "An oven with ten places makes the extra bakers wait",
            "chips": ["The smallest limit of the path", "10 connections, so 174 in a second", "More threads only make a longer line"],
            "show": ["oven", "c3", "c4"],
            "set": {"oven": {"dishes": 10, "count": "10"}},
            "beats": [
                {"say": "No. Your oven has only ten places, and the extra bakers stand in front of it with cold dough.",
                 "add": CROWD, "mark": ["n1"],
                 "notes": [["top", "the extra threads wait for a connection", "danger"]]},
                {"say": "In the code, this oven is a database, and it has 10 connections.",
                 "voice": "In the code, this oven is a database, and it has ten connections.",
                 "mark": ["oven"],
                 "notes": [["top", "10 connections to the database", "sand"]]},
                {"say": "20 threads ended 173 requests in a second, and 40 threads ended 174.",
                 "voice": "Twenty threads ended one hundred seventy-three requests in a second, and forty threads ended one more.",
                 "mark": ["n1"],
                 "notes": [["left", "20 threads: 173 in a second", "plain"], ["right", "40 threads: 174 in a second", "danger"]]},
                {"say": "More bakers do not make an oven bigger. So find the smallest limit first, and then hire.",
                 "mark": ["oven"],
                 "notes": [["top", "the smallest limit is the real limit", "mint"]]},
                {"say": "Then a hotel orders wedding cakes. What about the customers who want only a sandwich?", "mark": ["oven"],
                 "notes": [["top", "one slow service for all the threads?", "plain"]]},
            ],
        },
        {   # chapter 6, part 6: a limit for the cakes, and the next Sunday
            "part": 5,
            "title": "A limit of 4 at the oven keeps the other bakers free",
            "chips": ["A limit for each slow service", "A `Semaphore` with 4 permits", "28 of 40 payments refused"],
            "show": ["oven", "rail", "c1", "c2", "c3", "c4"],
            "beats": [
                {"say": "The cakes are slow, and a sandwich needs no oven. All orders hang on one rail.",
                 "set": {"rail": {"orders": ["C", "S", "C", "S", "C", "S"]}},
                 "mark": ["rail"],
                 "notes": [["left", "C: a cake is a payment, 500 ms", "plain"], ["right", "S: a sandwich is a page, 10 ms", "plain"], ["top", "one pool of 8 threads", "plain"]]},
                {"say": "Soon each baker waits with a cake, and only 18 of 100 sandwiches are fast.",
                 "voice": "Soon each baker waits with a cake, and only eighteen of one hundred sandwiches are fast.",
                 "set": {"c1": {"order": "C"}, "c2": {"order": "C"}, "c3": {"order": "C"}, "c4": {"order": "C"}, "oven": {"dishes": 8}, "rail": {"orders": ["S", "S", "S", "S", "S", "S"]}},
                 "mark": ["oven"], "move": [["o3", "slow", 0], ["o4", "slow", 400]],
                 "notes": [["top", "8 threads wait for the bank", "danger"]]},
                {"say": "So the oven takes only four cakes at one time. Ines and Jonas stay free, and each sandwich is fast.",
                 "set": {"oven": {"dishes": 4, "limit": "4"}, "c1": {"order": "S", "state": "work"}, "c2": {"order": "S", "state": "work"}, "rail": {"orders": ["S", "S"]}},
                 "mark": ["c1", "c2"], "move": [["r1", "req", 2600], ["r2", "req", 3000], ["r1", "req", 4200], ["r2", "req", 4600]],
                 "notes": [["top", "4 permits: 100 of 100 pages are fast", "mint"]]},
                {"say": "That limit is a bulkhead, and it has a price: you refuse 28 of 40 cakes.",
                 "voice": "That limit is a bulkhead, and it has a price: you refuse twenty-eight of forty cakes.",
                 "mark": ["oven"],
                 "notes": [["top", "a bulkhead: 4 permits for the bank", "mint"], ["left", "28 of 40 payments refused", "danger"]]},
                {"say": "The next Sunday, the line moves, because you count before you hire. Where is the smallest limit in your code?",
                 "mark": ["c1", "c2"],
                 "notes": [["left", "measure, count, then choose the size", "mint"], ["right", "a limit for each slow service", "mint"]]},
            ],
        },
    ],
}
