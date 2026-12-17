#!/usr/bin/env python3
"""The story video of cap1-02, "Run it on a pool you can reason about": writes content/story/cap1-02.json
(rules: brief/STORY.md).

The plan:
- The place: the pay hall of your bank at noon on payday. Clerks stand at counters, people wait on chairs, and a
  board hangs on the wall.
- The people: Willa (she waits for her pay, because her son needs winter shoes) and Fritz (he stands at the door and
  decides who comes in); you planned the hall.
- The stake: people go home with no money, or wait until the night, or sit on a chair when the hall closes and are
  forgotten.
- The steps of the idea: size the pool from the rate and the measured time (part 1); a reason for each argument of
  the pool (part 2); a sum of locked reads mixes two moments (part 3); one volatile write publishes the snapshot
  (part 4); stop the pool and lose no transfer (part 5); a stuck pool in a thread dump (part 6).
- The first fix that fails: a plan from a guessed time (5 ms, not 6.2 ms); chairs for all (a queue with no limit);
  a count from drawer to drawer (a torn sum); the light off at closing time (shutdownNow alone).
- The turn: the measured time, a reason for each argument, hands up for one moment (all locks in id order), one
  sheet on the wall (a volatile field), a stop in two phases, and a task that does not wait for its own pool.
- The real thing: PoolPlan and ArrivalDemo (815 refused), the ThreadPoolExecutor constructor and BurstDemo (88 and
  212), TornSnapshotDemo (6,059 of 6,476), SnapshotCostDemo, ShutdownDemo (992 lost, then none), PoolHangDemo and
  jcmd Thread.print.
- The cost or the limit: a snapshot stops all transfers while it holds the locks (78 to 85 ms for 500,000
  accounts); CallerRunsPolicy blocks the thread that accepts requests; a thread dump shows no deadlock line here.
- The return: Willa has her money. In your code, look for a pool with a number that nobody measured.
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


BASE = ["fritz", "desks", "chairs", "willa", "board"]

STORY = {
    "slug": "cap1-02", "lesson": "cap1-02", "section": 0,
    "title": "Eight counters, eighty chairs: run the ledger on a pool you can reason about",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in " ".join(__doc__.split("The plan:")[1].split("\n  ")).strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric pay hall: eight clerks at counters in the middle, a room with chairs at the back, Fritz at the "
           "door, Willa who waits for her pay, and a board on the wall.",
    "legend": [["a payment", "req"], ["refused or lost", "kill"], ["a look", "ping"], ["money", "back"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "fritz": {"kind": "Person", "at": [-13, 0], "name": "Fritz",
                  "opts": {"shirt": "blue", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "right"}},
        "desks": {"kind": "ClerkRow", "at": [0, 0], "name": "Counters", "opts": {"n": 8}},
        "chairs": {"kind": "ChairRoom", "at": [-1, 12], "name": "Chairs", "tag": "over", "opts": {"n": 8}},
        "willa": {"kind": "Person", "at": [13, 0], "name": "Willa",
                  "opts": {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "board": {"kind": "WallBoard", "at": [-2, -11], "name": "Wall board", "opts": {"rows": ["8", "80"]}},
        # added for the deeper steps
        "watch": {"kind": "Stopwatch", "at": [-9, 5], "name": "Watch", "opts": {"value": 0.3}},
        "dump": {"kind": "NoteCard", "at": [-2, -11], "name": "Thread dump",
                 "opts": {"title": "ledger-0", "rows": ["WAITING", "FutureTask", "line 34"], "mark": "bad"}},
    },
    "links": {
        "fd": ["fritz", "desks", {"variant": "dashed"}], "cd": ["chairs", "desks"], "dw": ["desks", "willa"],
        "bd": ["board", "desks", {"variant": "dashed"}], "wd": ["watch", "desks", {"variant": "dashed"}],
        "td": ["dump", "desks", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: size the pool
        {"part": 0, "title": "Payday at noon, and Willa waits for her pay",
         "chips": ["A journal write of 5 ms", "The thread waits for the disk", "A plan from a guess"],
         "show": BASE,
         "beats": [
             B("It is payday at noon in the pay hall of your bank. Willa waits for her money, because her son has no winter shoes.",
               mark=["willa"]),
             B("Clerks stand at counters, people wait on chairs, and Fritz decides at the door who comes in.",
               mark=["desks", "chairs", "fritz"], move=[["cd", "req", 300]]),
             B("In the code, the hall is the ledger service. A counter is a thread of a pool, and the chairs are its queue.",
               mark=["desks"], notes=[["low", "counters: threads, chairs: queue", "sand"]]),
             B("The ledger writes each transfer to a journal before it changes a balance. A journal is a log on disk that is still there after a crash.",
               mark=["desks"]),
             B("The plan says that one write takes five milliseconds, and the thread waits for the disk during that time.",
               mark=["desks"], notes=[["right", "one write: 5 ms", "plain"]]),
         ]},
        {"part": 0, "title": "Eight counters and eighty chairs, on paper",
         "chips": ["`PoolPlan.fromLittlesLaw`", "Rate × time", "A queue with a limit"],
         "show": BASE,
         "beats": [
             B("At noon, transfers arrive at one thousand six hundred a second. How many counters do you need?",
               mark=["willa"]),
             B("Little's law gives the answer. The requests inside a system are the arrival rate times the time that one request stays inside.",
               mark=["desks"], notes=[["low", "inside = rate × time", "sand"]]),
             B("One thousand six hundred a second, times five milliseconds, is eight transfers on a thread at the same moment.",
               mark=["desks"], notes=[["left", "1,600 × 0.005 s = 8", "plain"]]),
             B("For the queue, take the longest wait that you accept: fifty milliseconds. That gives eighty places.",
               mark=["chairs"], notes=[["right", "1,600 × 0.050 s = 80", "plain"]]),
             B("The lab class PoolPlan does this arithmetic in whole nanoseconds, and rounds up.",
               mark=["board"]),
         ]},
        {"part": 0, "title": "Each payment takes longer, and people go home",
         "chips": ["`ArrivalDemo`", "6.2 ms on a thread", "815 of 4,800 refused"],
         "show": BASE + ["watch"],
         "code": {"title": "Output of ArrivalDemo", "lines": [
             "8 threads, queue of 80:",
             "  accepted 3,985, refused 815,",
             "  in the queue at the end 80",
             "time on a thread 6.2 ms,",
             "longest wait in the queue 67 ms"]},
         "beats": [
             B("Is the plan correct? A demo sends one thousand six hundred transfers a second for three seconds, to eight threads and eighty places.",
               mark=["desks"], move=[["cd", "req", 0], ["cd", "req", 500]]),
             B("Make a guess: how many of the four thousand eight hundred transfers does the pool refuse?",
               mark=["fritz"]),
             B("The chairs fill, and Fritz sends people away. The pool refused eight hundred fifteen transfers.",
               mark=["fritz", "chairs"], set={"chairs": {"n": 20, "standing": 3}}, move=[["fd", "kill", 0, "back"]],
               line=[1], notes=[["right", "815 refused", "danger"]]),
             B("Each payment took a little longer than the plan: a task held its thread for six point two milliseconds, not five.",
               mark=["watch"], line=[3], set={"watch": {"value": 0.6}}, notes=[["left", "6.2 ms, not 5 ms", "danger"]]),
             B("Eight threads then finish about one thousand two hundred ninety transfers a second, and one thousand six hundred arrive.",
               mark=["desks"]),
             B("The law is correct, and its input was a guess. With the measured time, the plan needs ten threads and some spare room.",
               mark=["board"], set={"board": {"rows": ["11", "80"]}}),
             B("With eleven threads, three runs refused no transfer, and the longest wait was one to two milliseconds.",
               mark=["chairs"], set={"chairs": {"n": 2, "standing": 0}}, notes=[["right", "11 threads: 0 refused", "mint"]]),
         ]},
        {"part": 0, "title": "Chairs for all, and people wait until night",
         "chips": ["A queue with no limit", "Nothing refused", "A wait that grows"],
         "show": BASE + ["watch"],
         "set": {"board": {"rows": ["8", "no lim"]}},
         "beats": [
             B("Why not chairs for all? With eight threads and a queue with no limit, the pool refused nothing.",
               mark=["chairs"], set={"chairs": {"n": 20}}),
             B("But after three seconds, eight hundred seventy-three to nine hundred eleven transfers were in the queue. The last ones waited more than seven hundred thirty milliseconds.",
               mark=["chairs"], set={"watch": {"value": 0.9}}, notes=[["left", "873 to 911 in the queue", "danger"], ["left", "736 to 776 ms wait", "danger"]]),
             B("That wait grows for as long as the load stays. So the queue needs its limit too.",
               mark=["watch"]),
             B("And the journal has a limit. The smallest limit decides, so more threads than the disk can serve give no speed.",
               mark=["desks"], notes=[["low", "the smallest limit decides", "sand"]]),
         ]},
        # ---- part 1: the arguments of the pool
        {"part": 1, "title": "A reason for each argument of the pool",
         "chips": ["`new ThreadPoolExecutor(...)`", "Core = max, a fixed queue", "A one-line pool hides choices"],
         "show": BASE,
         "code": {"title": "LedgerService.java", "lines": [
             "new ThreadPoolExecutor(",
             "  plan.threads(), plan.threads(), // 1",
             "  0, TimeUnit.MILLISECONDS,",
             "  new ArrayBlockingQueue<>(",
             "      plan.queueCapacity()),      // 2",
             "  Thread.ofPlatform()",
             "      .name(\"ledger-\", 0).factory(), // 3",
             "  rejections);                    // 4"]},
         "beats": [
             B("A one-line fixed pool hides three choices. Its queue has no limit, its threads have plain numbers for names, and it never refuses a task.",
               mark=["desks"]),
             B("So you use the long constructor of ThreadPoolExecutor, with a reason for each argument.",
               voice="So you use the long constructor of the thread pool executor, with a reason for each argument.",
               mark=["desks"], line=[0]),
             B("One: the core size and the maximum size are equal. A pool adds a thread above the core size only when the queue is full.",
               mark=["desks"], line=[1], notes=[["left", "1: core = max", "plain"]]),
             B("Two: an ArrayBlockingQueue has a fixed capacity, so the wait in the queue has a limit.",
               voice="Two: the array queue has a fixed capacity, so the wait in the queue has a limit.",
               mark=["chairs"], line=[3, 4], notes=[["left", "1: core = max", "plain"], ["left", "2: a fixed queue", "plain"]]),
             B("Three: the thread factory names the threads ledger zero, ledger one and up. Each counter has a name, so you find it later.",
               mark=["desks"], line=[5, 6], notes=[["right", "3: ledger-0, ledger-1", "plain"]]),
             B("Four: the handler decides what to do with a transfer when each thread is busy and the queue is full.",
               mark=["fritz"], line=[7], notes=[["right", "3: ledger-0, ledger-1", "plain"], ["right", "4: the handler", "plain"]]),
         ]},
        {"part": 1, "title": "Fritz says no at once, and makes a mark",
         "chips": ["A counting abort policy", "`CallerRunsPolicy`", "A drop with no signal"],
         "show": BASE,
         "set": {"chairs": {"n": 20}},
         "code": {"title": "Output of BurstDemo", "lines": [
             "counting abort: accepted 88,",
             "  rejected 212, run by the submitter 0",
             "  submitting took 1 ms",
             "CallerRunsPolicy: accepted 300,",
             "  rejected 0, run by the submitter 25",
             "  submitting took 170 ms"]},
         "beats": [
             B("What does Fritz do when the last chair is taken? A bank cannot lose a transfer in silence, so the two discard policies are out.",
               mark=["fritz"]),
             B("A demo sends a burst of three hundred transfers.", mark=["desks"], move=[["fd", "req", 0], ["fd", "req", 300]]),
             B("Fritz can help at a counter himself. With CallerRunsPolicy, nothing was refused, but the thread that submits did twenty-five journal writes.",
               voice="Fritz can help at a counter himself. With the caller runs policy, nothing was refused, but the thread that submits did twenty-five journal writes.",
               mark=["fritz"], line=[3, 4], move=[["fd", "req", 0]]),
             B("It was busy for one hundred seventy milliseconds, and served no other client. That is good for a batch job, and bad for a request thread.",
               mark=["fritz"], line=[5], notes=[["left", "CallerRuns: 170 ms busy", "sand"]]),
             B("Or Fritz says it at once: come back later. The pool accepted eighty-eight: eight for the threads and eighty for the queue.",
               mark=["fritz", "chairs"], line=[0], move=[["fd", "kill", 0, "back"]]),
             B("The two hundred twelve others got an exception, and all three hundred calls returned in one millisecond.",
               mark=["fritz"], line=[1, 2], notes=[["right", "88 in, 212 out, 1 ms", "mint"]]),
             B("The lab handler counts the rejection, and then throws. A count that grows tells the operators that the plan is too small.",
               mark=["board"], set={"board": {"rows": ["no:", "212"]}}),
         ]},
        # ---- part 2: a torn sum
        {"part": 2, "title": "A count drawer by drawer gives a wrong sum",
         "chips": ["One lock for each read", "Two moments in one sum", "6,059 of 6,476 torn"],
         "show": BASE,
         "set": {"chairs": {"n": 12}, "board": {"rows": ["sum", "50,000"]}},
         "code": {"title": "Output of TornSnapshotDemo", "lines": [
             "one account at a time:",
             "  6,476 snapshots, 6,059 torn",
             "  (worst off by 7,625 cents)",
             "every lock held:",
             "  293,087 snapshots, 0 torn"]},
         "beats": [
             B("The app of the bank shows all balances, and rule one says that their sum does not change.",
               mark=["board"]),
             B("You walk from counter to counter, and you add. Each read holds the lock of that account, so each read is safe.",
               mark=["desks"], move=[["bd", "ping", 0]]),
             B("Fifty accounts hold one thousand cents each, and you read account three: one thousand. Then a transfer moves three hundred cents from account forty to account three.",
               mark=["desks"], move=[["dw", "back", 0]]),
             B("Then you read account forty: seven hundred cents. Your sum is forty-nine thousand seven hundred, and the ledger never held that amount.",
               mark=["board"], set={"board": {"rows": ["sum", "49,700"], "torn": True}}, notes=[["left", "49,700: never true", "danger"]]),
             B("A sum of this kind is torn: it mixes two moments. A panorama photo has the same fault, when a person walks during the sweep.",
               mark=["board"], notes=[["low", "a torn sum", "sand"]]),
             B("In a demo, four threads moved money while a reader added. Six thousand fifty-nine of six thousand four hundred seventy-six sums were wrong.",
               mark=["board"], line=[0, 1, 2], notes=[["right", "86 to 95 of 100 torn", "danger"]]),
         ]},
        {"part": 2, "title": "Hands up: for one moment, no coin moves",
         "chips": ["`snapshot()`", "All locks, in id order", "Transfers wait for the count"],
         "show": BASE,
         "set": {"chairs": {"n": 12}},
         "code": {"title": "Ledger.java, snapshot", "lines": [
             "for (Account a : inLockOrder)",
             "  a.lock().lock();        // 1. all locks",
             "try {",
             "  // 2. copy each balance, add the total",
             "  var s = new BalanceSnapshot(",
             "      copy, total, ++version);  // 3.",
             "  latest = s;  return s;",
             "} finally { /* 4. unlock, reversed */ }"]},
         "beats": [
             B("So you call: hands up, all of you! For one moment no coin moves, and you count.",
               mark=["desks"], set={"desks": {"idle": True}, "board": {"rows": ["sum", "50,000"], "torn": False}}),
             B("In the code, the snapshot takes the lock of each account, in id order. That is the order of apply, so a snapshot and a transfer cannot deadlock.",
               mark=["desks"], line=[0, 1]),
             B("With all locks held, no transfer can move money. So the copy is the state of one moment.",
               mark=["board"], line=[3]),
             B("BalanceSnapshot is a record that no code can change, and it carries a version number.",
               voice="The balance snapshot is a record that no code can change, and it carries a version number.",
               mark=["board"], line=[4, 5]),
             B("Three runs gave no torn sum. The price: the reader counted with no pause, so the transfers took two hundred forty-two milliseconds, not seventy-nine.",
               mark=["board"], notes=[["right", "0 torn", "mint"], ["right", "transfers: 242 ms, not 79", "danger"]]),
         ]},
        # ---- part 3: publish with volatile
        {"part": 3, "title": "Count from time to time, and hang one sheet",
         "chips": ["`private volatile BalanceSnapshot latest`", "One volatile read, no lock", "A snapshot of 500,000 accounts"],
         "show": BASE,
         "set": {"chairs": {"n": 12}, "board": {"rows": ["no. 7", "50,000"]}},
         "code": {"title": "SnapshotCostDemo, and Ledger.java", "lines": [
             "     50 accounts:      1.5 microseconds",
             "  5,000 accounts:    181.1 microseconds",
             "500,000 accounts: 82,183.1 microseconds",
             "",
             "private volatile BalanceSnapshot latest;",
             "BalanceSnapshot latestSnapshot() {",
             "  return latest;  // no lock",
             "}"]},
         "beats": [
             B("Now each person in the hall asks for the sum. Must all hands go up each time?",
               mark=["willa", "chairs"], set={"desks": {"idle": True}}),
             B("A snapshot stops all transfers while it holds the locks. For fifty accounts, it held them for one and a half microseconds.",
               mark=["desks"], line=[0]),
             B("For five hundred thousand accounts, it held them for seventy-eight to eighty-five milliseconds, and each transfer waits that long.",
               mark=["desks"], line=[2], notes=[["left", "500,000 accounts: 82 ms", "danger"]]),
             B("So a reader does not take its own snapshot. One job counts from time to time, and hangs one sheet on the wall.",
               mark=["board"], set={"desks": {"idle": False}, "board": {"rows": ["!no. 8", "50,000"]}}),
             B("In the code, the sheet is the field latest, and it is volatile. A reader does one volatile read, and takes no lock.",
               mark=["board"], line=[4, 5, 6]),
             B("A reader gets all of version seven or all of version eight, and never a mix.",
               mark=["willa", "board"], move=[["bd", "ping", 0]], notes=[["right", "version 7 or 8, no mix", "mint"]]),
         ]},
        {"part": 3, "title": "Each shared field has a named link",
         "chips": ["A lock, `volatile`, `final`", "A happens-before link", "An old sheet for ever"],
         "show": BASE,
         "set": {"chairs": {"n": 12}, "board": {"rows": ["no. 8", "50,000"]}},
         "code": {"title": "The link to each reader", "lines": [
             "balance     its own lock",
             "            release, then the next lock",
             "version     all account locks",
             "            release, then the next lock",
             "latest      volatile",
             "            the write, then a later read",
             "snapshot    final fields",
             "            the end of the constructor"]},
         "beats": [
             B("Why is that safe? Each write to shared data needs a named happens-before link to each read.",
               mark=["board"]),
             B("A balance and the version number have locks. The release of a lock gives the link to the next thread that takes it.",
               mark=["desks"], line=[0, 1, 2, 3]),
             B("The field latest needs volatile. In an earlier demo, a thread that read a plain field still waited three seconds after the write.",
               mark=["fritz"], line=[4, 5], notes=[["left", "plain field: 3 s, no news", "danger"]]),
             B("With a volatile field, it got the object in three runs of three.",
               mark=["board"], line=[4, 5], notes=[["right", "volatile: 3 of 3", "mint"]]),
             B("The fields of the snapshot are final, and Map dot copyOf gives a map that no code can change. A reader that gets the reference sees a complete record.",
               mark=["board"], line=[6, 7]),
         ]},
        # ---- part 4: shutdown
        {"part": 4, "title": "Last month, the light went off on full chairs",
         "chips": ["`shutdownNow()` alone", "The queue comes back as a list", "992 transfers lost"],
         "show": BASE,
         "set": {"chairs": {"n": 20}, "board": {"rows": ["closed"]}},
         "beats": [
             B("The hall closes, and Willa still sits on a chair with her slip.",
               mark=["willa", "chairs"]),
             B("Last month, Fritz just turned off the light. In the code, a new version goes live, and the old pool stops with shutdownNow alone.",
               voice="Last month, Fritz just turned off the light. In the code, a new version goes live, and the old pool stops with shutdown now alone.",
               mark=["fritz"], set={"chairs": {"red": 20}}, move=[["cd", "kill", 0]]),
             B("It interrupts the tasks in progress, and it returns the queue as a list. The demo dropped that list.",
               mark=["desks"]),
             B("Of one thousand accepted transfers, nine hundred ninety-two were lost, with no result and no record.",
               mark=["chairs"], notes=[["left", "lost 992 of 1,000", "danger"]]),
             B("A caller that waits in get on one of them waits with no end.",
               mark=["willa"]),
         ]},
        {"part": 4, "title": "Lock the door, wait, then hand back each slip",
         "chips": ["`shutdown()`, then `shutdownNow()`", "`cancel(false)` on each task", "A caller that waits for ever"],
         "show": BASE,
         "set": {"chairs": {"n": 20}, "board": {"rows": ["closed"]}},
         "code": {"title": "LedgerService.java, shutdown", "lines": [
             "pool.shutdown();          // 1. no new",
             "if (pool.awaitTermination(grace...))",
             "  return report(true);    // 2. all done",
             "for (Runnable r : pool.shutdownNow()) {",
             "  var task = (TransferTask) r;  // 3.",
             "  task.cancel(false);",
             "  neverStarted.add(task.transfer()); }",
             "return report(false, neverStarted); // 4."]},
         "beats": [
             B("Today, Fritz locks the door first, so nobody new comes in. The counters work on until the bell.",
               mark=["fritz", "desks"], set={"chairs": {"n": 6}}, move=[["cd", "req", 0]]),
             B("In the code, shutdown refuses new transfers, and the queue still runs. Then awaitTermination waits for the grace period.",
               voice="In the code, shutdown refuses new transfers, and the queue still runs. Then await termination waits for the grace period.",
               mark=["desks"], line=[0, 1, 2]),
             B("After the bell, each person who still waits gets the slip back, and a word: tomorrow.",
               mark=["chairs", "willa"]),
             B("shutdownNow interrupts the tasks in progress and returns the queue. cancel of false completes each future, so a caller in get wakes.",
               voice="Shutdown now interrupts the tasks in progress and returns the queue. Cancel of false completes each future, so a caller in get wakes.",
               mark=["chairs"], line=[3, 4, 5]),
             B("The report carries the transfers that did not start, so the caller logs them or sends them again.",
               mark=["board"], line=[6, 7]),
             B("This works because each task writes the journal first and changes the balances second. An interrupt in the journal write ends the task before a balance changes.",
               mark=["desks"]),
             B("With a grace period of one hundred milliseconds, three runs handed back more than eight hundred sixty transfers, and lost none.",
               mark=["chairs"], notes=[["right", "two phases: lost 0", "mint"]]),
             B("With a grace period of five seconds, all one thousand transfers were applied.",
               mark=["desks"], notes=[["right", "two phases: lost 0", "mint"], ["right", "5 s: all 1,000 applied", "mint"]]),
         ]},
        # ---- part 5: a stuck pool
        {"part": 5, "title": "Two clerks wait for papers on the chairs",
         "chips": ["A task submits a task", "Two threads, three statements", "Nothing completes"],
         "show": BASE,
         "set": {"desks": {"n": 2}, "chairs": {"n": 3}, "board": {"rows": ["done: 0"]}},
         "beats": [
             B("One day, only two counters are open, and the hall stands still. The bug passes each test with a small batch.",
               mark=["desks"], set={"desks": {"idle": True}}),
             B("A statement job runs on the ledger pool. Each statement task asks the same pool for a balance, and waits.",
               mark=["desks"]),
             B("The first two statements take the two threads. Each one submits a lookup, and the lookups go to the queue behind the third statement.",
               mark=["chairs"], move=[["cd", "ping", 0, "back"]]),
             B("Each clerk waits for a paper, and the papers sit on the chairs and wait for a clerk. After four seconds, nothing was complete.",
               mark=["desks", "chairs"], notes=[["left", "active=2, queued=3", "danger"]]),
         ]},
        {"part": 5, "title": "Read the name, the state and the frame",
         "chips": ["`jcmd <pid> Thread.print -l`", "`WAITING (parking)`", "No deadlock line"],
         "show": ["fritz", "desks", "chairs", "willa", "dump"],
         "set": {"desks": {"n": 2, "idle": True}, "chairs": {"n": 3}},
         "code": {"title": "jcmd Thread.print, cut down", "lines": [
             "\"ledger-0\" #22 ... waiting on condition",
             "  java.lang.Thread.State: WAITING (parking)",
             "  - parking to wait for <0x...>",
             "      (a java.util.concurrent.FutureTask)",
             "  at FutureTask.get(FutureTask.java:192)",
             "  at PoolHangDemo.statement(",
             "      PoolHangDemo.java:34)",
             "  at ThreadPoolExecutor.runWorker(...)"]},
         "beats": [
             B("In the code, the tool jcmd comes with the JDK. Thread dot print prints a thread dump: the name, the state and the stack of each thread.",
               mark=["dump"], move=[["td", "ping", 0]]),
             B("The name ledger zero says that this is a thread of the ledger pool. Its state says that it waits with no time limit.",
               mark=["dump"], line=[0, 1]),
             B("The line parking to wait for names the object: a FutureTask.",
               voice="The line parking to wait for names the object: a future task.",
               mark=["dump"], line=[2, 3]),
             B("The frames go from the newest call down. FutureTask dot get has its caller in statement, at line thirty-four, and a pool task made the call.",
               voice="The frames go from the newest call down. Future task get has its caller in statement, at line thirty-four, and a pool task made the call.",
               mark=["dump"], line=[4, 5, 6, 7]),
             B("The dump had no line that says found one Java-level deadlock. No thread holds a lock that a second thread waits for.",
               mark=["dump"]),
             B("The name of this fault is thread starvation deadlock. The fix: a task of a pool with a limit does not wait for a task of the same pool.",
               mark=["desks"], notes=[["low", "thread starvation deadlock", "danger"]]),
             B("With the statement that reads the balance itself, the demo printed completed equals three.",
               mark=["desks"], set={"desks": {"idle": False}}, notes=[["right", "inline: completed=3", "mint"]]),
         ]},
        # ---- the return
        {"part": 5, "title": "Willa has her money, and the shoes are brown",
         "chips": ["A measured plan", "A reason for each argument", "A number nobody measured"],
         "show": BASE,
         "set": {"chairs": {"n": 4}, "board": {"rows": ["11", "80"]}},
         "beats": [
             B("Willa has her money, and the shoes are brown.",
               mark=["willa"], move=[["dw", "back", 0]]),
             B("The counters come from a measured time, and the chairs have a limit. Fritz says no at once, and counts it.",
               mark=["desks", "chairs", "fritz"]),
             B("In your code, look for each pool with a number that nobody measured.",
               mark=["desks"], notes=[["low", "who measured this number?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/cap1-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
