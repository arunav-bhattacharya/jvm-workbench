"""The stage of lesson conc-09: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc09.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the front desk of your swimming club, on a busy day of the summer.
  The people      Simon and Laura, the two clerks at the desk. Each member has a card with points.
  The stake       a member collects points for a free ticket, and some of her points are gone.
  The search      the cabinet is safe for two clerks. So which step lost the points?
  The first fix   a safe cabinet, where each drawer opens for one clerk at a time. A look and then a write still lose points.
  The turn        one visit to the drawer for the full change: read, add and write, and then close the drawer.
  The return      the member gets all her points and her ticket. Where does your code do a get and then a put?

What each object is in code: the cabinet is a `ConcurrentHashMap`, a drawer is a bin, a card is a key with its value, each
clerk is a thread, the paper list is an `ArrayList`, the notice board is a `CopyOnWriteArrayList`, and the tray is a
`BlockingQueue`. Each number in the text below is a number of the lesson text.

How code is said: `ConcurrentHashMap` is "concurrent hash map", `removeIf` is "remove if", `CopyOnWriteArrayList` is "copy on
write list", `BlockingQueue` is "blocking queue", ms is "milliseconds".

The cabinet is in the middle, and the clerks are a mirror pair in front of it. The telephone and the clock are a mirror pair
behind it.
"""

S, L = "ls", "ll"
# "ping" is a look at a card, "write" is a write on a card, "req" is a form, "slow" is a telephone call, "kill" is an error

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric front desk. A wide cabinet with six drawers of cards stands in the middle. Two clerks stand in front of "
           "it, one at the left and one at the right.",
    "legend": [["a look", "ping"], ["a write", "write"], ["a form", "req"], ["an error", "kill"]],
    "view": {"wide": [-350, -196, 700, 400], "phone": [-170, -208, 340, 432]},
    "slots": {
        "left": {"wide": [-196, -172], "phone": [0, -190]},
        "right": {"wide": [196, -172], "phone": [0, -159]},
        "low": {"wide": [0, 178], "phone": [0, 206]},
    },
    "things": {
        "cab": {"kind": "CardCabinet", "at": [0, 0], "phone": [0, 0], "name": "Cabinet"},
        "simon": {"kind": "Person", "at": [0, -14], "phone": [0, -9], "name": "Simon", "opts": {"face": "right", "shirt": "blue", "skin": "light", "hair": "#a5632f"}},
        "laura": {"kind": "Person", "at": [14, 0], "phone": [9, 0], "name": "Laura", "opts": {"face": "left", "shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True}},
        "tel": {"kind": "Telephone", "at": [-13, 0], "phone": [-9, 0], "name": "Main office", "tag": "over", "opts": {"state": "up"}},
        "clock": {"kind": "AlarmClock", "at": [0, 13], "phone": [0, 9], "name": "120 ms", "tag": "over"},
        "list": {"kind": "WallBoard", "at": [0, 0], "phone": [0, 0], "name": "List of members", "opts": {"rows": ["Mia", "Leo", "Kim"]}},
        "news": {"kind": "WallBoard", "at": [0, 0], "phone": [0, 0], "name": "Notice board", "opts": {"rows": ["Mon", "Tue"]}},
        "s1": {"kind": "Person", "at": [0, -14], "phone": [0, -9], "name": "Swimmer 1", "opts": {"face": "right", "shirt": "green", "skin": "deep", "hair": "#1f1a17"}},
        "s2": {"kind": "Person", "at": [14, 0], "phone": [9, 0], "name": "Swimmer 2", "opts": {"face": "left", "shirt": "purple", "skin": "light", "hair": "#5a3a24"}},
        "tray": {"kind": "LetterTray", "at": [0, 0], "phone": [0, 0], "name": "Tray for forms", "opts": {"letters": 1}},
        "fam": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "New members", "opts": {"people": 4, "face": "right"}},
    },
    "links": {
        "ls": ["simon", "cab"],
        "ll": ["laura", "cab"],
        "lt": ["simon", "list"],
        "lu": ["laura", "list"],
        "n1": ["s1", "news", {"variant": "dashed"}],
        "n2": ["s2", "news", {"variant": "dashed"}],
        "t1": ["fam", "tray"],
        "t2": ["laura", "tray"],
    },
    "steps": [
        {   # chapter 1, part 1: the first fix (a safe cabinet) fails, and one visit is the turn
            "part": 0,
            "title": "Both clerks read 500, and the twenty points of Simon are gone",
            "chips": ["`map.merge(id, 20, sum)`", "Read and write in one call", "`get`, and then `put`"],
            "show": ["cab", "simon", "laura"],
            "beats": [
                {"say": "It is a busy day at your swimming club. Each member has a card with points, for a free ticket.",
                 "mark": ["cab"],
                 "notes": [["left", "the cabinet is a map", "sand"]]},
                {"say": "Your cabinet is safe: one clerk at a time for each drawer. Simon and Laura look at a card, and both see 500.",
                 "voice": "Your cabinet is safe: one clerk at a time for each drawer. Simon and Laura look at a card, and both see five hundred.",
                 "mark": ["simon", "laura"], "set": {"cab": {"open": [[1, "500"]]}}, "move": [[S, "ping", 3300, "back"], [L, "ping", 4700, "back"]]},
                {"say": "Simon adds twenty, and writes 520. Then Laura writes 530 over it, and his twenty points are gone.",
                 "voice": "Simon adds twenty, and writes five hundred twenty. Then Laura writes five hundred thirty over it, and his twenty points are gone.",
                 "mark": ["cab"], "set": {"cab": {"open": [[1, "530"]]}}, "move": [[S, "write", 700], [L, "write", 3300]],
                 "notes": [["low", "lost: 31,491 to 47,362 of 800,000", "danger"]]},
                {"say": "So a clerk now reads, adds and writes in one visit: that is `merge`.",
                 "voice": "So a clerk now reads, adds and writes in one visit: that is merge.",
                 "mark": ["simon"], "set": {"cab": {"open": []}}, "move": [[S, "ping", 300, "back"], [S, "write", 1600]],
                 "notes": [["low", "merge: 800,000 of 800,000", "mint"]]},
                {"say": "But now a drawer can stay open for too long.",
                 "mark": ["cab"]},
            ],
        },
        {   # chapter 2, part 2: a telephone call with an open drawer
            "part": 1,
            "title": "Simon is on the telephone, and Laura waits for his drawer",
            "chips": ["`map.compute(id, f)`", "`f` runs with a lock on one bin", "A slow call in `f`"],
            "callout": ["next", "Rule", "Do the slow work first, and then call the map."],
            "show": ["cab", "simon", "laura", "tel", "clock"],
            "beats": [
                {"say": "Simon opens a drawer, and he has a question about the card. So he calls the main office.",
                 "mark": ["simon", "tel"], "set": {"cab": {"open": [[1, "500"]]}}},
                {"say": "The call takes 120 ms, and the drawer stays open. In the code, the drawer is a bin.",
                 "voice": "The call takes one hundred twenty milliseconds, and the drawer stays open. In the code, the drawer is a bin.",
                 "mark": ["clock"], "set": {"clock": {"ringing": True}}},
                {"say": "Laura needs a different card from the same drawer. She waits about as long as the call.",
                 "mark": ["laura"], "move": [[L, "write", 600], [L, "kill", 1900, "back"]],
                 "notes": [["low", "the same bin: waited 101 ms", "danger"]]},
                {"say": "Another drawer opens at once. And a look at a card never waits.",
                 "mark": ["cab"], "set": {"cab": {"open": [[1, "500"], [5, "new"]]}}, "move": [[L, "write", 300], [L, "ping", 2000, "back"]],
                 "notes": [["right", "a different bin: no wait", "mint"]]},
                {"say": "So Simon must call first, and then open the drawer. But what if one card needs another card?",
                 "mark": ["simon"], "set": {"cab": {"open": []}, "tel": {"state": "down"}, "clock": {"ringing": False}}},
            ],
        },
        {   # chapter 3, part 3: the function changes the map
            "part": 2,
            "title": "Simon has one card open, and he needs the cabinet again",
            "chips": ["`computeIfAbsent` in itself", "The map finds its own caller", "`IllegalStateException`"],
            "show": ["cab", "simon", "laura"],
            "beats": [
                {"say": "Simon makes a new card for a boy, who gets half of the points of his sister.",
                 "mark": ["simon"], "set": {"cab": {"open": [[1, "new"]]}}, "move": [[S, "write", 600]]},
                {"say": "So he holds one drawer open, and asks the same cabinet for a second card: the sister.",
                 "mark": ["cab"], "set": {"cab": {"open": [[1, "new"], [5, "?"]]}}, "move": [[S, "write", 2000]],
                 "notes": [["left", "a compute call in a compute call", "plain"]]},
                {"say": "Now he waits for a cabinet that waits for him. The map sees this, and stops him with an exception.",
                 "mark": ["simon"], "move": [[S, "kill", 2500, "back"]],
                 "notes": [["low", "IllegalStateException: Recursive update", "danger"]]},
                {"say": "That exception is help, and not a promise. The map does not find each case.",
                 "mark": ["cab"]},
                {"say": "So Simon reads the card of the sister first, and then writes the new card. Next, the old members must go.",
                 "mark": ["simon"], "set": {"cab": {"open": []}}, "move": [[S, "ping", 400, "back"], [S, "write", 3400]],
                 "notes": [["left", "first the value, then putIfAbsent", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: fail-fast, with one thread
            "part": 3,
            "title": "Laura removes one name, and the list stops her. She is alone",
            "chips": ["`list.removeIf(...)`", "The iterator checks the count", "A race with no exception"],
            "show": ["list", "laura", "simon"],
            "beats": [
                {"say": "Laura reads the list of members, name by name. Her finger on the list is an iterator.",
                 "mark": ["laura"], "move": [["lu", "ping", 500, "back"], ["lu", "ping", 1500, "back"]]},
                {"say": "Leo is an old member, and she removes his name at once. The lines move up, and her finger is wrong.",
                 "mark": ["list"], "set": {"list": {"rows": ["Mia", "Kim"], "torn": True}}, "move": [["lu", "write", 500]]},
                {"say": "The list stops her with an exception. Its name says concurrent, but Laura works alone.",
                 "mark": ["laura"], "move": [["lu", "kill", 400, "back"]],
                 "notes": [["low", "ConcurrentModificationException", "danger"]]},
                {"say": "Then both clerks add names at the same time. 91,463 names are gone, with no exception.",
                 "voice": "Then both clerks add names at the same time. More than ninety thousand names are gone, with no exception.",
                 "mark": ["simon", "laura"], "set": {"list": {"torn": False}}, "move": [["lt", "write", 500], ["lu", "write", 600]],
                 "notes": [["low", "lost with no exception: 91,463", "danger"]]},
                {"say": "So Laura gives one order: remove all the old names. And two clerks need a different list.",
                 "mark": ["list"], "move": [["lu", "write", 700]],
                 "notes": [["left", "list.removeIf(old)", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: the notice board, copied for each change
            "part": 4,
            "title": "Each new notice is a new board, and a reader keeps the old one",
            "chips": ["`CopyOnWriteArrayList`", "A write copies the full array", "A large list with many writes"],
            "show": ["news", "s1", "s2"],
            "beats": [
                {"say": "The notice board at the pool is such a list. Many swimmers read it, and it changes one time each month.",
                 "mark": ["news"], "move": [["n1", "ping", 600, "back"], ["n2", "ping", 800, "back"]]},
                {"say": "For a new notice, you copy the full board, add a line, and hang it up.",
                 "mark": ["news"], "set": {"news": {"rows": ["Mon", "Tue", "!Wed"]}}},
                {"say": "A swimmer who started before that reads the old board to its end. Nobody waits.",
                 "mark": ["s1"], "move": [["n1", "ping", 500, "back"], ["n2", "ping", 700, "back"]],
                 "notes": [["left", "the loop reads the old array", "mint"]]},
                {"say": "But each copy has a price. 100,000 notices, one by one, took almost one second.",
                 "voice": "But each copy has a price. One hundred thousand notices, one by one, took almost one second.",
                 "mark": ["news"],
                 "notes": [["low", "100,000 adds: 975 to 993 ms", "danger"]]},
                {"say": "So use this for a short list with many readers. The forms of new members need a tray.",
                 "mark": ["news"]},
            ],
        },
        {   # chapter 6, part 6: the tray with a limit, and the return
            "part": 5,
            "title": "A full tray makes the next member wait, and that is good",
            "chips": ["`new ArrayBlockingQueue<>(1000)`", "`put` waits when it is full", "A queue with no limit"],
            "callout": ["warn", "Rule", "Give each queue between threads a capacity."],
            "show": ["tray", "fam", "laura"],
            "beats": [
                {"say": "New members put their forms in a tray, and Laura takes them out. In the code, that is a blocking queue.",
                 "mark": ["tray"], "set": {"tray": {"letters": 2}}, "move": [["t1", "req", 500], ["t2", "req", 2300, "back"]]},
                {"say": "The first tray had no limit, and Laura was slow. In one second, 31 to 41 million forms came in.",
                 "voice": "The first tray had no limit, and Laura was slow. In one second, more than thirty million forms came in.",
                 "mark": ["fam"], "set": {"tray": {"letters": 3}}, "move": [["t1", "req", 0], ["t1", "req", 500], ["t1", "req", 1000], ["t1", "req", 1500], ["t1", "req", 2000]],
                 "notes": [["low", "no capacity: 31 to 41 million", "danger"]]},
                {"say": "The new tray has room for 1,000 forms. When it is full, the next member waits.",
                 "voice": "The new tray has room for one thousand forms. When it is full, the next member waits.",
                 "mark": ["tray"], "set": {"tray": {"letters": 3}}, "move": [["t2", "req", 500, "back"], ["t1", "req", 1900]],
                 "notes": [["low", "with a capacity: 1,000 at most", "mint"]]},
                {"say": "In the evening, the member has all her points, and she gets her free ticket.",
                 "mark": ["cab"], "remove": ["tray", "fam"], "add": ["cab", "simon"], "set": {"cab": {"open": []}}},
                {"say": "In your code, where does a get stand before a put on the same map?",
                 "mark": ["cab"]},
            ],
        },
    ],
}
