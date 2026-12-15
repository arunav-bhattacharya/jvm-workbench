"""The stage of lesson conc-03: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc03.py reads STAGE and writes it as the key "stage" of the record.

The scene is the analogy of the lesson: two cashiers share one paper tally of the sales of the day, and one pen is the
fix. A cashier is a thread, the tally is the shared counter (or the map), and the pen is the lock. One step for each
part of the lesson, in the order of the parts. Each number in the text below is a number of the lesson text.

The narration: "say" is the caption of a beat, and "voice" is the same text as the voice says it (numbers in words, code
as it is said). The voice says a long number as a round number with "about" or "almost", and the caption keeps the
exact number. site/stagevoice.py makes the audio from this text (content/stage/conc-03/).
How code is said: `count++` is "count plus plus", `putIfAbsent` is "put if absent", `AtomicInteger` is "atomic integer",
p7 is "P seven", ms is "milliseconds".

A place is [u, v]: cells along U (down-right) and along V (up-right) from the middle of the floor. Node (u, v) mirrors
node (-v, -u), so the tally and the pen are on the centre line and the two cashiers have the same distance from it.
The four objects make a diamond with sides of 11 cells (8 cells in the phone drawing), so each link runs on an axis.
"""

# packets: "req" is a write (cashier to tally), "back" is a read (tally to cashier), "mine" is the pen
A_WRITES, B_WRITES = "at", "bt"          # the links from a cashier to the tally; "back" moves a packet from the tally
PEN_A, PEN_B = "pa", "pb"                # the links from the pen to a cashier

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor with two cashiers, each next to a till. One paper tally stands between the two cashiers, "
           "and a holder with one pen stands in front of it. Each cashier has a link to the tally and a link to the pen.",
    "legend": [["a write", "req"], ["a read", "back"], ["the pen", "mine"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 98]},
        "right": {"wide": [218, -72], "phone": [0, 129]},
    },
    "things": {
        "tally": {"kind": "Tally", "at": [-4, 4], "phone": [-7, 7], "name": "Paper tally", "tag": "over"},
        "tillA": {"kind": "Till", "at": [-7, -7], "phone": None},   # no room for a till in the phone drawing
        "tillB": {"kind": "Till", "at": [7, 7], "phone": None},
        "a": {"kind": "Person", "at": [-4, -7], "phone": [-7, -1], "name": "Cashier A",
              "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light", "hair": "#5a3a24"}},
        "b": {"kind": "Person", "at": [7, 4], "phone": [1, 7], "name": "Cashier B",
              "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "pen": {"kind": "Pen", "at": [7, -7], "phone": [1, -1], "name": "One pen"},
        "watch": {"kind": "Stopwatch", "at": [2, -2], "phone": None, "opts": {"value": 0.27}},   # no room in the phone drawing
    },
    "links": {
        "at": ["a", "tally", {"heads": "both"}],
        "bt": ["b", "tally", {"heads": "both"}],
        "pa": ["pen", "a", {"heads": "none", "variant": "dashed"}],
        "pb": ["pen", "b", {"heads": "none", "variant": "dashed"}],
    },
    "steps": [
        {   # part 1: two threads lose updates on one counter
            "part": 0,
            "title": "Two cashiers add to one tally, and the total is too low",
            "chips": ["`count++` on two threads", "Each thread adds 1,000,000", "395,729 lost, with no error"],
            "show": ["tally", "tillA", "tillB", "a", "b"],
            "beats": [
                {"say": "Two cashiers share one paper tally. A cashier is a thread, and the tally is one shared counter.",
                 "mark": ["tally"],
                 "notes": [["left", "cashier A is thread a", "sand"], ["right", "cashier B is thread b", "sand"],
                           ["top", "the tally is the shared counter", "sand"]]},
                {"say": "Each cashier adds 1,000,000 sales, so the tally must show 2,000,000.",
                 "voice": "Each cashier adds one million sales, so the tally must show two million.",
                 "mark": ["a", "b"],
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 700], [A_WRITES, "req", 1700], [B_WRITES, "req", 2400]],
                 "notes": [["top", "the tally must show 2,000,000", "plain"]]},
                {"say": "We run the program, and the tally shows 1,604,271. "
                        "The program prints no error: it is wrong, and it tells nobody.",
                 "voice": "We run the program, and the tally shows about one point six million. "
                          "The program prints no error: it is wrong, and it tells nobody.",
                 "mark": ["tally"],
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 0], [A_WRITES, "req", 1500], [B_WRITES, "req", 1500]],
                 "notes": [["top", "expected 2,000,000, got 1,604,271", "danger"]]},
                {"say": "So where did 395,729 sales go? Next, we follow one sale.",
                 "voice": "So where did almost four hundred thousand sales go? Next, we follow one sale.",
                 "mark": ["tally"],
                 "notes": [["top", "expected 2,000,000, got 1,604,271", "danger"], ["top", "395,729 lost, and no error", "danger"]]},
            ],
        },
        {   # part 2: inside count++: a read, an add and a write
            "part": 1,
            "title": "Each cashier reads 41 and writes 42, so one sale is gone",
            "chips": ["The three steps of `count++`", "Read 41, add 1, write 42", "A lost update"],
            "show": ["tally", "tillA", "tillB", "a", "b"],
            "set": {"tally": {"total": "41"}},
            "beats": [
                {"say": "A sale looks like one move, but it is three: read, add 1, write.",
                 "voice": "A sale looks like one move, but it is three: read, add one, write.",
                 "mark": ["tally"],
                 "notes": [["top", "one sale: read, add 1, write", "plain"]]},
                {"say": "Cashier A reads 41. Before A writes, cashier B also reads 41.",
                 "voice": "Cashier A reads forty-one. Before A writes, cashier B also reads forty-one.",
                 "mark": ["a", "b"],
                 "move": [[A_WRITES, "back", 0, "back"], [B_WRITES, "back", 2600, "back"]],
                 "notes": [["left", "A reads 41", "plain"], ["right", "B reads 41", "plain"]]},
                {"say": "Each cashier adds 1 and writes 42. The shop made two sales, and the tally moved by one.",
                 "voice": "Each cashier adds one and writes forty-two. The shop made two sales, and the tally moved by one.",
                 "mark": ["tally"], "set": {"tally": {"total": "42"}},
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 900]],
                 "notes": [["left", "A writes 42", "plain"], ["right", "B writes 42", "plain"],
                           ["top", "two increments, and the counter moved by one", "danger"]]},
                {"say": "That is a lost update, and `count++` in the code has the same three steps. "
                        "Next, we try a fix that looks safe.",
                 "voice": "That is a lost update, and count plus plus in the code has the same three steps. "
                          "Next, we try a fix that looks safe.",
                 "mark": ["tally"],
                 "notes": [["top", "a lost update", "danger"], ["top", "count++ is a read, an add and a write", "plain"]]},
            ],
        },
        {   # part 3: a thread-safe map still loses deposits
            "part": 2,
            "title": "A thread-safe map makes one call safe, not two calls",
            "chips": ["`put(get() + 1)` on a map", "Two safe calls, with a gap", "1,398,463 cents lost"],
            "show": ["tally", "tillA", "tillB", "a", "b", "pen"],
            "beats": [
                {"say": "So the shop buys one pen. A cashier holds the pen for one read, or for one write.",
                 "mark": ["pen"],
                 "move": [[PEN_A, "mine", 2200], [PEN_A, "mine", 3700, "back"]],
                 "notes": [["top", "one pen: one visit to the tally", "plain"]]},
                {"say": "A reads the balance and puts the pen back. Then B reads the same balance.",
                 "mark": ["a", "b"],
                 "move": [[PEN_A, "mine", 0], [A_WRITES, "back", 800, "back"], [PEN_A, "mine", 1700, "back"],
                          [PEN_B, "mine", 3000], [B_WRITES, "back", 3800, "back"], [PEN_B, "mine", 4700, "back"]],
                 "notes": [["left", "get: A reads the balance", "plain"], ["right", "get: B reads the same balance", "plain"]]},
                {"say": "Each cashier writes the old balance plus 1, and one deposit is gone.",
                 "voice": "Each cashier writes the old balance plus one, and one deposit is gone.",
                 "mark": ["tally"],
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 1000]],
                 "notes": [["left", "put: A writes the balance", "plain"], ["right", "put: B writes the same balance", "plain"],
                           ["top", "one deposit is gone", "danger"]]},
                {"say": "That is a thread-safe map with two calls, `get` then `put`. "
                        "One call does the full update and loses nothing: `merge`.",
                 "voice": "That is a thread-safe map with two calls, get, then put. "
                          "One call does the full update and loses nothing: merge.",
                 "mark": ["tally"],
                 "notes": [["top", "two calls: 201,537 of 1,600,000 cents", "danger"],
                           ["top", "one call, merge: 1,600,000 cents", "mint"]]},
            ],
        },
        {   # part 4: check-then-act records one payment two times
            "part": 3,
            "title": "Two cashiers check for payment p7 before one cashier writes it",
            "chips": ["`containsKey`, then `put`", "A check, a gap, an action", "1,394 duplicates in one run"],
            "show": ["tally", "tillA", "tillB", "a", "b", "pen"],
            "beats": [
                {"say": "A phone app sends payment p7 two times, and each cashier gets one copy.",
                 "voice": "A phone app sends payment P seven two times, and each cashier gets one copy.",
                 "mark": ["a", "b"],
                 "notes": [["top", "payment p7 arrives two times", "plain"]]},
                {"say": "A checks the tally, and p7 is not there. B checks before A writes, so B gets the same answer.",
                 "voice": "A checks the tally, and P seven is not there. B checks before A writes, so B gets the same answer.",
                 "mark": ["a", "b"],
                 "move": [[A_WRITES, "back", 0, "back"], [B_WRITES, "back", 3000, "back"]],
                 "notes": [["left", "A checks: p7 is not there", "plain"], ["right", "B checks: p7 is not there", "plain"]]},
                {"say": "Each cashier records p7, and the money moves two times.",
                 "voice": "Each cashier records P seven, and the money moves two times.",
                 "mark": ["tally"], "set": {"tally": {"total": "p7 p7"}},
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 900]],
                 "notes": [["top", "1,000 payments, 2,394 times recorded", "danger"]]},
                {"say": "This is check-then-act: a check, a gap, then the action. "
                        "One call, `putIfAbsent`, does the check and the action with no gap.",
                 "voice": "This is check, then act: a check, a gap, then the action. "
                          "One call, put if absent, does the check and the action with no gap.",
                 "mark": ["tally"],
                 "notes": [["top", "1,000 payments, 2,394 times recorded", "danger"],
                           ["top", "one call, putIfAbsent: no gap", "mint"]]},
            ],
        },
        {   # part 5: three fixes, and the limit of one call
            "part": 4,
            "title": "One pen makes the read, the add and the write one atomic step",
            "chips": ["One atomic call, or a lock", "One thread at a time", "A lock that does not cover the reads"],
            "callout": ["next", "Rule", "Choose the first fix that fits: do not share, use one atomic call, or put a lock around the full group of steps."],
            "show": ["tally", "tillA", "tillB", "a", "b", "pen"],
            "set": {"tally": {"total": "41"}, "pen": {"state": "out"}},
            "beats": [
                {"say": "Now A keeps the pen for the full sale, and B waits.",
                 "mark": ["a"], "dim": ["b"], "links": {"bt": "off"},
                 "move": [[PEN_A, "mine", 0]],
                 "notes": [["left", "A holds the pen", "mint"], ["right", "B waits for the pen", "plain"]]},
                {"say": "A reads 41, adds 1 and writes 42.",
                 "voice": "A reads forty-one, adds one and writes forty-two.",
                 "mark": ["a"], "dim": ["b"], "set": {"tally": {"total": "42"}},
                 "move": [[A_WRITES, "back", 0, "back"], [A_WRITES, "req", 1500]],
                 "notes": [["left", "A reads 41, and writes 42", "mint"]]},
                {"say": "Then B takes the pen and reads 42, so no sale is gone.",
                 "voice": "Then B takes the pen and reads forty-two, so no sale is gone.",
                 "mark": ["b"], "links": {"bt": "solid"},
                 "move": [[PEN_B, "mine", 0], [B_WRITES, "back", 1200, "back"]],
                 "notes": [["left", "A wrote 42", "plain"], ["right", "B holds the pen, and reads 42", "mint"]]},
                {"say": "The three steps are now one atomic step, and in the code the pen is a lock.",
                 "mark": ["pen"],
                 "notes": [["top", "read, add, write: one atomic step", "mint"]]},
                {"say": "One atomic call covers one key. A transfer changes two accounts, so it needs a lock.",
                 "mark": ["pen"],
                 "notes": [["top", "one atomic call: one key", "plain"], ["top", "a transfer: two accounts, so a lock", "plain"]]},
            ],
        },
        {   # part 6: fix the counter, then measure the time
            "part": 5,
            "title": "Each fix prints 2,000,000, and one test is no proof of speed",
            "chips": ["A lock, or `AtomicInteger`", "Each run is correct", "One small test as proof of speed"],
            "show": ["tally", "tillA", "tillB", "a", "b", "pen"],
            "beats": [
                {"say": "A lock fixes the counter, and so does an `AtomicInteger`: each fix prints 2,000,000 in each run.",
                 "voice": "A lock fixes the counter, and so does an atomic integer: each fix prints two million in each run.",
                 "mark": ["tally"],
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 1400], [A_WRITES, "req", 2800], [B_WRITES, "req", 4200]],
                 "notes": [["top", "2,000,000 in ten runs of ten", "mint"]]},
                {"say": "But B waits for the pen. So is a fix slow?",
                 "add": ["watch"], "mark": ["watch"],
                 "notes": [["right", "B waits for the pen", "plain"]]},
                {"say": "Ten runs took 7 to 56 ms with the lock, and 8 to 16 ms with `AtomicInteger`.",
                 "voice": "Ten runs took seven to fifty-six milliseconds with the lock, "
                          "and eight to sixteen milliseconds with atomic integer.",
                 "mark": ["watch"],
                 "notes": [["left", "synchronized: 7 to 56 ms", "plain"], ["right", "AtomicInteger: 8 to 16 ms", "plain"],
                           ["top", "2,000,000 in ten runs of ten", "mint"], ["top", "the broken counter: 13 to 41 ms", "sand"]]},
                {"say": "One small test does not show the faster fix. Make the code correct first, then measure more than one time.",
                 "mark": ["watch"]},
            ],
        },
    ],
}
