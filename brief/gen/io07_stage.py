"""The stage of lesson io-07: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/io-07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your cruise ship at night, with a wall of lights, one light for each cabin.
  The people      Clive, who stands at the gangway, Faye, who watches the wall, and Ursula, a guest in a cold cabin.
  The stake       the heater of Ursula is off, and she wants to sleep before the morning.
  The search      one person watches the wall. Which jobs may she do herself?
  The first fix   somebody writes "quick" on the heater jobs, and Faye goes herself. The wall has nobody.
  The turn        the long jobs keep their true name, and each one gets a helper of its own.
  The return      Ursula is warm and asleep. Which handler in your code has the wrong name?

What each object is in code: Clive is the acceptor, Faye is a selector, a light is a connection with data, the crew is the thread pool,
the word on a job is the invocation type, and the young helpers are virtual threads.
Each number in the text below is a number of the lesson text.

How code is said: `handle` is "handle", `Callback` is "callback", `NonBlocking` is "non-blocking".

The wall is in the middle. Clive is at the upper left, Faye at the upper right, Ursula at the lower right, and the crew at the lower left.
"""

# "req" is a job, "back" is a finished job, "ping" is a light, "kill" is a guest who gets no answer

CLIVE = {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "right"}
FAYE = {"shirt": "green", "skin": "light", "hair": "#a5632f", "bun": True, "face": "left"}
URSULA = {"shirt": "pink", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric ship at night. A wall with a lamp over each cabin door stands in the middle. A man is at the gangway, a woman watches the "
           "wall, the crew waits in front, and a guest stands at the right.",
    "legend": [["a job", "req"], ["a job is done", "back"], ["a light", "ping"], ["no answer", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "clive": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Clive", "opts": CLIVE},
        "wall": {"kind": "LightWall", "at": [0, 0], "phone": [0, 0], "name": "Cabins", "opts": {"kind": "cabin", "lit": [7]}},
        "faye": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Faye", "tag": "over", "opts": FAYE},
        "ursula": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Ursula", "opts": URSULA},
        "crew": {"kind": "Crowd", "at": [0, -13], "phone": [1, -9], "name": "Crew", "opts": {"people": 4, "face": "right"}},
    },
    "links": {
        "cw": ["clive", "wall", {"variant": "dashed"}], "wf": ["wall", "faye"], "wu": ["wall", "ursula"], "rw": ["crew", "wall"],
    },
    "steps": [
        {   # chapter 1, part 1: the parts of a server
            "part": 0,
            "title": "Before the first job, seven of your crew have a fixed place",
            "chips": ["`new ServerConnector(server)`", "One pool for all the threads", "A pool that is too small"],
            "show": ["clive", "wall", "faye", "ursula", "crew"],
            "beats": [
                {"say": "Ursula wakes up in a cold cabin: her heater is off. She presses a button, and a light goes on.",
                 "mark": ["ursula"], "move": [["wu", "ping", 3400, "back"]]},
                {"say": "All who can help come from one crew. Clive always stands at the gangway, and lets new guests in.",
                 "mark": ["crew", "clive"], "move": [["cw", "req", 3500]]},
                {"say": "Faye and five others always watch the walls. They carry no blankets.",
                 "mark": ["faye"]},
                {"say": "In the code, Clive is the acceptor, and Faye is a selector. Their threads come from the same pool as your handlers.",
                 "mark": ["wall"], "notes": [["left", "1 acceptor + 6 selectors: 7 threads", "plain"], ["right", "the default pool: 8 to 200", "plain"]]},
                {"say": "So count them before you make the crew small. Who takes the light of Ursula?",
                 "mark": ["crew"]},
            ],
        },
        {   # chapter 2, part 2: return true and the callback
            "part": 1,
            "title": "If you take the call, you must finish it one time",
            "chips": ["`callback.succeeded()`", "true: this request is mine", "true, and then nothing"],
            "callout": ["next", "Rule", "When handle returns true, complete the callback on each path."],
            "show": ["clive", "wall", "faye", "ursula", "crew"],
            "beats": [
                {"say": "A crew member says: mine. From then on, nobody else looks at this cabin.",
                 "mark": ["crew"], "move": [["rw", "req", 400]]},
                {"say": "He can come back later with the blanket. Ursula gets it, and he ends the call with one press.",
                 "mark": ["ursula"], "move": [["wu", "back", 700]], "notes": [["left", "finished 200 ms later: 208 ms", "mint"]]},
                {"say": "But what if he says mine, and then goes to bed? Her light stays on, and nobody comes.",
                 "mark": ["wall", "ursula"], "move": [["wu", "kill", 2600]], "notes": [["right", "no callback: no response in 1,000 ms", "danger"]]},
                {"say": "In the code, mine is true, and the press is the callback. If you say false and nobody else wants it, the client gets a clear no.",
                 "mark": ["crew"]},
                {"say": "And who says mine: Faye, or the crew?", "mark": ["faye", "crew"]},
            ],
        },
        {   # chapter 3, part 3: the label selects the thread
            "part": 2,
            "title": "Short jobs she does at once, for long jobs another one watches",
            "chips": ["`Handler.Abstract`", "The label selects the thread", "Jetty only reads the label"],
            "show": ["clive", "wall", "faye", "ursula", "crew"],
            "set": {"wall": {"lit": [2, 7, 11]}},
            "beats": [
                {"say": "Each job has a word on it. If it says quick, for example the time of breakfast, Faye does it at the wall.",
                 "mark": ["faye"], "set": {"wall": {"lit": [7, 11]}}, "move": [["wf", "back", 3300, "back"]],
                 "notes": [["left", "NonBlocking: the selector runs it", "mint"]]},
                {"say": "If it says long, somebody from the crew takes her place at the wall. Then Faye goes with the blanket.",
                 "mark": ["crew", "faye"], "move": [["rw", "req", 1500]], "notes": [["right", "blocking: a second thread selects", "plain"]]},
                {"say": "And if nobody is free to watch, she stays, and the job goes to the crew room.",
                 "mark": ["crew"], "move": [["rw", "req", 2500, "back"]]},
                {"say": "In the code, the word comes from the superclass of your handler. Jetty reads it, and it never tests it.",
                 "mark": ["wall"]},
                {"say": "So what if the word is wrong?", "mark": ["wall"]},
            ],
        },
        {   # chapter 4, part 4: a wrong label. The first fix fails
            "part": 3,
            "title": "A long job with the word quick, and nobody watches the wall",
            "chips": ["`extends Handler...NonBlocking`", "The selector runs the wait", "The body still sleeps"],
            "show": ["clive", "wall", "faye", "ursula", "crew"],
            "set": {"wall": {"lit": [1, 5, 7, 13]}},
            "beats": [
                {"say": "Four heaters are cold tonight. To make it fast, somebody writes quick on all four.",
                 "mark": ["wall"]},
                {"say": "So Faye goes herself, from one cabin to the next one. The wall has nobody.",
                 "mark": ["faye"], "move": [["wf", "req", 600, "back"]], "notes": [["left", "quick: four jobs in 1,223 ms", "danger"]]},
                {"say": "Then a man wants to know only when breakfast starts. His light is on, and he waits for four heaters.",
                 "mark": ["wall"], "set": {"wall": {"lit": [1, 5, 7, 13, 4]}}, "notes": [["right", "a small request waited 1,168 ms", "danger"]]},
                {"say": "In the code, the selector thread ran a handler that waits. Four crew members sat next door with no job.",
                 "mark": ["crew"]},
                {"say": "Write the true word, and the small question gets its answer at once. But is the crew large enough?",
                 "mark": ["faye"], "notes": [["right", "the true label: 10 ms", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: virtual threads. The turn and the return
            "part": 4,
            "title": "A young helper for each long job, and Ursula sleeps",
            "chips": ["`setVirtualThreadsExecutor`", "One virtual thread for each", "All go to one database"],
            "show": ["clive", "wall", "faye", "ursula", "crew"],
            "set": {"wall": {"lit": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]}},
            "beats": [
                {"say": "Then the power fails on one floor, and forty heaters stop. Ten of the crew are free, so thirty guests wait.",
                 "mark": ["wall", "crew"], "notes": [["left", "40 requests, 12 threads: 1,608 ms", "danger"]]},
                {"say": "But this ship is also a school. Now each long job gets a young helper, and Faye stays at the wall.",
                 "mark": ["crew"], "set": {"crew": {"people": 6}}, "move": [["rw", "req", 2300], ["rw", "req", 2700], ["rw", "req", 3100]],
                 "notes": [["right", "with virtual threads: 323 ms", "mint"]]},
                {"say": "In the code, the helpers are virtual threads. The quick jobs stay where they are.",
                 "mark": ["faye"], "set": {"wall": {"lit": []}}},
                {"say": "One warning: forty helpers run to one store room for fuses. Put a limit at its door.",
                 "mark": ["crew"]},
                {"say": "Ursula is warm, and her light is off. In your code, which handler says quick, and waits?",
                 "mark": ["ursula"]},
            ],
        },
    ],
}
