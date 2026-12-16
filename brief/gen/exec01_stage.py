"""The stage of lesson exec-01: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your restaurant, on its opening evening.
  The people      Rosa and Paul cook, Marta brings the orders, and you are the manager.
  The stake       you want to go home at midnight with each order cooked.
  The search      a new cook for each order costs more than the dish, and 3,000 orders put 3,000 cooks in the kitchen.
  The first fix   four cooks and one rail: fast, but a failure is silent, and the first call to close waits for nothing.
  The turn        a way to close: no new orders, a wait with a limit, and then a stop.
  The return      midnight: the light is off, and no order is lost.

What each object is in code: a cook is a worker thread, a ticket is a task, the rail is the queue of the pool, Marta is the
code that sends tasks, you are the code that opens and closes the pool, the contract is the start of a thread, the envelope
is a `Future` (the text names it, the scene does not draw it), and a red ticket is a poison pill. Each number in the text
below is a number of the lesson text.

The narration: "say" is the caption of a beat, and "voice" is the same text as the voice says it (see conc03_stage.py).
How code is said: `shutdown()` is "shut down", `shutdownNow()` is "shut down now", `awaitTermination` is "await termination".

A place is [u, v]: cells along U (down-right) and along V (up-right) from the middle of the floor. The rail is in the
middle. Marta and you are the two upper arms, and the two cooks are the two lower arms, so each link runs on
an axis. Node (u, v) mirrors node (-v, -u). exec-02 uses the same places.
"""

# packets: "req" is an order, "kill" is your stop, "poison" is a failure
ORDER, STOP = "wr", "mr"                 # from the waiter to the rail, from you to the rail
TAKE1, TAKE2 = "r1", "r2"                # from the rail to a cook

COOK1 = {"skin": "light", "hair": "#5a3a24", "face": "right"}
COOK2 = {"skin": "deep", "hair": "#1f1a17", "face": "left", "glasses": True}
CROWD = ["n1", "n2", "n3", "n4", "n5", "n6"]
WORK = lambda n: {"state": "work", "order": n}
IDLE = {"state": "idle", "order": ""}

STAGE = {
    "labels": ["Which call?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen of a restaurant. A rail for order tickets stands in the middle. Marta and you stand behind it, and "
           "Rosa and Paul, two cooks with white hats, stand in front of it, each behind a stove. Each person has a link to the rail.",
    "legend": [["an order", "req"], ["your stop", "kill"], ["a failure", "poison"]],
    "view": {"wide": [-350, -186, 700, 366], "phone": [-170, -200, 340, 402]},
    "slots": {
        "top": {"wide": [0, -164], "phone": [0, -178]},
        "left": {"wide": [-246, -62], "phone": [0, 142]},
        "right": {"wide": [246, -62], "phone": [0, 173]},
    },
    "things": {
        "rail": {"kind": "Rail", "at": [0, 0], "phone": [0, 0], "name": "Order rail"},
        "deal": {"kind": "Form", "at": [0, 0], "phone": [0, 0], "name": "Contract"},
        "marta": {"kind": "Waiter", "at": [-9, 0], "phone": [-7, 0], "name": "Marta", "tag": "over", "opts": {"face": "right", "skin": "light", "hair": "#a5632f"}},
        "you": {"kind": "Waiter", "at": [0, 9], "phone": [0, 7], "name": "You (main)", "tag": "over",
                 "opts": {"manager": True, "face": "left", "skin": "light", "hair": "#5a3a24"}},
        "c1": {"kind": "Cook", "at": [0, -9], "phone": [0, -8], "name": "Rosa", "opts": COOK1},
        "c2": {"kind": "Cook", "at": [9, 0], "phone": [8, 0], "name": "Paul", "opts": COOK2},
        "c3": {"kind": "Cook", "at": [-6, -10], "phone": None, "opts": {"skin": "mid", "hair": "#2a211b", "face": "right"}},
        "c4": {"kind": "Cook", "at": [10, 6], "phone": None, "opts": {"skin": "light", "hair": "#a5632f", "face": "left"}},
        # the crowd of step 2: a cook for each order, with no stove
        "n1": {"kind": "Cook", "at": [-1, 1], "phone": [-1, 1], "opts": {"station": "none", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "n2": {"kind": "Cook", "at": [0, -4], "phone": [0, -4], "opts": {"station": "none", "skin": "light", "hair": "#a5632f", "face": "right"}},
        "n3": {"kind": "Cook", "at": [4, 0], "phone": [4, 0], "opts": {"station": "none", "skin": "mid", "hair": "#3b2a20", "face": "left"}},
        "n4": {"kind": "Cook", "at": [3, -3], "phone": [3, -3], "opts": {"station": "none", "skin": "light", "hair": "#1f1a17", "face": "left"}},
        "n5": {"kind": "Cook", "at": [5, -9], "phone": [5, -9], "opts": {"station": "none", "skin": "mid", "hair": "#5a3a24", "face": "right"}},
        "n6": {"kind": "Cook", "at": [9, -5], "phone": [9, -5], "opts": {"station": "none", "skin": "deep", "hair": "#1f1a17", "face": "left"}},
    },
    "links": {
        "wr": ["marta", "rail", {"heads": "end"}],
        "mr": ["you", "rail", {"heads": "none", "variant": "dashed"}],
        "r1": ["rail", "c1", {"heads": "end"}],
        "r2": ["rail", "c2", {"heads": "end"}],
        "md": ["you", "deal", {"heads": "end"}],
        "d1": ["deal", "c1", {"heads": "end"}],
        "d2": ["deal", "c2", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a new cook for each order costs more than the dish
            "part": 0,
            "title": "A new cook for each order costs more than the dish",
            "chips": ["A new thread for each task", "254 ms, and 11 ms with a pool", "The threads cost more than the work"],
            "show": ["marta", "you"],
            "set": {"c1": {"name": "Cook 1"}, "c2": {"name": "Cook 2"}},
            "beats": [
                {"say": "Your restaurant opens tonight. You want to go home at midnight with each order cooked.",
                 "mark": ["you"],
                 "notes": [["left", "an order is a task", "sand"]]},
                {"say": "For each order, you hire a new cook with a new contract. In the code, that cook is a new thread.",
                 "add": ["deal", "c1"], "set": {"c1": WORK("1")},
                 "mark": ["deal"], "move": [["md", "req", 0], ["d1", "req", 1100]],
                 "notes": [["right", "a contract starts a new thread", "sand"]]},
                {"say": "5,000 small orders take 254 ms, and most of that time is paper.",
                 "voice": "Five thousand small orders take about a quarter of a second, and most of that time is paper.",
                 "add": ["c2"], "set": {"c1": IDLE, "c2": WORK("2")}, "dim": ["c1"],
                 "mark": ["deal"], "move": [["md", "req", 0], ["d2", "req", 1100]],
                 "notes": [["top", "5,000 new threads: 254 ms", "danger"]]},
                {"say": "So you hire Rosa, Paul and two more cooks one time, and a rail holds the orders: 11 ms.",
                 "voice": "So you hire Rosa, Paul and two more cooks one time, and a rail holds the orders: eleven milliseconds.",
                 "remove": ["deal"], "add": ["rail", "c3", "c4"],
                 "set": {"rail": {"orders": ["5", "6", "7"]}, "c1": {"name": "Rosa", **WORK("1")}, "c2": {"name": "Paul", **WORK("2")}, "c3": WORK("3"), "c4": WORK("4")},
                 "mark": ["c1", "c2"], "move": [["wr", "req", 0], ["r1", "req", 1400], ["wr", "req", 2600], ["r2", "req", 4000]],
                 "notes": [["right", "4 contracts, one time", "mint"], ["top", "a pool of 4 threads: 11 ms", "mint"]]},
                {"say": "That is a thread pool. But is speed the only reason for it?",
                 "mark": ["rail"],
                 "notes": [["top", "a thread pool: a few threads and one queue", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: who says stop?
            "part": 1,
            "title": "A pool of 4 cooks puts 2,996 orders on the rail",
            "chips": ["`newFixedThreadPool(4)`", "4 threads, and 2,996 tasks wait", "A queue with no limit"],
            "show": ["marta", "you", "c1", "c2", "c3", "c4"],
            "set": {"c1": WORK("1"), "c2": WORK("2"), "c3": WORK("3"), "c4": WORK("4")},
            "beats": [
                {"say": "At eight, 3,000 orders come together. With a cook for each order, 3,000 cooks stand in your kitchen.",
                 "voice": "At eight, three thousand orders come together. With a cook for each order, three thousand cooks stand in your kitchen.",
                 "add": CROWD, "mark": ["n4"],
                 "notes": [["top", "3,000 tasks: 3,000 threads", "danger"]]},
                {"say": "Who says stop? Only the computer: at 20,000 orders, the test ended with an `OutOfMemoryError`.",
                 "voice": "Who says stop? Only the computer: at twenty thousand orders, the test ended with an out of memory error.",
                 "mark": ["n4"],
                 "notes": [["top", "20,000 tasks: OutOfMemoryError", "danger"]]},
                {"say": "On the rail, a ticket waits with no cook. Four cooks work, and 2,996 orders hang there.",
                 "voice": "On the rail, a ticket waits with no cook. Four cooks work, and almost three thousand orders hang there.",
                 "remove": CROWD, "add": ["rail"], "set": {"rail": {"orders": ["5", "6", "7", "8", "9", {"n": ""}]}},
                 "mark": ["rail"], "move": [["wr", "req", 0], ["r1", "req", 1500], ["wr", "req", 2600], ["r2", "req", 4100]],
                 "notes": [["top", "4 threads, and 2,996 tasks in the queue", "mint"]]},
                {"say": "In the code, the rail is the queue of the pool, and a ticket is a task.",
                 "mark": ["rail"],
                 "notes": [["left", "a ticket is a task", "sand"], ["right", "the rail is the queue", "sand"]]},
                {"say": "But this rail has no end. And now one order goes wrong.",
                 "mark": ["rail"],
                 "notes": [["top", "4 threads, and 2,996 tasks in the queue", "mint"], ["top", "this queue has no limit", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: a failure, loud or silent
            "part": 2,
            "title": "`execute` prints a failure, and `submit` keeps it quiet",
            "chips": ["`execute`, or `submit`", "The error prints, or a `Future` keeps it", "A failure that nobody reads"],
            "show": ["marta", "you", "rail", "c1"],
            "set": {"rail": {"orders": []}, "c1": {"name": "Cook 1"}, "c2": {"name": "Cook 2"}},
            "beats": [
                {"say": "Marta sends an order, and a cook finds no eggs. Does Marta know?",
                 "set": {"c1": WORK("1")},
                 "mark": ["c1"], "move": [["wr", "req", 0], ["r1", "req", 1100]],
                 "notes": [["left", "a pool of one thread", "plain"]]},
                {"say": "With `execute`, the cook is loud: the program prints the failure. That cook goes home, and a new cook comes.",
                 "voice": "With execute, the cook is loud: the program prints the failure. That cook goes home, and a new cook comes.",
                 "set": {"c1": IDLE, "c2": IDLE}, "add": ["c2"], "dim": ["c1"],
                 "mark": ["c2"], "move": [["r1", "poison", 300, "back"]],
                 "notes": [["top", "execute: the stack trace prints", "danger"], ["right", "the next task: thread 2", "plain"]]},
                {"say": "With `submit`, nobody hears a word. The pool puts the failure in an envelope, the `Future`.",
                 "voice": "With submit, nobody hears a word. The pool puts the failure in an envelope, the future.",
                 "remove": ["c1"], "set": {"c2": WORK("2")},
                 "mark": ["rail"], "move": [["r2", "req", 0], ["r2", "poison", 1900, "back"]],
                 "notes": [["top", "submit: no line in the output", "danger"], ["right", "the Future keeps the failure", "sand"]]},
                {"say": "Marta learns the truth only when she opens it with `get()`. So use `submit` only when some code opens the envelope.",
                 "voice": "Marta learns the truth only when she opens it with get. So use submit only when some code opens the envelope.",
                 "set": {"c2": IDLE},
                 "mark": ["marta"], "move": [["wr", "poison", 600, "back"]],
                 "notes": [["left", "get() throws the failure", "mint"]]},
                {"say": "It is almost midnight. How do you close the kitchen?", "mark": ["you"]},
            ],
        },
        {   # chapter 4, part 4: shutdown() returns before the work ends
            "part": 3,
            "title": "`shutdown()` returns at 14 ms, and the cooks work to 934 ms",
            "chips": ["`shutdown()`, then `awaitTermination`", "Six orders, and no order 7", "The next line runs too early"],
            "show": ["marta", "you", "rail", "c1", "c2"],
            "set": {"rail": {"orders": ["3", "4", "5", "6"]}, "c1": WORK("1"), "c2": WORK("2")},
            "beats": [
                {"say": "Rosa and Paul still have six orders. You call `shutdown()`, and the rail takes no new order.",
                 "voice": "Rosa and Paul still have six orders. You call shut down, and the rail takes no new order.",
                 "set": {"rail": {"closed": True}},
                 "mark": ["you"], "move": [["mr", "kill", 2600]],
                 "notes": [["right", "shutdown()", "plain"]]},
                {"say": "Marta comes with order 7, and the pool rejects it.",
                 "voice": "Marta comes with order seven, and the pool rejects it.",
                 "links": {"wr": "cut"}, "mark": ["marta"], "move": [["wr", "req", 0], ["wr", "req", 1500, "back"]],
                 "notes": [["left", "order 7: rejected", "danger"]]},
                {"say": "Can you turn the light off? `shutdown()` returned at 14 ms, and the last dish came at 934 ms.",
                 "voice": "Can you turn the light off? Shut down returned after fourteen milliseconds, and the last dish came after almost one second.",
                 "set": {"rail": {"orders": []}, "c1": {"order": "5"}, "c2": {"order": "6"}},
                 "mark": ["c1", "c2"], "move": [["r1", "req", 0], ["r2", "req", 300], ["r1", "req", 2400], ["r2", "req", 2700]],
                 "notes": [["right", "shutdown() returned at 14 ms", "plain"], ["top", "the last order: 934 ms", "plain"]]},
                {"say": "So first you wait at the door, with a limit. In the code, that is `awaitTermination`.",
                 "voice": "So first you wait at the door, with a limit. In the code, that is await termination.",
                 "set": {"c1": IDLE, "c2": IDLE}, "mark": ["you"],
                 "notes": [["top", "awaitTermination: true at 935 ms", "mint"]]},
                {"say": "But what if the kitchen must stop now? Then you need a louder call.",
                 "mark": ["you"]},
            ],
        },
        {   # chapter 5, part 5: the shout, and the tickets that come back
            "part": 4,
            "title": "`shutdownNow()` stops two cooks and returns four orders",
            "chips": ["`shutdownNow()`", "An interrupt, and a list of 4 tasks", "A task that never looks up"],
            "show": ["marta", "you", "rail", "c1", "c2"],
            "set": {"rail": {"orders": ["3", "4", "5", "6"]}, "c1": WORK("1"), "c2": WORK("2")},
            "beats": [
                {"say": "On the second evening, the fire alarm rings. Six orders are in the kitchen, and after 100 ms you shout `shutdownNow()`.",
                 "voice": "On the second evening, the fire alarm rings. Six orders are in the kitchen, and after one hundred milliseconds you shout: shut down now.",
                 "set": {"rail": {"closed": True}},
                 "mark": ["you"], "move": [["mr", "kill", 4200]],
                 "notes": [["right", "shutdownNow() at 100 ms", "plain"]]},
                {"say": "The four tickets on the rail come back to your hand.",
                 "set": {"rail": {"orders": []}},
                 "mark": ["rail"], "move": [["mr", "req", 0, "back"], ["mr", "req", 350, "back"], ["mr", "req", 700, "back"], ["mr", "req", 1050, "back"]],
                 "notes": [["right", "a list: orders 3, 4, 5 and 6", "mint"]]},
                {"say": "Rosa and Paul wait for a pan, so they hear the shout and stop. The shout is an interrupt.",
                 "set": {"c1": {"state": "idle", "note": True}, "c2": {"state": "idle", "note": True}},
                 "mark": ["c1", "c2"], "move": [["r1", "kill", 400], ["r2", "kill", 400]],
                 "notes": [["top", "orders 1 and 2: interrupted in sleep", "danger"]]},
                {"say": "But a cook who never waits and never looks up does not stop. A shout is only a request.",
                 "mark": ["c1", "c2"],
                 "notes": [["top", "an interrupt is only a request", "danger"]]},
                {"say": "And what if you forget to close the kitchen?", "mark": ["you"]},
            ],
        },
        {   # chapter 6, part 6: close each pool
            "part": 5,
            "title": "An open pool keeps the program alive after the last order",
            "chips": ["`shutdown`, a wait, `shutdownNow`", "Or `close()`, with no time limit", "A program that does not exit"],
            "callout": ["next", "Rule", "Close each pool that you make: three calls with a time limit, or close() with no time limit."],
            "show": ["marta", "you", "rail", "c1", "c2"],
            "set": {"rail": {"orders": []}},
            "beats": [
                {"say": "You go home, and you close nothing. Does the program end?",
                 "remove": ["you"], "mark": ["rail"],
                 "notes": [["top", "main returned, with no shutdown()", "plain"]]},
                {"say": "No. Rosa and Paul wait at an empty rail for the next order, and the program stays alive.",
                 "mark": ["c1", "c2"],
                 "notes": [["top", "two idle threads keep the JVM alive", "danger"]]},
                {"say": "So close each pool with three calls: `shutdown`, a wait with a limit, and then `shutdownNow`.",
                 "voice": "So close each pool with three calls: shut down, a wait with a limit, and then shut down now.",
                 "add": ["you"], "set": {"rail": {"closed": True}},
                 "mark": ["you"], "move": [["mr", "kill", 2400], ["mr", "kill", 4400]],
                 "notes": [["top", "three calls, with a wait in the middle", "mint"]]},
                {"say": "With no limit, `close()` does the work. But if one dish never ends, you never go home.",
                 "voice": "With no limit, close does the work. But if one dish never ends, you never go home.",
                 "mark": ["you"],
                 "notes": [["top", "try-with-resources, or use: close()", "mint"], ["top", "close() has no timeout", "danger"]]},
                {"say": "One question is left. How does Rosa learn that the day is over?",
                 "mark": ["c1"]},
            ],
        },
        {   # chapter 7, part 7: the red tickets, and midnight
            "part": 6,
            "title": "An order behind the red tickets never gets a cook",
            "chips": ["One queue, and a loop for each thread", "A red ticket ends one loop", "A late task, with no error"],
            "show": ["marta", "you", "rail", "c1", "c2"],
            "set": {"rail": {"orders": ["3"]}, "c1": WORK("1"), "c2": WORK("2")},
            "beats": [
                {"say": "Rosa and Paul each run one loop: take a ticket, cook, take the next ticket.",
                 "mark": ["c1", "c2"], "move": [["r1", "req", 900], ["r2", "req", 1500], ["r1", "req", 3100]],
                 "notes": [["top", "the loop of a worker thread", "plain"]]},
                {"say": "To close, you hang one red ticket for each cook. A cook who takes it goes home.",
                 "set": {"rail": {"orders": ["3", {"kind": "stop"}, {"kind": "stop"}]}},
                 "mark": ["rail"], "move": [["mr", "kill", 700], ["mr", "kill", 1300]],
                 "notes": [["right", "a red ticket: a poison pill", "sand"]]},
                {"say": "But Marta saw an open rail, and she hangs order 7 behind the red tickets.",
                 "voice": "But Marta saw an open rail, and she hangs order seven behind the red tickets.",
                 "set": {"rail": {"orders": [{"kind": "stop"}, {"kind": "stop"}, {"n": "7", "kind": "late"}]}, "c1": {"order": "3"}, "c2": IDLE},
                 "mark": ["marta"], "move": [["wr", "req", 1900]],
                 "notes": [["left", "a check, then an add", "plain"]]},
                {"say": "No cook takes it, and no error comes. One lock fixes this: the check and the add are one step.",
                 "set": {"rail": {"orders": [{"n": "7", "kind": "late"}]}, "c1": IDLE}, "remove": ["c1", "c2"],
                 "mark": ["rail"],
                 "notes": [["top", "the late task never runs", "danger"], ["left", "one lock: no gap", "mint"]]},
                {"say": "At midnight, the light is off, and no order is lost. Which pool in your code does nobody close?",
                 "set": {"rail": {"orders": [], "closed": True}}, "mark": ["you"],
                 "notes": [["top", "each task ran, or the pool rejected it", "mint"], ["right", "the pool is closed", "mint"]]},
            ],
        },
    ],
}
