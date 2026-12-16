"""The stage of lesson conc-01: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your cinema, on the last evening of the year.
  The people      Nina, Omar and two more helpers. You are there too: you are `main`.
  The stake       you want the total of all sales before the party, and you read 0.
  The search      you did all the work with run(), and with start() you read the total before a helper wrote it.
  The first fix   a pause: a guess about time. Then more helpers: from 8 helpers up, there is no gain.
  The turn        start all helpers, then join all helpers, and choose their number by the type of the work.
  The return      midnight: you have your number, and Nina still prints the report after you leave.

What each object is in code: a helper is a thread, the notepad of a helper is its stack, the cabinet is the heap, you are
`main`, the adding machine is a core, and the hourglass is a call to a slow service. Each number in the text below is a
number of the lesson text.

How code is said: `run()` is "run", `start()` is "start", `join()` is "join", `main` is "main", ms is "milliseconds".

The four helpers stand in one row. The cabinet is behind them and you are in front of them, on the centre line. The links
run along the two axes: the links of the inner helpers turn one time, in a mirror pair.
"""

C1, C2, C3, C4 = "h1", "h2", "h3", "h4"      # cabinet to helper: "req" is a write (to the cabinet), "back" is a read
O1, O2, O3, O4 = "o1", "o2", "o3", "o4"      # you to a helper: "msg" is start (to the helper), and back with a total
HELPERS = ["c1", "c2", "c3", "c4"]


def helper(at, phone, name, **o):     # only the outer helpers have a name: the phone drawing has no room for four
    return {"kind": "Person", "at": at, "phone": phone, **({"name": name} if name else {}),
            "opts": {"role": "person", "shirt": "blue", "hold": "book", **o}}


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office of a cinema. Four helpers with notepads stand in one row. One filing cabinet stands "
           "behind them, and you stand in front of them. Each helper has a link to the cabinet and "
           "a link to you.",
    "legend": [["a read", "back"], ["a write", "req"], ["your call", "msg"]],
    "view": {"wide": [-350, -176, 700, 376], "phone": [-170, -182, 340, 424]},
    "slots": {
        "left": {"wide": [-212, -124], "phone": [0, -164]},
        "right": {"wide": [212, -124], "phone": [0, -134]},
        "low": {"wide": [-212, 130], "phone": [0, 166]},
        "low2": {"wide": [212, 130], "phone": [0, 197]},
    },
    "things": {
        "cab": {"kind": "Cabinet", "at": [-8, 8], "phone": [-5, 5], "name": "Cabinet", "tag": "over"},
        "c1": helper([-8, -8], [-5, -4], "Nina", face="right", skin="light", hair="#5a3a24", bun=True),
        "c2": helper([-3, -3], [-2, -1], None, face="right", skin="deep", hair="#1f1a17", glasses=True),
        "c3": helper([3, 3], [1, 2], None, face="left", skin="mid", hair="#3b2a20"),
        "c4": helper([8, 8], [4, 5], "Omar", face="left", skin="mid", hair="#2a211b"),
        "you": {"kind": "Person", "at": [8, -8], "phone": [4, -4], "name": "You",
                  "opts": {"role": "person", "shirt": "orange", "hold": "none", "face": "right", "skin": "mid", "hair": "#2a211b"}},
        "core": {"kind": "Adder", "at": [0, 0], "phone": [2, -2], "name": "A machine"},
        "wait": {"kind": "Hourglass", "at": [0, 0], "phone": [2, -2], "name": "A call"},
    },
    "links": {
        "h1": ["c1", "cab", {"heads": "both"}],
        "h2": ["c2", "cab", {"heads": "both", "prefer": "U"}],
        "h3": ["c3", "cab", {"heads": "both", "prefer": "V"}],
        "h4": ["c4", "cab", {"heads": "both"}],
        "o1": ["you", "c1", {"heads": "none", "variant": "dashed"}],
        "o2": ["you", "c2", {"heads": "none", "variant": "dashed", "prefer": "U"}],
        "o3": ["you", "c3", {"heads": "none", "variant": "dashed", "prefer": "V"}],
        "o4": ["you", "c4", {"heads": "none", "variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the last evening of the year, and who is in the office
            "part": 0,
            "title": "Each helper has a notepad, and all share one cabinet",
            "chips": ["`HelloThreads`", "Own stack, shared heap", "Two threads change one object"],
            "show": ["cab", *HELPERS],
            "beats": [
                {"say": "It is the last evening of the year in your cinema. Before the party, you want one number: the total of all sales.",
                 "mark": ["cab"],
                 "notes": [["left", "the receipts of a year", "plain"]]},
                {"say": "Nina, Omar and two more helpers stay to add the receipts. Each of them has a notepad.",
                 "mark": ["c1", "c4"],
                 "notes": [["low", "a notepad for each helper", "plain"]]},
                {"say": "In the code, a helper is a thread, and the notepad is its stack.",
                 "mark": ["c1", "c4"],
                 "notes": [["low", "a helper is a thread", "sand"], ["low2", "the notepad is the stack", "sand"]]},
                {"say": "The receipts are in one cabinet for all: the heap. That helps, until two helpers change one paper together.",
                 "mark": ["cab"], "set": {"cab": {"open": 1}},
                 "move": [[C1, "back", 0, "back"], [C4, "back", 600, "back"], [C1, "req", 3600], [C4, "req", 3600]],
                 "notes": [["left", "the cabinet is the heap", "sand"], ["right", "two helpers, one paper", "danger"]]},
                {"say": "You are `main`, the thread that you always have. But who does the work tonight?",
                 "voice": "You are main, the thread that you always have. But who does the work tonight?",
                 "add": ["you"], "mark": ["you"],
                 "notes": [["low", "you are main", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: run() is a plain call, so you do the work
            "part": 1,
            "title": "You call `run()`, and you add all four slices yourself",
            "chips": ["`run()` in place of `start()`", "`main` adds each slice", "A correct total hides the bug"],
            "show": ["cab", *HELPERS, "you"],
            "beats": [
                {"say": "The job is 1,000,000 sales, and each helper gets one slice. You call `run()` four times.",
                 "voice": "The job is one million sales, and each helper gets one slice. You call run four times.",
                 "mark": ["you"],
                 "notes": [["low2", "1,000,000 sales, four slices", "plain"]]},
                {"say": "The total is correct, and the party can start. But why does your hand hurt?",
                 "mark": ["you"],
                 "notes": [["low2", "total 50,500,000: correct", "mint"]]},
                {"say": "The output says `main` four times. You added all four slices, and the helpers watched.",
                 "voice": "The output says main four times. You added all four slices, and the helpers watched.",
                 "mark": ["you"], "dim": HELPERS,
                 "notes": [["low", "slices 0 to 3: summed on main", "danger"]]},
                {"say": "`run()` is a plain call, so the work stays with you. `start()` makes a new thread, and that helper does the work.",
                 "voice": "Run is a plain call, so the work stays with you. Start makes a new thread, and that helper does the work.",
                 "mark": ["c1", "c4"],
                 "move": [[O1, "msg", 3600], [O2, "msg", 3900], [O3, "msg", 4200], [O4, "msg", 4500]],
                 "notes": [["low", "run(): a plain call on main", "plain"], ["low2", "start(): a new thread", "mint"]]},
                {"say": "So you call `start()` four times, and you look at the total immediately. What do you see?",
                 "voice": "So you call start four times, and you look at the total immediately. What do you see?",
                 "mark": ["you"],
                 "move": [[C1, "back", 600, "back"], [C2, "back", 900, "back"], [C3, "back", 1200, "back"], [C4, "back", 1500, "back"]],
                 "notes": [["low", "is the total ready?", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: you read 0, the pause is a guess, and join() waits
            "part": 2,
            "title": "You read 0, because you did not wait for the helpers",
            "chips": ["`start()`, then `join()`", "`join()` waits for a thread", "A total of 0, with no error"],
            "callout": ["next", "Rule", "Start all the threads, then join all the threads, and only then read the result."],
            "show": ["cab", *HELPERS, "you"],
            "beats": [
                {"say": "You see 0. Nina and Omar still add, and no error tells you that the number is wrong.",
                 "voice": "You see zero. Nina and Omar still add, and no error tells you that the number is wrong.",
                 "mark": ["you"],
                 "move": [[C1, "back", 900, "back"], [C4, "back", 900, "back"], [C2, "back", 1700, "back"], [C3, "back", 1700, "back"]],
                 "notes": [["low", "you read 0", "danger"], ["low2", "the correct total: 50,500,000", "plain"]]},
                {"say": "You try again and again: 14 runs of 15 give 0.",
                 "voice": "You try again and again: fourteen runs of fifteen give zero.",
                 "mark": ["you"],
                 "notes": [["low", "0 in 14 runs of 15", "danger"]]},
                {"say": "So you add a pause of 100 ms. But a pause is only a guess: it does not know when Nina ends.",
                 "voice": "So you add a pause of one hundred milliseconds. But a pause is only a guess: it does not know when Nina ends.",
                 "mark": ["c1"],
                 "notes": [["low", "Thread.sleep(100): a guess", "danger"]]},
                {"say": "`join()` is no guess: you wait until that helper ends.",
                 "voice": "Join is no guess: you wait until that helper ends.",
                 "mark": ["you"],
                 "notes": [["low2", "join(): wait until the helper ends", "mint"]]},
                {"say": "Start all four, then join all four: now 15 runs of 15 are correct. Can more helpers end the job sooner?",
                 "voice": "Start all four, then join all four: now fifteen runs of fifteen are correct. Can more helpers end the job sooner?",
                 "mark": ["c1", "c4"],
                 "move": [[C1, "req", 0], [C2, "req", 200], [C3, "req", 400], [C4, "req", 600],
                          [O1, "msg", 1800, "back"], [O2, "msg", 2100, "back"], [O3, "msg", 2400, "back"], [O4, "msg", 2700, "back"]],
                 "notes": [["low", "50,500,000 in 15 runs of 15", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: more helpers than machines give no speed
            "part": 3,
            "title": "From 8 helpers up, more helpers add no speed",
            "chips": ["Busy work in `ParallelSum`", "Speed up to the cores", "More threads than cores"],
            "show": ["cab", *HELPERS, "core"],
            "beats": [
                {"say": "The guests arrive, so you want more speed. Each helper needs an adding machine, and that machine is a core.",
                 "mark": ["core"],
                 "notes": [["low", "the machine is a core", "sand"]]},
                {"say": "You test a bigger job: one thread needs 324 ms, and eight threads need 46 ms.",
                 "voice": "You test a bigger job: one thread needs three hundred twenty-four milliseconds, and eight threads need forty-six.",
                 "mark": ["core"],
                 "move": [[C1, "back", 0, "back"], [C4, "back", 900, "back"], [C2, "back", 1800, "back"], [C3, "back", 2700, "back"]],
                 "notes": [["low", "the job: 400,000,000 additions", "plain"], ["low2", "1 thread: 324 ms", "plain"], ["low2", "8 threads: 46 ms", "mint"]]},
                {"say": "So you call 32 helpers. They need 42 ms: almost no gain.",
                 "voice": "So you call thirty-two helpers. They need forty-two milliseconds: almost no gain.",
                 "mark": ["core"],
                 "notes": [["low2", "8 threads: 46 ms", "plain"], ["low2", "32 threads: 42 ms", "danger"]]},
                {"say": "You have only 12 machines, so the helpers take turns. Each change at a machine is a context switch.",
                 "voice": "You have only twelve machines, so the helpers take turns. Each change at a machine is a context switch.",
                 "mark": ["core"], "dim": ["c2", "c3"],
                 "notes": [["low", "12 cores: busy threads take turns", "plain"]]},
                {"say": "For busy work, use about one thread for each core. But the next job is not busy work.",
                 "mark": ["core"],
                 "notes": [["low", "busy work: one thread for each core", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: the helpers phone and wait, and a wait needs no machine
            "part": 4,
            "title": "1,000 threads that wait end in 161 ms on 12 cores",
            "chips": ["`Thread.sleep(120)`", "The waits overlap", "A thread is not free"],
            "show": ["cab", *HELPERS, "wait"],
            "beats": [
                {"say": "Some receipts are not in the cabinet, so each helper phones a bank. The answer comes after 120 ms.",
                 "voice": "Some receipts are not in the cabinet, so each helper phones a bank. The answer comes after one hundred twenty milliseconds.",
                 "mark": ["wait"],
                 "notes": [["low", "a slow service: 120 ms", "plain"]]},
                {"say": "Nina alone makes 100 calls, one after the other: 12 seconds.",
                 "voice": "Nina alone makes one hundred calls, one after the other: twelve seconds.",
                 "mark": ["c1"], "dim": ["c2", "c3", "c4"],
                 "notes": [["low2", "1 thread, 100 calls: 12 seconds", "danger"]]},
                {"say": "With 100 helpers, the waits overlap. All calls end after about one wait.",
                 "voice": "With one hundred helpers, the waits overlap. All calls end after about one wait.",
                 "mark": ["wait"],
                 "notes": [["low2", "100 threads: 129 to 134 ms", "mint"]]},
                {"say": "Even 1,000 helpers need only 161 ms, because a helper who waits uses no machine.",
                 "voice": "Even one thousand helpers need only one hundred sixty-one milliseconds, because a helper who waits uses no machine.",
                 "mark": ["wait"],
                 "notes": [["low2", "1,000 threads: 161 ms", "mint"]]},
                {"say": "Waits that overlap are concurrency, and busy machines are parallelism. So why not one helper for each receipt?",
                 "mark": ["wait"],
                 "notes": [["low", "waits that overlap: concurrency", "plain"], ["low2", "busy cores: parallelism", "plain"]]},
            ],
        },
        {   # chapter 6, part 6: a new helper for each sale costs more than the sale
            "part": 5,
            "title": "A new helper for each sale: 401 ms in place of 0.1 ms",
            "chips": ["`new Thread` for each sale", "A request to the system", "A thread for a tiny task"],
            "callout": ["next", "Rule", "Busy work gets about one thread for each core. Work that waits can use many more."],
            "show": ["cab", *HELPERS, "you"],
            "beats": [
                {"say": "You try it with 10,000 sales. A new helper comes, adds one receipt, and leaves.",
                 "voice": "You try it with ten thousand sales. A new helper comes, adds one receipt, and leaves.",
                 "mark": ["you"],
                 "move": [[O1, "msg", 600], [O4, "msg", 900], [O2, "msg", 1200], [O3, "msg", 1500], [O1, "msg", 1900], [O4, "msg", 2200]],
                 "notes": [["low", "one new thread for each sale", "plain"]]},
                {"say": "One loop adds them in 0.1 ms. The new helpers need 401 ms for the same total.",
                 "voice": "One loop adds them in about one hundred microseconds. The new helpers need four hundred one milliseconds for the same total.",
                 "mark": ["you"],
                 "notes": [["low2", "one loop: 0.1 ms", "mint"], ["low2", "10,000 threads: 401 ms", "danger"]]},
                {"say": "Where does the time go? Each start and join costs about 40 microseconds.",
                 "voice": "Where does the time go? Each start and join costs about forty microseconds.",
                 "mark": ["c1", "c4"],
                 "notes": [["low", "one start and join: 40 microseconds", "plain"]]},
                {"say": "Each thread also reserves memory for its stack. Omar wants a full desk for one receipt.",
                 "mark": ["c4"],
                 "notes": [["low", "one stack: 2,048 KB reserved", "plain"]]},
                {"say": "So give many receipts to a few helpers. The total is ready, and you go to the party.",
                 "mark": ["you"],
                 "notes": [["low", "few threads, many tasks for each", "mint"]]},
            ],
        },
        {   # chapter 7, part 7: you leave, and Nina still works
            "part": 6,
            "title": "Your cinema stays open until the last helper leaves",
            "chips": ["`setDaemon(true)`", "The JVM waits for a worker", "A daemon loses its work"],
            "show": ["cab", *HELPERS, "you"],
            "beats": [
                {"say": "You go to the party: `main` returned. Does the light in the cinema go out?",
                 "voice": "You go to the party: main returned. Does the light in the cinema go out?",
                 "mark": ["you"], "dim": ["c2", "c3", "c4"],
                 "notes": [["low", "main returned", "plain"]]},
                {"say": "No. Nina still prints a report of five pages, and the JVM waits for her.",
                 "remove": ["you"], "mark": ["c1"], "dim": ["c2", "c3", "c4"],
                 "move": [[C1, "back", 1000, "back"], [C1, "back", 2100, "back"], [C1, "back", 3200, "back"]],
                 "notes": [["low2", "one worker prints five pages", "plain"]]},
                {"say": "The program ran for 1.55 seconds, and most of that time without you.",
                 "voice": "The program ran for about one and a half seconds, and most of that time without you.",
                 "mark": ["c1"], "dim": ["c2", "c3", "c4"],
                 "notes": [["low2", "the program ran for 1.55 seconds", "mint"]]},
                {"say": "Now make Nina a daemon, and nobody waits for her. The light goes out, and no page comes.",
                 "mark": ["c1"], "dim": ["c2", "c3", "c4"],
                 "notes": [["low2", "a daemon: no page printed", "danger"]]},
                {"say": "At midnight you have your number, because you waited with `join()`. Who still works in your code when `main` goes home?",
                 "voice": "At midnight you have your number, because you waited with join. Who still works in your code when main goes home?",
                 "add": ["you"], "mark": ["you"],
                 "notes": [["low", "50,500,000, with join()", "mint"], ["low2", "the JVM waits, or it does not", "plain"]]},
            ],
        },
    ],
}
