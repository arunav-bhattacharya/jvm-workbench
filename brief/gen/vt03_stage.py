"""The stage of lesson vt-03: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/vt03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your park with a lake, and the lake has room for 20 rowing boats.
  The people      Daisy, who works at the lake, and Fred, her helper. You run the park.
  The stake       on the first day of the holidays, all visitors are on the water at the same time, and two boats hit each other.
  The search      the lake needs a limit. So where do you count: at the gate of the park, or at the lake?
  The first fix   the gate lets in only 20 people. The lake is safe, the park is empty, and a long line stands outside.
  The turn        an open gate, and 20 life vests on hooks at the lake. No vest, no boat, and the vest comes back each time.
  The return      the next holiday: the park is full, the lake is calm, and who waits too long gets a fast answer. Where does your code
                  count?

What each object is in code: a visitor is a virtual thread, the gate is an executor, the lake is the database, a life vest is a permit, and
the board with the hooks is a `Semaphore`.
Each number in the text below is a number of the lesson text.

How code is said: `acquire` is "acquire", `release` is "release", `tryAcquire` is "try acquire".

The lake is in the middle. The gate is at the upper left, and the board with the vests is at the upper right.
"""

# "req" is a visitor on the way, "mine" is a vest, "kill" is a visitor with no vest or a vest that nobody took

DAISY = {"shirt": "pink", "skin": "light", "hair": "#d9a441", "bun": True, "face": "left"}
FRED = {"shirt": "green", "skin": "mid", "hair": "#2a211b", "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric park with a lake and rowing boats in the middle. A gate and a group of visitors stand on the left. A board with "
           "life vests and a person who works at the lake stand on the right.",
    "legend": [["a visitor", "req"], ["a life vest", "mine"], ["something that must not occur", "kill"]],
    "view": {"wide": [-350, -206, 700, 420], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 192], "phone": [0, 206]},
    },
    "things": {
        "gate": {"kind": "CountGate", "at": [-13, 0], "phone": [-9, 1], "name": "Gate", "tag": "over", "opts": {"open": True, "count": "all"}},
        "lake": {"kind": "Lake", "at": [0, 0], "phone": [1, -1], "name": "Lake", "opts": {"boats": 2}},
        "daisy": {"kind": "Person", "at": [13, 0], "phone": [9, -1], "name": "Daisy", "opts": DAISY},
        "fred": {"kind": "Person", "at": [13, 0], "phone": [9, -1], "name": "Fred", "opts": FRED},
        "vests": {"kind": "VestRack", "at": [0, 13], "phone": [0, 8], "name": "Vests", "tag": "over", "opts": {"vests": 5}},
        "rest": {"kind": "Stall", "at": [0, 13], "phone": [0, 8], "name": "Ice cream", "tag": "over"},
        "crowd": {"kind": "Crowd", "at": [0, -13], "phone": [1, -9], "name": "Visitors", "opts": {"people": 4, "face": "right"}},
    },
    "links": {
        "gl": ["gate", "lake"],
        "cl": ["crowd", "lake"],
        "vl": ["vests", "lake", {"variant": "dashed"}],
        "rl": ["rest", "lake"],
        "dl": ["daisy", "lake", {"variant": "dashed"}],
        "fl": ["fred", "lake", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: five ways to start a virtual thread
            "part": 0,
            "title": "Five gates lead into the park, and one is for most visitors",
            "chips": ["`Executors.newVirtual...()`", "One new thread for each task", "A thread with no name"],
            "show": ["gate", "lake", "crowd", "daisy", "rest"],
            "beats": [
                {"say": "You run a park with a lake. It has five gates, and tomorrow the holidays start.",
                 "mark": ["gate"]},
                {"say": "At the small gates, a visitor walks in alone. At one of them, he gets a badge with his name.",
                 "mark": ["crowd"], "move": [["gl", "req", 600]],
                 "notes": [["left", "name='checkout-7'", "plain"]]},
                {"say": "At the main gate, each visitor gets a ticket. After his boat trip, Daisy puts a photo on it.",
                 "mark": ["gate", "daisy"], "move": [["gl", "req", 500], ["dl", "req", 3600, "back"]],
                 "notes": [["right", "future result: saved", "mint"]]},
                {"say": "In the code, a visitor is a virtual thread. The main gate is an executor, and the ticket is a `Future`.",
                 "voice": "In the code, a visitor is a virtual thread. The main gate is an executor, and the ticket is a future.",
                 "mark": ["gate"]},
                {"say": "So you open the main gate, and you wait for the sun.", "mark": ["lake"]},
            ],
        },
        {   # chapter 2, part 2: a fan-out with no limit
            "part": 1,
            "title": "The gate is open, and all visitors are on the water",
            "chips": ["`perTask.submit(...)`", "All tasks start at once", "4,676 saves at one time"],
            "show": ["gate", "lake", "crowd", "daisy", "rest"],
            "beats": [
                {"say": "The sun comes. Thousands of people walk in, and each one wants to row.",
                 "mark": ["crowd"], "set": {"crowd": {"people": 8}}, "move": [["cl", "req", 1500], ["cl", "req", 2100], ["cl", "req", 2700]]},
                {"say": "The gate does its work: one visitor, one ticket, and no line. But the lake has room for 20 boats.",
                 "voice": "The gate does its work: one visitor, one ticket, and no line. But the lake has room for twenty boats.",
                 "mark": ["gate"], "set": {"lake": {"boats": 8}}},
                {"say": "Two boats hit each other, and a child falls into the cold water. Daisy pulls him out.",
                 "mark": ["lake"], "set": {"lake": {"boats": 8, "crash": True}}, "move": [["dl", "kill", 500]],
                 "notes": [["low", "inside at one time: 4,676, and room for 20", "danger"]]},
                {"say": "In the code, the lake is the database. The executor starts a thread for each task, and it has no limit.",
                 "mark": ["lake"]},
                {"say": "That evening, you decide: from now on, you count.", "mark": ["gate"]},
            ],
        },
        {   # chapter 3, part 3: the pool. The first fix that fails
            "part": 2,
            "title": "The gate counts to 20, and the park is empty",
            "chips": ["`newFixedThreadPool(20, ...)`", "It limits the full task", "The other calls wait too"],
            "show": ["gate", "lake", "crowd", "daisy", "rest"],
            "set": {"gate": {"open": False, "count": "20"}, "lake": {"boats": 1}, "crowd": {"people": 8}},
            "beats": [
                {"say": "The gate now lets in 20 people. When one goes home, the next one comes in.",
                 "voice": "The gate now lets in twenty people. When one goes home, the next one comes in.",
                 "mark": ["gate"], "move": [["gl", "req", 600]]},
                {"say": "The lake is safe. But most of the 20 eat ice cream, and the boats lie at the pier.",
                 "voice": "The lake is safe. But most of the twenty eat ice cream, and the boats lie at the pier.",
                 "mark": ["rest", "lake"]},
                {"say": "And outside, a thousand people stand in the sun. They do not even want a boat now.",
                 "mark": ["crowd"],
                 "notes": [["low", "pool of 20 virtual threads: 4,038 ms", "danger"]]},
                {"say": "In the code, this is a pool of virtual threads. It limits each line of the task, and only the save needs a limit.",
                 "mark": ["gate"]},
                {"say": "So you counted in the wrong place. Where is the correct one?", "mark": ["lake"]},
            ],
        },
        {   # chapter 4, part 4: one shared Semaphore. The turn
            "part": 3,
            "title": "No vest, no boat: the limit hangs at the lake",
            "chips": ["`connections.acquire()`", "A permit only for the save", "A permit that does not return"],
            "callout": ["next", "Rule", "One semaphore for each resource, and a permit only for the call that needs it."],
            "show": ["gate", "lake", "vests", "crowd", "daisy"],
            "set": {"crowd": {"people": 8}},
            "beats": [
                {"say": "It is at the lake. Daisy hangs 20 life vests on a board, and the gate is open again for all.",
                 "voice": "It is at the lake. Daisy hangs twenty life vests on a board, and the gate is open again for all.",
                 "mark": ["vests"], "set": {"vests": {"vests": 8}}},
                {"say": "Who wants to row takes a vest first. After the trip, the vest goes back on its hook, also after a bad trip.",
                 "mark": ["vests", "lake"], "set": {"vests": {"vests": 5}, "lake": {"boats": 3}}, "move": [["vl", "mine", 1200], ["vl", "mine", 3600, "back"]]},
                {"say": "No vest there? Then he waits in the grass, and he is in nobody's way.",
                 "mark": ["crowd"]},
                {"say": "In the code, the board is one shared `Semaphore`. Acquire takes a vest, and release hangs it back.",
                 "voice": "In the code, the board is one shared semaphore. Acquire takes a vest, and release hangs it back.",
                 "mark": ["vests"],
                 "notes": [["left", "pool of 20: 4,038 ms", "danger"], ["right", "Semaphore(20): 731 ms", "mint"]]},
                {"say": "The lake is calm for a week. Then Fred comes to help.", "mark": ["daisy"]},
            ],
        },
        {   # chapter 5, part 5: two mistakes
            "part": 4,
            "title": "Fred is polite, and now 25 vests hang on the board",
            "chips": ["`limit.release()`, no acquire", "The count is too high", "No exception tells you"],
            "show": ["gate", "lake", "vests", "crowd", "fred"],
            "set": {"crowd": {"people": 8}},
            "beats": [
                {"say": "On Monday, Fred lets people bring a vest from home. Each one has a vest, so each one rows.",
                 "mark": ["crowd"], "set": {"lake": {"boats": 8}}, "move": [["cl", "req", 1600], ["cl", "req", 2300]],
                 "notes": [["left", "new Semaphore(20) each time: 1,000 inside", "danger"]]},
                {"say": "On Tuesday, some people get tired of the line, and they go home. For each one, Fred hangs up a vest.",
                 "mark": ["fred"], "set": {"lake": {"boats": 3}, "vests": {"vests": 8, "extra": 3}}, "move": [["fl", "kill", 3600]],
                 "notes": [["right", "5 interrupts: 25 permits, not 20", "danger"]]},
                {"say": "But they never had one. So the board has more vests each day, and the lake has more boats.",
                 "mark": ["vests"]},
                {"say": "In the code, a semaphore is only a count. So acquire first, and then open the try block.",
                 "mark": ["vests"]},
                {"say": "Fred learns it. And if the line still grows?", "mark": ["crowd"]},
            ],
        },
        {   # chapter 6, part 6: throughput and tryAcquire, and the return
            "part": 5,
            "title": "Some visitors get a no, and they get it at once",
            "chips": ["`tryAcquire(200, MILLISECONDS)`", "Permits / time = the most calls", "A line that only grows"],
            "show": ["gate", "lake", "vests", "crowd", "daisy"],
            "set": {"crowd": {"people": 8}},
            "beats": [
                {"say": "Daisy can calculate it: the vests, divided by the time of one trip. More trips are not possible.",
                 "mark": ["daisy"],
                 "notes": [["left", "20 / 0.05 s = 400 calls in one second", "sand"]]},
                {"say": "So on the next holiday, who cannot get a vest soon hears it at once: not today.",
                 "mark": ["daisy", "crowd"],
                 "notes": [["right", "served 81, shed 919, in 348 ms", "mint"]]},
                {"say": "In the code, that is try acquire, with a limit for the wait. A fast no is better than an endless line.",
                 "mark": ["vests"]},
                {"say": "The park is full, and the lake is calm. The child from the first day rows past you, and he waves.",
                 "mark": ["lake"], "set": {"lake": {"boats": 3}}, "move": [["vl", "mine", 400]]},
                {"say": "Where does your code count: at the gate, or at the lake?", "mark": ["gate"]},
            ],
        },
    ],
}
