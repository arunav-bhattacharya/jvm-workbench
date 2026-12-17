#!/usr/bin/env python3
"""The story video of exec-02, "Inside ThreadPoolExecutor": writes content/story/exec-02.json (rules: brief/STORY.md).

The plan:
- The place: your food truck at a concert, in the break. Seven orders arrive together.
- The people: Olga takes the orders (the code that calls execute). Dan and Clara always cook (the core threads). Two
  temporary cooks with orange scarves come only when Olga phones them (the threads above the core size).
- The stake: the guest of order 7 leaves with no food, and the guest of order 3 is angry: two later guests eat first.
- The steps of the idea: the five settings and the four rules of execute; a new thread runs its own task first, so
  the order of arrival is lost; a queue with no limit makes the maximum dead code and hides an overload; a queue with
  no room (SynchronousQueue) gives a thread to each task or rejects it, and newCachedThreadPool has no real maximum;
  the four rejection handlers decide who pays; idle threads above the core size end after the keep-alive time (the
  six parts of the lesson, in order).
- The first fix that fails: a rail with no end (nobody phones, the line grows); then no rail at all (three guests
  leave, or the truck fills with cooks).
- The turn: two limits, one for the rail and one for the cooks, and a rejection handler that tells somebody.
- The real thing: the constructor of ThreadPoolExecutor, the accepted and REJECTED lines of PoolPuzzleDemo, the done
  lines, the JDK lines of newFixedThreadPool and newCachedThreadPool, the policies, the lines of KeepAliveDemo.
- The cost or the limit: a bounded pool rejects work, and somebody must handle it; CallerRunsPolicy blocks the caller;
  the discard policies lose work with no sign; two sizes are hard to predict.
- The return: the next break, order 7 gets a clear no and order 3 gets its food. In your code, look for
  new LinkedBlockingQueue<>() in the constructor of a pool.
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


COOK1 = {"skin": "light", "hair": "#5a3a24", "face": "right"}
COOK2 = {"skin": "deep", "hair": "#1f1a17", "face": "left", "glasses": True}
COOK3 = {"skin": "mid", "hair": "#2a211b", "face": "right", "scarf": True}
COOK4 = {"skin": "light", "hair": "#a5632f", "face": "left", "scarf": True}
WORK = lambda n: {"state": "work", "order": n}
IDLE = {"state": "idle", "order": ""}
FULL = {"rail": {"orders": ["3", "4"]}, "c1": WORK("1"), "c2": WORK("2"), "c3": WORK("5"), "c4": WORK("6")}
ALLIDLE = {"c1": IDLE, "c2": IDLE, "c3": IDLE, "c4": IDLE, "rail": {"orders": []}}
CORE = ["olga", "rail", "c1", "c2"]
ALL = CORE + ["c3", "c4"]
TEMPS = ["c3", "c4"]

STORY = {
    "slug": "exec-02", "lesson": "exec-02", "section": 0,
    "title": "Two cooks, a rail and a rule: how a thread pool takes a burst",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which setting?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen of a food truck. Olga stands behind a rail for order tickets. Dan and Clara stand at "
           "their stoves. Two temporary cooks with orange scarves stand further out.",
    "legend": [["an order", "req"]],
    "view": {"wide": [-350, -230, 700, 380], "phone": [-170, -250, 340, 466]},
    "slots": {
        "top": {"wide": [0, -210]},
        "left": {"wide": [-236, -106]},
        "right": {"wide": [236, -106]},
        "low": {"wide": [-236, 60]},
        "low2": {"wide": [236, 60]},
    },
    "things": {
        "olga": {"kind": "Waiter", "at": [-7, 7], "name": "Olga", "tag": "over", "opts": {"face": "right", "skin": "light", "hair": "#a5632f"}},
        "hob": {"kind": "Cook", "at": [-5, 5], "opts": {"person": False}},
        "rail": {"kind": "Rail", "at": [0, 0], "name": "Order rail", "opts": {"slots": 2}},
        "c1": {"kind": "Cook", "at": [0, -9], "name": "Dan", "opts": COOK1},
        "c2": {"kind": "Cook", "at": [9, 0], "name": "Clara", "opts": COOK2},
        "c3": {"kind": "Cook", "at": [-7, -9], "opts": COOK3},
        "c4": {"kind": "Cook", "at": [9, 7], "opts": COOK4},
        "bin": {"kind": "Bin", "at": [-5, 5]},
        "crowd": {"kind": "Crowd", "at": [1, 15], "name": "More cooks", "tag": "over", "opts": {"people": 8}},
    },
    "links": {
        "r1": ["rail", "c1", {"heads": "end"}],
        "r2": ["rail", "c2", {"heads": "end"}],
        "w3": ["olga", "c3", {"heads": "end"}],
        "w4": ["olga", "c4", {"heads": "end"}],
    },
    "steps": [
        # ---- part 0: seven tasks, five settings, four rules
        {"part": 0, "title": "Seven orders arrive in one break",
         "chips": ["Two cooks and a rail", "Seven orders at once", "A guest leaves with no food"],
         "show": CORE,
         "beats": [
             B("Your food truck stands at a concert. In the break, seven orders arrive together.",
               mark=["olga"], notes=[["top", "seven orders at once", "plain"]]),
             B("Olga takes the orders. Dan and Clara are the cooks who always work here.",
               mark=["c1", "c2"]),
             B("Olga puts each ticket on the order rail. The rail has room for two tickets.",
               mark=["rail"], set={"rail": {"orders": ["", ""]}}, notes=[["left", "room for two tickets", "plain"]]),
             B("When the rail is full, Olga phones two temporary cooks. They come only for a rush.",
               add=TEMPS, mark=TEMPS, notes=[["right", "two temporary cooks", "plain"]]),
             B("Tonight one guest leaves with no food, and one more guest is angry. Why?",
               mark=["olga"], notes=[["top", "one guest leaves hungry", "danger"]]),
         ]},
        {"part": 0, "title": "The truck is a ThreadPoolExecutor with five settings",
         "chips": ["`new ThreadPoolExecutor(...)`", "Core 2, maximum 4, a queue of 2", "Settings that you did not choose"],
         "show": ALL,
         "code": {"title": "PoolPuzzleDemo.java", "lines": [
             "new ThreadPoolExecutor(",
             "  2,               // corePoolSize",
             "  4,               // maximumPoolSize",
             "  60, TimeUnit.SECONDS, // keepAliveTime",
             "  new ArrayBlockingQueue<>(2), // queue",
             "  new ThreadPoolExecutor.AbortPolicy());"]},
         "beats": [
             B("In the code, the truck is a thread pool. Each cook is a thread, and each order is a task.",
               mark=["c1", "c2", "c3", "c4"], notes=[["top", "a cook is a thread", "sand"]]),
             B("The class behind the pool is `ThreadPoolExecutor`. Its constructor takes five settings.",
               "The class behind the pool is the thread pool executor. Its constructor takes five settings.",
               mark=["olga"], line=[0]),
             B("The core pool size is two: Dan and Clara. The pool keeps these threads, also when they are idle.",
               mark=["c1", "c2"], line=[1], notes=[["left", "core size: 2", "sand"]]),
             B("The maximum pool size is four: the two core cooks and the two temporary cooks.",
               mark=TEMPS, line=[2], notes=[["right", "maximum: 4", "sand"]]),
             B("The keep-alive time is the time that an idle temporary cook stays.",
               mark=TEMPS, line=[3]),
             B("The rail is the work queue. It holds the tasks that wait, and here it has room for two.",
               mark=["rail"], line=[4], notes=[["top", "the rail is the queue", "sand"]]),
             B("The rejection handler gets each task that the pool cannot take. The abort policy is the default.",
               mark=["olga"], line=[5]),
         ]},
        {"part": 0, "title": "Each order goes through four rules",
         "chips": ["`execute(task)` seven times", "Core, queue, new thread, reject", "Order 7 gets no place"],
         "show": CORE,
         "code": {"title": "Output of PoolPuzzleDemo", "lines": [
             "core=2 max=4 queue=bounded policy=abort",
             "task 1 accepted: threads=1 queued=0",
             "task 2 accepted: threads=2 queued=0",
             "task 3 accepted: threads=2 queued=1",
             "task 4 accepted: threads=2 queued=2",
             "task 5 accepted: threads=3 queued=2",
             "task 6 accepted: threads=4 queued=2",
             "task 7 REJECTED: threads=4 queued=2"]},
         "beats": [
             B("Each call of `execute` takes one task through four rules, in order. Make a guess first: where does each order go?",
               "Each call of execute takes one task through four rules, in order. Make a guess first: where does each order go?",
               mark=["olga"], line=[0]),
             B("Rule one: below the core size, the pool starts a new thread. Orders one and two go to Dan and Clara.",
               mark=["c1", "c2"], line=[1, 2], set={"c1": WORK("1"), "c2": WORK("2")},
               notes=[["top", "rule 1: a core thread", "plain"]]),
             B("Rule two: if not, the pool offers the task to the queue. Orders three and four go on the rail.",
               mark=["rail"], line=[3, 4], set={"rail": {"orders": ["3", "4"]}},
               notes=[["top", "rule 2: the queue", "plain"]]),
             B("Rule three: if the queue is full, the pool starts a new thread, up to the maximum. So orders five and six get the temporary cooks.",
               add=TEMPS, mark=TEMPS, line=[5, 6], set={"c3": WORK("5"), "c4": WORK("6")},
               move=[["w3", "req", 300], ["w4", "req", 1100]], notes=[["top", "rule 3: a new thread", "plain"]]),
             B("Rule four: at the maximum, the rejection handler gets the task. Order seven finds no cook and no room.",
               mark=["olga"], line=[7], notes=[["top", "rule 4: the handler", "danger"]]),
             B("In the code, `execute` threw a `RejectedExecutionException` for task seven.",
               "In the code, execute threw a rejected execution exception for task seven.",
               mark=["olga"], line=[7], notes=[["left", "RejectedExecutionException", "danger"]]),
         ]},
        {"part": 0, "title": "A ticket is cheap, and a cook is not",
         "chips": ["The queue before new threads", "Threads above the core: for a burst", "Most people expect the opposite"],
         "show": ALL, "set": FULL,
         "beats": [
             B("Most people expect the opposite order: more cooks first, and the rail second.",
               mark=TEMPS, notes=[["top", "more threads first?", "plain"]]),
             B("But a ticket on the rail costs nothing, and a cook costs wages.",
               mark=["rail"], notes=[["left", "a ticket: cheap", "mint"], ["right", "a cook: wages", "plain"]]),
             B("It is the same in the computer. A task in a queue is cheap, and a thread is not.",
               mark=["rail"], notes=[["top", "a queued task is cheap", "sand"]]),
             B("So the threads above the core size are only for a burst that the queue cannot hold.",
               mark=TEMPS, notes=[["top", "extra threads: for a burst", "sand"]]),
         ]},
        # ---- part 1: a new thread runs its own task first
        {"part": 1, "title": "Order 3 came third and ended fifth",
         "chips": ["The `done` lines", "Tasks 5 and 6 run before 3 and 4", "Code that needs the sequence"],
         "show": ALL, "set": FULL,
         "code": {"title": "Output of PoolPuzzleDemo", "lines": [
             " 518 ms  task 1 done on pool-1-thread-1",
             " 526 ms  task 2 done on pool-1-thread-2",
             " 526 ms  task 5 done on pool-1-thread-3",
             " 526 ms  task 6 done on pool-1-thread-4",
             "1026 ms  task 3 done on pool-1-thread-1",
             "1035 ms  task 4 done on pool-1-thread-2",
             "all done in 1037 ms, completed tasks: 6"]},
         "beats": [
             B("The guest of order three is angry. Two guests came later, and they eat first.",
               mark=["rail"], notes=[["top", "3 and 4 came first", "plain"]]),
             B("Make a guess: which order ends first, order three or order five?",
               mark=["rail", "c3"]),
             B("Order five ends first. Olga gave it directly to a temporary cook, so it never touched the rail.",
               mark=["c3"], line=[2], move=[["w3", "req", 300]], notes=[["left", "order 5: no rail", "plain"]]),
             B("In three runs, orders one, two, five and six ended between five hundred ten and five hundred twenty-seven milliseconds.",
               mark=["c1", "c2", "c3", "c4"], line=[0, 1, 2, 3], notes=[["right", "1, 2, 5, 6: 510–527 ms", "plain"]]),
             B("Only then was Dan free, and he took order three from the rail. Clara took order four.",
               mark=["c1"], set={"rail": {"orders": []}, "c1": WORK("3"), "c2": WORK("4"), "c3": IDLE, "c4": IDLE},
               move=[["r1", "req", 0], ["r2", "req", 500]]),
             B("Orders three and four ended after about one second. In each run, order three came third and ended fifth.",
               mark=["c1"], line=[4, 5], notes=[["right", "3, 4: 1,013–1,035 ms", "danger"]]),
         ]},
        {"part": 1, "title": "Only a pool of one thread keeps the sequence",
         "chips": ["`newSingleThreadExecutor()`", "First in, first out: in the queue only", "No order with two threads"],
         "show": ALL, "set": {"c1": WORK("3"), "c2": WORK("4")},
         "code": {"title": "Executors", "lines": [
             "ExecutorService one =",
             "    Executors.newSingleThreadExecutor();",
             "// its tasks run in sequence,",
             "// one at a time",
             "",
             "all done in 1037 ms, completed tasks: 6"]},
         "beats": [
             B("Rule three gives the new thread its task directly. That task never goes through the queue.",
               mark=["c3"], move=[["w3", "req", 0]]),
             B("The queue is first in, first out. But that rule is only for the tasks in the queue.",
               mark=["rail"], notes=[["top", "FIFO: in the queue only", "sand"]]),
             B("So the pool makes no promise that tasks run in the order of their arrival.",
               mark=["c1", "c2", "c3", "c4"], notes=[["top", "no promise of order", "danger"]]),
             B("When the sequence matters, use a pool of one thread. Its tasks run in sequence, one at a time.",
               mark=["c1"], dim=["c2", "c3", "c4"], line=[0, 1, 2, 3], notes=[["left", "one thread: in sequence", "mint"]]),
             B("In the code, that is `Executors.newSingleThreadExecutor()`. With two threads or more, two tasks run at the same time, and no order holds.",
               "In the code, that is executors dot new single thread executor. With two threads or more, two tasks run at the same time, and no order holds.",
               mark=["c1"], line=[1]),
             B("And the last line says six completed tasks. That count is correct, because the pool never ran task seven.",
               mark=["olga"], line=[5]),
             B("Dan has an idea: a longer rail, and then nobody leaves hungry. Is he right?",
               mark=["c1", "rail"], notes=[["right", "a longer queue?", "plain"]]),
         ]},
        # ---- part 2: a queue with no limit
        {"part": 2, "title": "With a rail that has no end, nobody phones",
         "chips": ["`newFixedThreadPool(n)`", "2 threads, and five tasks wait", "The maximum of 4 does nothing"],
         "show": CORE, "set": {"rail": {"slots": 6}},
         "code": {"title": "Executors.java in JDK 25, and the output", "lines": [
             "// newFixedThreadPool(nThreads):",
             "new ThreadPoolExecutor(nThreads, nThreads,",
             "    0L, TimeUnit.MILLISECONDS,",
             "    new LinkedBlockingQueue<Runnable>());",
             "",
             "task 5 accepted: threads=2 queued=3",
             "task 6 accepted: threads=2 queued=4",
             "task 7 accepted: threads=2 queued=5"]},
         "beats": [
             B("So you build a rail with no end. The same seven orders come in the next break.",
               mark=["rail"], notes=[["top", "a rail with no end", "plain"]]),
             B("Dan and Clara cook two orders, and five orders hang on the rail.",
               mark=["rail"], line=[5, 6, 7], set={"c1": WORK("1"), "c2": WORK("2"), "rail": {"orders": ["3", "4", "5", "6", "7"]}},
               notes=[["top", "2 threads, 5 tasks wait", "plain"]]),
             B("Olga phones only when the rail is full. This rail is never full, so the temporary cooks stay at home.",
               mark=["olga"], notes=[["right", "maximum 4: no effect", "danger"]]),
             B("The last guest waited about two seconds: four rounds of half a second, with two cooks.",
               mark=["c1"], set={"c1": WORK("7"), "c2": IDLE, "rail": {"orders": []}},
               move=[["r1", "req", 0], ["r2", "req", 400], ["r1", "req", 1700], ["r2", "req", 2100], ["r1", "req", 2800]],
               notes=[["left", "last: 2,036–2,047 ms", "plain"]]),
             B("In the code, this rail is `newFixedThreadPool`. Its queue is a `LinkedBlockingQueue` with no capacity, so it has no limit.",
               "In the code, this rail is new fixed thread pool. Its queue is a linked blocking queue with no capacity, so it has no limit.",
               mark=["rail"], line=[0, 1, 2, 3], notes=[["top", "a queue with no limit", "sand"]]),
             B("Rule two always puts the task in the queue. So rules three and four never run.",
               mark=["rail"], line=[3]),
         ]},
        {"part": 2, "title": "A queue with no limit hides an overload",
         "chips": ["Core 10, maximum 100, no limit", "The queue grows, and nothing fails", "A slow service, with no error"],
         "show": CORE, "set": {"rail": {"slots": 6, "orders": ["", "", "", "", "", ""]}, "c1": WORK(""), "c2": WORK("")},
         "code": {"title": "A scratch test on the test Mac", "lines": [
             "new ThreadPoolExecutor(10, 100, 60,",
             "    SECONDS, new LinkedBlockingQueue<>())",
             "",
             "// 50 tasks: 10 threads,",
             "//           40 tasks in the queue"]},
         "beats": [
             B("Does a larger maximum help? A test gave fifty tasks to a pool with core ten and maximum one hundred.",
               mark=["olga"], line=[0, 1]),
             B("The pool had ten threads, and forty tasks waited in the queue. The maximum did nothing again.",
               mark=["rail"], line=[3, 4], notes=[["top", "10 threads, 40 tasks wait", "danger"]]),
             B("Now a busy evening, with round numbers. Four hundred orders arrive each second, and the cooks make three hundred.",
               mark=["olga"], notes=[["left", "in: 400 each second", "plain"], ["left", "out: 300 each second", "plain"]]),
             B("The rail grows by one hundred tickets each second. After ten minutes, sixty thousand tickets wait.",
               mark=["rail"], notes=[["right", "+100 each second", "danger"], ["right", "60,000 after 10 minutes", "danger"]]),
             B("A new guest then waits two hundred seconds for a cook. And no error tells you.",
               mark=["rail"], notes=[["top", "a wait of 200 seconds", "danger"]]),
             B("The documentation of `ThreadPoolExecutor` names the risk: a queue with no limit can grow with no limit.",
               "The documentation of the thread pool executor names the risk: a queue with no limit can grow with no limit.",
               mark=["rail"]),
             B("So give the queue a limit. But what if you take the rail away?",
               mark=["rail"], notes=[["top", "give the queue a limit", "mint"]]),
         ]},
        # ---- part 3: a queue with no room
        {"part": 3, "title": "With no rail, each order needs a free cook",
         "chips": ["`SynchronousQueue`", "4 threads, and 3 rejected tasks", "No task waits"],
         "show": ALL, "set": {"rail": {"slots": 0}, "c3": IDLE, "c4": IDLE},
         "code": {"title": "Output of PoolPuzzleDemo handoff", "lines": [
             "task 3 accepted: threads=3 queued=0",
             "task 4 accepted: threads=4 queued=0",
             "task 5 REJECTED: threads=4 queued=0",
             "task 6 REJECTED: threads=4 queued=0",
             "task 7 REJECTED: threads=4 queued=0",
             "all done in 537 ms, completed tasks: 4"]},
         "beats": [
             B("Now Olga has no rail. She gives each order directly to a cook, or to nobody.",
               mark=["rail"], notes=[["top", "a rail with no room", "plain"]]),
             B("In the code, this is a `SynchronousQueue`. It takes a task only if an idle thread waits for one.",
               "In the code, this is a synchronous queue. It takes a task only if an idle thread waits for one.",
               mark=["rail"], notes=[["top", "SynchronousQueue", "sand"]]),
             B("The name of this is a direct handoff. In a burst, no thread is idle, so rule two fails for each task.",
               mark=["olga"], notes=[["left", "a direct handoff", "sand"]]),
             B("So the pool goes to rule three. Four orders get four cooks, and nothing waits.",
               mark=["c1", "c2", "c3", "c4"], line=[0, 1], set={"c1": WORK("1"), "c2": WORK("2"), "c3": WORK("3"), "c4": WORK("4")},
               move=[["w3", "req", 0], ["w4", "req", 700]], notes=[["right", "4 threads, queued=0", "plain"]]),
             B("Orders five, six and seven find no free cook. The pool rejects all three, and three guests leave.",
               mark=["olga"], line=[2, 3, 4], notes=[["left", "tasks 5, 6, 7: rejected", "danger"]]),
             B("The four tasks ended between five hundred twelve and five hundred thirty-six milliseconds.",
               mark=["c1", "c2", "c3", "c4"], line=[5]),
         ]},
        {"part": 3, "title": "newCachedThreadPool has no real maximum",
         "chips": ["`newCachedThreadPool()`", "One new thread for each task", "Thousands of threads in a burst"],
         "show": ALL + ["crowd"], "set": {"rail": {"slots": 0}, "c1": WORK("1"), "c2": WORK("2"), "c3": WORK("3"), "c4": WORK("4")},
         "code": {"title": "Executors.java in JDK 25", "lines": [
             "// newCachedThreadPool():",
             "new ThreadPoolExecutor(0,",
             "    Integer.MAX_VALUE,",
             "    60L, TimeUnit.SECONDS,",
             "    new SynchronousQueue<Runnable>());"]},
         "beats": [
             B("`Executors.newCachedThreadPool()` uses this queue too. Its maximum is `Integer.MAX_VALUE`, so it never rejects a task.",
               "Executors dot new cached thread pool uses this queue too. Its maximum is integer max value, so it never rejects a task.",
               mark=["olga"], line=[0, 1, 2, 4], notes=[["top", "maximum: no real limit", "danger"]]),
             B("In a burst, it starts one new thread for each task, with no upper limit. Each order gets a new cook in one small truck.",
               mark=["crowd"], notes=[["left", "one thread for each task", "danger"]]),
             B("A new thread for each task has its own limit. In one test, the test Mac stopped at eight thousand one hundred sixty-two threads.",
               mark=["crowd"], notes=[["left", "the Mac stopped at 8,162", "danger"]]),
             B("Only one form tells you about an overload: a queue with a limit, and a maximum that you chose.",
               dim=["crowd"], mark=["rail"], set={"rail": {"slots": 2, "orders": ["5", "6"]}}, notes=[["top", "two limits that you chose", "mint"]]),
             B("Then rule four can run, and you decide what it does. But who tells the guest of order seven?",
               mark=["olga"], dim=["crowd"], notes=[["left", "order 7: what now?", "plain"]]),
         ]},
        # ---- part 4: four policies
        {"part": 4, "title": "A full truck: a rule decides who pays",
         "chips": ["`RejectedExecutionHandler`", "Throw, or run on the caller", "A caller that must stay free"],
         "show": ALL, "set": FULL,
         "code": {"title": "The four handlers of the JDK", "lines": [
             "AbortPolicy          execute throws",
             "CallerRunsPolicy     the caller runs it",
             "DiscardPolicy        the task is dropped",
             "DiscardOldestPolicy  the oldest is dropped",
             "",
             "abort:  task 7 REJECTED",
             "caller: task 7 done on main"]},
         "beats": [
             B("The pool calls its rejection handler when rule four runs, and for each task after `shutdown()`. Java has four handlers.",
               "The pool calls its rejection handler when rule four runs, and for each task after shutdown. Java has four handlers.",
               mark=["olga"], line=[0, 1, 2, 3]),
             B("The first handler is loud. With the abort policy, `execute` throws an exception, and Olga tells the guest at once.",
               "The first handler is loud. With the abort policy, execute throws an exception, and Olga tells the guest at once.",
               mark=["olga"], line=[0, 5], notes=[["top", "AbortPolicy: an exception", "plain"]]),
             B("With the caller runs policy, the thread that called `execute` runs the task. So Olga cooks order seven herself.",
               "With the caller runs policy, the thread that called execute runs the task. So Olga cooks order seven herself.",
               add=["hob"], set={"hob": WORK("7")}, mark=["olga"], line=[1, 6], notes=[["top", "CallerRunsPolicy", "plain"]]),
             B("In the run, `main` ran task seven for half a second, and it sent no new task in that time.",
               "In the run, main ran task seven for half a second, and it sent no new task in that time.",
               mark=["olga"], line=[6], notes=[["left", "task 7 on main: 500 ms", "plain"]]),
             B("At the stove, Olga takes no new order, so the line slows down. The name of this is back-pressure.",
               "At the stove, Olga takes no new order, so the line slows down. The name of this is back pressure.",
               mark=["olga"], notes=[["top", "back-pressure", "mint"]]),
             B("Back-pressure fits a job that reads a file and hands out the work. It does not fit a thread that must stay free for all users.",
               "Back pressure fits a job that reads a file and hands out the work. It does not fit a thread that must stay free for all users.",
               mark=["olga"], notes=[["right", "not for a request thread", "danger"]]),
         ]},
        {"part": 4, "title": "A discard policy loses the order with no sign",
         "chips": ["`DiscardPolicy`, `DiscardOldestPolicy`", "The task never runs", "`get()` waits with no end"],
         "show": ALL, "set": FULL,
         "code": {"title": "Scratch tests on the test Mac", "lines": [
             "pool.submit(task).get(2, SECONDS);",
             "// DiscardPolicy: TimeoutException,",
             "// and isDone() is false",
             "",
             "pool.shutdown();",
             "pool.execute(task);",
             "// CallerRunsPolicy: the task is",
             "// dropped, and nothing is thrown"]},
         "beats": [
             B("The two discard policies drop an order into the bin. The guest waits for food that never comes.",
               add=["bin"], set={"bin": {"ticket": "7"}}, mark=["bin"], notes=[["top", "DiscardPolicy: task 7 lost", "danger"]]),
             B("The discard policy drops the new task. The discard oldest policy drops the oldest task of the queue, and it tries the new task again.",
               mark=["rail"], notes=[["top", "DiscardOldestPolicy", "plain"]]),
             B("With the oldest policy, order seven ran. Order three, the oldest ticket on the rail, never ran.",
               set={"bin": {"ticket": "3"}, "rail": {"orders": ["4", "7"]}}, mark=["bin"], notes=[["left", "task 3 never ran", "danger"]]),
             B("Neither policy gives an error. With `submit`, a `get` with a timeout of two seconds threw a `TimeoutException`.",
               "Neither policy gives an error. With submit, a get with a timeout of two seconds threw a timeout exception.",
               mark=["olga"], line=[0, 1, 2]),
             B("`isDone()` was false. The pool never runs the task, so a `get()` with no timeout waits with no end.",
               "Is done was false. The pool never runs the task, so a get with no timeout waits with no end.",
               mark=["olga"], line=[0], notes=[["right", "get(): no end", "danger"]]),
             B("One more trap: after `shutdown()`, the caller runs policy drops the task and throws nothing.",
               "One more trap: after shutdown, the caller runs policy drops the task and throws nothing.",
               remove=["bin"], mark=["olga"], line=[4, 5, 6, 7]),
             B("In a service, write your own handler. It counts each rejection, and then it throws.",
               mark=["olga"], notes=[["top", "count it, then throw", "mint"]]),
         ]},
        # ---- part 5: keep-alive
        {"part": 5, "title": "After the burst, the temporary cooks go home",
         "chips": ["The keep-alive time", "From 4 threads back to 2", "Wages for idle cooks"],
         "show": ALL, "set": ALLIDLE,
         "code": {"title": "Output of KeepAliveDemo", "lines": [
             "before any task: threads=0",
             "   0 ms: threads=4 active=4 queued=2",
             " 168 ms: threads=4 active=4 queued=2",
             " 329 ms: threads=4 active=2 queued=0",
             " 479 ms: threads=4 active=0 queued=0",
             " 639 ms: threads=2 active=0 queued=0"]},
         "beats": [
             B("The break is over, and four cooks have no order. Do you pay all four for the rest of the night?",
               mark=["c1", "c2", "c3", "c4"], notes=[["top", "4 idle threads", "plain"]]),
             B("A test pool has the same sizes and a keep-alive time of three hundred milliseconds. It gets six tasks of two hundred milliseconds.",
               mark=["olga"], notes=[["top", "keep-alive: 300 ms", "sand"]]),
             B("The pool starts with no thread. It makes each thread, also a core thread, only when a task arrives.",
               mark=["rail"], line=[0]),
             B("The burst takes the pool to four threads. All tasks ended before four hundred seventy-nine milliseconds.",
               mark=["c1", "c2", "c3", "c4"], line=[1, 2, 3, 4], notes=[["left", "4 threads in the burst", "plain"]]),
             B("Then the temporary cooks have no order for three hundred milliseconds, so they go home.",
               remove=TEMPS, mark=["c1", "c2"], notes=[["right", "idle 300 ms: they end", "sand"]]),
             B("At six hundred thirty-nine milliseconds, the pool had two threads again. Dan and Clara stay.",
               mark=["c1", "c2"], line=[5], notes=[["left", "639 ms: back at 2", "mint"]]),
         ]},
        {"part": 5, "title": "For requests, make the core size equal the maximum",
         "chips": ["`allowCoreThreadTimeOut`, `prestartAllCoreThreads`", "Four getters show the state", "Two sizes are hard to predict"],
         "show": CORE,
         "code": {"title": "ThreadPoolExecutor methods", "lines": [
             "pool.allowCoreThreadTimeOut(true);",
             "//  threads=0 at 794 to 800 ms",
             "pool.prestartAllCoreThreads();",
             "//  threads before any task: 4",
             "",
             "getPoolSize()   getActiveCount()",
             "getLargestPoolSize()",
             "getQueue().size()"]},
         "beats": [
             B("Two methods change this. With `allowCoreThreadTimeOut(true)`, the core cooks go home too.",
               "Two methods change this. With allow core thread time out, the core cooks go home too.",
               mark=["c1", "c2"], line=[0]),
             B("In the test, the pool then had zero threads at about eight hundred milliseconds.",
               mark=["c1", "c2"], dim=["c1", "c2"], line=[1], notes=[["left", "core threads end too", "plain"]]),
             B("`prestartAllCoreThreads()` starts the core threads before the first task. One pool of the lab had four threads before any task.",
               "Prestart all core threads starts the core threads before the first task. One pool of the lab had four threads before any task.",
               mark=["c1", "c2"], line=[2, 3]),
             B("Four getters show the state: the pool size, the active count, the largest pool size and the queue size.",
               mark=["rail"], line=[5, 6, 7]),
             B("Which sizes do you choose? For a pool that answers requests, make the core size equal to the maximum.",
               mark=["c1", "c2"], notes=[["top", "core size = maximum", "mint"]]),
             B("Then add a queue with a limit and a rejection handler. Such a pool has one size, and you can predict it.",
               mark=["rail"], notes=[["right", "a queue with a limit", "mint"]]),
             B("Keep the core size below the maximum only for bursts that are short and rare.",
               mark=["olga"], notes=[["left", "two sizes: rare bursts", "plain"]]),
         ]},
        {"part": 5, "title": "The next break: a clear no, food for all",
         "chips": ["Core, queue, new thread, handler", "A rejection that you count", "A queue with no limit"],
         "show": ALL, "set": FULL,
         "beats": [
             B("Back at the concert, the next break comes with seven orders.",
               mark=["olga"]),
             B("The rail has a limit, so the pool knows when it is full.",
               mark=["rail"], notes=[["left", "a queue with a limit", "mint"]]),
             B("Order seven gets a clear no, and the handler counts it. Order three gets its food after a short wait.",
               mark=["olga"], notes=[["right", "a rejection you can count", "mint"]]),
             B("Remember the four rules: a core thread, the queue, a new thread up to the maximum, and then the handler.",
               mark=["c1", "c2", "c3", "c4"], notes=[["top", "core, queue, new thread, handler", "sand"]]),
             B("In your code, look for `new LinkedBlockingQueue<>()` in the constructor of a pool. Give it a capacity, and choose the handler.",
               "In your code, look for new linked blocking queue in the constructor of a pool. Give it a capacity, and choose the handler.",
               mark=["rail"], notes=[["top", "LinkedBlockingQueue with no limit?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/exec-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
