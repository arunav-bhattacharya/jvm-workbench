"""The stage of lesson exec-02: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-02.py reads STAGE and writes it as the key "stage" of the record.

The scene is the analogy of the lesson: a kitchen with two permanent cooks (the core size), a rail with room for two
orders (the work queue) and two temporary cooks with an orange scarf (the threads up to the maximum). The waiter stands
behind the rail and is the code that calls `execute`. One step for each part of the lesson, in the order of the parts.
Each number in the text below is a number of the lesson text.

The kitchen is the kitchen of exec-01: the rail is in the middle and cooks 1 and 2 are on its two lower arms. A temporary
cook has a link to the waiter and no link to the rail, because a new thread runs its own task first (part 2).

How code is said: `newFixedThreadPool` is "new fixed thread pool", `AbortPolicy` is "the abort policy".
"""

# packets: "req" is an order
TAKE1, TAKE2 = "r1", "r2"                # from the rail to a permanent cook
NEW3, NEW4 = "w3", "w4"                  # from the waiter to a temporary cook

COOK1 = {"skin": "light", "hair": "#5a3a24", "face": "right"}
COOK2 = {"skin": "deep", "hair": "#1f1a17", "face": "left", "glasses": True}
COOK3 = {"skin": "mid", "hair": "#2a211b", "face": "right", "scarf": True}
COOK4 = {"skin": "light", "hair": "#a5632f", "face": "left", "scarf": True}
WORK = lambda n: {"state": "work", "order": n}
IDLE = {"state": "idle", "order": ""}
FULL = {"rail": {"orders": ["3", "4"]}, "c1": WORK("1"), "c2": WORK("2"), "c3": WORK("5"), "c4": WORK("6")}

STAGE = {
    "labels": ["Which setting?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen. A waiter stands behind a rail with room for two order tickets. Two permanent cooks stand at "
           "their stoves in front of the rail. Two temporary cooks with orange scarves stand further out, each with a link to "
           "the waiter.",
    "legend": [["an order", "req"]],
    "view": {"wide": [-350, -230, 700, 380], "phone": [-170, -250, 340, 466]},
    "slots": {
        "top": {"wide": [0, -210], "phone": [0, -230]},
        "left": {"wide": [-226, -106], "phone": [0, 158]},
        "right": {"wide": [226, -106], "phone": [0, 188]},
    },
    "things": {
        "waiter": {"kind": "Waiter", "at": [-7, 7], "phone": [-10, 10], "name": "Waiter", "tag": "over", "opts": {"face": "right"}},
        "hob": {"kind": "Cook", "at": [-5, 5], "phone": [-8, 8], "opts": {"person": False}},   # the stove of the waiter in step 5
        "rail": {"kind": "Rail", "at": [0, 0], "phone": [1, -1], "name": "Order rail", "opts": {"slots": 2}},
        "c1": {"kind": "Cook", "at": [0, -9], "phone": [1, -9], "name": "Cook 1", "opts": COOK1},
        "c2": {"kind": "Cook", "at": [9, 0], "phone": [9, -1], "name": "Cook 2", "opts": COOK2},
        "c3": {"kind": "Cook", "at": [-7, -9], "phone": [-10, 2], "name": "Cook 3", "opts": COOK3},
        "c4": {"kind": "Cook", "at": [9, 7], "phone": [-2, 10], "name": "Cook 4", "opts": COOK4},
        "bin": {"kind": "Bin", "at": [-5, 5], "phone": [-8, 8]},             # the bin of the discard policies
    },
    "links": {
        "r1": ["rail", "c1", {"heads": "end"}],
        "r2": ["rail", "c2", {"heads": "end"}],
        "w3": ["waiter", "c3", {"heads": "end"}],
        "w4": ["waiter", "c4", {"heads": "end"}],
    },
    "steps": [
        {   # part 1: the four rules of execute
            "part": 0,
            "title": "The rail fills before the kitchen phones for more cooks",
            "chips": ["Core 2, maximum 4, a queue of 2", "Cooks, rail, more cooks, rejection", "Order 7 gets no place"],
            "show": ["waiter", "rail", "c1", "c2"],
            "beats": [
                {"say": "Two cooks have a permanent job, and the rail has room for two. Then seven orders arrive together.",
                 "mark": ["rail"],
                 "notes": [["left", "core size: 2", "sand"], ["right", "maximum: 4", "sand"], ["top", "the queue has room for 2 tasks", "sand"]]},
                {"say": "Orders 1 and 2 start the two cooks. Orders 3 and 4 wait on the rail.",
                 "voice": "Orders one and two start the two cooks. Orders three and four wait on the rail.",
                 "set": {"c1": WORK("1"), "c2": WORK("2"), "rail": {"orders": ["3", "4"]}},
                 "mark": ["c1", "c2"],
                 "notes": [["top", "rule 1: a core thread; rule 2: the queue", "plain"]]},
                {"say": "Now the rail is full. So the kitchen phones for two temporary cooks, for orders 5 and 6.",
                 "voice": "Now the rail is full. So the kitchen phones for two temporary cooks, for orders five and six.",
                 "add": ["c3", "c4"], "set": {"c3": WORK("5"), "c4": WORK("6")},
                 "mark": ["c3", "c4"], "move": [["w3", "req", 2600], ["w4", "req", 3400]],
                 "notes": [["top", "rule 3: a new thread, up to the maximum", "plain"]]},
                {"say": "Order 7 finds no cook and no room, so the pool rejects it. And order 3 still waits.",
                 "voice": "Order seven finds no cook and no room, so the pool rejects it. And order three still waits.",
                 "mark": ["waiter"],
                 "notes": [["top", "rule 4: the rejection of order 7", "danger"]]},
            ],
        },
        {   # part 2: a new thread runs its own task first
            "part": 1,
            "title": "Order 3 came third and ended fifth",
            "chips": ["The task that starts a thread", "It runs first, with no queue", "Code that needs the sequence"],
            "show": ["waiter", "rail", "c1", "c2", "c3", "c4"],
            "set": FULL,
            "beats": [
                {"say": "You expect the oldest order first. A real kitchen works that way, and this pool does not.",
                 "mark": ["rail"],
                 "notes": [["top", "orders 3 and 4 came before 5 and 6", "plain"]]},
                {"say": "The kitchen hired cook 3 for order 5, so cook 3 makes it first. Order 5 never touched the rail.",
                 "voice": "The kitchen hired cook three for order five, so cook three makes it first. Order five never touched the rail.",
                 "mark": ["c3"], "move": [["w3", "req", 900], ["w3", "req", 4200]],
                 "notes": [["left", "order 5 goes to cook 3 directly", "plain"]]},
                {"say": "Orders 1, 2, 5 and 6 end at 510 to 527 ms. Only then does a cook take order 3.",
                 "voice": "Orders one, two, five and six end after about half a second. Only then does a cook take order three.",
                 "set": {"rail": {"orders": ["", ""]}, "c1": WORK("3"), "c2": WORK("4"), "c3": IDLE, "c4": IDLE},
                 "mark": ["c1"], "move": [["r1", "req", 4600], ["r2", "req", 5100]],
                 "notes": [["top", "1, 2, 5 and 6: at 510 to 527 ms", "plain"]]},
                {"say": "So order 3 came third and ended fifth. If the sequence matters, use a pool of one thread.",
                 "voice": "So order three came third and ended fifth. If the sequence matters, use a pool of one thread.",
                 "mark": ["c1"],
                 "notes": [["top", "orders 3 and 4: at 1,013 to 1,035 ms", "danger"]]},
            ],
        },
        {   # part 3: a queue with no limit
            "part": 2,
            "title": "A rail with no end never phones for more cooks",
            "chips": ["`newFixedThreadPool(n)`", "2 threads, and five tasks wait", "The queue hides an overload"],
            "show": ["waiter", "rail", "c1", "c2"],
            "set": {"rail": {"slots": 6}},
            "beats": [
                {"say": "Now give the rail no end. `newFixedThreadPool` does that: its queue has no limit.",
                 "voice": "Now give the rail no end. New fixed thread pool does that: its queue has no limit.",
                 "mark": ["rail"],
                 "notes": [["top", "a queue with no limit", "sand"], ["left", "core size: 2", "plain"], ["right", "maximum: 4", "plain"]]},
                {"say": "The same seven orders arrive. Two cooks start, and five orders go on the rail.",
                 "set": {"c1": WORK("1"), "c2": WORK("2"), "rail": {"orders": ["3", "4", "5", "6", "7"]}},
                 "mark": ["rail"],
                 "notes": [["top", "2 threads, and five tasks wait", "plain"]]},
                {"say": "The kitchen phones when the rail is full. But this rail has no end, so nobody phones.",
                 "mark": ["rail"],
                 "notes": [["right", "the maximum of 4 does nothing", "danger"]]},
                {"say": "Two cooks needed 2,036 ms, and no error told you about the overload.",
                 "voice": "Two cooks needed about two seconds, and no error told you about the overload.",
                 "set": {"c1": WORK("7"), "c2": IDLE, "rail": {"orders": []}},
                 "mark": ["c1", "c2"], "move": [["r1", "req", 0], ["r2", "req", 400], ["r1", "req", 1700], ["r2", "req", 2100], ["r1", "req", 2800]],
                 "notes": [["top", "all seven: 2,036 to 2,047 ms", "plain"]]},
                {"say": "What if the rail has no room at all?", "mark": ["rail"]},
            ],
        },
        {   # part 4: a queue with no room
            "part": 3,
            "title": "No room on the rail: a cook for each order, or a rejection",
            "chips": ["`SynchronousQueue`", "4 threads, and 3 rejected tasks", "A maximum with no real limit"],
            "callout": ["next", "Rule", "Give the queue a limit and choose the maximum, so the pool can tell you about an overload."],
            "show": ["waiter", "rail", "c1", "c2", "c3", "c4"],
            "set": {"rail": {"slots": 0}},
            "beats": [
                {"say": "This rail has no place for a ticket. Each order must go directly from the waiter to a cook.",
                 "mark": ["rail"],
                 "notes": [["top", "a SynchronousQueue: a direct handoff", "sand"]]},
                {"say": "Four orders get four cooks. The pool rejects orders 5, 6 and 7.",
                 "voice": "Four orders get four cooks. The pool rejects the other three.",
                 "set": {"c1": WORK("1"), "c2": WORK("2"), "c3": WORK("3"), "c4": WORK("4")},
                 "mark": ["waiter"], "move": [["w3", "req", 0], ["w4", "req", 700]],
                 "notes": [["top", "orders 5, 6 and 7: rejected", "danger"]]},
                {"say": "`newCachedThreadPool` has this queue and no real maximum. So each order of a burst gets a new cook.",
                 "voice": "New cached thread pool has this queue and no real maximum. So each order of a burst gets a new cook.",
                 "mark": ["c3", "c4"],
                 "notes": [["right", "maximum: no real limit", "danger"]]},
                {"say": "So set two limits: one for the rail, and one for the cooks. But who hears the rejection?",
                 "set": {"rail": {"slots": 2}}, "mark": ["rail"],
                 "notes": [["top", "a limit for the queue and for the threads", "mint"], ["right", "maximum: 4", "mint"]]},
            ],
        },
        {   # part 5: the rejection policies
            "part": 4,
            "title": "When the kitchen is full, a rule decides who pays",
            "chips": ["`RejectedExecutionHandler`", "Throw, run on the caller, or drop", "A lost task, with no sign"],
            "show": ["waiter", "rail", "c1", "c2", "c3", "c4"],
            "set": FULL,
            "beats": [
                {"say": "The kitchen is full, and the waiter holds order 7. With `AbortPolicy`, the waiter gets an error.",
                 "voice": "The kitchen is full, and the waiter holds order seven. With the abort policy, the waiter gets an error.",
                 "mark": ["waiter"],
                 "notes": [["top", "AbortPolicy: an exception in the caller", "plain"]]},
                {"say": "With `CallerRunsPolicy`, the waiter cooks order 7.",
                 "voice": "With the caller runs policy, the waiter cooks order seven.",
                 "add": ["hob"], "set": {"hob": WORK("7")}, "mark": ["waiter"],
                 "notes": [["top", "CallerRunsPolicy: task 7 runs on main", "plain"]]},
                {"say": "A waiter at a stove brings no new order. That is back-pressure.",
                 "voice": "A waiter at a stove brings no new order. That is back pressure.",
                 "mark": ["waiter"],
                 "notes": [["top", "back-pressure: the caller slows down", "mint"]]},
                {"say": "The two discard policies drop an order into the bin, and nobody hears a word.",
                 "remove": ["hob"], "add": ["bin"], "set": {"bin": {"ticket": "7"}}, "mark": ["bin"],
                 "notes": [["top", "DiscardPolicy: task 7 never runs", "danger"]]},
                {"say": "So choose a rule that tells somebody. Next, the burst ends.",
                 "remove": ["bin"], "mark": ["waiter"],
                 "notes": [["top", "count each rejection, and then throw", "mint"]]},
            ],
        },
        {   # part 6: the keep-alive time
            "part": 5,
            "title": "After the burst, the temporary cooks go home",
            "chips": ["The keep-alive time", "From 4 threads back to 2", "Two sizes are hard to predict"],
            "show": ["waiter", "rail", "c1", "c2", "c3", "c4"],
            "beats": [
                {"say": "The burst is over, and four cooks have no order. Does the kitchen pay all four tonight?",
                 "mark": ["c3", "c4"],
                 "notes": [["top", "4 idle threads", "plain"]]},
                {"say": "No. A temporary cook goes home after some idle time: 300 ms in the demo.",
                 "voice": "No. A temporary cook goes home after some idle time: three hundred milliseconds in the demo.",
                 "mark": ["c3", "c4"],
                 "notes": [["top", "keep-alive time: 300 ms", "sand"]]},
                {"say": "At 639 ms, the pool was back at two cooks, and they stay.",
                 "voice": "After that time, the pool was back at two cooks, and they stay.",
                 "remove": ["c3", "c4"], "mark": ["c1", "c2"],
                 "notes": [["top", "at 639 ms: back at the core size of 2", "mint"]]},
                {"say": "For a pool that answers requests, make the core size equal to the maximum. Then you can predict the pool.",
                 "mark": ["c1", "c2"],
                 "notes": [["top", "core size = maximum, and a limited queue", "mint"]]},
            ],
        },
    ],
}
