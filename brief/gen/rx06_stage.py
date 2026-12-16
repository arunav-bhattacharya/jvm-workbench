"""The stage of lesson rx-06: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/rx06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your travel agency, with front desks that calculate and a back room with telephones.
  The people      Cathy, who takes the orders, and Zack, the coach of a school football team.
  The stake       the team plays the final tomorrow, in a city on the other side of the country, and it has no beds.
  The search      the old hotels answer only by telephone, and each call is slow. Who must wait on the line?
  The first fix   one order for the back room. One helper takes it, and he calls all the hotels one after the other.
  The turn        each call gets its own helper: one `subscribeOn` for each small `Mono`.
  The return      the team sleeps, and it plays in the morning. In your code, which thread waits on the line?

What each object is in code: Cathy is the thread that calls `subscribe`, the front desks are the scheduler `parallel`, the back room is the
scheduler `boundedElastic`, a telephone call is a blocking call, the timer is `Mono.delay`.
Each number in the text below is a number of the lesson text.

How code is said: `publishOn` is "publish on", `subscribeOn` is "subscribe on", `parallel` is a word, `boundedElastic` is "bounded elastic",
`flatMap` is "flat map", `block` is a word.

Zack, Cathy and the front desks stand on one line. The back room is at the upper right, and the timer is at the lower left.
"""

# "req" is an order, "ping" is a telephone call, "back" is an answer, "kill" is a refusal

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric travel agency. A group of young people stands at the counter of a clerk, with three front desks at the right. "
           "A back room with telephones is behind them, and a timer stands at the front.",
    "legend": [["an order", "req"], ["an answer", "back"], ["a refusal", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "zack": {"kind": "Crowd", "at": [-13, 0], "phone": [-8, 0], "name": "Zack's team"},
        "cathy": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Cathy", "opts": {"shirt": "pink", "skin": "light", "hair": "#8a4b2a", "bun": True}},
        "desks": {"kind": "DeskRow", "at": [13, 0], "phone": [8, 0], "name": "Front desks"},
        "room": {"kind": "PhoneRoom", "at": [0, 13], "phone": [0, 8], "name": "Back room", "tag": "over"},
        "timer": {"kind": "AlarmClock", "at": [0, -13], "phone": [0, -8], "name": "Timer"},
    },
    "links": {
        "zc": ["zack", "cathy"], "cd": ["cathy", "desks"], "cr": ["cathy", "room"], "tc": ["timer", "cathy"],
    },
    "steps": [
        {   # chapter 1, part 1: no scheduler
            "part": 0,
            "title": "Zack needs beds for his team, and Cathy does each step",
            "chips": ["`subscribe()`, no scheduler", "The thread of the last signal", "A timer changes the thread"],
            "show": ["zack", "cathy", "desks", "room", "timer"],
            "beats": [
                {"say": "Zack has a school football team, and tomorrow is the final. It is in a city far away, and they have no beds.",
                 "mark": ["zack"]},
                {"say": "He runs into your travel agency, and Cathy takes the order. She finds, she counts and she writes, all alone.",
                 "mark": ["cathy"], "move": [["zc", "req", 900]]},
                {"say": "In the code, Cathy is the thread that calls `subscribe`. With no scheduler, each step runs on it.",
                 "voice": "In the code, Cathy is the thread that calls subscribe. With no scheduler, each step runs on it.",
                 "mark": ["cathy"], "notes": [["left", "no scheduler: all steps on main", "plain"]]},
                {"say": "But when a timer rings, a person at a front desk does the next steps.",
                 "mark": ["timer", "desks"], "notes": [["right", "after a timer: on parallel-1", "plain"]]},
                {"say": "So who does the work? Can Cathy decide it?", "mark": ["cathy"]},
            ],
        },
        {   # chapter 2, part 2: publishOn and subscribeOn
            "part": 1,
            "title": "Two lines on the order form decide who does the work",
            "chips": ["`publishOn`, `subscribeOn`", "One for below, one for the start", "Two `subscribeOn` in one chain"],
            "show": ["zack", "cathy", "desks", "room", "timer"],
            "beats": [
                {"say": "She can, with two lines on the form. `publishOn` says: from here on, a different team does the work.",
                 "voice": "She can, with two lines on the form. Publish on says: from here on, a different team does the work.",
                 "mark": ["desks"], "move": [["cd", "req", 4000]], "notes": [["left", "publishOn: the steps below it", "plain"]]},
                {"say": "Cathy finds the hotels, and the front desks count the price. The steps before that line do not change.",
                 "mark": ["desks"]},
                {"say": "`subscribeOn` says who starts the work. It can stand on the last line of the form, and it still moves the start.",
                 "voice": "Subscribe on says who starts the work. It can stand on the last line of the form, and it still moves the start.",
                 "mark": ["room"], "set": {"room": {"calls": 1}}, "move": [["cr", "req", 1600]], "notes": [["right", "subscribeOn: the source", "plain"]]},
                {"say": "If a form has two of them, the one nearest to the start wins. So write only one.",
                 "mark": ["cathy"]},
                {"say": "Now the old hotels. They answer only by telephone.", "mark": ["room"]},
            ],
        },
        {   # chapter 3, part 3: parallel and boundedElastic
            "part": 2,
            "title": "The front desks wait on the line, and the timer is late",
            "chips": ["`parallel`, `boundedElastic`", "Calculate here, wait there", "A blocked front desk"],
            "callout": ["warn", "Careful", "Do not block a thread of `parallel`. The timers use it too."],
            "show": ["zack", "cathy", "desks", "room", "timer"],
            "beats": [
                {"say": "Cathy gives the calls to the front desks. Everybody there holds a telephone, and nobody calculates.",
                 "mark": ["desks"], "set": {"desks": {"phone": True}}, "move": [["cd", "req", 500]]},
                {"say": "Then the timer rings, and no hand is free. It told them that the last cheap beds go now.",
                 "mark": ["timer"], "set": {"timer": {"ring": True}}, "notes": [["left", "a timer of 10 ms came after 183 ms", "danger"]]},
                {"say": "In the code, the front desks are `parallel`: one thread for each core. They are for work that thinks.",
                 "voice": "In the code, the front desks are parallel: one thread for each core. They are for work that thinks.",
                 "mark": ["desks"]},
                {"say": "The back room is `boundedElastic`. It has many threads, and they are for work that waits.",
                 "voice": "The back room is bounded elastic. It has many threads, and they are for work that waits.",
                 "mark": ["room"], "set": {"room": {"calls": 4}, "desks": {"phone": False}, "timer": {"ring": False}}, "move": [["cr", "req", 700]], "notes": [["right", "12 threads here, and at most 120 there", "mint"]]},
                {"say": "So all the calls go to the back room, with one large form.", "mark": ["cathy"]},
            ],
        },
        {   # chapter 4, part 4: subscribeOn on each inner Mono. The first fix that fails, and the turn
            "part": 3,
            "title": "One form for all the hotels, and one helper calls them all",
            "chips": ["`fromCallable`, `subscribeOn`", "Each call has its own thread", "One `subscribeOn` on the outside"],
            "show": ["zack", "cathy", "desks", "room", "timer"],
            "beats": [
                {"say": "One helper takes the form. He calls the first hotel, waits, calls the second one, and waits again.",
                 "mark": ["room"], "set": {"room": {"calls": 1}}, "move": [["cr", "req", 400]]},
                {"say": "The other helpers drink tea, and Zack looks at the clock. It is as slow as before.",
                 "mark": ["zack"], "notes": [["left", "one for all: 8 calls in 845 ms", "danger"]]},
                {"say": "In the code, one `subscribeOn` on the outer `Flux` moves everything to one thread. `flatMap` gives no threads.",
                 "voice": "In the code, one subscribe on at the outer flux moves everything to one thread. Flat map gives no threads.",
                 "mark": ["room"]},
                {"say": "So Cathy writes a small form for each hotel. Now each call has its own helper.",
                 "mark": ["cathy", "room"], "set": {"room": {"calls": 4}}, "move": [["cr", "req", 600], ["cr", "req", 1200], ["cr", "req", 1800], ["cr", "req", 2400]], "notes": [["right", "one for each: 8 calls in 117 ms", "mint"]]},
                {"say": "And if a hotel has few lines, set a limit. What do the beds cost?",
                 "mark": ["zack"]},
            ],
        },
        {   # chapter 5, part 5: block() in a chain
            "part": 4,
            "title": "A front desk waits for the price, and the agency says no",
            "chips": ["`flatMap`, and not `block()`", "Continue when the answer arrives", "`block()` in a step of a chain"],
            "show": ["zack", "cathy", "desks", "room", "timer"],
            "set": {"room": {"calls": 1}},
            "beats": [
                {"say": "A front desk has the number of beds. Now the clerk wants to wait for the price.",
                 "mark": ["desks"]},
                {"say": "In the code, that is `block` in a step of the chain. On a front desk, Reactor refuses it with an exception.",
                 "voice": "In the code, that is block in a step of the chain. On a front desk, Reactor refuses it with an exception.",
                 "mark": ["desks"], "move": [["cd", "kill", 3600, "back"]], "notes": [["left", "block() on parallel: an exception", "danger"]]},
                {"say": "`flatMap` is the polite way. The clerk puts the paper down, and he takes it again when the price arrives.",
                 "voice": "Flat map is the polite way. The clerk puts the paper down, and he takes it again when the price arrives.",
                 "mark": ["desks"], "move": [["cr", "back", 3300, "back"], ["cd", "back", 4700]], "notes": [["right", "flatMap: the result comes, and no block", "mint"]]},
                {"say": "The check does not see each wait: a sleep or an old driver goes through.",
                 "mark": ["room"]},
                {"say": "Zack has his price. Then the phone rings: all the school teams need beds.", "mark": ["zack"]},
            ],
        },
        {   # chapter 6, part 6: virtual threads, and the return
            "part": 5,
            "title": "Helpers that cost almost nothing, and the same limit",
            "chips": ["A property for `boundedElastic`", "Virtual threads can wait cheaply", "The limit does not change"],
            "show": ["zack", "cathy", "desks", "room", "timer"],
            "set": {"room": {"calls": 4}},
            "beats": [
                {"say": "So Cathy wants more helpers, and she gets a new kind that costs almost nothing. In the code, they are virtual threads.",
                 "mark": ["room"], "set": {"room": {"light": True}}, "move": [["cr", "req", 500]]},
                {"say": "One property switches them on. But the evening is as slow as before.",
                 "mark": ["zack"], "notes": [["left", "120 at one time: 1032 ms", "danger"]]},
                {"say": "The door of the back room still has the old limit. She must make that one larger too.",
                 "mark": ["room"], "notes": [["right", "1,000 at one time: 186 ms", "mint"]]},
                {"say": "The hotels decide how large it is. If they have twenty lines, more helpers only wait.",
                 "mark": ["cathy"]},
                {"say": "The team sleeps, and in the morning it plays. In your code, which thread waits on the line?",
                 "mark": ["zack"], "move": [["zc", "back", 400, "back"]]},
            ],
        },
    ],
}
