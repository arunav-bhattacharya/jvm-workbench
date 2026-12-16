"""The stage of lesson cap2-03, one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap2-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your model train shop, in the week before the holidays, with three factories.
  The people      Zara, who has the telephone, and Quinn, who wants a train for his son.
  The stake       all the town wants a train now, and Quinn can wait only a short time.
  The search      how many calls can a factory take, which call may you repeat, and who can come in?
  The first fix   let everybody in. Then each person waits too long, the trains come too late, and almost nobody gets one.
  The turn        a small shop with a door. Who comes in gets an answer, and who stays out knows it at once.
  The return      the last customers get their answer, the shop closes in order, and the train runs under Quinn's tree. Where does your code have a limit?

What each object is in code: a factory is a courier, the tokens are the permits of a semaphore, Zara is the service, the second call is a
hedge, the door is the admission limit, and the crowd is the load.
Each number in the text below is a number of the lesson text.

How code is said: `tryAcquire` is "try acquire", `select` is "select", `cancelAndJoin` is "cancel and join", p99 is "p ninety-nine".

Zara is in the middle, the customers are at the upper left, and the factory is at the lower right. The tokens or the clock are at the upper right, and the door or a second factory is at the lower left.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric model train shop. A woman with a telephone sits between a crowd of customers and a factory. A board with round tokens hangs behind her.",
    "legend": [["a call", "req"], ["an answer", "back"], ["too late or refused", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "men": {"kind": "Crowd", "at": [-13, 0], "phone": [-9, 1], "name": "Quinn's line", "tag": "over", "opts": {"people": 5}},
        "zara": {"kind": "CallDesk", "at": [0, 0], "phone": [0, 0], "name": "Zara", "opts": {"talk": True, "shirt": "green", "skin": "mid", "hair": "#3b2a20", "bun": True}},
        "fac": {"kind": "Factory", "at": [13, 0], "phone": [9, -1], "name": "First factory"},
        "tok": {"kind": "TokenBoard", "at": [0, 13], "phone": [-1, 9], "name": "Tokens", "tag": "over", "opts": {"tokens": 10}},
        "fjord": {"kind": "Factory", "at": [0, -13], "phone": [1, -9], "name": "Third factory"},
        "clock": {"kind": "Stopwatch", "at": [0, 13], "phone": [-1, 9], "name": "Clock", "tag": "over", "opts": {"value": 0.2}},
        "door": {"kind": "CountGate", "at": [0, -13], "phone": [1, -9], "name": "Door", "tag": "over", "opts": {"count": "all", "open": True}},
        "clerks": {"kind": "ClerkRow", "at": [0, 0], "phone": [0, 0], "name": "One clerk for each", "opts": {"n": 6}},
    },
    "links": {
        "mz": ["men", "zara"],
        "zf": ["zara", "fac"],
        "zt": ["zara", "tok"],
        "z3": ["zara", "fjord"],
        "cz": ["clock", "zara", {"variant": "dashed"}],
        "dz": ["door", "zara", {"variant": "dashed"}],
        "mc": ["men", "clerks"],
        "cf": ["clerks", "fac"],
        "ct": ["clerks", "tok"],
        "dc": ["door", "clerks", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Each factory has ten lines, so Zara has ten tokens",
            "chips": ["`permits.withPermit { ... }`", "One limit for each courier", "A slow courier takes it all"],
            "show": ["men", "zara", "fac", "tok"],
            "beats": [
                {"say": "All the town wants a model train for the holidays. Quinn wants one for his son, and Zara calls the factory.",
                 "mark": ["men"], "move": [["mz", "req", 3500], ["zf", "req", 5500]]},
                {"say": "The first factory has ten lines. If all the customers call together, it stops answering.",
                 "mark": ["fac"], "move": [["zf", "kill", 2300]]},
                {"say": "So ten tokens hang on the wall. For a call, you take one, and after the call, you hang it up again.",
                 "mark": ["tok"], "set": {"tok": {"tokens": 6}}, "move": [["zt", "req", 1700]]},
                {"say": "In the code, the tokens are a semaphore, and each factory is a courier with its own. The wait holds no thread.",
                 "mark": ["tok"], "notes": [["left", "limit 4: 4 calls in flight at most", "mint"], ["right", "40 calls: 500 ms, not 50", "sand"]]},
                {"say": "Sometimes the line is bad, and Zara calls again.",
                 "mark": ["zara"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "Asking two times is safe, and ordering two times is not",
            "chips": ["`if (!idempotent) return once`", "A repeat that changes nothing", "A booking that you repeat"],
            "callout": ["next", "Rule", "Retry only what is safe to repeat."],
            "show": ["men", "zara", "fac", "tok", "fjord"],
            "beats": [
                {"say": "The first factory only tells a price. Zara can ask it two times, and nothing changes.",
                 "mark": ["fac"], "move": [["zf", "req", 1500], ["zf", "req", 3300]]},
                {"say": "The third factory is different. Each call puts a train on a truck, and two calls bring two trains.",
                 "mark": ["fjord"], "move": [["z3", "req", 1600], ["z3", "kill", 3600]]},
                {"say": "So she repeats only the safe question. In the code, the safe call is idempotent, and the courier itself says that.",
                 "mark": ["zara"]},
                {"say": "And not all the shops call again in the same second. Each one waits a different time, and that is jitter.",
                 "mark": ["zara"], "notes": [["left", "no jitter: 1,000 in one ms", "danger"], ["right", "jitter 0.5: 18 at most", "mint"]]},
                {"say": "But some calls do not fail. They are only slow.",
                 "mark": ["fac"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "The factory is slow today, so Zara calls a second time",
            "chips": ["`select { ... }`", "Two calls, the first answer wins", "A second call for each request"],
            "show": ["men", "zara", "fac", "clock"],
            "beats": [
                {"say": "Most calls need 40 ms. But in one call of twenty, the man walks to the far store, and Quinn waits and waits.",
                 "voice": "Most calls need forty ms. But in one call of twenty, the man walks to the far store, and Quinn waits and waits.",
                 "mark": ["fac"], "set": {"clock": {"value": 0.9}}, "notes": [["left", "no hedge: p99 600 ms", "danger"]]},
                {"say": "Zara looks at the clock. After 80 ms, she calls the same factory on another line.",
                 "voice": "Zara looks at the clock. After eighty ms, she calls the same factory on another line.",
                 "mark": ["clock"], "set": {"clock": {"value": 0.35}}, "move": [["zf", "req", 2600]]},
                {"say": "Another man answers at once. She takes the first answer, and she ends the other call.",
                 "mark": ["zara"], "move": [["zf", "back", 500, "back"], ["zf", "kill", 2900]], "notes": [["right", "hedge at 80 ms: p99 120 ms", "mint"]]},
                {"say": "In the code, the second call is a hedge. It costs 10 more calls for 200, so use it only when a repeat is safe.",
                 "voice": "In the code, the second call is a hedge. It costs ten more calls for two hundred, so use it only when a repeat is safe.",
                 "mark": ["fac"]},
                {"say": "Then the street is full of people.",
                 "mark": ["men"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "The shop is full, and a sign at the door says it at once",
            "chips": ["`admission.tryAcquire()`", "An early no", "A wait with no result"],
            "show": ["men", "zara", "fac", "door"],
            "beats": [
                {"say": "On Saturday, 500 people want a train at the same time. You let all of them in.",
                 "voice": "On Saturday, five hundred people want a train at the same time. You let all of them in.",
                 "mark": ["men"], "set": {"men": {"people": 6}}, "move": [["mz", "req", 2900]]},
                {"say": "In the time that they can wait, the factory answers only 50. The 450 others stand there for nothing.",
                 "voice": "In the time that they can wait, the factory answers only fifty. The four hundred fifty others stand there for nothing.",
                 "mark": ["men"], "move": [["mz", "kill", 3600, "back"]], "notes": [["left", "all in: 50 answers, 450 late", "danger"]]},
                {"say": "So you hang a number over the door: 50. Who does not fit goes to a different shop immediately.",
                 "voice": "So you hang a number over the door: fifty. Who does not fit goes to a different shop immediately.",
                 "mark": ["door"], "set": {"door": {"count": "50", "open": False}, "men": {"people": 4}}, "notes": [["right", "door 50: 50 answers, 450 busy", "mint"]]},
                {"say": "In the code, the door is a second semaphore. With `tryAcquire`, it never waits, and the customer hears busy.",
                 "voice": "In the code, the door is a second semaphore. With try acquire, it never waits, and the customer hears busy.",
                 "mark": ["door"]},
                {"say": "Is a wide door not more friendly?",
                 "mark": ["zara"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "With an open door, only 20 a second get a train",
            "chips": ["`LoadDemo`: 400 a second", "Little's law gives the time", "A queue that makes all late"],
            "show": ["men", "zara", "fac", "door"],
            "set": {"men": {"people": 6}},
            "beats": [
                {"say": "You test it: 400 people come each second, and the factory can do 200.",
                 "voice": "You test it: four hundred people come each second, and the factory can do two hundred.",
                 "mark": ["men"], "move": [["mz", "req", 600], ["mz", "req", 1400], ["mz", "req", 2200]]},
                {"say": "With an open door, Zara serves the oldest customer first. He waited so long that he leaves before the answer comes.",
                 "mark": ["zara"], "move": [["zf", "back", 2800, "back"], ["mz", "kill", 4200, "back"]], "notes": [["left", "no door: 20 a second, 1900 late", "danger"]]},
                {"say": "So the factory works, and each train is too late. It is the same for the next one, and the next one.",
                 "mark": ["fac"]},
                {"say": "With a door of 20, the line is short. In the code, that is ten calls at once, and a short queue.",
                 "voice": "With a door of twenty, the line is short. In the code, that is ten calls at once, and a short queue.",
                 "mark": ["door"], "set": {"door": {"count": "20", "open": False}, "men": {"people": 3}}, "notes": [["right", "door 20: 200 a second, 0 late", "mint"]]},
                {"say": "The holidays are near, and the shop closes.",
                 "mark": ["door"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "The door closes first, and the open calls get their time",
            "chips": ["`job.cancelAndJoin()`", "Door, wait, cancel, wait", "Work after the last light"],
            "show": ["men", "zara", "fac", "door", "clock"],
            "set": {"men": {"people": 3}, "door": {"count": "20", "open": True}},
            "beats": [
                {"say": "Three people are still in the shop. If you turn the light off now, nobody gets an answer.",
                 "mark": ["men"], "notes": [["left", "cancel(): 0 of 3 answered", "danger"]]},
                {"say": "So you lock the door. Then the open calls can end, and two answers come.",
                 "mark": ["door"], "set": {"door": {"count": "0", "open": False}}, "move": [["zf", "back", 2700, "back"], ["mz", "back", 4100, "back"]], "notes": [["right", "500 ms of grace: 2 of 3", "mint"]]},
                {"say": "One call hangs, and you cannot wait all night. You end it, and you wait until Zara has put the telephone down.",
                 "mark": ["zara"], "move": [["zf", "kill", 1500]]},
                {"say": "In the code, that is a graceful shutdown. Use `cancelAndJoin`, because a cancel alone comes back before the work ends.",
                 "voice": "In the code, that is a graceful shutdown. Use cancel and join, because a cancel alone comes back before the work ends.",
                 "mark": ["clock"]},
                {"say": "A friend looks at all this, and he has an idea.",
                 "mark": ["men"]},
            ],
        },
        {   # chapter 7, part 7
            "part": 6,
            "title": "One clerk for each customer is simpler, and the limits stay",
            "chips": ["`Semaphore` in each model", "Where does the work wait?", "A pool that was also a limit"],
            "show": ["men", "clerks", "fac", "tok", "door"],
            "set": {"door": {"count": "20", "open": False}},
            "beats": [
                {"say": "He says: take one clerk for each customer, and let him wait on the telephone. That is simpler.",
                 "mark": ["clerks"]},
                {"say": "In the code, each clerk is a virtual thread. He costs almost nothing, so you can have thousands.",
                 "mark": ["clerks"], "set": {"clerks": {"n": 8}}, "move": [["mc", "req", 700]]},
                {"say": "But the factory still has ten lines. So the tokens stay on the wall, and the number stays over the door.",
                 "mark": ["tok"], "set": {"tok": {"tokens": 0}}, "move": [["cf", "req", 900]], "notes": [["left", "no limit: 40 calls in flight", "danger"], ["right", "a semaphore: 4 at most", "mint"]]},
                {"say": "On the holiday, a small train drives under Quinn's tree. His son does not go to bed.",
                 "mark": ["men"], "move": [["mc", "back", 600, "back"]]},
                {"say": "In your code, where is the limit for each service that you call?",
                 "mark": ["door"]},
            ],
        },
    ],
}
