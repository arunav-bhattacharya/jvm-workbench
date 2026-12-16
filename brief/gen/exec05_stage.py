"""The stage of lesson exec-05: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your lighthouse, in a week of thick fog.
  The people      Henry, the keeper, and later Molly, the second keeper.
  The stake       the ships hear the horn, and they stay away from the rocks. With no horn, a ship does not know where it is.
  The search      the horn is silent, and the log book is empty. What stopped it?
  The first fix   a rule for a signal that fails: write it in the book, and go on. One night later, the horn is silent again.
  The turn        the horn gets a keeper of its own, and the long report goes to a different person.
  The return      the fog goes, and you close the lighthouse in the correct way. Which repeating task in your code has no catch?

What each object is in code: a keeper is a thread of a `ScheduledExecutorService`, the horn is a repeating task and one signal
is one run, the clock is the timetable of a fixed rate, the food boat is a task for one time, the note in the pocket of Henry
is the exception in the `ScheduledFuture`. Each number in the text below is a number of the lesson text.

How code is said: `schedule` is "schedule", `ScheduledFuture` is "scheduled future", `cancel` is "cancel", `shutdown` is
"shutdown", `shutdownNow` is "shutdown now", ms is "milliseconds".

The lighthouse is in the middle. The keepers are a mirror pair in front of it, and the clock and the ship are a pair behind it.
"""

# "req" is a run: a keeper starts a signal. "msg" is a signal that a ship hears. "kill" is a run that throws.

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric lighthouse with a fog horn. Henry, the keeper, stands in front of it. A clock and a ship are behind it.",
    "legend": [["starts a run", "req"], ["a signal", "msg"], ["a run that fails", "kill"]],
    "view": {"wide": [-350, -184, 700, 398], "phone": [-170, -190, 340, 382]},
    "slots": {
        "left": {"wide": [-196, -164], "phone": [0, -172]},
        "right": {"wide": [196, -164], "phone": [0, -141]},
        "low": {"wide": [0, 190], "phone": [0, 172]},
    },
    "things": {
        "house": {"kind": "Lighthouse", "at": [0, 0], "phone": [0, 0], "name": "Fog horn"},
        "henry": {"kind": "ServiceDesk", "at": [0, -13], "phone": [0, -8], "name": "Henry", "opts": {"sign": "Keeper", "face": "right", "shirt": "blue", "skin": "light", "hair": "#8a8f99"}},
        "molly": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Molly", "opts": {"face": "left", "shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True}},
        "molly2": {"kind": "ServiceDesk", "at": [0, -13], "phone": [0, -8], "name": "Molly", "opts": {"sign": "Horn", "face": "right", "shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True}},   # in the last scene
        "clock": {"kind": "AlarmClock", "at": [-13, 0], "phone": [-8, 0], "name": "Clock", "tag": "over"},
        "ship": {"kind": "Ship", "at": [0, 13], "phone": [0, 8], "name": "Ship", "tag": "over"},
        "food": {"kind": "Ship", "at": [13, 0], "phone": [8, 0], "name": "Food boat", "opts": {"load": True, "mat": {"top": "#f6cba3", "side": "#d98a4e"}}},
        "book": {"kind": "Ledger", "at": [13, 0], "phone": [8, 0], "name": "Log book", "opts": {"rows": 0}},
    },
    "links": {
        "lk": ["clock", "house", {"variant": "dashed"}],
        "lh": ["henry", "house"],
        "lm": ["molly", "house"],
        "l2": ["molly2", "house"],
        "ls": ["house", "ship", {"variant": "dashed"}],
        "lf": ["food", "house"],
        "lb": ["house", "book", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: three jobs for later
            "part": 0,
            "title": "Henry has one job by the clock, and one job with a rest",
            "chips": ["`scheduleAtFixedRate`", "Count from start, or from end", "The plan is only in memory"],
            "show": ["house", "henry", "clock", "ship", "food"],
            "beats": [
                {"say": "You look after a lighthouse, and the fog is thick. The ships hear your horn, and stay away from the rocks.",
                 "mark": ["ship"], "set": {"house": {"horn": "sound"}}, "move": [["ls", "msg", 2600]]},
                {"say": "Henry is the keeper: in the code, a thread. A food boat comes one time: that is `schedule`.",
                 "voice": "Henry is the keeper: in the code, a thread. A food boat comes one time: that is schedule.",
                 "mark": ["henry"], "set": {"house": {"horn": "quiet"}},
                 "notes": [["right", "a task for one time", "sand"]]},
                {"say": "For the horn, Henry looks at the clock, and starts a signal each 100 ms: that is a fixed rate.",
                 "voice": "For the horn, Henry looks at the clock, and starts a signal each hundred milliseconds: that is a fixed rate.",
                 "mark": ["clock"], "set": {"house": {"horn": "sound"}}, "move": [["lk", "req", 300], ["lh", "req", 2600], ["ls", "msg", 3900]],
                 "notes": [["left", "fixed rate: from start to start", "sand"]]},
                {"say": "After he cleans the lamp, he rests, and cleans again. That is a fixed delay.",
                 "mark": ["henry"], "set": {"house": {"horn": "quiet"}}, "move": [["lh", "req", 400]],
                 "notes": [["low", "fixed delay: from the end to the next start", "sand"]]},
                {"say": "On a quiet night, the two rules look the same. Then one signal is too long.",
                 "mark": ["house"], "set": {"house": {"horn": "stuck"}}},
            ],
        },
        {   # chapter 2, part 2: one slow run
            "part": 1,
            "title": "After one slow signal, two late signals come together",
            "chips": ["old due time + the period", "The clock catches up", "Late calls to a slow service"],
            "callout": ["next", "Rule", "Use a fixed rate when the time is the point. Use a fixed delay when the task calls a service that can become slow."],
            "show": ["house", "henry", "clock", "ship"],
            "set": {"house": {"horn": "stuck"}},
            "beats": [
                {"say": "Signal 2 takes 250 ms, and Henry must wait for its end. Two more signals become late.",
                 "voice": "Signal two takes two hundred fifty milliseconds, and Henry must wait for its end. Two more signals become late.",
                 "mark": ["house"],
                 "notes": [["low", "run 2: 250 ms, and the period is 100 ms", "danger"]]},
                {"say": "Henry goes by the clock. So he gives signals 3 and 4 only 15 ms apart.",
                 "voice": "Henry goes by the clock. So he gives signals three and four only fifteen milliseconds apart.",
                 "mark": ["henry"], "set": {"house": {"horn": "sound"}}, "move": [["lh", "req", 1400], ["lh", "req", 1900], ["ls", "msg", 2700], ["ls", "msg", 3200]],
                 "notes": [["left", "runs 3 and 4: at 368 and 383 ms", "plain"]]},
                {"say": "Signal 5 is on time again, at 410 ms.",
                 "voice": "Signal five is on time again.",
                 "mark": ["clock"], "move": [["lk", "req", 0], ["ls", "msg", 1200]],
                 "notes": [["left", "run 5: at 410 ms", "mint"]]},
                {"say": "With the other rule, Henry rests first. No signal comes early, but each later signal moves.",
                 "mark": ["henry"],
                 "notes": [["low", "fixed delay: run 3 at 487 to 497 ms", "plain"]]},
                {"say": "A ship needs the clock, so you keep the fixed rate. But a slow horn is not the worst: a horn can also break.",
                 "mark": ["ship"]},
            ],
        },
        {   # chapter 3, part 3: the run that throws, and the first fix
            "part": 2,
            "title": "Signal 3 fails, and nobody tells you that the horn stopped",
            "chips": ["`catch (RuntimeException e)`", "No catch: the schedule ends", "Nothing prints an error"],
            "callout": ["warn", "Rule", "Put a try and a catch in each repeating task."],
            "show": ["house", "henry", "clock", "ship", "book"],
            "beats": [
                {"say": "The next night, signal 3 fails with an exception. Henry puts the note in his pocket, and goes to bed.",
                 "voice": "The next night, signal three fails with an exception. Henry puts the note in his pocket, and goes to bed.",
                 "mark": ["henry"], "move": [["lh", "kill", 1800, "back"]],
                 "set": {"house": {"horn": "stuck"}, "henry": {"clerk": False}},
                 "notes": [["left", "the pocket: a ScheduledFuture", "sand"]]},
                {"say": "In one second, the ships hear 3 signals, and not 10. You open the log book, and it is empty.",
                 "voice": "In one second, the ships hear three signals, and not ten. You open the log book, and it is empty.",
                 "mark": ["book"], "links": {"lh": "hide"}, "set": {"house": {"horn": "quiet"}},
                 "notes": [["low", "after 1 s: runs=3 isDone=true", "danger"]]},
                {"say": "That is the rule of the scheduler: a task that throws never runs again. And nobody tells you.",
                 "mark": ["house"]},
                {"say": "So you tell Henry: write the failure in the book, and go on. That is a `catch` in the task.",
                 "voice": "So you tell Henry: write the failure in the book, and go on. That is a catch in the task.",
                 "mark": ["book"], "links": {"lh": "solid"}, "set": {"book": {"rows": 1}, "house": {"horn": "sound"}, "henry": {"clerk": True}}, "move": [["lb", "req", 2600], ["ls", "msg", 4800]],
                 "notes": [["low", "with a catch: 10 or 11 runs", "mint"]]},
                {"say": "It works. But one night later, the horn is silent again.",
                 "mark": ["house"], "set": {"house": {"horn": "quiet"}}},
            ],
        },
        {   # chapter 4, part 4: one thread, and the turn
            "part": 3,
            "title": "Henry writes a report, and the ship hears nothing",
            "chips": ["`newScheduledThreadPool(1)`", "The report holds the one thread", "Two slow tasks hold two threads"],
            "show": ["house", "henry", "clock", "ship"],
            "set": {"henry": {"sign": "Report"}},
            "links": {"lh": "hide"},
            "beats": [
                {"say": "This time, nothing is broken. Henry sits at his desk, and writes a long report.",
                 "mark": ["henry"],
                 "notes": [["left", "the report takes 450 ms", "plain"]]},
                {"say": "Henry is one thread. The ship hears nothing for 518 ms, and then five signals at the same time.",
                 "voice": "Henry is one thread. The ship hears nothing for half a second, and then five signals at the same time.",
                 "mark": ["ship"], "set": {"house": {"horn": "sound"}}, "move": [["ls", "msg", 3600], ["ls", "msg", 3760], ["ls", "msg", 3920], ["ls", "msg", 4080], ["ls", "msg", 4240]],
                 "notes": [["low", "longest time with no heartbeat: 518 ms", "danger"]]},
                {"say": "So you hire Molly, a second thread. Henry writes, Molly gives the signals, and the longest silence is 103 ms.",
                 "voice": "So you hire Molly, a second thread. Henry writes, Molly gives the signals, and the longest silence is about a hundred milliseconds.",
                 "mark": ["molly"], "add": ["molly"], "move": [["lm", "req", 2400], ["ls", "msg", 3700]],
                 "notes": [["low", "2 threads: 103 ms", "mint"]]},
                {"say": "But two long reports hold two keepers. So Molly gets only the horn: a scheduler of its own.",
                 "mark": ["molly"],
                 "notes": [["right", "a scheduler for the horn only", "mint"]]},
                {"say": "Now the horn is safe. And one morning, the fog is gone.", "mark": ["house"], "set": {"house": {"horn": "quiet"}}},
            ],
        },
        {   # chapter 5, part 5: stop, and the return
            "part": 4,
            "title": "The horn stops at once, and the food boat still comes",
            "chips": ["`cancel(false)`, `shutdown()`", "No repeat, but one last task", "`close()` can wait for minutes"],
            "show": ["house", "henry", "clock", "food"],
            "beats": [
                {"say": "The ships see the rocks now, so you stop the horn. `cancel(false)` lets a signal end, and no new one starts.",
                 "voice": "The ships see the rocks now, so you stop the horn. Cancel lets a signal end, and no new one starts.",
                 "mark": ["house"],
                 "notes": [["low", "cancel(false): this one task stops", "plain"]]},
                {"say": "Then you close the lighthouse for the summer, with `shutdown()`. Henry gives no more signals, but he waits for the food boat.",
                 "voice": "Then you close the lighthouse for the summer, with shutdown. Henry gives no more signals, but he waits for the food boat.",
                 "mark": ["food"], "set": {"house": {"lamp": False}}, "move": [["lf", "req", 5200]],
                 "notes": [["low", "due at 300 ms: ran at 304 ms", "mint"]]},
                {"say": "With `shutdownNow()`, he goes home at once, and no boat comes.",
                 "voice": "With shutdown now, he goes home at once, and no boat comes.",
                 "mark": ["henry"], "set": {"henry": {"clerk": False}},
                 "notes": [["right", "shutdownNow() returned 2 tasks", "plain"]]},
                {"say": "In the next fog, Molly follows the clock again, and each failure is in the book.",
                 "mark": ["house"], "remove": ["food", "henry"], "add": ["ship", "book", "molly2"], "set": {"house": {"lamp": True, "horn": "sound"}, "book": {"rows": 2}}, "move": [["l2", "req", 600], ["ls", "msg", 1800]],
                 "notes": [["low", "a catch, and a scheduler of its own", "mint"], ["right", "isDone=false", "mint"]]},
                {"say": "Which repeating task in your code has no `catch`?",
                 "voice": "Which repeating task in your code has no catch?",
                 "mark": ["house"]},
            ],
        },
    ],
}
