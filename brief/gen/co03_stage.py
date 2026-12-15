"""The stage of lesson co-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place      Your kitchen, on the day when your family comes for dinner.
  The people     Leo, who cooks.
  The stake      A pot that cooks on after everybody goes home, and nobody knows about it.
  The search     Each dish and the course that it belongs to: what stops when one dish burns, or when the dinner is off?
  The first fix  The stove is full, so Leo puts the stock on the stove of the neighbour. It looks like a good idea.
  The turn       Work that goes on after the call gets an owner: the oven has its trays, and Leo waits until it is empty.
  The return     The dinner is off or done, and no pot cooks on. Which `launch` in your code has no owner?

The scene is the job tree: a dinner has a course, and the course has three dishes. The dinner table is the root, the
trolley is the `coroutineScope` of the main course, and each small stove is a child. Leo is the caller, who gets the
exception. In part 4, the house of the neighbour is `GlobalScope`: it has no link to the tree. In part 5, the oven is the
class that owns a scope. Each number in the text below is a number of the lesson text.

How code is said: `CancellationException` is "cancellation exception", `GlobalScope` is "global scope",
`cancelAndJoin` is "cancel and join", ms is "milliseconds".

The trolley is in the middle. The links to the dinner, Leo, the roast and the gravy are on the two axes.
"""

UP, TELL, RO, PO, GR = "up", "tell", "ro", "po", "gr"   # "back" is a dish that is ready, "poison" is a failure, "kill" is a cancel
COOKING = {"roast": {"state": "on"}, "potatoes": {"state": "on"}, "gravy": {"state": "on"}}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen in the shape of a tree. A serving trolley stands in the middle. It has links to a dinner "
           "table and to Leo at a cutting board behind it, and to three small stoves in front of it.",
    "legend": [["a dish is ready", "back"], ["a failure goes up", "poison"], ["a cancel goes down", "kill"]],
    "view": {"wide": [-350, -210, 700, 416], "phone": [-170, -206, 340, 440]},
    "slots": {
        "top": {"wide": [0, -156], "phone": [0, -188]},
        "left": {"wide": [-246, -20], "phone": [0, -157]},
        "right": {"wide": [246, -20], "phone": [0, 216]},
        "bl": {"wide": [-176, 152], "phone": [0, 154]},
        "br": {"wide": [176, 152], "phone": [0, 185]},
    },
    "things": {
        "dinner": {"kind": "DinnerTable", "at": [-15, 3], "phone": [-10, 2], "name": "Dinner", "opts": {"plates": ["empty", "empty", "empty", "empty"]}},
        "house": {"kind": "House", "at": [-3, 15], "phone": [-2, 10], "name": "Neighbour"},
        "course": {"kind": "Trolley", "at": [-3, 3], "phone": [-2, 2], "name": "Main course", "tag": "over"},
        "cook": {"kind": "Cook", "at": [-3, 15], "phone": [-2, 10], "name": "Leo", "opts": {"station": "board", "skin": "light", "hair": "#5a3a24", "face": "left"}},
        "oven": {"kind": "Oven", "at": [-3, 3], "phone": [-2, 2], "name": "Oven"},
        "roast": {"kind": "Burner", "at": [-3, -9], "phone": [-2, -7], "name": "Roast", "opts": {"mat": {"top": "#f2c7bd", "side": "#d98472"}}},
        "potatoes": {"kind": "Burner", "at": [5, -5], "phone": [5, -5], "name": "Potatoes", "opts": {"mat": {"top": "#f7e3ac", "side": "#e0b64e"}}},
        "gravy": {"kind": "Burner", "at": [9, 3], "phone": [7, 2], "name": "Gravy"},
    },
    "links": {
        "up": ["course", "dinner", {"heads": "both"}],
        "tell": ["course", "cook", {"variant": "dashed"}],
        "ro": ["course", "roast", {"heads": "both"}],
        "po": ["course", "potatoes", {"heads": "both", "prefer": "U"}],
        "gr": ["course", "gravy", {"heads": "both"}],
        "ov": ["oven", "dinner", {"variant": "dashed", "heads": "none"}],
        "of": ["cook", "oven"],
    },
    "steps": [
        {   # chapter 1, part 1: the worry, and the rule of the kitchen: the tree
            "part": 0,
            "title": "The course waits for its dishes, so no pot cooks on alone",
            "chips": ["`launch { }` and `async { }`", "Each child has one parent", "A slow child holds the course"],
            "show": ["dinner", "cook", "course", "roast", "potatoes", "gravy"],
            "set": COOKING,
            "beats": [
                {"say": "Your family comes for dinner, and Leo cooks. You worry about a pot that cooks on after everybody goes home.",
                 "mark": ["cook"]},
                {"say": "So your rule is: each dish belongs to a course, and the course belongs to the dinner.",
                 "mark": ["course"],
                 "notes": [["top", "a course is a coroutineScope", "sand"]]},
                {"say": "Coroutines have the same tree. Each `launch` makes a child of the scope around it, and this course has three.",
                 "voice": "Coroutines have the same tree. Each launch makes a child of the scope around it, and this course has three.",
                 "mark": ["roast", "gravy"],
                 "notes": [["bl", "a dish is a child", "sand"], ["right", "children=3", "plain"]]},
                {"say": "The roast is ready, and then the potatoes. The course waits for the gravy.",
                 "mark": ["gravy"], "set": {"roast": {"state": "done"}, "potatoes": {"state": "done"}, "course": {"dishes": ["cover", "cover", ""]}},
                 "move": [[RO, "back", 300, "back"], [PO, "back", 1700, "back"]],
                 "notes": [["br", "its job is in the state Completing", "plain"]]},
                {"say": "Then the course goes out, and no pot is on the heat. But what if a dish burns?",
                 "mark": ["dinner"], "set": {"gravy": {"state": "done"}, "course": {"dishes": ["", "", ""]}, "dinner": {"plates": ["full", "full", "full", "full"]}},
                 "move": [[GR, "back", 0, "back"], [UP, "back", 1400]],
                 "notes": [["left", "after join: 0 children", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the roast burns: a failure goes up, a cancel goes down
            "part": 1,
            "title": "The roast burns, and the course takes the other pots off",
            "chips": ["`coroutineScope { }`", "Up to the parent, down to the rest", "A Java executor cooks on"],
            "show": ["dinner", "cook", "course", "roast", "potatoes", "gravy"],
            "set": COOKING,
            "beats": [
                {"say": "Next time, the roast burns after 100 ms. The potatoes need 1 second, and they cook on.",
                 "voice": "Next time, the roast burns after one hundred milliseconds. The potatoes need one second, and they cook on.",
                 "mark": ["roast"], "set": {"roast": {"state": "burnt"}},
                 "notes": [["bl", "throws BurnedException", "danger"]]},
                {"say": "The roast tells its parent. A course with no roast is off.",
                 "mark": ["course"], "set": {"course": {"off": True}}, "move": [[RO, "poison", 0, "back"]],
                 "notes": [["top", "the failure goes up", "danger"]]},
                {"say": "So the course takes the potatoes and the gravy off the heat. Then it waits until they stop.",
                 "mark": ["potatoes", "gravy"], "set": {"potatoes": {"state": "off"}, "gravy": {"state": "off"}}, "move": [[PO, "kill", 500], [GR, "kill", 500]],
                 "notes": [["br", "the cancel goes down", "plain"]]},
                {"say": "Only now Leo gets the news: one exception, about 3 ms after the roast burned.",
                 "voice": "Only now Leo gets the news: one exception, about three milliseconds after the roast burned.",
                 "mark": ["cook"], "move": [[TELL, "poison", 600]],
                 "notes": [["right", "caught at 130 ms", "mint"]]},
                {"say": "A Java executor has no tree, so it cooked the potatoes to the end, for a dinner that was off. "
                        "But does each stop end your dinner?",
                 "mark": ["potatoes"],
                 "notes": [["br", "Java executor: 1,026 ms", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: one dish stops, and the dinner goes on: a cancel is not a failure
            "part": 2,
            "title": "Leo stops the gravy, and the course still goes out",
            "chips": ["`gravy.cancel()`", "Only the jobs below it stop", "A failure with the wrong type"],
            "show": ["dinner", "cook", "course", "roast", "potatoes", "gravy"],
            "set": COOKING,
            "beats": [
                {"say": "Nobody wants gravy today, so Leo takes it off the heat. The roast and the potatoes were done at 315 ms.",
                 "voice": "Nobody wants gravy today, so Leo takes it off the heat. "
                          "The roast and the potatoes were done at three hundred fifteen milliseconds.",
                 "mark": ["gravy"], "set": {"gravy": {"state": "off"}, "roast": {"state": "done"}, "potatoes": {"state": "done"}, "course": {"dishes": ["cover", "cover", ""]}},
                 "move": [[GR, "kill", 1600], [RO, "back", 4600, "back"], [PO, "back", 5000, "back"]],
                 "notes": [["br", "gravy: cancelled", "plain"], ["bl", "done at 315 ms", "mint"]]},
                {"say": "Cancel the course, and all three dishes stop. A cancel goes down the tree, and not up.",
                 "mark": ["course"], "set": {"course": {"off": True, "dishes": ["", "", ""]}, "roast": {"state": "off"}, "potatoes": {"state": "off"}},
                 "move": [[RO, "kill", 1000], [PO, "kill", 1000], [GR, "kill", 1000]],
                 "notes": [["bl", "cancelled", "plain"], ["top", "course.isCancelled=true", "plain"]]},
                {"say": "The course knows a cancel by its type: `CancellationException`. Throw that type for a real failure, and nobody hears about the fire.",
                 "voice": "The course knows a cancel by its type: cancellation exception. Throw that type for a real failure, and nobody hears about the fire.",
                 "mark": ["gravy"], "set": {"gravy": {"state": "burnt"}}, "move": [[GR, "kill", 1800, "back"]],
                 "notes": [["right", "the tree ignores it", "danger"]]},
                {"say": "So the kitchen is safe. Then Leo has a pot of stock, and the stove is full.",
                 "mark": ["cook"]},
            ],
        },
        {   # chapter 4, part 4: the first fix that looks correct: the stove of the neighbour. GlobalScope
            "part": 3,
            "title": "The dinner is off, and the stock still cooks next door",
            "chips": ["`GlobalScope.launch { }`", "The work has no parent", "No cancel reaches it"],
            "show": ["dinner", "course", "roast", "potatoes", "gravy", "house"],
            "set": COOKING,
            "beats": [
                {"say": "Leo takes the stock to the stove of the neighbour, and comes back. It looks like a good idea.",
                 "mark": ["house"], "set": {"house": {"smoke": True}},
                 "notes": [["right", "startStock() returns at once", "plain"]]},
                {"say": "In the code, that house is `GlobalScope`. Look at your tree: no line goes to it.",
                 "voice": "In the code, that house is global scope. Look at your tree: no line goes to it.",
                 "mark": ["house"],
                 "notes": [["top", "GlobalScope has a Job: false", "danger"]]},
                {"say": "At 260 ms, your family calls the dinner off. Each pot in your kitchen goes off the heat.",
                 "voice": "At two hundred sixty milliseconds, your family calls the dinner off. Each pot in your kitchen goes off the heat.",
                 "mark": ["dinner"], "set": {"course": {"off": True}, "roast": {"state": "off"}, "potatoes": {"state": "off"}, "gravy": {"state": "off"}, "dinner": {"plates": []}},
                 "move": [[UP, "kill", 1800, "back"], [RO, "kill", 3200], [PO, "kill", 3200], [GR, "kill", 3200]],
                 "notes": [["left", "dinner cancelled", "plain"]]},
                {"say": "And the stock simmers for four more steps. That is the pot that you worried about.",
                 "mark": ["house"],
                 "notes": [["right", "stock pot: still simmering", "danger"]]},
                {"say": "That is a leaked coroutine. Work that goes on needs an owner, and not a neighbour.",
                 "mark": ["house"],
                 "notes": [["top", "a leaked coroutine", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: the turn: the oven owns its trays. Then the worry of chapter 1 again
            "part": 4,
            "title": "The oven owns its trays, and Leo waits until it is empty",
            "chips": ["`CoroutineScope(context + Job())`", "`switchOff` cancels, and waits", "`cancel()` returns too early"],
            "callout": ["next", "Rule", "Make the scope one time, as a field of the class. Cancel it at the end of the life of the class."],
            "show": ["dinner", "oven", "cook"],
            "beats": [
                {"say": "Your oven is such an owner. Leo puts in three trays, and goes back to the cutting board.",
                 "mark": ["oven"], "set": {"oven": {"dishes": 3}, "cook": {"state": "work"}}, "move": [["of", "req", 2000]],
                 "notes": [["right", "put(tray) returns at once", "plain"]]},
                {"say": "In the code, the oven is a class with its own scope. Each tray is a child of that scope.",
                 "mark": ["oven"],
                 "notes": [["top", "private val scope", "sand"]]},
                {"say": "At the end of the evening, Leo calls `cancel()`. The call returned, and three trays were still inside.",
                 "voice": "At the end of the evening, Leo calls cancel. The call returned, and three trays were still inside.",
                 "mark": ["cook"], "set": {"cook": {"state": "idle"}}, "move": [["of", "kill", 1800]],
                 "notes": [["bl", "cancel(): in the oven: 3", "danger"]]},
                {"say": "`cancelAndJoin()` also waits. When it returned, the oven was empty.",
                 "voice": "Cancel and join also waits. When it returned, the oven was empty.",
                 "mark": ["oven"], "set": {"oven": {"dishes": 0}}, "move": [["of", "kill", 0]],
                 "notes": [["br", "cancelAndJoin(): in the oven: 0", "mint"]]},
                {"say": "Now everybody can go home, because no pot cooks on. In your code, which `launch` has no owner?",
                 "voice": "Now everybody can go home, because no pot cooks on. In your code, which launch has no owner?",
                 "mark": ["dinner"], "set": {"dinner": {"plates": []}},
                 "notes": [["left", "no pot cooks on", "mint"]]},
            ],
        },
    ],
}
