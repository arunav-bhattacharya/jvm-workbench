#!/usr/bin/env python3
"""The story video of jmm-02, "Happens-before, the rules that matter": writes content/story/jmm-02.json (rules: brief/STORY.md).

The plan:
- The place: the children's ward of a hospital, in the evening. The day nurse goes home, and the night nurse comes.
- The people: Wendy (the day nurse, a thread that writes), Victor (the night nurse, a thread that reads) and Jill (a
  student, a worker thread that Victor starts).
- The stake: a child has a fever. Wendy writes a new dose, and Victor still gives the old dose.
- The steps of the idea: happens-before as a promise about a read, program order and the link of release and acquire,
  the chain and the data race; only the same lock or the same volatile field links two threads; start() and join()
  link a thread to its parent, and sleep() links nothing; one link carries each write that came before it; the ready
  links of java.util.concurrent (the five parts of the lesson, in order).
- The first fix that fails: a cabinet with a lock for each nurse (two locks, no link); then a coffee break (a sleep) in
  place of a meeting (join); then the lamp (the flag) before the sheets.
- The turn: one cabinet and one key for the two nurses; wait for Jill with join(); the sheets first and the lamp last;
  a bell (a CountDownLatch) in place of a lamp that Victor stares at.
- The real thing: LockScopeDemo, SleepIsNotJoinDemo, PiggybackDemo and the latch, in code panels, with the measured
  results of the test Mac.
- The cost or the limit: a test that passes proves nothing, because a data race can hide; a loop on a flag of your own
  uses a full core; a write after the release has no link.
- The return: the next evening, the child sleeps. In your code, look for each field that two threads share, and name
  the link between the write and the read.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/jmm-02.json").read_text())["stage"]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


THINGS = dict(ST["things"])
SLOTS = dict(ST["slots"])
SLOTS.update({"low2": {"wide": [0, 158]}})

STORY = {
    "slug": "jmm-02", "lesson": "jmm-02", "section": 0,
    "title": "A new dose at night: the links that make a thread see a write",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"],
    "alt": ST["alt"],
    "legend": ST["legend"],
    "view": ST["view"],
    "slots": SLOTS,
    "things": THINGS,
    "links": ST["links"],
    "steps": [
        # ---- part 0: happens-before is a promise about a read
        {"part": 0, "title": "Wendy writes a new dose, and Victor gives the old",
         "chips": ["Two nurses, one dose", "A write, then a read", "The old dose, with no error"],
         "show": ["wendy", "victor", "bed0"],
         "set": {"bed0": {"bad": True}, "wendy": {"note": ""}, "victor": {"note": ""}},
         "beats": [
             B("It is evening in the children's ward of your hospital. Wendy, the day nurse, goes home, and Victor comes for the night.",
               mark=["wendy", "victor"]),
             B("A child has a fever. Wendy writes a new dose on her sheet before she leaves.",
               mark=["wendy"], set={"wendy": {"note": "new"}}, move=[["wv", "write", 1200]],
               notes=[["left", "the new dose", "plain"]]),
             B("Later, Victor reads the dose on his sheet. He reads the old dose.",
               mark=["victor"], set={"victor": {"note": "old"}}, move=[["vb", "kill", 600]],
               notes=[["right", "the old dose", "danger"]]),
             B("Her write came first, and his read came later. Why did he not see the new dose?",
               mark=["bed0"]),
         ]},
        {"part": 0, "title": "The clock gives no promise",
         "chips": ["`StopFlagDemo`", "A plain field, two threads", "3 seconds, still the old value"],
         "show": ["wendy", "victor", "bed0"],
         "set": {"bed0": {"bad": True}, "wendy": {"note": "new"}, "victor": {"note": "old"}},
         "code": {"title": "StopFlagDemo", "lines": ["static boolean stop;   // a plain field", "", "// the worker", "while (!stop) { work(); }", "", "// main, later", "stop = true;", "// 3 s later: the worker still runs"]},
         "beats": [
             B("In the code, each nurse is a thread, and the dose is a plain field. The two threads share the field.",
               mark=["wendy", "victor"], line=[0], notes=[["low", "a nurse is a thread", "sand"]]),
             B("A real test shows the same problem. The main thread writes a stop flag, and a worker reads it in a loop.",
               mark=["wendy"], line=[3, 6]),
             B("Three seconds after the write, the worker still read the old value.",
               mark=["victor"], line=[7], move=[["vb", "kill", 300]], notes=[["low", "3 s later: the old value", "danger"]]),
             B("So the order on the clock is not sufficient. A read needs a link to the write.",
               mark=["wendy", "victor"], notes=[["low", "the clock gives no promise", "plain"]]),
         ]},
        {"part": 0, "title": "Happens-before is a chain with one link",
         "chips": ["Program order, then a link", "Release, then acquire", "No link: a data race"],
         "show": ["wendy", "victor", "cab"],
         "set": {"wendy": {"note": "new"}, "victor": {"note": ""}},
         "code": {"title": "The chain", "lines": ["T1: balance = 12_000;   // a write", "T1: release", "    |  the link", "T2: acquire", "T2: read balance        // sees 12,000"]},
         "beats": [
             B("Java calls this link happens-before. If a write happens-before a read, the read is sure to see the write.",
               mark=["wendy", "victor"], notes=[["low", "happens-before: a promise", "sand"]]),
             B("Two kinds of rule build it. First, in one thread, each action happens-before each later action of that thread.",
               mark=["wendy"], line=[0, 1], notes=[["left", "program order", "plain"]]),
             B("Second, one thread does a release, and a second thread does the acquire that fits it. The release happens-before the acquire.",
               mark=["cab"], line=[1, 2, 3], move=[["wc", "mine", 0], ["vc", "mine", 1400]],
               notes=[["low", "release, then acquire", "mint"]]),
             B("The rules chain: a write, a release, an acquire, and then a read. So the write happens-before the read.",
               mark=["victor"], line=[0, 1, 2, 3, 4], set={"victor": {"note": "new"}}),
             B("With no link, the program has a data race. Then the read can give the new value or the old value.",
               mark=["victor"], set={"victor": {"note": "old"}}, notes=[["low", "no link: a data race", "danger"]]),
         ]},
        # ---- part 1: only the same lock or the same volatile field
        {"part": 1, "title": "Each nurse has a lock, and nothing links them",
         "chips": ["`synchronized (new Object())`", "Two locks, no pair", "Still in the loop after 3 seconds"],
         "show": ["wendy2", "victor2", "own", "his"],
         "set": {"wendy2": {"note": ""}, "victor2": {"note": "old"}},
         "code": {"title": "LockScopeDemo.java", "lines": ["// the writer", "synchronized (LEDGER_LOCK) {", "  balance = 12_000; }", "", "// reader 1: a new lock in each pass", "synchronized (new Object()) {", "  seen = balance; }"]},
         "beats": [
             B("So you buy steel cabinets with a lock. Wendy puts her sheet into her cabinet, and she locks it.",
               mark=["own"], line=[1, 2], move=[["wo", "write", 600], ["wo", "mine", 2200]]),
             B("Victor is careful too. He opens his own cabinet with his own key, and he finds no new sheet.",
               mark=["his"], line=[5, 6], set={"his": {"open": True}}, move=[["vh", "mine", 600], ["vh", "kill", 2400, "back"]]),
             B("In the code, the reader locks a new object in each pass. On the test Mac, it still ran three seconds after the write.",
               mark=["victor2"], line=[4, 5, 6], notes=[["low", "reader 1: still in the loop after 3 s", "danger"]]),
             B("No other thread can get that new object. So no thread releases its lock, and the pair of release and acquire does not exist.",
               mark=["his"], notes=[["low", "two locks: no link", "danger"]]),
         ]},
        {"part": 1, "title": "One cabinet and one key give the link",
         "chips": ["`synchronized (LEDGER_LOCK)` on both sides", "Release, then acquire", "A lock on a different object"],
         "show": ["wendy2", "victor2", "cab", "bed"],
         "set": {"wendy2": {"note": ""}, "victor2": {"note": "old"}, "bed": {"bad": True}},
         "code": {"title": "LockScopeDemo.java", "lines": ["// reader 2: the lock of the writer", "synchronized (LEDGER_LOCK) {", "  seen = balance; }", "", "// output of reader 2:", "balance = 12000", "", "volatile long balance;  // also a link"]},
         "beats": [
             B("So the two nurses use one cabinet with one key. Wendy locks it, and Victor opens the same one.",
               mark=["cab"], line=[1], set={"cab": {"open": True, "sheets": 1}}, move=[["wd", "mine", 300], ["vd", "mine", 2200]]),
             B("Now Victor reads the new dose. Reader two printed the balance, and it stopped.",
               voice="Now Victor reads the new dose. Reader two printed the balance of twelve thousand, and it stopped.",
               mark=["victor2"], line=[4, 5], set={"victor2": {"note": "new"}}, notes=[["low", "the same lock: balance = 12000", "mint"]]),
             B("The lock rule: the release of a lock happens-before each later acquire of the same lock.",
               mark=["cab"], notes=[["left", "the same lock", "mint"]]),
             B("The volatile rule: a write of a volatile field happens-before each later read of the same field. A volatile field makes no thread wait.",
               mark=["cab"], line=[7], notes=[["right", "the same volatile field", "mint"]]),
             B("With balance as a volatile field, reader one also printed the balance.",
               mark=["victor2"], line=[7]),
         ]},
        {"part": 1, "title": "The JIT compiler removed the lock that linked nothing",
         "chips": ["`-XX:-EliminateLocks`, `-Xint`", "The JIT compiler removes the lock", "A lucky run is still a data race"],
         "show": ["wendy2", "victor2", "own", "his"],
         "set": {"wendy2": {"note": ""}, "victor2": {"note": "old"}},
         "code": {"title": "Measured on the test Mac", "lines": ["reader 1, own lock:", "  no output after 3 s", "reader 1, -XX:-EliminateLocks:", "  saw the balance", "reader 1, -Xint:", "  saw the balance", "", "all three: still a data race"]},
         "beats": [
             B("Why did reader one fail? The JIT compiler, which turns hot code into machine code, saw a lock that no other thread can take.",
               mark=["his"], line=[0, 1]),
             B("So it removed the lock, and it read balance one time only.",
               mark=["his"], line=[0, 1], notes=[["low", "the lock was removed", "plain"]]),
             B("With `-XX:-EliminateLocks`, each lock stays, and reader one saw the balance. With `-Xint`, it also saw the balance.",
               voice="With a flag that keeps each lock, reader one saw the balance. With the interpreter only, it also saw the balance.",
               mark=["victor2"], line=[2, 3, 4, 5]),
             B("These runs make no code correct. Each of them still has a data race.",
               mark=["victor2"], line=[7], notes=[["low", "a lucky run: still a data race", "danger"]]),
         ]},
        {"part": 1, "title": "A locked setter and a plain getter link nothing",
         "chips": ["`synchronized void add()`", "`long total()` with no lock", "The report waited 5 seconds"],
         "show": ["wendy2", "victor2", "cab", "bed"],
         "set": {"wendy2": {"note": ""}, "victor2": {"note": "old"}, "cab": {"open": False}, "bed": {"bad": True}},
         "code": {"title": "LedgerTotals", "lines": ["synchronized void add(long x) {", "  total += x;", "}", "long total() {      // no lock: no link", "  return total;", "}", "", "synchronized long total() { ... } // fix"]},
         "beats": [
             B("The same mistake has a more usual form. Wendy locks the cabinet, but Victor reads the sheet through the glass, with no key.",
               mark=["cab"], move=[["wd", "mine", 300], ["vd", "kill", 2000]]),
             B("In the code, the setter is synchronized, and the getter is plain. The writer releases the lock, and the reader never takes it.",
               mark=["victor2"], line=[0, 3, 4], notes=[["low", "a synchronized setter, a plain getter", "danger"]]),
             B("In the lab, the report thread still waited five seconds after the last write.",
               mark=["victor2"], line=[3], notes=[["low", "the report waited 5 s", "danger"]]),
             B("The fix is the same lock on the read side. Make the getter synchronized too.",
               mark=["cab"], line=[7], set={"victor2": {"note": "new"}}, move=[["vd", "mine", 300]],
               notes=[["low", "the same lock on both sides", "mint"]]),
             B("A volatile field also gives the link. But the lock on add must stay, because plus equals is a read, an add and a write.",
               mark=["cab"], line=[1]),
         ]},
        # ---- part 2: start(), join() and sleep()
        {"part": 2, "title": "Jill counts the pills, and Victor drinks a coffee",
         "chips": ["`worker.start()`", "`Thread.sleep(50)`", "`total = 0`, expected 2,000,000"],
         "show": ["victor", "jill", "rooms"],
         "set": {"victor": {"note": ""}, "jill": {"note": ""}},
         "code": {"title": "SleepIsNotJoinDemo.java", "lines": ["Thread worker = new Thread(() -> {", "  // 20 shops, about 10 ms each", "  total = sum;", "});", "worker.start();", "Thread.sleep(50);   // \"plenty of time\"", "print(total);"]},
         "beats": [
             B("The night is long, and Victor needs help. He gives Jill, a student, a list of twenty rooms, and she counts the pills in each room.",
               mark=["jill"], line=[0, 1], move=[["vj", "write", 800], ["jr", "ping", 3000]]),
             B("Each line that Victor wrote on the list before she left, she sees. In the code, that is the rule of start.",
               mark=["jill"], line=[4], notes=[["left", "start(): the writes before it", "mint"]]),
             B("The start rule: start happens-before each action of the new thread.",
               mark=["jill"], line=[4]),
             B("Then Victor drinks a coffee of fifty milliseconds, and he looks for the total. Make a guess: what does he read?",
               mark=["victor"], line=[5, 6]),
         ]},
        {"part": 2, "title": "A coffee links nobody, and join() does",
         "chips": ["`after sleep(50): total = 0`", "`join()` waits for the worker", "A longer sleep: still a race"],
         "show": ["victor", "jill", "rooms"],
         "set": {"victor": {"note": ""}, "jill": {"note": ""}},
         "code": {"title": "Output of SleepIsNotJoinDemo", "lines": ["after sleep(50): total = 0", "  (expected 2,000,000)", "", "worker.start();", "worker.join();   // the link back", "print(total);    // 2,000,000"]},
         "beats": [
             B("He reads zero. Each of three runs printed a total of zero.",
               mark=["victor"], line=[0, 1], set={"victor": {"note": "0"}}, move=[["vj", "kill", 600]],
               notes=[["low", "after sleep(50): total = 0", "danger"]]),
             B("The coffee was too short. In ten runs, the worker needed two hundred fifty-nine to two hundred eighty milliseconds.",
               mark=["jill"], notes=[["left", "the worker: 259 to 280 ms", "plain"]]),
             B("A coffee of five seconds gave the correct total, three times. But the code still had a data race, because a sleep links no threads.",
               mark=["victor"], notes=[["low", "sleep(5_000): correct, but a race", "danger"]]),
             B("So Victor waits until Jill stands in front of him with her list. In the code, that is join.",
               mark=["jill"], line=[4], set={"jill": {"note": "full"}, "victor": {"note": "full"}}, move=[["vj", "write", 300, "back"]]),
             B("The join rule: each action of a thread happens-before the return of join on that thread. Three runs printed two million.",
               mark=["victor"], line=[4, 5], notes=[["low", "join(): total = 2,000,000", "mint"]]),
         ]},
        {"part": 2, "title": "A write after start() reaches nobody",
         "chips": ["`settings` after `start()`", "No link to the printer", "`null` in 1,000 of 1,000"],
         "show": ["victor", "jill", "rooms"],
         "set": {"victor": {"note": ""}, "jill": {"note": ""}},
         "code": {"title": "The write that is too late", "lines": ["Thread printer = new Thread(", "    () -> print(settings));", "printer.start();", "settings = loadSettings();", "// after start(): no link"]},
         "beats": [
             B("The start rule covers only the writes before start. One evening, Jill leaves, and then Victor writes one more line on the list.",
               mark=["victor"], line=[2, 3], move=[["vj", "write", 1600]]),
             B("Jill never sees that line. In the code, a printer thread reads the settings, and main writes them after start.",
               mark=["jill"], line=[0, 1, 3, 4], set={"jill": {"note": "null"}}),
             B("The load took one millisecond. The printer thread read null in one thousand trials of one thousand.",
               mark=["jill"], notes=[["low", "null in 1,000 of 1,000", "danger"]]),
             B("So write each value first, and then call start.",
               mark=["victor"], notes=[["low", "write, then start()", "mint"]]),
         ]},
        # ---- part 3: one link carries each write before it
        {"part": 3, "title": "The lamp comes last, and it covers each sheet",
         "chips": ["`volatile boolean ready`", "The data first, the flag last", "The flag before the data"],
         "show": ["wendy", "cab", "victor", "bed"],
         "set": {"cab": {"open": True, "sheets": 0, "lamp": "off"}, "victor": {"note": ""}, "wendy": {"note": ""}, "bed": {"bad": True}},
         "code": {"title": "PiggybackDemo.java", "lines": ["// loader thread", "rates = \"EURUSD 1.0842\";  // A", "ready = true;             // B", "", "// request thread", "while (!ready) { }        // C", "String r = rates;         // D"]},
         "beats": [
             B("Wendy has many sheets for Victor. So you put a lamp on the cabinet.",
               mark=["cab"]),
             B("In the code, the lamp is a volatile flag, and the sheets are plain fields.",
               mark=["cab"], line=[1, 2], notes=[["left", "the lamp is a volatile flag", "sand"]]),
             B("Wendy puts in all her sheets, and then she turns on the lamp. When Victor sees the light, each sheet is there.",
               mark=["cab"], set={"cab": {"sheets": 3, "lamp": "on"}, "victor": {"note": "new"}},
               move=[["wc", "write", 300], ["wc", "write", 900], ["wc", "write", 1500], ["vc", "ping", 3200]]),
             B("Happens-before chains. A comes before B in one thread, B links to C, and C comes before D.",
               mark=["victor"], line=[1, 2, 5, 6]),
             B("So A happens-before D. One volatile flag carries the write of rates, a plain field.",
               mark=["victor"], line=[1, 6], notes=[["low", "the data first: 0 empty reads", "mint"]]),
         ]},
        {"part": 3, "title": "The lamp first, and the cabinet is empty",
         "chips": ["The flag first", "0 to 440 empty reads", "A race can hide"],
         "show": ["wendy", "cab", "victor", "bed"],
         "set": {"cab": {"open": True, "sheets": 0, "lamp": "off"}, "victor": {"note": ""}, "wendy": {"note": ""}, "bed": {"bad": True}},
         "code": {"title": "Output of PiggybackDemo", "lines": ["of 200,000 trials, null with", "the data first / the flag first:", "run 1:  0  /  440", "run 2:  0  /   27", "run 3:  0  /    0"]},
         "beats": [
             B("One evening, Wendy is in a hurry. She turns on the lamp first, and Victor opens an empty cabinet.",
               mark=["cab"], set={"cab": {"lamp": "on"}}, move=[["vc", "kill", 1500]]),
             B("In the test, the flag first gave null in up to four hundred forty trials of two hundred thousand.",
               mark=["cab"], line=[2], notes=[["low", "the flag first: up to 440 null", "danger"]]),
             B("Then run three gave zero. But a zero does not show that the wrong order is safe: a data race can hide.",
               mark=["wendy"], line=[4], set={"cab": {"sheets": 3}, "victor": {"note": "new"}},
               notes=[["right", "run 3: 0, and still wrong", "danger"]]),
             B("The chain has two conditions. The plain writes come before the release, and the reader uses the data only after its acquire saw the release.",
               mark=["cab"], notes=[["low", "write, release; acquire, read", "mint"]]),
             B("A lock chains in the same way. Each write before the end of a synchronized block is visible to the next thread with the same lock.",
               mark=["cab"]),
         ]},
        # ---- part 4: java.util.concurrent gives ready links
        {"part": 4, "title": "A man who stares at a lamp helps no child",
         "chips": ["`while (!done) { }`", "One full core", "Deaf to an interrupt"],
         "show": ["wendy", "cab", "victor", "bed"],
         "set": {"cab": {"open": False, "sheets": 0, "lamp": "off"}, "wendy": {"note": "new"}, "victor": {"note": ""}, "bed": {"bad": True}},
         "beats": [
             B("All night, Victor stares at the lamp and does no other work. In the code, that is a loop on a flag of your own.",
               mark=["victor"], move=[["vc", "ping", 0], ["vc", "ping", 1200], ["vc", "ping", 2400]],
               notes=[["low", "while (!done) { }", "plain"]]),
             B("A flag of your own has three problems. The flag needs volatile, the loop uses a full core, and the loop does not react to an interrupt.",
               mark=["victor"], notes=[["low", "volatile, one full core, no interrupt", "danger"]]),
             B("In the lab, a class with a plain flag failed its test. The request thread still waited five seconds after the reply.",
               mark=["victor"], notes=[["right", "a plain flag: 5 s after the reply", "danger"]]),
         ]},
        {"part": 4, "title": "A bell is a ready link",
         "chips": ["`CountDownLatch(1)`", "`countDown()`, then `await()`", "A write after `countDown()`"],
         "show": ["wendy", "bell", "victor", "bed"],
         "set": {"wendy": {"note": ""}, "victor": {"note": ""}, "bed": {"bad": True}},
         "code": {"title": "The reply of a card issuer", "lines": ["var done = new CountDownLatch(1);", "String authCode;      // a plain field", "", "authCode = code;      // 1. write", "done.countDown();     // 2. release", "", "done.await();         // 3. acquire", "return authCode;      // 4. read"]},
         "beats": [
             B("So you replace the lamp with a bell. Now Victor can sleep until the bell rings.",
               mark=["bell"], set={"victor": {"sleep": True}}),
             B("In the code, the bell is a countdown latch. A latch is a gate that opens when its count gets to zero.",
               mark=["bell"], line=[0], notes=[["left", "the bell is a latch", "sand"]]),
             B("Wendy writes the new dose, and only then she rings the bell. In the code, count down is the release.",
               mark=["wendy"], line=[3, 4], set={"wendy": {"note": "new"}, "bell": {"ringing": True}}, move=[["wl", "write", 1600]]),
             B("Victor wakes and reads the dose. The return of await is the acquire, so he sees each write before the ring.",
               mark=["victor"], line=[6, 7], set={"victor": {"sleep": False, "note": "new"}, "bed": {"bad": False}}, move=[["lv", "write", 300]],
               notes=[["low", "write, countDown(), await(), read", "mint"]]),
             B("While Victor waits, his thread sleeps and uses no core. So the auth code stays a plain field, and the test passed.",
               mark=["victor"], line=[1]),
         ]},
        {"part": 4, "title": "Each class of java.util.concurrent names its two sides",
         "chips": ["Release and acquire in the docs", "The same object", "No write after the release"],
         "show": ["wendy", "bell", "victor", "bed"],
         "set": {"wendy": {"note": "new"}, "victor": {"note": "new"}, "bed": {"bad": False}},
         "code": {"title": "Release  ->  acquire", "lines": ["queue.put(x)       -> queue.take()", "executor.submit(t) -> the task starts", "the task ends      -> future.get()", "latch.countDown()  -> latch.await()"]},
         "beats": [
             B("Java has more of these ready links. Each class of java util concurrent names its release side and its acquire side.",
               mark=["bell"], line=[0, 1, 2, 3]),
             B("A put on a queue links to the take. The submit of a task links to the start of the task.",
               mark=["bell"], line=[0, 1]),
             B("The end of a task links to the return of future get.",
               mark=["bell"], line=[2]),
             B("Two conditions stay. The two sides use the same object: the same queue, the same latch, the same future.",
               mark=["wendy", "victor"], notes=[["low", "the same object", "mint"]]),
             B("And the writer stops its writes after the release. A note on a ticket after the put has no link.",
               mark=["wendy"], notes=[["low", "a write after put(): no link", "danger"]]),
         ]},
        # ---- the return
        {"part": 4, "title": "Name the link for each shared field",
         "chips": ["A lock, `volatile`, `join()`, a latch", "The read sees the write", "`sleep()` links nothing"],
         "show": ["wendy", "bell", "victor", "bed"],
         "set": {"wendy": {"note": "new"}, "victor": {"note": "new"}, "bed": {"bad": False}},
         "beats": [
             B("The next evening, Wendy writes the new dose and rings. Victor reads it, and the child sleeps.",
               mark=["bed"], move=[["wl", "write", 300], ["lv", "write", 1600]]),
             B("Each link came from a rule: the same lock, the same volatile field, start and join, or a ready class.",
               mark=["bell"], notes=[["low", "a lock, volatile, start, join, a latch", "mint"]]),
             B("A sleep and the order on the clock gave no link.",
               mark=["victor"], notes=[["low", "sleep() and the clock: no link", "danger"]]),
             B("In your code, look for each field that two threads share, and name the link between the write and the read.",
               mark=["wendy", "victor"], notes=[["low", "name the link, or name the race", "sand"]]),
             B("If you cannot name a link, the code has a data race.",
               mark=["bed"]),
         ]},
    ],
}

out = ROOT / "content/story/jmm-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
