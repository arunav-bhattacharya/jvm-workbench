"""The stage of lesson rx-05: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/rx05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the printing house of your town's newspaper, in the night.
  The people      Monty, who prints the paper, and Elena, who drives it to the houses.
  The stake       a storm comes in the morning. The families must read it before the children walk to school.
  The search      the press stops, and then the paper roll is empty. How does Monty get a new roll in time?
  The first fix   he tries again at once, many times, and he hears the same old message each time.
  The turn        a new call for each try, a longer wait between the tries, and a limit for the silence.
  The return      Elena drives, and the children stay at home. In your code, which call can stay silent for ever?

What each object is in code: the pages are the items, Monty is your chain, the press is the function in `map`, a torn sheet is an error,
the paper store is a service on a different computer, Elena is the subscriber who waits.
Each number in the text below is a number of the lesson text.

How code is said: `onErrorResume` is "on error resume", `retry` is a word, `defer` is a word, `backoff` is a word, `timeout` is a word.

The pages, Monty and Elena stand on one line. The paper store is at the upper right, and the press is at the lower left.
"""

# "req" is a page or a roll, "ping" is a telephone call, "kill" is an error, "mine" is a finished newspaper

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric printing house in the night. A man at a desk with a telephone stands between a pile of pages and a driver. "
           "A store with paper rolls is at the back, and a newspaper press is at the front.",
    "legend": [["a page or a paper roll", "req"], ["a telephone call", "ping"], ["an error", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "pages": {"kind": "PictureStack", "at": [-13, 0], "phone": [-8, 0], "name": "Pages", "tag": "over"},
        "monty": {"kind": "CallDesk", "at": [0, 0], "phone": [0, 0], "name": "Monty", "opts": {"shirt": "blue", "skin": "light", "hair": "#8d8790", "glasses": True}},
        "elena": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Elena", "opts": {"shirt": "pink", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "store": {"kind": "PaperStore", "at": [0, 13], "phone": [0, 8], "name": "Paper store", "tag": "over"},
        "press": {"kind": "PrintPress", "at": [0, -13], "phone": [0, -8], "name": "Press", "opts": {"run": True}},
    },
    "links": {
        "pm": ["pages", "monty"], "mp": ["monty", "press"], "me": ["monty", "elena"], "ms": ["monty", "store"],
    },
    "steps": [
        {   # chapter 1, part 1: an error ends the stream
            "part": 0,
            "title": "A storm comes in the morning, and the press stops",
            "chips": ["`.onErrorResume { backup }`", "An error ends the stream", "The good pages after the bad one"],
            "show": ["pages", "monty", "elena", "store", "press"],
            "beats": [
                {"say": "It is night in your printing house, and a storm comes in the morning. The families must read it before the children walk to school.",
                 "mark": ["monty"]},
                {"say": "Monty gives the pages to the press, one by one. Elena waits to drive the newspapers out.",
                 "mark": ["elena"], "move": [["pm", "req", 500], ["mp", "req", 1700], ["pm", "req", 2400], ["mp", "req", 3600]]},
                {"say": "Then one bad page tears, and the press stops. The good pages behind it do not print.",
                 "mark": ["press"], "set": {"press": {"run": False, "stop": True}}, "move": [["mp", "kill", 900, "back"]], "notes": [["left", "8, 4, error: no result for the 4", "danger"]]},
                {"say": "In the code, an error ends the stream. With `onErrorResume`, Monty can put a backup behind it, but he cannot continue it.",
                 "voice": "In the code, an error ends the stream. With on error resume, Monty can put a backup behind it, but he cannot continue it.",
                 "mark": ["monty"], "notes": [["right", "8, 4, 100, 200: the backup came", "mint"]]},
                {"say": "And he needs all the good pages.", "mark": ["pages"]},
            ],
        },
        {   # chapter 2, part 2: skip a bad item
            "part": 1,
            "title": "Each page gets its own plate, and one bad page is alone",
            "chips": ["`.concatMap { Mono... }`", "The error ends one small stream", "One handler for the full stream"],
            "show": ["pages", "monty", "elena", "store", "press"],
            "set": {"press": {"run": False, "stop": True}},
            "beats": [
                {"say": "So Monty gives each page its own plate. When a page tears, he throws away that plate, and the press goes on.",
                 "mark": ["press"], "set": {"press": {"run": True, "stop": False}}, "move": [["mp", "req", 900], ["mp", "kill", 3500, "back"], ["mp", "req", 5200]]},
                {"say": "In the code, the plate is a small `Mono` for one item. The error ends only that one.",
                 "voice": "In the code, the plate is a small mono for one item. The error ends only that one.",
                 "mark": ["press"]},
                {"say": "With one handler for the full stream, one bad line also took all the good lines after it.",
                 "mark": ["pages"], "notes": [["left", "one handler: 5,688 good lines lost", "danger"]]},
                {"say": "With a handler for each line, only the bad one is missing. Write it on a list for a person.",
                 "mark": ["monty"], "notes": [["right", "a handler for each: 9999 results", "mint"]]},
                {"say": "The pages come out. Then the paper roll is empty.",
                 "mark": ["press"], "set": {"press": {"run": False, "roll": False}}},
            ],
        },
        {   # chapter 3, part 3: a retry subscribes again. The first fix that fails
            "part": 2,
            "title": "Monty tries again, and he hears the same old message",
            "chips": ["`Mono.defer { call() }`", "A retry subscribes again", "A stored answer to each retry"],
            "callout": ["warn", "Careful", "Put the call in `Mono.defer` before you retry it."],
            "show": ["pages", "monty", "elena", "store", "press"],
            "set": {"press": {"run": False, "roll": False}},
            "beats": [
                {"say": "Monty calls the paper store in the next town. A machine answers: we are busy, try again.",
                 "mark": ["store"], "move": [["ms", "ping", 400], ["ms", "kill", 2600, "back"]]},
                {"say": "He tries again, and again, and again. But he only plays the recorded message, and he never dials the number.",
                 "mark": ["monty"], "notes": [["left", "4 tries, and only 1 call", "danger"]]},
                {"say": "In the code, `retry` subscribes to the same `Mono` again. That one already holds its answer.",
                 "voice": "In the code, retry subscribes to the same mono again. That one already holds its answer.",
                 "mark": ["monty"]},
                {"say": "`Mono.defer` makes a new call for each try. So the third call gets a yes.",
                 "voice": "Mono defer makes a new call for each try. So the third call gets a yes.",
                 "mark": ["store"], "move": [["ms", "ping", 600], ["ms", "ping", 2000], ["ms", "ping", 3400], ["ms", "req", 4600, "back"]], "notes": [["right", "defer: call 3 is CONFIRMED", "mint"]]},
                {"say": "But every printing house in the country calls at the same second, and the store cannot breathe.",
                 "mark": ["store"]},
            ],
        },
        {   # chapter 4, part 4: backoff
            "part": 3,
            "title": "A longer wait before each new call",
            "chips": ["`Retry.backoff(3, 100 ms)`", "Each wait is two times as long", "A retry after a clear no"],
            "show": ["pages", "monty", "elena", "store", "press"],
            "set": {"press": {"run": False, "roll": False}},
            "beats": [
                {"say": "So Monty waits before he calls again. After each busy answer, he waits two times as long.",
                 "mark": ["monty"], "move": [["ms", "ping", 500], ["ms", "ping", 2000], ["ms", "ping", 5000]], "notes": [["left", "waits of 50, 100 and 200 ms", "plain"]]},
                {"say": "In the code, this is `backoff`. The store gets time to breathe, and time is what it needs.",
                 "voice": "In the code, this is backoff. The store gets time to breathe, and time is what it needs.",
                 "mark": ["store"]},
                {"say": "Each wait also gets a small random part. If not, all the printing houses wait, and then they call together again.",
                 "mark": ["store"], "notes": [["right", "jitter: at most 50% of the wait", "mint"]]},
                {"say": "And when the store says: we have no such paper, Monty stops. A new call does not change a clear no.",
                 "mark": ["monty"], "move": [["ms", "kill", 900, "back"]]},
                {"say": "On the last try, he hears nothing. No yes, no busy, only music.", "mark": ["monty"], "set": {"store": {"shut": True}}},
            ],
        },
        {   # chapter 5, part 5: a timeout
            "part": 4,
            "title": "Only music on the line, and Elena looks at the clock",
            "chips": ["`.timeout(100.milliseconds)`", "Silence becomes an error", "A wait with no end"],
            "show": ["pages", "monty", "elena", "store", "press"],
            "set": {"press": {"run": False, "roll": False}, "store": {"shut": True}},
            "beats": [
                {"say": "The music plays and plays. Elena looks at the clock, and Monty waits.",
                 "mark": ["elena"], "move": [["ms", "ping", 500]], "notes": [["left", "no timeout: still in call 1", "danger"]]},
                {"say": "In the code, a retry starts after an error. Silence is no error, so no retry starts.",
                 "mark": ["store"]},
                {"say": "So Monty sets a limit for the wait. With `timeout`, he puts the telephone down, and the silence becomes an error.",
                 "voice": "So Monty sets a limit for the wait. With timeout, he puts the telephone down, and the silence becomes an error.",
                 "mark": ["monty"], "move": [["ms", "kill", 3900, "back"]], "notes": [["right", "timeout: the wait ends after 100 ms", "mint"]]},
                {"say": "But be careful: he stopped the wait, and the store did not say no. Perhaps the roll is already coming.",
                 "mark": ["store"]},
                {"say": "So each call gives the same order number. How many calls fit before the van must go?", "mark": ["elena"]},
            ],
        },
        {   # chapter 6, part 6: the place of the timeout, and the return
            "part": 5,
            "title": "One limit for each call, and one for the full night",
            "chips": ["`timeout`, `retryWhen`, `timeout`", "A limit for each attempt", "One silent call takes all the time"],
            "show": ["pages", "monty", "elena", "store", "press"],
            "set": {"press": {"run": False, "roll": False}, "store": {"shut": True}},
            "beats": [
                {"say": "With only one limit for the full night, the first silent call takes all of it. No second call starts.",
                 "mark": ["monty"], "notes": [["left", "one limit of 500 ms: 1 call", "danger"]]},
                {"say": "So Monty sets two limits: a short one for each call, and a long one for all the calls together.",
                 "mark": ["monty"], "set": {"store": {"shut": False}}, "move": [["ms", "ping", 900], ["ms", "ping", 3300]], "notes": [["right", "a limit for each call: 2 calls, a yes", "mint"]]},
                {"say": "The second call gets a yes, and a new roll arrives. The press runs.",
                 "mark": ["press"], "set": {"press": {"run": True, "roll": True}}, "move": [["ms", "req", 400, "back"], ["mp", "req", 2000]]},
                {"say": "And if no call gets an answer, be honest: the result is not known yet.",
                 "mark": ["store"]},
                {"say": "Elena drives, the families read, and the children stay at home. In your code, which call can stay silent for ever?",
                 "mark": ["elena"], "move": [["me", "req", 300]]},
            ],
        },
    ],
}
