"""The stage of lesson cap2-02, one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap2-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your guest office in a village with three inns, on an evening with snow.
  The people      Opal, who finds the beds, and Norman, who comes on foot and is cold.
  The stake       Norman needs a bed tonight, and he wants an answer soon.
  The search      how do you ask three inns, when one is slow, one has a broken line, and one gives up?
  The first fix   one alarm clock for all three calls. It rings, and two good answers go into the bin with the late one.
  The turn        each call has its own clock and its own trouble, and Opal always asks first: is it Norman who stopped?
  The return      Norman sleeps in a warm bed, and Opal finds beds for all the others. Which failure in your code stops its neighbours?

What each object is in code: Opal is the coroutine of one request, the three inns are the couriers Northline, Eastgate and Fjord, the clock
is a timer, the board is the cache, and the office is the scope of the service.
Each number in the text below is a number of the lesson text.

How code is said: `async` is "a sync", `coroutineScope` is "coroutine scope", `supervisorScope` is "supervisor scope", `ensureActive` is "ensure active",
`CancellationException` is "cancellation exception", `SupervisorJob` is "supervisor job", `Job` is "job", `scope.future` is "scope dot future".

Opal is in the middle, Norman is at the upper left, and the three inns are at the three other corners. The clock or the board takes the place of one inn.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric guest office in the snow. A woman with a telephone sits in the middle, a hiker stands on one side, and three small inns stand around her.",
    "legend": [["a question", "req"], ["an answer", "back"], ["a problem or a cancel", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "nor": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Norman", "tag": "over", "opts": {"shirt": "blue", "skin": "light", "hair": "#a5632f", "cap": "#e5534b", "face": "right"}},
        "opal": {"kind": "CallDesk", "at": [0, 0], "phone": [0, 0], "name": "Opal", "opts": {"talk": True, "shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True}},
        "one": {"kind": "Hotel", "at": [0, 13], "phone": [-1, 9], "name": "First inn", "tag": "over"},
        "two": {"kind": "House", "at": [13, 0], "phone": [9, -1], "name": "Slow inn"},
        "three": {"kind": "House", "at": [0, -13], "phone": [1, -9], "name": "Third inn"},
        "clock": {"kind": "Stopwatch", "at": [0, 13], "phone": [-1, 9], "name": "Clock", "tag": "over", "opts": {"value": 0.3}},
        "board": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Prices of last time", "tag": "over", "opts": {"rows": ["LISBON", "12.41", ""]}},
    },
    "links": {
        "no": ["nor", "opal"],
        "o1": ["opal", "one"],
        "o2": ["opal", "two"],
        "o3": ["opal", "three"],
        "co": ["clock", "opal", {"variant": "dashed"}],
        "ob": ["opal", "board"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Opal asks all three inns at the same time",
            "chips": ["`async { p.quote(town) }`", "The slowest call decides", "One call after the other"],
            "show": ["nor", "opal", "one", "two", "three"],
            "beats": [
                {"say": "It snows, and Norman comes into your guest office. He is cold, and he needs a bed at a good price.",
                 "mark": ["nor"], "move": [["no", "req", 2700]]},
                {"say": "The village has three inns. Opal can call the first one, wait, and then call the next one.",
                 "mark": ["opal"], "move": [["o1", "req", 2500]], "notes": [["left", "one after another: 620 ms", "danger"]]},
                {"say": "But she has three lines, so she calls all of them together. The slowest inn decides how long Norman waits.",
                 "mark": ["two"], "move": [["o1", "req", 1700], ["o2", "req", 1700], ["o3", "req", 1700], ["o2", "back", 5000, "back"]], "notes": [["right", "all at once: 300 ms", "mint"]]},
                {"say": "In the code, each line is an `async`, and an inn is a courier with a price. This is a fan-out.",
                 "voice": "In the code, each line is an a sync, and an inn is a courier with a price. This is a fan-out.",
                 "mark": ["opal"]},
                {"say": "And if one inn does not answer tonight?",
                 "mark": ["two"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "Each call has its own clock, so only the late one is lost",
            "chips": ["`withTimeoutOrNull(250)`", "One timer for each call", "One timer around all three"],
            "show": ["nor", "opal", "two", "three", "clock"],
            "beats": [
                {"say": "Opal promises Norman an answer in time. She puts one clock on the desk, for all the calls.",
                 "mark": ["clock"], "set": {"clock": {"value": 0.6}}},
                {"say": "It rings while the slow inn still looks for its book. She puts down all the telephones, and two good prices are gone.",
                 "mark": ["opal"], "set": {"clock": {"value": 1}}, "move": [["o3", "kill", 3200], ["o2", "kill", 3200]], "notes": [["left", "one timer for all: null", "danger"]]},
                {"say": "So now each call gets its own clock. The slow inn loses its place, and the two others stay.",
                 "mark": ["three"], "move": [["o3", "back", 1000, "back"], ["o2", "kill", 2600]], "notes": [["right", "a timer for each: 2 prices", "mint"]]},
                {"say": "In the code, the clock is a timer around one call, and a late price is null.",
                 "mark": ["clock"]},
                {"say": "The next inn is not slow. Its line is broken.",
                 "mark": ["one"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "One broken line must not stop the two others",
            "chips": ["`supervisorScope { ... }`", "A failure stays with its child", "One bad call for all"],
            "show": ["nor", "opal", "one", "two", "three"],
            "beats": [
                {"say": "The snow breaks the line of the first inn. With the old rule, Opal throws all the telephones down and says sorry.",
                 "mark": ["one"], "move": [["o1", "kill", 700, "back"], ["no", "kill", 4300, "back"]], "notes": [["left", "coroutineScope: failed at 50 ms", "danger"]]},
                {"say": "That rule is good when you need all the answers. But Norman needs only one bed.",
                 "mark": ["nor"]},
                {"say": "So one broken line counts as no answer, and she still listens to the others.",
                 "mark": ["two"], "move": [["o2", "back", 2300, "back"]], "notes": [["right", "supervisorScope: a price at 300 ms", "mint"]]},
                {"say": "In the code, that is a `supervisorScope`. Each call fails alone, and you catch its error at its own await.",
                 "voice": "In the code, that is a supervisor scope. Each call fails alone, and you catch its error at its own await.",
                 "mark": ["opal"]},
                {"say": "Then Opal hears the word stop in one of her lines.",
                 "mark": ["three"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "Somebody says stop, and Opal asks who it was",
            "chips": ["`ensureActive()`, then `null`", "One exception, two reasons", "A rule that ends the request"],
            "callout": ["next", "Rule", "Ask whose cancel you caught."],
            "show": ["nor", "opal", "one", "two", "three"],
            "beats": [
                {"say": "If Norman leaves, she must stop. So her rule was: when I hear stop, I stop all.",
                 "mark": ["opal"]},
                {"say": "But this stop came from the third inn. Its own clock rang, and it gave up.",
                 "mark": ["three"], "move": [["o3", "kill", 1500, "back"]], "notes": [["left", "throw each cancel: failed at 100 ms", "danger"]]},
                {"say": "So she looks up first: is Norman still there? Yes, so she goes on, and the slow inn has a bed.",
                 "mark": ["nor"], "move": [["no", "req", 1300], ["o2", "back", 4200, "back"]], "notes": [["right", "ask first: a price at 300 ms", "mint"]]},
                {"say": "In the code, a timer and a real cancel throw the same `CancellationException`. Call `ensureActive()`, and you know.",
                 "voice": "In the code, a timer and a real cancel throw the same cancellation exception. Call ensure active, and you know.",
                 "mark": ["opal"]},
                {"say": "But on some evenings, no inn answers.",
                 "mark": ["one"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "No inn answers, so Opal gives the last price, and she says it",
            "chips": ["`copy(stale = true)`", "An old price with a mark", "An old price that looks new"],
            "show": ["nor", "opal", "two", "three", "board"],
            "beats": [
                {"say": "All lines are dead tonight. A longer wait does not help Norman, and a sorry does not help him.",
                 "mark": ["nor"], "move": [["o2", "kill", 1200], ["o3", "kill", 1200]]},
                {"say": "On the wall is the last good price. She reads it to him, and she says: this one is old.",
                 "mark": ["board"], "move": [["ob", "back", 900, "back"], ["no", "back", 3000, "back"]], "notes": [["left", "STALE LISBON 12.41 eastgate", "sand"]]},
                {"say": "He knows that, so he can decide. If no old price is there, she says so.",
                 "mark": ["nor"]},
                {"say": "In the code, the wall is a cache. Only a live price goes on it, or an old one can live with no end.",
                 "mark": ["board"], "notes": [["right", "only a live price goes in", "mint"]]},
                {"say": "And what if he does not want to wait?",
                 "mark": ["nor"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "Norman goes home, and Opal tells all three inns",
            "chips": ["`scope.future { ... }`", "A cancel goes to each call", "Work that nobody reads"],
            "show": ["nor", "opal", "one", "two", "three"],
            "beats": [
                {"say": "A friend calls Norman: come to us. He waves, and he goes out into the snow.",
                 "mark": ["nor"], "move": [["no", "kill", 2400]]},
                {"say": "A bad office lets the three inns search on. They look in their books, and nobody listens.",
                 "mark": ["three"], "notes": [["left", "supplyAsync: 0 of 3 calls stop", "danger"]]},
                {"say": "Opal says never mind on each line, and the inns close their books at once.",
                 "mark": ["opal"], "move": [["o1", "kill", 600], ["o2", "kill", 600], ["o3", "kill", 600]], "notes": [["right", "scope.future: 3 of 3 calls stop", "mint"]]},
                {"say": "In the code, Norman has a future, and Opal is the coroutine behind it. With `scope.future`, his cancel goes down to each call.",
                 "voice": "In the code, Norman has a future, and Opal is the coroutine behind it. With future on the scope, his cancel goes down to each call.",
                 "mark": ["opal"]},
                {"say": "The next guests are in the office already.",
                 "mark": ["nor"]},
            ],
        },
        {   # chapter 7, part 7
            "part": 6,
            "title": "One guest has no bed, and the office stays open",
            "chips": ["`CoroutineScope(SupervisorJob())`", "A failure stays in one request", "A scope that is dead"],
            "show": ["nor", "opal", "one", "two", "three"],
            "beats": [
                {"say": "For one guest, Opal finds nothing. That is sad, but the 40 others still need her.",
                 "voice": "For one guest, Opal finds nothing. That is sad, but the forty others still need her.",
                 "mark": ["opal"]},
                {"say": "With a plain `Job`, the office closes at that moment. All the calls stop, and each later guest finds a dark room.",
                 "voice": "With a plain job, the office closes at that moment. All the calls stop, and each later guest finds a dark room.",
                 "mark": ["nor"], "move": [["o1", "kill", 2300], ["o2", "kill", 2300], ["o3", "kill", 2300]], "notes": [["left", "Job: 40 others cancelled", "danger"]]},
                {"say": "With a `SupervisorJob`, one sorry is one sorry. In the code, the office is the scope of the service.",
                 "voice": "With a supervisor job, one sorry is one sorry. In the code, the office is the scope of the service.",
                 "mark": ["opal"], "notes": [["right", "SupervisorJob: 40 others ok", "mint"]]},
                {"say": "Norman's friend had no bed, so he came back. Now he sleeps in a warm room, and Opal answers the next call.",
                 "mark": ["two"], "move": [["no", "req", 700], ["o2", "req", 2700]]},
                {"say": "In your code, which failure stops its neighbours?",
                 "mark": ["three"]},
            ],
        },
    ],
}
