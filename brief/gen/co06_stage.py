"""The stage of lesson co-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place      Your kitchen, on the day before your bake sale.
  The people     Zoe, who bakes.
  The stake      One burned tray stops all the other trays, and the table of the sale stays empty.
  The search     Who hears first that a dish burned: the parent, Zoe, or the notebook?
  The first fix  A notebook next to the oven, for each failure. It looks correct, and it stays empty.
  The turn       A different parent: under a supervisor, a tray fails alone, and Zoe asks each tray for its result.
  The return     The sale opens with two full trays and one line in the notebook. Which failure in your code can stay alone?

Where the fix stops: a supervisor in the wrong place. `launch(SupervisorJob())` takes the dessert out of the dinner, and
nobody can stop it.

The oven (or the trolley of the main course) is a scope, and each dish in front is a child. Zoe is the caller, and the
notebook is the `CoroutineExceptionHandler`. Each number in the text below is a number of the lesson text.

How code is said: `CoroutineExceptionHandler` is "coroutine exception handler", `coroutineScope` is "coroutine scope",
`supervisorScope` is "supervisor scope", `SupervisorJob()` is "supervisor job", ms is "milliseconds".

The scope is in the middle. The links to the table, Zoe, and the dishes are on the two axes.
"""

TELL, LOG, L1, L2, L3 = "tell", "log", "c1", "c2", "c3"   # "poison" is a failure, "kill" is a cancel, "back" is a result, "req" is await
BAKING = {"cookies": {"state": "baking"}, "scones": {"state": "baking"}, "muffins": {"state": "baking"}}
SALE = {"plates": ["empty", "empty", "empty", "empty"]}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen in the shape of a tree. An oven stands in the middle. It has links to a table or a notebook and "
           "to Zoe behind it, and to three baking trays in front of it.",
    "legend": [["a failure", "poison"], ["a cancel", "kill"], ["a result", "back"], ["await", "req"]],
    "view": {"wide": [-350, -210, 700, 416], "phone": [-170, -206, 340, 440]},
    "slots": {
        "top": {"wide": [0, -156], "phone": [0, -188]},
        "left": {"wide": [-246, -20], "phone": [0, -157]},
        "right": {"wide": [246, -20], "phone": [0, 216]},
        "bl": {"wide": [-176, 152], "phone": [0, 154]},
        "br": {"wide": [176, 152], "phone": [0, 185]},
    },
    "things": {
        "sale": {"kind": "DinnerTable", "at": [-15, 3], "phone": [-10, 2], "name": "Bake sale", "opts": SALE},
        "book": {"kind": "Ledger", "at": [-15, 3], "phone": [-10, 2], "name": "Notebook", "opts": {"rows": 0}},
        "zoe": {"kind": "Cook", "at": [-3, 15], "phone": [-2, 10], "name": "Zoe", "opts": {"station": "board", "skin": "mid", "hair": "#2a211b", "face": "left"}},
        "lunch": {"kind": "Trolley", "at": [-3, 3], "phone": [-2, 2], "name": "Main course", "tag": "over"},
        "oven": {"kind": "Oven", "at": [-3, 3], "phone": [-2, 2], "name": "Oven", "tag": "over", "opts": {"dishes": 3}},
        "gravy": {"kind": "Burner", "at": [-3, -9], "phone": [-2, -7], "name": "Gravy"},
        "potatoes": {"kind": "Burner", "at": [9, 3], "phone": [7, 2], "name": "Potatoes", "opts": {"mat": {"top": "#f7e3ac", "side": "#e0b64e"}}},
        "dessert": {"kind": "BakeTray", "at": [9, 3], "phone": [7, 2], "name": "Dessert", "opts": {"what": "cake"}},
        "cookies": {"kind": "BakeTray", "at": [-3, -9], "phone": [-2, -7], "name": "Cookies", "opts": {"what": "cookies"}},
        "scones": {"kind": "BakeTray", "at": [5, -5], "phone": [5, -5], "name": "Scones", "opts": {"what": "scones"}},
        "muffins": {"kind": "BakeTray", "at": [9, 3], "phone": [7, 2], "name": "Muffins", "opts": {"what": "muffins"}},
    },
    "links": {
        "lt": ["lunch", "zoe", {"variant": "dashed"}],
        "l1": ["lunch", "gravy", {"heads": "both"}],
        "l2": ["lunch", "potatoes", {"heads": "both"}],
        "ld": ["lunch", "dessert", {"heads": "both"}],
        "tell": ["oven", "zoe", {"variant": "dashed", "heads": "both"}],
        "log": ["oven", "book", {"variant": "dashed"}],
        "c1": ["oven", "cookies", {"heads": "both"}],
        "c2": ["oven", "scones", {"heads": "both", "prefer": "U"}],
        "c3": ["oven", "muffins", {"heads": "both"}],
        "put": ["oven", "sale"],
    },
    "steps": [
        {   # chapter 1, part 1: the lunch shows the problem of the sale: a child that fails cancels its parent at once
            "part": 0,
            "title": "The gravy burns, and the potatoes stop before Zoe asks for it",
            "chips": ["`async { makeGravy() }`", "The parent is cancelled at once", "A `try` at `await` is too late"],
            "show": ["sale", "zoe", "lunch", "gravy", "potatoes"],
            "beats": [
                {"say": "Tomorrow is your bake sale, and Zoe bakes. But first, she makes lunch: gravy and potatoes.",
                 "mark": ["zoe"]},
                {"say": "The gravy burns after 100 ms. Zoe asks for it at 500 ms, so you expect the news then.",
                 "voice": "The gravy burns after one hundred milliseconds. Zoe asks for it at five hundred, so you expect the news then.",
                 "mark": ["gravy"], "set": {"gravy": {"state": "burnt"}},
                 "notes": [["bl", "throws BurnedException", "danger"]]},
                {"say": "But everybody smells it at once. The potatoes stop, and Zoe has the exception after 142 ms.",
                 "voice": "But everybody smells it at once. The potatoes stop, and Zoe has the exception after one hundred forty-two milliseconds.",
                 "mark": ["potatoes"], "set": {"potatoes": {"state": "off"}, "lunch": {"off": True}},
                 "move": [["l1", "poison", 0, "back"], ["l2", "kill", 1800], ["lt", "poison", 3600]],
                 "notes": [["br", "stopped, with no await", "plain"], ["right", "caught at 142 ms", "danger"]]},
                {"say": "The main course is a `coroutineScope`. A child that fails cancels its parent, with `launch` and with `async`.",
                 "voice": "The main course is a coroutine scope. A child that fails cancels its parent, with launch and with async.",
                 "mark": ["lunch"],
                 "notes": [["top", "the main course is a coroutineScope", "sand"]]},
                {"say": "For lunch, that is correct. But tomorrow, one burned tray can leave your table empty.",
                 "mark": ["sale"]},
            ],
        },
        {   # chapter 2, part 2: the first fix: a notebook. A handler gets a failure only when no parent takes it
            "part": 1,
            "title": "Zoe puts a notebook next to the oven, and it stays empty",
            "chips": ["`CoroutineExceptionHandler`", "It gets what no parent takes", "On a child, it gets nothing"],
            "show": ["book", "zoe", "oven", "cookies", "scones", "muffins"],
            "set": BAKING,
            "beats": [
                {"say": "One burned tray must stay one burned tray. So Zoe puts a notebook next to the oven, for each failure.",
                 "mark": ["book"],
                 "notes": [["left", "a CoroutineExceptionHandler", "sand"]]},
                {"say": "It looks correct: write it down, and bake on. Then a tray burns in the `coroutineScope`.",
                 "voice": "It looks correct: make a note, and bake on. Then a tray burns in the coroutine scope.",
                 "mark": ["scones"], "set": {"scones": {"state": "burnt"}},
                 "notes": [["top", "coroutineScope", "plain"]]},
                {"say": "The notebook is empty. The tray told its parent, the parent told Zoe, and the notebook got nothing.",
                 "mark": ["book"], "set": {"cookies": {"state": "stopped"}, "muffins": {"state": "stopped"}}, "move": [[L2, "poison", 1200, "back"], [TELL, "poison", 2800], [L1, "kill", 2800], [L3, "kill", 2800]],
                 "notes": [["left", "handler on a child: nothing", "danger"]]},
                {"say": "A handler gets a failure only when no parent takes it. And it only writes: it cannot save a tray.",
                 "voice": "A handler gets a failure only when no parent takes it. And it only makes a note: it cannot save a tray.",
                 "mark": ["book"]},
                {"say": "So Zoe does not need a better notebook. She needs a different parent.",
                 "mark": ["oven"]},
            ],
        },
        {   # chapter 3, part 3: the turn: a supervisor lets a child fail alone
            "part": 2,
            "title": "With a supervisor, the scones burn, and the others bake on",
            "chips": ["`supervisorScope { }`", "Each child fails alone", "A cancel still goes down"],
            "callout": ["next", "Rule", "Use `coroutineScope` when the result needs each child. Use a supervisor when the children do not need each other."],
            "show": ["book", "zoe", "oven", "cookies", "scones", "muffins"],
            "set": {"cookies": {"state": "stopped"}, "scones": {"state": "burnt"}, "muffins": {"state": "stopped"}},
            "beats": [
                {"say": "The scones burned, the scope stopped the cookies and the muffins, and no tray is baked.",
                 "mark": ["scones"],
                 "move": [[L2, "poison", 0, "back"], [L1, "kill", 1400], [L3, "kill", 1400]],
                 "notes": [["top", "coroutineScope: no tray is baked", "danger"]]},
                {"say": "So Zoe changes one word, to `supervisorScope`, and bakes again. The scones burn again.",
                 "voice": "So Zoe changes one word, to supervisor scope, and bakes again. The scones burn again.",
                 "mark": ["oven"], "set": {"cookies": {"state": "baking"}, "muffins": {"state": "baking"}},
                 "notes": [["top", "supervisorScope", "mint"]]},
                {"say": "This time, the notebook gets a line. The muffins were ready at 122 ms, and the cookies at 322 ms.",
                 "voice": "This time, the notebook gets a line. The muffins were ready, and then the cookies, after three hundred twenty-two milliseconds.",
                 "mark": ["book"], "set": {"book": {"rows": 1}, "cookies": {"state": "baked"}, "muffins": {"state": "baked"}},
                 "move": [[L2, "poison", 0, "back"], [LOG, "poison", 1200], [L3, "back", 2800, "back"], [L1, "back", 4400, "back"]],
                 "notes": [["left", "handler: the scones burned", "mint"], ["br", "muffins: 122 ms", "mint"], ["bl", "cookies: 322 ms", "mint"]]},
                {"say": "Under a supervisor, a child fails alone. But a cancel from Zoe still goes down to each tray.",
                 "mark": ["oven"]},
                {"say": "So two trays are good. But Zoe cannot see in her code which trays they are.",
                 "mark": ["zoe"]},
            ],
        },
        {   # chapter 4, part 4: one result for each tray: async under a supervisor keeps its failure for await
            "part": 3,
            "title": "Zoe asks each tray for its result, and puts two on the table",
            "chips": ["`async`, and `try` at each `await`", "The failure waits in its tray", "An `await` with no `try`"],
            "show": ["sale", "zoe", "oven", "cookies", "scones", "muffins"],
            "set": BAKING,
            "beats": [
                {"say": "Zoe wants an answer from each tray. So each tray is an `async`, and Zoe calls `await` three times.",
                 "voice": "Zoe wants an answer from each tray. So each tray is an async, and Zoe calls await three times.",
                 "mark": ["zoe"], "move": [[L1, "req", 3800], [L2, "req", 4100], [L3, "req", 4400]],
                 "notes": [["right", "one await for each tray", "plain"]]},
                {"say": "The burned scones keep their failure until Zoe asks. A `try` around each `await` catches it there.",
                 "voice": "The burned scones keep their failure until Zoe asks. A try around each await catches it there.",
                 "mark": ["scones"], "set": {"scones": {"state": "burnt"}}, "move": [[L2, "poison", 2400, "back"]],
                 "notes": [["top", "supervisorScope", "mint"]]},
                {"say": "After 346 ms, Zoe has the full list: cookies baked, scones failed, muffins baked.",
                 "voice": "After three hundred forty-six milliseconds, Zoe has the full list: cookies baked, scones failed, muffins baked.",
                 "mark": ["sale"], "set": {"cookies": {"state": "baked"}, "muffins": {"state": "baked"}, "sale": {"plates": ["full", "full", "empty", "empty"]}},
                 "move": [["put", "back", 2600]],
                 "notes": [["left", "three results after 346 ms", "mint"]]},
                {"say": "With a `coroutineScope`, the same `try` did not help. And with no `try`, a supervisor does not help.",
                 "voice": "With a coroutine scope, the same try did not help. And with no try, a supervisor does not help.",
                 "mark": ["oven"],
                 "notes": [["br", "coroutineScope: threw at 98 ms", "danger"]]},
                {"say": "Zoe likes her supervisor now. So in the evening, she puts one on the dessert too.",
                 "mark": ["zoe"]},
            ],
        },
        {   # chapter 5, part 5: the supervisor in the wrong place, and then the day of the sale
            "part": 4,
            "title": "The dessert gets its own parent, and your cancel misses it",
            "chips": ["`launch(SupervisorJob()) { }`", "The coroutine is outside the scope", "No cancel gets to it"],
            "show": ["sale", "zoe", "lunch", "gravy", "dessert"],
            "set": {"lunch": {"name": "Dinner"}, "gravy": {"name": "Main course"}, "sale": {"plates": ["full", "full", "empty", "empty"]}},
            "beats": [
                {"say": "A burned dessert must not stop dinner, so Zoe writes `launch(SupervisorJob())`. It looks correct.",
                 "voice": "A burned dessert must not stop dinner, so Zoe launches it with a supervisor job. It looks correct.",
                 "mark": ["dessert"],
                 "notes": [["br", "launch(SupervisorJob())", "plain"]]},
                {"say": "But now the dessert has a different parent, and the dinner does not know it.",
                 "mark": ["dessert"], "links": {"ld": "hide"},
                 "notes": [["right", "outside the scope", "danger"]]},
                {"say": "You stop the dinner at 100 ms. The main course stops, and the dessert bakes on.",
                 "voice": "You stop the dinner at one hundred milliseconds. The main course stops, and the dessert bakes on.",
                 "mark": ["dessert"], "set": {"lunch": {"off": True}, "gravy": {"state": "off"}}, "move": [["l1", "kill", 1800]],
                 "notes": [["br", "still running at 322 ms", "danger"], ["bl", "finally", "plain"]]},
                {"say": "So put the supervisor in the scope. Then a dish fails alone, and you can still stop it.",
                 "mark": ["lunch"], "links": {"ld": "solid"}, "set": {"dessert": {"state": "stopped"}}, "move": [["ld", "kill", 4400]],
                 "notes": [["top", "supervisorScope { }", "mint"], ["right", "a child of the scope again", "mint"], ["br", "stopped with the dinner", "mint"]]},
                {"say": "The sale opens with two full trays, and one line in the notebook. In your code, which failure can stay alone?",
                 "mark": ["sale"],
                 "remove": ["lunch", "gravy", "dessert"], "add": ["oven", "cookies", "scones", "muffins"], "set": {"oven": {"dishes": 0}, "cookies": {"state": "baked"}, "scones": {"state": "burnt"}, "muffins": {"state": "baked"}},
                 "notes": [["left", "two trays for the sale", "mint"], ["right", "the notebook: one line", "mint"], ["bl", "cookies: baked", "mint"], ["br", "muffins: baked", "mint"], ["top", "supervisorScope", "mint"]]},
            ],
        },
    ],
}
