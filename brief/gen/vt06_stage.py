"""The stage of lesson vt-06: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/vt06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       a pottery studio on a busy Sunday, with one kiln that has 10 places.
  The people      Edith, who has the studio; Ted, her son; Joan, a guest who makes a cup for her friend.
  The stake       Joan must take the cup home this evening, and a cup that waits too long at the kiln breaks.
  The search      the teachers were slow, and they kept the line at the kiln short. Nobody knew that.
  The first fix   a card for each guest and no teachers: all guests come to the kiln at once, and most cups break.
  The turn        10 tokens next to the kiln, one for each place, and only for the kiln.
  The return      in the evening, the kiln opens, and Joan's cup is ready. Which pool in your code protects something, and who wrote it down?

What each object is in code: a guest is a request, a teacher is a platform thread of the old pool, a card is a virtual thread, the kiln is
the connection pool, the tokens are a semaphore, the shelf is the line at the semaphore, and the number at the door is a gauge.
Each number in the text below is a number of the lesson text.

How code is said: `tryAcquire` is "try acquire", `ThreadLocal` is "thread local", JDK is "J D K".

The kiln is in the middle, and the line for it is at the upper right. Joan and her cup are in front.
"""

# "req" is a guest or a cup on its way to the kiln, "kill" is a cup that breaks, "ping" is a token, "write" is a cup that is ready

EDITH = {"shirt": "purple", "skin": "light", "hair": "#c9c9cf", "bun": True, "glasses": True, "face": "right"}
TED = {"shirt": "green", "skin": "light", "hair": "#a5632f", "bun": False, "glasses": False, "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric pottery studio. A brick kiln with a fire stands in the middle. Guests stand at the upper left. "
           "A woman sits in front with a clay cup on her table, and the owner of the studio stands at the left.",
    "legend": [["a cup goes to the kiln", "req"], ["a cup breaks", "kill"], ["a token", "ping"], ["a cup is ready", "write"]],
    "view": {"wide": [-350, -212, 700, 436], "phone": [-170, -230, 340, 452]},
    "slots": {
        "left": {"wide": [-196, -192], "phone": [0, -212]},
        "right": {"wide": [196, -192], "phone": [0, -181]},
        "low": {"wide": [0, 200], "phone": [0, 206]},
    },
    "things": {
        "guests": {"kind": "Crowd", "at": [-13, 0], "phone": [-8, 0], "name": "Guests", "opts": {"people": 8}},
        "door": {"kind": "CountGate", "at": [-13, 0], "phone": [-9, 1], "name": "Guests inside", "tag": "over", "opts": {"open": True, "count": "48"}},
        "kiln": {"kind": "Kiln", "at": [0, 0], "phone": [0, 0], "name": "Kiln", "opts": {"cups": 10}},
        "teachers": {"kind": "HelperRow", "at": [0, 13], "phone": [-1, 9], "name": "Teachers", "opts": {"place": "bench", "people": ["idle", "idle", "idle"]}},
        "tokens": {"kind": "TokenBoard", "at": [0, 13], "phone": [-1, 9], "name": "Tokens", "tag": "over", "opts": {"tokens": 10}},
        "shelf": {"kind": "CupShelf", "at": [0, 13], "phone": [-1, 9], "name": "Cups that wait", "tag": "over", "opts": {"cups": 4}},
        "list": {"kind": "WallBoard", "at": [0, 13], "phone": [-2, 10], "name": "Ted's list", "tag": "over", "opts": {"rows": ["floor", "cards", "tokens"]}},
        "joan": {"kind": "CupTable", "at": [13, 0], "phone": [10, -2], "name": "Joan", "opts": {"shirt": "orange", "skin": "mid", "hair": "#3b2a20", "bun": True}},
        "edith": {"kind": "Person", "at": [0, -13], "phone": [1, -9], "name": "Edith", "opts": EDITH},
    },
    "links": {
        "gk": ["guests", "kiln"], "dk": ["door", "kiln"],
        "jk": ["joan", "kiln"],
        "tk": ["teachers", "kiln"], "ok": ["tokens", "kiln"], "sk": ["shelf", "kiln"],
        "lk": ["list", "kiln", {"variant": "dashed"}],
        "ek": ["edith", "kiln", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the plain swap. The first fix fails
            "part": 0,
            "title": "The teachers go, and the cups break at the kiln",
            "chips": ["`newFixedThreadPool(10)`", "A pool is also a limit", "The limit goes with the pool"],
            "show": ["guests", "kiln", "teachers", "joan", "edith"],
            "set": {"kiln": {"cups": 4}},
            "beats": [
                {"say": "It is Sunday in Edith's pottery studio. Joan makes a cup for a friend, for this evening.",
                 "mark": ["joan"]},
                {"say": "10 teachers work here, and each one stays with one guest to the end. That is slow, so now each guest gets a card with the steps.",
                 "voice": "Ten teachers work here, and each one stays with one guest to the end. That is slow, so now each guest gets a card with the steps.",
                 "mark": ["teachers", "edith"], "move": [["tk", "req", 900]],
                 "notes": [["left", "pool of 10: 3,414 ms, failed 0", "plain"]]},
                {"say": "300 guests run to the kiln at once, and it has 10 places. A cup that waits too long breaks, also Joan's cup.",
                 "voice": "Three hundred guests run to the kiln at once, and it has ten places. A cup that waits too long breaks, also Joan's cup.",
                 "mark": ["kiln", "joan"], "set": {"kiln": {"cups": 10}, "joan": {"cup": "broken"}},
                 "move": [["gk", "req", 400], ["gk", "req", 1400], ["jk", "kill", 7000, "back"]],
                 "notes": [["right", "virtual threads: failed 250 of 300", "danger"]]},
                {"say": "In the code, a guest is a request, and the kiln is the connection pool. Who kept the line short before?", "mark": ["kiln"]},
            ],
        },
        {   # chapter 2, part 2: the semaphore. The turn
            "part": 1,
            "title": "10 tokens hang at the kiln, one for each place",
            "chips": ["`new Semaphore(db.poolSize())`", "A limit for one call only", "A token that is not for the kiln"],
            "callout": ["next", "Rule", "Write the limit at the resource, and not in the size of a thread pool."],
            "show": ["guests", "kiln", "tokens", "joan", "edith"],
            "beats": [
                {"say": "The teachers did, and nobody wrote it down. So Edith hangs 10 tokens next to the kiln, one for each place.",
                 "voice": "The teachers did, and nobody wrote it down. So Edith hangs ten tokens next to the kiln, one for each place.",
                 "mark": ["edith", "tokens"]},
                {"say": "Joan makes a new cup. She takes a token, uses the kiln, and gives the token back.",
                 "mark": ["joan", "kiln"], "set": {"tokens": {"tokens": 9}}, "move": [["ok", "ping", 1900], ["jk", "req", 3400]]},
                {"say": "Then she paints it, and the paint dries. She needs no token for this, so all guests can paint at once.",
                 "mark": ["joan"], "set": {"joan": {"cup": "paint"}, "tokens": {"tokens": 10}},
                 "notes": [["left", "with Semaphore(10): 312 ms, failed 0", "mint"]]},
                {"say": "In the code, the tokens are one semaphore, around the database call only. The slow rate call has no limit.",
                 "mark": ["tokens"],
                 "notes": [["right", "rate calls at the same time: 160", "mint"]]},
                {"say": "It works. But is a larger kiln not better?", "mark": ["kiln"]},
            ],
        },
        {   # chapter 3, part 3: the small pool and the deadline
            "part": 2,
            "title": "The kiln stays small, and no cup waits for ever",
            "chips": ["`tryAcquire(200, MILLISECONDS)`", "A limit for the wait", "A line that only grows"],
            "show": ["guests", "kiln", "shelf", "joan", "edith"],
            "set": {"joan": {"cup": "paint"}},
            "beats": [
                {"say": "Edith's son Ted wants a kiln with 300 places. But the street shares one gas line, so a large kiln takes heat from the others.",
                 "voice": "Edith's son Ted wants a kiln with three hundred places. But the street shares one gas line, so a large kiln takes heat from the others.",
                 "mark": ["kiln"]},
                {"say": "So the kiln stays small, and the cups wait on a shelf. The shelf is cheap, and that is the danger: it has no end.",
                 "mark": ["shelf"], "set": {"shelf": {"cups": 12}}, "move": [["sk", "req", 1500]],
                 "notes": [["left", "acquire(): the slowest one, 1,730 ms", "danger"]]},
                {"say": "Edith sets a limit for the wait. After it, a guest hears the truth: busy, please come back later.",
                 "mark": ["edith", "guests"], "set": {"shelf": {"cups": 5}},
                 "notes": [["right", "with a limit: 333 ms, and 260 are busy", "sand"]]},
                {"say": "In the code, that is try acquire with a deadline.", "mark": ["shelf"]},
                {"say": "And Ted wants the same for his own studio.", "mark": ["edith"]},
            ],
        },
        {   # chapter 4, part 4: the five changes
            "part": 3,
            "title": "Ted gets a list, and the order is important",
            "chips": ["`newVirtualThreadPerTask...`", "Five changes, one after the other", "Change 3 is easy to forget"],
            "show": ["guests", "kiln", "list", "joan", "edith"],
            "set": {"joan": {"cup": "paint"}, "edith": dict(TED, name="Ted")},
            "beats": [
                {"say": "Ted wants to change it all in one day. Edith gives him a list, with the floor first.",
                 "mark": ["edith", "list"]},
                {"say": "On the old floor, a guest who stops blocks the others. Then come the cards, then the tokens.",
                 "mark": ["list"],
                 "notes": [["left", "JDK 21: 327 to 338 ms, JDK 25: 57 to 60 ms", "mint"]]},
                {"say": "Next, all guests share one set of tools. The heavy clay mill keeps its own workers.",
                 "mark": ["list"], "set": {"list": {"rows": ["tools", "mill"]}}},
                {"say": "In the code: a new JDK, virtual threads, semaphores, no thread local cache, and a pool for calculations.",
                 "voice": "In the code: a new J D K, virtual threads, semaphores, no thread local cache, and a pool for calculations.",
                 "mark": ["list"], "set": {"list": {"rows": ["floor", "cards", "!tokens"]}},
                 "notes": [["right", "a burst of 40: failed 0", "sand"]]},
                {"say": "A quiet day needs no tokens, so people forget them. What can Ted count on a busy day?", "mark": ["guests"]},
            ],
        },
        {   # chapter 5, part 5: Little's law
            "part": 4,
            "title": "Ted counts the guests in the room, and not the cards",
            "chips": ["`dbPermits.getQueueLength()`", "Requests in flight", "A thread count says nothing"],
            "show": ["door", "kiln", "shelf", "joan", "edith"],
            "set": {"joan": {"cup": "paint"}, "shelf": {"cups": 0}, "kiln": {"cups": 8}, "edith": dict(TED, name="Ted")},
            "beats": [
                {"say": "He counts cards first. But cards cost nothing, so their number tells him little.",
                 "mark": ["edith"]},
                {"say": "So he counts the guests in the room. Edith knows the result before he starts.",
                 "mark": ["door"], "move": [["dk", "req", 800]],
                 "notes": [["left", "400 × 0.12 s = 48 in flight", "violet"]]},
                {"say": "She takes the guests who come in one hour, times the hours that one guest stays. The two numbers agree.",
                 "mark": ["door"],
                 "notes": [["right", "the gauge: 48", "mint"]]},
                {"say": "In the code, this is Little's law. Requests in flight are throughput times the time of one request.",
                 "mark": ["door", "kiln"]},
                {"say": "If he counts twice as many, each guest stays twice as long. So where do they all wait?",
                 "mark": ["door"]},
            ],
        },
        {   # chapter 6, part 6: the full resource, and the return
            "part": 5,
            "title": "The shelf grows, the kiln is full, and Joan's cup is ready",
            "chips": ["10 / 0.02 s = 500 each second", "A longer line, the same output", "The real limit is lower"],
            "show": ["guests", "kiln", "shelf", "joan", "edith"],
            "set": {"joan": {"cup": "paint"}},
            "beats": [
                {"say": "On the shelf. It gets more and more cups, but the kiln gives out the same number each hour.",
                 "mark": ["shelf", "kiln"], "set": {"shelf": {"cups": 12}}, "move": [["sk", "req", 2500]],
                 "notes": [["left", "waiting for a permit: 106, then 420", "danger"]]},
                {"say": "That is the sign of a full resource. The line grows, and the output stays flat.",
                 "mark": ["kiln"],
                 "notes": [["right", "output: 375 in one second", "sand"]]},
                {"say": "In the code, the limit is the permits, divided by the time of one call. Then measure it: the real one is lower.",
                 "mark": ["kiln"]},
                {"say": "In the evening, the kiln opens. Joan's cup is ready, and she takes it to her friend.",
                 "mark": ["joan"], "set": {"joan": {"cup": "done"}, "shelf": {"cups": 2}}, "move": [["jk", "write", 900, "back"]]},
                {"say": "Find a pool in your code. What does it protect, and who wrote that down?", "mark": ["edith"]},
            ],
        },
    ],
}
