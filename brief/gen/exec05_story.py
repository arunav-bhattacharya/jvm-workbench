#!/usr/bin/env python3
"""The story video of exec-05, "Scheduled executors: fixed rate vs fixed delay": writes content/story/exec-05.json
(rules: brief/STORY.md).

The plan:
- The place: your lighthouse, in a week of thick fog.
- The people: Henry, the keeper, and later Molly, the second keeper.
- The stake: the ships hear the horn, and they stay away from the rocks. With no horn, a ship does not know where it is.
- The steps of the idea: three calls for later (one time, a fixed rate, a fixed delay) and the ScheduledFuture; one
  slow run, the catch-up of the fixed rate and the move of the fixed delay; a run that throws ends the schedule with no
  sign; one thread, so a slow task makes each other task late; cancel one task, or shut down the scheduler (the five
  parts of the lesson, in order).
- The first fix that fails: a catch in the task keeps the horn alive, but one night later the horn is silent again,
  because the long report holds the one keeper.
- The turn: the horn gets a keeper of its own (a scheduler of its own), and each failure goes into the log book.
- The real thing: the three methods of ScheduledExecutorService, ThreeWaysDemo, the model of the lab and
  RateVsDelayDemo, the two rules for the next due time, SilentDeathDemo and its catch, SharedThreadDemo with one and two
  threads, StopScheduleDemo, and their outputs.
- The cost or the limit: the plans are only in memory; a second thread does not help two slow tasks; close() can wait
  for minutes for a one-time task.
- The return: the next fog, Molly follows the clock, and each failure is in the book. In your code, look for each
  repeating task with no catch.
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


SOUND = {"house": {"horn": "sound"}}
BASE = ["house", "henry", "clock", "ship"]

STORY = {
    "slug": "exec-05", "lesson": "exec-05", "section": 0,
    "title": "A horn by the clock: how a scheduled executor runs work later",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric lighthouse with a fog horn. Henry, the keeper, stands in front of it. A clock and a ship are behind it.",
    "legend": [["starts a run", "req"], ["a signal", "msg"], ["a run that fails", "kill"]],
    "view": {"wide": [-350, -184, 700, 398], "phone": [-170, -190, 340, 382]},
    "slots": {
        "left": {"wide": [-196, -164]},
        "right": {"wide": [196, -164]},
        "low": {"wide": [0, 176]},
        "midl": {"wide": [-250, 40]},
        "midr": {"wide": [250, 40]},
    },
    "things": {
        "house": {"kind": "Lighthouse", "at": [0, 0], "name": "Fog horn"},
        "henry": {"kind": "ServiceDesk", "at": [0, -13], "name": "Henry", "opts": {"sign": "Keeper", "face": "right", "shirt": "blue", "skin": "light", "hair": "#8a8f99"}},
        "molly": {"kind": "Person", "at": [13, 0], "name": "Molly", "opts": {"face": "left", "shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True}},
        "molly2": {"kind": "ServiceDesk", "at": [0, -13], "name": "Molly", "opts": {"sign": "Horn", "face": "right", "shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True}},
        "clock": {"kind": "AlarmClock", "at": [-13, 0], "name": "Clock", "tag": "over"},
        "ship": {"kind": "Ship", "at": [0, 13], "name": "Ship", "tag": "over"},
        "food": {"kind": "Ship", "at": [13, 0], "name": "Food boat", "opts": {"load": True, "mat": {"top": "#f6cba3", "side": "#d98a4e"}}},
        "book": {"kind": "Ledger", "at": [13, 0], "name": "Log book", "opts": {"rows": 0}},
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
        # ---- part 0: three calls for later
        {"part": 0, "title": "In thick fog, the ships need your horn",
         "chips": ["Work for later, and again", "A keeper by the clock", "A ship on the rocks"],
         "show": BASE, "set": SOUND,
         "beats": [
             B("You look after a lighthouse, and this week the fog is thick.",
               mark=["house"]),
             B("The ships hear your fog horn, and they stay away from the rocks. With no horn, a ship does not know where it is.",
               mark=["ship"], move=[["ls", "msg", 0], ["ls", "msg", 1400]], notes=[["right", "no horn: danger", "danger"]]),
             B("Henry is the keeper. He looks at the clock, and he starts each signal of the horn on time.",
               mark=["henry"], move=[["lk", "req", 0], ["lh", "req", 900], ["ls", "msg", 1800]]),
             B("In the code, Henry is a thread of a `ScheduledExecutorService`. It is a pool for work that runs later, or again and again.",
               "In the code, Henry is a thread of a scheduled executor service. It is a pool for work that runs later, or again and again.",
               mark=["henry"], notes=[["midl", "the keeper: a thread", "sand"]]),
             B("The horn is a repeating task, and one signal is one run.",
               mark=["house"], notes=[["midr", "one signal: one run", "sand"]]),
         ]},
        {"part": 0, "title": "One time, by the clock, or with a rest",
         "chips": ["Three calls for later", "Three ways to count", "The wrong rule for the job"],
         "show": BASE + ["food"],
         "code": {"title": "ScheduledExecutorService", "lines": [
             "scheduler.schedule(",
             "    this::dropReservation, 15, MINUTES);",
             "scheduler.scheduleAtFixedRate(",
             "    this::sendHeartbeat, 0, 30, SECONDS);",
             "scheduler.scheduleWithFixedDelay(",
             "    this::refreshRate, 0, 5, SECONDS);"]},
         "beats": [
             B("A food boat comes one time, next week. In the code, a task for one time is `schedule`, with a delay.",
               "A food boat comes one time, next week. In the code, a task for one time is schedule, with a delay.",
               mark=["food"], line=[0, 1], move=[["lf", "req", 0]], notes=[["midr", "one time: schedule", "sand"]]),
             B("The horn follows a timetable: a signal at fixed times by the clock. That is `scheduleAtFixedRate`.",
               "The horn follows a timetable: a signal at fixed times by the clock. That is schedule at fixed rate.",
               set=SOUND, mark=["clock"], line=[2, 3], move=[["lk", "req", 0], ["lh", "req", 900], ["ls", "msg", 1800]],
               notes=[["left", "fixed rate: start to start", "sand"]]),
             B("Henry also cleans the lamp: after he cleans it, he rests, and then he cleans again. That is `scheduleWithFixedDelay`.",
               "Henry also cleans the lamp: after he cleans it, he rests, and then he cleans again. That is schedule with fixed delay.",
               mark=["henry"], line=[4, 5], notes=[["midl", "fixed delay: end to start", "sand"]]),
             B("The second argument of the two repeating methods is the initial delay: the wait before the first run.",
               mark=["clock"], line=[3, 5]),
         ]},
        {"part": 0, "title": "The fixed rate counts from each start",
         "chips": ["`ThreeWaysDemo`: runs of 40 ms", "About 100 ms, or about 150 ms", "No start is exact"],
         "show": BASE, "set": SOUND,
         "code": {"title": "Output of ThreeWaysDemo", "lines": [
             "schedule, after 250 ms:",
             "  started at [259] ms",
             "scheduleAtFixedRate, 100 ms:",
             "  started at [8, 116, 209, 308, 412]",
             "scheduleWithFixedDelay, 100 ms:",
             "  started at [8, 162, 310, 466, 613]"]},
         "beats": [
             B("A demo has runs of forty milliseconds, with a period and a delay of one hundred. Make a guess: how far apart do the runs start?",
               mark=["clock"], line=[2, 4]),
             B("The fixed rate started a run about each one hundred milliseconds. The forty milliseconds of a run are inside the period.",
               mark=["clock"], line=[2, 3], move=[["lk", "req", 0], ["ls", "msg", 1000], ["lk", "req", 2000], ["ls", "msg", 3000]],
               notes=[["left", "fixed rate: 93–108 ms apart", "mint"]]),
             B("The fixed delay started a run about each one hundred fifty milliseconds. That is forty for the run, and one hundred of rest.",
               mark=["henry"], line=[4, 5], notes=[["midl", "fixed delay: 147–160 ms", "plain"]]),
             B("No start is exact. A run at the fixed rate started seven to eighteen milliseconds after its due time.",
               mark=["clock"], line=[3], notes=[["right", "7 to 18 ms late", "plain"]]),
         ]},
        {"part": 0, "title": "Keep the ScheduledFuture, but do not wait on it",
         "chips": ["A `ScheduledFuture` for each call", "A repeating task has no result", "The plans are only in memory"],
         "show": BASE, "set": SOUND,
         "code": {"title": "Measured on the test Mac", "lines": [
             "ScheduledFuture<?> horn =",
             "    scheduler.scheduleAtFixedRate(...);",
             "",
             "horn.get(300, MILLISECONDS);",
             "// TimeoutException: no result",
             "horn.cancel(false);   // later"]},
         "beats": [
             B("Each of the three calls returns a `ScheduledFuture`. Keep it, so that you can cancel the task later.",
               "Each of the three calls returns a scheduled future. Keep it, so that you can cancel the task later.",
               mark=["house"], line=[0, 1, 5], notes=[["midr", "keep the ScheduledFuture", "sand"]]),
             B("Do not wait on it. A `get` with a limit of three hundred milliseconds threw a `TimeoutException`, because a repeating task has no result.",
               "Do not wait on it. A get with a limit of three hundred milliseconds threw a timeout exception, because a repeating task has no result.",
               mark=["house"], line=[3, 4]),
             B("And the scheduler keeps its plans in memory. A restart of the program loses each plan.",
               mark=["clock"], notes=[["left", "plans only in memory", "danger"]]),
             B("Each copy of the program also runs its own schedule. So put a job that the business needs, such as a daily sales report, in a scheduler outside the program.",
               mark=["clock"]),
         ]},
        # ---- part 1: one slow run
        {"part": 1, "title": "After one slow signal, late signals come together",
         "chips": ["Run 2 takes 250 ms", "The fixed rate catches up", "Late calls to a slow service"],
         "show": BASE, "set": {"house": {"horn": "stuck"}},
         "code": {"title": "Schedules.startTimes, the model of the lab", "lines": [
             "period 100 ms; run 2 takes 250 ms,",
             "each other run takes 10 ms",
             "",
             "fixed rate:   0, 100, 350, 360, 400, 500",
             "fixed delay:  0, 110, 460, 570, 680, 790"]},
         "beats": [
             B("One night, signal two is too long. The period is one hundred milliseconds, and signal two takes two hundred fifty.",
               mark=["house"], line=[0, 1], notes=[["low", "run 2: 250 ms", "danger"]]),
             B("Henry must wait for its end, so signals three and four are late. Make a guess: when does Henry give them?",
               mark=["henry"]),
             B("With the fixed rate, signal three starts when signal two ends, at three hundred fifty. Signal four follows at three hundred sixty.",
               set=SOUND, mark=["henry"], line=[3], move=[["lh", "req", 0], ["lh", "req", 500], ["ls", "msg", 1000], ["ls", "msg", 1500]],
               notes=[["left", "3 and 4: at 350 and 360", "plain"]]),
             B("Signal five is due at four hundred, and the timetable is correct again. The clock catches up.",
               set=SOUND, mark=["clock"], line=[3], move=[["lk", "req", 0], ["ls", "msg", 1100]], notes=[["right", "run 5: on time", "mint"]]),
             B("The fixed delay has no timetable. Signal three starts one hundred milliseconds after the end of signal two, and each later signal moves.",
               mark=["henry"], line=[4], notes=[["midl", "fixed delay: run 3 at 460", "plain"]]),
         ]},
        {"part": 1, "title": "The next due time comes from the old one",
         "chips": ["`RateVsDelayDemo` on a real clock", "Old due time + the period", "One task never runs two times at once"],
         "show": BASE, "set": SOUND,
         "code": {"title": "Output of RateVsDelayDemo", "lines": [
             "scheduleAtFixedRate, 100 ms",
             "run 2 started at  112 ms, took 250 ms",
             "run 3 started at  368 ms, took  10 ms",
             "run 4 started at  383 ms, took  10 ms",
             "run 5 started at  410 ms, took  10 ms",
             "",
             "fixed rate:  next = old due + period",
             "fixed delay: next = now + delay"]},
         "beats": [
             B("On a real clock, the demo gave the same picture. Signals three and four started only fifteen milliseconds apart.",
               mark=["ship"], line=[1, 2, 3], move=[["ls", "msg", 0], ["ls", "msg", 300]], notes=[["right", "runs 3 and 4: 15 ms apart", "plain"]]),
             B("Signal five started near its due time again. With the fixed delay, signal three came about one hundred milliseconds later.",
               mark=["clock"], line=[4], notes=[["left", "delay: run 3 at 487–497", "plain"]]),
             B("Why? The executor puts a repeating task back into its queue only when a run returns, with a new due time.",
               mark=["house"]),
             B("For the fixed rate, the new due time is the old due time plus the period. For the fixed delay, it is the time now plus the delay.",
               mark=["clock"], line=[6, 7], notes=[["low", "old due time + period", "sand"]]),
             B("A due time in the past means: run when a thread is free. The same rule keeps one task from two runs at the same time.",
               mark=["henry"], line=[6]),
             B("Choose the fixed rate when the time is the point, as for a horn or a heartbeat. Choose the fixed delay when the task calls a service that can become slow.",
               mark=["ship"], notes=[["midr", "rate: the time matters", "mint"], ["midr", "delay: a slow service", "mint"]]),
         ]},
        # ---- part 2: a run that throws
        {"part": 2, "title": "Signal three fails, and the horn stops for good",
         "chips": ["`SilentDeathDemo`", "3 runs in 1 second, `isDone=true`", "Nothing prints an error"],
         "show": BASE + ["book"],
         "set": {"house": {"horn": "stuck"}, "henry": {"clerk": False}},
         "links": {"lh": "hide"},
         "code": {"title": "Output of SilentDeathDemo", "lines": [
             "health check 1",
             "health check 2",
             "health check 3",
             "after 1 s: runs=3 isDone=true",
             "get() threw ExecutionException,",
             "  cause: IllegalStateException:",
             "  bank did not answer"]},
         "beats": [
             B("The next night, signal three fails with an exception. Henry puts the note in his pocket, and he goes to bed.",
               mark=["house"], line=[2], move=[["lh", "kill", 0, "back"]], notes=[["midl", "run 3 throws", "danger"]]),
             B("In one second, the ships hear three signals, and not ten. You open the log book, and it is empty.",
               mark=["book"], line=[3], set={"house": {"horn": "quiet"}}, notes=[["low", "runs=3 isDone=true", "danger"]]),
             B("The demo is a health check that asks if the program can reach the bank. Its third run throws, and the task never runs again.",
               mark=["house"], line=[0, 1, 2]),
             B("The API page gives the rule, in its own words: \"Subsequent executions are suppressed.\"",
               "The A P I page gives the rule, in its own words: subsequent executions are suppressed.",
               mark=["house"], notes=[["right", "no next run", "danger"]]),
             B("The cause is the queue. A run that throws leaves its exception in the `ScheduledFuture`, and the task does not go back.",
               "The cause is the queue. A run that throws leaves its exception in the scheduled future, and the task does not go back.",
               mark=["henry"], line=[4, 5, 6], notes=[["midl", "the pocket: a ScheduledFuture", "sand"]]),
             B("The scheduler wrote no log line, and it did not retry. It did not stop either: a second task on it ran seven times.",
               mark=["clock"], notes=[["left", "the scheduler runs on", "plain"]]),
             B("So nobody sees the failure. Only `get()` shows the exception, and almost nobody calls `get()` on a repeating task.",
               "So nobody sees the failure. Only get shows the exception, and almost nobody calls get on a repeating task.",
               mark=["book"], line=[4]),
         ]},
        {"part": 2, "title": "A catch in the task keeps the horn alive",
         "chips": ["`catch (RuntimeException e)`", "10 or 11 runs, `isDone=false`", "Catch `Throwable`, and hide an `Error`"],
         "show": BASE + ["book"],
         "set": {"book": {"rows": 1}, "house": {"horn": "sound"}},
         "code": {"title": "A repeating task with a catch", "lines": [
             "scheduler.scheduleWithFixedDelay(() -> {",
             "  try {",
             "    refreshRate();",
             "  } catch (RuntimeException e) {",
             "    log.warn(\"refresh failed\", e);",
             "  }",
             "}, 0, 5, TimeUnit.SECONDS);"]},
         "beats": [
             B("So you tell Henry: when a signal fails, write the failure in the book, and go on.",
               mark=["book"], move=[["lb", "req", 0], ["ls", "msg", 1500]], notes=[["midr", "write it, and go on", "mint"]]),
             B("In the code, that is a `try` and a `catch` inside the task. No exception gets to the scheduler.",
               "In the code, that is a try and a catch inside the task. No exception gets to the scheduler.",
               mark=["henry"], line=[1, 3, 4, 5]),
             B("With the catch, run three printed a line, and the checks went on. After one second, the demo showed ten or eleven runs.",
               mark=["ship"], move=[["ls", "msg", 0], ["ls", "msg", 700]], notes=[["low", "10 or 11 runs, isDone=false", "mint"]]),
             B("Catch `RuntimeException`, or `Exception` for code with checked exceptions. Do not catch `Throwable`.",
               "Catch runtime exception, or exception for code with checked exceptions. Do not catch throwable.",
               mark=["book"], line=[3]),
             B("An `Error`, such as `OutOfMemoryError`, says that the Java Virtual Machine has a problem. In a test, an error also ended the schedule.",
               "An error, such as out of memory error, says that the Java Virtual Machine has a problem. In a test, an error also ended the schedule.",
               mark=["house"], notes=[["left", "an Error: let it go", "plain"]]),
             B("Make a second check on the health page of the service: report `isDone()`. For a task that must run with no end, done means dead.",
               "Make a second check on the health page of the service: report is done. For a task that must run with no end, done means dead.",
               mark=["house"], notes=[["right", "isDone: dead", "sand"]]),
             B("It works. But one night later, the horn is silent again.",
               set={"house": {"horn": "quiet"}, "book": {"rows": 1}}, mark=["house"]),
         ]},
        # ---- part 3: one thread
        {"part": 3, "title": "Henry writes a report, and the ship hears nothing",
         "chips": ["`newScheduledThreadPool(1)`", "No signal for 518 ms, then five", "Two tasks on one thread"],
         "show": BASE, "set": {"henry": {"sign": "Report"}},
         "links": {"lh": "hide"},
         "code": {"title": "Output of SharedThreadDemo", "lines": [
             "report:     from 167 to 627 ms",
             "threads:    1",
             "heartbeats: [9, 118, 636, 636, 636,",
             "             636, 636, 718, 818, 916]",
             "longest time with no heartbeat: 518 ms"]},
         "beats": [
             B("This time, nothing is broken. Henry sits at his desk, and he writes a long report.",
               mark=["henry"], line=[0], notes=[["midl", "the report: 450 ms", "plain"]]),
             B("Henry is the only thread. While he writes, nobody starts a signal.",
               mark=["henry"], line=[1]),
             B("In the demo, a heartbeat runs each one hundred milliseconds, and one report takes four hundred fifty.",
               mark=["clock"], line=[0, 2]),
             B("No heartbeat ran during the report. Then five heartbeats ran at the same moment: the catch-up of the fixed rate.",
               set=SOUND, mark=["ship"], line=[2, 3],
               move=[["ls", "msg", 0], ["ls", "msg", 160], ["ls", "msg", 320], ["ls", "msg", 480], ["ls", "msg", 640]],
               notes=[["right", "five signals at 636 ms", "danger"]]),
             B("The ship got no signal for about half a second. In three runs, the longest gap was five hundred seven to five hundred eighteen milliseconds.",
               set=SOUND, mark=["ship"], line=[4], notes=[["low", "no heartbeat for 518 ms", "danger"]]),
         ]},
        {"part": 3, "title": "The horn gets a keeper of its own",
         "chips": ["A delay queue with no limit", "2 threads: a gap of 103 ms", "Two slow tasks hold two threads"],
         "show": BASE + ["molly"], "set": {"henry": {"sign": "Report"}, "house": {"horn": "sound"}},
         "links": {"lh": "hide"},
         "code": {"title": "Output of SharedThreadDemo 2", "lines": [
             "report:     from 169 to 624 ms",
             "threads:    2",
             "heartbeats: [8, 111, 214, 314, 413,",
             "             510, 613, 713, 813, 914]",
             "longest time with no heartbeat: 103 ms"]},
         "beats": [
             B("`newScheduledThreadPool` returns a thread pool with a delay queue. The queue gives out a task only when it is due.",
               "New scheduled thread pool returns a thread pool with a delay queue. The queue gives out a task only when it is due.",
               mark=["henry"], notes=[["midl", "a delay queue", "sand"]]),
             B("The queue has no limit, so the pool never starts a thread above its core size. A test with a maximum of ten kept one thread.",
               mark=["henry"], notes=[["left", "core 1, max 10: 1 thread", "plain"]]),
             B("So you hire Molly, a second thread. Henry writes, and Molly gives the signals.",
               mark=["molly"], line=[1], move=[["lm", "req", 0], ["ls", "msg", 1100]]),
             B("With two threads, the heartbeats came about one hundred milliseconds apart. The longest gap was one hundred three to one hundred eight milliseconds.",
               mark=["ship"], line=[2, 3, 4], move=[["ls", "msg", 0], ["ls", "msg", 1000], ["ls", "msg", 2000]],
               notes=[["low", "2 threads: 103 ms", "mint"]]),
             B("A second thread has two limits. Two slow tasks hold two threads, and a heartbeat longer than its period is late with each number of threads.",
               mark=["molly"], notes=[["right", "two reports: late again", "danger"]]),
             B("So Molly gets only the horn: a scheduler of its own, away from the work that can become slow.",
               mark=["molly"], notes=[["midr", "a scheduler for the horn", "mint"]]),
         ]},
        # ---- part 4: stop a schedule
        {"part": 4, "title": "Cancel the horn; a cancelled task can stay",
         "chips": ["`cancel(false)`", "The task stays in the queue", "Many cancelled tasks hold memory"],
         "show": BASE + ["food"],
         "code": {"title": "Output of StopScheduleDemo", "lines": [
             "cancel, removeOnCancel=false:",
             "  tasks in the queue = 1",
             "cancel, removeOnCancel=true:",
             "  tasks in the queue = 0"]},
         "beats": [
             B("One morning, the fog is gone, and the ships see the rocks. So you stop the horn.",
               mark=["house"]),
             B("In the code, you call `cancel(false)` on the `ScheduledFuture`. A signal that runs ends its work, and no later signal starts.",
               "In the code, you call cancel false on the scheduled future. A signal that runs ends its work, and no later signal starts.",
               mark=["house"], notes=[["midr", "cancel(false): one task", "plain"]]),
             B("In a test, the cancel came in the middle of run one. Run one ended, and run two never started.",
               mark=["clock"]),
             B("A task that you cancel stays in the queue until its due time. The demo cancels a reservation of fifteen minutes, and one task stays.",
               mark=["food"], line=[0, 1], notes=[["midl", "1 task stays", "plain"]]),
             B("With `setRemoveOnCancelPolicy(true)`, the cancel removes the task. That matters when you cancel one time limit for each request.",
               "With set remove on cancel policy true, the cancel removes the task. That matters when you cancel one time limit for each request.",
               mark=["food"], line=[2, 3], notes=[["low", "removeOnCancel: 0 tasks", "mint"]]),
         ]},
        {"part": 4, "title": "shutdown waits for the food boat; shutdownNow does not",
         "chips": ["`shutdown()` or `shutdownNow()`", "No repeat, but one last task", "`close()` can wait for minutes"],
         "show": ["house", "henry", "clock", "food"], "set": {"house": {"lamp": False}},
         "code": {"title": "Output of StopScheduleDemo", "lines": [
             "shutdown() at 150 ms",
             "  repeating task: 0 runs after",
             "  one-time task, due at 300 ms:",
             "    ran at 304 ms",
             "shutdownNow() at 150 ms:",
             "  it returned 2 tasks",
             "  one-time task: did not run",
             "  awaitTermination true at 157 ms"]},
         "beats": [
             B("Then you close the lighthouse for the summer. In the code, that is `shutdown()`.",
               "Then you close the lighthouse for the summer. In the code, that is shutdown.",
               mark=["henry"], line=[0]),
             B("After `shutdown()`, the horn gives no more signals. But Henry waits for the food boat, and it comes at its time.",
               "After shutdown, the horn gives no more signals. But Henry waits for the food boat, and it comes at its time.",
               mark=["food"], line=[1, 2, 3], move=[["lf", "req", 600]], notes=[["midr", "due 300 ms: ran at 304", "mint"]]),
             B("With `shutdownNow()`, no task runs. The call returns the tasks that waited, and Henry goes home at once.",
               "With shutdown now, no task runs. The call returns the tasks that waited, and Henry goes home at once.",
               set={"house": {"lamp": False}, "henry": {"clerk": False}}, mark=["henry"], line=[4, 5, 6, 7],
               notes=[["midl", "shutdownNow(): 2 tasks back", "plain"]]),
             B("So `close()` can take long. With a reservation of fifteen minutes in the queue, `close()` waits for those minutes.",
               "So close can take long. With a reservation of fifteen minutes in the queue, close waits for those minutes.",
               set={"house": {"lamp": False}, "henry": {"clerk": False}}, mark=["food"], notes=[["low", "close(): it can wait", "danger"]]),
         ]},
        {"part": 4, "title": "In the next fog, the horn follows the clock",
         "chips": ["A catch, and its own scheduler", "Each failure is in the book", "A repeating task with no catch"],
         "show": ["house", "molly2", "clock", "ship", "book"],
         "set": {"house": {"horn": "sound"}, "book": {"rows": 2}},
         "beats": [
             B("In the next fog, Molly gives the signals by the clock, on a scheduler of her own.",
               mark=["molly2"], move=[["lk", "req", 0], ["l2", "req", 900], ["ls", "msg", 1800]]),
             B("When a signal fails, the failure goes into the book, and the horn goes on.",
               mark=["book"], move=[["lb", "req", 0]], notes=[["midr", "a catch in each task", "mint"]]),
             B("Remember: a fixed rate counts from a timetable, and a fixed delay counts from the end of each run.",
               mark=["clock"], notes=[["left", "rate: from the timetable", "sand"], ["midl", "delay: from the end", "sand"]]),
             B("In your code, look for each `scheduleAtFixedRate` and `scheduleWithFixedDelay`. Does the body of each task have a `catch`?",
               "In your code, look for each schedule at fixed rate and schedule with fixed delay. Does the body of each task have a catch?",
               mark=["house"], notes=[["low", "a repeating task with no catch?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/exec-05.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
