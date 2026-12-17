#!/usr/bin/env python3
"""The story video of exec-03, "Sizing a pool": writes content/story/exec-03.json (rules: brief/STORY.md).

The plan:
- The place: your bakery, on a Sunday morning. The line of customers goes out to the street.
- The people: you, and Lily and Theo, two bakers at the oven. Two more bakers stand at the front boards, and more come
  when you hire them.
- The stake: you must know how many bakers to hire. Too few, and the line grows; too many, and they only wait.
- The steps of the idea: work that computes needs one thread for each core; work that waits can share a core, and a
  formula gives the size; Little's law counts the requests inside; a pool of work that waits ends its threads divided
  by the time on a thread, with a measured time; the smallest limit of the path wins; a bulkhead gives one slow
  service its own limit (the six parts of the lesson, in order).
- The first fix that fails: more bakers. A fifth baker waits for a board, and twice the bakers wait in front of a full
  oven.
- The turn: count before you hire (Little's law with a measured time), find the smallest limit, and give the slow
  cakes a limit of their own.
- The real thing: CpuBoundDemo, the formula of Java Concurrency in Practice and IoBoundDemo, L = lambda x W,
  LittlesLawDemo with and without 10 connections, the Semaphore of BulkheadDemo, and their outputs.
- The cost or the limit: the formula counts only cores and needs measured times; more threads only make W longer; the
  bulkhead refuses 28 of 40 payments.
- The return: the next Sunday, the line moves. In your code, look for a pool where most threads wait in the same call.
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


BD = {"station": "board"}
COOK1 = {**BD, "skin": "light", "hair": "#5a3a24", "face": "right"}
COOK2 = {**BD, "skin": "deep", "hair": "#1f1a17", "face": "left", "glasses": True}
COOK3 = {**BD, "skin": "mid", "hair": "#2a211b", "face": "right"}
COOK4 = {**BD, "skin": "light", "hair": "#a5632f", "face": "left"}
N = {"station": "none"}
CROWD = ["n1", "n2", "n3", "n4", "n5"]
CHOP = {"state": "work"}
WAIT = {"state": "idle", "order": ""}
FOUR = ["c1", "c2", "c3", "c4"]
ALLCHOP = {"c1": CHOP, "c2": CHOP, "c3": CHOP, "c4": CHOP}

STORY = {
    "slug": "exec-03", "lesson": "exec-03", "section": 0,
    "title": "Count before you hire: how many threads a pool needs",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["What limits the work?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric bakery. A large oven with a window stands at the back. Four bakers with white hats stand at four "
           "boards in front of it. Lily and Theo, the two outer bakers, have a link to the oven.",
    "legend": [["an order", "req"], ["a tray for the oven", "slow"], ["a tray that is done", "back"]],
    "view": {"wide": [-350, -232, 700, 382], "phone": [-170, -262, 340, 478]},
    "slots": {
        "top": {"wide": [0, -212]},
        "left": {"wide": [-236, -112]},
        "right": {"wide": [236, -112]},
    },
    "things": {
        "oven": {"kind": "Oven", "at": [-7, 7], "name": "Oven", "tag": "over"},
        "rail": {"kind": "Rail", "at": [0, 0], "name": "Order rail"},
        "c1": {"kind": "Cook", "at": [0, -9], "opts": COOK1},
        "c2": {"kind": "Cook", "at": [9, 0], "opts": COOK2},
        "c3": {"kind": "Cook", "at": [-7, -9], "name": "Lily", "opts": COOK3},
        "c4": {"kind": "Cook", "at": [9, 7], "name": "Theo", "opts": COOK4},
        "c5": {"kind": "Cook", "at": [0, 0], "opts": {**N, "skin": "mid", "hair": "#8a8f99", "face": "right"}},
        "n1": {"kind": "Cook", "at": [3, -3], "opts": {**N, "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "n2": {"kind": "Cook", "at": [1, -5], "opts": {**N, "skin": "light", "hair": "#5a3a24", "face": "right"}},
        "n3": {"kind": "Cook", "at": [5, -1], "opts": {**N, "skin": "mid", "hair": "#3b2a20", "face": "left"}},
        "n4": {"kind": "Cook", "at": [5, -7], "opts": {**N, "skin": "mid", "hair": "#a5632f", "face": "right"}},
        "n5": {"kind": "Cook", "at": [7, -5], "opts": {**N, "skin": "light", "hair": "#1f1a17", "face": "left"}},
        "line": {"kind": "Crowd", "at": [-1, 1], "name": "Customers", "opts": {"people": 8, "face": "left"}},
        "line2": {"kind": "Crowd", "at": [9, 14], "name": "Customers", "opts": {"people": 8, "face": "left"}},
    },
    "links": {
        "o3": ["c3", "oven", {"heads": "end"}],
        "o4": ["c4", "oven", {"heads": "end"}],
        "r1": ["rail", "c1", {"heads": "end"}],
        "r2": ["rail", "c2", {"heads": "end"}],
    },
    "steps": [
        # ---- part 0: work that computes
        {"part": 0, "title": "Your bakery must choose how many bakers to hire",
         "chips": ["The size of a pool", "Four bakers at four boards", "Too few, or too many"],
         "show": FOUR + ["line"], "set": ALLCHOP,
         "beats": [
             B("It is Sunday morning in your bakery, and the line of customers goes out to the street.",
               mark=["line"], notes=[["top", "a long line", "plain"]]),
             B("Four bakers cut dough at four boards. Lily and Theo are two of them.",
               mark=["c3", "c4"]),
             B("How many bakers do you hire? With too few, the line grows, and with too many, the bakers only wait.",
               mark=FOUR, notes=[["top", "how many bakers?", "plain"]]),
             B("In the code, a baker is a thread, and a board is a core of the processor.",
               mark=["c1", "c2"], notes=[["left", "a baker is a thread", "sand"], ["right", "a board is a core", "sand"]]),
             B("The bakers are the threads of a pool. So the question is the size of the pool.",
               mark=FOUR, notes=[["top", "the size of a pool", "sand"]]),
         ]},
        {"part": 0, "title": "A fifth baker at four boards only waits",
         "chips": ["`CpuBoundDemo`: 96 checksums", "Half the time, then no gain", "More threads, and no gain"],
         "show": FOUR, "set": ALLCHOP,
         "code": {"title": "Output of CpuBoundDemo", "lines": [
             "availableProcessors() = 12",
             "  1 threads:   631 ms   (checksum 1070)",
             "  2 threads:   316 ms   (checksum 1070)",
             "  4 threads:   159 ms   (checksum 1070)",
             " 12 threads:    78 ms   (checksum 1070)",
             " 24 threads:    68 ms   (checksum 1070)",
             " 48 threads:    77 ms   (checksum 1070)"]},
         "beats": [
             B("First, the bakers only cut. This work is CPU-bound: it keeps a core busy, and it waits for nothing.",
               "First, the bakers only cut. This work is C P U bound: it keeps a core busy, and it waits for nothing.",
               mark=FOUR, notes=[["top", "CPU-bound work", "sand"]]),
             B("The demo has ninety-six such tasks. Each task computes a checksum of sixteen megabytes of data.",
               mark=FOUR, line=[0], notes=[["left", "96 tasks, SHA-256", "plain"]]),
             B("A checksum is a short number that changes when one byte of the data changes. The same checksum in each row shows the same work.",
               mark=FOUR, line=[1, 2, 3, 4, 5, 6]),
             B("One thread took six hundred thirty-one milliseconds. Two threads took half of that time, and four took a quarter.",
               mark=["c1"], line=[1, 2, 3], notes=[["right", "1 thread: 631 ms", "plain"]]),
             B("The test Mac has twelve cores. Make a guess: are forty-eight threads faster than twelve?",
               mark=FOUR, line=[0]),
             B("You hire a fifth baker, and he waits for a board. In three runs, forty-eight threads were not faster than twelve.",
               add=["c5"], mark=["c5"], line=[4, 6], notes=[["left", "12 threads: 70–79 ms", "mint"], ["right", "48 threads: 77–89 ms", "danger"]]),
         ]},
        {"part": 0, "title": "Ask the JVM for the number of cores",
         "chips": ["`availableProcessors()`", "The OS changes between threads", "A number from a data sheet"],
         "show": FOUR + ["c5"], "set": ALLCHOP,
         "code": {"title": "Cores on the test Mac", "lines": [
             "Runtime.getRuntime()",
             "    .availableProcessors()   // 12",
             "",
             "java -XX:ActiveProcessorCount=2 ...",
             "availableProcessors() = 2"]},
         "beats": [
             B("Why no gain? With twelve cores and forty-eight threads, a thread gets a core only when a second thread gives it up.",
               mark=["c5"], notes=[["top", "threads take turns", "danger"]]),
             B("The operating system changes between the threads. Each change costs time and does no work.",
               mark=["c5"]),
             B("And twelve threads were only eight times faster than one. The test Mac has eight fast cores and four slow cores that save power.",
               mark=FOUR, notes=[["left", "8 fast cores", "plain"], ["right", "4 slow cores", "plain"]]),
             B("So ask the Java Virtual Machine for the number: `availableProcessors()`. Do not take it from the data sheet of the hardware.",
               "So ask the Java Virtual Machine for the number: available processors. Do not take it from the data sheet of the hardware.",
               remove=["c5"], mark=FOUR, line=[0, 1]),
             B("In a Linux container, the Java Virtual Machine reads the limit of the container. A command option can also set the number by hand.",
               mark=FOUR, line=[3, 4], notes=[["top", "ActiveProcessorCount=2", "plain"]]),
             B("One thread more than the cores is fine. But fifty threads for checksums only take turns.",
               mark=FOUR, notes=[["top", "CPU-bound: one thread per core", "mint"]]),
         ]},
        # ---- part 1: work that waits
        {"part": 1, "title": "While the bread bakes, ten bakers share one board",
         "chips": ["The wait of each task", "1 + 180 / 20 = 10 for each core", "Cores with nothing to do"],
         "show": ["oven", "c3", "c4"],
         "code": {"title": "From Java Concurrency in Practice", "lines": [
             "threads = cores",
             "        x target CPU use",
             "        x (1 + wait time / compute time)",
             "",
             "page:   compute 20 ms, wait 180 ms",
             "        1 + 180 / 20 = 10 for each core"]},
         "beats": [
             B("Now the bread. Each loaf needs a short time on the board, and then a long time in the oven.",
               set={"oven": {"dishes": 2}}, mark=["oven"], move=[["o3", "slow", 600], ["o4", "slow", 1200]]),
             B("In the code, the oven is a slow web service. A product page computes for twenty milliseconds, and then it waits one hundred eighty.",
               mark=["oven"], line=[4], notes=[["top", "I/O-bound: work that waits", "sand"]]),
             B("This work is I/O-bound: it waits for the network or a disk for most of its time.",
               "This work is I O bound: it waits for the network or a disk for most of its time.",
               mark=["oven"]),
             B("While Lily waits at the oven, her board is empty. A thread that waits uses no core.",
               mark=["c3"], notes=[["left", "a wait uses no core", "plain"]]),
             B("One page needs a core for twenty milliseconds of each two hundred. So ten threads keep one core busy all the time.",
               add=CROWD, set={"c3": CHOP, "c4": CHOP, "oven": {"dishes": 9}}, mark=["c3", "c4"],
               move=[["o3", "slow", 0], ["o4", "slow", 800], ["o3", "back", 2200, "back"]], line=[5]),
             B("The formula: threads equal cores, times the target use, times one plus the wait time divided by the compute time.",
               mark=["oven"], line=[0, 1, 2], notes=[["top", "1 + 180 / 20 = 10", "mint"]]),
             B("The target use is the part of the time that you want the cores busy.",
               mark=["oven"], line=[1]),
         ]},
        {"part": 1, "title": "Ten threads for each core kept nine cores busy",
         "chips": ["`IoBoundDemo` on 12 cores", "1.5 cores, then 9.4 cores busy", "The formula knows only cores"],
         "show": ["oven", "c3", "c4"] + CROWD, "set": {"c3": CHOP, "c4": CHOP, "oven": {"dishes": 9}},
         "code": {"title": "Output of IoBoundDemo", "lines": [
             "threads  tasks/s  cores busy  compute",
             "     12       55   1.5 of 12    29 ms",
             "     60      267   6.0 of 12    25 ms",
             "    120      415   9.4 of 12    74 ms",
             "    240      460  10.5 of 12   275 ms"]},
         "beats": [
             B("A demo tests the formula. Each task computes for about twenty milliseconds, and then it waits one hundred eighty.",
               mark=["oven"], line=[0]),
             B("With one thread for each core, most cores were idle. Only about one and a half of twelve cores were busy.",
               mark=["c3", "c4"], line=[1], notes=[["left", "12 threads: 1.5 cores busy", "danger"]]),
             B("Five times the threads ended about five times the tasks. Ten threads for each core kept more than nine cores busy.",
               mark=CROWD, line=[2, 3], notes=[["right", "120 threads: 9.4 cores", "mint"]]),
             B("Then the gain stops. From one hundred twenty to two hundred forty threads, the pool ended only about ten percent more tasks.",
               mark=CROWD, line=[3, 4]),
             B("The compute part of a task went to about two hundred seventy milliseconds, because the threads waited for a core.",
               mark=["c3", "c4"], line=[4], notes=[["right", "compute: 275 ms", "danger"]]),
             B("That is the reason for a target below one hundred percent. With a target of one half, the formula gives sixty threads, and the compute part stayed short.",
               mark=["oven"], line=[2], notes=[["left", "target 0.5: 60 threads", "mint"]]),
             B("The formula has two limits. It needs measured times, and it knows nothing about a database with twenty connections.",
               mark=["oven"], notes=[["top", "it needs measured times", "plain"]]),
         ]},
        # ---- part 2: Little's law
        {"part": 2, "title": "Two trays each minute, for five minutes: ten inside",
         "chips": ["The arrivals and the time inside", "L = λ x W", "More arrive than leave"],
         "show": ["oven", "c3", "c4"], "set": {"c3": CHOP, "c4": CHOP},
         "code": {"title": "Little's law", "lines": [
             "L = λ x W",
             "",
             "L  the average number inside",
             "λ  the arrival rate, in each second",
             "W  the average time inside: latency",
             "",
             "2 a minute x 5 minutes = 10 inside"]},
         "beats": [
             B("Now Lily and Theo bake rolls. Each minute, two trays go into the oven, and each tray stays five minutes.",
               set={"oven": {"dishes": 2}}, mark=["oven"],
               move=[["o3", "slow", 0], ["o4", "slow", 300], ["o3", "slow", 2200], ["o4", "slow", 2500]],
               notes=[["left", "2 arrive in a minute", "plain"], ["right", "each stays 5 minutes", "plain"]]),
             B("Make a guess: how many trays are in the oven at one time?",
               mark=["oven"]),
             B("Ten trays: two in a minute, times five minutes. That multiplication is Little's law.",
               set={"oven": {"dishes": 10, "count": "10"}}, mark=["oven"], line=[6], notes=[["top", "2 x 5 = 10 inside", "mint"]]),
             B("L is the average number of things inside. Lambda is the arrival rate: the things that arrive in each second.",
               set={"oven": {"dishes": 10, "count": "10"}}, mark=["oven"], line=[0, 2, 3]),
             B("W is the average time that one thing spends inside. For a request, this time is its latency.",
               set={"oven": {"dishes": 10, "count": "10"}}, mark=["oven"], line=[4]),
             B("The law holds for each stable system: on average, as many things leave as arrive.",
               set={"oven": {"dishes": 10, "count": "10"}}, mark=["oven"], notes=[["top", "a stable system", "sand"]]),
         ]},
        {"part": 2, "title": "Turn the law around, and it limits a pool",
         "chips": ["400 requests in a second, 250 ms each", "100 inside; 50 threads end 200", "The queue grows each second"],
         "show": ["oven", "c3", "c4", "line"], "set": {"c3": CHOP, "c4": CHOP, "oven": {"dishes": 10, "count": "100"}},
         "code": {"title": "The shop, at its busiest", "lines": [
             "L = 400 / s x 0.25 s = 100 inside",
             "",
             "λ = L / W",
             "  = 50 threads / 0.25 s = 200 / s",
             "",
             "400 arrive, 200 end: +200 in the queue",
             "                     each second"]},
         "beats": [
             B("In the code, a tray is a request. At its busiest, the shop gets four hundred requests in a second.",
               mark=["line"], notes=[["left", "400 requests a second", "plain"]]),
             B("A request takes two hundred fifty milliseconds on average. So one hundred requests are inside at the same time.",
               mark=["oven"], line=[0], notes=[["right", "250 ms each", "plain"], ["top", "400 x 0.25 = 100 inside", "mint"]]),
             B("If each request holds one thread from start to end, one hundred threads are busy.",
               mark=["c3", "c4"], line=[0]),
             B("Turn the law around, and it gives the limit of a pool. Fifty threads, with requests of a quarter second, end at most two hundred requests in a second.",
               mark=["c3", "c4"], line=[2, 3], notes=[["top", "50 / 0.25 = 200 a second", "sand"]]),
             B("If four hundred arrive, two hundred more requests go into the queue in each second.",
               mark=["line"], line=[5, 6], notes=[["right", "+200 in the queue a second", "danger"]]),
             B("The time in the queue is part of W too. So the latency grows as long as the load stays.",
               mark=["oven"], notes=[["left", "W grows with the queue", "danger"]]),
             B("Here the picture breaks. Customers who see a long line go away, but a queue with no limit sends nobody away.",
               mark=["line"]),
         ]},
        # ---- part 3: check the law on a pool
        {"part": 3, "title": "Twice the bakers end twice the trays",
         "chips": ["`LittlesLawDemo`: 200 requests", "Throughput = threads / time", "Prediction 0 to 7 percent high"],
         "show": ["oven", "rail"] + FOUR, "set": {"oven": {"dishes": 4}},
         "code": {"title": "Output of LittlesLawDemo", "lines": [
             "threads measured  on a thread  thr/time",
             "      5  87 req/s        56 ms   89 req/s",
             "     10 174 req/s        57 ms  176 req/s",
             "     20 339 req/s        57 ms  351 req/s",
             "     40 664 req/s        56 ms  714 req/s"]},
         "beats": [
             B("Each baker stands at the oven until the tray is done. So divide the bakers by the time of one tray.",
               mark=["c3", "c4"], move=[["o3", "slow", 0], ["o4", "slow", 300], ["o3", "back", 2800, "back"], ["o4", "back", 3100, "back"]],
               notes=[["top", "threads / time on a thread", "sand"]]),
             B("Throughput is the work that ends in each second. A demo sends two hundred requests to pools of five, ten, twenty and forty threads.",
               mark=FOUR, line=[0]),
             B("Each request sleeps fifty milliseconds, in place of a call to the slow web service.",
               mark=["oven"]),
             B("Each time the threads doubled, the throughput doubled. Five threads ended eighty-seven requests in a second, and forty threads ended six hundred sixty-four.",
               mark=FOUR, line=[1, 2, 3, 4], move=[["r1", "req", 0], ["r2", "req", 400]],
               notes=[["left", "5 threads: 87 a second", "plain"], ["right", "40 threads: 664 a second", "mint"]]),
             B("Up to twenty threads, the measured number was at most four percent below the prediction. For forty threads, it was up to seven percent below.",
               mark=FOUR, line=[3, 4]),
         ]},
        {"part": 3, "title": "Measure the time on a thread, not the code",
         "chips": ["The time on a thread: 56 to 57 ms", "`Thread.sleep(50)` returns late", "A time from the code"],
         "show": ["oven", "rail"] + FOUR, "set": {"oven": {"dishes": 4}},
         "code": {"title": "LittlesLawDemo, measured on the test Mac", "lines": [
             "Thread.sleep(50);   // the code says 50 ms",
             "",
             "time on a thread:   56 to 57 ms",
             "",
             "from 50 ms:  100, 200, 400, 800 req/s",
             "             14 to 20 percent too high"]},
         "beats": [
             B("Look at the time on a thread. The code says fifty milliseconds, but a request held its thread for fifty-six to fifty-seven.",
               mark=["oven"], line=[0, 2], notes=[["top", "50 ms in code, 57 on the thread", "danger"]]),
             B("On the test Mac, the sleep returned about seven milliseconds late.",
               mark=["oven"], line=[0]),
             B("A prediction from the fifty milliseconds of the code gave too much. Each number was fourteen to twenty percent too high.",
               mark=["oven"], line=[4, 5], notes=[["right", "14 to 20 percent too high", "danger"]]),
             B("So measure W in the program that runs. Do not take it from the code or from a document.",
               mark=["oven"], notes=[["left", "measure W", "mint"]]),
             B("Faster cores do not help this pool, because its requests wait. More threads help, as long as the threads are the smallest limit.",
               mark=FOUR),
             B("So you hire twice the bakers for the next Sunday. Does the line get shorter?",
               mark=["rail"], notes=[["top", "from 20 to 40 threads?", "plain"]]),
         ]},
        # ---- part 4: the smallest limit
        {"part": 4, "title": "An oven with ten places makes extra bakers wait",
         "chips": ["10 connections to the database", "20 or 40 threads: 174 a second", "More threads only make a longer line"],
         "show": ["oven", "c3", "c4"] + CROWD, "set": {"oven": {"dishes": 10, "count": "10"}},
         "code": {"title": "Output of LittlesLawDemo db", "lines": [
             "threads measured  on a thread  thr/time",
             "      5  88 req/s        56 ms   89 req/s",
             "     10 174 req/s        57 ms  177 req/s",
             "     20 173 req/s       112 ms  179 req/s",
             "     40 174 req/s       210 ms  191 req/s"]},
         "beats": [
             B("No. Your oven has only ten places, and the extra bakers stand in front of it with cold dough.",
               mark=["n1"], notes=[["top", "the extra bakers wait", "danger"]]),
             B("In the code, this oven is a database. A database accepts a fixed number of connections.",
               mark=["oven"], notes=[["top", "the oven: a database", "sand"]]),
             B("So a program keeps a connection pool: a fixed set of open connections that the threads borrow and give back.",
               mark=["oven"], notes=[["left", "a connection pool", "sand"]]),
             B("In the demo, each request must also hold one of ten connections. The connection pool is a semaphore with ten permits.",
               mark=["oven"], line=[0]),
             B("Up to ten threads, nothing changed. Then the throughput stayed at about one hundred seventy-four requests in a second.",
               mark=CROWD, line=[2, 3, 4], notes=[["right", "171 to 175 a second", "danger"]]),
             B("That number is ten connections divided by fifty-seven milliseconds.",
               mark=["oven"], line=[2], notes=[["left", "10 / 0.057 s", "mint"]]),
         ]},
        {"part": 4, "title": "Start at the far end of the path",
         "chips": ["The smallest limit of the path", "W grows from 57 to 210 ms", "The easiest setting is the wrong one"],
         "show": ["oven", "c3", "c4"] + CROWD, "set": {"oven": {"dishes": 10, "count": "10"}},
         "code": {"title": "Output of LittlesLawDemo db", "lines": [
             "threads measured  on a thread",
             "     10 174 req/s        57 ms",
             "     20 173 req/s       112 ms",
             "     40 174 req/s       210 ms"]},
         "beats": [
             B("With forty threads, a request held its thread for about two hundred ten milliseconds.",
               mark=CROWD, line=[3], notes=[["right", "40 threads: 207–210 ms", "danger"]]),
             B("About fifty-seven milliseconds of that was work. The rest was the line for a connection.",
               mark=["n1"], line=[1, 3]),
             B("Little's law still holds, and it shows the cost. More threads made W longer, and they added no throughput.",
               mark=["oven"]),
             B("A team doubles a slow pool from twenty to forty threads. In the demo, that change gave one hundred seventy-three and then one hundred seventy-four requests.",
               mark=CROWD, line=[2, 3], notes=[["left", "20 to 40 threads: +1", "danger"]]),
             B("The thread count is the easiest setting to change. In this case, it is the wrong one.",
               mark=CROWD),
             B("So start at the far end: a database, a web service, or a limit of calls in a second.",
               mark=["oven"], notes=[["top", "the smallest limit wins", "mint"]]),
             B("Divide that limit by the time that a request holds it. The result is the real throughput of the path.",
               mark=["oven"]),
         ]},
        # ---- part 5: the bulkhead
        {"part": 5, "title": "Slow cakes take every baker from the sandwiches",
         "chips": ["One pool of 8 threads", "Payments fill all 8 threads", "18 of 100 pages fast"],
         "show": ["oven", "rail"] + FOUR,
         "code": {"title": "Output of BulkheadDemo", "lines": [
             "one pool of 8 threads,",
             "100 history pages of 10 ms,",
             "40 payments that wait 500 ms",
             "",
             "no limit for the bank:",
             "  history pages under 50 ms: 18 of 100",
             "  slowest 1,297 ms",
             "  payments: 40 paid, 0 refused"]},
         "beats": [
             B("Then a hotel orders wedding cakes, and one pool of eight bakers makes cakes and sandwiches. A cake needs the oven for a long time, and a sandwich needs no oven.",
               set={"rail": {"orders": ["C", "S", "C", "S", "C", "S"]}}, mark=["rail"],
               notes=[["left", "C: a cake", "plain"], ["left", "S: a sandwich", "plain"]]),
             B("A sandwich is a history page of ten milliseconds. A cake is a card payment that waits half a second for a slow bank.",
               set={"rail": {"orders": ["C", "S", "C", "S", "C", "S"]}}, mark=["oven"], line=[1, 2], notes=[["top", "the oven: the bank", "sand"]]),
             B("Forty payments arrive. Little's law gives twenty payments inside, but the pool has only eight threads.",
               set={"rail": {"orders": ["C", "S", "C", "S", "C", "S"]}}, mark=["oven"], notes=[["top", "40 x 0.5 = 20 inside", "danger"]]),
             B("Soon each baker waits with a cake. The history pages never call the bank, but they wait behind the payments.",
               set={"c1": {"order": "C"}, "c2": {"order": "C"}, "c3": {"order": "C"}, "c4": {"order": "C"}, "oven": {"dishes": 8}, "rail": {"orders": ["S", "S", "S", "S", "S", "S"]}},
               mark=["rail"], move=[["o3", "slow", 0], ["o4", "slow", 400]], line=[4]),
             B("Only eighteen of one hundred pages came in under fifty milliseconds. The slowest page took about one point three seconds.",
               set={"c1": {"order": "C"}, "c2": {"order": "C"}, "c3": {"order": "C"}, "c4": {"order": "C"}, "oven": {"dishes": 8}, "rail": {"orders": ["S", "S", "S", "S", "S", "S"]}},
               mark=["rail"], line=[5, 6], notes=[["right", "18 of 100 fast", "danger"]]),
         ]},
        {"part": 5, "title": "A limit of four keeps bakers free",
         "chips": ["A `Semaphore` with 4 permits", "100 of 100 pages fast", "28 of 40 payments refused"],
         "show": ["oven", "rail"] + FOUR,
         "set": {"oven": {"dishes": 4, "limit": "4"}, "c1": {"order": "S", "state": "work"}, "c2": {"order": "S", "state": "work"},
                 "c3": {"order": "C"}, "c4": {"order": "C"}, "rail": {"orders": ["S", "S"]}},
         "code": {"title": "BulkheadDemo.java", "lines": [
             "if (bank != null && !bank.tryAcquire()) {",
             "    refused.increment();  // fail at once",
             "    return;",
             "}",
             "try {",
             "    sleep(500);           // the slow bank",
             "    paid.increment();",
             "} finally { bank.release(); }"]},
         "beats": [
             B("So the oven takes only four cakes at one time. A cake with no place is refused at once.",
               mark=["oven"], line=[0, 1, 2], notes=[["top", "4 places for cakes", "mint"]]),
             B("Now the payments hold at most four threads, and four threads stay free for the sandwiches.",
               mark=["c1", "c2"], move=[["r1", "req", 0], ["r2", "req", 400], ["r1", "req", 1600], ["r2", "req", 2000]]),
             B("That limit is a bulkhead. The name comes from the walls inside a ship: water in one part does not sink the ship.",
               mark=["oven"], notes=[["left", "a bulkhead: a wall", "sand"]]),
             B("In the code, a bulkhead is a separate pool, or a `Semaphore` around the call. Here the semaphore has four permits.",
               "In the code, a bulkhead is a separate pool, or a semaphore around the call. Here the semaphore has four permits.",
               mark=["oven"], line=[0, 7]),
             B("`tryAcquire` gets a permit or fails at once, and `release` gives the permit back.",
               "Try acquire gets a permit or fails at once, and release gives the permit back.",
               mark=["oven"], line=[0, 7]),
             B("All one hundred history pages came in under fifty milliseconds. The slowest page took sixteen to twenty-two milliseconds.",
               mark=["c1", "c2"], notes=[["right", "100 of 100 fast", "mint"]]),
             B("The bulkhead has a price. The demo refused twenty-eight of forty payments.",
               mark=["oven"], line=[1], notes=[["left", "28 of 40 refused", "danger"]]),
             B("Four permits let eight payments through in a second, and no pool setting makes the bank faster. But a fast refusal tells the customer at once.",
               mark=["oven"], notes=[["top", "4 / 0.5 = 8 a second", "plain"]]),
         ]},
        {"part": 5, "title": "The next Sunday, the line moves",
         "chips": ["Measure, count, then choose", "The smallest limit wins", "Threads that wait in one call"],
         "show": ["oven", "rail", "line2"] + FOUR,
         "set": {"oven": {"dishes": 4, "limit": "4"}, "c1": CHOP, "c2": CHOP, "rail": {"orders": ["S", "C"]}},
         "beats": [
             B("The next Sunday, the line moves, because you count before you hire.",
               mark=["line2"]),
             B("For work that computes, use one thread for each core. For work that waits, the formula gives more threads for each core.",
               mark=FOUR, notes=[["left", "compute: one per core", "mint"], ["right", "wait: 1 + wait / compute", "mint"]]),
             B("Little's law counts the requests inside, with a measured time. The smallest limit of the path is the real limit.",
               mark=["oven"], notes=[["top", "L = λ x W", "sand"]]),
             B("And each slow service gets its own limit, so the other work keeps its threads.",
               mark=["oven"]),
             B("In your code, look for a pool where most threads wait in the same call. Find that limit first.",
               mark=["oven"], notes=[["top", "where do the threads wait?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/exec-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
