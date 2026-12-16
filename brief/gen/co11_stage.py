"""The stage of lesson co-11: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co11.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       a bicycle shop, with a parts shop next door, on the day before a race.
  The people      Kurt, who repairs the bicycles, and Lola, who wants to ride in the race. A helper works for Kurt.
  The stake       the race starts tomorrow, and the bicycle of Lola has no front wheel.
  The search      the parts shop gives only a ticket: the wheel comes later. Who waits with the ticket?
  The first fix   the helper stands at the counter of the parts shop. Kurt is free, but when Lola calls the order back, the helper
                  does not hear it.
  The turn        the ticket hangs on a nail, Kurt goes on with his work, and a stop goes through each door to the other side.
  The return      the morning of the race: the bicycle is ready. Where does a thread in your code stand with a ticket?

What each object is in code: Kurt is a coroutine, the parts shop is a Java library, the ticket is a `CompletableFuture`, the helper is a
thread of `Dispatchers.IO` in `get()`, the card in the window is a `Mono`, and the doors are the methods for Java callers. Each number
in the text below is a number of the lesson text.

How code is said: `await()` is "await", `get()` is "get", `future { }` is "future", `mono { }` is "mono", `cookBlocking` is the
"blocking door", ms is "milliseconds".

Kurt is in the middle, because each order goes through his shop. Lola and the parts shop stand on the two sides.
"""

# "req" is an order or a part, "back" is a result, "kill" is a cancel, "ping" is a wait

KURT = {"shirt": "orange", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left"}
LOLA = {"shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True, "face": "right"}
CLERK = {"shirt": "green", "skin": "mid", "hair": "#2a211b", "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric bicycle shop. Kurt stands behind his repair counter in the middle. Lola stands at the upper left, and the parts "
           "shop is at the lower right.",
    "legend": [["an order", "req"], ["a result", "back"], ["a wait", "ping"], ["a cancel", "kill"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {
        "left": {"wide": [-196, -170], "phone": [0, -178]},
        "right": {"wide": [196, -170], "phone": [0, -147]},
        "low": {"wide": [0, 190], "phone": [0, 176]},
    },
    "things": {
        "kurt": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Kurt", "opts": dict(KURT, sign="Repair")},
        "lola": {"kind": "Visitor", "at": [-13, 0], "phone": [-8, 0], "name": "Lola", "tag": "over", "opts": LOLA},
        "bike": {"kind": "Bicycle", "at": [0, -13], "phone": [0, -8], "name": "Lola's bicycle", "opts": {"wheel": False}},
        "parts": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "name": "Parts shop (Java)", "opts": dict(CLERK, sign="Parts")},
        "helper": {"kind": "Visitor", "at": [0, 13], "phone": [0, 8], "name": "Helper", "tag": "over", "opts": {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "right"}},
        "ticket": {"kind": "LetterTray", "at": [0, 13], "phone": [0, 8], "name": "Ticket", "tag": "over", "opts": {"letters": 1}},
        "guest1": {"kind": "ServiceDesk", "at": [0, -13], "phone": [0, -8], "name": "Guest 1", "opts": {"sign": "Check", "shirt": "yellow", "skin": "light", "hair": "#5a3a24", "face": "right"}},
        "guest2": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "name": "Guest 2", "opts": {"sign": "Check", "shirt": "blue", "skin": "deep", "hair": "#1f1a17", "face": "left"}},
        "window": {"kind": "ServiceDesk", "at": [0, -13], "phone": [0, -8], "name": "Blocking door", "opts": {"sign": "Wait", "shirt": "yellow", "skin": "light", "hair": "#5a3a24", "face": "right"}},
        "later": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "name": "Future door", "opts": {"sign": "Ticket", "shirt": "blue", "skin": "deep", "hair": "#1f1a17", "face": "left"}},
        "t1": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Virtual threads", "opts": {"people": 3, "face": "right"}},
        "t2": {"kind": "Crowd", "at": [13, 0], "phone": [8, 0], "name": "Reactor", "opts": {"people": 3, "from": 3, "face": "left"}},
    },
    "links": {
        "lk": ["lola", "kurt"], "kb": ["kurt", "bike"], "kp": ["kurt", "parts"], "hk": ["helper", "kurt", {"variant": "dashed"}],
        "tk": ["ticket", "kurt", {"variant": "dashed"}],
        "g1": ["kurt", "guest1"], "g2": ["kurt", "guest2"],
        "w1": ["window", "kurt"], "w2": ["later", "kurt"],
        "c1": ["t1", "kurt"], "c2": ["t2", "kurt"],
    },
    "steps": [
        {   # chapter 1, part 1: await, and the first fix that fails
            "part": 0,
            "title": "The helper stands with the ticket, and he hears no stop",
            "chips": ["`loavesLeft(\"rye\").await()`", "The cancel goes to the future", "`get()` holds a thread"],
            "callout": ["warn", "Rule", "Wait for a Java future with `await()`, not with `get()`."],
            "show": ["lola", "kurt", "parts", "bike"],
            "beats": [
                {"say": "Tomorrow is the race, and Lola's bicycle has no front wheel. Kurt orders one at the parts shop, and gets only a ticket.",
                 "mark": ["bike"], "move": [["kp", "req", 4200], ["kp", "back", 5600, "back"]]},
                {"say": "So his helper stands there with the ticket. Now Kurt is free, and it looks clever.",
                 "mark": ["helper"], "add": ["helper"], "move": [["hk", "ping", 2400]],
                 "notes": [["right", "get() on Dispatchers.IO", "plain"]]},
                {"say": "Then Lola calls: stop, that is the wrong wheel! But the helper waits, and nobody stops the order.",
                 "mark": ["lola"], "move": [["lk", "kill", 1000], ["hk", "ping", 3800]],
                 "notes": [["low", "cancel at 100 ms, the end at 511 ms", "danger"]]},
                {"say": "So Kurt puts the ticket on a nail and goes on with his work. In the code, that is `await()`.",
                 "voice": "So Kurt puts the ticket on a nail and goes on with his work. In the code, that is await.",
                 "mark": ["ticket"], "remove": ["helper"], "add": ["ticket"],
                 "notes": [["right", "await(): no thread waits", "mint"]]},
                {"say": "Lola says stop, and Kurt tells the parts shop at once.", "mark": ["parts"], "move": [["lk", "kill", 400], ["kp", "kill", 1700]],
                 "notes": [["low", "await(): future cancelled: true", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: future { }
            "part": 1,
            "title": "Now Kurt gives the ticket, and a stop comes back to him",
            "chips": ["`scope.future { cook(order) }`", "The link goes both ways", "A class with no `close()`"],
            "show": ["kurt", "parts", "ticket", "bike"],
            "beats": [
                {"say": "The correct wheel comes. And the parts shop asks: can Kurt repair some wheels for them?",
                 "mark": ["parts"], "set": {"bike": {"wheel": True}}, "move": [["kp", "back", 600, "back"], ["kp", "req", 3000, "back"]]},
                {"say": "They know only tickets, so Kurt gives them one. In the code, that is `future`, for a caller in Java.",
                 "voice": "They know only tickets, so Kurt gives them one. In the code, that is future, for a caller in Java.",
                 "mark": ["ticket"], "move": [["kp", "back", 1600]],
                 "notes": [["right", "a CompletableFuture for Java", "plain"]]},
                {"say": "At noon, they throw the ticket away. With a usual ticket, Kurt works on until the evening.",
                 "mark": ["kurt"], "set": {"ticket": {"letters": 0}}},
                {"say": "But a string goes from this ticket to his bench. They cut it, and Kurt stops.",
                 "mark": ["kurt"], "move": [["kp", "kill", 2200, "back"]],
                 "notes": [["low", "the coroutine was cancelled", "mint"]]},
                {"say": "And when he closes the shop, all open orders stop. Next, look at the card in his window.", "mark": ["kurt"], "notes": [["right", "close() cancels the scope", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: mono
            "part": 2,
            "title": "The card in the window does nothing until a guest takes it",
            "chips": ["`mono { book.recipe(dish) }`", "Each subscriber starts it again", "`runBlocking` does it at once"],
            "show": ["kurt", "guest1", "guest2"],
            "set": {"kurt": {"sign": "Card"}},
            "beats": [
                {"say": "On the card, Kurt wrote: a full check before the race. The card hangs there, and he checks nothing.",
                 "mark": ["kurt"],
                 "notes": [["low", "built the Mono; nothing looked up yet", "plain"]]},
                {"say": "Then a guest comes with the card, and Kurt does one check.",
                 "mark": ["guest1"], "move": [["g1", "back", 1800]],
                 "notes": [["left", "awaitSingle(): one lookup", "plain"]]},
                {"say": "A second guest comes with the same card, and Kurt does the full check again. In the code, the card is a `Mono`.",
                 "voice": "A second guest comes with the same card, and Kurt does the full check again. In the code, the card is a mono.",
                 "mark": ["guest2"], "move": [["g2", "back", 2600]],
                 "notes": [["right", "again: a second lookup", "sand"]]},
                {"say": "That is good for a check, because each bicycle is different. It is bad for work that you want one time only.",
                 "mark": ["kurt"],
                 "notes": [["low", "mono { } is cold", "plain"]]},
                {"say": "And some guests do not know cards or tickets. How do they come in?", "mark": ["kurt"]},
            ],
        },
        {   # chapter 4, part 4: the doors
            "part": 3,
            "title": "Two doors to one bench, and a stop goes through only one",
            "chips": ["`cookBlocking`, `cookAsync`", "One bench, a door for each type", "Java cannot call `suspend` code"],
            "show": ["kurt", "window", "later"],
            "beats": [
                {"say": "Kurt's shop has one bench and two doors. At the first door, you stand and wait until your bicycle is ready.",
                 "mark": ["window"], "move": [["w1", "req", 2800]],
                 "notes": [["left", "runBlocking, with a limit", "plain"]]},
                {"say": "At the second door, you get a ticket and go home.",
                 "mark": ["later"], "move": [["w2", "req", 1200]],
                 "notes": [["right", "future { }", "plain"]]},
                {"say": "Now a guest must go away in the middle of the work. At the first door, Kurt sees it and stops.",
                 "mark": ["window"], "move": [["w1", "kill", 3200]],
                 "notes": [["low", "the interrupt cancelled the work", "mint"]]},
                {"say": "At the second door, the guest goes away, but nobody tells Kurt. He repairs the bicycle to the end.",
                 "mark": ["later"], "move": [["w2", "ping", 1600]],
                 "notes": [["low", "an interrupt at get(): it still ran", "danger"]]},
                {"say": "So at that door, you must say it: cancel the ticket. Then Lola asks a last question.", "mark": ["kurt"],
                 "notes": [["low", "cancel the future, or close the door", "sand"]]},
            ],
        },
        {   # chapter 5, part 5: the choice, and the return
            "part": 4,
            "title": "Three teams need the same time, so the work decides",
            "chips": ["`async`, or a virtual thread", "All wait for the slowest job", "Each bridge can lose a cancel"],
            "show": ["kurt", "t1", "t2"],
            "set": {"kurt": {"name": "Coroutines"}},
            "beats": [
                {"say": "Lola asks: which team is the fastest? Kurt laughs, because he tried it with three teams and three jobs.",
                 "mark": ["t1", "t2"], "move": [["c1", "req", 3000], ["c2", "req", 3000]]},
                {"say": "Each team needed the time of the slowest job, and no more.",
                 "mark": ["kurt"],
                 "notes": [["low", "five versions: 306 to 314 ms", "plain"]]},
                {"say": "So look at the work. For plain calls that block, take virtual threads; for one limit and a clean stop, take coroutines.",
                 "mark": ["t1", "kurt"],
                 "notes": [["left", "calls that block: virtual threads", "plain"], ["right", "Reactor: where you have it", "plain"]]},
                {"say": "Then it is morning. Lola stands at the start, and her bicycle has two good wheels.",
                 "mark": ["bike"], "remove": ["t1", "t2"], "add": ["lola", "bike", "parts"], "set": {"kurt": {"name": "Kurt"}, "bike": {"wheel": True, "flag": True}},
                 "notes": [["low", "await(), and a cancel that arrives", "mint"]]},
                {"say": "In your code, where does a thread stand with a ticket and wait?", "mark": ["kurt"]},
            ],
        },
    ],
}
