"""The stage of lesson conc-05: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc05.py reads STAGE and writes it as the key "stage" of the record.

The scene is the analogy of the lesson: the kitchen of a restaurant. Waiters add orders to a rail, and cooks take them.
The rail is the shared queue, and the key of the rail is its monitor (the text names it, the scene does not draw it). A cook or a waiter in `wait()` sits on the bench: the bench is
the wait set. A person who stands at the rail is at work, or in the line for the key (the entry set). The bell is
`notifyAll()`. A thread that goes to the bench leaves its place on the floor. Each number in the text below is a number
of the lesson text.

How code is said: `wait()` is "wait", `notify()` is "notify", `notifyAll()` is "notify all", `dishReady` is "dish
ready", `ArrayBlockingQueue` is "array blocking queue", ms is "milliseconds".

The rail is in the middle. The waiters are on the two axes at the left, and the cooks are on the two axes at the right.
The bell and the bench are on the centre line.
"""

W1, W2, C1, C2 = "w1", "w2", "c1", "c2"      # "req" is an order to the rail, "back" is an order to a cook, "ping" is a look at the rail
ALL = ["rail", "bell", "bench", "wa", "wb", "ca", "cb"]


def cook(at, phone, name, **o):
    return {"kind": "Chef", "at": at, "phone": phone, "name": name, "opts": {"face": "left", **o}}


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen. An order rail stands in the middle, with two waiters at the left and two cooks at the "
           "right. A bell stands behind the rail, and a long bench stands in front of it.",
    "legend": [["an order", "req"], ["an order that a cook takes", "back"]],
    "view": {"wide": [-350, -190, 700, 406], "phone": [-170, -220, 340, 486]},
    "slots": {
        "left": {"wide": [-236, 4], "phone": [0, -202]},
        "right": {"wide": [236, 4], "phone": [0, -171]},
        "bl": {"wide": [-222, 174], "phone": [0, 204]},
        "br": {"wide": [222, 174], "phone": [0, 235]},
    },
    "things": {
        "rail": {"kind": "Rail", "at": [0, 0], "phone": [0, 0], "name": "Order rail", "tag": "over", "opts": {"slots": 3}},
        "bell": {"kind": "Bell", "at": [-8, 8], "phone": [-7, 7], "name": "Bell", "tag": "over"},
        "bench": {"kind": "Bench", "at": [9, -9], "phone": [9, -9], "name": "Bench"},
        "wa": {"kind": "Waiter", "at": [-12, 0], "phone": [-9, 0], "name": "Waiter 1", "opts": {"face": "right", "skin": "light", "hair": "#5a3a24"}},
        "wb": {"kind": "Waiter", "at": [0, -12], "phone": [0, -9], "name": "Waiter 2", "opts": {"face": "right", "skin": "deep", "hair": "#1f1a17", "bun": True}},
        "ca": cook([0, 12], [0, 9], "Cook 1", skin="deep", hair="#1f1a17"),
        "cb": cook([12, 0], [9, 0], "Cook 2", skin="light", hair="#5a3a24"),
    },
    "links": {
        "w1": ["wa", "rail"],
        "w2": ["wb", "rail"],
        "c1": ["rail", "ca"],
        "c2": ["rail", "cb"],
    },
    "steps": [
        {   # part 1: wait for an order with wait(), not with a loop
            "part": 0,
            "title": "The cook on the bench uses no CPU, and the cook who looks does",
            "chips": ["`lock.wait()`", "The thread gives the lock back", "A loop keeps one core busy"],
            "show": ALL,
            "beats": [
                {"say": "The rail is empty, and two cooks wait for an order.",
                 "mark": ["ca", "cb"],
                 "notes": [["right", "a cook is a thread", "sand"]]},
                {"say": "Cook 1 looks at the rail again and again. In 1 second, that costs 1,016 ms of CPU.",
                 "voice": "Cook one looks at the rail again and again. In one second, that costs one thousand sixteen milliseconds of CPU.",
                 "mark": ["ca"], "move": [[C1, "ping", 0, "back"], [C1, "ping", 1000, "back"], [C1, "ping", 2000, "back"], [C1, "ping", 3000, "back"]],
                 "notes": [["right", "a busy wait: 1,016 ms of CPU", "danger"]]},
                {"say": "Cook 2 finds the rail empty, puts the key back, and sits on the bench: 0 ms of CPU.",
                 "voice": "Cook two finds the rail empty, puts the key back, and sits on the bench: zero milliseconds of CPU.",
                 "remove": ["cb"], "set": {"bench": {"sit": ["cook"]}}, "mark": ["bench"],
                 "notes": [["br", "on the bench: 0 ms of CPU", "mint"]]},
                {"say": "That is `wait()`: it gives the lock back, it sleeps, and then it takes the lock again.",
                 "voice": "That is wait: it gives the lock back, it sleeps, and then it takes the lock again.",
                 "mark": ["bench"],
                 "notes": [["bl", "the bench is the wait set", "sand"]]},
                {"say": "A waiter adds an order and rings the bell, `notifyAll()`. What does the bell promise?",
                 "voice": "A waiter adds an order and rings the bell, notify all. What does the bell promise?",
                 "mark": ["bell"], "set": {"rail": {"orders": ["1"]}, "bell": {"ringing": True}}, "move": [[W1, "req", 0]],
                 "notes": [["left", "the bell is notifyAll()", "sand"]]},
            ],
        },
        {   # part 2: a second cook: put each wait() in a loop
            "part": 1,
            "title": "The bell wakes two cooks for one order",
            "chips": ["`while (rail.isEmpty())`", "Look again after each wake-up", "An `if` looks only one time"],
            "callout": ["next", "Rule", "Put each `wait()` in a `while` loop that tests the condition again."],
            "show": ["rail", "bell", "bench"],
            "set": {"bench": {"sit": ["cook", "cook"]}},
            "beats": [
                {"say": "Two cooks sit on the bench, and one order comes. The bell wakes the two cooks.",
                 "mark": ["bell"], "set": {"rail": {"orders": ["1"]}, "bell": {"ringing": True}},
                 "notes": [["left", "one order, one notifyAll()", "plain"]]},
                {"say": "Cook 1 takes the order. Cook 2 comes next, and the rail is empty.",
                 "voice": "Cook one takes the order. Cook two comes next, and the rail is empty.",
                 "add": ["ca", "cb", "wa", "wb"], "set": {"bench": {"sit": []}, "bell": {"ringing": False}, "rail": {"orders": []}},
                 "mark": ["ca", "cb"], "move": [[C1, "back", 0], [C2, "ping", 2400, "back"]],
                 "notes": [["right", "cook 1 took order-1", "mint"]]},
                {"say": "The program throws an exception. The `if` of cook 2 looked one time only, before the wait.",
                 "voice": "The program throws an exception. The if statement of cook two looked one time only, before the wait.",
                 "mark": ["cb"],
                 "notes": [["br", "cook 2: NoSuchElementException", "danger"]]},
                {"say": "With the word `while`, cook 2 looks again, finds no order, and sits down.",
                 "voice": "With the word while, cook two looks again, finds no order, and sits down.",
                 "remove": ["cb"], "set": {"bench": {"sit": ["cook"]}}, "mark": ["bench"],
                 "notes": [["br", "while: look again, and wait", "mint"]]},
                {"say": "A thread can even wake with no bell. So a wake-up is a hint, and not a promise.",
                 "mark": ["bench"],
                 "notes": [["bl", "no bell: a spurious wakeup", "plain"]]},
            ],
        },
        {   # part 3: a woken thread must get the lock again
            "part": 2,
            "title": "After the bell, the cook stands in line for the key: 511 ms",
            "chips": ["`lock.notifyAll()`", "From `WAITING` to `BLOCKED`", "A second thread is faster"],
            "show": ["rail", "bell", "bench", "wa", "wb", "ca"],
            "set": {"bench": {"sit": ["cook"]}, "rail": {"orders": ["1"]}},
            "beats": [
                {"say": "Waiter 2 rings the bell, and keeps the key.",
                 "voice": "Waiter two rings the bell, and keeps the key.",
                 "mark": ["wb"], "set": {"bell": {"ringing": True}}, "move": [[W2, "req", 0]],
                 "notes": [["bl", "waiter 2 has the key", "plain"]]},
                {"say": "The cook gets up, but cannot start. The cook stands in line for the key, and the state is now `BLOCKED`.",
                 "voice": "The cook gets up, but cannot start. The cook stands in line for the key, and the state is now blocked.",
                 "add": ["cb"], "set": {"bench": {"sit": []}, "bell": {"ringing": False}}, "mark": ["cb"],
                 "notes": [["br", "after the bell: BLOCKED", "danger"]]},
                {"say": "In our demo, the waiter kept the key, and the cook stood there for 511 ms.",
                 "voice": "In our demo, the waiter kept the key, and the cook stood there for five hundred eleven milliseconds.",
                 "mark": ["wb", "cb"],
                 "notes": [["br", "BLOCKED for 511 ms", "danger"]]},
                {"say": "So a monitor has two groups: the bench is the wait set, and the line is the entry set.",
                 "mark": ["bench", "cb"],
                 "notes": [["left", "the bench: WAITING", "plain"], ["right", "the line: BLOCKED", "plain"]]},
                {"say": "A faster thread in the line can take the order first. That is why the loop looks again.",
                 "mark": ["ca"], "set": {"rail": {"orders": []}}, "move": [[C1, "back", 0]],
                 "notes": [["right", "cook 1 was faster", "danger"]]},
            ],
        },
        {   # part 4: change the data first, and wait for the data
            "part": 3,
            "title": "The bell rings before the waiter sits down, and nobody hears it",
            "chips": ["`while (!dishReady)`", "Write the data, then notify", "A wait for the signal alone"],
            "callout": ["next", "Rule", "Change the data first, and then notify. Wait for the data, and not for the signal."],
            "show": ALL,
            "set": {"rail": {"name": "Dishes"}},
            "beats": [
                {"say": "Now turn it around: a cook rings the bell when a dish is ready, and a waiter waits.",
                 "mark": ["ca", "wb"],
                 "notes": [["right", "the kitchen: the dish is ready", "plain"], ["bl", "the waiter waits for the dish", "plain"]]},
                {"say": "But the dish is ready early. The bell rings, and nobody sits on the bench.",
                 "mark": ["bell"], "set": {"bell": {"ringing": True}},
                 "notes": [["left", "a signal, and nobody waits", "danger"]]},
                {"say": "Then the waiter sits down to wait for the bell. After 2 seconds, the waiter still sits there.",
                 "voice": "Then the waiter sits down to wait for the bell. After two seconds, the waiter still sits there.",
                 "remove": ["wb"], "set": {"bell": {"ringing": False}, "bench": {"sit": ["waiter"]}}, "mark": ["bench"],
                 "notes": [["bl", "after 2,019 ms: WAITING", "danger"]]},
                {"say": "This is a lost wake-up. A bell has no memory, but a field has: first set `dishReady`, then ring.",
                 "voice": "This is a lost wake-up. A bell has no memory, but a field has: first set dish ready, then ring.",
                 "mark": ["ca"], "set": {"rail": {"orders": ["ok"]}},
                 "notes": [["right", "dishReady = true, then notifyAll()", "mint"]]},
                {"say": "Now the waiter reads the field first, and does not sit down at all.",
                 "add": ["wb"], "set": {"bench": {"sit": []}}, "mark": ["wb"],
                 "notes": [["bl", "with the field: 8 to 9 ms", "mint"]]},
            ],
        },
        {   # part 5: two kinds of threads on one monitor: use notifyAll()
            "part": 4,
            "title": "`notify()` wakes one thread, and it can be the wrong one",
            "chips": ["`notify()` or `notifyAll()`", "One bench for two conditions", "All threads wait"],
            "show": ALL,
            "set": {"rail": {"slots": 2, "orders": []}},
            "beats": [
                {"say": "This rail has room for one order only. So the waiters must also wait.",
                 "mark": ["rail"], "set": {"rail": {"slots": 1, "orders": ["1"]}}, "move": [[W1, "req", 2600]],
                 "notes": [["left", "waiters wait for room", "plain"], ["right", "cooks wait for an order", "plain"]]},
                {"say": "All who wait share one bench, and `notify()` wakes only one of them. Nobody knows which one.",
                 "voice": "All who wait share one bench, and notify wakes only one of them. Nobody knows which one.",
                 "remove": ["wb", "cb"], "set": {"bench": {"sit": ["waiter", "cook"]}}, "mark": ["bench"],
                 "notes": [["bl", "one bench for two conditions", "plain"]]},
                {"say": "Cook 1 takes the order, and wakes cook 2: the wrong thread. Cook 2 finds nothing, and sits down.",
                 "voice": "Cook one takes the order, and wakes cook two: the wrong thread. Cook two finds nothing, and sits down.",
                 "set": {"rail": {"orders": []}}, "mark": ["ca"], "move": [[C1, "back", 0]],
                 "notes": [["br", "notify() woke a cook, not a waiter", "danger"]]},
                {"say": "At the end, all four sit there, and nobody rings the bell.",
                 "remove": ["ca", "wa"], "set": {"bench": {"sit": ["waiter", "waiter", "cook", "cook"]}}, "mark": ["bench"],
                 "notes": [["br", "notify(): stopped after 5 orders", "danger"]]},
                {"say": "With `notifyAll()`, each thread looks for itself. That kitchen cooked 525,930 orders, and did not stop.",
                 "voice": "With notify all, each thread looks for itself. That kitchen cooked more than five hundred thousand orders, and did not stop.",
                 "add": ["wa", "wb", "ca", "cb"], "set": {"bench": {"sit": []}, "bell": {"ringing": True}, "rail": {"orders": ["2"]}},
                 "mark": ["bell"], "move": [[W1, "req", 600], [C1, "back", 1700], [W2, "req", 2900], [C2, "back", 4000]],
                 "notes": [["bl", "notifyAll(): 525,930 orders", "mint"]]},
            ],
        },
        {   # part 6: build the bounded buffer in three steps
            "part": 5,
            "title": "Each method has three steps: a guard, an act and a signal",
            "chips": ["`put` and `take`", "Guard, act, signal", "A test that passes by luck"],
            "show": ALL,
            "set": {"rail": {"slots": 3, "orders": ["1", "2", "3"], "name": "Bounded buffer"}},
            "beats": [
                {"say": "This rail is a bounded buffer: a queue with a fixed number of places.",
                 "mark": ["rail"],
                 "notes": [["left", "put: a producer", "sand"], ["right", "take: a consumer", "sand"]]},
                {"say": "A waiter adds an item in three steps. The guard comes first: while the rail is full, wait.",
                 "remove": ["wb"], "set": {"bench": {"sit": ["waiter"]}}, "mark": ["bench"],
                 "notes": [["bl", "1. while (full) wait()", "plain"]]},
                {"say": "Then comes the act: add the item. The signal is last: ring the bell for all.",
                 "add": ["wb"], "set": {"bench": {"sit": []}, "rail": {"orders": ["2", "3", "4"]}, "bell": {"ringing": True}},
                 "mark": ["bell"], "move": [[C1, "back", 0], [W2, "req", 1400]],
                 "notes": [["bl", "2. add the item, 3. notifyAll()", "mint"]]},
                {"say": "A cook takes an item with the same three steps, and only the guard is different.",
                 "mark": ["cb"], "set": {"rail": {"orders": ["3", "4"]}, "bell": {"ringing": False}}, "move": [[C2, "back", 600]],
                 "notes": [["br", "while (empty) wait()", "mint"]]},
                {"say": "In real code, use `ArrayBlockingQueue`. Its source has the same loop, and now you can read it.",
                 "voice": "In real code, use array blocking queue. Its source has the same loop, and now you can read it.",
                 "mark": ["rail"], "set": {"rail": {"name": "ArrayBlockingQueue"}},
                 "notes": [["br", "in real code: ArrayBlockingQueue", "mint"]]},
            ],
        },
    ],
}
