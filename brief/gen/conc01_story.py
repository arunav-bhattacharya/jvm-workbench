#!/usr/bin/env python3
"""The story video of conc-01, "Threads from zero": writes content/story/conc-01.json (rules: brief/STORY.md).

The plan:
- The place: your cinema, on the last evening of the year. You want the total of all ticket sales before the party.
- The people: you (main), Nina and Omar, and two more helpers.
- The stake: a wrong total on the board, with no error.
- The steps of the idea: process and thread; stack and heap; run() and start(); join(); cores; work that waits;
  the cost of a thread; daemon threads and the end of the program (the seven parts of the lesson, in order).
- The first fix that fails: run() in place of start(), then a pause in place of join().
- The turn: start all, then join all; about one thread for each core for busy work.
- The cost or the limit: a thread costs time and memory; a plain thread cannot be stopped with join().
- The return: the same cinema with the correct total. In your code, look for values on the heap and for a start
  with no join.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HELPERS = ["c1", "c2", "c3", "c4"]
TO_CAB = ["h1", "h2", "h3", "h4"]
FROM_YOU = ["o1", "o2", "o3", "o4"]
TO_CORE = ["k1", "k2", "k3", "k4"]
TO_PHONE = ["p1", "p2", "p3", "p4"]


def wave(links, kind, start=0, gap=300, back=False):
    return [[l, kind, start + i * gap] + (["back"] if back else []) for i, l in enumerate(links)]


def person(name, shirt, face, skin, hair, **kw):
    o = {"role": "person", "shirt": shirt, "hold": "book", "face": face, "skin": skin, "hair": hair}
    o.update(kw)
    return o


BASE = ["cab", "tally", *HELPERS]
ALL = BASE + ["you"]

STORY = {
    "slug": "conc-01", "lesson": "conc-01", "section": 0,
    "title": "Four helpers, one cabinet: how threads share the work",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cinema office: a filing cabinet, a board for the total, four helpers and you.",
    "legend": [["a read", "back"], ["a write", "req"], ["your call", "msg"]],
    "view": {"wide": [-380, -180, 760, 384], "phone": [-170, -182, 340, 424]},
    "slots": {
        "left": {"wide": [-292, -150]}, "right": {"wide": [292, -150]},
        "low": {"wide": [-212, 122]}, "low2": {"wide": [212, 122]},
    },
    "things": {
        "cab": {"kind": "Cabinet", "at": [-8, 8], "name": "Cabinet", "tag": "over"},
        "tally": {"kind": "Tally", "at": [-2, 14], "name": "Total board", "tag": "over", "opts": {"marks": 0}},
        "lamp": {"kind": "FloorLamp", "at": [-14, 2], "name": "Light"},
        "c1": {"kind": "Person", "at": [-8, -8], "name": "Nina", "opts": person("Nina", "blue", "right", "light", "#5a3a24", bun=True)},
        "c2": {"kind": "Person", "at": [-3, -3], "opts": person("", "blue", "right", "deep", "#1f1a17", glasses=True)},
        "c3": {"kind": "Person", "at": [3, 3], "opts": person("", "blue", "left", "mid", "#3b2a20")},
        "c4": {"kind": "Person", "at": [8, 8], "name": "Omar", "opts": person("Omar", "blue", "left", "mid", "#2a211b")},
        "you": {"kind": "Person", "at": [8, -8], "name": "You", "opts": {"role": "person", "shirt": "orange", "hold": "none", "face": "right", "skin": "mid", "hair": "#2a211b"}},
        "core": {"kind": "Adder", "at": [0, 0], "name": "Adding machine"},
        "phone": {"kind": "Telephone", "at": [0, 0], "name": "Phone to the bank"},
        "wait": {"kind": "Hourglass", "at": [0, 0], "name": "A pause"},
        "crowd": {"kind": "Crowd", "at": [6, -6], "name": "More helpers", "opts": {"people": 8}},
    },
    "links": {
        "h1": ["c1", "cab", {"heads": "both"}], "h2": ["c2", "cab", {"heads": "both", "prefer": "U"}],
        "h3": ["c3", "cab", {"heads": "both", "prefer": "V"}], "h4": ["c4", "cab", {"heads": "both"}],
        "o1": ["you", "c1", {"heads": "none", "variant": "dashed"}], "o2": ["you", "c2", {"heads": "none", "variant": "dashed", "prefer": "U"}],
        "o3": ["you", "c3", {"heads": "none", "variant": "dashed", "prefer": "V"}], "o4": ["you", "c4", {"heads": "none", "variant": "dashed"}],
        "k1": ["c1", "core", {}], "k2": ["c2", "core", {}], "k3": ["c3", "core", {}], "k4": ["c4", "core", {}],
        "p1": ["c1", "phone", {}], "p2": ["c2", "phone", {}], "p3": ["c3", "phone", {}], "p4": ["c4", "phone", {}],
    },
    "steps": [
        # ---- the place and the stake
        {"part": 0, "title": "Your cinema needs one number tonight",
         "chips": ["Your first program with threads", "One total from many receipts", "A wrong total, with no error"],
         "show": ["cab", "tally", "you"],
         "beats": [
             {"say": "It is the last evening of the year in your cinema. Before the party, you must find one number: the total of all ticket sales.",
              "mark": ["you"], "notes": [["low", "the last evening of the year", "plain"]]},
             {"say": "The receipts of the year are in this cabinet. There are one million receipts.",
              "mark": ["cab"], "set": {"cab": {"open": 1}}, "notes": [["left", "1,000,000 receipts", "plain"]]},
             {"say": "You write the total on this board. Alone, you need all night.",
              "mark": ["tally"], "notes": [["right", "the total goes here", "plain"]]},
             {"say": "So four helpers stay with you tonight: Nina, Omar and two more.",
              "add": HELPERS, "mark": ["c1", "c4"], "notes": [["low2", "four helpers", "plain"]]},
             {"say": "Can four helpers find the total faster than you alone? And what can go wrong?",
              "mark": HELPERS},
         ]},
        {"part": 0, "title": "A helper is a thread, and you are main",
         "chips": ["`HelloThreads`", "Six threads before your code", "Five threads are not yours"],
         "show": ALL,
         "beats": [
             {"say": "Now the words of the computer. A program that runs is a process, and your cinema is the process.",
              "mark": ["cab"], "notes": [["left", "the cinema is a process", "sand"]]},
             {"say": "A thread is one path of work in a process. It does one statement after the other.",
              "mark": ["c1"], "notes": [["low", "a thread: one path of work", "plain"]]},
             {"say": "Each helper is a thread. Nina is one thread, and Omar is a different thread.",
              "mark": ["c1", "c4"], "notes": [["low", "a helper is a thread", "sand"]]},
             {"say": "You are a thread too. Your name is `main`, because you run the `main` method.",
              "mark": ["you"], "notes": [["low2", "you are main", "sand"]]},
             {"say": "Before your code starts a thread, the Java Virtual Machine already has six threads. Five of them do background work, such as cleanup.",
              "mark": ["you"], "notes": [["low2", "six threads at the start", "plain"], ["low2", "five do background work", "plain"]]},
         ]},
        {"part": 0, "title": "Each notepad is private, and the cabinet is shared",
         "chips": ["Local variables and `new` objects", "Own stack, shared heap", "Two threads change one object"],
         "show": ALL,
         "beats": [
             {"say": "Each helper has a notepad for the numbers of that helper. In the code, the notepad is the stack.",
              "mark": HELPERS, "notes": [["low", "the notepad is the stack", "sand"]]},
             {"say": "Only Nina writes on the notepad of Nina. Her local variables and her method calls are on it.",
              "mark": ["c1"], "dim": ["c2", "c3", "c4"], "notes": [["low", "a stack: one thread only", "plain"]]},
             {"say": "The cabinet is for all helpers. In the code, the cabinet is the heap.",
              "mark": ["cab"], "set": {"cab": {"open": 2}}, "move": wave(TO_CAB, "back", 0, 400, back=True),
              "notes": [["left", "the cabinet is the heap", "sand"]]},
             {"say": "Each object that you make with `new` goes into the heap.",
              "mark": ["cab"], "notes": [["left", "objects from new: on the heap", "plain"]]},
             {"say": "The shared cabinet helps. Omar can read a paper of Nina, and he needs no copy.",
              "mark": ["c1", "c4"], "move": [["h1", "req", 0], ["h4", "back", 1300, "back"]],
              "notes": [["right", "one paper, no copy", "mint"]]},
             {"say": "The shared cabinet is also a danger. Two helpers can change one paper at the same moment.",
              "mark": ["c1", "c4"], "move": [["h1", "req", 0], ["h4", "req", 0]],
              "notes": [["right", "two helpers, one paper", "danger"]]},
             {"say": "So, for each value in your code, ask one question first: is it on the heap?",
              "mark": ["cab"]},
         ]},
        # ---- run() and start()
        {"part": 1, "title": "You call run(), and you do all the work",
         "chips": ["`t.run()` four times", "`main` adds each slice", "A correct total hides the bug"],
         "show": ALL,
         "beats": [
             {"say": "Now the plan. You cut the receipts into four slices, one slice for each helper.",
              "mark": ["cab"], "notes": [["left", "four slices", "plain"]]},
             {"say": "In Java, a helper is a `Thread` object. You give it the work and a name.",
              "mark": ["c1"], "notes": [["low", "new Thread(work, name)", "plain"]]},
             {"say": "Then you call `run()` on each helper. You expect four helpers at work.",
              "mark": ["you"], "notes": [["low2", "t.run() four times", "plain"]]},
             {"say": "The board shows the correct total, and the party can start.",
              "mark": ["tally"], "set": {"tally": {"total": "50.5M", "marks": 4}}, "notes": [["right", "50,500,000: correct", "mint"]]},
             {"say": "But look at the output. Each of the four slices says: summed on main.",
              "mark": ["you"], "dim": HELPERS, "notes": [["low", "slice 0 to 3: summed on main", "danger"]]},
             {"say": "You added all four slices yourself, and the helpers only watched you.",
              "mark": ["you"], "dim": HELPERS},
         ]},
        {"part": 1, "title": "start() gives the work to a new thread",
         "chips": ["`t.start()`", "A new thread calls `run()`", "A second `start()` fails"],
         "show": ALL,
         "beats": [
             {"say": "`run()` is a plain method call. The work stays with the caller, and the caller is you.",
              "mark": ["you"], "notes": [["low", "run(): a plain call", "plain"]]},
             {"say": "`start()` is different. The Java Virtual Machine asks the operating system for a new thread, and the new thread calls `run()`.",
              "mark": ["c1", "c4"], "move": wave(FROM_YOU, "msg", 200, 300), "notes": [["low2", "start(): a new thread", "mint"]]},
             {"say": "Now the output shows four names: sales worker zero to sales worker three.",
              "mark": HELPERS, "notes": [["low2", "sales-worker-0 to 3", "mint"]]},
             {"say": "The order of the names changes in each run, because the four threads work at the same time.",
              "mark": HELPERS, "move": wave(TO_CAB, "back", 0, 250, back=True)},
             {"say": "A thread runs one time only. A second `start()` on the same thread gives an error.",
              "mark": ["c4"], "notes": [["low", "IllegalThreadStateException", "danger"]]},
             {"say": "Give each thread a clear name. In a list of threads, the name tells you whose work it is.",
              "mark": ["c1"], "notes": [["low", "no name: Thread-0", "plain"]]},
         ]},
        # ---- join()
        {"part": 2, "title": "You read the board before the helpers are done",
         "chips": ["`start()`, then read at once", "`start()` returns at once", "A total of 0, with no error"],
         "show": ALL,
         "beats": [
             {"say": "You call `start()` four times. Then you read the board at once.",
              "mark": ["you"], "move": wave(FROM_YOU, "msg", 0, 200)},
             {"say": "The board shows zero. The helpers still add, and nothing tells you about the problem.",
              "mark": ["tally"], "set": {"tally": {"total": "0", "marks": 0}}, "move": wave(TO_CAB, "back", 300, 300, back=True),
              "notes": [["right", "total 0, no error", "danger"]]},
             {"say": "You try fifteen times. Fourteen times, the board shows zero.",
              "mark": ["tally"], "notes": [["right", "0 in 14 runs of 15", "danger"]]},
             {"say": "One time, the board shows the total of one slice only.",
              "mark": ["tally"], "set": {"tally": {"total": "12.6M", "marks": 1}}, "notes": [["right", "one run: 12,625,000", "danger"]]},
             {"say": "`start()` returns at once, so you read the board before the helpers wrote their numbers.",
              "mark": ["you"], "notes": [["low", "start() returns at once", "plain"]]},
         ]},
        {"part": 2, "title": "A pause is a guess, and join() is a promise",
         "chips": ["`Thread.sleep(100)` or `join()`", "`join()` waits for one thread", "A pause that is too short"],
         "show": ALL + ["wait"],
         "set": {"tally": {"total": "0", "marks": 0}},
         "beats": [
             {"say": "Can a short pause help? You wait one hundred milliseconds, and then you read the board.",
              "mark": ["wait"], "notes": [["low", "Thread.sleep(100)", "plain"]]},
             {"say": "A pause does not know when Nina is done. On a slow computer, she needs more time.",
              "mark": ["c1"], "notes": [["low", "a pause is a guess", "danger"]]},
             {"say": "`join()` is the correct tool. You wait until Nina is done, and not longer.",
              "remove": ["wait"], "mark": ["c1"], "move": [["o1", "msg", 0], ["o1", "msg", 1500, "back"]],
              "notes": [["low2", "join(): wait for the end", "mint"]]},
             {"say": "When `join()` returns, you also see each number that Nina wrote. The Java rules give this promise.",
              "mark": ["you"], "notes": [["low2", "after join(): all writes seen", "mint"]]},
             {"say": "First, start all four helpers. Then, join all four helpers.",
              "mark": HELPERS, "move": wave(FROM_YOU, "msg", 0, 200) + wave(FROM_YOU, "msg", 1800, 200, back=True),
              "notes": [["low", "loop 1: start all", "plain"], ["low", "loop 2: join all", "plain"]]},
             {"say": "Do not join in the first loop. Then Nina is done before Omar starts, and only one helper works at a time.",
              "mark": ["c1", "c4"], "notes": [["low", "join in loop 1: one at a time", "danger"]]},
             {"say": "With the two loops, fifteen runs of fifteen show the correct total.",
              "mark": ["tally"], "set": {"tally": {"total": "50.5M", "marks": 4}}, "notes": [["right", "50,500,000 in 15 of 15", "mint"]]},
         ]},
        # ---- cores
        {"part": 3, "title": "Each helper needs an adding machine",
         "chips": ["Busy work in `ParallelSum`", "One core runs one thread", "More threads than cores"],
         "show": BASE + ["core"],
         "beats": [
             {"say": "Next year, the job is bigger: four hundred million small additions.",
              "mark": ["cab"], "notes": [["left", "400,000,000 additions", "plain"]]},
             {"say": "To add, a helper needs an adding machine. In the computer, the adding machine is a core.",
              "mark": ["core"], "notes": [["low", "the machine is a core", "sand"]]},
             {"say": "A core runs one thread at a time. The test Mac has twelve cores.",
              "mark": ["core"], "notes": [["low", "12 cores on the test Mac", "plain"]]},
             {"say": "One helper alone needs three hundred twenty-four milliseconds.",
              "mark": ["c1"], "dim": ["c2", "c3", "c4"], "move": [["k1", "req", 0], ["k1", "req", 1400]],
              "notes": [["low2", "1 thread: 324 ms", "plain"]]},
             {"say": "Two helpers need half of that time. Eight helpers need forty-six milliseconds.",
              "mark": HELPERS, "move": wave(TO_CORE, "req", 0, 150), "notes": [["low2", "2 threads: 164 ms", "plain"], ["low2", "8 threads: 46 ms", "mint"]]},
             {"say": "Now make a guess: how long do thirty-two helpers need?",
              "mark": ["core"]},
         ]},
        {"part": 3, "title": "More helpers than machines add no speed",
         "chips": ["32 threads on 12 cores", "The threads take turns", "Time lost in context switches"],
         "show": BASE + ["core", "crowd"],
         "set": {"crowd": {"name": "32 helpers"}},
         "beats": [
             {"say": "Thirty-two helpers need forty-two milliseconds. That is almost no gain.",
              "mark": ["crowd"], "notes": [["low2", "8 threads: 46 ms", "plain"], ["low2", "32 threads: 42 ms", "danger"]]},
             {"say": "There are only twelve machines, so the helpers take turns.",
              "mark": ["core"], "dim": ["c2", "c3"], "move": [["k1", "req", 0], ["k4", "req", 700], ["k1", "req", 1400], ["k4", "req", 2100]]},
             {"say": "The scheduler is the part of the operating system that decides who uses a machine next.",
              "mark": ["core"], "notes": [["low", "the scheduler decides", "plain"]]},
             {"say": "Each change of helper at a machine is a context switch. A context switch costs time and adds no work.",
              "mark": ["core"], "notes": [["low", "each change: a context switch", "sand"]]},
             {"say": "On the test Mac, the gain stopped at eight helpers, not at twelve. Four of its twelve cores are slow cores.",
              "mark": ["core"], "notes": [["low2", "8 fast cores, 4 slow cores", "plain"]]},
             {"say": "So, for busy work, use about one thread for each core.",
              "mark": ["core"], "notes": [["low", "busy work: one thread for each core", "mint"]]},
         ]},
        # ---- work that waits
        {"part": 4, "title": "A helper who waits uses no machine",
         "chips": ["`Thread.sleep(120)` as a slow call", "The waits overlap", "Many threads that wait"],
         "show": BASE + ["phone"],
         "beats": [
             {"say": "Some receipts are not in the cabinet. A helper must phone the bank, and the bank replies after one hundred twenty milliseconds.",
              "mark": ["phone"], "set": {"phone": {"state": "up"}}, "move": [["p1", "msg", 0]], "notes": [["low", "the bank replies in 120 ms", "plain"]]},
             {"say": "Nina alone makes one hundred calls, one after the other. She waits for twelve seconds.",
              "mark": ["c1"], "dim": ["c2", "c3", "c4"], "notes": [["low2", "1 thread, 100 calls: 12 s", "danger"]]},
             {"say": "With one hundred helpers, all the calls wait at the same time. The job ends after about one wait.",
              "add": ["crowd"], "remove": ["phone"], "set": {"crowd": {"name": "100 helpers"}}, "mark": ["crowd"],
              "notes": [["low2", "100 threads: 129 to 134 ms", "mint"]]},
             {"say": "Even one thousand helpers need only about one hundred sixty milliseconds.",
              "mark": ["crowd"], "set": {"crowd": {"name": "1,000 helpers"}}, "notes": [["low2", "1,000 threads: 161 ms", "mint"]]},
             {"say": "Why? A helper who waits at the phone does not use an adding machine.",
              "mark": ["crowd"], "notes": [["low", "a thread that waits: no core", "sand"]]},
         ]},
        {"part": 4, "title": "Concurrency and parallelism are two different things",
         "chips": ["Busy work or work that waits", "Two rules for the count", "Too many threads"],
         "show": BASE + ["core"],
         "beats": [
             {"say": "Tasks that are in progress in the same period are concurrent. They can take turns on one core.",
              "remove": ["core"], "add": ["phone"], "mark": ["phone"], "set": {"phone": {"state": "up"}},
              "notes": [["low", "concurrency: in the same period", "sand"]]},
             {"say": "Tasks that run at the same instant, on different cores, are parallel.",
              "remove": ["phone"], "add": ["core"], "mark": ["core"], "move": wave(TO_CORE, "req", 0, 100),
              "notes": [["low2", "parallelism: at the same instant", "sand"]]},
             {"say": "The helpers at the phone are concurrent. The helpers at the adding machines are parallel.",
              "mark": HELPERS},
             {"say": "So the rule has two parts. Busy work gets about one thread for each core.",
              "mark": ["core"], "notes": [["low", "busy work: about 1 thread for each core", "mint"]]},
             {"say": "Work that waits can use many more threads than cores. But is a thread free?",
              "mark": HELPERS, "notes": [["low2", "work that waits: many threads", "mint"]]},
         ]},
        # ---- the cost of a thread
        {"part": 5, "title": "A new helper for each receipt is slow",
         "chips": ["`new Thread` for each sale", "A request to the system", "A thread for a tiny task"],
         "show": ALL,
         "beats": [
             {"say": "You try one new helper for each receipt. A helper comes, adds one receipt, and leaves.",
              "mark": ["you"], "move": wave(FROM_YOU + FROM_YOU, "msg", 0, 300)},
             {"say": "For ten thousand receipts, one loop on `main` needs about one tenth of a millisecond.",
              "mark": ["you"], "notes": [["low2", "one loop: 0.1 ms", "mint"]]},
             {"say": "Ten thousand new helpers need about four hundred milliseconds for the same total.",
              "mark": HELPERS, "notes": [["low2", "one loop: 0.1 ms", "mint"], ["low2", "10,000 threads: 401 ms", "danger"]]},
             {"say": "Each start and each join is a request to the operating system. One pair costs about forty microseconds.",
              "mark": ["c1"], "notes": [["low", "start + join: about 40 µs", "plain"]]},
             {"say": "For one million receipts, that is forty seconds of starts and joins.",
              "mark": ["cab"], "notes": [["low", "1,000,000 threads: 40 s", "danger"]]},
             {"say": "Forty microseconds is small next to a call of one hundred twenty milliseconds. So the cost matters only for small tasks.",
              "mark": ["c1"], "notes": [["low", "small tasks: the cost matters", "plain"]]},
         ]},
        {"part": 5, "title": "Each helper also needs space for a notepad",
         "chips": ["`ThreadStackSize`", "2,048 KB reserved for each stack", "Many threads, much memory"],
         "show": ALL,
         "beats": [
             {"say": "Each thread also gets space for its stack. On the test Mac, the Java Virtual Machine reserves two megabytes for each stack.",
              "mark": HELPERS, "notes": [["low", "one stack: 2,048 KB reserved", "plain"]]},
             {"say": "The operating system gives real memory only when a stack grows.",
              "mark": ["c1"], "notes": [["low", "real memory: when it grows", "plain"]]},
             {"say": "One thousand helpers who wait reserved two point one gigabytes. They used less than one hundred megabytes of real memory.",
              "mark": HELPERS, "notes": [["low2", "reserved: 2.1 GB", "plain"], ["low2", "used: 90 to 98 MB", "mint"]]},
             {"say": "So give many receipts to a small number of helpers. A thread pool is the tool that does this.",
              "mark": HELPERS, "move": wave(TO_CAB, "back", 0, 250, back=True) + wave(TO_CAB, "back", 1500, 250, back=True),
              "notes": [["low", "few threads, many tasks", "mint"]]},
         ]},
        # ---- the end of the program
        {"part": 6, "title": "The cinema stays open until the last helper leaves",
         "chips": ["`setDaemon(true)`", "The JVM waits for a worker", "A daemon loses its work"],
         "show": ALL + ["lamp"],
         "beats": [
             {"say": "The total is on the board, and you go to the party. In the code, `main` returns.",
              "remove": ["you"], "mark": ["tally"], "notes": [["low", "main returned", "plain"]]},
             {"say": "The light does not go out, because Nina still prints a report of five pages.",
              "mark": ["c1"], "dim": ["c2", "c3", "c4"], "move": [["h1", "back", 0, "back"], ["h1", "back", 1200, "back"], ["h1", "back", 2400, "back"]],
              "notes": [["low2", "one worker, five pages", "plain"]]},
             {"say": "The Java Virtual Machine waits for her. The program runs for about one and a half seconds, most of that time without you.",
              "mark": ["lamp"], "notes": [["low2", "the program ran 1.55 s", "mint"]]},
             {"say": "The program ends when the last thread that is not a daemon ends.",
              "mark": ["lamp"], "notes": [["left", "the end: the last normal thread", "sand"]]},
             {"say": "A daemon is a background thread. The Java Virtual Machine does not wait for a daemon.",
              "mark": ["c1"], "notes": [["low", "a daemon: nobody waits", "plain"]]},
             {"say": "Make Nina a daemon before you start her. Now the light goes out at once, and no page comes.",
              "mark": ["lamp"], "set": {"lamp": {"on": False}}, "dim": ["c1"], "notes": [["low2", "a daemon: no page printed", "danger"]]},
         ]},
        {"part": 6, "title": "Start them, join them, then read the total",
         "chips": ["`start()`, `join()`, then read", "A plain thread fails alone", "No stop with `join()`"],
         "show": ALL + ["lamp"],
         "set": {"tally": {"total": "50.5M", "marks": 4}},
         "beats": [
             {"say": "A plain thread has two limits. If a helper fails, that helper stops alone, and `main` gets no error.",
              "mark": ["c4"], "dim": ["c1", "c2", "c3"], "notes": [["low", "a failed worker: no error in main", "danger"]]},
             {"say": "And `join()` waits for a helper, but it cannot stop a helper.",
              "mark": ["you"], "notes": [["low", "join() cannot stop a thread", "plain"]]},
             {"say": "Back in your cinema: four helpers, one cabinet, and the correct total on the board.",
              "mark": ["tally"], "move": wave(TO_CAB, "back", 0, 250, back=True), "notes": [["right", "50,500,000", "mint"]]},
             {"say": "Start all helpers, join all helpers, and then read the board. For busy work, use about one helper for each machine.",
              "mark": HELPERS, "move": wave(FROM_YOU, "msg", 0, 200) + wave(FROM_YOU, "msg", 1600, 200, back=True),
              "notes": [["low2", "start all, join all, read", "mint"]]},
             {"say": "In your code, look for each value on the heap, and for each `start()` with no `join()`.",
              "mark": ["you"], "notes": [["low", "values on the heap?", "sand"], ["low", "a start() with no join()?", "sand"]]},
         ]},
    ],
}

out = ROOT / "content/story/conc-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
