"""The stage of lesson conc-02: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the mail room of your company, on a Friday evening.
  The people      Vera, who sends the letters, and Felix, who counts them. You want to go home: you are `main`.
  The stake       you cannot lock the door. Vera got your note to stop, and she sleeps again.
  The search      a report about the room (a thread dump) shows where Vera is, and the desk shows that the note is gone.
  The first fix   a wait of 2 seconds before you lock: it always costs 2 seconds, and it makes no promise.
  The turn        Vera puts the note back and stops, and you wait at the door with join() and a limit.
  The return      the next Friday you lock the door on time.
  Where the fix stops: nobody waits for Felix, the daemon, and his cleanup does not run.

What each object is in code: Vera is a thread (the relay of the lesson), you are `main`, the note on the desk is the
interrupt flag, the alarm clock ends a sleep, the report is a thread dump, the stopwatch is the limit of a join, and
Felix is a daemon thread (the metrics thread of the lesson). Each number in the text below is a number of the lesson text.

How code is said: `NEW` is "new", `RUNNABLE` is "runnable", `TIMED_WAITING` is "timed waiting", `interrupt()` is
"interrupt", `join()` is "join", `ReentrantLock` is "the second type of lock", `finally` is "finally", ms is "milliseconds".

The desk is in the middle of the floor, with Vera behind it. The four other things stand on the two axes through the
desk, so each link runs along an axis. The front of the scene has a place for the report and for a stopwatch.
"""

TRAY, SEND, NOTE, ALARM = "in", "out", "note", "alarm"   # "msg" is a letter, "req" is the note (the interrupt), "ping" is the alarm
WORK = [[TRAY, "msg", 0], [SEND, "msg", 1300]]

VERA = {"name": "Vera", "shirt": "green", "skin": "deep", "hair": "#1f1a17", "glasses": True}
FELIX = {"name": "Felix", "shirt": "purple", "skin": "mid", "hair": "#9aa0aa", "glasses": False}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric mail room. Vera stands behind a desk in the middle. Around the desk "
           "stand an out tray with letters, a post box, an alarm clock and you. Each of them has a link to the desk.",
    "legend": [["a letter", "msg"], ["an interrupt", "req"], ["the alarm", "ping"]],
    "view": {"wide": [-350, -176, 700, 384], "phone": [-170, -210, 340, 464]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -191]},
        "left": {"wide": [-250, 11], "phone": [0, -160]},
        "right": {"wide": [250, 11], "phone": [0, 202]},
    },
    "things": {
        "vera": {"kind": "Waiter", "at": [-4, 4], "phone": [-4, 4], "name": "Vera", "tag": "over",
                  "opts": {"shirt": "green", "face": "right", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "desk": {"kind": "MailDesk", "at": [0, 0], "phone": [0, 0]},
        "tray": {"kind": "LetterTray", "at": [-12, 0], "phone": [-8, 0], "name": "Out tray"},
        "clock": {"kind": "AlarmClock", "at": [0, 12], "phone": [0, 8], "name": "Alarm"},
        "you": {"kind": "Waiter", "at": [0, -12], "phone": [0, -8], "name": "You",
                 "opts": {"manager": True, "shirt": "orange", "face": "right", "skin": "light", "hair": "#5a3a24"}},
        "post": {"kind": "PostBox", "at": [12, 0], "phone": [8, 0], "name": "Post box"},
        "report": {"kind": "Form", "at": [8, -8], "phone": [8, -8], "name": "A report", "opts": {"rows": [{}, {}, {}, {"short": True}]}},
        "watch": {"kind": "Stopwatch", "at": [8, -8], "phone": [8, -8], "name": "A limit", "opts": {"value": 0.26}},
    },
    "links": {
        "in": ["tray", "desk"],
        "out": ["desk", "post"],
        "note": ["you", "desk"],
        "alarm": ["clock", "desk", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: Friday evening, and the states of Vera
            "part": 0,
            "title": "Vera works, sleeps or waits: a thread has one state",
            "chips": ["`t.getState()`", "One of six states", "A state is only a snapshot"],
            "show": ["vera", "desk", "tray", "clock", "you", "post"],
            "beats": [
                {"say": "It is Friday evening in the mail room of your company. You want to lock the door, but Vera is still inside.",
                 "mark": ["vera"], "move": [*WORK, [TRAY, "msg", 2200], [SEND, "msg", 3300]],
                 "notes": [["left", "you are main", "sand"]]},
                {"say": "Vera sends each letter from the tray. In the code, she is a thread, and at work she is `RUNNABLE`.",
                 "voice": "Vera sends each letter from the tray. In the code, she is a thread, and at work she is runnable.",
                 "mark": ["tray"], "move": WORK,
                 "notes": [["top", "Vera is a thread", "sand"], ["left", "before start(): NEW", "plain"], ["left", "at work: RUNNABLE", "mint"]]},
                {"say": "When the tray is empty, she sleeps for 200 ms: `TIMED_WAITING`. The clock ends that wait.",
                 "voice": "When the tray is empty, she sleeps for two hundred milliseconds: timed waiting. The clock ends that wait.",
                 "mark": ["clock"], "set": {"tray": {"letters": 0}}, "move": [[ALARM, "ping", 4200]],
                 "notes": [["right", "in sleep(200): TIMED_WAITING", "plain"]]},
                {"say": "At a locked door, her state is `BLOCKED`. `WAITING` means that only a second person can help.",
                 "voice": "At a locked door, her state is blocked. Waiting means that only a second person can help.",
                 "mark": ["vera"],
                 "notes": [["left", "at a lock: BLOCKED", "plain"], ["left", "for a second thread: WAITING", "plain"], ["right", "run() returned: TERMINATED", "plain"]]},
                {"say": "You put a note on her desk: stop. Why is she still there?",
                 "mark": ["you"], "set": {"desk": {"note": "STOP"}}, "move": [[NOTE, "req", 0]],
                 "notes": [["right", "you asked her to stop", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: the report about the room is a thread dump
            "part": 1,
            "title": "The report shows that Vera got your note, and sleeps again",
            "chips": ["`jcmd <pid> Thread.print`", "State and stack of each thread", "A search for `BLOCKED` only"],
            "show": ["vera", "desk", "tray", "clock", "you", "post"],
            "set": {"tray": {"letters": 0}},
            "beats": [
                {"say": "Five seconds later, Vera is still in the room. You are `main`, and you want to go home.",
                 "voice": "Five seconds later, Vera is still in the room. You are main, and you want to go home.",
                 "mark": ["you"],
                 "notes": [["right", "5 seconds later: still alive", "danger"]]},
                {"say": "So you write a report about the room. In the code, that is a thread dump.",
                 "add": ["report"], "mark": ["report"],
                 "notes": [["top", "jcmd <pid> Thread.print", "plain"]]},
                {"say": "Vera is in `TIMED_WAITING`, and her stack says `sleep`. She woke up for your note, and then she went to bed again.",
                 "voice": "Vera is in timed waiting, and her stack says sleep. She woke up for your note, and then she went to bed again.",
                 "mark": ["report"],
                 "notes": [["right", "TIMED_WAITING (sleeping)", "danger"]]},
                {"say": "Do not look for `BLOCKED` only. A thread at a `ReentrantLock` shows `WAITING`.",
                 "voice": "Do not look for blocked only. A thread at the second type of lock shows waiting.",
                 "mark": ["report"],
                 "notes": [["left", "synchronized: BLOCKED", "plain"], ["left", "ReentrantLock: WAITING", "plain"]]},
                {"say": "The state is a hint, and the stack is the evidence. So what did your note do?",
                 "mark": ["report"],
                 "notes": [["top", "the stack is the evidence", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: the note is interrupt()
            "part": 2,
            "title": "Your note wakes a sleeper, but a busy thread must look",
            "chips": ["`t.interrupt()`", "A flag, and a wake-up", "Code that does not read the flag"],
            "show": ["vera", "desk", "tray", "clock", "you", "post"],
            "beats": [
                {"say": "You cannot pull Vera out of the room: Java has no call that stops a thread by force.",
                 "mark": ["you"],
                 "notes": [["left", "no call stops a thread by force", "plain"]]},
                {"say": "You can only leave a note, and that note is `interrupt()`. If she sleeps, the alarm wakes her at once.",
                 "voice": "You can only leave a note, and that note is interrupt. If she sleeps, the alarm wakes her at once.",
                 "mark": ["desk"], "set": {"desk": {"note": "STOP"}, "clock": {"ringing": True}}, "move": [[NOTE, "req", 0], [ALARM, "ping", 4400]],
                 "notes": [["left", "the note is the interrupt flag", "sand"], ["right", "a sleeper wakes at once", "plain"]]},
                {"say": "If she works, the note only lies there. Nothing occurs until she looks at her desk.",
                 "mark": ["vera"], "set": {"clock": {"ringing": False}}, "move": WORK,
                 "notes": [["right", "a busy thread must look", "plain"]]},
                {"say": "One thread looked after each batch, and stopped after 18 ms. One never looked, and worked for 1.26 seconds more.",
                 "voice": "One thread looked after each batch, and stopped after eighteen milliseconds. "
                          "One never looked, and worked for more than one second.",
                 "mark": ["desk"], "move": [[TRAY, "msg", 4200], [SEND, "msg", 5400]],
                 "notes": [["right", "it looks: 18 ms", "mint"], ["right", "it does not look: 1.26 seconds", "danger"]]},
                {"say": "But Vera was asleep when your note came. So where is the note now?",
                 "mark": ["vera"],
                 "notes": [["left", "Vera was in sleep(200)", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: the exception takes the note away
            "part": 3,
            "title": "The alarm wakes Vera, and it takes your note away",
            "chips": ["`InterruptedException`", "The exception clears the flag", "The request is gone"],
            "callout": ["next", "Rule", "After you catch `InterruptedException`, set the flag again, and stop the work."],
            "show": ["vera", "desk", "tray", "clock", "you", "post"],
            "set": {"tray": {"letters": 0}, "desk": {"note": "STOP"}},
            "beats": [
                {"say": "The alarm rings, and Vera wakes up. But the alarm also takes your note away.",
                 "mark": ["clock"], "set": {"clock": {"ringing": True}}, "move": [[ALARM, "ping", 0]],
                 "notes": [["right", "sleep() clears the flag", "danger"]]},
                {"say": "The alarm is an `InterruptedException`, and it clears the flag. Vera finds an empty desk, and she sleeps again.",
                 "voice": "The alarm is an interrupted exception, and it clears the flag. Vera finds an empty desk, and she sleeps again.",
                 "mark": ["desk"], "set": {"desk": {"note": None}, "clock": {"ringing": False}},
                 "notes": [["left", "the flag is false", "danger"], ["right", "relay interrupted, carrying on", "plain"]]},
                {"say": "Only her catch block knew about your note, and it told nobody.",
                 "mark": ["vera"],
                 "notes": [["left", "the request is gone", "danger"]]},
                {"say": "So Vera puts the note back with her own hand: she sets the flag again, and she stops.",
                 "mark": ["desk"], "set": {"desk": {"note": "STOP"}},
                 "notes": [["left", "set the flag again, then return", "mint"], ["right", "the flag is true", "mint"]]},
                {"say": "But she can still have one letter in her hand. So when can you lock the door?",
                 "mark": ["you"],
                 "notes": [["top", "main closes the connection, but when?", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: wait at the door with join() and a limit
            "part": 4,
            "title": "With a limit of 2 seconds, `join()` returned after 512 ms",
            "chips": ["`join(Duration.ofSeconds(5))`", "Wait for the end of a thread", "A wait with no limit"],
            "callout": ["next", "Rule", "Ask with `interrupt()`, and then wait with `join()` and a time limit."],
            "show": ["vera", "desk", "tray", "clock", "you", "post"],
            "set": {"desk": {"note": "STOP"}, "tray": {"letters": 1}},
            "beats": [
                {"say": "First you wait for two seconds, and then you lock the door. Is Vera out?",
                 "mark": ["clock"], "move": [[TRAY, "msg", 600], [SEND, "msg", 2000]],
                 "notes": [["right", "Thread.sleep(2_000): a guess", "danger"]]},
                {"say": "You do not know. A sleep always costs two full seconds, and it makes no promise about Vera.",
                 "mark": ["vera"],
                 "notes": [["left", "no promise about the thread", "danger"]]},
                {"say": "So you stand at the door until she comes out. That is `join()`.",
                 "voice": "So you stand at the door until she comes out. That is join.",
                 "mark": ["you"],
                 "notes": [["left", "join(): wait for the thread itself", "mint"]]},
                {"say": "A thread with a bug never comes out, so use a limit. With a limit of two seconds, `join()` returned after 512 ms.",
                 "voice": "A thread with a bug never comes out, so use a limit. With a limit of two seconds, join returned after about half a second.",
                 "add": ["watch"], "mark": ["watch"],
                 "notes": [["right", "join() with a limit", "mint"], ["top", "limit 2,000 ms, returned after 512 ms", "mint"]]},
                {"say": "Vera is out, and you lock the door. But who is that person at the desk?",
                 "set": {"vera": FELIX, "desk": {"note": None}, "tray": {"letters": 3}}, "mark": ["vera"],
                 "notes": [["left", "not all threads ended", "plain"]]},
            ],
        },
        {   # chapter 6, part 6: Felix is a daemon, and the JVM leaves him
            "part": 5,
            "title": "The JVM leaves Felix in the middle of his work",
            "chips": ["`setDaemon(true)`", "The JVM does not wait", "A `finally` that does not run"],
            "show": ["vera", "desk", "tray", "clock", "you", "post"],
            "set": {"vera": FELIX},
            "beats": [
                {"say": "Felix counts the letters, and you made him a daemon. The JVM does not wait for such a thread.",
                 "mark": ["vera"],
                 "notes": [["top", "Felix: one line each 200 ms", "plain"]]},
                {"say": "You go home after 700 ms, and the light goes out. Felix is in the middle of his work.",
                 "voice": "You go home after seven hundred milliseconds, and the light goes out. Felix is in the middle of his work.",
                 "remove": ["you"], "mark": ["vera"],
                 "notes": [["left", "main returned after 700 ms", "plain"]]},
                {"say": "His `finally` block did not run, so there was no cleanup.",
                 "voice": "His finally block did not run, so there was no cleanup.",
                 "mark": ["vera"],
                 "notes": [["right", "the finally block did not run", "danger"]]},
                {"say": "You can lose a count. You cannot lose a letter, so Vera is never a daemon.",
                 "set": {"vera": VERA}, "mark": ["vera"], "move": [[TRAY, "msg", 600], [SEND, "msg", 2000]],
                 "notes": [["top", "a daemon: only for work that you can lose", "plain"]]},
                {"say": "Next Friday, Vera puts your note back, and you lock the door on time. "
                        "Which catch block in your code throws the note away?",
                 "add": ["you"], "set": {"desk": {"note": "STOP"}}, "mark": ["desk"], "move": [[NOTE, "req", 0]],
                 "notes": [["top", "interrupt(), then join() with a limit", "mint"], ["left", "the note is still there", "mint"],
                           ["right", "Vera ended, then you left", "mint"]]},
            ],
        },
    ],
}
