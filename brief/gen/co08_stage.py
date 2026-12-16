"""The stage of lesson co-08: one story in eight chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co08.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       a beach on a hot day, with a flag, a horn and a storm far out on the sea.
  The people      Tina, the lifeguard, and Chris, who copies the flag to the board at the car park. You lead the beach.
  The stake       the storm comes, and each swimmer must hear the call and come out of the water.
  The search      how do you tell many people what is true now, and how do you tell them that something occurs?
  The first fix   the flag for everything. It works for the weather, but two calls for lost children do not get to Chris.
  The turn        the flag is for the state, and the horn is for the event, with room for a busy listener.
  The return      the storm is here: a red flag, one horn, and a correct count of the people. Which event in your code is in a state?

What each object is in code: the flag is a `StateFlow`, the horn is a `SharedFlow`, Chris and the swimmers are collectors, the wind
meter is a cold flow, the box at the mast is the read-only type, and the count is a `MutableStateFlow`. Each number in the text
below is a number of the lesson text.

How code is said: `StateFlow` is "state flow", `SharedFlow` is "shared flow", `tryEmit` is "try emit", `emit` is "emit",
`stateIn` is "state in", `WhileSubscribed` is "while subscribed", `asStateFlow()` is "as state flow", `update` is "update",
`compareAndSet` is "compare and set", ms is "milliseconds".

The flag (and later the horn or the wind meter) is in the middle, and the people who read it stand round it.
"""

# "req" is a new value, "msg" is an event, "kill" is a lost value, "ping" is a look at the value

TINA = {"shirt": "orange", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "right"}
CHRIS = {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "left", "sign": "Parking"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric beach. A flag on a mast stands in the middle. Tina, the lifeguard, stands behind it, swimmers stand at the lower "
           "left, and Chris stands behind his desk at the lower right.",
    "legend": [["a new value", "req"], ["an event", "msg"], ["a look at the value", "ping"], ["a lost value", "kill"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {
        "left": {"wide": [-196, -170], "phone": [0, -178]},
        "right": {"wide": [196, -170], "phone": [0, -147]},
        "low": {"wide": [0, 190], "phone": [0, 176]},
    },
    "things": {
        "flag": {"kind": "BeachFlag", "at": [0, 0], "phone": [0, 0], "name": "Flag"},
        "tina": {"kind": "Visitor", "at": [-13, 0], "phone": [-8, 0], "name": "Tina", "tag": "over", "opts": dict(TINA, cap="#e5534b")},
        "swim": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Swimmers", "opts": {"people": 5, "face": "right"}},
        "chris": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "name": "Chris", "opts": CHRIS},
        "chrisp": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Chris", "opts": {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "left"}},
        "horn": {"kind": "Horn", "at": [0, 0], "phone": [0, 0], "name": "Horn"},
        "late": {"kind": "Visitor", "at": [0, 13], "phone": [0, 8], "name": "Late guest", "tag": "over", "opts": {"shirt": "green", "skin": "deep", "hair": "#1f1a17", "face": "left"}},
        "wind": {"kind": "Gauge", "at": [0, 0], "phone": [0, 0], "name": "Wind meter", "opts": {"value": .4}},
        "s1": {"kind": "BidBoard", "at": [0, -13], "phone": [0, -8], "name": "Screen 1", "tag": "over", "opts": {"value": "180"}},
        "s2": {"kind": "BidBoard", "at": [13, 0], "phone": [8, 0], "name": "Screen 2", "tag": "over", "opts": {"value": "180"}},
        "boy": {"kind": "Visitor", "at": [0, 13], "phone": [0, 8], "name": "A boy", "tag": "over", "opts": {"shirt": "green", "skin": "light", "hair": "#e0b050", "face": "left"}},
        "count": {"kind": "BidBoard", "at": [0, 0], "phone": [0, 0], "name": "In the water", "opts": {"value": "41"}},
        "tina2": {"kind": "ServiceDesk", "at": [0, -13], "phone": [0, -8], "name": "Tina", "opts": dict(TINA, sign="Gate A")},
        "chris2": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "name": "Chris", "opts": dict(CHRIS, sign="Gate B")},
    },
    "links": {
        "tf": ["tina", "flag"], "fs": ["flag", "swim", {"variant": "dashed"}], "fc": ["flag", "chris", {"variant": "dashed"}],
        "fl": ["flag", "late", {"variant": "dashed"}], "fb": ["boy", "flag"],
        "hp": ["horn", "chrisp"], "th": ["tina", "horn"], "hs": ["horn", "swim"], "hc": ["horn", "chris"], "hl": ["horn", "late"],
        "w1": ["wind", "s1"], "w2": ["wind", "s2"],
        "c1": ["tina2", "count"], "c2": ["chris2", "count"],
    },
    "steps": [
        {   # chapter 1, part 1: StateFlow
            "part": 0,
            "title": "The flag shows the sea of now to each person who looks",
            "chips": ["`MutableStateFlow(\"tomato\")`", "A value at each point in time", "`collect` does not return"],
            "show": ["flag", "tina", "chrisp"],
            "set": {"flag": {"color": "green"}},
            "beats": [
                {"say": "It is a hot day, and you lead the beach. Far out on the sea, a storm grows.",
                 "mark": ["flag"]},
                {"say": "Tina, the lifeguard, pulls up a green flag, and then a yellow one. No guest is there to look, but the flag is up.",
                 "mark": ["tina"], "set": {"flag": {"color": "yellow"}}, "move": [["tf", "req", 1600], ["tf", "req", 3000]],
                 "notes": [["left", "two changes, no collector", "plain"]]},
                {"say": "Then the swimmers come. They see yellow first, and not the old green.",
                 "mark": ["swim"], "remove": ["chrisp"], "add": ["swim", "chris"], "move": [["fs", "ping", 1800]],
                 "notes": [["low", "first the value of now, then each change", "mint"]]},
                {"say": "In the code, the flag is a `StateFlow`. It has one value at each point in time, and no history.",
                 "voice": "In the code, the flag is a state flow. It has one value at each point in time, and no history.",
                 "mark": ["flag"]},
                {"say": "It works so well that you want to use the flag for everything.", "mark": ["tina"]},
            ],
        },
        {   # chapter 2, part 2: conflation, the first fix that fails
            "part": 1,
            "title": "Three flags in a minute, and Chris sees only the last one",
            "chips": ["`board.value = Menu(\"onion\")`", "A slow reader gets the newest", "An event is lost with no sign"],
            "show": ["flag", "tina", "swim", "chris"],
            "beats": [
                {"say": "So you say: a blue flag means a lost child. Chris copies each flag to the board at the car park.",
                 "mark": ["chris"], "set": {"flag": {"color": "blue"}}, "move": [["fc", "req", 3000]],
                 "notes": [["right", "100 ms for one copy", "plain"]]},
                {"say": "Then three flags go up, one after the other. Chris looks up from his board, and sees only the last one.",
                 "mark": ["flag"], "set": {"flag": {"color": "yellow"}}, "move": [["tf", "req", 400], ["tf", "req", 1100], ["tf", "req", 1800], ["fc", "req", 5200]],
                 "notes": [["low", "2 values are lost, the last is there", "danger"]]},
                {"say": "Tina pulls up the same flag again. For Chris, that is no news.",
                 "mark": ["tina"],
                 "notes": [["left", "an equal value: no change", "plain"]]},
                {"say": "For the weather, that is good. But two lost children wait, and nobody at the car park knows it.",
                 "mark": ["chris"]},
                {"say": "So a flag is the wrong tool for something that occurs. You need a sound.", "mark": ["tina"]},
            ],
        },
        {   # chapter 3, part 3: SharedFlow
            "part": 2,
            "title": "The horn calls each person who is on the beach now",
            "chips": ["`MutableSharedFlow<String>()`", "Each listener of now gets it", "No listener: the event is gone"],
            "callout": ["next", "Rule", "Use `StateFlow` for state, and `SharedFlow` for events."],
            "show": ["horn", "tina", "swim", "chris"],
            "beats": [
                {"say": "You put a horn on a post. Tina calls, and the swimmers and Chris hear each call.",
                 "mark": ["horn"], "set": {"horn": {"on": True}}, "move": [["th", "msg", 1600], ["hs", "msg", 2800], ["hc", "msg", 2800]],
                 "notes": [["low", "from ring e1: e1, e2, e3", "mint"]]},
                {"say": "In the code, the horn is a `SharedFlow`. It has no value of its own, and it keeps no old call.",
                 "voice": "In the code, the horn is a shared flow. It has no value of its own, and it keeps no old call.",
                 "mark": ["horn"], "set": {"horn": {"on": False}}},
                {"say": "So a guest who comes late hears only the next call.",
                 "mark": ["late"], "add": ["late"], "move": [["hl", "msg", 2600]],
                 "notes": [["low", "the late listener got only e3", "danger"]]},
                {"say": "If a late guest must know the last call, the horn can repeat it one time for him. That is `replay`.",
                 "voice": "If a late guest must know the last call, the horn can repeat it one time for him. That is replay.",
                 "mark": ["late"], "move": [["hl", "msg", 2000]],
                 "notes": [["low", "replay = 1: e2, and then e3", "mint"]]},
                {"say": "Now both children are found. But Chris writes each call in a log, and he is slow.", "mark": ["chris"]},
            ],
        },
        {   # chapter 4, part 4: the buffer
            "part": 3,
            "title": "Chris is busy, and the horn loses each of five calls",
            "chips": ["`extraBufferCapacity = 64`", "Room for a busy listener", "`tryEmit` returns `false`"],
            "show": ["horn", "tina", "chrisp"],
            "beats": [
                {"say": "The storm comes near, and Tina calls five times. Then you read Chris's log, and it is empty.",
                 "mark": ["chrisp"], "move": [["th", "msg", 2000], ["hp", "kill", 2900], ["th", "msg", 3400], ["hp", "kill", 4300]],
                 "notes": [["low", "tryEmit: false, five times", "danger"]]},
                {"say": "The horn has no memory. Chris was not ready, and it did not wait.",
                 "mark": ["horn"]},
                {"say": "You can let Tina wait for him with `emit`. No call is lost, but she stands at the horn and not at the water.",
                 "voice": "You can let Tina wait for him with emit. No call is lost, but she stands at the horn and not at the water.",
                 "mark": ["tina"], "move": [["th", "ping", 1600]],
                 "notes": [["left", "emit took 50 to 60 ms each", "plain"]]},
                {"say": "Or you give the horn a tape with room for 64 calls. Then Chris writes all five.",
                 "voice": "Or you give the horn a tape with room for sixty-four calls. Then Chris writes all five.",
                 "mark": ["chrisp"], "move": [["hp", "msg", 2600], ["hp", "msg", 3300], ["hp", "msg", 4000]],
                 "notes": [["low", "buffer of 64: e1 to e5 received", "mint"]]},
                {"say": "So the calls are safe. Next, everybody asks about the wind.", "mark": ["horn"]},
            ],
        },
        {   # chapter 5, part 5: stateIn
            "part": 4,
            "title": "One person reads the wind, and all the screens show it",
            "chips": ["`stateIn(scope, started, 0)`", "One run for all the collectors", "A cold flow runs for each screen"],
            "show": ["wind", "s1", "s2"],
            "beats": [
                {"say": "Three screens on the beach show the wind. For each screen, a different helper runs to the wind meter.",
                 "mark": ["s1", "s2"], "move": [["w1", "req", 2800], ["w2", "req", 2900]],
                 "notes": [["left", "screen 3 is at the car park", "plain"]]},
                {"say": "The wind is the same for all. But the meter is read 12 times, and 4 times are sufficient.",
                 "voice": "The wind is the same for all. But the meter is read twelve times, and four times are sufficient.",
                 "mark": ["wind"],
                 "notes": [["low", "the cold flow: 3 runs, 12 reads", "danger"]]},
                {"say": "That is a cold flow: it starts again for each reader.", "mark": ["wind"]},
                {"say": "So one helper reads the meter, and writes the number on one board for all. In the code, that is `stateIn`.",
                 "voice": "So one helper reads the meter, and writes the number on one board for all. In the code, that is state in.",
                 "mark": ["s1", "s2"], "move": [["w1", "req", 2000], ["w2", "req", 2000]],
                 "notes": [["low", "stateIn: 1 run, 4 reads", "mint"]]},
                {"say": "And that helper works for the beach, not for one screen. But how long must he stand there?",
                 "mark": ["wind"], "notes": [["left", "the scope owns the shared run", "plain"]]},
            ],
        },
        {   # chapter 6, part 6: SharingStarted
            "part": 5,
            "title": "When the last screen goes off, the helper waits a little",
            "chips": ["`WhileSubscribed(5_000)`", "It starts and stops with readers", "`Eagerly` reads for nobody"],
            "show": ["wind", "s1", "s2"],
            "beats": [
                {"say": "You can tell him to start at once, before the first screen is on. Then he reads for nobody.",
                 "mark": ["wind"], "set": {"s1": {"value": ""}, "s2": {"value": ""}},
                 "notes": [["left", "Eagerly: before the first screen", "plain"]]},
                {"say": "Or he starts with the first screen. But when all of them are off, he still reads until the evening.",
                 "mark": ["s1"], "set": {"s1": {"value": "180"}, "s2": {"value": "180"}}, "move": [["w1", "req", 1200], ["w2", "req", 1200]],
                 "notes": [["left", "Lazily: it stops with the scope", "plain"]]},
                {"say": "The third rule is the best one here. He starts with the first screen, and stops a little after the last one.",
                 "mark": ["wind"], "set": {"s1": {"value": "182"}, "s2": {"value": "182"}}, "move": [["w1", "req", 1800]],
                 "notes": [["left", "WhileSubscribed(300)", "mint"], ["low", "it stopped 303 ms after the exit", "mint"]]},
                {"say": "That is for a screen that comes back soon. It gets the last number at once.",
                 "mark": ["s2"], "set": {"s1": {"value": ""}, "s2": {"value": "183"}}, "move": [["w2", "req", 2600]]},
                {"say": "The wind is strong now. And a boy plays with the flag.", "mark": ["wind"], "set": {"wind": {"value": .85}}},
            ],
        },
        {   # chapter 7, part 7: the read-only type
            "part": 6,
            "title": "Each person can see the flag, and only Tina can move it",
            "chips": ["`val plates: StateFlow<Int>`", "Callers read, the class writes", "A cast can open the field"],
            "show": ["flag", "tina", "swim", "boy"],
            "set": {"flag": {"color": "yellow"}},
            "beats": [
                {"say": "The boy pulls the rope, and the flag is green. With a storm on the sea, that is dangerous.",
                 "mark": ["boy"], "set": {"flag": {"color": "green"}}, "move": [["fb", "req", 800]],
                 "notes": [["right", "a caller writes the state", "danger"]]},
                {"say": "So you write on the mast: only to look. In the code, callers get the type `StateFlow`, and it has no write.",
                 "voice": "So you write on the mast: only to look. In the code, callers get the type state flow, and it has no write.",
                 "mark": ["flag"], "set": {"flag": {"color": "yellow"}}, "move": [["tf", "req", 1200]],
                 "notes": [["low", "status.value = ... does not compile", "plain"]]},
                {"say": "For your own team, that sign is sufficient. But the rope is still there, and a clever boy finds it.",
                 "mark": ["boy"],
                 "notes": [["low", "the cast to MutableStateFlow worked", "danger"]]},
                {"say": "For people you do not know, you put the rope in a box with a lock. That is `asStateFlow()`.",
                 "voice": "For people you do not know, you put the rope in a box with a lock. That is as state flow.",
                 "mark": ["flag"], "set": {"flag": {"box": True}}, "move": [["fb", "kill", 3200]],
                 "notes": [["low", "asStateFlow(): the cast failed", "mint"]]},
                {"say": "Then the first thunder comes.", "mark": ["tina"]},
            ],
        },
        {   # chapter 8, part 8: update, and the return
            "part": 7,
            "title": "Two people count the swimmers, and one swimmer is missing",
            "chips": ["`plates.update { it + 1 }`", "Read and write in one step", "`value = value + 1` loses some"],
            "show": ["count", "tina2", "chris2"],
            "beats": [
                {"say": "First you must know how many people are out of the sea. Tina and Chris count at two gates.",
                 "mark": ["tina2", "chris2"], "set": {"count": {"name": "Out of the sea"}}},
                {"say": "Both read 41, and both write 42. Two people are out, and the board counts one.",
                 "voice": "Both read forty-one, and both write forty-two. Two people are out, and the board counts one.",
                 "mark": ["count"], "set": {"count": {"value": "42"}}, "move": [["c1", "req", 1800], ["c2", "kill", 1900]],
                 "notes": [["low", "value = value + 1: 189265 of 800000", "danger"]]},
                {"say": "So each of them reads and writes in one step, with `update`. If the number is new, they try again.",
                 "voice": "So each of them reads and writes in one step, with update. If the number is new, they try again.",
                 "mark": ["count"], "set": {"count": {"value": "43"}}, "move": [["c1", "req", 1600], ["c2", "req", 2800]],
                 "notes": [["low", "update: 800000 of 800000", "mint"]]},
                {"say": "The storm is here: a red flag for all who look, a horn for all who listen. The sea is empty.",
                 "mark": ["flag"], "remove": ["count", "tina2", "chris2"], "add": ["flag", "tina", "swim", "chris"], "set": {"flag": {"color": "red", "box": True}},
                 "notes": [["low", "the count is correct", "mint"]]},
                {"say": "In your code, which event is in a state, and gets lost?", "mark": ["flag"]},
            ],
        },
    ],
}
