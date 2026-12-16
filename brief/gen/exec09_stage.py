"""The stage of lesson exec-09: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-09.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your laundry, on the day before a wedding.
  The people      Nick, who washes, and Eva, who makes the bills.
  The stake       a customer marries tomorrow, and the laundry must not lose or change his white shirt. Nobody tells you that it is gone.
  The search      who had the shirt, what went wrong, and why did nobody report it?
  The first fix   a bell for each failure. It looks correct, and it stays silent when the shirt turns red.
  The turn        one entrance for each basket: it reports each failure, takes the time and copies the order number.
  The return      the evening: the teams go home in the order of the work, and the correct shirt is ready. Which task in your code
                  fails with no sign?

What each object is in code: Nick and Eva are pool threads, a basket is a task, the ticket on a basket is the request id, the
claim slip is a `Future`, the bell is an `UncaughtExceptionHandler`, and the entrance is the `execute` of the pool. Each number in
the text below is a number of the lesson text.

How code is said: `submit` is "submit", `execute` is "execute", `Future` is "future", `ThreadLocal` is "thread local",
`thenApply` is "then apply", `pool-3-thread-1` is "pool three, thread one", ms is "milliseconds".

The washing machine is in the middle. Nick and Eva are a mirror pair in front of it.
"""

# "req" is a basket or a task, "kill" is a failure, "ping" is a wait, "back" is a result

NICK = {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "right"}
EVA = {"shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric laundry. A washing machine stands in the middle. Nick and Eva stand in front of it, and a basket with shirts "
           "stands behind it.",
    "legend": [["a task", "req"], ["a result", "back"], ["a failure", "kill"], ["a wait", "ping"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {
        "left": {"wide": [-196, -170], "phone": [0, -178]},
        "right": {"wide": [196, -170], "phone": [0, -147]},
        "low": {"wide": [0, 190], "phone": [0, 176]},
    },
    "things": {
        "wash": {"kind": "Washer", "at": [0, 0], "phone": [0, 0], "name": "Laundry", "opts": {"state": "run"}},
        "nick": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Nick", "opts": NICK},
        "eva": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Eva", "opts": EVA},
        "basket": {"kind": "Basket", "at": [-13, 0], "phone": [-8, 0], "name": "Wedding shirt", "tag": "over"},
        "old": {"kind": "Basket", "at": [0, 13], "phone": [0, 8], "name": "Next basket", "tag": "over"},
        "bell": {"kind": "Bell", "at": [0, 13], "phone": [0, 8], "name": "Failure bell", "tag": "over"},
        "slip": {"kind": "LetterTray", "at": [13, 0], "phone": [8, 0], "name": "Claim slip", "opts": {"letters": 1}},
        "board": {"kind": "WallBoard", "at": [0, 13], "phone": [0, 7], "name": "Board", "tag": "over"},
        "queue": {"kind": "Basket", "at": [0, 0], "phone": [0, 0], "name": "Line of baskets", "opts": {"n": 2}},
        "team": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "20 workers", "opts": {"people": 8, "face": "right"}},
        "two": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "2 workers", "opts": {"people": 2, "face": "right"}},
        "lists": {"kind": "LetterTray", "at": [13, 0], "phone": [8, 0], "name": "20 lists to get", "opts": {"letters": 3}},
        "bills": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "name": "Eva", "opts": dict(EVA, sign="Bills")},
        "clock": {"kind": "AlarmClock", "at": [0, 13], "phone": [0, 8], "name": "Time limit", "tag": "over"},
    },
    "links": {
        "lb": ["basket", "wash"], "ln": ["nick", "wash"], "le": ["eva", "wash"],
        "l2": ["two", "wash"], "lo": ["old", "wash"],
        "lr": ["wash", "bell", {"variant": "dashed"}], "ls": ["wash", "slip"],
        "ld": ["wash", "board", {"variant": "dashed"}],
        "qt": ["team", "queue"], "ql": ["lists", "queue"], "qb": ["basket", "queue"],
        "lw": ["wash", "bills"], "lc": ["clock", "wash", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: names
            "part": 0,
            "title": "One worker stands still, and nobody knows her team",
            "chips": ["`name(\"grill-\", 0)`", "A thread has the name of its pool", "`pool-3` says nothing"],
            "show": ["wash", "nick", "eva", "basket"],
            "set": {"nick": {"shirt": "blue", "name": "pool-1-thread-1"}, "eva": {"name": "pool-3-thread-1"}},
            "beats": [
                {"say": "Your laundry has one important basket today. A customer marries tomorrow, and he needs his white shirt.",
                 "mark": ["basket"]},
                {"say": "Then the work stops. You look into the hall, and one worker stands still.",
                 "mark": ["eva"], "set": {"wash": {"state": "off"}}},
                {"say": "Who is it, and from which team? The jacket says only: pool 3, thread 1.",
                 "voice": "Who is it, and from which team? The jacket says only: pool three, thread one.",
                 "mark": ["eva"],
                 "notes": [["low", "WAITING, and no name of a team", "danger"]]},
                {"say": "So each team gets jackets with its name. In the code, that is one line: a thread factory with a name.",
                 "mark": ["nick", "eva"], "set": {"nick": {"name": "wash-0: Nick"}, "eva": {"name": "billing-0: Eva"}},
                 "notes": [["low", "billing-0 waits for the printer", "mint"]]},
                {"say": "Now you see it: Eva, from the billing team, waits for the printer. You help her, and the machine turns again.",
                 "mark": ["eva"], "set": {"wash": {"state": "run"}}, "move": [["le", "req", 3600]]},
            ],
        },
        {   # chapter 2, part 2: the first fix, a bell that stays silent
            "part": 1,
            "title": "The white shirt is red now, and the bell is silent",
            "chips": ["`execute` with a wrapper", "One place reports each failure", "`submit`, and nobody calls `get()`"],
            "show": ["wash", "nick", "basket", "bell"],
            "beats": [
                {"say": "You are careful today. Nick gets a bell: if a job fails and he runs out, it rings.",
                 "mark": ["bell"],
                 "notes": [["right", "an UncaughtExceptionHandler", "sand"]]},
                {"say": "Then the white shirt turns red. The bell is silent, and Nick takes the next basket.",
                 "mark": ["wash"], "set": {"wash": {"state": "bad"}}, "move": [["lb", "req", 0]],
                 "notes": [["right", "no line from the handler", "danger"]]},
                {"say": "Somebody used `submit`, so Nick wrote the failure on the claim slip, and put the slip in a drawer.",
                 "voice": "Somebody used submit, so Nick wrote the failure on the claim slip, and put the slip in a drawer.",
                 "mark": ["slip"], "add": ["slip"], "move": [["ls", "kill", 2800]],
                 "notes": [["low", "the Future has it: state() is FAILED", "danger"]]},
                {"say": "That slip is a `Future`, and nobody reads it.",
                 "voice": "That slip is a future, and nobody reads it.",
                 "mark": ["slip"]},
                {"say": "So all the baskets go through one entrance now, and it reports each failure. You can save the shirt, but how many baskets wait?",
                 "mark": ["basket"], "set": {"wash": {"state": "run"}}, "move": [["lb", "req", 600], ["lr", "kill", 3000]],
                 "notes": [["right", "one wrapper in execute", "mint"], ["low", "each failure is reported", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: four numbers
            "part": 2,
            "title": "Ten baskets come, and four numbers tell you the truth",
            "chips": ["`getQueue().size()`", "Waiting, active, rejected, time", "A queue with no limit looks quiet"],
            "show": ["wash", "two", "basket", "board"],
            "set": {"basket": {"n": 2, "name": "Baskets"}, "board": {"rows": ["", "", "", ""]}},
            "beats": [
                {"say": "Ten baskets come together. Two workers take two of them, and four find a place in the line.",
                 "mark": ["basket"], "move": [["lb", "req", 800], ["lb", "req", 1500]]},
                {"say": "You send the other four away, and that is an honest answer.",
                 "mark": ["basket"], "move": [["lb", "kill", 900, "back"]],
                 "notes": [["left", "4 rejected", "plain"]]},
                {"say": "A board shows four numbers: the line, the workers who work, the rejected baskets, and the longest wait.",
                 "mark": ["board"], "set": {"board": {"rows": ["line 4", "work 2", "no 4", "612 ms"]}},
                 "notes": [["low", "longest time in the queue: 612 ms", "mint"]]},
                {"say": "With no limit for the line, you reject nobody. It looks better, but the last customer waits for 1,223 ms.",
                 "voice": "With no limit for the line, you reject nobody. It looks better, but the last customer waits for twice the time.",
                 "mark": ["board"], "set": {"board": {"rows": ["line 8", "work 2", "no 0", "1223 ms"]}},
                 "notes": [["left", "0 rejected", "plain"], ["low", "a queue with no limit: 1223 ms", "danger"]]},
                {"say": "Now you know how long a basket waits. But do you know whose basket it is?", "mark": ["basket"]},
            ],
        },
        {   # chapter 4, part 4: the request id
            "part": 3,
            "title": "Nick still has an old number, so a basket gets a wrong name",
            "chips": ["`REQUEST_ID.set(captured)`", "Copy, set, and put it back", "A value stays on the thread"],
            "show": ["wash", "nick", "basket", "old"],
            "set": {"basket": {"tag": "req-42"}},
            "beats": [
                {"say": "The wedding shirt is order 42. You know the number, but Nick does not: it stays at your desk.",
                 "voice": "The wedding shirt is order forty-two. You know the number, but Nick does not: it stays at your desk.",
                 "mark": ["basket"],
                 "notes": [["low", "the plain task sees: null", "danger"]]},
                {"say": "And on his jacket, there is still a 7 from an earlier job. The next basket goes to customer 7.",
                 "voice": "And on his jacket, there is still a seven from an earlier job. The next basket goes to customer seven.",
                 "mark": ["old"], "set": {"old": {"tag": "req-7", "bad": True}}, "move": [["ln", "req", 1200], ["lo", "kill", 3800, "back"]],
                 "notes": [["right", "req-7: left over from an earlier task", "danger"]]},
                {"say": "In the code, the jacket is a `ThreadLocal`: its value stays until somebody removes it.",
                 "voice": "In the code, the jacket is a thread local: its value stays until somebody removes it.",
                 "mark": ["nick"]},
                {"say": "So the entrance copies the number from your desk, and puts it on Nick. Later, it puts the old value back.",
                 "mark": ["nick"], "set": {"old": {"tag": "", "bad": False}}, "move": [["lb", "req", 600]],
                 "notes": [["low", "the wrapped task sees: req-42", "mint"], ["right", "finally: the old value comes back", "mint"]]},
                {"say": "The shirt has its owner again. At noon, all the machines stop.", "mark": ["basket"], "set": {"wash": {"state": "off"}}},
            ],
        },
        {   # chapter 5, part 5: the pool waits for itself
            "part": 4,
            "title": "Twenty workers wait for a colleague who cannot come",
            "chips": ["`pool.submit(...).get()`", "The pool waits for itself", "No error, and no lock"],
            "callout": ["warn", "Rule", "Do not let a task wait for a task of its own pool."],
            "show": ["queue", "team", "lists"],
            "beats": [
                {"say": "This time, nobody is slow, and nothing is broken. All 20 workers wait.",
                 "voice": "This time, nobody is slow, and nothing is broken. All twenty workers wait.",
                 "mark": ["team"],
                 "notes": [["low", "active=20, queued=400, completed=0", "danger"]]},
                {"say": "Each worker needs a list for the bill. So each one asks a colleague to get it.",
                 "mark": ["lists"], "move": [["qt", "ping", 2400]]},
                {"say": "That job goes to the end of the line. But the colleagues are the same 20 people, and all of them wait.",
                 "voice": "That job goes to the end of the line. But the colleagues are the same twenty people, and all of them wait.",
                 "mark": ["queue"], "move": [["ql", "ping", 600]],
                 "notes": [["left", "findDeadlockedThreads(): no deadlock", "plain"]]},
                {"say": "So one worker gets the list and then makes the bill, with no wait. Or a second team gets the lists.",
                 "mark": ["team"], "set": {"lists": {"letters": 0}, "queue": {"n": 0}}, "move": [["qt", "req", 800], ["qt", "req", 1600]],
                 "notes": [["low", "all 400 bills after 14 to 20 ms", "mint"]]},
                {"say": "The machines turn again, until the evening. Then you want to close, and two teams still work.",
                 "mark": ["team"]},
            ],
        },
        {   # chapter 6, part 6: stop in the order of the work, and the return
            "part": 5,
            "title": "Eva goes home first, and six baskets get no bill",
            "chips": ["`shutdown()`, `awaitTermination`", "Stop in the order of the work", "A closed pool rejects the work"],
            "show": ["wash", "nick", "bills", "basket"],
            "set": {"basket": {"tag": "", "name": "6 baskets", "n": 2}},
            "beats": [
                {"say": "First you send Eva home. But Nick still has six baskets, and each one needs a bill.",
                 "mark": ["bills"], "set": {"bills": {"clerk": False, "bad": True, "sign": "closed"}}, "move": [["lw", "kill", 3000]]},
                {"say": "So six customers pay nothing. The order was wrong: the washing gives work to the bills.",
                 "mark": ["bills"],
                 "notes": [["low", "cooked 6, billed 0", "danger"]]},
                {"say": "The next evening, you close the entrance first, then the washing, and then the bills.",
                 "mark": ["nick"], "set": {"bills": {"clerk": True, "bad": False, "sign": "Bills"}}, "move": [["lb", "req", 600], ["lw", "req", 2600]],
                 "notes": [["low", "the right order: 6 of 6 have a bill", "mint"]]},
                {"say": "All of them share one time limit. What is not ready goes on a list, with its number.",
                 "mark": ["clock"], "add": ["clock"],
                 "notes": [["right", "shutdownNow(): report what is lost", "plain"]]},
                {"say": "And the wedding shirt is ready: white, with its number and its bill. Which task in your code fails with no sign?",
                 "mark": ["basket"], "set": {"basket": {"tag": "req-42", "name": "Wedding shirt", "n": 0}}},
            ],
        },
    ],
}
