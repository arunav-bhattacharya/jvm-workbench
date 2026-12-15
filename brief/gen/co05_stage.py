"""The stage of lesson co-05: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place      Your kitchen, on the evening when the dinner is off.
  The people     Kate, who cooks, and Jack, who sorts lentils.
  The stake      You leave a note that says stop, and your helpers work on for a dinner that nobody eats.
  The search     Who reads the note, and at which moment?
  The first fix  Kate protects each telephone call from errors. It looks correct, and she takes your note for an error too.
  The turn       Each worker looks at the table, and Kate stops when she reads the note. Only the pan goes back first.
  The return     The next dinner is off, and each person stops. Which loop in your code never looks up?

Where the fix stops: on the old telephone line, Kate cannot read a note. A blocking call needs an interrupt, or a timeout
of its own.

The note on the table is `cancel()`: a mark on the job. Kate in a pause is a coroutine in `delay`, and Jack is a loop with
no check. The telephone is a library call. The kitchen timer is `withTimeout`: it leaves the same note. Each number in the
text below is a number of the lesson text.

How code is said: `CancellationException` is "cancellation exception", `ensureActive` is "ensure active", `runCatching` is
"run catching", `NonCancellable` is "non cancellable", `withTimeoutOrNull` is "with timeout or null",
`runInterruptible` is "run interruptible", ms is "milliseconds".

The four things are the corners of a square on the floor, so each link is on one axis of the floor.
"""

SEE_K, SEE_J, CALL = "lk", "lj", "call"   # "poison" is the note that a worker reads, "req" is a call, "back" is an answer

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen. A table with a red note stands at the back. Kate stands at a stove at the left, and Jack sits "
           "with a sack of lentils at the right. A telephone stands in front.",
    "legend": [["the note: a cancel", "poison"], ["a call", "req"], ["an answer", "back"]],
    "view": {"wide": [-350, -190, 700, 390], "phone": [-170, -210, 340, 440]},
    "slots": {
        "top": {"wide": [0, -168], "phone": [0, -192]},
        "left": {"wide": [-216, -100], "phone": [0, -161]},
        "right": {"wide": [216, -100], "phone": [0, 211]},
        "bl": {"wide": [-196, 108], "phone": [0, 149]},
        "br": {"wide": [196, 108], "phone": [0, 180]},
    },
    "things": {
        "table": {"kind": "DinnerTable", "at": [-7, 7], "phone": [-5, 5], "name": "Table"},
        "kate": {"kind": "Cook", "at": [-7, -7], "phone": [-4, -4], "name": "Kate", "opts": {"skin": "light", "hair": "#a5632f", "face": "right"}},
        "jack": {"kind": "LentilTable", "at": [7, 7], "phone": [4, 4], "name": "Jack", "opts": {"face": "left"}},
        "pan": {"kind": "Burner", "at": [7, 7], "phone": [4, 4], "name": "Jam pan", "opts": {"mat": {"top": "#f3b47f", "side": "#c9733c"}}},
        "clock": {"kind": "AlarmClock", "at": [7, 7], "phone": [4, 4], "name": "Kitchen timer"},
        "phone": {"kind": "Telephone", "at": [7, -7], "phone": [4, -4], "name": "Telephone"},
    },
    "links": {
        "lk": ["table", "kate", {"variant": "dashed"}],
        "lj": ["table", "jack", {"variant": "dashed"}],
        "lc": ["clock", "table"],
        "call": ["kate", "phone", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: the note, and Kate reads it in a pause
            "part": 0,
            "title": "You leave a note on the table, and Kate reads it and stops",
            "chips": ["`job.cancel()`", "`delay` reads the mark, and throws", "Work with no pause goes on"],
            "show": ["table", "kate", "jack", "phone"],
            "set": {"kate": {"state": "work"}, "table": {"plates": ["empty", "empty", "empty", "empty"]}},
            "beats": [
                {"say": "The dinner is off: your guests are ill. You leave a note on the kitchen table.",
                 "mark": ["table"], "set": {"phone": {"state": "ring"}, "table": {"plates": [], "note": "off"}}},
                {"say": "In the code, the note is `cancel()`. It stops nobody: it is only a mark on the job.",
                 "voice": "In the code, the note is cancel. It stops nobody: it is only a mark on the job.",
                 "mark": ["table"], "set": {"phone": {"state": "down"}},
                 "notes": [["top", "cancel(): a mark on the job", "sand"]]},
                {"say": "Kate waits for the soup, and in a pause she looks at the table. She stopped 1 to 2 ms after your note.",
                 "voice": "Kate waits for the soup, and in a pause she looks at the table. She stopped one or two milliseconds after your note.",
                 "mark": ["kate"], "set": {"kate": {"state": "idle"}}, "move": [[SEE_K, "poison", 2400]],
                 "notes": [["left", "in delay: stopped after 1 to 2 ms", "mint"]]},
                {"say": "Her pause is `delay`. It reads the note, and throws a `CancellationException`.",
                 "voice": "Her pause is a delay. It reads the note, and throws a cancellation exception.",
                 "mark": ["kate"],
                 "notes": [["bl", "delay threw, and finally ran", "plain"]]},
                {"say": "The kitchen is quiet now. But Jack still sorts lentils, for a dinner that nobody eats.",
                 "mark": ["jack"]},
            ],
        },
        {   # chapter 2, part 2: Jack never looks up: a loop needs a check
            "part": 1,
            "title": "Jack never looks up, so he sorts the full sack",
            "chips": ["`ensureActive()` in the loop", "The loop stops at its next check", "No check: it runs to its end"],
            "show": ["table", "kate", "jack", "phone"],
            "set": {"table": {"note": "off"}},
            "beats": [
                {"say": "Jack has a sack of lentils, and he counts the stones in it. He does not look at the table.",
                 "mark": ["jack"], "set": {"jack": {"stones": 3}}},
                {"say": "So he works for 911 ms more, until the sack is empty.",
                 "voice": "So he works for nine hundred eleven milliseconds more, until the sack is empty.",
                 "mark": ["jack"], "set": {"jack": {"sack": "empty", "stones": 5}},
                 "notes": [["right", "no check: 911 ms after the cancel", "danger"]]},
                {"say": "A calculation has no pause in it, so it never reads the note. You must tell Jack to look up.",
                 "mark": ["jack"], "set": {"jack": {"sack": "full", "stones": 0}},
                 "notes": [["br", "no suspension point", "plain"]]},
                {"say": "Now Jack looks up after each 1,000 lentils, and he stops in 0 ms. In the code, that is `ensureActive()`.",
                 "voice": "Now Jack looks up after each thousand lentils, and he stops in zero milliseconds. In the code, that is ensure active.",
                 "mark": ["jack"], "set": {"jack": {"sack": "half", "stones": 2}}, "move": [[SEE_J, "poison", 1600]],
                 "notes": [["right", "a check for each 1,000: 0 ms", "mint"]]},
                {"say": "Now they both read your note. But one evening, Kate does not understand it.",
                 "mark": ["kate"]},
            ],
        },
        {   # chapter 3, part 3: the first fix that fails: runCatching takes the cancel for a failed call
            "part": 2,
            "title": "Kate takes the note for a failed call, and calls 17 more times",
            "chips": ["`runCatching { }` in a loop", "The mark stays on the job", "17 failed calls in the log"],
            "callout": ["next", "Rule", "Do not catch a `CancellationException` and go on. Throw it again, or catch only the exceptions that you expect."],
            "show": ["table", "kate", "jack", "phone"],
            "beats": [
                {"say": "Kate calls the butcher 20 times, and one bad call must not stop her. So each call has `runCatching` around it.",
                 "voice": "Kate calls the butcher twenty times, and one bad call must not stop her. So each call has run catching around it.",
                 "mark": ["kate"], "move": [[CALL, "req", 600], [CALL, "back", 1900, "back"]],
                 "notes": [["bl", "runCatching { phoneButcher() }", "plain"]]},
                {"say": "It looks correct. Then your note comes in call 3.",
                 "voice": "It looks correct. Then your note comes in call three.",
                 "mark": ["table"], "set": {"table": {"note": "off"}}, "move": [[SEE_K, "poison", 1500]]},
                {"say": "Kate reads it, and thinks: the call failed. She makes 17 more calls, in 2 ms.",
                 "voice": "Kate reads it, and thinks: the call failed. She makes seventeen more calls, in two milliseconds.",
                 "mark": ["kate"], "move": [[CALL, "req", 1800], [CALL, "req", 2200], [CALL, "req", 2600], [CALL, "req", 3000]],
                 "notes": [["left", "17 calls after the cancel", "danger"]]},
                {"say": "A `catch` does not take the note off the table. So each pause throws again, at once.",
                 "voice": "A catch does not take the note off the table. So each pause throws again, at once.",
                 "mark": ["table"], "move": [[SEE_K, "poison", 2600]],
                 "notes": [["top", "the mark stays on the job", "plain"]]},
                {"say": "So Kate throws the exception again, and then she makes no more calls. But then, who gives the jam pan back?",
                 "mark": ["kate"],
                 "notes": [["left", "with a rethrow: 0 calls", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the borrowed pan: cleanup that pauses
            "part": 3,
            "title": "For the jam pan, Kate makes one last call before she stops",
            "chips": ["`withContext(NonCancellable)`", "This one block ignores the mark", "The pan does not go back"],
            "show": ["table", "kate", "pan", "phone"],
            "set": {"phone": {"name": "Lending desk"}, "table": {"note": "off"}, "pan": {"state": "off"}},
            "beats": [
                {"say": "The jam pan is from the community kitchen, and it must go back. Kate calls the desk for that.",
                 "mark": ["pan"],
                 "notes": [["right", "borrowed on ticket-7", "plain"]]},
                {"say": "Her call is in `finally`, so it runs after your note. But the call pauses, reads the note, and fails.",
                 "voice": "Her call is in finally, so it runs after your note. But the call pauses, reads the note, and fails.",
                 "mark": ["kate"], "move": [[CALL, "req", 600], [SEE_K, "poison", 3600]],
                 "notes": [["left", "giving back failed, after 1 ms", "danger"]]},
                {"say": "Kate goes home, and the pan stays in your kitchen.",
                 "mark": ["pan"],
                 "notes": [["br", "the pan did not go back", "danger"]]},
                {"say": "With `NonCancellable` around this one call, Kate ignores the note. The pan went back after 60 ms.",
                 "voice": "With non cancellable around this one call, Kate ignores the note. The pan went back after sixty milliseconds.",
                 "mark": ["phone"], "links": {"lk": "off"}, "set": {"pan": {"state": "done"}}, "move": [[CALL, "req", 1200], [CALL, "back", 3600, "back"]],
                 "notes": [["left", "withContext(NonCancellable)", "mint"], ["br", "gave back the pan, after 60 ms", "mint"]]},
                {"say": "Keep such a call short, because nothing can stop it. And who leaves the note when you are not at home?",
                 "mark": ["table"]},
            ],
        },
        {   # chapter 5, part 5: the kitchen timer leaves the same note
            "part": 4,
            "title": "A kitchen timer leaves the same note, after 300 ms",
            "chips": ["`withTimeoutOrNull(300)`", "A timer cancels the block", "In `launch`, nobody hears of it"],
            "show": ["table", "kate", "clock", "phone"],
            "set": {"phone": {"name": "Bakery"}},
            "beats": [
                {"say": "Kate asks the bakery for bread, and the bakery needs 1.5 seconds. You set a kitchen timer to 300 ms.",
                 "voice": "Kate asks the bakery for bread, and the bakery needs one and a half seconds. You set a kitchen timer to three hundred milliseconds.",
                 "mark": ["clock"], "move": [[CALL, "req", 400]],
                 "notes": [["bl", "the bakery needs 1.5 seconds", "plain"]]},
                {"say": "The timer rings, and leaves the same note. `withTimeout` throws, and `withTimeoutOrNull` returns `null`.",
                 "voice": "The timer rings, and leaves the same note. With timeout throws, and with timeout or null returns null.",
                 "mark": ["table"], "set": {"clock": {"ringing": True}, "table": {"note": "time"}}, "move": [["lc", "poison", 400], [SEE_K, "poison", 2000]],
                 "notes": [["left", "returned null after 309 ms", "mint"]]},
                {"say": "But a cancel is not a failure. Inside `launch`, the dinner goes on with no bread, and nobody tells you.",
                 "voice": "But a cancel is not a failure. Inside launch, the dinner goes on with no bread, and nobody tells you.",
                 "mark": ["kate"],
                 "notes": [["bl", "returned with no exception at 324 ms", "danger"]]},
                {"say": "So make an error from the `null`, and you hear of it.",
                 "voice": "So make an error from the null, and you hear of it.",
                 "mark": ["kate"],
                 "notes": [["bl", "?: error(...): threw at 119 ms", "mint"]]},
                {"say": "A timer works when Kate can read the note. What if she cannot?",
                 "mark": ["table"]},
            ],
        },
        {   # chapter 6, part 6: where the fix stops: the old telephone line. Then the dinner is off again
            "part": 5,
            "title": "On the old telephone line, Kate cannot read the note",
            "chips": ["`runInterruptible { }`", "A cancel interrupts the thread", "A socket read ignores it"],
            "show": ["table", "kate", "clock", "phone"],
            "set": {"phone": {"name": "Old line", "state": "up"}, "table": {"note": "time"}, "clock": {"ringing": True}},
            "beats": [
                {"say": "The bakery also has an old line. Kate must hold the phone until a person answers: 1,505 ms.",
                 "voice": "The bakery also has an old line. Kate must hold the phone until a person answers: one and a half seconds.",
                 "mark": ["kate"], "links": {"lk": "off"}, "move": [[CALL, "req", 1600]],
                 "notes": [["left", "withContext(IO): 1,505 ms", "danger"]]},
                {"say": "That is a blocking call. `runInterruptible` interrupts the thread, and Kate is free after 306 ms.",
                 "voice": "That is a blocking call. Run interruptible interrupts the thread, and Kate is free after three hundred six milliseconds.",
                 "mark": ["kate"], "links": {"lk": "dashed"}, "set": {"phone": {"state": "down"}}, "move": [[SEE_K, "poison", 2000]],
                 "notes": [["left", "runInterruptible: 306 ms", "mint"]]},
                {"say": "A socket read does not hear an interrupt, so give it a timeout of its own.",
                 "mark": ["phone"],
                 "notes": [["bl", "a socket read: 1,522 ms", "danger"]]},
                {"say": "The next time a dinner is off, Kate stops, Jack looks up, and the pan goes back.",
                 "remove": ["clock"], "add": ["jack"], "set": {"table": {"note": "off"}, "jack": {"sack": "half"}, "phone": {"name": "Telephone"}},
                 "mark": ["table"], "move": [[SEE_K, "poison", 1800], [SEE_J, "poison", 2600]],
                 "notes": [["left", "everybody reads the note", "mint"], ["bl", "the pan goes back first", "mint"]]},
                {"say": "In your code, which loop never looks up? And which call cannot put the phone down?",
                 "mark": ["kate", "jack"]},
            ],
        },
    ],
}
