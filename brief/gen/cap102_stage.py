"""The stage of lesson cap1-02: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap1-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the pay hall of your harbour, on payday at noon, with eight counters and eighty chairs.
  The people      Fritz, the clerk at the door, and Willa, who unloads ships and waits for her pay.
  The stake       Willa needs the money today: her son has no winter shoes.
  The search      how many counters and how many chairs does the hall need?
  The first fix   count with a guess: one payment is quick. It is not, and people stand at the door.
  The turn        measure the time of one payment first. Then each number in the hall has a reason.
  The return      at the end of the day, nobody is forgotten, and Willa goes home with a pair of shoes.

What each object is in code: the counters are the threads of a pool, the chairs are its queue, Fritz is the rejection handler, the white board
is the published snapshot, and a payment is a transfer.
Each number in the text below is a number of the lesson text.

How code is said: `ThreadPoolExecutor` is "a thread pool", `volatile` is "volatile", `shutdown()` is "shutdown".

The counters are in the middle. Fritz is at the upper left, the chairs at the upper right, Willa at the lower right, and the board at the lower left.
"""

# "req" is a person with a slip, "kill" is a person who is sent away or lost, "ping" is a look, "back" is money

FRITZ = {"shirt": "blue", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "right"}
WILLA = {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric pay hall. Eight clerks stand at counters in the middle. A room with chairs is at the back, a man stands at the door, and a "
           "woman waits for her pay.",
    "legend": [["a payment", "req"], ["refused or lost", "kill"], ["a look", "ping"], ["money", "back"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "fritz": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Fritz", "opts": FRITZ},
        "desks": {"kind": "ClerkRow", "at": [0, 0], "phone": [0, 0], "name": "Counters", "opts": {"n": 8}},
        "chairs": {"kind": "ChairRoom", "at": [-1, 12], "phone": [-2, 8], "name": "Chairs", "tag": "over", "opts": {"n": 8}},
        "willa": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Willa", "opts": WILLA},
        "board": {"kind": "WallBoard", "at": [-2, -11], "phone": [1, -9], "name": "Wall board", "opts": {"rows": ["8", "80"]}},
    },
    "links": {
        "fd": ["fritz", "desks", {"variant": "dashed"}], "cd": ["chairs", "desks"], "dw": ["desks", "willa"], "bd": ["board", "desks", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: Little's law. The first fix fails, then the turn
            "part": 0,
            "title": "Eight counters on paper, and people stand at the door",
            "chips": ["`rate * timePerTransfer`", "Rate times time", "A guess for the time"],
            "callout": ["next", "Rule", "Measure how long one task holds its thread. Size the pool from that number."],
            "show": ["fritz", "desks", "chairs", "willa", "board"],
            "beats": [
                {"say": "It is payday at noon, and Willa waits for her money. Her son has no winter shoes.",
                 "mark": ["willa"]},
                {"say": "You planned the hall on paper: so many people, so long for each one. That gives eight counters and eighty chairs.",
                 "mark": ["desks", "chairs"], "notes": [["left", "1,600 a second x 5 ms = 8", "plain"]]},
                {"say": "But each payment takes a little longer than you think. The chairs fill up, and Fritz sends people away.",
                 "mark": ["fritz", "chairs"], "set": {"chairs": {"n": 20, "standing": 3}}, "move": [["fd", "kill", 3600, "back"]], "notes": [["right", "6.2 ms: refused 815 of 4,800", "danger"]]},
                {"say": "In the code, the counters are threads, and the chairs are the queue. The law is right, and your number was a guess.",
                 "mark": ["desks"]},
                {"say": "With eleven counters, nobody stands.", "mark": ["chairs"], "set": {"chairs": {"n": 2, "standing": 0}}},
            ],
        },
        {   # chapter 2, part 2: a reason for each argument
            "part": 1,
            "title": "Give a reason for each chair, each name and each no",
            "chips": ["`new ThreadPoolExecutor(…)`", "A limit, names, a clear no", "The pool hides its choices"],
            "show": ["fritz", "desks", "chairs", "willa", "board"],
            "set": {"chairs": {"n": 20, "standing": 0}, "board": {"rows": ["no: 212"]}},
            "beats": [
                {"say": "What does Fritz do when the last chair is taken? Chairs for all sounds kind, but then people wait until the night.",
                 "mark": ["chairs"]},
                {"say": "He can also help at a counter himself. Then nobody stands at the door, and the next people see no one.",
                 "mark": ["fritz"], "move": [["fd", "req", 900]], "notes": [["left", "CallerRuns: busy for 170 ms", "sand"]]},
                {"say": "So he says it at once: come back later. And he makes a mark on the board.",
                 "mark": ["fritz", "board"], "move": [["fd", "kill", 500, "back"]], "notes": [["right", "accepted 88, rejected 212 in 1 ms", "mint"]]},
                {"say": "In the code, Fritz is the rejection handler: he counts, then he throws. Each counter has a name, so that you find it later.",
                 "mark": ["fritz"]},
                {"say": "You will need those names.", "mark": ["desks"]},
            ],
        },
        {   # chapter 3, part 3: the torn snapshot
            "part": 2,
            "title": "You count the money from counter to counter, and it is wrong",
            "chips": ["`for (a : inLockOrder) lock`", "All locks, then the sum", "Each read is safe, not the sum"],
            "show": ["fritz", "desks", "chairs", "willa", "board"],
            "set": {"chairs": {"n": 12, "standing": 0}, "board": {"rows": ["sum", "50,000"]}},
            "beats": [
                {"say": "How much money is in the hall? You walk from counter to counter, and you add.",
                 "mark": ["desks"], "move": [["bd", "ping", 2900]]},
                {"say": "You count the first drawer. Behind your back, the last clerk hands some money to the first one.",
                 "mark": ["desks"]},
                {"say": "You counted each drawer well, and still your sum is too small. The hall never held that amount.",
                 "mark": ["board"], "set": {"board": {"rows": ["sum", "49,700"], "torn": True}}, "notes": [["left", "6,059 of 6,476 sums torn", "danger"]]},
                {"say": "So you call: hands up, all of you! For one moment, no coin moves, and you count.",
                 "mark": ["desks"], "set": {"desks": {"idle": True}, "board": {"rows": ["sum", "50,000"], "torn": False}}, "notes": [["right", "every lock held: 0 torn", "mint"]]},
                {"say": "In the code, take all the account locks, in the order of the ids. Then copy the balances.",
                 "mark": ["board"]},
            ],
        },
        {   # chapter 4, part 4: volatile publication
            "part": 3,
            "title": "Count one time, and hang the number on the wall",
            "chips": ["`volatile BalanceSnapshot latest`", "One write, many reads", "A plain field is not seen"],
            "show": ["fritz", "desks", "chairs", "willa", "board"],
            "set": {"chairs": {"n": 12}, "board": {"rows": ["no. 7", "50,000"]}},
            "beats": [
                {"say": "But now each person in the hall asks for the sum. Must all hands go up each time?",
                 "mark": ["willa", "chairs"], "set": {"desks": {"idle": True}}, "notes": [["left", "500,000 accounts: 78 to 85 ms", "danger"]]},
                {"say": "No, you count from time to time, and you hang one sheet on the wall.",
                 "mark": ["board"], "set": {"desks": {"idle": False}, "board": {"rows": ["!no. 8", "50,000"]}}},
                {"say": "They see the old sheet or the new one, and never a half of each.",
                 "mark": ["willa", "board"], "move": [["bd", "ping", 900]], "notes": [["right", "version 7 or version 8, no mix", "mint"]]},
                {"say": "In the code, the sheet is an object that no code can change. One write to a volatile field shows it to all threads.",
                 "mark": ["board"]},
                {"say": "Without the word volatile, a thread can look at an old wall for ever.",
                 "mark": ["fritz"]},
            ],
        },
        {   # chapter 5, part 5: shutdown in two phases
            "part": 4,
            "title": "At closing time, nobody on a chair is forgotten",
            "chips": ["`pool.shutdown();`", "Two phases, then a list", "shutdownNow loses the queue"],
            "show": ["fritz", "desks", "chairs", "willa", "board"],
            "set": {"chairs": {"n": 20}, "board": {"rows": ["closed"]}, "desks": {"idle": False}},
            "beats": [
                {"say": "Closing time comes, and Willa still sits on her chair with her slip. Last month, Fritz just turned off the light.",
                 "mark": ["willa", "chairs"], "set": {"chairs": {"red": 20}}, "move": [["cd", "kill", 3600]], "notes": [["left", "naive stop: lost 992 of 1,000", "danger"]]},
                {"say": "Today he locks the door first, so that nobody new comes in. The counters work on until the bell.",
                 "mark": ["fritz", "desks"], "set": {"chairs": {"red": 0, "n": 6}}, "move": [["cd", "req", 2800]]},
                {"say": "After the bell, each person who still waits gets the slip back, and a word: tomorrow.",
                 "mark": ["chairs"], "notes": [["right", "two phases: lost 0", "mint"]]},
                {"say": "In the code, call shutdown, wait for the grace time, and only then shutdown now. Give back the tasks that did not start.",
                 "mark": ["fritz"]},
            ],
        },
        {   # chapter 6, part 6: thread starvation deadlock, and the return
            "part": 5,
            "title": "Two clerks wait for a person who sits on a chair",
            "chips": ["`Thread.print -l`", "Read name, state, first frame", "A task waits for its own pool"],
            "show": ["fritz", "desks", "chairs", "willa", "board"],
            "set": {"desks": {"n": 2, "idle": False}, "chairs": {"n": 3}, "board": {"rows": ["done: 0"]}},
            "beats": [
                {"say": "One quiet day, only two counters are open, and the hall stands still.",
                 "mark": ["desks"], "set": {"desks": {"idle": True}}, "notes": [["left", "active=2, queued=3, completed=0", "danger"]]},
                {"say": "Each clerk waits for a paper. The boys with the papers sit on the chairs, and wait for a counter.",
                 "mark": ["desks", "chairs"], "move": [["cd", "ping", 2200, "back"]]},
                {"say": "You look at the name on a counter, and at the line where the clerk stopped.",
                 "mark": ["desks"]},
                {"say": "In the code, a thread dump shows the same three things. A task must not wait for a task of its own pool.",
                 "mark": ["board"], "notes": [["right", "inline: completed=3", "mint"]], "set": {"board": {"rows": ["!done: 3"]}, "desks": {"idle": False}}},
                {"say": "Willa has her money, and the shoes are brown. Which pool of yours has a number that nobody measured?",
                 "mark": ["willa"], "move": [["dw", "back", 300]]},
            ],
        },
    ],
}
