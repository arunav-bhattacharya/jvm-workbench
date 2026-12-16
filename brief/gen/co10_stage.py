"""The stage of lesson co-10: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co10.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       a small theatre, behind the curtain, on the day of the first night.
  The people      Maya and Josh, who bring the things for the play to the stage. You direct the play.
  The stake       the first night is today, and last night the king had no crown: it was not on the list.
  The search      each helper wrote in the list. So why are some of the lines gone?
  The first fix   one pen: only the person with the pen works on the list. But a helper puts down the pen to ask a question, and the
                  next helper reads the same old line.
  The turn        ask first, and then keep the pen from the first look to the last word. And test the play on a clock that you turn.
  The return      the curtain opens, and the king has his crown. Which line in your code reads, waits and then writes?

What each object is in code: the list is the shared state, the one pen is first a view with `limitedParallelism(1)` and then a
`Mutex`, the rehearsal is a test with `runTest`, the stage clock is the virtual clock, the workshop is `Dispatchers.IO`, and the fog
machine is a coroutine that never ends. Each number in the text below is a number of the lesson text.

How code is said: `count++` is "count plus plus", `AtomicLong` is "atomic long", `limitedParallelism(1)` is "limited parallelism
one", `Mutex` is "mutex", `runTest` is "run test", `delay` is "delay", `backgroundScope` is "background scope", ms is
"milliseconds".

The list (and later the stage) is in the middle. Maya and Josh are a mirror pair in front of it.
"""

# "req" is a write, "mine" is the pen, "ping" is a look or a question, "kill" is a lost write, "msg" is a call to an actor

MAYA = {"shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True, "face": "right"}
JOSH = {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "left"}
YOU = {"shirt": "yellow", "skin": "light", "hair": "#5a3a24", "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric theatre, behind the curtain. A board with a count stands in the middle, and Maya and Josh stand in front of "
           "it.",
    "legend": [["a write", "req"], ["the pen", "mine"], ["a look or a question", "ping"], ["a lost write", "kill"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {
        "left": {"wide": [-196, -170], "phone": [0, -178]},
        "right": {"wide": [196, -170], "phone": [0, -147]},
        "low": {"wide": [0, 190], "phone": [0, 176]},
    },
    "things": {
        "tally": {"kind": "Tally", "at": [0, 0], "phone": [0, 0], "name": "Cups", "opts": {"total": "41"}},
        "list": {"kind": "Ledger", "at": [0, 0], "phone": [0, 0], "name": "List", "opts": {"rows": 6}},
        "maya": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Maya", "opts": MAYA},
        "josh": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Josh", "opts": JOSH},
        "pen": {"kind": "Pen", "at": [-13, 0], "phone": [-8, 0], "name": "One pen"},
        "shop": {"kind": "ServiceDesk", "at": [0, 13], "phone": [0, 8], "name": "Workshop", "opts": {"sign": "Ask", "shirt": "green", "skin": "mid", "hair": "#2a211b", "face": "left"}},
        "stage": {"kind": "TheatreStage", "at": [0, 0], "phone": [0, 0], "name": "Rehearsal"},
        "you": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "You", "opts": YOU},
        "clock": {"kind": "AlarmClock", "at": [13, 0], "phone": [8, 0], "name": "Stage clock"},
        "wall": {"kind": "AlarmClock", "at": [0, 13], "phone": [0, 8], "name": "Real clock", "tag": "over", "opts": {"mat": {"top": "#e6dcf6", "side": "#b79ce6"}}},
        "king": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "The king", "opts": {"shirt": "purple", "skin": "light", "hair": "#8a8f99", "face": "left"}},
        "all": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "All of you", "opts": {"people": 4, "face": "right"}},
        "bell": {"kind": "Bell", "at": [-13, 0], "phone": [-8, 0], "name": "Bell", "tag": "over"},
        "fog": {"kind": "FogMachine", "at": [13, 0], "phone": [8, 0], "name": "Fog machine", "opts": {"on": True}},
    },
    "links": {
        "mt": ["maya", "tally"], "jt": ["josh", "tally"],
        "ml": ["maya", "list"], "jl": ["josh", "list"],
        "ys": ["you", "stage"], "cs": ["clock", "stage", {"variant": "dashed"}], "ws": ["wall", "stage", {"variant": "dashed"}],
        "bs": ["bell", "stage"], "ks": ["king", "stage"], "as": ["all", "stage"], "fs": ["fog", "stage"],
        "pl": ["pen", "list", {"variant": "dashed"}], "sl": ["shop", "list", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the race
            "part": 0,
            "title": "Maya and Josh both read 41, and one cup is lost",
            "chips": ["`peas.incrementAndGet()`", "Two threads, one variable", "`count++` is three steps"],
            "show": ["tally", "maya", "josh"],
            "beats": [
                {"say": "Tonight is the first night of your play. Last night, the king had no crown, and you must know why.",
                 "mark": ["tally"]},
                {"say": "Maya and Josh bring the things to the stage, and they count the cups. Both read 41 and write 42.",
                 "voice": "Maya and Josh bring the things to the stage, and they count the cups. Both read forty-one and write forty-two.",
                 "mark": ["maya", "josh"], "set": {"tally": {"total": "42", "marks": 8}}, "move": [["mt", "req", 4300], ["jt", "kill", 4400]],
                 "notes": [["low", "plain var: 378,793 of 1,000,000", "danger"]]},
                {"say": "Two cups came, and the board counts one. In the code, they are two coroutines on two threads.",
                 "mark": ["tally"]},
                {"say": "For one number, the repair is a counter with one button. One press reads, adds and writes.",
                 "mark": ["tally"], "set": {"tally": {"total": "+2", "marks": 9}}, "move": [["mt", "req", 2600]],
                 "notes": [["low", "AtomicLong: 1,000,000 of 1,000,000", "mint"]]},
                {"say": "But the crown is not a number. It is a line in a list.", "mark": ["tally"]},
            ],
        },
        {   # chapter 2, part 2: a view with one thread, the first fix that fails
            "part": 1,
            "title": "One pen for the list, and two of three lines are gone",
            "chips": ["`limitedParallelism(1)`", "One at a time, until a pause", "A pause gives the pen away"],
            "callout": ["warn", "Rule", "A view with one thread is not a lock for code that pauses."],
            "show": ["list", "maya", "josh", "pen", "shop"],
            "beats": [
                {"say": "So you make a rule: there is one pen, and only the person with the pen works on the list.",
                 "mark": ["pen"]},
                {"say": "Maya takes it and reads the list. Then she must ask the workshop a question, so she puts the pen down.",
                 "mark": ["maya"], "move": [["ml", "mine", 400], ["ml", "ping", 1600], ["sl", "ping", 4200]],
                 "notes": [["left", "helper 0: read the list", "plain"]]},
                {"say": "Josh sees a free pen. He takes it, and he reads the same old list.",
                 "mark": ["josh"], "move": [["jl", "mine", 1200], ["jl", "ping", 2600]],
                 "notes": [["right", "helper 1: read the list", "danger"]]},
                {"say": "Then each of them writes a new page from the old one. Maya's line with the crown is gone.",
                 "mark": ["list"], "set": {"list": {"rows": 2}}, "move": [["ml", "kill", 600], ["jl", "req", 1600]],
                 "notes": [["low", "the sum: 100 of 10,000", "danger"]]},
                {"say": "Nobody broke the rule, and the crown is lost. So what must the rule say?", "mark": ["pen"]},
            ],
        },
        {   # chapter 3, part 3: Mutex
            "part": 2,
            "title": "Maya asks first, and then she keeps the pen to the last word",
            "chips": ["`mutex.withLock { }`", "The holder keeps it in a pause", "A slow call inside the lock"],
            "show": ["list", "maya", "josh", "pen", "shop"],
            "beats": [
                {"say": "The rule must say: keep the pen, also when you go to the workshop. In the code, that is a `Mutex`.",
                 "voice": "The rule must say: keep the pen, also when you go to the workshop. In the code, that is a mutex.",
                 "mark": ["pen"], "set": {"pen": {"state": "out"}}, "move": [["ml", "mine", 2400]]},
                {"say": "Now the list is correct. But all the others wait while one person stands in the workshop.",
                 "mark": ["josh"], "set": {"list": {"rows": 12}}, "move": [["jl", "ping", 1800]],
                 "notes": [["low", "Mutex, lookup in the middle: 2613 ms", "danger"]]},
                {"say": "So ask first, with no pen. Then take the pen, read, write, and give it back.",
                 "mark": ["shop"], "set": {"pen": {"state": "in"}}, "move": [["sl", "ping", 400], ["ml", "mine", 1800], ["ml", "req", 2900]],
                 "notes": [["low", "Mutex, lookup first: 26 ms", "mint"]]},
                {"say": "And do not ask for a pen that you hold. You wait for yourself, and that wait has no end.",
                 "mark": ["maya"],
                 "notes": [["left", "a Mutex is not reentrant", "danger"]]},
                {"say": "The crown is in the list. Now you must test the play, and it is long.", "mark": ["list"]},
            ],
        },
        {   # chapter 4, part 4: runTest
            "part": 3,
            "title": "You turn the stage clock, and the play takes no time",
            "chips": ["`runTest { ... }`", "Each `delay` is a jump", "The real clock does not move"],
            "show": ["stage", "you", "clock"],
            "beats": [
                {"say": "In the play, the king sleeps for a night, and then he asks for his crown. You cannot wait for that.",
                 "mark": ["stage"], "set": {"stage": {"open": True}}},
                {"say": "So at the rehearsal, nobody waits. You turn the stage clock to the morning, and the king wakes up.",
                 "mark": ["clock"], "set": {"clock": {"ringing": True}}, "move": [["cs", "req", 2800]],
                 "notes": [["low", "virtual: 3500 ms, real: 0 ms", "mint"]]},
                {"say": "The order stays the same: first the sleep, then the bell, then the crown. Only the waits are gone.",
                 "mark": ["stage"], "set": {"clock": {"ringing": False}}},
                {"say": "In the code, that is `runTest`. It jumps over each `delay`, and you can test the exact time.",
                 "voice": "In the code, that is run test. It jumps over each delay, and you can test the exact time.",
                 "mark": ["clock"],
                 "notes": [["left", "currentTime = 3500", "plain"]]},
                {"say": "Then one scene is slow again, and the clock does not help.", "mark": ["you"]},
            ],
        },
        {   # chapter 5, part 5: inject the dispatcher
            "part": 4,
            "title": "One scene follows the real clock, so you turn yours for nothing",
            "chips": ["`Bakery(io = testDispatcher)`", "The work follows your clock", "`Dispatchers.IO` in the class"],
            "show": ["stage", "you", "clock", "wall"],
            "set": {"stage": {"open": True}},
            "beats": [
                {"say": "A man in the workshop makes the thunder. He looks at the real clock on his wall, not at yours.",
                 "mark": ["wall"], "move": [["ws", "req", 2800]],
                 "notes": [["right", "Dispatchers.IO: real 1017 ms", "danger"]]},
                {"say": "It is worse with a limit. You turn your clock ahead, the limit is over, and his thunder did not start.",
                 "mark": ["clock"], "set": {"clock": {"ringing": True}}, "move": [["cs", "kill", 2400]],
                 "notes": [["low", "withTimeoutOrNull(5_000): null", "danger"]]},
                {"say": "The scene fails, and nothing in the play is wrong. So do not build a clock into his room.",
                 "mark": ["wall"]},
                {"say": "Give him a clock when he starts: at the rehearsal the stage clock, and tonight the real one.",
                 "mark": ["wall"], "set": {"wall": {"name": "His clock", "mat": {"top": "#d3ebc6", "side": "#93c07c"}}, "clock": {"ringing": False}},
                 "notes": [["right", "the dispatcher is a parameter", "mint"], ["low", "virtual 1000 ms, real 0 ms", "mint"]]},
                {"say": "Now everybody follows one clock. But the king misses his bell.", "mark": ["stage"]},
            ],
        },
        {   # chapter 6, part 6: StandardTestDispatcher
            "part": 5,
            "title": "The bell rings before the king is at his place",
            "chips": ["`UnconfinedTestDispatcher`", "Start at once, or stand in line", "`launch` only puts it in a queue"],
            "show": ["stage", "you", "bell", "king"],
            "set": {"stage": {"open": True}},
            "beats": [
                {"say": "You say: king, go to your place. And at once, you ring the bell.",
                 "mark": ["bell"], "move": [["bs", "msg", 2600]]},
                {"say": "But the king is still in the line behind the stage, and he does not hear it.",
                 "mark": ["king"], "move": [["bs", "kill", 2400]],
                 "notes": [["low", "standard dispatcher: got nothing", "danger"]]},
                {"say": "In the code, `launch` in a test only puts the coroutine in a line. It starts when the test pauses.",
                 "voice": "In the code, launch in a test only puts the coroutine in a line. It starts when the test pauses.",
                 "mark": ["king"]},
                {"say": "So you have two ways. Wait until he stands at his place, or tell him to run there at once.",
                 "mark": ["stage"], "move": [["ks", "req", 2600], ["bs", "msg", 4200]],
                 "notes": [["left", "runCurrent(), and then emit", "mint"], ["low", "unconfined dispatcher: got it", "mint"]]},
                {"say": "He hears the bell. Only the end of the rehearsal does not come.", "mark": ["you"]},
            ],
        },
        {   # chapter 7, part 7: backgroundScope, and the return
            "part": 6,
            "title": "The fog machine never stops, so the rehearsal has no end",
            "chips": ["`backgroundScope.launch { }`", "It stops when the test ends", "The test waits for each child"],
            "show": ["stage", "all", "fog"],
            "set": {"stage": {"open": True}},
            "beats": [
                {"say": "The last word is said, and all of you stand and wait. The fog machine still runs, and it has no end.",
                 "mark": ["fog"], "move": [["fs", "ping", 2600]],
                 "notes": [["low", "UncompletedCoroutinesError after 2045 ms", "danger"]]},
                {"say": "A rehearsal waits for each person and each machine that belongs to it. So the fog goes on another list: the background.",
                 "mark": ["all"],
                 "notes": [["low", "backgroundScope: returned after 72 ms", "mint"]]},
                {"say": "When the play ends, somebody turns off all that is on that list.",
                 "mark": ["fog"], "set": {"fog": {"on": False}}},
                {"say": "Then it is evening, and the house is full. The curtain opens, and the king has his crown.",
                 "mark": ["stage"], "remove": ["fog"], "add": ["king"], "set": {"stage": {"crown": True, "name": "First night"}}, "move": [["ks", "req", 2400]],
                 "notes": [["left", "each line is in the list", "mint"]]},
                {"say": "In your code, where do you read, then wait, and then write?", "mark": ["stage"]},
            ],
        },
    ],
}
