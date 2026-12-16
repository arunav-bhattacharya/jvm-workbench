"""The stage of lesson flow-01: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/flow-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your small shoe shop, with a store room at the back. It has no place where a box can wait.
  The people      Fiona, who brings the shoes from the store; Harry, a customer; Toby, who polishes. You own the shop.
  The stake       Harry has a job interview soon, and the next pair of shoes does not come.
  The search      nobody is in the store, so where is Fiona? She stands at Harry's chair, inside her own walk.
  The first fix   a second pair of hands between the two. The shoes shine, but Toby also waits at the chair.
  The turn        Harry says stop, and the word goes back the same way, from the chair to the store. One call explains it all.
  The return      Harry runs to his interview in good shoes, and the largest shop of the town works with the same two steps.
                  In your code, who sits in the chair, and how long does each `emit` wait?

What each object is in code: your list is the flow, Fiona is the block of `flow { }`, the walk to the chair is `emit`, Harry is the code in
`collect`, Toby is an operator, the lamp of the store is the `finally` block, and the man at the store is `SafeCollector`.
Each number in the text below is a number of the lesson text.

How code is said: `emit` is "emit", `take(2)` is "take two", `SafeCollector` is "safe collector", `flow { }` is "the flow builder".

The store, Fiona, the helper and Harry stand on one line, so the eye can follow one pair of shoes.
"""

# "req" is a pair of shoes on its way, "ping" is a wait, "back" is the way back, "kill" is the word stop

FIONA = {"shirt": "green", "skin": "light", "hair": "#a5482f", "bun": True, "face": "right"}
TOBY = {"shirt": "purple", "skin": "mid", "hair": "#2a211b", "face": "right"}
GUARD = {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "glasses": True, "face": "right"}
HARRY = {"shirt": "#f0b25a", "skin": "deep", "hair": "#2a211b", "look": -1, "bun": False}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shoe shop. A shelf with shoe boxes, a shop assistant and a customer on a red stool stand on one line. "
           "A list and a lamp stand at the two sides.",
    "legend": [["a pair of shoes", "req"], ["a wait", "ping"], ["the way back", "back"], ["the word stop", "kill"]],
    "view": {"wide": [-350, -206, 700, 440], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "store": {"kind": "ShoeStore", "at": [-15, 0], "phone": [-8, 0], "name": "Store", "tag": "over"},
        "fiona": {"kind": "Person", "at": [-5, 0], "phone": [-2, 0], "name": "Fiona", "opts": FIONA},
        "toby": {"kind": "Person", "at": [5, 0], "phone": [3, 0], "name": "Toby", "opts": TOBY},
        "guard": {"kind": "Person", "at": [5, 0], "phone": [3, 0], "name": "Checker", "opts": GUARD},
        "harry": {"kind": "ShoeSeat", "at": [15, 0], "phone": [8, 0], "name": "Harry", "opts": HARRY},
        "list": {"kind": "Form", "at": [0, 15], "phone": [0, 8], "name": "Your list", "tag": "over"},
        "lamp": {"kind": "FloorLamp", "at": [0, -15], "phone": [0, -8], "name": "Store lamp"},
    },
    "links": {
        "sf": ["store", "fiona"],
        "fh": ["fiona", "harry"],
        "ft": ["fiona", "toby"], "th": ["toby", "harry"],
        "fg": ["fiona", "guard"], "gh": ["guard", "harry"],
    },
    "steps": [
        {   # chapter 1, part 1: emit returns after the collector
            "part": 0,
            "title": "Fiona brings one pair, and she stands there until Harry is done",
            "chips": ["`emit(dish)`", "It returns after the collector", "A wrong guess about the order"],
            "show": ["store", "fiona", "harry", "list", "lamp"],
            "beats": [
                {"say": "Harry has a job interview soon, and no good shoes. So he sits down in your small shoe shop.",
                 "mark": ["harry"]},
                {"say": "Fiona brings the first pair from the store. You expect that she puts the box down, and gets the next pair.",
                 "mark": ["fiona"], "set": {"store": {"boxes": 8}}, "move": [["sf", "req", 600], ["fh", "req", 2000]]},
                {"say": "But your shop has no place for a box. She stands at his chair until he is done.",
                 "mark": ["fiona", "harry"], "set": {"harry": {"shoes": "#8a4b2a", "box": True}}, "move": [["fh", "ping", 3600, "back"]],
                 "notes": [["low", "first the collector, then emit returns", "mint"]]},
                {"say": "In the code, Fiona is the block of `flow`, and Harry is the code in `collect`. The way to his chair is `emit`.",
                 "voice": "In the code, Fiona is the block of the flow, and Harry is the code in collect. The way to his chair is emit.",
                 "mark": ["fiona"]},
                {"say": "So who told Fiona to start?", "mark": ["fiona"]},
            ],
        },
        {   # chapter 2, part 2: cold
            "part": 1,
            "title": "Your list brings no shoes: a customer who sits down does",
            "chips": ["`toyFlow { ... }`", "Each `collect` is a full run", "A list that nobody starts"],
            "show": ["store", "fiona", "harry", "list", "lamp"],
            "beats": [
                {"say": "Your list did not. You wrote it this morning, and no shoe came out of the store.",
                 "mark": ["list"], "notes": [["left", "built the flow, nothing ran yet", "sand"]]},
                {"say": "Then Harry sat down, and Fiona walked. In the code, the list is the flow, and to sit down is `collect`.",
                 "voice": "Then Harry sat down, and Fiona walked. In the code, the list is the flow, and to sit down is collect.",
                 "mark": ["harry"], "set": {"store": {"boxes": 8}}, "move": [["sf", "req", 1400], ["fh", "req", 2700]]},
                {"say": "The next customer sits down, and Fiona starts at the top of the list again. Three customers are three full runs.",
                 "mark": ["fiona"], "set": {"harry": {"name": "Next customer", "shirt": "#f6a8c8", "skin": "light", "hair": "#8a5a2b", "bun": True}}, "move": [["sf", "req", 2300], ["fh", "req", 3600]],
                 "notes": [["right", "3 calls of collect: 3 runs", "mint"]]},
                {"say": "We call that a cold flow. It is a function that waits for a call.", "mark": ["list"]},
                {"say": "Harry looks at his watch. Where is his second pair?",
                 "mark": ["harry"], "set": {"harry": dict(HARRY, name="Harry")}},
            ],
        },
        {   # chapter 3, part 3: the stack
            "part": 2,
            "title": "Nobody is in the store: Fiona still stands at the chair",
            "chips": ["`Thread.currentThread()`", "The collector is on top", "No second thread does the work"],
            "show": ["store", "fiona", "harry", "list", "lamp"],
            "set": {"harry": {"shoes": "#8a4b2a", "box": True}, "store": {"boxes": 8}},
            "beats": [
                {"say": "It is in the store, on the shelf. But Fiona is not there, so you go and look for her.",
                 "mark": ["store"]},
                {"say": "You find her at the chair. Harry ties a shoe, Fiona waits for Harry, and you wait for Fiona.",
                 "mark": ["fiona"], "move": [["fh", "ping", 3000, "back"]]},
                {"say": "In the code, this is one call stack. You called Fiona, and she called Harry, so Harry is on top.",
                 "mark": ["harry"],
                 "notes": [["left", "top of the stack: the collector", "sand"], ["right", "below it: the block of the flow", "sand"]]},
                {"say": "All of it is on one thread. Nobody goes ahead, because nobody else is there.",
                 "mark": ["fiona"], "notes": [["low", "one thread: main", "plain"]]},
                {"say": "And Harry is a slow man with shoes. What does that cost him?", "mark": ["harry"]},
            ],
        },
        {   # chapter 4, part 4: three rules, backpressure
            "part": 3,
            "title": "Each pair costs the time of Fiona plus the time of Harry",
            "chips": ["`runTest`, a test clock", "The slow side sets the speed", "Time, and not memory"],
            "show": ["store", "fiona", "harry", "list", "lamp"],
            "set": {"store": {"boxes": 8}},
            "beats": [
                {"say": "You take a test clock. Fiona needs 100 ms for a pair, and Harry needs 300 ms to try it.",
                 "voice": "You take a test clock. Fiona needs one hundred milliseconds for a pair, and Harry needs three hundred to try it.",
                 "mark": ["fiona", "harry"], "notes": [["left", "bring a pair: 100 ms", "plain"], ["right", "try it: 300 ms", "plain"]], "move": [["sf", "req", 1800], ["fh", "req", 4200]]},
                {"say": "So the second pair comes only at 500 ms. Fiona cannot get it while Harry walks up and down in the first one.",
                 "voice": "So the second pair comes only at five hundred milliseconds. Fiona cannot get it while Harry walks up and down in the first one.",
                 "mark": ["fiona"], "set": {"harry": {"shoes": "#8a4b2a", "box": True}}, "move": [["fh", "ping", 3800, "back"]]},
                {"say": "Three pairs take 1,200 ms. In the code, this is backpressure: the producer waits, so no value waits in memory.",
                 "voice": "Three pairs take twelve hundred milliseconds. In the code, this is backpressure: the producer waits, so no value waits in memory.",
                 "mark": ["harry"], "notes": [["low", "3 pairs: 1,200 ms", "danger"]]},
                {"say": "Harry does not have much time. So you call Toby for help.", "mark": ["harry"]},
            ],
        },
        {   # chapter 5, part 5: an operator. The fix that fails
            "part": 4,
            "title": "Toby makes the shoes shine, and he waits at the chair too",
            "chips": ["`map { }`, `filter { }`", "A collector inside a collector", "More hands, and no more speed"],
            "show": ["store", "fiona", "toby", "harry", "list", "lamp"],
            "links": {"fh": "hide"},
            "set": {"store": {"boxes": 7}},
            "beats": [
                {"say": "Toby stands between the two. He takes each pair from Fiona, polishes it, and carries it to Harry.",
                 "mark": ["toby"], "move": [["ft", "req", 1500], ["th", "req", 4200]]},
                {"say": "You think that Fiona is free now. But Toby waits at the chair, and Fiona waits for Toby.",
                 "mark": ["fiona", "toby"], "set": {"harry": {"shoes": "#222"}}, "move": [["th", "ping", 2300, "back"], ["ft", "ping", 4000, "back"]],
                 "notes": [["low", "no queue between two operators", "danger"]]},
                {"say": "In the code, Toby is `map`. He is the collector for Fiona, and the producer for Harry.",
                 "voice": "In the code, Toby is map. He is the collector for Fiona, and the producer for Harry.",
                 "mark": ["toby"]},
                {"say": "A pair in a wrong size goes back, and Harry never sees it. That is `filter`.",
                 "voice": "A pair in a wrong size goes back, and Harry never sees it. That is filter.",
                 "mark": ["toby"], "move": [["ft", "back", 900, "back"]]},
                {"say": "The shoes shine, and the clock goes on. Then Harry stands up.", "mark": ["harry"]},
            ],
        },
        {   # chapter 6, part 6: stop with an exception. The turn
            "part": 5,
            "title": "Harry says stop, and the word goes back to the store",
            "chips": ["`take(2)`", "An exception ends the producer", "A `catch` that hides the stop"],
            "callout": ["next", "Rule", "Put the cleanup in `finally`, and let the exception go on."],
            "show": ["store", "fiona", "toby", "harry", "list", "lamp"],
            "links": {"fh": "hide"},
            "set": {"store": {"boxes": 7}, "harry": {"shoes": "#222"}},
            "beats": [
                {"say": "The second pair fits. Harry wants no more shoes, so he says stop.",
                 "mark": ["harry"], "notes": [["left", "2 pairs of 4", "plain"]]},
                {"say": "The word goes back the same way: from Harry to Toby, and from Toby to Fiona.",
                 "mark": ["fiona"], "move": [["th", "kill", 1200, "back"], ["ft", "kill", 3200, "back"], ["sf", "kill", 4700, "back"]]},
                {"say": "Fiona turns off the lamp of the store, and she brings nothing more. Two pairs never leave the shelf.",
                 "mark": ["lamp"], "set": {"lamp": {"on": False}, "store": {"dark": True}}},
                {"say": "In the code, the word is an exception. It goes back through `emit`, and the lamp is the `finally` block.",
                 "voice": "In the code, the word is an exception. It goes back through emit, and the lamp is the finally block.",
                 "mark": ["lamp"], "notes": [["right", "emit threw AbortFlowException", "sand"]]},
                {"say": "So one walk to a chair explains your shop. Does a large shop work in the same way?", "mark": ["fiona"]},
            ],
        },
        {   # chapter 7, part 7: the real Flow, and the return
            "part": 6,
            "title": "The large shop has the same two steps, and one checker",
            "chips": ["`interface Flow`", "The same `collect` and `emit`", "Your own `Flow` has no checks"],
            "show": ["store", "fiona", "guard", "harry", "list", "lamp"],
            "links": {"fh": "hide"},
            "set": {"fiona": {"name": "Assistant", "shirt": "orange", "bun": False, "hair": "#2a211b"}, "harry": {"name": "Customer", "shirt": "#f6a8c8", "skin": "light", "hair": "#8a5a2b"}},
            "beats": [
                {"say": "Harry runs to his interview in good shoes. You visit the largest shoe shop of the town.",
                 "mark": ["harry"]},
                {"say": "A customer sits down, and one pair comes at a time. In the code, the library has the same two functions: `collect` and `emit`.",
                 "voice": "A customer sits down, and one pair comes at a time. In the code, the library has the same two functions: collect and emit.",
                 "mark": ["fiona"], "move": [["sf", "req", 1700], ["fg", "req", 3000], ["gh", "req", 4300]]},
                {"say": "One thing is new. A man looks at each pair before it goes to the chair: the `SafeCollector`.",
                 "voice": "One thing is new. A man looks at each pair before it goes to the chair: the safe collector.",
                 "mark": ["guard"], "notes": [["low", "the toy: 7 frames, the library: 12 frames", "sand"]]},
                {"say": "You get him when you build a flow with `flow { }`.",
                 "voice": "You get him when you build a flow with the flow builder.", "mark": ["guard"]},
                {"say": "And in your code, who sits in the chair? Each `emit` waits for that person.",
                 "voice": "And in your code, who sits in the chair? Each emit waits for that person.", "mark": ["harry"], "move": [["gh", "ping", 2200, "back"]]},
            ],
        },
    ],
}
