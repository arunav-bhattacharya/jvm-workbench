"""The stage of lesson pat-11, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat11.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your yard with fir trees, on a Saturday in December.
  The people      Louise, who takes the orders, and Vic, who puts the trees into nets.
  The stake       all the families want their tree today, and the yard closes in the evening.
  The search      who waits, who goes away, and who gets a fast no?
  The first fix   look first, and then act. Two people look at the same moment, and both act.
  The turn        to look and to take is one step. Then one wins, and the others know it at once.
  The return      the last tree goes home, and each packer gets a card and goes home too. Where does your code look first and act later?

What each object is in code: Louise is the producer, the rail is a queue with a limit, Vic and his team are the consumers, the sign at the trees
is an `AtomicBoolean`, the telephone lines are permits, and the fuse box is the circuit breaker.
Each number in the text below is a number of the lesson text.

How code is said: `compareAndSet` is "compare and set", `finally` is "finally".

The rail or the telephones are in the middle, between Louise and Vic. The trees are at the lower left, and the fuse box is at the upper right.
"""

import pathlib as _pl, sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from pat11_uml import producer_consumer, breaker
# the "In the code" beat of a chapter shows the UML class diagram of its pattern in place of the scene (key "uml" of the
# beat: the parts that the voice names). The picture has no mark of its own: the beat marks it. Only Producer-Consumer
# and Circuit Breaker have classes and roles; the other chapters keep the scene.
UML_PC = {"svg": producer_consumer(True, mark=()), "phone": producer_consumer(False, mark=())}
UML_B = {"svg": breaker(True, mark=()), "phone": breaker(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric yard with fir trees. A rail with order slips hangs between a woman at a desk and a man who puts a tree into a net. Trees stand in front.",
    "legend": [["an order or a call", "req"], ["an answer", "back"], ["a no", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "lou": {"kind": "StampDesk", "at": [-13, 0], "phone": [-9, 1], "name": "Louise", "opts": {"shirt": "pink", "skin": "mid", "hair": "#3b2a20", "bun": True}},
        "rail": {"kind": "Rail", "at": [0, 0], "phone": [0, 0], "name": "Rail", "opts": {"orders": ["1", "2", "3"], "slots": 4}},
        "vic": {"kind": "TreePacker", "at": [13, 0], "phone": [9, -1], "name": "Vic", "opts": {"shirt": "green", "skin": "light", "hair": "#a5632f", "face": "left"}},
        "trees": {"kind": "TreeYard", "at": [0, -13], "phone": [1, -9], "name": "Trees"},
        "phones": {"kind": "PhoneRoom", "at": [0, 0], "phone": [0, 0], "name": "Telephones", "opts": {"calls": 2}},
        "fuse": {"kind": "FuseBox", "at": [0, 13], "phone": [-1, 9], "name": "Breaker", "tag": "over", "opts": {"state": "closed"}},
        "taxi": {"kind": "Van", "at": [13, 0], "phone": [9, -1], "name": "Vans"},
    },
    "links": {
        "lr": ["lou", "rail"],
        "rv": ["rail", "vic"],
        "tr": ["trees", "rail", {"variant": "dashed"}],
        "lp": ["lou", "phones"],
        "pf": ["phones", "fuse"],
        "px": ["phones", "taxi"],
        "tp": ["trees", "phones", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Louise and Vic share one rail, and nothing else",
            "chips": ["`rail.put(...)`, `rail.take()`", "A queue with a limit", "One closed card for four packers"],
            "show": ["lou", "rail", "vic", "trees"],
            "uml": UML_PC,
            "beats": [
                {"say": "It is a Saturday in December, and all families want a tree today. Louise takes the orders, and Vic's team packs.",
                 "mark": ["lou"], "move": [["lr", "req", 2500]]},
                {"say": "She does not run to a packer. She puts each slip on a rail, and the next free packer takes it.",
                 "mark": ["rail"], "move": [["lr", "req", 1500], ["rv", "req", 4200]]},
                {"say": "If the rail is full, she must wait. So the slips never fill the yard.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["1", "2", "3", "4"]}}, "move": [["lr", "slow", 600]], "notes": [["left", "packed 1000 of 1000", "mint"]]},
                {"say": "In the code, the rail is a blocking queue, and the packers are threads. In the evening, each one needs its own card: closed.",
                 "mark": ["vic"], "uml": ["q", "cons", "closed"], "notes": [["right", "one card for four: 3 still wait", "danger"]]},
                {"say": "And how many trees are left?",
                 "mark": ["trees"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "A sign says that the count runs, so the others go away",
            "chips": ["`compareAndSet(false, true)`", "Look and write in one step", "A flag that stays up"],
            "show": ["lou", "rail", "vic", "trees"],
            "beats": [
                {"say": "Vic wants to count the trees, and Louise has the same idea. Two counts at one time give two different numbers.",
                 "mark": ["trees"], "move": [["tr", "req", 2500]]},
                {"say": "So there is a sign. Each one sees no sign, goes to get it, and then both count.",
                 "mark": ["trees"], "set": {"trees": {"sign": True}}, "notes": [["left", "look, then write: up to 8 counts", "danger"]]},
                {"say": "The new rule: look and put up the sign with one move. Who comes too late goes away.",
                 "mark": ["vic"], "notes": [["right", "ran 1, balked 7", "mint"]]},
                {"say": "In the code, that is `compareAndSet`. A `finally` takes the sign down, also when the count fails.",
                 "voice": "In the code, that is compare and set. A finally takes the sign down, also when the count fails.",
                 "mark": ["trees"], "set": {"trees": {"sign": False}}},
                {"say": "The count says: we need more trees. Louise takes the telephone.",
                 "mark": ["lou"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "All lines are busy, and a fast no is better than a wait",
            "chips": ["`permits.tryAcquire()`", "A limit for each service", "A line that you lose"],
            "show": ["lou", "phones", "taxi", "trees"],
            "beats": [
                {"say": "The bike courier has 20 lines. All the families want to book at the same moment, and that is 200 calls.",
                 "voice": "The bike courier has twenty lines. All the families want to book at the same moment, and that is two hundred calls.",
                 "mark": ["phones"], "set": {"phones": {"calls": 4}}, "move": [["lp", "req", 2700], ["lp", "req", 3900]]},
                {"say": "With no limit, all of them call, and the courier stops. So only 20 can call.",
                 "voice": "With no limit, all of them call, and the courier stops. So only twenty can call.",
                 "mark": ["phones"]},
                {"say": "The others hear a busy tone at once. Louise can ask the vans, and nobody waits.",
                 "mark": ["lou"], "move": [["lp", "kill", 600, "back"]], "notes": [["left", "busy tone: 20 served, 180 refused", "plain"], ["right", "wait: 200 served, ten times longer", "plain"]]},
                {"say": "In the code, a line is a permit of a semaphore. Give it back in a `finally`, or you lose one line each time.",
                 "voice": "In the code, a line is a permit of a semaphore. Give it back in a finally, or you lose one line each time.",
                 "mark": ["phones"]},
                {"say": "So she calls the vans. And the vans do not answer.",
                 "mark": ["taxi"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "After three bad calls, the fuse opens, and nobody calls",
            "chips": ["`case Closed -> new Open(...)`", "Closed, open, half-open", "A retry against the open fuse"],
            "show": ["lou", "phones", "taxi", "trees", "fuse"],
            "uml": UML_B,
            "beats": [
                {"say": "Each call rings and rings, and then it fails. She tries again for each family, and all wait for the same no.",
                 "mark": ["taxi"], "move": [["px", "kill", 700], ["px", "kill", 2600], ["px", "kill", 4500]]},
                {"say": "After 3 bad calls, a fuse opens. For 30 seconds, each family gets the no immediately, and the vans get no call.",
                 "voice": "After three bad calls, a fuse opens. For thirty seconds, each family gets the no immediately, and the vans get no call.",
                 "mark": ["fuse"], "set": {"fuse": {"state": "open"}}, "notes": [["left", "calls to the vans: it stays 3", "mint"]]},
                {"say": "Then the fuse is half open, and one call can go through.",
                 "mark": ["fuse"], "set": {"fuse": {"state": "half"}}, "move": [["px", "req", 1500]]},
                {"say": "In the code, this is a circuit breaker. It counts failures in a row, and a good answer closes it again.",
                 "mark": ["fuse"], "uml": ["br", "c.failures"], "set": {"fuse": {"state": "closed"}}, "move": [["px", "back", 3700, "back"]], "notes": [["right", "a good probe: closed, count 0", "mint"]]},
                {"say": "But one call only: who makes it?",
                 "mark": ["lou"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "Eight people see the half-open fuse, and only one may call",
            "chips": ["`compareAndSet(OPEN, HALF_OPEN)`", "One winner for the probe", "Two probes at the same time"],
            "show": ["lou", "phones", "taxi", "trees", "fuse"],
            "set": {"fuse": {"state": "open"}},
            "beats": [
                {"say": "The 30 seconds are over, and eight people stand at the telephones. Each one thinks: I can call now.",
                 "voice": "The thirty seconds are over, and eight people stand at the telephones. Each one thinks: I can call now.",
                 "mark": ["phones"], "set": {"phones": {"calls": 4}}},
                {"say": "If they look first and then move the switch, two or three of them call. For the vans, that is too much.",
                 "mark": ["taxi"], "move": [["px", "kill", 1700], ["px", "kill", 2200]], "notes": [["left", "look, then write: 443 of 500 good", "danger"]]},
                {"say": "It is the rule of the sign at the trees. Look and move with one step, and one person wins.",
                 "mark": ["fuse"], "set": {"fuse": {"state": "half"}}, "move": [["px", "req", 3600]], "notes": [["right", "one step: 500 of 500 good", "mint"]]},
                {"say": "In the code, `compareAndSet` gives true to one thread. The seven others get the no.",
                 "voice": "In the code, compare and set gives true to one thread. The seven others get the no.",
                 "mark": ["phones"]},
                {"say": "The vans are on the road. Now Louise only needs an answer.",
                 "mark": ["lou"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "Louise waits for the answer, but not for the full evening",
            "chips": ["`CompletableFuture`", "Too early: wait, with a limit", "A limit in one program only"],
            "callout": ["next", "Rule", "Look and act in one step."],
            "show": ["lou", "rail", "vic", "trees"],
            "beats": [
                {"say": "If she asks too early, she waits. If the answer came first, it lies on her desk.",
                 "mark": ["lou"]},
                {"say": "One van never answers, so she stops after a fixed time. With no limit, she waits all night.",
                 "mark": ["lou"], "notes": [["left", "no answer in 100 ms", "sand"]]},
                {"say": "In the code, the answer is a future. All these rules are in the memory of one program, so two copies have two signs.",
                 "mark": ["rail"]},
                {"say": "In the evening, the last tree goes into its net. Each packer gets a card, and goes home.",
                 "mark": ["vic"], "set": {"rail": {"orders": [], "closed": True}}, "move": [["rv", "req", 2700]], "notes": [["right", "all packers finished: true", "mint"]]},
                {"say": "In your code, where do you look first, and act later?",
                 "mark": ["trees"]},
            ],
        },
    ],
}
