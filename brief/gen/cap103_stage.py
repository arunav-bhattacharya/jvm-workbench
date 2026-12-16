"""The stage of lesson cap1-03: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap1-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your travel clinic, where people get their tests before a long journey.
  The people      Eunice, who gives out the slips, and Lars, whose ship leaves today.
  The stake       with no answer from the clinic, Lars cannot go on board.
  The search      slips cost nothing, so why does everybody wait?
  The first fix   slips for all, and no limit. Then all people stand in the laboratory at one time.
  The turn        put the limits on the chairs and on the clock, and not on the slips.
  The return      Eunice reads her list by what people wait for, and Lars runs to his ship.

What each object is in code: a slip is a virtual thread, the laboratory is the safety service, a chair is a permit, the clock is the deadline, the
pharmacy is the ledger, its one key is an account lock, and the long list is a thread dump.
Each number in the text below is a number of the lesson text.

How code is said: `Semaphore` is "a semaphore", `Bulkhead` is "a bulkhead", JSON is "J son" and is not said.

The laboratory is in the middle. Lars is at the upper left, Eunice at the upper right, the pharmacy at the lower right, and the clock, the key or the list at the lower left.
"""

# "req" is a patient, "kill" is a patient who leaves or is too late, "ping" is a look, "back" is an answer

LARS = {"shirt": "green", "skin": "light", "hair": "#e0b050", "face": "right"}
EUNICE = {"shirt": "violet", "skin": "deep", "hair": "#2a211b", "bun": True, "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric clinic. A laboratory with twenty chairs is in the middle. A man with a slip waits at the left, a woman gives out slips at "
           "the back, and a pharmacy counter is at the right.",
    "legend": [["a patient", "req"], ["too late", "kill"], ["a look", "ping"], ["an answer", "back"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "lars": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Lars", "opts": LARS},
        "lab": {"kind": "ChairRoom", "at": [0, 0], "phone": [0, 0], "name": "Laboratory", "opts": {"tone": "green", "n": 12}},
        "eunice": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Eunice", "tag": "over", "opts": EUNICE},
        "shop": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "name": "Pharmacy", "opts": {"sign": "pills", "shirt": "blue", "skin": "mid", "hair": "#8a8f99", "face": "left"}},
        "clock": {"kind": "AlarmClock", "at": [0, -13], "phone": [1, -9], "name": "End time", "opts": {}},
        "key": {"kind": "KeyRack", "at": [0, -13], "phone": [1, -9], "name": "One key", "opts": {"keys": ["*"]}},
        "list": {"kind": "NameList", "at": [0, -13], "phone": [1, -9], "name": "Long list", "opts": {"lines": 7}},
    },
    "links": {
        "ll": ["lars", "lab"], "el": ["eunice", "lab", {"variant": "dashed"}], "ls": ["lab", "shop"],
        "cl": ["clock", "lab", {"variant": "dashed"}], "kl": ["key", "lab", {"variant": "dashed"}], "nl": ["list", "lab", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: one virtual thread per request. The first fix fails
            "part": 0,
            "title": "Slips cost nothing, so all people stand in the laboratory",
            "chips": ["`newVirtualThreadPerTask…`", "One request, one thread", "The old limit is gone"],
            "show": ["lars", "lab", "eunice", "shop", "clock"],
            "beats": [
                {"say": "Lars needs a test and his pills, because his ship leaves today. Eunice gives him a slip.",
                 "mark": ["lars", "eunice"], "move": [["ll", "req", 3000]]},
                {"say": "In the old days, she had few slips. Now she has one for each person.",
                 "mark": ["eunice"]},
                {"say": "And all of them walk into the laboratory at one time. On a slow day, nobody can move.",
                 "mark": ["lab"], "set": {"lab": {"n": 20, "standing": 3}}, "move": [["ll", "req", 300], ["ll", "req", 900]], "notes": [["left", "2,000 a second x 2 s = 4,000", "danger"]]},
                {"say": "In the code, a slip is a virtual thread. The old pool was also a limit, and nobody wrote that down.",
                 "mark": ["eunice"]},
                {"say": "So where must the limit be? On what is rare: the chairs, the pharmacy, and the time.",
                 "mark": ["lab", "shop"], "notes": [["right", "20 permits, one pool, 300 ms", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the bulkhead
            "part": 1,
            "title": "Twenty chairs for all, and the laboratory can work",
            "chips": ["`inFlight.tryAcquire(…)`", "One semaphore, shared", "A semaphore for each request"],
            "show": ["lars", "lab", "eunice", "shop", "clock"],
            "set": {"lab": {"n": 12, "standing": 0}},
            "beats": [
                {"say": "The laboratory has twenty chairs. You have a test only when you sit, and when you stand up, the next one sits down.",
                 "mark": ["lab"]},
                {"say": "On a normal day, some chairs stay free.",
                 "mark": ["lab"], "notes": [["left", "20 ms: 12 calls, 1,200 approved", "mint"]]},
                {"say": "On the slow day, all are taken, and not one person more gets in. The nurse breathes.",
                 "mark": ["lab"], "set": {"lab": {"n": 20}}, "move": [["ll", "ping", 900]], "notes": [["right", "2,000 ms: 20 calls, never more", "sand"]]},
                {"say": "In the code, the chairs are one semaphore that all requests share. Such a limit around one slow service is a bulkhead.",
                 "mark": ["lab"]},
                {"say": "If each patient brings his own chair, the limit is gone. And Lars stands, and he looks at the clock.",
                 "mark": ["lars", "clock"]},
            ],
        },
        {   # chapter 3, part 3: one deadline, fallback, interrupt
            "part": 2,
            "title": "One end time on the card, and then you stand up",
            "chips": ["`call.cancel(true);`", "One deadline for all waits", "The call keeps its permit"],
            "callout": ["next", "Rule", "Give each request one deadline. Interrupt the call that you stop waiting for."],
            "show": ["lars", "lab", "eunice", "shop", "clock"],
            "set": {"lab": {"n": 20}},
            "beats": [
                {"say": "Eunice writes one end time on his card. It counts for all that he does here, so two waits never add up.",
                 "mark": ["eunice", "clock"], "move": [["el", "ping", 300]]},
                {"say": "The bell rings, and there is no result. Now a rule decides: a small trip may go, a long one must come again.",
                 "mark": ["clock"], "set": {"clock": {"ringing": True}}, "notes": [["left", "slowest reply: 309 ms", "plain"]]},
                {"say": "But the people who gave up stay on their chairs. They block them for hours, and the next ones stand.",
                 "mark": ["lab"], "set": {"lab": {"red": 12, "standing": 3}}, "notes": [["right", "no interrupt: 680 of 1,200 approved", "danger"]]},
                {"say": "In the code, a time limit ends the wait and not the call. Interrupt the call, and its permit comes back.",
                 "mark": ["lab"], "set": {"lab": {"red": 0, "n": 8, "standing": 0}}, "move": [["ll", "kill", 2800, "back"]], "notes": [["right", "with interrupt: 1,004 approved", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: fail fast
            "part": 3,
            "title": "Two tests at the same time, and one no is enough",
            "chips": ["`done.take().get()`", "The first answer comes first", "get() in a fixed order"],
            "show": ["lars", "lab", "eunice", "shop", "clock"],
            "set": {"lab": {"n": 14}, "clock": {"ringing": False}},
            "beats": [
                {"say": "Lars needs two answers: one from the laboratory, and one from the pharmacy. He asks for the two at the same time.",
                 "mark": ["lab", "shop"], "move": [["ll", "req", 2600], ["ls", "req", 3300]]},
                {"say": "The pharmacy says no at once: these pills are not for him. But he sits in front of the laboratory, and hears nothing.",
                 "mark": ["shop", "lars"], "set": {"shop": {"bad": True, "sign": "no"}}, "notes": [["left", "in order: declined after 568 ms", "danger"]]},
                {"say": "Why not listen to whoever speaks first? Then one no ends it, and he gets up from his chair.",
                 "mark": ["lars"], "move": [["ls", "back", 900, "back"]], "notes": [["right", "fail fast: declined after 12 ms", "mint"]]},
                {"say": "In the code, take the results as they finish, and interrupt the rest at the first no. This is fail fast.",
                 "mark": ["lab"]},
            ],
        },
        {   # chapter 5, part 5: no slow work under a lock
            "part": 4,
            "title": "Write first, and take the key only for one move",
            "chips": ["`journalWrite();`", "Wait first, then lock", "A slow write in the lock"],
            "show": ["lars", "lab", "eunice", "shop", "key"],
            "set": {"lab": {"n": 8}, "shop": {"sign": "pills", "bad": False}},
            "beats": [
                {"say": "Other pills are right for him, and they are behind one door with one key. Each helper takes the key, and then writes in the book.",
                 "mark": ["key", "shop"], "set": {"key": {"keys": [""]}}},
                {"say": "The others stand in a line and look at the pen.",
                 "mark": ["shop"], "notes": [["left", "write in the lock: 421 ms", "danger"]]},
                {"say": "So all of them write first, at the same time. Then each one takes the key, reaches in, and hangs it back.",
                 "mark": ["key"], "set": {"key": {"keys": ["*"]}}, "move": [["kl", "back", 3000]], "notes": [["right", "write first, then the lock: 23 ms", "mint"]]},
                {"say": "In the code, keep each wait out of the account lock. This is true for each kind of lock, and also for virtual threads.",
                 "mark": ["key"]},
            ],
        },
        {   # chapter 6, part 6: the JSON dump, and the return
            "part": 5,
            "title": "Ten thousand names, and three lines tell you enough",
            "chips": ["`Thread.dump_to_file`", "Group by the wait", "Thread.print does not list them"],
            "show": ["lars", "lab", "eunice", "shop", "list"],
            "set": {"lab": {"n": 20}},
            "beats": [
                {"say": "Then nothing moves any more. Eunice has a list of all people with a slip: ten thousand names.",
                 "mark": ["eunice", "list"], "move": [["nl", "ping", 2500]]},
                {"say": "She asks one question for each name: what do you wait for?",
                 "mark": ["list"], "set": {"list": {"lines": 3}}},
                {"say": "Almost all wait for a chair, and twenty wait for the laboratory. So the laboratory is slow.",
                 "mark": ["lab"], "set": {"list": {"lines": 3, "hot": 1}}, "notes": [["left", "9,980 wait for a permit", "plain"], ["right", "20 wait in the safety call", "danger"]]},
                {"say": "In the code, write a thread dump to a file. Group the stacks by the first line of your own code.",
                 "mark": ["list"]},
                {"say": "One telephone call later, Lars runs to his ship. In your code, which limit did nobody write down?",
                 "mark": ["lars"], "set": {"lab": {"n": 5}}, "move": [["ll", "back", 900, "back"]]},
            ],
        },
    ],
}
