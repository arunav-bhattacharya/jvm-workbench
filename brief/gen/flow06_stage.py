"""The stage of lesson flow-06: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/flow-06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your petrol station on a long road in the desert.
  The people      Linda, who sits at the telephone; Gavin, whose car is dead.
  The stake       Gavin's sister marries this afternoon, and the tow firm does not answer.
  The search      Linda phones, and she asks at each step: who failed, and is a new call of use?
  The first fix   she phones again. The truck brings five parts for an order of three, because she read the list from the top.
  The turn        one limit for each call, one limit for all calls, and then a second firm.
  The return      Gavin dances at the wedding. In your code, which timeout can end with no word?

What each object is in code: the tow firm is the upstream, Linda is the row of operators (`catch`, `retry`, `timeout`), Gavin is the collector,
the old car is the replacement value, the board with the calls is `onCompletion`, the machine at night is a background job.
Each number in the text below is a number of the lesson text.

How code is said: `catch`, `retry` and `timeout` are words; `onCompletion` is "on completion"; `launchIn` is not said.

The firm, the desk and Gavin stand on one line. The upper right changes with the chapter. The pumps at the lower left show the place.
"""

# "req" is a truck or a car that comes, "ping" is a telephone call, "kill" is a call with no answer

LINDA = {"shirt": "green", "skin": "mid", "hair": "#8a4b2a", "bun": True, "glasses": True}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric petrol station in the desert. A tow truck stands at the left, and a woman with a telephone is at a desk in the middle. "
           "A driver waits at the right. Two petrol pumps stand at the front.",
    "legend": [["a call", "ping"], ["a truck or a car comes", "req"], ["no answer", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "firm": {"kind": "TowTruck", "at": [-13, 0], "phone": [-8, 0], "name": "Tow firm"},
        "linda": {"kind": "CallDesk", "at": [0, 0], "phone": [0, 0], "name": "Linda", "opts": LINDA},
        "gavin": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Gavin", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "you": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "You", "opts": {"shirt": "orange", "skin": "light", "hair": "#8a4b2a", "face": "left"}},
        "pumps": {"kind": "FuelPump", "at": [0, -13], "phone": [0, -9], "name": "Your station"},
        "loan": {"kind": "Car", "at": [0, 13], "phone": [0, 8], "name": "Old car", "tag": "over", "opts": {"mat": "green"}},
        "list": {"kind": "WallBoard", "at": [0, 13], "phone": [0, 9], "name": "Linda's list", "tag": "over", "opts": {"rows": ["tyre", "belt", "battery"]}},
        "calls": {"kind": "WallBoard", "at": [0, 13], "phone": [0, 9], "name": "Calls", "tag": "over", "opts": {"rows": ["good", "failed"]}},
        "second": {"kind": "TowTruck", "at": [0, 13], "phone": [0, 8], "name": "Second firm", "tag": "over", "opts": {"mat": "green", "crane": False}},
        "road": {"kind": "WallBoard", "at": [0, 13], "phone": [0, 9], "name": "Board at the road", "tag": "over", "opts": {"rows": ["next", "truck"]}},
    },
    "links": {
        "fl": ["firm", "linda"], "lg": ["linda", "gavin"], "al": ["loan", "linda"], "sl": ["second", "linda"],
        "lc": ["linda", "calls"], "lr": ["linda", "road"], "ly": ["linda", "you"],
    },
    "steps": [
        {   # chapter 1, part 1: catch asks who threw
            "part": 0,
            "title": "The firm does not answer, and Linda gives Gavin an old car",
            "chips": ["`catch { emit(...) }`", "Who threw the exception?", "A failure of the collector"],
            "show": ["firm", "linda", "gavin", "pumps", "loan"],
            "beats": [
                {"say": "Your petrol station stands on a long road in the desert. Gavin's car is dead, and his sister marries this afternoon.",
                 "mark": ["gavin"]},
                {"say": "Linda phones the tow firm for a truck, and nobody answers. So she gives Gavin the keys of an old car.",
                 "mark": ["linda"], "set": {"linda": {"talk": True}}, "move": [["fl", "ping", 600, "back"], ["fl", "kill", 2200], ["al", "req", 4400], ["lg", "req", 5600]]},
                {"say": "In the code, the firm is the upstream, and Linda is `catch`. The old car is the value that she sends.",
                 "voice": "In the code, the firm is the upstream, and Linda is catch. The old car is the value that she sends.",
                 "mark": ["loan"], "notes": [["left", "the upstream fails: catch runs", "mint"]]},
                {"say": "If Gavin drives it into the sand, she does nothing. That failure is his.",
                 "mark": ["gavin"], "set": {"gavin": {"sad": True}}, "notes": [["right", "the collector fails: catch does not run", "danger"]]},
                {"say": "So `catch` asks who threw it. Can Linda not simply phone again?",
                 "voice": "So catch asks who threw it. Can Linda not simply phone again?",
                 "mark": ["linda"], "set": {"gavin": {"sad": False}}},
            ],
        },
        {   # chapter 2, part 2: retry. The first fix that fails
            "part": 1,
            "title": "Linda phones again, and gets five parts for an order of three",
            "chips": ["`retry(3)`", "The flow starts from the top", "The same value two times"],
            "callout": ["warn", "Careful", "Make the code after a `retry` safe for the same value two times."],
            "show": ["firm", "linda", "gavin", "pumps", "list"],
            "beats": [
                {"say": "She can. She needs three parts from the firm: a tyre, a belt and a battery.",
                 "mark": ["list"], "set": {"linda": {"talk": True}}},
                {"say": "The line breaks after the second part. She phones again, and she reads her list from the top.",
                 "mark": ["linda"], "move": [["fl", "ping", 300, "back"], ["fl", "kill", 1700], ["fl", "ping", 3300, "back"]]},
                {"say": "The truck brings five parts, and she ordered three. The tyre and the belt came two times.",
                 "mark": ["firm"], "set": {"firm": {"load": 5}, "linda": {"talk": False}}, "move": [["fl", "req", 900]],
                 "notes": [["left", "retry(3): 5 lines for a note of 3", "danger"]]},
                {"say": "In the code, this is `retry`: it collects the flow again from the top. The code after it must accept a copy.",
                 "voice": "In the code, this is retry: it collects the flow again from the top. The code after it must accept a copy.",
                 "mark": ["list"]},
                {"say": "A mark next to each part that came is enough. And how does Linda count her calls?",
                 "mark": ["list"], "notes": [["right", "keep the ids, and skip a copy", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: onCompletion gets the cause
            "part": 2,
            "title": "Five good calls, and the board says five failures",
            "chips": ["`onCompletion { cause -> }`", "A stop also has a cause", "A good order in the wrong row"],
            "show": ["firm", "linda", "gavin", "pumps", "calls"],
            "beats": [
                {"say": "She has a board for good calls and failed calls. Gavin needs one truck, so she hangs up after the first one.",
                 "mark": ["calls"], "move": [["fl", "req", 3400], ["lg", "req", 5200]]},
                {"say": "Five calls each get a truck, and the board says five failed calls.",
                 "mark": ["calls"], "set": {"calls": {"rows": ["good 0", "failed 5"]}}, "move": [["lc", "kill", 1500]],
                 "notes": [["left", "ok=0 failed=5", "danger"]]},
                {"say": "In the code, the board is `onCompletion`, and it gets the cause of the end.",
                 "voice": "In the code, the board is on completion, and it gets the cause of the end.",
                 "mark": ["calls"]},
                {"say": "To stop after the first value, the flow throws an exception. The board counted that as a failure.",
                 "mark": ["linda"]},
                {"say": "So a cancel is a stop, and not a failure. But what about a firm that is only slow?",
                 "mark": ["calls"], "set": {"calls": {"rows": ["stop 5", "failed 0"]}}, "notes": [["right", "stopped=5 failed=0", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the place of the timeout. The turn
            "part": 3,
            "title": "One limit for each call, one limit for all, and a second firm",
            "chips": ["`timeout(300.milliseconds)`", "Above the retry, and below it", "A wait with no end"],
            "show": ["firm", "linda", "gavin", "pumps", "second"],
            "beats": [
                {"say": "The firm is very slow today. Linda gives each call a limit, waits, and phones again.",
                 "mark": ["linda"], "set": {"linda": {"talk": True}}, "move": [["fl", "ping", 700, "back"], ["fl", "ping", 2600, "back"], ["fl", "ping", 4300, "back"]]},
                {"say": "In the code, this limit stands above the retry. But four calls and three waits use too much of the afternoon.",
                 "mark": ["gavin"], "notes": [["left", "300 ms for each call: 1,930 ms", "danger"]]},
                {"say": "So she also sets one limit for all the calls. That one stands below the retry.",
                 "mark": ["linda"], "notes": [["right", "also 1 s for all: 1,030 ms", "mint"]]},
                {"say": "When it ends, she phones a second firm, and its truck comes. In the code, this is the backup in `catch`.",
                 "voice": "When it ends, she phones a second firm, and its truck comes. In the code, this is the backup in catch.",
                 "mark": ["second"], "move": [["sl", "ping", 500, "back"], ["sl", "req", 2300], ["lg", "req", 3500]]},
                {"say": "For a wrong order, she does not phone again. And at night, who makes the calls?",
                 "mark": ["linda"], "set": {"linda": {"talk": False}}},
            ],
        },
        {   # chapter 5, part 5: a silent timeout, and the return
            "part": 4,
            "title": "At night a timeout ends the job, and nobody hears it",
            "chips": ["`launchIn(scope)`", "Translate the timeout", "Old news on the board"],
            "show": ["firm", "linda", "you", "pumps", "road"],
            "set": {"linda": {"person": False, "name": "Night machine"}},
            "beats": [
                {"say": "At night, a machine makes the calls, and it writes the next truck on a board at the road.",
                 "mark": ["linda", "road"], "move": [["fl", "ping", 1200, "back"], ["lr", "req", 3300]]},
                {"say": "The firm does not answer in time, and the machine stops. The board shows old news, and nobody knows.",
                 "mark": ["road"], "set": {"road": {"rows": ["old", "news"]}}, "move": [["fl", "kill", 900]], "notes": [["left", "handler heard: nothing", "danger"]]},
                {"say": "In the code, a timeout is a kind of cancel. So the job ends, and the handler gets nothing.",
                 "mark": ["linda"]},
                {"say": "So translate it into an exception of your own. Then the bell rings, and you see the failure.",
                 "mark": ["you"], "set": {"linda": {"ring": True}}, "move": [["ly", "ping", 2600]], "notes": [["right", "the handler hears the failure", "mint"]]},
                {"say": "Gavin dances at the wedding. In your code, which timeout can end with no word?",
                 "mark": ["you"], "set": {"linda": {"ring": False}}},
            ],
        },
    ],
}
