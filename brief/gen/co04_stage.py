"""The stage of lesson co-04: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place      Your kitchen, on a large evening, with many friends who help.
  The people     Emma, who cooks.
  The stake      The kitchen is full of helpers, and Emma waits for one free cutting board. The guests get no food.
  The search     Where does each helper stand, and what does the helper do there?
  The first fix  All helpers who wait go to one bench. It looks correct, and then one slow bakery takes the full bench.
  The turn       The bakery gets a bench of its own, with a limit. And each dish gets a note that goes with it.
  The return     Who works has a board, and who waits has a bench. Which call in your code stands at a cutting board and waits?

The counter with the cutting boards is `Dispatchers.Default`, and the bench is `Dispatchers.IO`. A blocking call is a
helper who looks at the front door. A dish is a coroutine, and the note on the dish is its context. In parts 3 and 4, a
second bench takes the place of the counter: it is a view with its own limit. The number on the round sign is the limit.
In part 6, Emma is the thread `main`. Each number in the text below is a number of the lesson text. The name "ana" in
part 6 is the value that the program of the lesson prints.

How code is said: `Dispatchers.Default` is "the default dispatcher", `Dispatchers.IO` is "the I O dispatcher",
`withContext` is "with context", `limitedParallelism` is "limited parallelism", `asContextElement` is "as context
element", ms is "milliseconds".

The four things are the corners of a square on the floor, so each link is on one axis of the floor.
"""

CPU, IO, WATCH, COME = "cpu", "io", "watch", "come"   # "req" is work, "back" is the result, "msg" is a delivery
ROW = lambda place, limit, p: {"place": place, "limit": limit, "people": [p, p, p]}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen. A counter with three cutting boards and three helpers stands at the left. A bench with three "
           "helpers stands at the right. The front door is at the back, and Emma, the cook, is in front.",
    "legend": [["a piece of work", "req"], ["its result", "back"], ["a delivery", "msg"]],
    "view": {"wide": [-350, -196, 700, 386], "phone": [-170, -214, 340, 440]},
    "slots": {
        "top": {"wide": [0, -176], "phone": [0, -196]},
        "left": {"wide": [-206, -96], "phone": [0, -165]},
        "right": {"wide": [206, -96], "phone": [0, 208]},
        "bl": {"wide": [-190, 104], "phone": [0, 146]},
        "br": {"wide": [190, 104], "phone": [0, 177]},
    },
    "things": {
        "door": {"kind": "FrontDoor", "at": [-7, 7], "phone": [-5, 5], "name": "Front door", "tag": "over"},
        "boards": {"kind": "HelperRow", "at": [-7, -7], "phone": [-4, -4], "name": "Default", "opts": ROW("boards", "12", "chop")},
        "view": {"kind": "HelperRow", "at": [-7, -7], "phone": [-4, -4], "name": "Bakery view", "opts": ROW("bench", "20", "")},
        "bench": {"kind": "HelperRow", "at": [7, 7], "phone": [4, 4], "name": "IO", "opts": ROW("bench", "64", "")},
        "parent": {"kind": "NotedDish", "at": [-7, 7], "phone": [-5, 5], "name": "Parent", "tag": "over", "opts": {"note": "soup"}},
        "dish": {"kind": "NotedDish", "at": [7, -7], "phone": [4, -4], "name": "Dish"},
        "note": {"kind": "NotedDish", "at": [7, 7], "phone": [4, 4], "name": "Dish"},
        "cook": {"kind": "Chef", "at": [7, -7], "phone": [4, -4], "name": "Emma", "opts": {"skin": "light", "hair": "#5a3a24", "face": "left"}},
    },
    "links": {
        "cpu": ["cook", "boards", {"heads": "both"}],
        "io": ["cook", "bench", {"heads": "both"}],
        "dv": ["cook", "view", {"heads": "both"}],
        "watch": ["door", "boards", {"variant": "dashed"}],
        "vcome": ["door", "view", {"variant": "dashed"}],
        "come": ["door", "bench", {"variant": "dashed"}],
        "pio": ["parent", "bench"],
        "pcpu": ["parent", "boards", {"variant": "dashed", "heads": "none"}],
        "dio": ["dish", "bench", {"heads": "both"}],
        "cn": ["cook", "note"],
    },
    "steps": [
        {   # chapter 1, part 1: who stands where: a dispatcher picks the thread
            "part": 0,
            "title": "Emma sends one step to the bench, and the answer comes back",
            "chips": ["`withContext(Dispatchers.IO)`", "One step moves, then it returns", "`Unconfined` changes its thread"],
            "show": ["door", "boards", "bench", "cook"],
            "set": {"boards": ROW("boards", "12", "idle"), "bench": ROW("bench", "64", "idle")},
            "beats": [
                {"say": "It is a large evening at your house, and many friends help Emma.",
                 "mark": ["cook"],
                 "notes": [["bl", "a helper is a thread", "sand"]]},
                {"say": "A helper who chops gets a cutting board, one for each core. That is `Dispatchers.Default`.",
                 "voice": "A helper who chops gets a cutting board, one for each core. That is the default dispatcher.",
                 "mark": ["boards"], "set": {"boards": ROW("boards", "12", "chop")},
                 "notes": [["left", "for calculations", "plain"]]},
                {"say": "A helper who waits for a delivery sits on the bench near the door. That is `Dispatchers.IO`.",
                 "voice": "A helper who waits for a delivery sits on the bench near the door. That is the I O dispatcher.",
                 "mark": ["bench"], "set": {"bench": ROW("bench", "64", "wait")},
                 "notes": [["right", "for blocking calls", "plain"]]},
                {"say": "Emma needs a recipe. `withContext` sends the slow read to the bench, and brings the answer back to Emma.",
                 "voice": "Emma needs a recipe. With context sends the slow read to the bench, and brings the answer back to Emma.",
                 "mark": ["cook"], "set": {"door": {"open": True, "parcel": True}}, "move": [[IO, "req", 1200], [COME, "msg", 2500], [IO, "back", 4300, "back"]],
                 "notes": [["br", "withContext(Dispatchers.IO)", "mint"]]},
                {"say": "The plan is good, and your guests are hungry. But your friends all like to stand at the boards.",
                 "mark": ["boards"]},
            ],
        },
        {   # chapter 2, part 2: the stake: the boards are full of people who wait. A blocking call on Default
            "part": 1,
            "title": "The helpers at the boards watch the door, and Emma waits",
            "chips": ["`Thread.sleep` on Default", "All 12 threads are blocked", "A small task waits 389 ms"],
            "callout": ["next", "Rule", "Put each blocking call in `withContext(Dispatchers.IO)`, inside the class that makes the call."],
            "show": ["door", "boards", "bench", "cook"],
            "set": {"boards": ROW("boards", "12", "")},
            "beats": [
                {"say": "Now 32 helpers wait for a delivery, and they take all 12 cutting boards.",
                 "voice": "Now thirty-two helpers wait for a delivery, and they take all twelve cutting boards.",
                 "mark": ["boards"], "set": {"boards": ROW("boards", "12", "wait")},
                 "notes": [["left", "32 calls of 200 ms", "plain"]]},
                {"say": "Each helper has a knife in the hand, and looks at the door. The kitchen is full, and nobody chops.",
                 "mark": ["boards"], "move": [["watch", "msg", 2200]],
                 "notes": [["bl", "all 12 threads are blocked", "danger"]]},
                {"say": "Emma has one small task, of one microsecond. She waits 389 ms for a board, and no error tells you why.",
                 "voice": "Emma has one small task, of one microsecond. "
                          "She waits three hundred eighty-nine milliseconds for a board, and no error tells you why.",
                 "mark": ["cook"],
                 "notes": [["br", "waited 389 ms", "danger"]]},
                {"say": "So you send the helpers to the bench, and now Emma waits 1 ms.",
                 "voice": "So you send the helpers to the bench, and now Emma waits one millisecond.",
                 "mark": ["bench"], "set": {"boards": ROW("boards", "12", ""), "bench": ROW("bench", "64", "wait")}, "move": [[CPU, "req", 1600], [CPU, "back", 2900, "back"]],
                 "notes": [["br", "waited 1 ms", "mint"], ["bl", "a free board", "mint"]]},
                {"say": "A thread that only waits uses no core. So one bench for all of them looks correct.",
                 "mark": ["bench"],
                 "notes": [["right", "64 waits use no core", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: one bench is not enough: a view gives the bakery its own limit
            "part": 2,
            "title": "The bakery gets its own bench, and Emma finds a place at once",
            "chips": ["`IO.limitedParallelism(20)`", "The bakery has its own limit", "One slow shop takes all places"],
            "show": ["door", "view", "bench", "cook"],
            "set": {"view": {"limit": "", "people": ["", "", ""]}},
            "beats": [
                {"say": "Then the bakery is slow, and 100 calls to it take all 64 places on the bench.",
                 "voice": "Then the bakery is slow, and one hundred calls to it take all sixty-four places on the bench.",
                 "mark": ["bench"], "set": {"bench": ROW("bench", "64", "wait")},
                 "notes": [["right", "100 bakery calls of 400 ms", "plain"]]},
                {"say": "Emma needs one place, to read the recipe book. She waits 325 ms, and she did nothing wrong.",
                 "voice": "Emma needs one place, to read the recipe book. She waits three hundred twenty-five milliseconds, and she did nothing wrong.",
                 "mark": ["cook"],
                 "notes": [["br", "waited 325 ms", "danger"]]},
                {"say": "So you give the bakery a bench of its own, with 20 places. In the code, that is `limitedParallelism`.",
                 "voice": "So you give the bakery a bench of its own, with twenty places. In the code, that is limited parallelism.",
                 "mark": ["view"], "set": {"view": ROW("bench", "20", "wait"), "bench": ROW("bench", "64", "")},
                 "notes": [["left", "a view: limitedParallelism(20)", "mint"]]},
                {"say": "Now Emma waits 2 ms. The bakery calls take 2,056 ms, and only the bakery waits for them.",
                 "voice": "Now Emma waits two milliseconds. The bakery calls take about two seconds, and only the bakery waits for them.",
                 "mark": ["cook"], "move": [[IO, "req", 0], [IO, "back", 1300, "back"]],
                 "notes": [["br", "waited 2 ms", "mint"], ["bl", "all 100 after 2,056 ms", "plain"]]},
                {"say": "If one bench helps so much, can you get more places for everybody?",
                 "mark": ["view"],
                 "notes": [["left", "20: the lines of the bakery", "sand"]]},
            ],
        },
        {   # chapter 4, part 4: more places: a view over IO adds its limit, a view over Default does not
            "part": 3,
            "title": "You can add a bench, but you cannot add a cutting board",
            "chips": ["`IO.limitedParallelism(400)`", "A view over IO adds places", "Over Default, the peak stays 12"],
            "show": ["door", "view", "bench", "cook"],
            "set": {"view": {"name": "View over IO"}},
            "beats": [
                {"say": "The bakery did not take places from the old bench. Its own bench is an extra one.",
                 "voice": "The bakery did not take places from the old bench. Its own bench is an extra one.",
                 "mark": ["view"],
                 "notes": [["left", "20 more, and not 20 of the 64", "plain"]]},
                {"say": "So you test 400 calls. The old bench needs 1,452 ms.",
                 "voice": "So you test four hundred calls. The old bench needs about one and a half seconds.",
                 "mark": ["bench"], "set": {"bench": ROW("bench", "64", "wait")}, "move": [[IO, "req", 300]],
                 "notes": [["right", "IO: 1,452 ms, peak 64", "plain"]]},
                {"say": "A new bench with 400 places takes them all at the same time: 251 ms.",
                 "voice": "A new bench with four hundred places takes them all at the same time: two hundred fifty-one milliseconds.",
                 "mark": ["view"], "set": {"view": ROW("bench", "400", "wait"), "bench": ROW("bench", "64", "")}, "move": [["dv", "req", 300]],
                 "notes": [["left", "view of 400: 251 ms, peak 400", "mint"]]},
                {"say": "Then you want 400 places at the cutting boards. You get 12, and almost seven seconds.",
                 "voice": "Then you want four hundred places at the cutting boards. You get twelve, and almost seven seconds.",
                 "remove": ["view"], "add": ["boards"], "set": {"boards": ROW("boards", "12", "wait")},
                 "mark": ["boards"],
                 "notes": [["left", "over Default: peak 12", "danger"], ["bl", "400 calls: 6,976 ms", "danger"]]},
                {"say": "You can buy a bench, but not a core. Now the helpers have their places, and the dishes start to move.",
                 "mark": ["boards"]},
            ],
        },
        {   # chapter 5, part 5: the dishes go from hand to hand: the note is the context
            "part": 4,
            "title": "A note on each dish gives its name, its station and its parent",
            "chips": ["`Dispatchers.IO + CoroutineName`", "The right side of `+` wins", "The `Job` is always a new one"],
            "show": ["parent", "boards", "bench", "dish"],
            "set": {"boards": ROW("boards", "12", "chop"), "bench": ROW("bench", "64", "wait")},
            "beats": [
                {"say": "Many dishes go from hand to hand, so Emma puts a note on each one.",
                 "mark": ["parent"]},
                {"say": "It has a name, a station and a place in the dinner. In the code, the note is the context.",
                 "mark": ["parent"],
                 "notes": [["top", "the note is the context", "sand"]]},
                {"say": "You join two notes with a plus, and the name on the right side wins. Soup plus salad is salad.",
                 "mark": ["dish"], "set": {"dish": {"note": "salad"}},
                 "notes": [["bl", "soup + salad = salad", "plain"], ["left", "the old note: still soup", "plain"]]},
                {"say": "A child copies the note of its parent, so it keeps the station. Only its `Job` is always new.",
                 "voice": "A child copies the note of its parent, so it keeps the station. Only its job is always new.",
                 "mark": ["dish"], "set": {"dish": {"name": "Child"}}, "move": [["pio", "req", 600], ["dio", "req", 2200]],
                 "notes": [["right", "child: Dispatchers.IO", "mint"], ["br", "child: its own Job", "plain"]]},
                {"say": "But Emma has the name of the guest in her pocket, and not on the note.",
                 "mark": ["dish"]},
            ],
        },
        {   # chapter 6, part 6: the pocket of Emma, and then the first scene again
            "part": 5,
            "title": "The name of the guest goes on the note, not in a pocket",
            "chips": ["`guest.asContextElement()`", "Each thread gets the value", "A plain `ThreadLocal`: `null`"],
            "show": ["door", "boards", "note", "cook"],
            "set": {"boards": ROW("boards", "12", "idle")},
            "beats": [
                {"say": "Emma is the thread `main`, and the pocket is a `ThreadLocal`. There, Emma can read the name.",
                 "voice": "Emma is the thread main, and the pocket is a thread local. There, Emma can read the name.",
                 "mark": ["cook"],
                 "notes": [["br", "main sees: ana", "plain"]]},
                {"say": "Then the dish goes to a cutting board. The helper there looks in a different pocket, and finds nothing.",
                 "mark": ["boards"], "set": {"boards": ROW("boards", "12", "chop")}, "move": [[CPU, "req", 400]],
                 "notes": [["left", "plain ThreadLocal: null", "danger"]]},
                {"say": "So Emma writes the name on the note, with `asContextElement`. Now each helper reads it.",
                 "voice": "So Emma writes the name on the note, with as context element. Now each helper reads it.",
                 "mark": ["note"], "set": {"note": {"note": "ana"}}, "move": [["cn", "req", 500]],
                 "notes": [["right", "asContextElement: ana", "mint"]]},
                {"say": "Your guests eat now. The helpers who chop have a board, and the helpers who wait have a bench.",
                 "remove": ["note"], "add": ["bench"], "set": {"bench": ROW("bench", "64", "wait")}, "mark": ["boards", "bench"],
                 "notes": [["left", "work: Default", "mint"], ["right", "wait: IO", "mint"], ["br", "the note goes with the dish", "mint"]]},
                {"say": "Look at your own code. Which call stands at a cutting board, and looks at the door?",
                 "mark": ["boards"],
                 "notes": [["bl", "a blocking call on Default?", "sand"]]},
            ],
        },
    ],
}
