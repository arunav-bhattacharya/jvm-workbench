"""The stage of lesson exec-02: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your food truck at a concert, in the break.
  The people      Olga takes the orders. Dan and Clara always work here, and Eric and Noah come when Olga phones them.
  The stake       seven orders arrive together: the guest of order 7 leaves with no food, and the guest of order 3 is angry.
  The search      Olga phones Eric and Noah only when the rail is full, and a new cook starts with the new order.
  The first fix   a rail with no end: nobody phones, and the line grows. Then no rail at all: three guests leave.
  The turn        two limits, one for the rail and one for the cooks, and a rule that tells somebody about order 7.
  The return      the next break: order 7 gets a clear answer, and order 3 gets its food.

What each object is in code: Dan and Clara are the core threads, Eric and Noah are the threads above the core size (the
orange scarf), the rail is the work queue, Olga is the code that calls `execute`, and the bin is a discard policy. Each
number in the text below is a number of the lesson text.

How code is said: `newFixedThreadPool` is "new fixed thread pool", `AbortPolicy` is "the abort policy", `CallerRunsPolicy`
is "the caller runs policy", ms is "milliseconds".

Olga stands at the top of the centre line, and the rail is below her. The links of the two permanent cooks go to the rail,
and the links of the two temporary cooks go to Olga: their first order does not touch the rail.
"""

# packets: "req" is an order
TAKE1, TAKE2 = "r1", "r2"                # from the rail to a permanent cook
NEW3, NEW4 = "w3", "w4"                  # from Olga to a temporary cook

COOK1 = {"skin": "light", "hair": "#5a3a24", "face": "right"}
COOK2 = {"skin": "deep", "hair": "#1f1a17", "face": "left", "glasses": True}
COOK3 = {"skin": "mid", "hair": "#2a211b", "face": "right", "scarf": True}
COOK4 = {"skin": "light", "hair": "#a5632f", "face": "left", "scarf": True}
WORK = lambda n: {"state": "work", "order": n}
IDLE = {"state": "idle", "order": ""}
FULL = {"rail": {"orders": ["3", "4"]}, "c1": WORK("1"), "c2": WORK("2"), "c3": WORK("5"), "c4": WORK("6")}

STAGE = {
    "labels": ["Which setting?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen of a food truck. Olga stands behind a rail with room for two order tickets. Dan and Clara stand at "
           "their stoves in front of the rail. Eric and Noah, with orange scarves, stand further out, each with a link to "
           "Olga.",
    "legend": [["an order", "req"]],
    "view": {"wide": [-350, -230, 700, 380], "phone": [-170, -250, 340, 466]},
    "slots": {
        "top": {"wide": [0, -210], "phone": [0, -230]},
        "left": {"wide": [-226, -106], "phone": [0, 158]},
        "right": {"wide": [226, -106], "phone": [0, 188]},
    },
    "things": {
        "olga": {"kind": "Waiter", "at": [-7, 7], "phone": [-10, 10], "name": "Olga", "tag": "over", "opts": {"face": "right", "skin": "light", "hair": "#a5632f"}},
        "hob": {"kind": "Cook", "at": [-5, 5], "phone": [-8, 8], "opts": {"person": False}},   # the stove of Olga in step 5
        "rail": {"kind": "Rail", "at": [0, 0], "phone": [1, -1], "name": "Order rail", "opts": {"slots": 2}},
        "c1": {"kind": "Cook", "at": [0, -9], "phone": [1, -9], "name": "Dan", "opts": COOK1},
        "c2": {"kind": "Cook", "at": [9, 0], "phone": [9, -1], "name": "Clara", "opts": COOK2},
        "c3": {"kind": "Cook", "at": [-7, -9], "phone": [-10, 2], "name": "Eric", "opts": COOK3},
        "c4": {"kind": "Cook", "at": [9, 7], "phone": [-2, 10], "name": "Noah", "opts": COOK4},
        "bin": {"kind": "Bin", "at": [-5, 5], "phone": [-8, 8]},             # the bin of the discard policies
    },
    "links": {
        "r1": ["rail", "c1", {"heads": "end"}],
        "r2": ["rail", "c2", {"heads": "end"}],
        "w3": ["olga", "c3", {"heads": "end"}],
        "w4": ["olga", "c4", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the break, seven orders and four rules
            "part": 0,
            "title": "The rail fills before Eric and Noah get a call",
            "chips": ["Core 2, maximum 4, a queue of 2", "Cooks, rail, more cooks, rejection", "Order 7 gets no place"],
            "show": ["olga", "rail", "c1", "c2"],
            "beats": [
                {"say": "Your food truck stands at a concert. In the break, seven orders arrive together.",
                 "mark": ["olga"],
                 "notes": [["top", "seven tasks arrive together", "plain"]]},
                {"say": "Dan and Clara always work here. In the code, they are the core threads, and the rail is the queue.",
                 "mark": ["c1", "c2"],
                 "notes": [["left", "core size: 2", "sand"], ["right", "maximum: 4", "sand"], ["top", "the queue has room for 2 tasks", "sand"]]},
                {"say": "Orders 1 and 2 go to them, and orders 3 and 4 go on the rail.",
                 "voice": "Orders one and two go to them, and orders three and four go on the rail.",
                 "set": {"c1": WORK("1"), "c2": WORK("2"), "rail": {"orders": ["3", "4"]}},
                 "mark": ["rail"],
                 "notes": [["top", "rule 1: a core thread; rule 2: the queue", "plain"]]},
                {"say": "Now the rail is full. So Olga phones two temporary cooks, Eric and Noah, for orders 5 and 6.",
                 "voice": "Now the rail is full. So Olga phones two temporary cooks, Eric and Noah, for orders five and six.",
                 "add": ["c3", "c4"], "set": {"c3": WORK("5"), "c4": WORK("6")},
                 "mark": ["c3", "c4"], "move": [["w3", "req", 2600], ["w4", "req", 3400]],
                 "notes": [["top", "rule 3: a new thread, up to the maximum", "plain"]]},
                {"say": "Order 7 finds no cook and no room, so that guest leaves. And the guest of order 3 still waits.",
                 "voice": "Order seven finds no cook and no room, so that guest leaves. And the guest of order three still waits.",
                 "mark": ["olga"],
                 "notes": [["top", "rule 4: the rejection of order 7", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the guest of order 3 is angry
            "part": 1,
            "title": "Order 3 came third and ended fifth",
            "chips": ["The task that starts a thread", "It runs first, with no queue", "Code that needs the sequence"],
            "show": ["olga", "rail", "c1", "c2", "c3", "c4"],
            "set": FULL,
            "beats": [
                {"say": "The guest of order 3 is angry: two people came later, and they eat first. Why?",
                 "voice": "The guest of order three is angry: two people came later, and they eat first. Why?",
                 "mark": ["rail"],
                 "notes": [["top", "orders 3 and 4 came before 5 and 6", "plain"]]},
                {"say": "Olga phoned Eric for order 5, so he makes it first. That order never touched the rail.",
                 "voice": "Olga phoned Eric for order five, so he makes it first. That order never touched the rail.",
                 "mark": ["c3"], "move": [["w3", "req", 900], ["w3", "req", 3400]],
                 "notes": [["left", "order 5 goes to Eric directly", "plain"]]},
                {"say": "Orders 1, 2, 5 and 6 end at 510 to 527 ms. Only then does a cook take order 3.",
                 "voice": "Orders one, two, five and six end after about half a second. Only then does a cook take order three.",
                 "set": {"rail": {"orders": ["", ""]}, "c1": WORK("3"), "c2": WORK("4"), "c3": IDLE, "c4": IDLE},
                 "mark": ["c1"], "move": [["r1", "req", 4600], ["r2", "req", 5100]],
                 "notes": [["top", "1, 2, 5 and 6: at 510 to 527 ms", "plain"]]},
                {"say": "So order 3 came third and ended fifth. If the sequence matters, use a pool of one thread.",
                 "voice": "So order three came third and ended fifth. If the sequence matters, use a pool of one thread.",
                 "mark": ["c1"],
                 "notes": [["top", "orders 3 and 4: at 1,013 to 1,035 ms", "danger"]]},
                {"say": "Dan has an idea: a longer rail, and nobody leaves hungry. Is he right?",
                 "mark": ["rail"],
                 "notes": [["left", "a queue with more room?", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: the rail with no end
            "part": 2,
            "title": "With a rail that has no end, nobody phones Eric and Noah",
            "chips": ["`newFixedThreadPool(n)`", "2 threads, and five tasks wait", "The queue hides an overload"],
            "show": ["olga", "rail", "c1", "c2"],
            "set": {"rail": {"slots": 6}},
            "beats": [
                {"say": "So you build a rail with no end. In the code, that is `newFixedThreadPool`: a queue with no limit.",
                 "voice": "So you build a rail with no end. In the code, that is new fixed thread pool: a queue with no limit.",
                 "mark": ["rail"],
                 "notes": [["top", "a queue with no limit", "sand"], ["left", "core size: 2", "plain"], ["right", "maximum: 4", "plain"]]},
                {"say": "The same seven orders come. Dan and Clara cook two, and five hang on the rail.",
                 "set": {"c1": WORK("1"), "c2": WORK("2"), "rail": {"orders": ["3", "4", "5", "6", "7"]}},
                 "mark": ["rail"],
                 "notes": [["top", "2 threads, and five tasks wait", "plain"]]},
                {"say": "Olga phones only when the rail is full. This rail is never full, so Eric and Noah stay at home.",
                 "mark": ["olga"],
                 "notes": [["right", "the maximum of 4 does nothing", "danger"]]},
                {"say": "The last guest waits for 2,036 ms, and no error tells you about the overload.",
                 "voice": "The last guest waits for about two seconds, and no error tells you about the overload.",
                 "set": {"c1": WORK("7"), "c2": IDLE, "rail": {"orders": []}},
                 "mark": ["c1"], "move": [["r1", "req", 0], ["r2", "req", 400], ["r1", "req", 1700], ["r2", "req", 2100], ["r1", "req", 2800]],
                 "notes": [["top", "all seven: 2,036 to 2,047 ms", "plain"]]},
                {"say": "A line that only grows is no help. What if you take the rail away?", "mark": ["rail"]},
            ],
        },
        {   # chapter 4, part 4: no rail at all
            "part": 3,
            "title": "No room on the rail: a cook for each order, or a rejection",
            "chips": ["`SynchronousQueue`", "4 threads, and 3 rejected tasks", "A maximum with no real limit"],
            "callout": ["next", "Rule", "Give the queue a limit and choose the maximum, so the pool can tell you about an overload."],
            "show": ["olga", "rail", "c1", "c2", "c3", "c4"],
            "set": {"rail": {"slots": 0}},
            "beats": [
                {"say": "Now Olga gives each order directly to a cook. In the code, that is a `SynchronousQueue`.",
                 "voice": "Now Olga gives each order directly to a cook. In the code, that is a synchronous queue.",
                 "mark": ["rail"],
                 "notes": [["top", "a SynchronousQueue: a direct handoff", "sand"]]},
                {"say": "Four orders get four cooks, and three guests leave with no food.",
                 "set": {"c1": WORK("1"), "c2": WORK("2"), "c3": WORK("3"), "c4": WORK("4")},
                 "mark": ["olga"], "move": [["w3", "req", 0], ["w4", "req", 700]],
                 "notes": [["top", "orders 5, 6 and 7: rejected", "danger"]]},
                {"say": "`newCachedThreadPool` has this queue and no real maximum. So each order of a burst gets a new cook in one small truck.",
                 "voice": "New cached thread pool has this queue and no real maximum. So each order of a burst gets a new cook in one small truck.",
                 "mark": ["c3", "c4"],
                 "notes": [["right", "maximum: no real limit", "danger"]]},
                {"say": "So you set two limits: one for the rail, and one for the cooks.",
                 "set": {"rail": {"slots": 2}}, "mark": ["rail"],
                 "notes": [["top", "a limit for the queue and for the threads", "mint"], ["right", "maximum: 4", "mint"]]},
                {"say": "Then order 7 has no place again. Who tells the guest?",
                 "voice": "Then order seven has no place again. Who tells the guest?",
                 "mark": ["olga"],
                 "notes": [["left", "order 7: what now?", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: the rule for order 7
            "part": 4,
            "title": "When the truck is full, a rule decides who pays",
            "chips": ["`RejectedExecutionHandler`", "Throw, run on the caller, or drop", "A lost task, with no sign"],
            "show": ["olga", "rail", "c1", "c2", "c3", "c4"],
            "set": FULL,
            "beats": [
                {"say": "The first rule is loud: Olga gets an error, and she tells the guest. In the code, that is `AbortPolicy`.",
                 "voice": "The first rule is loud: Olga gets an error, and she tells the guest. In the code, that is the abort policy.",
                 "mark": ["olga"],
                 "notes": [["top", "AbortPolicy: an exception in the caller", "plain"]]},
                {"say": "With `CallerRunsPolicy`, Olga cooks order 7.",
                 "voice": "With the caller runs policy, Olga cooks order seven.",
                 "add": ["hob"], "set": {"hob": WORK("7")}, "mark": ["olga"],
                 "notes": [["top", "CallerRunsPolicy: task 7 runs on main", "plain"]]},
                {"say": "At the stove, she takes no new order, so the line slows down. That is back-pressure.",
                 "voice": "At the stove, she takes no new order, so the line slows down. That is back pressure.",
                 "mark": ["olga"],
                 "notes": [["top", "back-pressure: the caller slows down", "mint"]]},
                {"say": "The two discard policies drop an order into the bin. The guest waits for food that never comes.",
                 "remove": ["hob"], "add": ["bin"], "set": {"bin": {"ticket": "7"}}, "mark": ["bin"],
                 "notes": [["top", "DiscardPolicy: task 7 never runs", "danger"]]},
                {"say": "So you choose a rule that tells somebody. And then the music starts again.",
                 "remove": ["bin"], "mark": ["olga"],
                 "notes": [["top", "count each rejection, and then throw", "mint"]]},
            ],
        },
        {   # chapter 6, part 6: the break is over, and the next break comes
            "part": 5,
            "title": "After the break, the temporary cooks go home",
            "chips": ["The keep-alive time", "From 4 threads back to 2", "Two sizes are hard to predict"],
            "show": ["olga", "rail", "c1", "c2", "c3", "c4"],
            "beats": [
                {"say": "The break is over, and four cooks have no order. Do you pay all four tonight?",
                 "mark": ["c3", "c4"],
                 "notes": [["top", "4 idle threads", "plain"]]},
                {"say": "No. Eric and Noah go home after 300 ms with no order.",
                 "voice": "No. Eric and Noah go home after three hundred milliseconds with no order.",
                 "mark": ["c3", "c4"],
                 "notes": [["top", "keep-alive time: 300 ms", "sand"]]},
                {"say": "At 639 ms, only Dan and Clara are there, and they stay.",
                 "voice": "After that, only Dan and Clara are there, and they stay.",
                 "remove": ["c3", "c4"], "mark": ["c1", "c2"],
                 "notes": [["top", "at 639 ms: back at the core size of 2", "mint"]]},
                {"say": "For a pool that answers requests, make the core size equal to the maximum. Then you can predict the pool.",
                 "mark": ["c1", "c2"],
                 "notes": [["top", "core size = maximum, and a limited queue", "mint"]]},
                {"say": "In the next break, order 7 gets a clear no, and order 3 gets its food. What does your pool do with order 7?",
                 "voice": "In the next break, order seven gets a clear no, and order three gets its food. What does your pool do with order seven?",
                 "mark": ["olga"],
                 "notes": [["left", "a limit for the queue", "mint"], ["right", "a rejection that you can count", "mint"]]},
            ],
        },
    ],
}
