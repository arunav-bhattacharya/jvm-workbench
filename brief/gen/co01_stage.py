"""The stage of lesson co-01: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place      Your kitchen, on the evening when you have guests for dinner.
  The people     Tom, who cooks alone, and Mia, who comes to help.
  The stake      Tom stands at each pot until it is ready, and your guests have no dinner.
  The search     One dish that pauses: who goes on with it, and how does that cook find the next step?
  The first fix  A time limit on the wait for the bread. It looks correct, and Tom still waits the full second.
  The turn       A wait that hears the cancel, and a call to the bakery: 114 ms.
  The return     The five pots again, and no person stands and waits. Where does a thread in your code stand at a pot?

A cook is a thread (Tom is worker-3 and Mia is worker-1), a pot is a coroutine, and the bookmark in the recipe book is the
continuation. The timer on the hob is the part that calls `resumeWith`. For the callback API, a telephone takes the place
of the hob: the bakery calls back. Each number in the text below is a number of the lesson text.

How code is said: `Thread.sleep` is "thread sleep", `resumeWith` is "resume with", `ThreadLocal` is "thread local",
`scaleRecipe` is "scale recipe", ms is "milliseconds".

The four things are the corners of a square on the floor, so each link is on one axis of the floor.
"""

POT, CUT, SAVE, NEXT = "pot", "cut", "save", "next"   # "mine" is the cook at work, "msg" is the call that resumes, "req" is an order

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen with one cook in front. A hob with pots and a red timer stands at the left, and a board with "
           "salad at the right. An open recipe book with a red bookmark stands at the back.",
    "legend": [["the cook at work", "mine"], ["the call that resumes", "msg"], ["an order", "req"], ["a cancel", "poison"]],
    "view": {"wide": [-350, -190, 700, 384], "phone": [-170, -200, 340, 434]},
    "slots": {
        "top": {"wide": [0, -170], "phone": [0, -182]},
        "left": {"wide": [-222, -92], "phone": [0, -151]},
        "right": {"wide": [222, -92], "phone": [0, 183]},
        "bl": {"wide": [-196, 108], "phone": [0, 152]},
        "br": {"wide": [196, 108], "phone": [0, 183]},
    },
    "things": {
        "book": {"kind": "RecipeBook", "at": [-7, 7], "phone": [-5, 5], "name": "Recipe", "tag": "over"},
        "hob": {"kind": "Hob", "at": [-7, -7], "phone": [-4, -4], "name": "Hob"},
        "phone": {"kind": "Telephone", "at": [-7, -7], "phone": [-4, -4], "name": "Bakery"},
        "salad": {"kind": "Cook", "at": [7, 7], "phone": [4, 4], "name": "Salad", "opts": {"person": False, "station": "board"}},
        "two": {"kind": "Cook", "at": [7, 7], "phone": [4, 4], "name": "Mia", "opts": {"station": "board", "skin": "deep", "hair": "#1f1a17", "face": "left"}},
        "cook": {"kind": "Chef", "at": [7, -7], "phone": [4, -4], "name": "Tom", "opts": {"skin": "light", "hair": "#5a3a24", "face": "left"}},
    },
    "links": {
        "pot": ["cook", "hob"],
        "cut": ["cook", "salad"],
        "save": ["hob", "book"],
        "next": ["book", "two", {"heads": "end", "variant": "dashed"}],
        "order": ["cook", "phone"],
        "call": ["phone", "book", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the guests wait, and Tom stands at the pots. delay frees the thread
            "part": 0,
            "title": "Tom leaves the pots to a timer, and all five take 239 ms",
            "chips": ["`delay(200)`", "The thread is free in the wait", "`Thread.sleep` holds the thread"],
            "show": ["book", "hob", "salad", "cook"],
            "set": {"hob": {"pots": ["boil", "boil", "boil", "boil", "boil"]}},
            "beats": [
                {"say": "Your guests come tonight, and Tom cooks alone. Five pots must simmer, each for 200 ms.",
                 "voice": "Your guests come tonight, and Tom cooks alone. Five pots must simmer, each for two hundred milliseconds.",
                 "mark": ["hob"]},
                {"say": "Tom stands at each pot until it is ready. That takes more than 1 second, and your guests wait.",
                 "voice": "Tom stands at each pot until it is ready. That takes more than one second, and your guests wait.",
                 "mark": ["cook"], "move": [[POT, "mine", 0], [POT, "mine", 1200], [POT, "mine", 2400], [POT, "mine", 3600]],
                 "notes": [["left", "Thread.sleep: 1,072 ms", "danger"]]},
                {"say": "So you give Tom a timer. Tom makes the salad, and all five pots are ready in 239 ms.",
                 "voice": "So you give Tom a timer. Tom makes the salad, and all five pots are ready in two hundred thirty-nine milliseconds.",
                 "mark": ["salad"], "set": {"hob": {"timer": "set"}, "salad": {"state": "work"}},
                 "move": [[POT, "mine", 0], [CUT, "mine", 1600]],
                 "notes": [["right", "delay: 239 ms", "mint"]]},
                {"say": "Tom is a thread, and each pot is a coroutine. `Thread.sleep` holds Tom, and `delay` lets Tom go.",
                 "voice": "Tom is a thread, and each pot is a coroutine. Thread sleep holds Tom, and delay lets Tom go.",
                 "mark": ["cook"],
                 "notes": [["bl", "a pot is a coroutine", "sand"], ["br", "Tom is a thread", "sand"]]},
                {"say": "But when the timer rings, must Tom come back to the pot?",
                 "mark": ["hob"], "set": {"hob": {"timer": "ring"}}},
            ],
        },
        {   # chapter 2, part 2: Mia helps: suspend chooses no thread
            "part": 1,
            "title": "Tom starts the dish, and Mia goes on with it",
            "chips": ["`suspend fun scaleRecipe`", "It runs on the caller's thread", "A `ThreadLocal` stays behind"],
            "show": ["book", "hob", "two", "cook"],
            "set": {"hob": {"pots": ["boil", "", "", "", "boil"]}},
            "beats": [
                {"say": "Mia comes to help, so your kitchen has two cooks. Tom is worker 3, and Mia is worker 1.",
                 "voice": "Mia comes to help, so your kitchen has two cooks. Tom is worker three, and Mia is worker one.",
                 "mark": ["two"],
                 "notes": [["bl", "Tom is worker-3", "sand"], ["br", "Mia is worker-1", "sand"]]},
                {"say": "Does the word `suspend` send a recipe to Mia? No, it only permits a pause.",
                 "voice": "Does the word suspend send a recipe to Mia? No, it only permits a pause.",
                 "mark": ["book"],
                 "notes": [["top", "suspend: this function can pause", "plain"]]},
                {"say": "A recipe with no pause stays with Tom from start to end.",
                 "mark": ["cook"], "dim": ["two"], "move": [[POT, "mine", 800]],
                 "notes": [["left", "scaleRecipe: no pause, one thread", "plain"]]},
                {"say": "Then a dish pauses for 20 ms, and Tom leaves. The timer rings, Mia is free, and Mia goes on.",
                 "voice": "Then a dish pauses for twenty milliseconds, and Tom leaves. The timer rings, Mia is free, and Mia goes on.",
                 "mark": ["two"], "set": {"hob": {"timer": "ring"}, "book": {"mark": "1"}},
                 "move": [[POT, "mine", 0], [NEXT, "mine", 5000]],
                 "notes": [["right", "dish 2: worker-3 -> worker-1", "plain"]]},
                {"say": "The note in the pocket of Tom stays with Tom: that is a `ThreadLocal`. So how does Mia find the next step?",
                 "voice": "The note in the pocket of Tom stays with Tom: that is a thread local. So how does Mia find the next step?",
                 "mark": ["cook"],
                 "notes": [["left", "ThreadLocal: a different value", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the bookmark: the state machine
            "part": 2,
            "title": "A bookmark in the recipe tells Mia the next step",
            "chips": ["`makeSauce(onions, continuation)`", "One `label` for the next state", "Alone, it does nothing"],
            "show": ["book", "hob", "two", "cook"],
            "set": {"hob": {"pots": ["boil"], "timer": "set"}},
            "beats": [
                {"say": "Before each pause, Tom puts a bookmark in the book. Mia opens the book there, and goes on.",
                 "mark": ["book"], "set": {"book": {"mark": "1"}}, "move": [[SAVE, "back", 600], [NEXT, "mine", 4600]],
                 "notes": [["top", "the bookmark is the continuation", "sand"]]},
                {"say": "Two pauses cut this sauce into three states. The bookmark has the number of the next one.",
                 "mark": ["hob"], "set": {"book": {"mark": "2"}}, "move": [[SAVE, "back", 5000]],
                 "notes": [["left", "two pauses, three states", "plain"], ["right", "label = 2", "mint"]]},
                {"say": "The bookmark is the continuation. The compiler writes it, with your local variables in it.",
                 "mark": ["book"]},
                {"say": "No cook waits with it. So 100,000 paused pots need about 32 MB.",
                 "voice": "No cook waits with it. So one hundred thousand paused pots need about thirty-two megabytes.",
                 "mark": ["hob"],
                 "notes": [["bl", "100,000 pauses: about 32 MB", "mint"]]},
                {"say": "But who calls Mia back? Here the timer does it, but your bread comes from a bakery with no timer.",
                 "mark": ["book"], "set": {"hob": {"timer": "ring"}}, "move": [[SAVE, "msg", 1600]],
                 "notes": [["bl", "the timer calls resumeWith", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the bread: a callback resumes the coroutine
            "part": 3,
            "title": "The bakery calls back, and that call opens the book again",
            "chips": ["`suspendCoroutine { cont -> }`", "The callback calls `resume`", "No `resume`: a wait with no end"],
            "show": ["book", "phone", "salad", "cook"],
            "beats": [
                {"say": "Tom orders the bread, and the bakery says: we call you back. Tom does not stand next to the telephone.",
                 "mark": ["phone"], "move": [["order", "req", 300]],
                 "notes": [["bl", "a library with a callback", "sand"]]},
                {"say": "Tom puts in the bookmark, and makes the salad. In the code, that is `suspendCoroutine`.",
                 "voice": "Tom puts in the bookmark, and makes the salad. In the code, that is suspend coroutine.",
                 "mark": ["salad"], "set": {"book": {"mark": "1"}, "salad": {"state": "work"}}, "move": [[CUT, "mine", 1000]],
                 "notes": [["top", "the coroutine is paused", "plain"]]},
                {"say": "One second later, the telephone rings. The callback calls `resume`, and Tom goes on with ticket 17.",
                 "voice": "One second later, the telephone rings. The callback calls resume, and Tom goes on with ticket seventeen.",
                 "mark": ["phone"], "set": {"phone": {"state": "ring"}}, "move": [["call", "msg", 2600]],
                 "notes": [["left", "got ticket 17: one sourdough", "mint"]]},
                {"say": "The bakery must call exactly one time. A second call throws an exception.",
                 "mark": ["book"], "set": {"phone": {"state": "down"}, "book": {"mark": ""}},
                 "notes": [["right", "IllegalStateException: Already resumed", "danger"]]},
                {"say": "And if the bakery never calls, Tom never cuts the bread. Your guests look at the clock, so you set a limit.",
                 "mark": ["book"], "set": {"book": {"mark": "1"}},
                 "notes": [["br", "no resume: no end", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: the limit that fails, the fix, and the first scene again
            "part": 4,
            "title": "The bakery hears the cancel, and Tom stops after 114 ms",
            "chips": ["`suspendCancellableCoroutine`", "A cancel ends the wait", "The bakery bakes for nobody"],
            "callout": ["next", "Rule", "Use `suspendCancellableCoroutine` for each callback wrapper, and pass the cancel to the library."],
            "show": ["book", "phone", "salad", "cook"],
            "set": {"book": {"mark": "1"}},
            "beats": [
                {"say": "You give Tom a limit of 100 ms for the bread. The bakery needs 1 second.",
                 "voice": "You give Tom a limit of one hundred milliseconds for the bread. The bakery needs one second.",
                 "mark": ["cook"], "move": [["order", "req", 600]],
                 "notes": [["bl", "withTimeout(100)", "plain"]]},
                {"say": "The limit looks correct, and it fails. Tom waited the full second, because the first wrapper does not hear a cancel.",
                 "mark": ["phone"], "set": {"phone": {"state": "ring"}}, "move": [["call", "msg", 2600]],
                 "notes": [["left", "suspendCoroutine: 1,016 ms", "danger"]]},
                {"say": "The cancellable wrapper hears it. Tom stops after 114 ms, and the bakery knows.",
                 "voice": "The cancellable wrapper hears it. Tom stops after one hundred fourteen milliseconds, and the bakery knows.",
                 "mark": ["phone"], "set": {"phone": {"state": "down"}, "book": {"mark": ""}}, "move": [["order", "poison", 4400]],
                 "notes": [["left", "cancellable: 114 ms", "mint"], ["bl", "invokeOnCancellation { cancel() }", "mint"]]},
                {"say": "So dinner is ready: five pots, one timer, and no cook who waits.",
                 "remove": ["phone"], "add": ["hob"], "mark": ["hob"],
                 "set": {"hob": {"pots": ["boil", "boil", "boil", "boil", "boil"], "timer": "ring"}, "salad": {"state": "work"}},
                 "notes": [["left", "five pots, and Tom is free", "mint"]]},
                {"say": "Now look at your own code. Where does a thread stand at a pot, and which wait does not hear a cancel?",
                 "mark": ["cook"],
                 "notes": [["bl", "a thread in a wait?", "sand"]]},
            ],
        },
    ],
}
