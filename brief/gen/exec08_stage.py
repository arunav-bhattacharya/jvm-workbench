"""The stage of lesson exec-08: one story in eight chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-08.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the sports hall of your town, on election night.
  The people      Sofia and Bruno, two of the four people who count. You lead the count.
  The stake       the town waits for the result at midnight, and the total must be correct.
  The search      four people count. So why does the count take as long as with one person?
  The first fix   Sofia is careful: she waits for the half that she gave away, and then she counts her own half. The total is correct,
                  and nothing is faster.
  The turn        give one half away, count the other half at once, and only then ask for the first result. Keep waits out of the hall.
  The return      the next election: the result is there before midnight. Which parallel stream in your code waits for a service?

What each object is in code: the votes are the array, Sofia is worker 1 of a `ForkJoinPool`, her stack is her deque, a bundle is a
`RecursiveTask`, the town helpers are the common pool, the one list is a shared `ArrayList`, and the phone is a call that waits.
Each number in the text below is a number of the lesson text.

How code is said: `fork` is "fork", `compute` is "compute", `join` is "join", `parallel()` is "parallel", `toList()` is "to list",
`ArrayList` is "array list", ms is "milliseconds", us is "microseconds".

Sofia is in the middle, so each stolen bundle has a straight way. The other three counters and the votes stand round her.
"""

# "req" is a bundle that moves, "back" is a result, "ping" is a wait, "kill" is a lost write

SOFIA = {"shirt": "orange", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "left"}
BRUNO = {"shirt": "blue", "skin": "deep", "hair": "#1f1a17", "face": "left"}
C3 = {"shirt": "green", "skin": "light", "hair": "#a5632f", "face": "right"}
C4 = {"shirt": "purple", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left"}
YOU = {"sign": "You", "shirt": "yellow", "skin": "light", "hair": "#5a3a24", "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric sports hall on election night. Sofia stands behind a table with a stack of bundles of votes. Three more tables and "
           "a box with votes stand round her.",
    "legend": [["a bundle", "req"], ["a result", "back"], ["a wait", "ping"], ["a lost write", "kill"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {
        "left": {"wide": [-196, -170], "phone": [0, -178]},
        "right": {"wide": [196, -170], "phone": [0, -147]},
        "low": {"wide": [0, 190], "phone": [0, 176]},
    },
    "things": {
        "votes": {"kind": "BallotBox", "at": [-13, 0], "phone": [-8, 0], "name": "All votes", "tag": "over", "opts": {"big": True}},
        "sofia": {"kind": "CountTable", "at": [0, 0], "phone": [0, 0], "name": "Sofia", "opts": SOFIA},
        "bruno": {"kind": "CountTable", "at": [13, 0], "phone": [8, 0], "name": "Bruno", "opts": dict(BRUNO, stack=[])},
        "c3": {"kind": "CountTable", "at": [0, -13], "phone": [0, -8], "name": "Counter 3", "opts": dict(C3, stack=[])},
        "c4": {"kind": "CountTable", "at": [0, 13], "phone": [0, 8], "opts": dict(C4, stack=[])},
        "town": {"kind": "Crowd", "at": [0, 0], "phone": [0, 0], "name": "Town helpers", "opts": {"people": 8, "face": "right"}},
        "you": {"kind": "ServiceDesk", "at": [0, -13], "phone": [0, -8], "name": "You (main)", "opts": YOU},
        "office": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "name": "Another office", "opts": {"sign": "Office", "shirt": "green", "skin": "deep", "hair": "#1f1a17"}},
        "school": {"kind": "BallotBox", "at": [13, 0], "phone": [8, 0], "name": "Votes of a school", "opts": {"mat": {"top": "#f6d9c0", "side": "#e0a577"}}},
        "list": {"kind": "Ledger", "at": [0, 0], "phone": [0, 0], "name": "One list", "opts": {"rows": 12}},
        "many": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Writers", "opts": {"people": 6, "face": "right"}},
        "many2": {"kind": "Crowd", "at": [13, 0], "phone": [8, 0], "name": "Writers", "opts": {"people": 6, "from": 4, "face": "left"}},
        "phone": {"kind": "Telephone", "at": [0, 13], "phone": [0, 8], "name": "Villages", "opts": {"state": "up"}},
        "job": {"kind": "LetterTray", "at": [13, 0], "phone": [8, 0], "name": "Small job", "opts": {"letters": 1}},
        "io": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Phone team", "opts": {"people": 4, "from": 2, "face": "right"}},
    },
    "links": {
        "lv": ["votes", "sofia"],
        "lb": ["sofia", "bruno"], "l3": ["sofia", "c3"], "l4": ["sofia", "c4"],
        "tv": ["votes", "town"], "ty": ["you", "town"], "ts": ["school", "town"], "to": ["office", "town", {"variant": "dashed"}],
        "w1": ["many", "list"], "w2": ["many2", "list"],
        "tp": ["town", "phone"], "tj": ["job", "town"],
    },
    "steps": [
        {   # chapter 1, part 1: split until a bundle is small
            "part": 0,
            "title": "Sofia halves the votes until a bundle is small",
            "chips": ["`left.fork(); right.compute()`", "64 bundles for 4 workers", "Work for data in memory only"],
            "show": ["votes", "sofia", "bruno", "c3", "c4"],
            "set": {"sofia": {"stack": []}},
            "beats": [
                {"say": "It is election night in your town, and you lead the count. 2,000,000 votes lie in the sports hall.",
                 "voice": "It is election night in your town, and you lead the count. Two million votes lie in the sports hall.",
                 "mark": ["votes"]},
                {"say": "One person needs 819 ms, and that is too long. So four people help, and Sofia takes the full pile.",
                 "voice": "One person is too slow. So four people help, and Sofia takes the full pile.",
                 "mark": ["sofia"], "set": {"sofia": {"stack": [14]}}, "move": [["lv", "req", 3000]],
                 "notes": [["left", "one thread: 819 to 824 ms", "plain"]]},
                {"say": "She halves it, and she puts one half on her stack. Then she halves the other half, again and again.",
                 "mark": ["sofia"], "set": {"sofia": {"stack": [10, 7, 5, 3, 2]}},
                 "notes": [["right", "fork(): a half on the stack", "sand"]]},
                {"say": "When a bundle is small, she counts it. In the code, a bundle is a `RecursiveTask`, and each person is a worker.",
                 "voice": "When a bundle is small, she counts it. In the code, a bundle is a recursive task, and each person is a worker.",
                 "mark": ["sofia"], "set": {"sofia": {"work": True}},
                 "notes": [["right", "compute(): a leaf of 31,250", "sand"]]},
                {"say": "But the three others have an empty table. Who gives them work?", "mark": ["bruno", "c3"]},
            ],
        },
        {   # chapter 2, part 2: work stealing
            "part": 1,
            "title": "Bruno takes the bundle at the bottom, and it is the largest",
            "chips": ["`ForkJoinPool`", "The oldest task is the largest", "Few steals, if the split is even"],
            "show": ["votes", "sofia", "bruno", "c3", "c4"],
            "set": {"sofia": {"stack": [10, 7, 5, 3, 2], "work": True}},
            "beats": [
                {"say": "Nobody gives them work. Bruno looks at Sofia's stack, and he takes the bundle at the bottom.",
                 "mark": ["bruno"], "set": {"sofia": {"stack": [7, 5, 3, 2]}, "bruno": {"stack": [10]}}, "move": [["lb", "req", 3000]],
                 "notes": [["right", "a steal of 1,000,000", "mint"]]},
                {"say": "That one is the oldest, so it is the largest: one half of all the votes. In the code, this is work stealing.",
                 "mark": ["bruno"]},
                {"say": "Bruno halves it on his own table, and the others steal from him and from Sofia.",
                 "mark": ["c3", "c4"], "set": {"bruno": {"stack": [7, 5, 3], "work": True}, "sofia": {"stack": [3, 2]}, "c3": {"stack": [7], "work": True}, "c4": {"stack": [5], "work": True}}, "move": [["l3", "req", 1800], ["l4", "req", 2600]],
                 "notes": [["low", "5 to 8 steals for 63 splits", "plain"]]},
                {"say": "Sofia always works at the top of her stack, so the two almost never meet. A few steals are sufficient.",
                 "mark": ["sofia"]},
                {"say": "Then Sofia has a careful idea, and it looks like a good one.", "mark": ["sofia"]},
            ],
        },
        {   # chapter 3, part 3: the first fix that fails
            "part": 2,
            "title": "Sofia waits for Bruno, and one person counts at a time",
            "chips": ["`fork`, `compute`, then `join`", "The two halves run together", "A correct total hides a slow run"],
            "callout": ["warn", "Rule", "Fork one half, compute the other half, and only then join."],
            "show": ["votes", "sofia", "bruno", "c3", "c4"],
            "beats": [
                {"say": "She wants no mistake. So she gives one half away, waits for its result, and only then counts her own half.",
                 "mark": ["sofia"], "set": {"sofia": {"stack": [10]}, "bruno": {"stack": [10], "work": True}}, "move": [["lb", "req", 1800], ["lb", "ping", 4200]],
                 "notes": [["right", "wrong: fork, join, compute", "danger"]]},
                {"say": "Bruno does the same with his half, and each person waits for the next one.",
                 "mark": ["bruno"], "set": {"bruno": {"work": False}, "c3": {"stack": [5], "work": True}}},
                {"say": "The total is correct. But the count takes 825 ms: as long as with one person.",
                 "voice": "The total is correct. But the count takes as long as with one person.",
                 "mark": ["sofia"],
                 "notes": [["low", "most leaves at the same time: 1", "danger"], ["left", "four workers: 825 ms", "danger"]]},
                {"say": "So she counts her half at once, and asks Bruno after that: fork, compute, join. Now four people count at the same time.",
                 "mark": ["sofia", "bruno"], "set": {"sofia": {"stack": [7, 5, 3], "work": True}, "bruno": {"stack": [7, 5], "work": True}, "c3": {"stack": [5, 3], "work": True}, "c4": {"stack": [5], "work": True}}, "move": [["lb", "back", 5200, "back"]],
                 "notes": [["low", "most leaves at the same time: 4", "mint"], ["left", "right order: 210 ms", "mint"], ["right", "right: fork, compute, join", "mint"]]},
                {"say": "And how small is a small bundle?", "mark": ["sofia"]},
            ],
        },
        {   # chapter 4, part 4: the threshold
            "part": 3,
            "title": "Two bundles are too few, and two million are too many",
            "chips": ["`if (to - from <= threshold)`", "Many leaves for each worker", "A leaf that is one tiny task"],
            "show": ["votes", "sofia", "bruno", "c3", "c4"],
            "beats": [
                {"say": "You try it. With two large bundles, Sofia and Bruno count, and the two others look at them.",
                 "mark": ["sofia", "bruno"], "set": {"sofia": {"stack": [14], "work": True}, "bruno": {"stack": [14], "work": True}},
                 "notes": [["low", "2 leaves: 420 ms", "danger"]]},
                {"say": "With one vote in each bundle, everybody has work. But most of the work is paper around the votes.",
                 "mark": ["c3", "c4"], "set": {"sofia": {"stack": [1.6, 1.6, 1.6, 1.6, 1.6]}, "bruno": {"stack": [1.6, 1.6, 1.6, 1.6, 1.6]}, "c3": {"stack": [1.6, 1.6, 1.6, 1.6], "work": True}, "c4": {"stack": [1.6, 1.6, 1.6, 1.6], "work": True}},
                 "notes": [["low", "2,000,000 leaves: 378 ms", "danger"]]},
                {"say": "Between the two, the exact size is not important. 64 bundles and 4,096 bundles take almost the same time.",
                 "voice": "Between the two, the exact size is not important. Sixty-four bundles and four thousand bundles take almost the same time.",
                 "mark": ["sofia"], "set": {"sofia": {"stack": [7, 5, 3]}, "bruno": {"stack": [7, 5]}, "c3": {"stack": [5, 3]}, "c4": {"stack": [5]}},
                 "notes": [["low", "64 leaves: 210 ms, 4,096 leaves: 217 ms", "mint"]]},
                {"say": "So each person gets many bundles, and each bundle has much to count. That limit is the threshold.",
                 "mark": ["sofia"]},
                {"say": "It works well. And your town has more people who can help.", "mark": ["votes"]},
            ],
        },
        {   # chapter 5, part 5: the common pool
            "part": 4,
            "title": "The town helpers count for everybody, and you count too",
            "chips": ["`stream.parallel()`", "The common pool, and the caller", "All the code shares one pool"],
            "show": ["votes", "town", "you", "office"],
            "beats": [
                {"say": "Your town keeps a team of 11 helpers, and each office can call them. In the code, they are the common pool.",
                 "voice": "Your town keeps a team of eleven helpers, and each office can call them. In the code, they are the common pool.",
                 "mark": ["town"],
                 "notes": [["right", "12 cores: 11 common workers", "plain"]]},
                {"say": "You say one word, `parallel()`, and they come. They split the pile in the same way.",
                 "voice": "You say one word, parallel, and they come. They split the pile in the same way.",
                 "mark": ["votes"], "move": [["ty", "ping", 600], ["tv", "req", 2600]]},
                {"say": "And you do not only look. The person who calls also counts, so 12 people work.",
                 "voice": "And you do not only look. The person who calls also counts, so twelve people work.",
                 "mark": ["you"],
                 "notes": [["low", "main did 125 of 2,000 items", "plain"]]},
                {"say": "But you cannot choose who comes. A stream has no place for your own team.",
                 "mark": ["town"]},
                {"say": "It is so easy that you want to call them for each small count. Is that a good idea?",
                 "mark": ["you"]},
            ],
        },
        {   # chapter 6, part 6: is it worth it
            "part": 5,
            "title": "For 1,000 votes, the team is slower than one person",
            "chips": ["`Arrays.stream(a).parallel()`", "The split costs about 25 us", "A `LinkedList` has no middle"],
            "show": ["votes", "town", "you", "school"],
            "beats": [
                {"say": "A school sends its 1,000 votes. You alone count them in 0.3 us.",
                 "voice": "A school sends its one thousand votes. You alone count them in less than one microsecond.",
                 "mark": ["you"],
                 "notes": [["left", "1,000 numbers, sequential: 0.3 us", "mint"]]},
                {"say": "The team needs 25.5 us. They split the votes, they give them out, and they collect the results.",
                 "voice": "The team needs about twenty-five. They split the votes, they give them out, and they collect the results.",
                 "mark": ["school"], "move": [["ts", "req", 1800], ["ts", "back", 4600, "back"]],
                 "notes": [["right", "1,000 numbers, parallel: 25.5 us", "danger"]]},
                {"say": "Only a very large pile pays for that. For 10,000,000 votes, the team is about 4.5 times faster.",
                 "voice": "Only a very large pile pays for that. For ten million votes, the team is more than four times faster.",
                 "mark": ["votes"], "move": [["tv", "req", 2200]],
                 "notes": [["low", "10,000,000 numbers: 4.5 times faster", "mint"]]},
                {"say": "And a pile must have a middle. If the votes hang on one long string, the team is slower again.",
                 "mark": ["town"],
                 "notes": [["low", "LinkedList, parallel: slower", "danger"]]},
                {"say": "So you measure first. Then the mayor wants a list of all the voters.", "mark": ["you"]},
            ],
        },
        {   # chapter 7, part 7: no shared state
            "part": 6,
            "title": "Twelve people write in one list, and most of the names are gone",
            "chips": ["`map(...).toList()`", "Each thread has its own piece", "Writes to a shared `ArrayList`"],
            "show": ["many", "many2", "list"],
            "beats": [
                {"say": "The list has 100,000 names. Twelve people write in one list at the same time.",
                 "voice": "The list has one hundred thousand names. Twelve people write in one list at the same time.",
                 "mark": ["list"], "move": [["w1", "req", 1800], ["w2", "req", 1900]]},
                {"say": "One hand writes over another hand. At the end, the list has 14,970 names, and nobody reports an error.",
                 "voice": "One hand writes over another hand. At the end, the list has about fifteen thousand names, and nobody reports an error.",
                 "mark": ["list"], "set": {"list": {"rows": 2}}, "move": [["w1", "kill", 300], ["w2", "kill", 700]],
                 "notes": [["low", "a shared ArrayList: 14,970 of 100,000", "danger"]]},
                {"say": "A lock on the list saves each name, but the order is gone.",
                 "mark": ["many", "many2"], "set": {"list": {"rows": 12}},
                 "notes": [["low", "a synchronized list: in order: false", "danger"]]},
                {"say": "So each person writes a list of their own, and the team joins the lists at the end. That is `toList()`.",
                 "voice": "So each person writes a list of their own, and the team joins the lists at the end. That is to list.",
                 "mark": ["many", "many2"], "move": [["w1", "back", 2600], ["w2", "back", 3600]],
                 "notes": [["low", "toList(): 100,000, in order: true", "mint"]]},
                {"say": "One thing is left: some villages did not send their votes.", "mark": ["list"]},
            ],
        },
        {   # chapter 8, part 8: calls that wait, and the return
            "part": 7,
            "title": "Eleven helpers hold a phone, and a small job waits",
            "chips": ["`runAsync(lookup, io)`", "A pool for calls that wait", "48 waits in the common pool"],
            "show": ["town", "phone", "job", "you"],
            "beats": [
                {"say": "So the town team phones the villages. Each helper holds a phone and waits, and nobody counts.",
                 "mark": ["phone"], "move": [["tp", "req", 800], ["tp", "ping", 3000]],
                 "notes": [["right", "48 lookups of 300 ms", "plain"]]},
                {"say": "Then a different office has one small job. It waits for 920 ms, because the pool does not know that they only wait.",
                 "voice": "Then a different office has one small job. It waits for almost a second, because the pool does not know that they only wait.",
                 "mark": ["job"], "move": [["tj", "ping", 2200]],
                 "notes": [["low", "a tiny task waited 920 ms", "danger"]]},
                {"say": "So you make a phone team, and the small job starts at once.",
                 "mark": ["io"], "remove": ["you"], "add": ["io"], "set": {"job": {"letters": 0}}, "links": {"tp": "off"}, "move": [["tj", "req", 2000]],
                 "notes": [["low", "a pool of its own: 0 ms", "mint"]]},
                {"say": "At the next election, four people fork, count and join, and the result is there before midnight.",
                 "mark": ["sofia"], "remove": ["town", "phone", "job", "io"], "add": ["votes", "sofia", "bruno", "c3", "c4"],
                 "set": {"sofia": {"stack": [7, 5, 3], "work": True}, "bruno": {"stack": [7, 5], "work": True}, "c3": {"stack": [5, 3], "work": True}, "c4": {"stack": [5], "work": True}}, "move": [["lb", "req", 600], ["l3", "req", 1200], ["l4", "req", 1800]],
                 "notes": [["right", "only computation in the pool", "mint"], ["low", "64 leaves, 4 at the same time", "mint"]]},
                {"say": "In your code, which parallel stream calls a service and waits?", "mark": ["sofia"]},
            ],
        },
    ],
}
