"""The stage of lesson cap1-01: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap1-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the strong room under your bank, with a wall of boxes and one key on a hook for each box.
  The people      Reggie and Gladys, two clerks who move money between the boxes.
  The stake       the savings of the town are in the boxes. If the count is wrong tonight, the bank stays closed tomorrow.
  The search      who makes money appear, and who makes it vanish?
  The first fix   a key for each box. Then Reggie and Gladys each hold one key, and they wait for each other.
  The turn        the key with the lower number first, always, and the look into the box only with the key in the hand.
  The return      the two start at one bell, and the count in the evening is right.

What each object is in code: a box is an account, a key is the lock of the account, a paper slip is a `Transfer`, a clerk is a thread, the white
board is the sum, and the bell is the start line of the stress test.
Each number in the text below is a number of the lesson text.

How code is said: `Transfer` is "a transfer", `ReentrantLock` is "a lock", `CountDownLatch` is "a latch".

The wall is in the middle. Reggie is at the upper left, the board at the upper right, Gladys at the lower right, and the slip or the key or the bell at the lower left.
"""

# "req" is money or a slip, "kill" is a thing that goes wrong, "ping" is a look, "back" is a key

REGGIE = {"shirt": "green", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "right"}
GLADYS = {"shirt": "pink", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric strong room. A steel wall with six boxes stands in the middle, and each box has a key on a hook. Two clerks work at it, and "
           "a white board shows the sum.",
    "legend": [["money or a slip", "req"], ["it goes wrong", "kill"], ["a look", "ping"], ["a key", "back"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "reggie": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Reggie", "opts": REGGIE},
        "wall": {"kind": "KeyWall", "at": [0, 0], "phone": [0, 0], "name": "Boxes", "opts": {}},
        "board": {"kind": "WallBoard", "at": [0, 13], "phone": [-2, 10], "name": "The count", "tag": "over", "opts": {"rows": ["500,000"]}},
        "gladys": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Gladys", "opts": GLADYS},
        "slate": {"kind": "RuleCard", "at": [0, -13], "phone": [1, -9], "name": "Slate", "opts": {"word": "slate", "tone": "grey", "lines": 2}},
        "bell": {"kind": "AlarmClock", "at": [0, -13], "phone": [1, -9], "name": "Start bell", "opts": {}},
    },
    "links": {
        "rw": ["reggie", "wall"], "gw": ["gladys", "wall"], "bw": ["board", "wall", {"variant": "dashed"}],
        "sw": ["slate", "wall", {"variant": "dashed"}], "cw": ["bell", "wall", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: three rules
            "part": 0,
            "title": "The boxes hold ten times the money, and nobody is happy",
            "chips": ["`balance[from] -= cents;`", "Two reads of one balance", "No error, a wrong sum"],
            "show": ["reggie", "wall", "board", "gladys", "slate"],
            "beats": [
                {"say": "The savings of the town are in these boxes. If tonight's count is wrong, the bank stays closed tomorrow.",
                 "mark": ["wall", "board"]},
                {"say": "Reggie and Gladys move money between the boxes, all day. In the evening, the boxes hold far too much.",
                 "mark": ["reggie", "gladys"], "set": {"board": {"rows": ["6.1 M"], "torn": True}}, "move": [["rw", "req", 600], ["gw", "req", 1600]],
                 "notes": [["left", "expected 500,000", "plain"], ["right", "run 1: total 6,161,121 cents", "danger"]]},
                {"say": "Two people read the same number in one box. Each one writes a new number, and one of the two is lost.",
                 "mark": ["wall"], "set": {"wall": {"open": [1]}}, "move": [["rw", "ping", 300], ["gw", "ping", 500]]},
                {"say": "In the code, a box is an account, and a clerk is a thread. Write three rules: the sum stays, no box goes below zero, and nobody sees half a move.",
                 "mark": ["board"]},
            ],
        },
        {   # chapter 2, part 2: the immutable record
            "part": 1,
            "title": "One slate for all orders, and each order is wiped too early",
            "chips": ["`record Transfer(…)`", "A new value for each line", "One object, many lines"],
            "show": ["reggie", "wall", "board", "gladys", "slate"],
            "set": {"board": {"rows": ["500,000"], "torn": False}},
            "beats": [
                {"say": "First, look at the orders. The office writes each one on the same slate, wipes it, and writes the next one.",
                 "mark": ["slate"]},
                {"say": "Reggie looks up from the box, and the slate already has a different order on it. Once he reads half of one, and half of the next.",
                 "mark": ["reggie", "slate"], "set": {"slate": {"tone": "red"}}, "move": [["sw", "kill", 2900]], "notes": [["left", "15,265 of 100,000 lines arrived", "danger"]]},
                {"say": "So you throw the slate away. Each order gets its own paper, in ink.",
                 "mark": ["slate"], "set": {"slate": {"word": "order", "tone": "green", "stamp": True}}, "move": [["sw", "req", 900]], "notes": [["right", "with a record: all 100,000", "mint"]]},
                {"say": "In the code, a transfer is a record, so no thread can change it. A bad amount is refused before the paper leaves the office.",
                 "mark": ["slate"]},
            ],
        },
        {   # chapter 3, part 3: one lock per account, in one order. The first fix fails, then the turn
            "part": 2,
            "title": "Each has one key, and each waits for the key of the other",
            "chips": ["`first.lock().lock();`", "The lower id is first", "A circle of two locks"],
            "callout": ["next", "Rule", "Take the lock of the lower account id first, in each direction."],
            "show": ["reggie", "wall", "board", "gladys", "slate"],
            "set": {"slate": {"word": "order", "tone": "green", "stamp": True}},
            "beats": [
                {"say": "Now for the boxes. A key hangs at each one, and you need the two keys to move money.",
                 "mark": ["wall"]},
                {"say": "Reggie takes the key of box three and wants seven. Gladys has seven, and she wants three.",
                 "mark": ["reggie", "gladys"], "set": {"wall": {"gone": [0, 1]}}, "move": [["rw", "back", 900, "back"], ["gw", "back", 3200, "back"]],
                 "notes": [["left", "execution timed out after 15000 ms", "danger"]]},
                {"say": "They look at each other, the clock ticks, and no money moves.",
                 "mark": ["reggie", "gladys"]},
                {"say": "What if all take the lower number first? Then they reach for the same key, and one of them waits with empty hands.",
                 "mark": ["wall"], "set": {"wall": {"gone": [0]}}, "move": [["rw", "back", 1500, "back"]], "notes": [["right", "acc-03 first, then acc-07", "mint"]]},
                {"say": "In the code, each account has its own lock, and the id gives the order.",
                 "mark": ["wall"]},
            ],
        },
        {   # chapter 4, part 4: lock granularity
            "part": 3,
            "title": "Fifty keys, and for small moves the day gets longer",
            "chips": ["`LockGranularityDemo`", "More moves at one time", "Short work gets slower"],
            "show": ["reggie", "wall", "board", "gladys", "slate"],
            "set": {"slate": {"word": "order", "tone": "green", "stamp": True}, "wall": {"gone": [0, 1, 3, 4], "open": []}},
            "beats": [
                {"say": "Now five moves can go on at one time, and you expect a short day. You hold the watch, and it says the opposite.",
                 "mark": ["wall", "board"], "notes": [["left", "one lock 14 ms, account locks 59 ms", "danger"]]},
                {"say": "Why? Perhaps it takes longer to fetch two keys than to move one coin.",
                 "mark": ["reggie"], "move": [["rw", "back", 1100, "back"]]},
                {"say": "When each clerk counts a full box, it changes. Then the many keys win.",
                 "mark": ["gladys"], "set": {"wall": {"open": [0, 1, 3, 4]}}, "notes": [["right", "20,000 steps: 490 ms, then 267 ms", "mint"]]},
                {"say": "In the code, more locks give speed only when the work in them is long. The two designs are correct, so measure before you choose.",
                 "mark": ["board"]},
                {"say": "You keep the keys, because a real bank works slowly.", "mark": ["wall"]},
            ],
        },
        {   # chapter 5, part 5: check under the locks
            "part": 4,
            "title": "Look into the box with the key in your hand, not before",
            "chips": ["`if (from.balance() < cents)`", "Check and debit in one lock", "A check goes out of date"],
            "show": ["reggie", "wall", "board", "gladys", "slate"],
            "set": {"slate": {"word": "order", "tone": "green", "stamp": True}, "wall": {"gone": [], "open": []}},
            "beats": [
                {"say": "Reggie looks through the small window of a box: enough money. Then he walks to the hook for the key.",
                 "mark": ["reggie"], "move": [["rw", "ping", 900]]},
                {"say": "In these few steps, Gladys takes the money out. He pays from an empty box.",
                 "mark": ["gladys", "wall"], "set": {"wall": {"open": [1], "bad": [0]}}, "move": [["gw", "req", 700, "back"], ["rw", "kill", 3000, "back"]],
                 "notes": [["left", "overdrafts while running: 1,927", "danger"]]},
                {"say": "In the evening, other money fills the hole, and the count looks right.",
                 "mark": ["board"], "notes": [["right", "total 500,000, negative at the end: 0", "sand"]]},
                {"say": "In the code, put the check under the same locks as the debit. Check each rule where it can break, not only at the end.",
                 "mark": ["wall"], "set": {"wall": {"gone": [0, 1], "bad": [], "open": [0]}}},
                {"say": "But how do you find such a hole before the customers do?", "mark": ["board"]},
            ],
        },
        {   # chapter 6, part 6: the stress test, and the return
            "part": 5,
            "title": "One bell for all, and then you count",
            "chips": ["`go.await();`", "All threads start together", "A pass is not a proof"],
            "show": ["reggie", "wall", "board", "gladys", "bell"],
            "set": {"wall": {"gone": [], "open": [], "bad": []}},
            "beats": [
                {"say": "You try it with play money, the night before. If one clerk starts early, she is done first.",
                 "mark": ["gladys"], "notes": [["left", "no start line: 0 of 36 runs wrong", "sand"]]},
                {"say": "So all of them stand at a line, and nobody moves until the bell.",
                 "mark": ["bell"], "set": {"bell": {"ringing": True}}, "move": [["cw", "ping", 3000]], "notes": [["right", "start line: 35 of 36 runs wrong", "mint"]]},
                {"say": "Now they run into each other, and the faults show.",
                 "mark": ["reggie", "gladys"], "set": {"wall": {"gone": [0, 2, 3, 5]}}, "move": [["rw", "req", 500], ["gw", "req", 900]]},
                {"say": "In the code, the bell is a latch. After the last join, check the sum and each balance, and remember: a pass proves nothing.",
                 "mark": ["bell"]},
                {"say": "With keys in order, the count is right, and the bank opens in the morning. Which check of yours stands before its lock?",
                 "mark": ["board"], "set": {"wall": {"gone": []}, "board": {"rows": ["500,000", "!ok"]}}},
            ],
        },
    ],
}
