"""The stage of lesson conc-05: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the breakfast room of your hotel, with an order rail, a bell and a bench.
  The people      Lena and Finn bring the orders, and Hugo and Iris cook them.
  The stake       the guests leave at nine, with or without an egg. An order that nobody sees is an egg that nobody gets.
  The search      Hugo looks at an empty rail all the time, and Iris takes an order that is not there.
  The first fix   a bell: it rings too early, or it wakes the wrong person, and then all four sit on the bench.
  The turn        each person looks again after each bell (while), writes the data first, and rings for all.
  The return      at nine, each guest has an egg, and the rail of your code is an ArrayBlockingQueue.

What each object is in code: each person is a thread, the rail is the shared queue, the key of the rail is the lock (the
text names it, the scene does not draw it), the bench is the wait set, the line at the rail is the entry set, the bell is
`notifyAll()`, the small bell is `notify()`, and the note of Hugo is the field `dishReady`. A person who goes to the bench
leaves the place on the floor (the bench draws a dark and a light person in turn, so Iris and Finn are dark). Each number in the text below is a number of the lesson text.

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
    "alt": "An isometric kitchen of a hotel. An order rail stands in the middle, with two waiters at the left and two cooks at the "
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
        "wa": {"kind": "Waiter", "at": [-12, 0], "phone": [-9, 0], "name": "Lena", "opts": {"face": "right", "skin": "light", "hair": "#5a3a24", "bun": True}},
        "wb": {"kind": "Waiter", "at": [0, -12], "phone": [0, -9], "name": "Finn", "opts": {"face": "right", "skin": "deep", "hair": "#1f1a17"}},
        "ca": cook([0, 12], [0, 9], "Hugo", skin="light", hair="#5a3a24"),
        "cb": cook([12, 0], [9, 0], "Iris", skin="deep", hair="#1f1a17"),
    },
    "links": {
        "w1": ["wa", "rail"],
        "w2": ["wb", "rail"],
        "c1": ["rail", "ca"],
        "c2": ["rail", "cb"],
    },
    "steps": [
        {   # chapter 1, part 1: an empty rail, and two ways to wait
            "part": 0,
            "title": "Hugo looks at the empty rail all the time, and Iris sits down",
            "chips": ["`lock.wait()`", "The thread gives the lock back", "A loop keeps one core busy"],
            "show": ALL,
            "beats": [
                {"say": "It is breakfast time in your hotel. The guests leave at nine, with or without an egg.",
                 "mark": ["rail"],
                 "notes": [["left", "the rail is a shared queue", "sand"]]},
                {"say": "Lena and Finn bring the orders to a rail, and Hugo and Iris cook them. Each of them is a thread.",
                 "mark": ["ca", "cb"],
                 "notes": [["right", "a cook is a thread", "sand"]]},
                {"say": "The rail is empty. Hugo looks again and again: 1,016 ms of CPU in 1 second.",
                 "voice": "The rail is empty. Hugo looks again and again: about one second of CPU in each second.",
                 "mark": ["ca"], "move": [[C1, "ping", 0, "back"], [C1, "ping", 1000, "back"], [C1, "ping", 2000, "back"], [C1, "ping", 3000, "back"]],
                 "notes": [["right", "a busy wait: 1,016 ms of CPU", "danger"]]},
                {"say": "Iris sits on the bench until somebody rings the bell: 0 ms. In the code, that is `wait()`.",
                 "voice": "Iris sits on the bench until somebody rings the bell: zero milliseconds. In the code, that is wait.",
                 "remove": ["cb"], "set": {"bench": {"sit": ["cook"]}}, "mark": ["bench"],
                 "notes": [["br", "wait(): 0 ms of CPU", "mint"], ["bl", "the bench is the wait set", "sand"]]},
                {"say": "Lena adds an order and rings the bell, `notifyAll()`. But what if two cooks sit there?",
                 "voice": "Lena adds an order and rings the bell, notify all. But what if two cooks sit there?",
                 "mark": ["bell"], "set": {"rail": {"orders": ["1"]}, "bell": {"ringing": True}}, "move": [[W1, "req", 0]],
                 "notes": [["left", "the bell is notifyAll()", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: two cooks, one order, and the look after the bell
            "part": 1,
            "title": "The bell wakes two cooks for one order",
            "chips": ["`while (rail.isEmpty())`", "Look again after each wake-up", "An `if` looks only one time"],
            "callout": ["next", "Rule", "Put each `wait()` in a `while` loop that tests the condition again."],
            "show": ["rail", "bell", "bench"],
            "set": {"bench": {"sit": ["cook", "cook"]}},
            "beats": [
                {"say": "Now Hugo also sits on the bench. One order comes, and the bell wakes the two cooks.",
                 "mark": ["bell"], "set": {"rail": {"orders": ["1"]}, "bell": {"ringing": True}},
                 "notes": [["left", "one order, one notifyAll()", "plain"]]},
                {"say": "Hugo takes the order. Iris comes next, and she puts her hand on an empty rail.",
                 "add": ["ca", "cb", "wa", "wb"], "set": {"bench": {"sit": []}, "bell": {"ringing": False}, "rail": {"orders": []}},
                 "mark": ["ca", "cb"], "move": [[C1, "back", 0], [C2, "ping", 2400, "back"]],
                 "notes": [["right", "Hugo took order-1", "mint"]]},
                {"say": "The program throws an exception. Iris looked only one time, with an `if`, before she sat down.",
                 "voice": "The program throws an exception. Iris looked only one time, with an if, before she sat down.",
                 "mark": ["cb"],
                 "notes": [["br", "cook-2: NoSuchElementException", "danger"]]},
                {"say": "So now she looks again each time that she gets up. In the code, `while` takes the place of `if`.",
                 "voice": "So now she looks again each time that she gets up. In the code, the word while takes the place of if.",
                 "remove": ["cb"], "set": {"bench": {"sit": ["cook"]}}, "mark": ["bench"],
                 "notes": [["br", "while: look again, and wait", "mint"]]},
                {"say": "The bell is a hint, and not a promise. But why was Hugo faster than Iris?",
                 "mark": ["ca"],
                 "notes": [["bl", "a wake-up is only a hint", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: the line for the key
            "part": 2,
            "title": "After the bell, Iris stands in line for the key: 511 ms",
            "chips": ["`lock.notifyAll()`", "From `WAITING` to `BLOCKED`", "A second thread is faster"],
            "show": ["rail", "bell", "bench", "wa", "wb", "ca"],
            "set": {"bench": {"sit": ["cook"]}, "rail": {"orders": ["1"]}},
            "beats": [
                {"say": "Only the person with the key can touch the rail. In the code, that key is the lock.",
                 "mark": ["rail"],
                 "notes": [["left", "one rail, one key: the lock", "sand"]]},
                {"say": "Finn rings the bell, and he keeps the key in his hand.",
                 "mark": ["wb"], "set": {"bell": {"ringing": True}}, "move": [[W2, "req", 0]],
                 "notes": [["bl", "Finn has the key", "plain"]]},
                {"say": "Iris gets up, but she cannot start. She stands in line for 511 ms, and her state is `BLOCKED`.",
                 "voice": "Iris gets up, but she cannot start. She stands in line for about half a second, and her state is blocked.",
                 "add": ["cb"], "set": {"bench": {"sit": []}, "bell": {"ringing": False}}, "mark": ["cb"],
                 "notes": [["br", "BLOCKED for 511 ms", "danger"]]},
                {"say": "So a lock has two groups. The bench is the wait set, and the line is the entry set.",
                 "mark": ["bench", "cb"],
                 "notes": [["left", "the bench: WAITING", "plain"], ["right", "the line: BLOCKED", "plain"]]},
                {"say": "Hugo was first in that line, and he took the order. And what if the bell rings too early?",
                 "mark": ["ca"], "set": {"rail": {"orders": []}}, "move": [[C1, "back", 0]],
                 "notes": [["right", "Hugo was faster", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: the bell is early, and the note helps
            "part": 3,
            "title": "The bell rings before Finn sits down, and nobody hears it",
            "chips": ["`while (!dishReady)`", "Write the data, then notify", "A wait for the signal alone"],
            "callout": ["next", "Rule", "Change the data first, and then notify. Wait for the data, and not for the signal."],
            "show": ALL,
            "set": {"rail": {"name": "Dishes"}},
            "beats": [
                {"say": "Now Finn needs a dish for his guest, and Hugo rings when the dish is ready.",
                 "mark": ["ca", "wb"],
                 "notes": [["right", "the kitchen: the dish is ready", "plain"], ["bl", "Finn waits for the dish", "plain"]]},
                {"say": "But Hugo is early: the bell rings, and nobody sits on the bench.",
                 "mark": ["bell"], "set": {"bell": {"ringing": True}},
                 "notes": [["left", "a signal, and nobody waits", "danger"]]},
                {"say": "Then Finn sits down and waits for the bell. After 2 seconds, he still sits there, and the egg is cold.",
                 "voice": "Then Finn sits down and waits for the bell. After two seconds, he still sits there, and the egg is cold.",
                 "remove": ["wb"], "set": {"bell": {"ringing": False}, "bench": {"sit": ["waiter"]}}, "mark": ["bench"],
                 "notes": [["bl", "a lost wake-up: 2,019 ms, WAITING", "danger"]]},
                {"say": "A bell has no memory. So Hugo first leaves a note, the field `dishReady`, and then he rings.",
                 "voice": "A bell has no memory. So Hugo first leaves a note, the field dish ready, and then he rings.",
                 "mark": ["ca"], "set": {"rail": {"orders": ["ok"]}},
                 "notes": [["right", "dishReady = true, then notifyAll()", "mint"]]},
                {"say": "Finn reads the note first, and he does not sit down at all. But soon the rail is full.",
                 "add": ["wb"], "set": {"bench": {"sit": []}}, "mark": ["wb"],
                 "notes": [["bl", "with the field: 8 to 9 ms", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: the small bell wakes the wrong person, and the kitchen stops
            "part": 4,
            "title": "`notify()` wakes one person, and it can be the wrong one",
            "chips": ["`notify()` or `notifyAll()`", "One bench for two conditions", "All threads wait"],
            "show": ALL,
            "set": {"rail": {"slots": 1, "orders": ["1"]}},
            "beats": [
                {"say": "The rail has room for one order only. So Lena and Finn wait for room, and the cooks wait for an order.",
                 "mark": ["rail"], "move": [[W2, "req", 2600]],
                 "notes": [["left", "waiters wait for room", "plain"], ["right", "cooks wait for an order", "plain"]]},
                {"say": "All four share one bench. Hugo tries a small bell, `notify()`: it wakes only one person.",
                 "voice": "All four share one bench. Hugo tries a small bell, notify: it wakes only one person.",
                 "remove": ["wa", "cb"], "set": {"bench": {"sit": ["cook", "waiter"]}}, "mark": ["bench"],
                 "notes": [["bl", "one bench for two conditions", "plain"]]},
                {"say": "He takes an order, and his bell wakes Iris: the wrong person.",
                 "set": {"rail": {"orders": []}}, "mark": ["ca"], "move": [[C1, "back", 0]],
                 "notes": [["br", "notify() woke a cook, not a waiter", "danger"]]},
                {"say": "After 5 orders, all four sit on the bench. The guests are hungry, and nobody rings.",
                 "voice": "After five orders, all four sit on the bench. The guests are hungry, and nobody rings.",
                 "remove": ["ca", "wb"], "set": {"bench": {"sit": ["waiter", "waiter", "cook", "cook"]}}, "mark": ["bench"],
                 "notes": [["br", "notify(): stopped after 5 orders", "danger"]]},
                {"say": "With the loud bell, each person looks again: 525,930 orders, and no stop. Can you build this rail?",
                 "voice": "With the loud bell, each person looks again: more than five hundred thousand orders, and no stop. Can you build this rail?",
                 "add": ["wa", "wb", "ca", "cb"], "set": {"bench": {"sit": []}, "bell": {"ringing": True}, "rail": {"orders": ["2"]}},
                 "mark": ["bell"], "move": [[W1, "req", 600], [C1, "back", 1700], [W2, "req", 2900], [C2, "back", 4000]],
                 "notes": [["bl", "notifyAll(): 525,930 orders", "mint"]]},
            ],
        },
        {   # chapter 6, part 6: the rail of your code, and the guests leave
            "part": 5,
            "title": "Each method has three steps: a guard, an act and a signal",
            "chips": ["`put` and `take`", "Guard, act, signal", "A test that passes by luck"],
            "show": ALL,
            "set": {"rail": {"slots": 3, "orders": ["1", "2", "3"]}},
            "beats": [
                {"say": "In the code, your rail is a bounded buffer: a queue with a fixed number of places.",
                 "mark": ["rail"],
                 "notes": [["left", "put: a producer", "sand"], ["right", "take: a consumer", "sand"]]},
                {"say": "Finn follows three steps. The guard: while the rail is full, he waits on the bench.",
                 "remove": ["wb"], "set": {"bench": {"sit": ["waiter"]}}, "mark": ["bench"],
                 "notes": [["bl", "1. while (full) wait()", "plain"]]},
                {"say": "The act: he adds his order. The signal: he rings the loud bell for all.",
                 "add": ["wb"], "set": {"bench": {"sit": []}, "rail": {"orders": ["2", "3", "4"]}, "bell": {"ringing": True}},
                 "mark": ["bell"], "move": [[C1, "back", 0], [W2, "req", 1100]],
                 "notes": [["bl", "2. add the item, 3. notifyAll()", "mint"]]},
                {"say": "Iris follows the same steps, and only her guard is different: while the rail is empty, she waits.",
                 "mark": ["cb"], "set": {"rail": {"orders": ["3", "4"]}, "bell": {"ringing": False}}, "move": [[C2, "back", 600]],
                 "notes": [["br", "while (empty) wait()", "mint"]]},
                {"say": "At nine, each guest has an egg. In your code, use `ArrayBlockingQueue`, and look for a `wait()` behind an `if`.",
                 "voice": "At nine, each guest has an egg. In your code, use array blocking queue, and look for a wait behind an if.",
                 "mark": ["rail"], "set": {"rail": {"name": "ArrayBlockingQueue", "orders": []}},
                 "notes": [["br", "in real code: ArrayBlockingQueue", "mint"]]},
            ],
        },
    ],
}
