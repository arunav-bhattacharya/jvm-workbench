"""The stage of lesson exec-06: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your piano shop, on a busy day.
  The people      Ryan and Amy, your two couriers. You are there too: you are `main`.
  The stake       a customer wants the price of a piano in dollars, and the line behind him grows.
  The search      you need a price from the maker and a rate from the bank. Who waits for them, and when does each trip start?
  The first fix   a slip with two trips, one after the other. Nobody waits, the price is correct, and the customer is gone.
  The turn        two trips start at the same time, and the last courier who comes back does the calculation.
  The return      the next busy day: you wait one time, at the counter, with a limit, and the line moves.

What each object is in code: the label on the piano is a `CompletableFuture`, the slip of a courier is a step, your couriers are
the threads of your pool `io`, the couriers of the street are the common pool, and the clerk of the bank is the thread of a
client library. Each number in the text below is a number of the lesson text.

How code is said: `thenAccept` is "then accept", `thenApply` is "then apply", `thenCompose` is "then compose", `thenCombine` is
"then combine", `supplyAsync` is "supply async", `thenApplyAsync` is "then apply async", `join` is "join", ms is "milliseconds".

The piano is in the middle. The couriers are a mirror pair in front of it. You and the line of customers are a pair behind it.
"""

# "req" is an answer that a courier brings, "ping" is you, who look at the label, "kill" is a person who goes away

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric piano shop. A piano with a price label stands in the middle. Two couriers stand in front of it. Your desk and a "
           "line of customers are behind it.",
    "legend": [["an answer", "req"], ["a wait", "ping"], ["goes away", "kill"]],
    "view": {"wide": [-350, -184, 700, 398], "phone": [-170, -190, 340, 382]},
    "slots": {
        "left": {"wide": [-196, -164], "phone": [0, -172]},
        "right": {"wide": [196, -164], "phone": [0, -141]},
        "low": {"wide": [0, 190], "phone": [0, 172]},
    },
    "things": {
        "piano": {"kind": "Piano", "at": [0, 0], "phone": [0, 0], "name": "Price label"},
        "you": {"kind": "ServiceDesk", "at": [-13, 0], "phone": [-8, 0], "name": "You (main)", "opts": {"sign": "Pianos", "shirt": "green", "skin": "mid", "hair": "#2a211b", "face": "right"}},
        "line": {"kind": "Crowd", "at": [0, 13], "phone": [0, 8], "name": "Customers", "tag": "over", "opts": {"people": 4, "from": 3, "face": "left"}},
        "ryan": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Ryan", "opts": {"face": "right", "shirt": "blue", "skin": "light", "hair": "#a5632f", "hold": "book"}},
        "amy": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Amy", "opts": {"face": "left", "shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True, "hold": "book"}},
        "street": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Street couriers", "opts": {"people": 8, "face": "right"}},
        "letter": {"kind": "LetterTray", "at": [13, 0], "phone": [8, 0], "name": "Small letter", "opts": {"letters": 1}},
        "clerk": {"kind": "ServiceDesk", "at": [13, 0], "phone": [7, 0], "name": "Bank clerk", "opts": {"sign": "Bank", "shirt": "purple", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left"}},
        "trip": {"kind": "LetterTray", "at": [13, 0], "phone": [8, 0], "name": "Trip to the bank", "opts": {"letters": 1}},
    },
    "links": {
        "ly": ["you", "piano", {"variant": "dashed"}],
        "lc": ["line", "piano", {"variant": "dashed"}],
        "lr": ["ryan", "piano"],
        "la": ["amy", "piano"],
        "ls": ["street", "piano"],
        "lb": ["clerk", "piano"],
        "lt": ["trip", "piano", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: a label with a next step
            "part": 0,
            "title": "You wait at the door, and nobody serves the line",
            "chips": ["`price.thenAccept(...)`", "You are free after 1 ms", "`get()` holds your thread"],
            "show": ["piano", "you", "line", "ryan"],
            "beats": [
                {"say": "It is a busy day in your piano shop. A customer asks for the price of a piano, in dollars.",
                 "mark": ["line"]},
                {"say": "You send Ryan, your courier, to the maker. Then you wait at the door for 314 ms, and the line grows.",
                 "voice": "You send Ryan, your courier, to the maker. Then you wait at the door, and the line grows.",
                 "mark": ["you"], "set": {"you": {"clerk": False}, "line": {"people": 8}}, "move": [["ly", "ping", 2600]],
                 "notes": [["left", "get(): main waited 314 ms", "danger"]]},
                {"say": "So Ryan gets a slip with the next step: write the price on the label. Now you are free after 1 ms.",
                 "voice": "So Ryan gets a slip with the next step: write the price on the label. Now you are free after one millisecond.",
                 "mark": ["ryan"], "set": {"you": {"clerk": True}, "line": {"people": 4}, "piano": {"label": "100.00", "tone": "wait"}}, "move": [["lr", "req", 2400]],
                 "notes": [["left", "a next step: main is free after 1 ms", "mint"]]},
                {"say": "In the code, the label is a `CompletableFuture`, and Ryan is a thread of your pool.",
                 "voice": "In the code, the label is a completable future, and Ryan is a thread of your pool.",
                 "mark": ["piano"]},
                {"say": "But the maker gave a price in euros. What is the next slip?",
                 "mark": ["piano"],
                 "notes": [["low", "100.00 EUR", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: the three forms of a step
            "part": 1,
            "title": "Three kinds of slip: a calculation, a new trip, two trips",
            "chips": ["`thenCompose(n -> ...)`", "The form of the step decides", "A future in a future"],
            "show": ["piano", "you", "line", "ryan"],
            "set": {"piano": {"label": "100.00", "tone": "wait"}},
            "beats": [
                {"say": "For dollars, Ryan also needs the rate from the bank. You look at three kinds of slip.",
                 "mark": ["ryan"]},
                {"say": "A calculation is `thenApply`: one number comes in, and one number goes out.",
                 "voice": "A calculation is then apply: one number comes in, and one number goes out.",
                 "mark": ["piano"], "move": [["lr", "req", 800]],
                 "notes": [["low", "thenApply: a value in, a value out", "plain"]]},
                {"say": "But if that step is a new trip, the label does not show a number. It shows only: Ryan is on his way.",
                 "mark": ["piano"], "set": {"piano": {"label": "later", "tone": "bad"}},
                 "notes": [["low", "a future in a future, isDone=false", "danger"]]},
                {"say": "A trip after a trip is `thenCompose`. The label waits for the second answer.",
                 "voice": "A trip after a trip is then compose. The label waits for the second answer.",
                 "mark": ["ryan"], "set": {"piano": {"label": "", "tone": "wait"}},
                 "notes": [["low", "thenCompose: one future", "mint"]]},
                {"say": "And `thenCombine` joins two trips. You have one courier, so you choose one trip after the other.",
                 "voice": "And then combine joins two trips. You have one courier, so you choose one trip after the other.",
                 "mark": ["ryan"],
                 "notes": [["right", "thenCombine: two futures", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: the first fix fails, and the turn
            "part": 2,
            "title": "The price is correct, and the customer is gone",
            "chips": ["`price.thenCombine(rate, ...)`", "The two calls run side by side", "A chain with no need for it"],
            "callout": ["next", "Rule", "Start each independent call first, and combine after that."],
            "show": ["piano", "you", "line", "ryan"],
            "set": {"piano": {"label": "", "tone": "wait"}},
            "beats": [
                {"say": "Ryan goes to the maker, and then to the bank. The label shows 108.42, and that is correct.",
                 "voice": "Ryan goes to the maker, and then to the bank. The label shows the price in dollars, and that is correct.",
                 "mark": ["ryan"], "set": {"piano": {"label": "108.42", "tone": "ok"}}, "move": [["lr", "req", 800], ["lr", "req", 2600]],
                 "notes": [["low", "a chain: 108.42 USD at 640 ms", "danger"]]},
                {"say": "But the customer is gone. Each trip takes 300 ms, and the second one started only after the first.",
                 "voice": "But the customer is gone. Each trip takes three hundred milliseconds, and the second one started only after the first.",
                 "mark": ["line"], "set": {"line": {"people": 2}}, "move": [["lc", "kill", 300, "back"]]},
                {"say": "The bank does not need the price. So you hire Amy, and they go at the same time.",
                 "mark": ["amy"], "add": ["amy"], "set": {"piano": {"label": "", "tone": "wait"}}},
                {"say": "Who comes back last does the calculation. That is `thenCombine`, and the price is there at 334 ms.",
                 "voice": "Who comes back last does the calculation. That is then combine, and it takes almost half the time.",
                 "mark": ["piano"], "set": {"piano": {"label": "108.42", "tone": "ok"}, "line": {"people": 4}}, "move": [["lr", "req", 0], ["la", "req", 500]],
                 "notes": [["low", "side by side: 108.42 USD at 334 ms", "mint"]]},
                {"say": "Now you want more couriers. And there are some on the street.", "mark": ["you"]},
            ],
        },
        {   # chapter 4, part 4: the couriers of the street
            "part": 3,
            "title": "Your slow trips take each courier of the street",
            "chips": ["`supplyAsync(task, io)`", "No pool: the common pool", "11 slow calls hold 11 threads"],
            "show": ["piano", "line", "street"],
            "beats": [
                {"say": "Your street has 11 couriers, and each shop can use them. In the code, they are the common pool.",
                 "voice": "Your street has eleven couriers, and each shop can use them. In the code, they are the common pool.",
                 "mark": ["street"],
                 "notes": [["left", "supplyAsync(task), with no pool", "plain"]]},
                {"say": "You have 11 slow trips, so you take all of them. Then the baker next door has one small letter.",
                 "voice": "You have eleven slow trips, so you take all of them. Then the baker next door has one small letter.",
                 "mark": ["letter"], "add": ["letter"], "move": [["ls", "req", 600], ["ls", "req", 1000], ["ls", "req", 1400]]},
                {"say": "His letter waits for 303 ms, and he does not know why.",
                 "voice": "His letter waits for three hundred three milliseconds, and he does not know why.",
                 "mark": ["letter"],
                 "notes": [["low", "a small task waited 303 ms", "danger"]]},
                {"say": "The street couriers are for short jobs. So Ryan and Amy do your trips: a pool of your own.",
                 "mark": ["ryan"], "remove": ["street"], "add": ["ryan"], "set": {"letter": {"letters": 0}},
                 "notes": [["left", "supplyAsync(task, io)", "mint"], ["low", "with the pool io: 1 ms", "mint"]]},
                {"say": "Each trip has a courier now. But who does the step on the slip?", "mark": ["ryan"]},
            ],
        },
        {   # chapter 5, part 5: who runs a plain step
            "part": 4,
            "title": "A slip with no name is for the person who comes last",
            "chips": ["`thenApplyAsync(fn, pool)`", "The last thread runs the step", "A slow step on a wrong thread"],
            "show": ["piano", "you", "line", "ryan"],
            "set": {"piano": {"label": "", "tone": "wait"}},
            "beats": [
                {"say": "A slip has no name on it. So the person who completes the label does the next step.",
                 "mark": ["ryan"], "set": {"piano": {"label": "108.42", "tone": "ok"}}, "move": [["lr", "req", 1200]],
                 "notes": [["left", "the stage still runs: io-1", "plain"]]},
                {"say": "And if the label is ready before you write the slip, you do the step.",
                 "mark": ["you"],
                 "notes": [["left", "the stage is complete: main", "plain"]]},
                {"say": "For a short calculation, that is correct. But one day, the bank sends its own clerk with the rate.",
                 "mark": ["clerk"], "add": ["clerk"], "move": [["lb", "req", 4000]]},
                {"say": "Your slip says: clean the piano. He cleans for 250 ms, and the people at his bank wait.",
                 "voice": "Your slip says: clean the piano. He cleans it, and the people at his bank wait.",
                 "mark": ["clerk"],
                 "notes": [["low", "complete() returned after 260 ms", "danger"]]},
                {"say": "So a slow step gets a name: `thenApplyAsync`, with your pool. Then comes an evening when only Ryan works.",
                 "voice": "So a slow step gets a name: then apply async, with your pool. Then comes an evening when only Ryan works.",
                 "mark": ["ryan"],
                 "notes": [["low", "with a pool: after 0 ms", "mint"]]},
            ],
        },
        {   # chapter 6, part 6: wait at the edge, and the return
            "part": 5,
            "title": "Ryan waits for a trip that only Ryan can make",
            "chips": ["`get(2, TimeUnit.SECONDS)`", "Wait one time, at the edge", "`join()` in a step"],
            "callout": ["warn", "Rule", "Do not wait in a step. Return the future."],
            "show": ["piano", "you", "line", "ryan", "trip"],
            "set": {"piano": {"label": "", "tone": "wait"}},
            "beats": [
                {"say": "His slip says: wait here for the rate, and then multiply. In the code, that is `join()` in a step.",
                 "voice": "His slip says: wait here for the rate, and then multiply. In the code, that is a join in a step.",
                 "mark": ["ryan"], "move": [["lr", "ping", 1200]]},
                {"say": "But the trip to the bank is the next job for Ryan. He waits, and nobody goes.",
                 "mark": ["trip"],
                 "notes": [["low", "no result after 1024 ms", "danger"]]},
                {"say": "With `thenCompose`, Ryan does not wait. He makes the trip, and the price is there after 226 to 240 ms.",
                 "voice": "With then compose, Ryan does not wait. He makes the trip, and soon the price is there.",
                 "mark": ["ryan"], "set": {"trip": {"letters": 0}, "piano": {"label": "108.42", "tone": "ok"}}, "move": [["lt", "req", 2600]],
                 "notes": [["low", "thenCompose: 226 to 240 ms", "mint"]]},
                {"say": "Only you wait, one time, at the counter, and with a limit. On the next busy day, the line moves.",
                 "mark": ["you", "line"], "remove": ["trip"], "add": ["amy"], "move": [["lr", "req", 3000], ["la", "req", 3400]],
                 "notes": [["left", "one wait, with a limit", "mint"]]},
                {"say": "In your code, which step calls `join()`? And which `supplyAsync` has no pool?",
                 "voice": "In your code, which step calls join? And which supply async has no pool?",
                 "mark": ["piano"]},
            ],
        },
    ],
}
