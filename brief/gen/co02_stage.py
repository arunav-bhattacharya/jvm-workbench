"""The stage of lesson co-02: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place      Your kitchen, before a dinner, and the shops close soon.
  The people     Nora, who helps you, and later Max, a friend.
  The stake      The table is empty, the salad needs tomatoes, and Nora loses the time with the phone in her hand.
  The search     Three questions to three shops: where does the time go?
  The first fix  `async` for each question, with an `await` directly after it. It looks correct: 641 ms, and no gain.
  The turn       All three questions first, and then the answers: 309 ms. A scope keeps each question inside the function.
  The return     The table is set, and the tomatoes are there. Where does a question in your code wait for the one before it?

Where the fix stops: a dish to chop needs a cook of its own (a calculation), and `runBlocking` holds Nora at the phone.

Nora with the telephone is the thread, and each shop does its own work during the wait. The table is a course of the
dinner, the scope. In part 1, a rail with a ticket is the queue of the one thread. In part 4, three cutting boards take
the places of the three shops, because the picture breaks there: Nora has only two hands. Each number in the text below
is a number of the lesson text.

How code is said: `awaitAll` is "await all", `coroutineScope` is "coroutine scope", `runBlocking` is "run blocking",
`Dispatchers.Default` is "the default dispatcher", ms is "milliseconds".

Nora is in the middle. Each other thing is on one axis of the floor, so each link is a straight line.
"""

A, B, C, T, R = "sa", "sb", "sc", "st", "sr"     # "req" is a message, "back" is the answer, "mine" is work of the cook
TOMATO = {"sg": {"answer": True}, "sm": {"answer": True}, "sf": {"answer": True}}
BOARD = lambda **o: {"station": "board", "person": False, "face": "right", **o}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "Nora stands in the middle of an isometric floor, with a telephone. Three market stalls stand around Nora, and "
           "a dinner table stands at the right in front. Each has a link to Nora.",
    "legend": [["a question", "req"], ["an answer", "back"], ["work of a cook", "mine"]],
    "view": {"wide": [-350, -184, 700, 400], "phone": [-170, -190, 340, 440]},
    "slots": {
        "top": {"wide": [0, -164], "phone": [0, -172]},
        "low": {"wide": [0, 136], "phone": [0, 170]},
        "left": {"wide": [-262, 24], "phone": [0, -141]},
        "right": {"wide": [262, 24], "phone": [0, 201]},
    },
    "things": {
        "sg": {"kind": "Stall", "at": [-12, 0], "phone": [-8, 0], "name": "Greengrocer"},
        "sm": {"kind": "Stall", "at": [0, 12], "phone": [0, 8], "name": "Market", "opts": {"mat": "#4f8fd0"}},
        "sf": {"kind": "Stall", "at": [0, -12], "phone": [0, -8], "name": "Farm stand", "opts": {"mat": "#5fae52"}},
        "ba": {"kind": "Cook", "at": [-12, 0], "phone": [-9, 0], "name": "Dish 1", "opts": BOARD(skin="deep", hair="#1f1a17")},
        "bb": {"kind": "Cook", "at": [0, 12], "phone": [0, 9], "name": "Dish 2", "opts": BOARD(skin="light", hair="#a5632f", face="left")},
        "bc": {"kind": "Cook", "at": [0, -12], "phone": [0, -9], "name": "Dish 3", "opts": BOARD(skin="mid", hair="#2a211b")},
        "rail": {"kind": "Rail", "at": [0, -12], "phone": [0, -8], "name": "Queue", "opts": {"slots": 3}},
        "table": {"kind": "DinnerTable", "at": [12, 0], "phone": [8, 0], "name": "Table"},
        "two": {"kind": "Waiter", "at": [12, 0], "phone": [8, 0], "name": "Max", "opts": {"hold": "phone", "face": "left", "skin": "deep", "hair": "#1f1a17"}},
        "cook": {"kind": "Waiter", "at": [0, 0], "phone": [0, 0], "name": "Nora", "opts": {"hold": "phone", "face": "right", "skin": "light", "hair": "#5a3a24", "bun": True, "shirt": "green"}},
    },
    "links": {
        "sa": ["cook", "sg", {"heads": "both"}],
        "sb": ["cook", "sm", {"heads": "both"}],
        "sc": ["cook", "sf", {"heads": "both"}],
        "ka": ["cook", "ba"],
        "kb": ["cook", "bb"],
        "kc": ["cook", "bc"],
        "st": ["cook", "table"],
        "sr": ["cook", "rail", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: the empty table, and a ticket on the rail. launch returns a Job at once
            "part": 0,
            "title": "Nora gets a ticket for the table, and the table is still empty",
            "chips": ["`launch { setTable() }`", "A `Job` comes back at once", "A `Job` holds no value"],
            "show": ["cook", "rail", "table"],
            "beats": [
                {"say": "Tonight you give a dinner, and the time is short. The table is empty, and Nora makes the sauce.",
                 "mark": ["table"],
                 "notes": [["right", "Nora is the one thread", "sand"]]},
                {"say": "You put a ticket on the rail: set the table. That is `launch`, and you get a `Job` at once.",
                 "voice": "You put a ticket on the rail: set the table. That is launch, and you get a job at once.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["1"]}}, "move": [[R, "req", 600]],
                 "notes": [["low", "B: builders returned", "plain"]]},
                {"say": "The `Job` is active, and the table is still empty. Nora did not start.",
                 "voice": "The job is active, and the table is still empty. Nora did not start.",
                 "mark": ["table"],
                 "notes": [["left", "table.isActive=true", "plain"]]},
                {"say": "When Nora pauses, the ticket gets its turn. Only then the table gets its plates.",
                 "mark": ["table"], "set": {"rail": {"orders": []}, "table": {"plates": ["empty", "empty", "empty", "empty"]}},
                 "move": [[R, "req", 0, "back"], [T, "mine", 2600]],
                 "notes": [["low", "F: table: set", "mint"]]},
                {"say": "Now you need a price for tomatoes, and the shops close soon. A `Job` has no answer in it.",
                 "voice": "Now you need a price for tomatoes, and the shops close soon. A job has no answer in it.",
                 "mark": ["cook"],
                 "notes": [["left", "a Job holds no value", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: three questions, the first fix that fails, and the turn. async returns a Deferred
            "part": 1,
            "title": "Nora asks all three shops first: 309 ms, and not 645 ms",
            "chips": ["`async { }`, then `awaitAll()`", "The waits overlap", "An `await` too early"],
            "callout": ["next", "Rule", "Start each `async` before you await the first one."],
            "show": ["cook", "sg", "sm", "sf"],
            "beats": [
                {"say": "Nora asks one shop, waits for the answer, and asks the next one. Three shops take 645 ms.",
                 "voice": "Nora asks one shop, waits for the answer, and asks the next one. Three shops take six hundred forty-five milliseconds.",
                 "mark": ["cook"], "move": [[A, "req", 0], [A, "back", 1200, "back"], [B, "req", 2400], [B, "back", 3600, "back"], [C, "req", 4800], [C, "back", 6000, "back"]],
                 "notes": [["top", "one after the other: 645 ms", "danger"]]},
                {"say": "So you put each question in an `async`. Nora still awaits each answer, and the time is 641 ms.",
                 "voice": "So you put each question in an async. Nora still awaits each answer, and the time is six hundred forty-one milliseconds.",
                 "mark": ["cook"], "move": [[A, "req", 0], [A, "back", 1200, "back"], [B, "req", 2400], [B, "back", 3600, "back"], [C, "req", 4800], [C, "back", 6000, "back"]],
                 "notes": [["top", "async { }.await(): 641 ms", "danger"]]},
                {"say": "The fix is the order. Nora sends all three questions first, and only then looks at the phone.",
                 "mark": ["cook"], "move": [[A, "req", 1400], [B, "req", 1800], [C, "req", 2200]],
                 "notes": [["low", "three times async", "plain"]]},
                {"say": "`awaitAll` has the three answers after 309 ms, the time of the slowest answer.",
                 "voice": "Await all has the three answers after three hundred nine milliseconds, the time of the slowest answer.",
                 "mark": ["sg"], "set": TOMATO, "move": [[B, "back", 0, "back"], [C, "back", 900, "back"], [A, "back", 1800, "back"]],
                 "notes": [["low", "then awaitAll: 309 ms", "mint"]]},
                {"say": "Nora is fast now. But what if she goes home before the answers come?",
                 "mark": ["cook"]},
            ],
        },
        {   # chapter 3, part 3: the open questions, and the rule of the course. coroutineScope waits for each child
            "part": 2,
            "title": "The course waits for each shop, so no question stays open",
            "chips": ["`coroutineScope { }`", "It waits for each child", "One failure stops the others"],
            "show": ["cook", "sg", "sm", "sf", "table"],
            "beats": [
                {"say": "Nora sends the three questions, and says after 1 ms: done.",
                 "voice": "Nora sends the three questions, and says after one millisecond: done.",
                 "mark": ["cook"], "move": [[A, "req", 300], [B, "req", 600], [C, "req", 900]],
                 "notes": [["low", "returned after 1 ms, with work open", "danger"]]},
                {"say": "But not one shop gave its answer. Who reads the answers now?",
                 "mark": ["table"]},
                {"say": "So you make a rule: a course goes out when each part of it is ready. That is `coroutineScope`, after 313 ms.",
                 "voice": "So you make a rule: a course goes out when each part of it is ready. "
                          "That is coroutine scope, after three hundred thirteen milliseconds.",
                 "mark": ["table"], "set": {**TOMATO, "table": {"plates": ["full", "full", "full"]}}, "move": [[T, "back", 2200]],
                 "notes": [["low", "returned after 313 ms, all done", "mint"]]},
                {"say": "And if the market is closed? The scope cancels the other questions, and you get the exception.",
                 "mark": ["sm"], "set": {"sm": {"answer": False, "closed": True}, "sg": {"answer": False}, "sf": {"answer": False}, "table": {"plates": []}},
                 "move": [[B, "poison", 0, "back"], [A, "poison", 2400], [C, "poison", 2400]],
                 "notes": [["low", "the market is closed", "danger"], ["left", "cancelled", "danger"]]},
                {"say": "Now Nora can do three things at the same time, you think. So you give her three dishes to chop.",
                 "mark": ["cook"]},
            ],
        },
        {   # chapter 4, part 4: where the fix stops: a calculation needs a thread
            "part": 3,
            "title": "Nora has two hands, so three dishes need more cooks",
            "chips": ["`async(Dispatchers.Default)`", "Each calculation has a thread", "`async` on one thread: no gain"],
            "show": ["cook", "ba", "bb", "bc"],
            "beats": [
                {"say": "Nora starts each dish with `async`, as before. But they took 627 ms, and nothing is faster.",
                 "voice": "Nora starts each dish with async, as before. But they took six hundred twenty-seven milliseconds, and nothing is faster.",
                 "mark": ["cook"], "set": {"ba": {"state": "work"}}, "move": [["ka", "mine", 0], ["kb", "mine", 2400], ["kc", "mine", 4800]],
                 "notes": [["low", "one thread: 627 ms", "danger"]]},
                {"say": "A shop works while Nora waits. A cutting board does not.",
                 "mark": ["ba"],
                 "notes": [["top", "now the work is a calculation", "sand"]]},
                {"say": "Chopping has no pause in it. So dish 2 cannot start before dish 1 is done.",
                 "voice": "Chopping has no pause in it. So dish two cannot start before dish one is done.",
                 "mark": ["bb"],
                 "notes": [["left", "it never pauses", "plain"]]},
                {"say": "So you call three friends, and each dish has its own cook: 304 ms. That is `Dispatchers.Default`.",
                 "voice": "So you call three friends, and each dish has its own cook: three hundred four milliseconds. That is the default dispatcher.",
                 "mark": ["ba", "bb"], "set": {"ba": {"person": True, "state": "work"}, "bb": {"person": True, "state": "work"}, "bc": {"person": True, "state": "work"}},
                 "notes": [["low", "three threads: 304 ms", "mint"]]},
                {"say": "Ask about each call: does it wait, or does it calculate? One friend, Max, stays and helps Nora with the phone.",
                 "mark": ["cook"],
                 "notes": [["right", "wait, or calculate?", "sand"]]},
            ],
        },
        {   # chapter 5, part 5: runBlocking holds Nora and Max, and then the first scene again
            "part": 4,
            "title": "`runBlocking` holds Nora and Max at the phone: 859 ms",
            "chips": ["`runBlocking { delay(200) }`", "It holds the thread", "A cancel does not reach it"],
            "show": ["cook", "two", "sg", "sm", "sf"],
            "beats": [
                {"say": "Nora and Max have eight questions of 200 ms. They are free in each wait: 227 ms.",
                 "voice": "Nora and Max have eight questions of two hundred milliseconds. They are free in each wait: two hundred twenty-seven milliseconds.",
                 "mark": ["cook", "two"], "move": [[A, "req", 0], [B, "req", 300], [C, "req", 600], [A, "back", 2000, "back"], [B, "back", 2300, "back"], [C, "back", 2600, "back"]],
                 "notes": [["low", "delay: 227 ms", "mint"]]},
                {"say": "Then somebody puts `runBlocking` in the function. Now each holds the phone until it answers: 859 ms.",
                 "voice": "Then somebody puts run blocking in the function. Now each holds the phone until it answers: eight hundred fifty-nine milliseconds.",
                 "mark": ["cook", "two"], "move": [[A, "req", 2600]],
                 "notes": [["low", "runBlocking inside: 859 ms", "danger"]]},
                {"say": "You call stop after 50 ms, and nobody hears you.",
                 "voice": "You call stop after fifty milliseconds, and nobody hears you.",
                 "mark": ["cook"],
                 "notes": [["left", "deaf to a cancel", "danger"]]},
                {"say": "So keep it at the front door, in `main` and in tests. Inside the kitchen, use `coroutineScope`.",
                 "voice": "So keep it at the front door, in main and in tests. Inside the kitchen, use coroutine scope.",
                 "mark": ["cook"],
                 "notes": [["top", "suspend code: use coroutineScope", "mint"]]},
                {"say": "The table is set, and the tomatoes are on it. In your code, which question waits for the answer before it?",
                 "remove": ["two"], "add": ["table"], "set": {"table": {"plates": ["full", "full", "full", "full"]}, **TOMATO}, "mark": ["table"],
                 "notes": [["low", "first all questions, then the answers", "mint"]]},
            ],
        },
    ],
}
