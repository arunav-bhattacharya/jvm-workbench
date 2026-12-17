#!/usr/bin/env python3
"""The story video of conc-02, "A thread's life": writes content/story/conc-02.json (rules: brief/STORY.md).

The plan:
- The place: the mail room of your company, on a Friday evening. You want to lock the door and go home.
- The people: you (main), Vera (the relay, a thread that sends the letters) and Felix (a daemon that counts letters).
- The stake: you put a note "stop" on the desk of Vera, but five seconds later she is still in the room. The door
  stays open, or a letter is lost.
- The steps of the idea: the six states and the end of each wait; the thread dump (state line and stack, RUNNABLE and
  BLOCKED need care); interrupt() as a note and a flag (a sleeper wakes, a busy thread must look); the exception that
  clears the flag; join() with a time limit; a daemon thread is left, not stopped (the six parts of the lesson, in
  order).
- The first fix that fails: a catch block that prints a line and goes on; then a sleep of two seconds in place of
  join().
- The turn: set the flag again and return; ask with interrupt(), then wait with join() and a limit.
- The cost or the limit: a stop is cooperation, so a thread that never reads the flag does all its work; a plain
  join() waits with no limit; a daemon loses its cleanup.
- The return: the next Friday, the note stays on the desk and you lock the door on time. In your code, look for each
  catch of InterruptedException that throws the note away, and for each sleep that waits for a thread.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


SEND = [["in", "msg", 0], ["out", "msg", 1300]]
BASE = ["vera", "desk", "tray", "clock", "you", "post"]
DESKS = ["s1", "s2", "s3"]

STORY = {
    "slug": "conc-02", "lesson": "conc-02", "section": 0,
    "title": "A note on the desk: how a thread lives, and how it stops",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric mail room: Vera behind a desk, an out tray, a post box, an alarm clock and you.",
    "legend": [["a letter", "msg"], ["an interrupt", "req"], ["the alarm", "ping"]],
    "view": {"wide": [-360, -182, 720, 400], "phone": [-170, -210, 340, 464]},
    "slots": {
        "top": {"wide": [0, -162]},
        "left": {"wide": [-270, 0]}, "right": {"wide": [272, -14]},
        "low": {"wide": [-140, 176]}, "desks": {"wide": [250, 34]}, "low2": {"wide": [150, 180]},
    },
    "things": {
        "vera": {"kind": "Waiter", "at": [-4, 4], "name": "Vera", "tag": "over",
                 "opts": {"shirt": "green", "face": "right", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "desk": {"kind": "MailDesk", "at": [0, 0]},
        "tray": {"kind": "LetterTray", "at": [-12, 0], "name": "Out tray"},
        "clock": {"kind": "AlarmClock", "at": [0, 12], "name": "Alarm"},
        "you": {"kind": "Waiter", "at": [0, -12], "name": "You",
                "opts": {"manager": True, "shirt": "orange", "face": "right", "skin": "light", "hair": "#5a3a24"}},
        "post": {"kind": "PostBox", "at": [12, 0], "name": "Post box"},
        "report": {"kind": "Form", "at": [8, -8], "name": "A report",
                   "opts": {"rows": [{}, {}, {}, {"short": True}]}},
        "watch": {"kind": "Stopwatch", "at": [8, -8], "name": "A limit", "opts": {"value": 0.26}},
        # added for the deeper steps
        "door": {"kind": "SignDoor", "at": [6, -6], "name": "A door with one key", "opts": {"signs": ["sync"], "state": "open"}},
        "door2": {"kind": "SignDoor", "at": [12, 0], "name": "A door with one key", "opts": {"signs": ["sync"], "state": "stop"}},
        "phone": {"kind": "Telephone", "at": [-8, -8], "name": "Phone"},
        "s1": {"kind": "ServiceDesk", "at": [-6, 0], "opts": {"sign": "sleeper", "sleep": True, "shirt": "blue", "skin": "mid", "hair": "#2a211b"}},
        "s2": {"kind": "ServiceDesk", "at": [-2, 4], "opts": {"sign": "looks", "shirt": "blue", "skin": "light", "hair": "#5a3a24", "bun": True}},
        "s3": {"kind": "ServiceDesk", "at": [2, 8], "opts": {"sign": "deaf", "shirt": "blue", "skin": "deep", "hair": "#1f1a17"}},
        "felix": {"kind": "Typist", "at": [8, -8], "name": "Felix",
                  "opts": {"lines": 0, "shirt": "purple", "skin": "mid", "hair": "#9aa0aa", "face": "right"}},
        "lamp": {"kind": "FloorLamp", "at": [-8, -8], "name": "Light"},
    },
    "links": {
        "in": ["tray", "desk"], "out": ["desk", "post"],
        "note": ["you", "desk"], "alarm": ["clock", "desk", {"variant": "dashed"}],
        "wait": ["you", "vera", {"variant": "dashed", "heads": "none"}],
        "y1": ["you", "s1"], "y2": ["you", "s2", {"prefer": "U"}], "y3": ["you", "s3", {"prefer": "U"}],
    },
    "steps": [
        # ---- the place and the stake
        {"part": 0, "title": "Friday evening, and Vera does not leave",
         "chips": ["A relay that sends letters", "A request to stop", "A thread that stays alive"],
         "show": BASE,
         "beats": [
             B("It is Friday evening in the mail room of your company. You want to lock the door and go home.",
               mark=["you"], notes=[["low", "you want to go home", "plain"]]),
             B("Vera takes each letter from the out tray, and she puts it in the post box.",
               mark=["vera"], move=SEND + [["in", "msg", 2400], ["out", "msg", 3700]]),
             B("When the tray is empty, she sleeps for 200 ms. Then she looks at the tray again.",
               "When the tray is empty, she sleeps for two hundred milliseconds. Then she looks at the tray again.",
               mark=["clock"], set={"tray": {"letters": 0}}, move=[["alarm", "ping", 1800]],
               notes=[["right", "empty tray: sleep 200 ms", "plain"]]),
             B("You put a note on her desk: stop. Five seconds later, Vera is still in the room.",
               mark=["desk"], set={"desk": {"note": "STOP"}}, move=[["note", "req", 0]],
               notes=[["right", "5 s later: still there", "danger"]]),
             B("Why does she not stop? And when can you lock the door?", mark=["vera"]),
         ]},
        # ---- the six states
        {"part": 0, "title": "Vera is a thread, and a thread has a state",
         "chips": ["`t.getState()`", "Six values of `Thread.State`", "A state is a snapshot"],
         "show": BASE,
         "beats": [
             B("In the code, Vera is a thread, and you are the thread `main`.",
               "In the code, Vera is a thread, and you are the thread main.",
               mark=["vera", "you"], notes=[["top", "Vera is a thread", "sand"], ["low", "you are main", "sand"]]),
             B("A thread is one path of work in a program. Ask a thread for its state, and it gives one of six answers.",
               mark=["vera"], notes=[["top", "t.getState(): 1 of 6 states", "plain"]]),
             B("Before `start()`, Vera is `NEW`. She is only an object, and the operating system has no thread for her.",
               "Before start, Vera is new. She is only an object, and the operating system has no thread for her.",
               mark=["vera"], notes=[["left", "before start(): NEW", "plain"]]),
             B("After `start()`, she is `RUNNABLE`. She works, or she is ready and waits for her turn.",
               "After start, she is runnable. She works, or she is ready and waits for her turn.",
               mark=["vera"], move=SEND, notes=[["left", "before start(): NEW", "plain"], ["left", "after start(): RUNNABLE", "mint"]]),
             B("In the code, `start()` makes the thread of the operating system, and that thread calls `run()`.",
               "In the code, start makes the thread of the operating system, and that thread calls the run method.",
               mark=["vera"]),
             B("In her sleep of 200 ms, she is `TIMED_WAITING`. She waits with a time limit.",
               "In her sleep of two hundred milliseconds, she is timed waiting. She waits with a time limit.",
               mark=["clock"], set={"tray": {"letters": 0}}, move=[["alarm", "ping", 1600]],
               notes=[["right", "sleep(200): TIMED_WAITING", "plain"]]),
             B("When `run()` returns or throws an exception, she is `TERMINATED`. That state is final.",
               "When her run method returns or throws an exception, she is terminated. That state is final.",
               mark=["vera"], notes=[["right", "sleep(200): TIMED_WAITING", "plain"], ["right", "run() ended: TERMINATED", "plain"]]),
         ]},
        {"part": 0, "title": "Three states wait, and each wait has its end",
         "chips": ["`synchronized`, `join()`, `sleep()`", "A free lock, a thread, a clock", "A state can change at once"],
         "show": ["vera", "desk", "tray", "clock", "you", "door"],
         "set": {"tray": {"letters": 0}},
         "beats": [
             B("Two more states also wait. A `synchronized` block is a door with one key, and the key is a lock.",
               "Two more states also wait. A synchronized block is a door with one key, and the key is a lock.",
               mark=["door"], notes=[["right", "synchronized: one key", "sand"]]),
             B("Only the thread with the key goes in. A thread at a locked door is `BLOCKED`.",
               "Only the thread with the key goes in. A thread at a locked door is blocked.",
               mark=["door"], set={"door": {"state": "stop"}}, notes=[["right", "at a held lock: BLOCKED", "plain"]]),
             B("A thread that waits for a second thread, with no time limit, is `WAITING`. `join()` and `wait()` lead there.",
               "A thread that waits for a second thread, with no time limit, is waiting. Join and wait lead there.",
               mark=["you"], notes=[["low", "for a thread: WAITING", "plain"]]),
             B("Each wait has its own end. A free lock ends the blocked state.",
               mark=["door"], set={"door": {"state": "go"}},
               notes=[["right", "BLOCKED: a free lock", "mint"]]),
             B("A second thread ends the waiting state. A second thread or the clock ends the timed wait.",
               mark=["clock"], move=[["alarm", "ping", 0]],
               notes=[["right", "BLOCKED: a free lock", "mint"], ["right", "WAITING: a second thread", "mint"],
                      ["right", "TIMED_WAITING: thread or clock", "mint"]]),
             B("A state is only a snapshot. One microsecond later, the thread can be in a different state.",
               mark=["vera"], notes=[["top", "a state is a snapshot", "sand"]]),
         ]},
        # ---- the thread dump
        {"part": 1, "title": "A thread dump shows the state and the stack",
         "chips": ["`jcmd <pid> Thread.print`", "A state line and a stack", "Line 39 of `OutboxRelay.run`"],
         "show": BASE,
         "set": {"tray": {"letters": 0}, "desk": {"note": "STOP"}},
         "beats": [
             B("Five seconds after the note, you write a report about each person in the room. In the code, this report is a thread dump.",
               add=["report"], mark=["report"], notes=[["low", "5 s after the note: alive", "danger"], ["low", "a report: a thread dump", "sand"]]),
             B("A tool of the JDK, `jcmd`, makes the dump. You give it the process id, the number of the program.",
               "A tool of the Java kit, J C M D, makes the dump. You give it the process id, the number of the program.",
               mark=["report"], notes=[["top", "jcmd <pid> Thread.print", "plain"]]),
             B("The dump gives two things for each thread: the state, and the stack. The stack is the list of method calls of the thread.",
               mark=["report"], notes=[["right", "the state and the stack", "plain"]]),
             B("The state line of Vera says `TIMED_WAITING (sleeping)`.",
               "The state line of Vera says timed waiting, sleeping.",
               mark=["report"], notes=[["right", "TIMED_WAITING (sleeping)", "danger"]]),
             B("Her stack says where: in `sleep`, from line 39 of the run method of the relay.",
               "Her stack says where: in sleep, from line thirty-nine of the run method of the relay.",
               mark=["report"], notes=[["right", "TIMED_WAITING (sleeping)", "danger"], ["right", "at Thread.sleep", "plain"],
                                       ["right", "OutboxRelay.run: line 39", "plain"]]),
             B("So Vera got your note, and then she went to sleep again.", mark=["vera", "clock"]),
         ]},
        {"part": 1, "title": "A state is a hint, and the stack is evidence",
         "chips": ["`RUNNABLE` with no work", "`BLOCKED` only for `synchronized`", "Two or three dumps"],
         "show": ["vera", "desk", "tray", "clock", "you", "report", "door2", "phone"],
         "set": {"tray": {"letters": 0}},
         "beats": [
             B("Two states need care in a dump. First, `RUNNABLE` is not always work.",
               "Two states need care in a dump. First, runnable is not always work.",
               mark=["report"]),
             B("A thread that waited for a network connection showed `RUNNABLE`. It did no work: it only waited for a call.",
               "A thread that waited for a network connection showed runnable. It did no work: it only waited for a call.",
               mark=["phone"], notes=[["low", "accept(): RUNNABLE, no work", "danger"]]),
             B("Second, `BLOCKED` is only for `synchronized`. A thread at a `ReentrantLock`, the second type of lock, showed `WAITING`.",
               "Second, blocked is only for synchronized. A thread at a reentrant lock, the second type of lock, showed waiting.",
               mark=["door2"], notes=[["right", "synchronized: BLOCKED", "plain"], ["right", "ReentrantLock: WAITING", "danger"]]),
             B("So the state is a hint, and the stack is the evidence.",
               mark=["report"], notes=[["top", "the stack is the evidence", "mint"]]),
             B("Take two or three dumps, five seconds apart. A thread at the same line in each dump is stuck there.",
               mark=["report"], notes=[["top", "the stack is the evidence", "mint"], ["top", "2 or 3 dumps, 5 s apart", "plain"]]),
         ]},
        # ---- interrupt()
        {"part": 2, "title": "No call stops a thread: you leave a note",
         "chips": ["`t.interrupt()`", "A flag, and a wake-up", "`Thread.stop()` is gone"],
         "show": BASE,
         "beats": [
             B("You cannot pull Vera out of the room. Java has no call that stops a thread by force.",
               mark=["you"], notes=[["low", "no stop by force", "plain"]]),
             B("The old call, `Thread.stop()`, ended a thread at any line, in the middle of an update.",
               "The old call, thread stop, ended a thread at any line, in the middle of an update.",
               mark=["vera"], notes=[["left", "Thread.stop(): at any line", "danger"]]),
             B("In JDK 25, that call throws an exception. The pages of JDK 26 no longer list it.",
               "In Java twenty-five, that call throws an exception. The pages of Java twenty-six no longer list it.",
               mark=["vera"], notes=[["left", "Thread.stop(): at any line", "danger"], ["left", "JDK 25: an exception", "plain"]]),
             B("You can only leave a note, and the note is `interrupt()`. It sets a flag in the thread: the interrupt flag.",
               "You can only leave a note, and the note is interrupt. It sets a flag in the thread: the interrupt flag.",
               mark=["desk"], set={"desk": {"note": "STOP"}}, move=[["note", "req", 0]],
               notes=[["top", "the note is the interrupt flag", "sand"]]),
             B("If she sleeps, the alarm wakes her at once. Then `sleep` throws an `InterruptedException`.",
               "If she sleeps, the alarm wakes her at once. Then sleep throws an interrupted exception.",
               mark=["clock"], set={"clock": {"ringing": True}, "tray": {"letters": 0}}, move=[["alarm", "ping", 0]],
               notes=[["right", "sleep, wait, join: wake at once", "plain"]]),
             B("If she works, the note only lies on the desk. Nothing occurs until her code looks at the flag.",
               mark=["desk"], set={"clock": {"ringing": False}, "tray": {"letters": 3}}, move=SEND,
               notes=[["right", "sleep, wait, join: wake at once", "plain"], ["right", "a busy thread must look", "danger"]]),
         ]},
        {"part": 2, "title": "One thread looked at the flag, one never looked",
         "chips": ["`StopRequest`", "Three threads, one request", "A thread that never looks"],
         "show": ["you", *DESKS],
         "beats": [
             B("A test shows the two cases with three threads, one at each desk.", mark=DESKS),
             B("The first thread sleeps for ten seconds.", mark=["s1"], notes=[["desks", "sleeper: sleep 10 s", "plain"]]),
             B("The second thread does short batches of work. It looks at its flag after each batch.",
               mark=["s2"], notes=[["desks", "sleeper: sleep 10 s", "plain"], ["desks", "looks: reads the flag", "plain"]]),
             B("The third thread does twenty thousand batches, and it never looks at its flag.",
               mark=["s3"], notes=[["desks", "sleeper: sleep 10 s", "plain"], ["desks", "looks: reads the flag", "plain"],
                                   ["desks", "deaf: 20,000 batches", "plain"]]),
             B("After two hundred milliseconds, `main` interrupts all three threads. What do you expect?",
               "After two hundred milliseconds, main interrupts all three threads. What do you expect?",
               mark=["you"], move=[["y1", "req", 0], ["y2", "req", 200], ["y3", "req", 400]],
               notes=[["low", "interrupt() at 219 ms", "plain"]]),
             B("The sleeper woke at once, and it stopped eighteen milliseconds after the request.",
               mark=["s1"], set={"s1": {"sleep": False, "clerk": False}}, notes=[["desks", "sleeper: stopped, 18 ms", "mint"]]),
             B("The second thread saw the flag after three thousand fifty-two batches. It also stopped after eighteen milliseconds.",
               mark=["s2"], set={"s2": {"clerk": False}},
               notes=[["desks", "sleeper: stopped, 18 ms", "mint"], ["desks", "looks: stopped, 18 ms", "mint"]]),
             B("The third thread did all twenty thousand batches. It had the flag for one point two six seconds, and it did not stop.",
               mark=["s3"], set={"s3": {"bad": True}},
               notes=[["desks", "sleeper: stopped, 18 ms", "mint"], ["desks", "looks: stopped, 18 ms", "mint"],
                      ["desks", "deaf: 1.26 s more", "danger"]]),
             B("So a stop in Java is cooperation. The interrupt asks, and the thread reads the flag when its data is complete.",
               mark=["s2"], notes=[["top", "a stop is cooperation", "sand"], ["top", "read the flag after a full batch", "mint"]]),
         ]},
        # ---- the exception clears the flag
        {"part": 3, "title": "The alarm wakes Vera, and takes the note away",
         "chips": ["`catch (InterruptedException e)`", "The exception clears the flag", "The request is gone"],
         "show": BASE,
         "set": {"tray": {"letters": 0}, "desk": {"note": "STOP"}},
         "beats": [
             B("Now back to Vera. She was asleep when your note came.", mark=["vera"], notes=[["low", "Vera: in sleep(200)", "plain"]]),
             B("The alarm rings, and Vera wakes up. In the code, `sleep` throws an `InterruptedException`.",
               "The alarm rings, and Vera wakes up. In the code, sleep throws an interrupted exception.",
               mark=["clock"], set={"clock": {"ringing": True}}, move=[["alarm", "ping", 0]]),
             B("Before the exception goes out, it clears the flag. So the alarm takes your note away.",
               mark=["desk"], set={"desk": {"note": None}, "clock": {"ringing": False}},
               notes=[["left", "the flag is false", "danger"]]),
             B("Vera catches the exception, prints one line, and goes back to her loop.",
               mark=["vera"], notes=[["right", "relay interrupted, carrying on", "plain"]]),
             B("She finds an empty desk, and she sleeps again. Only her catch block knew about the request, and it told nobody.",
               mark=["clock"], notes=[["left", "the flag is false", "danger"], ["left", "the request is gone", "danger"]]),
         ]},
        {"part": 3, "title": "Put the note back, and then stop",
         "chips": ["`Thread.currentThread().interrupt()`", "`isInterrupted()` only reads", "`Thread.interrupted()` clears"],
         "show": BASE,
         "set": {"tray": {"letters": 0}},
         "callout": ["next", "Rule", "After you catch `InterruptedException`, set the flag again, and stop the work."],
         "beats": [
             B("The fix has two parts. In the catch block, Vera sets the flag again, and then she returns.",
               mark=["vera"], notes=[["left", "1. interrupt() again", "mint"], ["left", "2. return", "mint"]]),
             B("Now the note is on the desk again, and the loop sees it and ends.",
               mark=["desk"], set={"desk": {"note": "STOP"}}, notes=[["right", "the flag is true", "mint"]]),
             B("A second correct way: do not catch the exception. Let it go up to the caller of the method.",
               mark=["vera"], notes=[["top", "throws InterruptedException", "plain"]]),
             B("Two calls read the flag. `isInterrupted()` only reads it.",
               "Two calls read the flag. Is interrupted only reads it.",
               mark=["desk"], notes=[["low", "isInterrupted(): only reads", "mint"]]),
             B("The static `Thread.interrupted()` reads the flag, and it also clears it.",
               "The static call thread dot interrupted reads the flag, and it also clears it.",
               mark=["desk"], notes=[["low", "isInterrupted(): only reads", "mint"], ["low", "Thread.interrupted(): clears", "danger"]]),
             B("So use `isInterrupted()` in the condition of a loop.",
               "So use is interrupted in the condition of a loop.",
               mark=["desk"], notes=[["top", "while (!isInterrupted())", "mint"]]),
             B("Now Vera stops. But she can still have one letter in her hand.",
               mark=["vera"], set={"tray": {"letters": 1}}, move=[["in", "msg", 0]]),
         ]},
        # ---- join() with a time limit
        {"part": 4, "title": "A sleep is a guess about Vera",
         "chips": ["`Thread.sleep(2_000)`", "`join()` waits for the end", "A wait with no limit"],
         "show": BASE,
         "set": {"desk": {"note": "STOP"}, "tray": {"letters": 1}},
         "beats": [
             B("Before you lock the door, Vera must be out. In the code, `main` must wait before it closes the mail connection.",
               "Before you lock the door, Vera must be out. In the code, main must wait before it closes the mail connection.",
               mark=["you"], notes=[["low", "wait, then mailer.close()", "plain"]]),
             B("The first idea: interrupt her, sleep for two seconds, and then lock the door.",
               mark=["clock"], notes=[["right", "Thread.sleep(2_000)", "plain"]]),
             B("A sleep always costs two full seconds. And it makes no promise about Vera.",
               mark=["vera"], notes=[["right", "Thread.sleep(2_000)", "plain"], ["right", "2 s, and no promise", "danger"]]),
             B("`join()` waits for the thread itself. It returns when the thread ends.",
               "Join waits for the thread itself. It returns when the thread ends.",
               mark=["you", "vera"], notes=[["low", "join(): wait for the end", "mint"]]),
             B("After `join()` returns, you also see each value that the thread wrote.",
               "After join returns, you also see each value that the thread wrote.",
               mark=["you"], notes=[["low", "join(): wait for the end", "mint"], ["low", "then: all writes seen", "mint"]]),
             B("But a plain `join()` waits with no limit. A Vera with the bug never ends, so you wait until you press Control C.",
               "But a plain join waits with no limit. A Vera with the bug never ends, so you wait until you press Control C.",
               mark=["vera"], notes=[["right", "join(): no limit", "danger"]]),
         ]},
        {"part": 4, "title": "A limit on join() makes no wait longer",
         "chips": ["`join(Duration.ofSeconds(5))`", "`true` if the thread ended", "Keep `sleep` for a pause"],
         "show": BASE,
         "set": {"desk": {"note": "STOP"}, "tray": {"letters": 1}},
         "callout": ["next", "Rule", "Ask with `interrupt()`, and then wait with `join()` and a time limit."],
         "beats": [
             B("So give the wait a limit: `join` with a `Duration` of five seconds. Since JDK 19, this call returns true if the thread ended.",
               "So give the wait a limit: join with a duration of five seconds. Since Java nineteen, this call returns true if the thread ended.",
               add=["watch"], mark=["watch"], notes=[["top", "join(Duration.ofSeconds(5))", "mint"]]),
             B("Does a limit make the wait longer? Make a guess.", mark=["watch"]),
             B("In a test, a worker got a price from a slow service after five hundred milliseconds.",
               mark=["vera"], move=SEND, notes=[["low", "the service: 500 ms", "plain"]]),
             B("With a limit of one hundred milliseconds, `join()` returned after one hundred thirteen to one hundred eighteen milliseconds.",
               "With a limit of one hundred milliseconds, join returned after one hundred thirteen to one hundred eighteen milliseconds.",
               mark=["watch"], set={"watch": {"value": 0.06}},
               notes=[["right", "limit 100 ms: 113 to 118 ms", "plain"]]),
             B("The worker was not done, and the price was zero.",
               mark=["vera"], notes=[["right", "limit 100 ms: 113 to 118 ms", "plain"], ["right", "ended=false, price=0", "danger"]]),
             B("With a limit of two seconds, `join()` returned after five hundred nine to five hundred twenty milliseconds, with the price.",
               "With a limit of two seconds, join returned after five hundred nine to five hundred twenty milliseconds, with the price.",
               mark=["watch"], set={"watch": {"value": 0.26}},
               notes=[["right", "limit 2,000 ms: 509 to 520 ms", "mint"], ["right", "ended=true, price=10842", "mint"]]),
             B("The second call did not use its two seconds. It returned when the worker ended.", mark=["watch"]),
             B("Keep `sleep` for a pause, such as the pause of Vera between two looks at the tray.",
               "Keep sleep for a pause, such as the pause of Vera between two looks at the tray.",
               mark=["clock"], move=[["alarm", "ping", 0]], notes=[["low", "sleep: only for a pause", "plain"]]),
         ]},
        # ---- the daemon
        {"part": 5, "title": "The light goes out on Felix",
         "chips": ["`setDaemon(true)`", "The JVM does not wait", "A `finally` that does not run"],
         "show": ["vera", "desk", "tray", "clock", "you", "post", "lamp"],
         "set": {"tray": {"letters": 3}},
         "beats": [
             B("Felix also works in the mail room. He counts the letters, and he writes one line each two hundred milliseconds.",
               add=["felix"], mark=["felix"], set={"felix": {"lines": 1}}, notes=[["right", "one line each 200 ms", "plain"]]),
             B("You made Felix a daemon. A daemon is a thread that the Java Virtual Machine does not wait for.",
               mark=["felix"], notes=[["low", "a daemon: nobody waits", "sand"]]),
             B("You set this before `start()`. After `start()`, the call throws an `IllegalThreadStateException`.",
               "You set this before start. After start, the call throws an illegal thread state exception.",
               mark=["felix"], set={"felix": {"lines": 2}}, notes=[["low", "a daemon: nobody waits", "sand"], ["low", "setDaemon(true), then start()", "plain"]]),
             B("The program ends when the last thread that is not a daemon ends.",
               mark=["lamp"], notes=[["top", "the end: the last normal thread", "sand"]]),
             B("Vera is done. You go home after seven hundred milliseconds, and Felix wrote four lines.",
               remove=["you", "vera"], mark=["felix"], set={"felix": {"lines": 4}},
               notes=[["low", "main returned: 700 ms", "plain"]]),
             B("The light goes out at once. The Java Virtual Machine did not stop Felix: it left him in the middle of his work.",
               mark=["lamp", "felix"], set={"lamp": {"on": False}}),
             B("His `finally` block did not run, so his cleanup did not occur. Three runs showed the same.",
               "His finally block did not run, so his cleanup did not occur. Three runs showed the same.",
               mark=["felix"], notes=[["right", "finally: did not run", "danger"]]),
         ]},
        {"part": 5, "title": "Ask, wait, and then go home",
         "chips": ["`interrupt()`, then `join()`", "The `finally` block runs", "A daemon for work you can lose"],
         "show": ["vera", "desk", "tray", "clock", "you", "post", "lamp", "felix"],
         "set": {"felix": {"lines": 4}},
         "beats": [
             B("The clean way is a request and a wait. Felix is not a daemon now.",
               mark=["felix"], notes=[["right", "setDaemon(false)", "plain"]]),
             B("Before `main` returns, it interrupts Felix and joins him. Now his `finally` block runs, and then `main` ends.",
               "Before main returns, it interrupts Felix and joins him. Now his finally block runs, and then main ends.",
               mark=["you", "felix"], notes=[["right", "setDaemon(false)", "plain"], ["right", "finally block ran", "mint"]]),
             B("So when is a daemon correct? Only for work that you can lose at any line.",
               mark=["felix"], notes=[["low", "a daemon: work you can lose", "sand"]]),
             B("You can lose a count. Vera must not stop between sent and marked as sent, so she is never a daemon.",
               mark=["vera"], move=SEND),
         ]},
        # ---- the return
        {"part": 5, "title": "Next Friday, you lock the door on time",
         "chips": ["`interrupt()` asks", "Set the flag again, and return", "`join()` with a limit"],
         "show": BASE + ["watch"],
         "set": {"tray": {"letters": 0}},
         "beats": [
             B("Next Friday, in the same mail room, you put the note on the desk again. In the code, that is `interrupt()`.",
               "Next Friday, in the same mail room, you put the note on the desk again. In the code, that is interrupt.",
               mark=["desk"], set={"desk": {"note": "STOP"}}, move=[["note", "req", 0]],
               notes=[["low", "interrupt(): the request", "mint"]]),
             B("The alarm wakes Vera, and she puts the note back. She ends after a full batch.",
               mark=["vera"], set={"clock": {"ringing": True}}, move=[["alarm", "ping", 0]],
               notes=[["right", "the note stays on the desk", "mint"]]),
             B("You wait at the door with a limit of five seconds. She comes out, and you lock the door.",
               mark=["watch"], set={"clock": {"ringing": False}}, notes=[["top", "join() with a limit of 5 s", "mint"]]),
             B("In your code, look for each catch of `InterruptedException` that throws the note away.",
               "In your code, look for each catch of an interrupted exception that throws the note away.",
               mark=["desk"], notes=[["low", "a catch that loses the flag?", "sand"]]),
             B("And look for each sleep that waits for a thread, in place of `join()` with a limit.",
               "And look for each sleep that waits for a thread, in place of join with a limit.",
               mark=["clock"], notes=[["low", "a catch that loses the flag?", "sand"], ["low", "a sleep in place of join()?", "sand"]]),
         ]},
    ],
}

# the dashed line from you to Vera shows only when you wait for her (join)
for st in STORY["steps"]:
    st.setdefault("links", {})["wait"] = "hide"
for si, bi in [(9, 3), (13, 2)]:
    STORY["steps"][si]["beats"][bi]["links"] = {"wait": "dashed"}

# the code panel: real code or output for the steps where the code is the point (step index: title, lines, beat -> lines)
STATES = ["before start():         NEW",
          "inside sleep(2000):     TIMED_WAITING",
          "in a busy loop:         RUNNABLE",
          "inside wait():          WAITING",
          "entering a held lock:   BLOCKED",
          "after join():           TERMINATED"]
CODE = {
    1: ("Output of ThreadStates", STATES, {1: [0, 1, 2, 3, 4, 5], 2: [0], 3: [2], 4: [2], 5: [1], 6: [5]}),
    2: ("Output of ThreadStates", STATES, {1: [4], 2: [3], 3: [4], 4: [3, 1]}),
    3: ("jcmd <pid> Thread.print", [
        "\"outbox-relay\" #28 ... waiting on condition",
        "  java.lang.Thread.State: TIMED_WAITING",
        "                          (sleeping)",
        "  at java.lang.Thread.sleep(...)",
        "  at ...OutboxRelay.run(",
        "         OutboxRelay.java:39)"], {1: [0], 2: [1, 3], 3: [1, 2], 4: [3, 4, 5], 5: [3]}),
    6: ("Output of StopRequest", [
        " 219 ms main:    interrupt() on all three",
        " 237 ms sleeper: InterruptedException",
        " 237 ms looks:   saw the flag after 3,052",
        "                 batches, and stopped",
        "1478 ms deaf:    20,000 of 20,000 batches,",
        "                 flag is true"], {4: [0], 5: [1], 6: [2, 3], 7: [4, 5]}),
    7: ("OutboxRelay.java (the bug)", [
        "try {",
        "    Thread.sleep(idleMillis);",
        "} catch (InterruptedException e) {",
        "    System.err.println(",
        "        \"relay interrupted, carrying on\");",
        "}   // the request is gone"], {1: [1], 2: [2], 3: [3, 4], 4: [5]}),
    8: ("OutboxRelay.java (the fix)", [
        "} catch (InterruptedException e) {",
        "    Thread.currentThread().interrupt();",
        "    return;",
        "}",
        "while (!Thread.currentThread()",
        "        .isInterrupted()) { ... }",
        "Thread.interrupted()  // reads AND clears"], {0: [1, 2], 1: [4, 5], 3: [5], 4: [6], 5: [4, 5]}),
    10: ("Shutdown.java", [
        "relay.interrupt();",
        "boolean stopped =",
        "    relay.join(Duration.ofSeconds(5));",
        "if (!stopped) System.err.println(",
        "    \"the relay still runs after 5 s\");",
        "mailer.close();"], {0: [1, 2], 6: [2], 7: [0]}),
    11: ("DaemonDemo.java", [
        "Thread metrics =",
        "    new Thread(flusher, \"metrics-flusher\");",
        "metrics.setDaemon(true);  // before start()",
        "metrics.start();"], {0: [0, 1], 1: [2], 2: [2, 3]}),
    12: ("Output, with interrupt() and join()", [
        "metrics: flush 4",
        "metrics: finally block ran",
        "main: done, returning"], {1: [1, 2]}),
}
for si, (title, lines, by) in CODE.items():
    assert len(lines) <= 8 and all(len(l) <= 44 for l in lines), (si, [l for l in lines if len(l) > 44])
    STORY["steps"][si]["code"] = {"title": title, "lines": lines}
    for bi, ln in by.items():
        STORY["steps"][si]["beats"][bi]["line"] = ln

out = ROOT / "content/story/conc-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
