"""The stage of lesson io-05: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/io-05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your department store with mail tubes, on the first day of the big sale.
  The people      Selma, who has the toy desk, Norris, who has the gift desk, and Pam, the floor manager.
  The stake       the store closes at six, and each person in the queue wants to go home with a gift.
  The search      how can a desk be quick, when only one person may work at it?
  The first fix   the slow jobs go to the back room. They hang on one rail, and one worker takes them one after the other.
  The turn        Pam says: these jobs need no order. Four workers take four jobs.
  The return      six o'clock, the queue is gone. Which jobs in your code need their order?

What each object is in code: a desk is a verticle instance, its clerk is the event loop, the paper on it is a field, the tubes are the event bus,
the back room is the worker pool, the rail is the order of one context, and Pam is the blocked-thread checker.
Each number in the text below is a number of the lesson text.

How code is said: `publish` is "publish", `request` is "request", `executeBlocking` is "execute blocking", `false` is "false".

The toy desk is in the middle. The queue is at the upper left, the gift desk at the upper right, the back room at the lower left, and Pam at the lower right.
"""

# "req" is a job, "back" is an answer, "msg" is a capsule in a tube, "write" is a line on the paper, "ping" is a look, "kill" is a thing that gets lost

SELMA = {"skin": "deep", "hair": "#2a211b", "bun": True, "shirt": "pink"}
NORRIS = {"skin": "light", "hair": "#8a8f99", "shirt": "blue"}
PAM = {"shirt": "violet", "skin": "light", "hair": "#a5632f", "bun": True, "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric department store. A desk with a clerk and a mail tube stands in the middle. A queue of people is at the left. A second "
           "desk is behind it. A back room with workers and a floor manager are in front.",
    "legend": [["a job", "req"], ["an answer", "back"], ["a capsule in a tube", "msg"], ["a look", "ping"], ["it gets lost", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "queue": {"kind": "Crowd", "at": [-13, 0], "phone": [-9, 1], "name": "Queue", "opts": {"people": 5, "face": "right"}},
        "toys": {"kind": "TubeDesk", "at": [0, 0], "phone": [0, 0], "name": "Selma", "opts": dict(SELMA, sign="toys", count=1)},
        "gifts": {"kind": "TubeDesk", "at": [0, 13], "phone": [-1, 9], "name": "Norris", "opts": dict(NORRIS, sign="gifts", count=1, mat={"top": "#fffdf9", "side": "#5d8fc7"})},
        "pam": {"kind": "Person", "at": [14, 0], "phone": [9, 0], "name": "Pam", "opts": PAM},
        "back": {"kind": "WorkerBench", "at": [1, -13], "phone": [2, -9], "name": "Back room"},
        "helpers": {"kind": "Crowd", "at": [0, -13], "phone": [1, -9], "name": "Helpers", "opts": {"people": 4, "face": "right"}},
    },
    "links": {
        "qt": ["queue", "toys"], "tg": ["toys", "gifts", {"variant": "dashed"}], "pt": ["pam", "toys", {"variant": "dashed"}],
        "ht": ["helpers", "toys"], "tb": ["toys", "back"],
    },
    "steps": [
        {   # chapter 1, part 1: one handler at a time
            "part": 0,
            "title": "Four people write on one paper, and sales disappear",
            "chips": ["A plain `int` in a handler", "One call at a time", "Four threads, one field"],
            "show": ["queue", "toys", "pam", "helpers"],
            "beats": [
                {"say": "It is the first day of the big sale, and the store closes at six. The queue is already long.",
                 "mark": ["queue"], "move": [["qt", "req", 3800]]},
                {"say": "Four helpers count the sold toys, all on Selma's paper. Two read the same number, and one sale disappears.",
                 "mark": ["helpers"], "move": [["ht", "write", 500], ["ht", "write", 1000], ["ht", "kill", 4200]],
                 "notes": [["left", "four threads: 362,797 of 1,000,000", "danger"]]},
                {"say": "So Pam takes the pencils away. Now only Selma writes, one line after the other.",
                 "mark": ["toys", "pam"], "notes": [["right", "one handler: 1,000,000 of 1,000,000", "mint"]]},
                {"say": "In the code, Selma is an event loop, and the paper is a plain field. Her context calls one handler at a time, so it needs no lock.",
                 "mark": ["toys"]},
                {"say": "Correct, but one desk is slow.", "mark": ["queue"]},
            ],
        },
        {   # chapter 2, part 2: a verticle instance has a context of its own
            "part": 1,
            "title": "A second desk, with its own clerk and its own paper",
            "chips": ["`setInstances(2)`", "Each instance: its own context", "Two desks share one field"],
            "show": ["queue", "toys", "gifts", "pam"],
            "beats": [
                {"say": "Pam does not put a second person at Selma's desk. She opens a second desk for Norris.",
                 "mark": ["gifts"]},
                {"say": "He has his own drawers and his own paper, so the two can write at the same moment.",
                 "mark": ["toys", "gifts"]},
                {"say": "In the code, a desk is an instance of a verticle. Each one gets its own context and its own fields.",
                 "mark": ["gifts"], "notes": [["left", "2 instances: 2 contexts", "mint"]]},
                {"say": "So you never lock a desk. You add one more.", "mark": ["pam"], "notes": [["right", "12 cores: 24 event loops", "plain"]]},
                {"say": "But a customer wants a toy train with gift paper. How does Selma talk to Norris, when she must not touch his desk?",
                 "mark": ["queue", "toys"], "move": [["qt", "req", 700]]},
            ],
        },
        {   # chapter 3, part 3: the event bus
            "part": 2,
            "title": "A capsule goes to one desk, and a notice goes to all",
            "chips": ["`request` and `publish`", "One consumer, or each one", "You build on the exact order"],
            "show": ["queue", "toys", "gifts", "pam"],
            "beats": [
                {"say": "She writes a note, puts it in a capsule, and the tube takes it away with a small pop.",
                 "mark": ["toys"], "set": {"toys": {"capsule": True}}, "move": [["tg", "msg", 2600]]},
                {"say": "A tube has a name, and Selma knows only the name. If two desks have the same name, one of them gets the note.",
                 "mark": ["gifts"], "set": {"toys": {"capsule": False}, "gifts": {"capsule": True}},
                 "notes": [["left", "4 requests: 2 for each instance", "mint"]]},
                {"say": "A notice is different. The store closes at six: each desk gets that one.",
                 "mark": ["toys", "gifts"], "move": [["tg", "msg", 2000]], "notes": [["right", "publish: each instance got it", "plain"]]},
                {"say": "In the code, the tubes are the event bus, and the name is an address. A request gives you a future of the reply.",
                 "mark": ["gifts"], "move": [["tg", "back", 4200, "back"]]},
                {"say": "And if no reply comes?", "mark": ["toys"]},
            ],
        },
        {   # chapter 4, part 4: a request can fail in three ways
            "part": 3,
            "title": "No such desk, a clear no, or only silence",
            "chips": ["`setSendTimeout(300)`", "Three kinds of failure", "The default wait is 30 s"],
            "callout": ["tip", "Silence is not a no", "The work is possibly done. Send again only if a second time does no harm."],
            "show": ["queue", "toys", "gifts", "pam"],
            "beats": [
                {"say": "Selma sends three capsules. The first one comes back at once: no desk has this name.",
                 "mark": ["toys"], "move": [["tg", "kill", 1900]], "notes": [["left", "no handler: after 3 ms", "plain"]]},
                {"say": "The second one comes back with a no from Norris: the gold paper is finished. That is also quick.",
                 "mark": ["gifts"], "move": [["tg", "msg", 500], ["tg", "back", 2300, "back"]]},
                {"say": "The third one never comes back. Norris has it in his pocket, and he forgot it.",
                 "mark": ["gifts"], "move": [["tg", "msg", 500]]},
                {"say": "In the code, that is the bad one. Without your own limit, the request waits for the default time.",
                 "mark": ["toys"], "notes": [["left", "a limit of 300 ms: failed after 308 ms", "mint"], ["right", "the default: 30,000 ms", "danger"]]},
                {"say": "So Selma looks at the clock. Who looks at Selma?",
                 "mark": ["toys", "pam"]},
            ],
        },
        {   # chapter 5, part 5: the blocked-thread checker
            "part": 4,
            "title": "Pam writes it down, but she does not stop the slow job",
            "chips": ["`has been blocked for`", "A check each second", "Many short blocks: no warning"],
            "callout": ["next", "Rule", "Do not block the event loop. A clean log is no proof."],
            "show": ["queue", "toys", "gifts", "pam"],
            "set": {"toys": {"capsule": False}},
            "beats": [
                {"say": "Pam does. Each second, she walks past the desks and looks.", "mark": ["pam"], "move": [["pt", "ping", 900]]},
                {"say": "Now Selma writes a child's name on a silver spoon, very slowly. The whole queue watches.",
                 "mark": ["toys", "queue"]},
                {"say": "When it takes too long, Pam writes it in her notebook. But she does not stop Selma.",
                 "mark": ["pam"], "move": [["pt", "ping", 400], ["pt", "ping", 2400]], "notes": [["left", "limit 2,000 ms: warning at 2,407 ms", "danger"]]},
                {"say": "And ten short jobs, one after the other? Each one is under the limit, so her page stays empty.",
                 "mark": ["queue"], "notes": [["right", "10 blocks of 300 ms: no warning", "danger"]]},
                {"say": "In the code, Pam is the blocked-thread checker. She finds the long block, not the many small ones.",
                 "mark": ["pam"]},
                ],
        },
        {   # chapter 6, part 6: executeBlocking. The first fix, the turn and the return
            "part": 5,
            "title": "One worker works, the others watch, until Pam says: any order",
            "chips": ["`executeBlocking(job, false)`", "Four workers take four jobs", "The order is important"],
            "show": ["queue", "toys", "pam", "back"],
            "set": {"queue": {"people": 4}, "back": {"slips": 4}},
            "beats": [
                {"say": "So the spoons go to the back room, and Selma is free. But the queue does not get shorter.",
                 "mark": ["back"], "set": {"back": {"slips": 3, "busy": 1}}, "move": [["tb", "req", 900]]},
                {"say": "Pam opens the door. One worker writes, and the others look at four slips on one rail.",
                 "mark": ["pam", "back"], "notes": [["left", "4 jobs, in order: 2,026 ms", "danger"]]},
                {"say": "In the code, jobs of one context run in order. That is the default of execute blocking.",
                 "mark": ["back"]},
                {"say": "Any order, says Pam, and four people take the four slips. In the code, this is one word: false.",
                 "mark": ["back"], "set": {"back": {"slips": 0, "busy": 4}, "queue": {"people": 1}}, "notes": [["right", "4 jobs, not in order: 519 ms", "mint"]]},
                {"say": "At six, the last child goes home with a spoon. Which of your jobs must stay in order?",
                 "mark": ["queue"], "move": [["qt", "back", 500, "back"]]},
            ],
        },
    ],
}
