#!/usr/bin/env python3
"""The story video of exec-01, "Why pools: Executor, ExecutorService and shutdown": writes content/story/exec-01.json (rules: brief/STORY.md).

The plan:
- The place: the kitchen of your restaurant, on its first evening. You want to go home at midnight, with each order
  cooked and the light off.
- The people: you (the manager: main), Marta (the waiter who brings the orders: the code that sends tasks), and Rosa
  and Paul (two cooks: worker threads of a pool).
- The stake: orders cost too much, the kitchen fills with cooks, a failed order makes no sound, and at midnight the
  kitchen does not close, or an order is lost.
- The steps of the idea: a new thread for each task costs more than the task; a thread for each task has no upper limit;
  a failed task: execute prints it, and submit keeps it; close gently with shutdown() and a wait; close hard with
  shutdownNow(); close each pool with three calls, or close(); inside a pool, a queue and threads that loop (the seven
  parts of the lesson, in order).
- The first fix that fails: a new cook with a new contract for each order; then shutdown() and the light off at once;
  then one red ticket for four cooks.
- The turn: four cooks hired one time and a rail (a fixed pool and its queue); submit only when some code calls get();
  shutdown(), then awaitTermination with a limit, then shutdownNow(); one red ticket for each cook, and one lock for
  execute and shutdown().
- The real thing: ThreadPerTaskDemo, NoLimitDemo, SwallowDemo, ShutdownDemo (gently and now), the close pattern of the
  documentation, and the worker loop, with their output on the test Mac, in code panels.
- The cost or the limit: the queue of a fixed pool has no limit; the default handler of execute only prints; an
  interrupt is only a request; close() has no timeout.
- The return: at midnight, the light is off and no order is lost. In your code, look for each pool that nobody closes,
  and for each submit with no get().
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/exec-01.json").read_text())["stage"]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


KITCHEN = ["marta", "you", "rail", "c1", "c2"]
CROWD = ["n1", "n2", "n3", "n4", "n5", "n6"]
WORK = {"c1": {"name": "Rosa", "state": "work", "order": "1", "note": False}, "c2": {"name": "Paul", "state": "work", "order": "2", "note": False}}
IDLE = {"c1": {"name": "Rosa", "state": "idle", "order": "", "note": False}, "c2": {"name": "Paul", "state": "idle", "order": "", "note": False}}


def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out.setdefault(k, {}).update(v)
    return out


STORY = {
    "slug": "exec-01", "lesson": "exec-01", "section": 0,
    "title": "A kitchen with four cooks: why a pool, and how to close it",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"],
    "alt": ST["alt"],
    "legend": ST["legend"],
    "view": ST["view"],
    "slots": ST["slots"],
    "things": ST["things"],
    "links": ST["links"],
    "steps": [
        # ---- part 0: a new thread for each task
        {"part": 0, "title": "Your kitchen opens tonight, and must close at midnight",
         "chips": ["A `Runnable` for each order", "Marta hands over the orders", "A lost order, or no midnight"],
         "show": ["marta", "you"],
         "beats": [
             B("Your restaurant opens tonight. You want to go home at midnight, with each order cooked and the light off.",
               mark=["you"]),
             B("Marta, the waiter, brings the orders. In the code, an order is a task: a piece of work that you hand over to run.",
               mark=["marta"], notes=[["left", "an order is a task", "sand"]]),
             B("In Java, a task is usually a Runnable. And who cooks the orders?",
               mark=["marta"], notes=[["right", "a task: a Runnable", "plain"]]),
         ]},
        {"part": 0, "title": "A new cook for each order pays for paper",
         "chips": ["`new Thread(...).start()` for each task", "A platform thread and its stack", "5,000 threads for 5,000 tasks"],
         "show": ["marta", "you", "deal", "c1"],
         "set": {"c1": {"name": "Cook 1", "state": "idle", "order": ""}},
         "code": {"title": "ThreadPerTaskDemo.java", "lines": ["// 1. a new thread for each task", "CountDownLatch done =", "    new CountDownLatch(tasks);", "for (int i = 0; i < tasks; i++) {", "  new Thread(() -> {", "    task(); done.countDown();", "  }).start();", "} done.await();"]},
         "beats": [
             B("For each order, you hire a new cook with a new contract. The cook makes one dish, and then goes home.",
               mark=["deal"], set={"c1": {"state": "work", "order": "1"}}, move=[["md", "req", 300], ["d1", "req", 1400]]),
             B("In the code, that cook is a new thread for each task. The program waits on a countdown latch for the last one.",
               mark=["c1"], line=[0, 3, 4, 5, 6, 7], notes=[["left", "a cook is a thread", "sand"]]),
             B("An ordinary Java thread is a platform thread: it wraps one thread of the operating system.",
               mark=["c1"], line=[4]),
             B("For each new thread, the system makes a thread, and the JVM reserves memory for its stack. On the test Mac, that is two megabytes.",
               mark=["deal"], notes=[["right", "one stack: 2 MB reserved", "plain"]]),
         ]},
        {"part": 0, "title": "Four cooks hired one time are many times faster",
         "chips": ["`Executors.newFixedThreadPool(4)`", "19 to 63 times as fast", "Small tasks pay the most"],
         "show": KITCHEN + ["c3", "c4"],
         "set": merge(WORK, {"rail": {"orders": ["5", "6", "7"], "closed": False}, "c3": {"state": "work", "order": "3"}, "c4": {"state": "work", "order": "4"}}),
         "code": {"title": "Output of ThreadPerTaskDemo", "lines": ["round 1: 5,000 tasks", "  new thread each: 254 ms", "  pool of 4: 11 ms", "round 2: 5,000 tasks", "  new thread each: 261 ms", "  pool of 4: 9 ms"]},
         "beats": [
             B("So you hire Rosa, Paul and two more cooks one time. A rail holds the orders.",
               mark=["c1", "c2"], move=[["wr", "req", 300], ["r1", "req", 1400], ["wr", "req", 2200], ["r2", "req", 3300]]),
             B("Make a guess: how much faster are four cooks than five thousand new cooks?",
               mark=["rail"]),
             B("Five thousand new threads took one hundred seventy to two hundred sixty-one milliseconds. The pool of four took four to twelve.",
               mark=["c1", "c2"], line=[1, 2, 4, 5], notes=[["left", "new threads: 170 to 261 ms", "danger"], ["right", "pool of 4: 4 to 12 ms", "mint"]]),
             B("The pool was nineteen to sixty-three times as fast. The tasks alone, in a plain loop, took less than three milliseconds.",
               mark=["rail"], notes=[["top", "19 to 63 times as fast", "mint"]]),
             B("So each new thread cost thirty-four to fifty-two microseconds. For a task of one second, that does not matter, but a second cost does.",
               mark=["you"]),
         ]},
        # ---- part 1: no upper limit
        {"part": 1, "title": "Three thousand orders bring three thousand cooks",
         "chips": ["`NoLimitDemo`", "3,000 tasks that wait", "`OutOfMemoryError` at 8,162 threads"],
         "show": ["marta", "you", "c1", "c2", "c3", "c4"] + CROWD,
         "set": WORK,
         "code": {"title": "Output of NoLimitDemo", "lines": ["3,000 tasks arrive, and each", "  task waits for one slow service", "new thread each: 3,000 threads", "  alive at the same time", "", "with 20,000 tasks:", "stopped after 8,162 threads:", "  java.lang.OutOfMemoryError"]},
         "beats": [
             B("At eight in the evening, three thousand orders come together, and each order waits for one slow supplier.",
               mark=["marta"], line=[0, 1]),
             B("With a cook for each order, three thousand cooks stand in your kitchen at the same time.",
               mark=["n4"], line=[2, 3], notes=[["top", "3,000 tasks: 3,000 threads", "danger"]]),
             B("Who says stop? Only the operating system: with twenty thousand orders, the test stopped after eight thousand one hundred sixty-two threads.",
               mark=["n4"], line=[5, 6, 7], notes=[["top", "stopped at 8,162: OutOfMemoryError", "danger"]]),
             B("The test Mac allows eight thousand one hundred ninety-two threads for one process, and the JVM has threads of its own.",
               mark=["you"], notes=[["right", "the limit: 8,192 threads", "plain"]]),
         ]},
        {"part": 1, "title": "A rail puts a limit on the number of cooks",
         "chips": ["A few threads and one queue", "`4 threads, 2,996 tasks in the queue`", "A queue with no limit"],
         "show": KITCHEN + ["c3", "c4"],
         "set": merge(WORK, {"rail": {"orders": ["5", "6", "7", "8", "9", {"n": ""}], "closed": False}, "c3": {"state": "work", "order": "3"}, "c4": {"state": "work", "order": "4"}}),
         "code": {"title": "A fixed pool", "lines": ["ExecutorService pool =", "    Executors.newFixedThreadPool(4);", "// 4 threads, and a queue with no limit", "", "pool of 4: 4 threads alive", "  at the same time,", "  2,996 tasks in the queue"]},
         "beats": [
             B("With the rail, four cooks work, and two thousand nine hundred ninety-six orders hang on the rail.",
               mark=["rail"], line=[4, 5, 6], move=[["wr", "req", 300], ["r1", "req", 1400]],
               notes=[["top", "4 threads, 2,996 tasks waiting", "mint"]]),
             B("In the code, this is a thread pool: a small set of threads and one queue. The rail is the queue, and a ticket is a task.",
               mark=["rail"], notes=[["left", "the rail is the queue", "sand"]]),
             B("Each thread runs a loop: take a task, run it, take the next task. A task that waits costs one entry in the queue, and no thread.",
               mark=["c1", "c2"], move=[["r1", "req", 300], ["r2", "req", 900]]),
             B("One line makes the pool. Executors is a class of the JDK, and its methods make pools.",
               mark=["you"], line=[0, 1]),
             B("The limit: this queue has no limit. With twenty thousand orders, it held nineteen thousand nine hundred ninety-six tasks.",
               mark=["rail"], line=[2], notes=[["right", "19,996 tasks in the queue", "danger"]]),
         ]},
        # ---- part 2: execute and submit
        {"part": 2, "title": "With execute, a failed order is loud",
         "chips": ["`pool.execute(cook)`", "The worker thread ends", "The handler only prints"],
         "show": ["marta", "you", "rail", "c1"],
         "set": {"rail": {"orders": [], "closed": False}, "c1": {"name": "Cook 1", "state": "idle", "order": "", "note": False}, "c2": {"name": "Cook 2", "state": "idle", "order": "", "note": False}},
         "code": {"title": "Output of SwallowDemo", "lines": ["--- execute ---", "cooking on pool-1-thread-1", "Exception in thread", "  \"pool-1-thread-1\"", "  java.lang.IllegalStateException:", "  out of eggs"]},
         "beats": [
             B("The next day, you test a pool with one cook, and Marta sends an order. The cook finds no eggs: does Marta know?",
               mark=["c1"], set={"c1": {"state": "work", "order": "1"}}, move=[["wr", "req", 300], ["r1", "req", 1400]],
               notes=[["left", "a pool of one thread", "plain"]]),
             B("The interface Executor has one method, execute. It promises only that the task runs later, on some thread.",
               mark=["marta"], line=[0]),
             B("With execute, the exception leaves the task and ends the worker thread. The default handler of the thread prints the stack trace.",
               mark=["c1"], line=[2, 3, 4, 5], set={"c1": {"state": "idle", "order": ""}}, move=[["r1", "poison", 300, "back"]],
               notes=[["top", "execute: the stack trace prints", "danger"]]),
             B("That cook goes home, and the pool hires a new cook. So the next order runs on pool one, thread two, in a pool of one.",
               mark=["c2"], add=["c2"], remove=["c1"], notes=[["right", "the next task: thread 2", "plain"]]),
             B("The limit: the default handler only prints. It does not run the task again, and it does not tell the caller.",
               mark=["marta"]),
         ]},
        {"part": 2, "title": "With submit, the failure waits in an envelope",
         "chips": ["`pool.submit(cook)`, then `get()`", "A `Future` keeps the failure", "No line in the output"],
         "show": ["marta", "you", "rail", "c2"],
         "set": {"rail": {"orders": [], "closed": False}, "c2": {"name": "Cook 2", "state": "idle", "order": "", "note": False}},
         "code": {"title": "Output of SwallowDemo", "lines": ["--- submit ---", "cooking on pool-1-thread-2", "submit: nothing printed.", "  isDone=true", "--- get ---", "get() threw ExecutionException,", "  cause: IllegalStateException:", "  out of eggs"]},
         "beats": [
             B("The interface ExecutorService extends Executor. It adds submit, which returns a Future, and the methods that close a pool.",
               voice="The interface executor service extends executor. It adds submit, which returns a future, and the methods that close a pool.",
               mark=["marta"], line=[0]),
             B("A Future is an object that holds the result of a task when the task ends. Think of an envelope.",
               voice="A future is an object that holds the result of a task when the task ends. Think of an envelope.",
               mark=["rail"], notes=[["left", "a Future: an envelope", "sand"]]),
             B("With submit, the same failed order makes no sound. The pool catches the exception, and it puts it in the envelope.",
               mark=["c2"], line=[1, 2, 3], set={"c2": {"state": "work", "order": "2"}}, move=[["r2", "req", 300], ["r2", "poison", 1600, "back"]],
               notes=[["top", "submit: no line in the output", "danger"]]),
             B("Marta learns the truth only when she opens the envelope with get. Get throws an execution exception, with the real exception as its cause.",
               mark=["marta"], line=[4, 5, 6, 7], set={"c2": {"state": "idle", "order": ""}}, move=[["wr", "poison", 300, "back"]],
               notes=[["right", "get() throws the failure", "mint"]]),
             B("So use execute for a task that no code waits for. Use submit only when some code calls get on the result.",
               mark=["marta"], notes=[["left", "submit only with get()", "mint"]]),
         ]},
        # ---- part 3: shutdown and the wait
        {"part": 3, "title": "shutdown() returns before the last dish",
         "chips": ["`pool.shutdown()`", "Order 7 is rejected", "The light goes off too early"],
         "show": KITCHEN,
         "set": merge(WORK, {"rail": {"orders": ["3", "4", "5", "6"], "closed": False}}),
         "code": {"title": "Output of ShutdownDemo", "lines": [" 14 ms  shutdown returned.", "        isTerminated=false", " 29 ms  order 7 rejected", "319 ms  cooked order 2", "320 ms  cooked order 1", "...", "934 ms  cooked order 6"]},
         "beats": [
             B("It is almost midnight. Rosa and Paul still have six orders, and each order takes three hundred milliseconds.",
               mark=["c1", "c2"]),
             B("You call shut down. The rail takes no new order, and the orders on the rail and in the pans go on to their end.",
               voice="You call shut down. The rail takes no new order, and the orders on the rail and in the pans go on to their end.",
               mark=["you"], line=[0, 1], set={"rail": {"closed": True}}, move=[["mr", "kill", 600]], notes=[["right", "shutdown()", "plain"]]),
             B("Marta comes with order seven, and the pool rejects it with a rejected execution exception.",
               mark=["marta"], line=[2], links={"wr": "cut"}, move=[["wr", "req", 300], ["wr", "req", 1400, "back"]],
               notes=[["left", "order 7: rejected", "danger"]]),
             B("Make a guess: can you turn the light off now?",
               mark=["you"]),
             B("No: shut down returned after fourteen milliseconds, before the first dish. The last dish came after nine hundred thirty-four milliseconds.",
               mark=["c1", "c2"], line=[0, 6], set={"rail": {"orders": []}, "c1": {"order": "5"}, "c2": {"order": "6"}},
               move=[["r1", "req", 300], ["r2", "req", 600]], notes=[["top", "returned at 14 ms; last dish at 934 ms", "danger"]]),
         ]},
        {"part": 3, "title": "Wait at the door with awaitTermination",
         "chips": ["`awaitTermination(5, TimeUnit.SECONDS)`", "`isShutdown()` and `isTerminated()`", "A file closed under the tasks"],
         "show": KITCHEN,
         "set": merge(IDLE, {"rail": {"orders": [], "closed": True}}),
         "code": {"title": "Output of ShutdownDemo", "lines": ["925 ms  cooked order 5", "934 ms  cooked order 6", "934 ms  awaitTermination returned", "        true. isTerminated=true"]},
         "beats": [
             B("So first you wait at the door, with a limit. In the code, the wait is a second call: await termination.",
               mark=["you"], line=[2, 3]),
             B("It blocks until all tasks ended, or until five seconds passed. It returns true in the first case, and false in the second.",
               mark=["you"], line=[2, 3], notes=[["top", "awaitTermination: true at 934 ms", "mint"]]),
             B("`isShutdown()` is true directly after `shutdown()`. `isTerminated()` is true only after all tasks and all threads of the pool ended.",
               voice="The method is shut down gives true directly after shut down. The method is terminated gives true only after all tasks and all threads of the pool ended.",
               mark=["c1", "c2"], line=[3]),
             B("With no wait, the next line runs while the tasks still run. In a test, the log file closed first, and all six orders failed: stream closed.",
               mark=["rail"], notes=[["right", "IOException: Stream closed", "danger"]]),
         ]},
        # ---- part 4: shutdownNow
        {"part": 4, "title": "shutdownNow() gives back the orders on the rail",
         "chips": ["`List<Runnable> rest = pool.shutdownNow()`", "Orders 3 to 6 come back", "Orders 1 and 2 are interrupted"],
         "show": KITCHEN,
         "set": merge(WORK, {"rail": {"orders": ["3", "4", "5", "6"], "closed": False}}),
         "code": {"title": "Output of ShutdownDemo now", "lines": ["116 ms  order 2 interrupted", "116 ms  order 1 interrupted", "116 ms  shutdownNow returned 4", "        tasks that never started", "132 ms  order 7 rejected", "133 ms  awaitTermination returned", "        true. isTerminated=true"]},
         "beats": [
             B("On the second evening, the fire alarm rings. After one hundred milliseconds, you call shut down now.",
               mark=["you"], set={"rail": {"closed": True}}, move=[["mr", "kill", 600]], notes=[["right", "shutdownNow() at 100 ms", "plain"]]),
             B("It closes the pool, and the four tickets on the rail come back to your hand as a list. You can log them or run them later.",
               mark=["rail"], line=[2, 3], set={"rail": {"orders": []}},
               move=[["mr", "req", 0, "back"], ["mr", "req", 350, "back"], ["mr", "req", 700, "back"], ["mr", "req", 1050, "back"]],
               notes=[["top", "a list: orders 3, 4, 5 and 6", "mint"]]),
             B("It also interrupts each thread that runs a task. Rosa and Paul wait for a pan, so they hear the shout and stop.",
               mark=["c1", "c2"], line=[0, 1], set={"c1": {"state": "idle", "note": True}, "c2": {"state": "idle", "note": True}},
               move=[["r1", "kill", 300], ["r2", "kill", 300]]),
             B("The pool cooked no order, and it terminated at one hundred thirty-three to one hundred forty-four milliseconds.",
               mark=["you"], line=[5, 6]),
             B("The first three lines come from three threads, so their order changed between the runs.",
               mark=["c1", "c2"], line=[0, 1, 2]),
         ]},
        {"part": 4, "title": "A shout is only a request",
         "chips": ["An interrupt sets a flag", "`sleep` and `take` throw", "A loop that never looks up"],
         "show": KITCHEN,
         "set": merge(WORK, {"rail": {"orders": [], "closed": True}}),
         "beats": [
             B("Does an interrupt stop each task? No, an interrupt is a request: it sets a flag on the thread.",
               mark=["c1"], set={"c1": {"note": True}}, move=[["r1", "kill", 300]], notes=[["top", "an interrupt is only a request", "danger"]]),
             B("A method that waits, such as sleep or take, throws an interrupted exception when the flag is set.",
               mark=["c1"]),
             B("But a cook who never waits and never looks up does not stop. In a test, a task with only arithmetic in a loop kept the pool alive.",
               mark=["c2"], set={"c2": {"note": True}}, move=[["r2", "kill", 300]],
               notes=[["right", "awaitTermination(2 s): false", "danger"]]),
             B("So write each long task to stop on an interrupt.",
               mark=["c1", "c2"]),
         ]},
        # ---- part 5: close each pool
        {"part": 5, "title": "Close each pool with three calls",
         "chips": ["`shutdown`, wait, `shutdownNow`", "A second wait of 5 seconds", "An interrupt during the wait"],
         "show": KITCHEN,
         "set": merge(WORK, {"rail": {"orders": ["3"], "closed": False}}),
         "code": {"title": "From the ExecutorService docs", "lines": ["pool.shutdown();          // 1. no new", "try {", "  if (!pool.awaitTermination(20, SECONDS)) {", "    pool.shutdownNow();     // 3. the rest", "    pool.awaitTermination(5, SECONDS);", "  }", "} catch (InterruptedException e) {", "  pool.shutdownNow(); interrupt(); }"]},
         "beats": [
             B("So you close the kitchen with three calls. First, shut down: the rail takes no new order.",
               mark=["you"], line=[0], set={"rail": {"closed": True}}, move=[["mr", "kill", 400]]),
             B("Second, a wait with a limit of twenty seconds. If the orders do not end, shut down now interrupts the rest, and a second wait gives five seconds more.",
               mark=["you"], line=[2, 3, 4], notes=[["top", "three calls, a wait in the middle", "mint"]]),
             B("You choose the two times. The catch is for a different thread that interrupts your wait.",
               mark=["you"], line=[6, 7]),
             B("Then the code stops the pool, and it sets the interrupt flag again for its caller.",
               mark=["you"], line=[7]),
         ]},
        {"part": 5, "title": "An open pool keeps the program alive",
         "chips": ["`close()`, since JDK 19", "Try-with-resources, or `use`", "No timeout; no daemon threads"],
         "show": KITCHEN,
         "set": merge(IDLE, {"rail": {"orders": [], "closed": False}}),
         "code": {"title": "ThreadPerTaskDemo.java", "lines": ["try (ExecutorService pool =", "    Executors.newFixedThreadPool(4)) {", "  for (int i = 0; i < tasks; i++)", "    pool.execute(ThreadPerTaskDemo::task);", "}   // close() waits for all tasks"]},
         "beats": [
             B("With no time limit, use close. It calls shut down, and then it waits until all tasks ended.",
               mark=["you"], line=[0, 1, 4]),
             B("Executor service has close since JDK nineteen, so a pool works in try with resources, and in the Kotlin function use.",
               mark=["you"], line=[0, 4]),
             B("But close has no timeout. If one dish never ends, you never go home.",
               mark=["c1"], notes=[["top", "close() has no timeout", "danger"]]),
             B("And what if you close nothing? You go home, and Rosa and Paul wait at an empty rail for the next order.",
               mark=["c1", "c2"], remove=["you"]),
             B("The threads of a fixed pool are not daemon threads, and the JVM waits for each such thread. In a test, the JVM was still alive after twelve seconds.",
               mark=["rail"], notes=[["top", "12 s later: the JVM is alive", "danger"]]),
         ]},
        # ---- part 6: inside a pool
        {"part": 6, "title": "Each cook runs one loop at the rail",
         "chips": ["`queue.take()`", "One red ticket for each cook", "One ticket for four cooks"],
         "show": KITCHEN,
         "set": merge(WORK, {"rail": {"orders": ["3"], "closed": False}}),
         "code": {"title": "The worker loop", "lines": ["while (true) {", "  Runnable task = queue.take();", "  // waits while the queue is empty", "  if (task == POISON) return;", "  // shutdown: this worker ends", "  task.run();", "}"]},
         "beats": [
             B("Inside, a fixed pool is one queue and worker threads that run the same loop: take a ticket, cook, take the next ticket.",
               mark=["c1", "c2"], line=[0, 1, 5], move=[["r1", "req", 300], ["r2", "req", 900]]),
             B("Execute puts a task into a blocking queue. An idle cook waits in take while the rail is empty.",
               mark=["rail"], line=[1, 2]),
             B("To close, you hang one red ticket for each cook, behind all real orders. A cook who takes it goes home. That is a poison pill.",
               voice="To close, you hang one red ticket for each cook, behind all real orders. A cook who takes it goes home: a poison pill.",
               mark=["rail"], line=[3, 4], set={"rail": {"orders": ["3", {"kind": "stop"}, {"kind": "stop"}]}},
               move=[["mr", "kill", 400], ["mr", "kill", 1000]], notes=[["right", "a red ticket: a poison pill", "sand"]]),
             B("Is one ticket for each cook necessary? Yes: in a test, four workers got one pill, and three workers still waited in take.",
               mark=["c2"], notes=[["top", "1 pill, 4 workers: 3 still wait", "danger"]]),
         ]},
        {"part": 6, "title": "An order behind the red tickets never gets a cook",
         "chips": ["`execute` checks, then adds", "A late task behind the pills", "No error for the caller"],
         "show": KITCHEN,
         "set": merge(WORK, {"rail": {"orders": ["3", {"kind": "stop"}, {"kind": "stop"}], "closed": False}}),
         "beats": [
             B("One race is left. Marta looks at the rail, and she sees an open rail.",
               mark=["marta"], move=[["wr", "req", 300]]),
             B("Then you close it and hang the red tickets. Then Marta hangs order seven behind them.",
               mark=["marta"], set={"rail": {"orders": [{"kind": "stop"}, {"kind": "stop"}, {"n": "7", "kind": "late"}]}, "c1": {"order": "3"}, "c2": {"state": "idle", "order": ""}},
               move=[["mr", "kill", 300], ["wr", "req", 1400]], notes=[["left", "a check, then an add", "plain"]]),
             B("No cook takes it, and no error comes. In a test, three tasks ran, all four workers ended, and the late task stayed in the queue.",
               mark=["rail"], set={"rail": {"orders": [{"n": "7", "kind": "late"}]}, "c1": {"state": "idle", "order": ""}},
               notes=[["top", "the late task never runs", "danger"]]),
             B("The fix is one lock for execute and shut down. Then the check and the add are one step: a task goes in before the pills, or the pool rejects it.",
               mark=["rail"], notes=[["right", "one lock: no gap", "mint"]]),
         ]},
        # ---- the return
        {"part": 6, "title": "At midnight, the light is off and no order is lost",
         "chips": ["A pool, not a thread for each task", "`shutdown`, wait, `shutdownNow`", "A pool that nobody closes"],
         "show": KITCHEN,
         "set": merge(WORK, {"rail": {"orders": ["3", "4"], "closed": False}}),
         "beats": [
             B("The next night, Rosa and Paul cook from the rail, and you close the kitchen with three calls.",
               mark=["c1", "c2"], set={"rail": {"closed": True}}, move=[["r1", "req", 300], ["r2", "req", 900], ["mr", "kill", 1500]]),
             B("At midnight, the light is off. Each order was cooked, or the pool rejected it.",
               mark=["you"], set={"rail": {"orders": []}, "c1": {"state": "idle", "order": ""}, "c2": {"state": "idle", "order": ""}},
               notes=[["top", "each task ran, or was rejected", "mint"]]),
             B("In your code, look for each pool that nobody closes, and for each submit with no get.",
               mark=["you"], notes=[["left", "a pool with no shutdown?", "sand"], ["right", "a submit with no get()?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/exec-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
