#!/usr/bin/env python3
"""The story video of cap1-01, "Design the ledger and make it correct": writes content/story/cap1-01.json
(rules: brief/STORY.md).

The plan:
- The place: the strong room of your town bank. A steel wall has boxes, each with a key on a hook, and a white board
  shows the count of all money.
- The people: Reggie and Gladys, two clerks who move money between the boxes all day; you own the bank.
- The stake: if the count of tonight is wrong, the bank stays closed in the morning.
- The steps of the idea: three rules before any code (part 1); a transfer is a value that does not change (part 2);
  one lock for each account, in one order (part 3); more locks overlap, and short work gets slower (part 4); the
  balance check under the locks (part 5); a stress test with a start line (part 6).
- The first fix that fails: one slate for all orders (a row object that the importer fills again); then two keys
  taken in any order (a deadlock); then a look into the box before the keys (check-then-act).
- The turn: a new paper for each order (a record), one key for each box with the lower number first, the check with
  the keys in the hand, and one bell for all clerks (a latch).
- The real thing: BrokenLedgerDemo (6,161,121 cents), ReusedTransferDemo (15,265 lines), the apply method with
  ReentrantLock, LockGranularityDemo (14 ms and 59 ms), CheckOutsideLockDemo (1,927 overdrafts), the stress harness
  with CountDownLatch (35 of 36 runs).
- The cost or the limit: two keys cost more than one for short work; the test cannot check rule 3 during the run, and
  a pass proves nothing.
- The return: the count is right, and the bank opens in the morning. In your code, look for a check that stands
  before its lock.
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


BASE = ["reggie", "wall", "board", "gladys"]
ORDER = {"slate": {"word": "order", "tone": "green", "stamp": True, "name": "Order"}}

STORY = {
    "slug": "cap1-01", "lesson": "cap1-01", "section": 0,
    "title": "Keys in order: design a ledger and make it correct",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in " ".join(__doc__.split("The plan:")[1].split("\n  ")).strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric strong room: a steel wall with six boxes, each with a key on a hook, two clerks, and a white "
           "board with the count.",
    "legend": [["money or a slip", "req"], ["it goes wrong", "kill"], ["a look", "ping"], ["a key", "back"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "reggie": {"kind": "Person", "at": [-13, 0], "name": "Reggie",
                   "opts": {"shirt": "green", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "right"}},
        "wall": {"kind": "KeyWall", "at": [0, 0], "name": "Boxes", "opts": {}},
        "board": {"kind": "WallBoard", "at": [0, 13], "name": "The count", "tag": "over", "opts": {"rows": ["500,000"]}},
        "gladys": {"kind": "Person", "at": [13, 0], "name": "Gladys",
                   "opts": {"shirt": "pink", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "slate": {"kind": "RuleCard", "at": [0, -13], "name": "Slate", "opts": {"word": "slate", "tone": "grey", "lines": 2}},
        "bell": {"kind": "AlarmClock", "at": [0, -13], "name": "Start bell", "opts": {}},
        # added for the deeper steps
        "watch": {"kind": "Stopwatch", "at": [-8, 8], "name": "Watch", "opts": {"value": 0.3}},
    },
    "links": {
        "rw": ["reggie", "wall"], "gw": ["gladys", "wall"], "bw": ["board", "wall", {"variant": "dashed"}],
        "sw": ["slate", "wall", {"variant": "dashed"}], "cw": ["bell", "wall", {"variant": "dashed"}],
        "ww": ["watch", "wall", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: three rules
        {"part": 0, "title": "The count of tonight must be right",
         "chips": ["A ledger: accounts and transfers", "50 accounts, 500,000 cents", "A wrong count closes the bank"],
         "show": BASE,
         "beats": [
             B("This is the strong room of your town bank. The savings of the town are in these boxes.",
               mark=["wall"]),
             B("If the count of tonight is wrong, the bank stays closed tomorrow.",
               mark=["board"], notes=[["right", "the count: 500,000", "plain"]]),
             B("Reggie and Gladys are clerks. All day, they move money from one box to a different box.",
               mark=["reggie", "gladys"], move=[["rw", "req", 300], ["gw", "req", 1200]]),
             B("In the code, the strong room is a ledger. A ledger is the book of a bank: it holds the accounts, and it records each transfer between two accounts.",
               mark=["wall"], notes=[["low", "a box is an account", "sand"]]),
             B("A box is an account, and a clerk is a thread.",
               mark=["reggie", "gladys"]),
             B("This bank has fifty accounts with ten thousand cents each. So the ledger holds five hundred thousand cents.",
               mark=["board"], notes=[["left", "50 × 10,000 cents", "plain"]]),
         ]},
        {"part": 0, "title": "No keys, and ten times the money",
         "chips": ["`balance[from] -= cents`", "Read, subtract, write", "A lost write, and no error"],
         "show": BASE,
         "code": {"title": "BrokenLedger.java, and its output", "lines": [
             "long[] balance = new long[50];",
             "void transfer(int from, int to, long c) {",
             "  if (balance[from] >= c) {",
             "    balance[from] -= c;  // read, sub, write",
             "    balance[to] += c; } }",
             "",
             "run 1: total 6,161,121 cents,",
             "       expected 500,000"]},
         "beats": [
             B("First, the clerks work with no keys: eight threads, and each makes one hundred thousand random transfers. Make a guess: what is the count?",
               mark=["reggie", "gladys"], line=[1, 2, 3, 4], move=[["rw", "req", 0], ["gw", "req", 400]]),
             B("The board showed six million one hundred sixty-one thousand one hundred twenty-one cents. The bank now holds more than ten times its money.",
               mark=["board"], set={"board": {"rows": ["6.1 M"], "torn": True}}, line=[6, 7],
               notes=[["right", "run 1: 6,161,121 cents", "danger"]]),
             B("And the program printed no error. Three runs gave three different wrong totals.",
               mark=["board"]),
             B("The cause: two clerks read the same number in one box, and each one writes a new number. One of the two writes is lost.",
               mark=["wall"], set={"wall": {"open": [1]}}, move=[["rw", "ping", 0], ["gw", "ping", 200]]),
             B("In the code, `balance[from] -= cents` is three steps: a read, a subtract and a write.",
               voice="In the code, balance of from, minus equals cents, is three steps: a read, a subtract and a write.",
               mark=["wall"], line=[3], notes=[["low", "read, subtract, write", "plain"]]),
             B("A lost debit makes money, and a lost credit destroys money.",
               mark=["board"], line=[3, 4], notes=[["left", "lost debit: more money", "danger"]]),
         ]},
        {"part": 0, "title": "Write three rules before any code",
         "chips": ["Three invariants", "One step for two accounts", "A test only at the end"],
         "show": BASE,
         "set": {"board": {"rows": ["500,000"], "torn": False}},
         "beats": [
             B("So before any code, you write the rules of the ledger. In the code, such a rule is an invariant.",
               mark=["board"]),
             B("An invariant is a rule about the data that is true at each moment when a second thread can look.",
               mark=["board"], notes=[["low", "true at each moment", "sand"]]),
             B("Rule one: the sum of all balances does not change. Rule two: no balance is below zero.",
               mark=["board", "wall"], notes=[["left", "1: the sum stays", "plain"], ["left", "2: no box below zero", "plain"]]),
             B("Rule three: a transfer is complete or absent. No thread sees the debit without the credit.",
               mark=["wall"], notes=[["right", "3: no half transfer", "plain"]]),
             B("Rules one and three make the debit and the credit one step that no thread can divide. Rule two puts the balance check in that step.",
               mark=["wall"]),
             B("And the words at each moment decide the test. It must check the rules during the run, and not only at the end.",
               mark=["board"]),
         ]},
        # ---- part 1: a record
        {"part": 1, "title": "One slate for all orders",
         "chips": ["One `TransferRow` for all lines", "The importer writes it again", "Lines lost, lines mixed"],
         "show": BASE + ["slate"],
         "code": {"title": "Importer.java, and ReusedTransferDemo", "lines": [
             "TransferRow row = new TransferRow();",
             "for (String line : file) {",
             "  row.parse(line);   // id, from, to, cents",
             "  pool.execute(() -> ledger.apply(row));",
             "}",
             "",
             "file:    100,000 lines, 54,910,000 cents",
             "applied: 15,265 lines, 110 rows mixed"]},
         "beats": [
             B("The orders come from the office. The office writes each order on the same slate, wipes it, and writes the next one.",
               mark=["slate"], move=[["sw", "req", 300]]),
             B("Reggie looks up from a box, and the slate already shows a different order. Once he reads half of one order and half of the next.",
               mark=["reggie", "slate"], set={"slate": {"tone": "red"}}, move=[["sw", "kill", 600]]),
             B("In the code, an importer reads a file of transfers, and a thread pool applies each line. The importer fills one row object again for each line.",
               mark=["slate"], line=[0, 1, 2, 3]),
             B("The demo imported one hundred thousand lines. Only fifteen thousand two hundred sixty-five different lines arrived.",
               mark=["board"], line=[6, 7], notes=[["left", "15,265 of 100,000 lines", "danger"]]),
             B("And one hundred ten rows had the id of one line and the amount of a different line.",
               mark=["slate"], line=[7], notes=[["right", "110 rows mixed", "danger"]]),
         ]},
        {"part": 1, "title": "A new paper in ink for each order",
         "chips": ["`record Transfer(...)`", "A compact constructor checks", "A data race on one row"],
         "show": BASE + ["slate"],
         "set": {"slate": {"tone": "red"}},
         "code": {"title": "Transfer.java", "lines": [
             "record Transfer(String id, String from,",
             "                String to, long cents) {",
             "  Transfer {        // compact constructor",
             "    if (cents <= 0) throw new",
             "        IllegalArgumentException(",
             "          \"amount must be positive\");",
             "    if (from.equals(to)) throw ...;",
             "  } }"]},
         "beats": [
             B("Why? The call `execute` gives a happens-before link for the writes before the call, so the pool thread sees them.",
               voice="Why? The call execute gives a happens-before link for the writes before the call, so the pool thread sees them.",
               mark=["slate"]),
             B("But the importer writes the same row again after the call, and no link covers those writes.",
               mark=["slate"], move=[["sw", "kill", 0]]),
             B("This is a data race: two threads use one field, one of them writes, and no happens-before link orders them.",
               mark=["slate"], notes=[["low", "a data race", "danger"]]),
             B("So you throw the slate away. Each order gets its own paper, in ink.",
               mark=["slate"], set=ORDER, move=[["sw", "req", 300]]),
             B("In the code, a transfer is a record: a value with final fields that no code can change after the constructor.",
               mark=["slate"], line=[0, 1], notes=[["right", "a record: no change", "sand"]]),
             B("The compact constructor runs before the fields get their values, so it can refuse a bad value.",
               mark=["slate"], line=[2, 3, 4, 5, 6]),
             B("With a record for each line, three runs applied all one hundred thousand lines, with no mixed row.",
               mark=["board"], notes=[["left", "all 100,000 lines", "mint"]]),
         ]},
        {"part": 1, "title": "A valid order, in whole cents",
         "chips": ["Checks run one time", "A `long` count of cents", "A `double` cannot hold 0.1"],
         "show": BASE + ["slate"],
         "set": ORDER,
         "code": {"title": "Output on the test Mac", "lines": [
             "0.1 + 0.2",
             "0.30000000000000004"]},
         "beats": [
             B("The record gives two more things. First, the checks run one time, so the ledger does not test the amount again.",
               mark=["slate"]),
             B("Second, the amount is a long count of cents. A double cannot hold one tenth exactly.",
               mark=["slate"], notes=[["right", "cents in a long", "sand"]]),
             B("On the test Mac, zero point one plus zero point two printed zero point three, many zeros, and a four.",
               mark=["board"], line=[0, 1], notes=[["left", "0.30000000000000004", "danger"]]),
         ]},
        # ---- part 2: locks in order
        {"part": 2, "title": "A key for each box, not for the room",
         "chips": ["A lock and a critical section", "Two transfers at the same time", "One lock: each transfer waits"],
         "show": BASE + ["slate"],
         "set": ORDER,
         "beats": [
             B("Now the boxes need keys. In the code, a key is a lock: it lets one thread at a time into a piece of code.",
               mark=["wall"], notes=[["low", "a key is a lock", "sand"]]),
             B("The code that a thread runs with the lock is the critical section.",
               mark=["wall"]),
             B("One key for the whole room is correct, and it keeps all three rules. But then each clerk waits for each other clerk.",
               mark=["reggie", "gladys"], set={"wall": {"gone": [0, 1, 2, 3, 4, 5]}}, move=[["rw", "back", 0, "back"]],
               notes=[["left", "one lock: one clerk", "plain"]]),
             B("So each box gets its own key. A move from box three to box seven, and a move from twelve to forty, go on at the same time.",
               mark=["wall"], set={"wall": {"gone": [0, 1, 2, 5]}}, move=[["rw", "back", 0, "back"], ["gw", "back", 300, "back"]],
               notes=[["right", "03-07 and 12-40", "mint"]]),
         ]},
        {"part": 2, "title": "Each clerk holds one key and waits",
         "chips": ["Two locks for one transfer", "Two opposite transfers", "A deadlock"],
         "show": BASE + ["slate"],
         "set": ORDER,
         "code": {"title": "Output of the lab test", "lines": [
             "the two transfer threads deadlocked:",
             "lock the lower account id first",
             "==> execution timed out after 15000 ms"]},
         "beats": [
             B("But a move needs two keys. Reggie takes the key of box three, and he wants seven.",
               mark=["reggie"], set={"wall": {"gone": [0]}}, move=[["rw", "back", 0, "back"]]),
             B("Gladys has the key of box seven, and she wants three.",
               mark=["gladys"], set={"wall": {"gone": [0, 1]}}, move=[["gw", "back", 0, "back"]]),
             B("They look at each other, the clock ticks, and no money moves. In the code, this is a deadlock.",
               mark=["reggie", "gladys"], notes=[["low", "a deadlock", "danger"]]),
             B("In a copy of the lab solution, apply took the lock of from first. The lab test stopped after fifteen seconds.",
               mark=["wall"], line=[0, 2], notes=[["left", "timed out: 15,000 ms", "danger"]]),
             B("The fix is one key order for all clerks: the lower number first. The account id is unique and does not change, so the id gives the order.",
               mark=["wall"], set={"wall": {"gone": [0]}}, line=[1], notes=[["right", "acc-03 first, then acc-07", "mint"]]),
             B("Now the two clerks reach for the same first key. One of them waits with empty hands, and then the other key is free.",
               mark=["reggie", "gladys"], move=[["rw", "back", 0, "back"]]),
         ]},
        {"part": 2, "title": "Four decisions in one method",
         "chips": ["`ReentrantLock`", "The lower id first", "A debit with no lock"],
         "show": BASE + ["slate"],
         "set": ORDER,
         "code": {"title": "Ledger.java, apply", "lines": [
             "Account first = from.id()",
             "    .compareTo(to.id()) < 0 ? from : to;",
             "first.lock().lock();",
             "try { second.lock().lock(); try {",
             "    if (from.balance() < t.cents())",
             "      return INSUFFICIENT_FUNDS;",
             "    from.debit(c); to.credit(c);",
             "  } finally { second.lock().unlock(); }"]},
         "beats": [
             B("The method apply has four decisions. One: the lower id is the first lock, for a transfer in each direction.",
               mark=["wall"], line=[0, 1, 2, 3]),
             B("Two: the balance check runs under the two locks.",
               mark=["wall"], line=[4, 5]),
             B("Three: the debit and the credit are one critical section, so no thread sees half of a transfer.",
               mark=["wall"], line=[6]),
             B("Four: the finally blocks release the two locks on each path, also after the early return.",
               mark=["wall"], line=[7]),
             B("Why a ReentrantLock, and not synchronized? A ReentrantLock can tell if the current thread holds it.",
               voice="Why a reentrant lock, and not synchronized? A reentrant lock can tell if the current thread holds it.",
               mark=["wall"], line=[2]),
             B("The lab class Account uses this. A debit with no lock stops with an IllegalStateException: take the lock of account three first.",
               voice="The lab class Account uses this. A debit with no lock stops with an illegal state exception: take the lock of account three first.",
               mark=["wall"], set={"wall": {"bad": [0]}}, notes=[["low", "take the lock first", "danger"]]),
         ]},
        # ---- part 3: granularity
        {"part": 3, "title": "Fifty keys, and small moves take longer",
         "chips": ["`LockGranularityDemo`", "1 or 5 transfers at once", "More locks, four times slower"],
         "show": BASE + ["watch"],
         "set": {"wall": {"gone": [0, 1, 3, 4]}},
         "code": {"title": "Output of LockGranularityDemo", "lines": [
             "8 threads x 50,000 transfers,",
             "50 steps of work inside the lock",
             "one ledger lock    14 ms, total 500,000,",
             "  most transfers in progress at once: 1",
             "per-account locks  59 ms, total 500,000,",
             "  most transfers in progress at once: 5"]},
         "beats": [
             B("Are more keys faster? A demo runs the same four hundred thousand transfers with one lock, and with a lock for each account.",
               mark=["wall"], line=[0, 1]),
             B("Each transfer does fifty small steps of work in its locks. A counter records how many transfers are in their locks at the same moment.",
               mark=["watch"], line=[1]),
             B("The count agrees with the design: one transfer at a time with one lock, and five with the account locks.",
               mark=["wall"], line=[3, 5], notes=[["right", "1 at once, then 5", "mint"]]),
             B("Make a guess: which design is faster?",
               mark=["watch"]),
             B("One lock took fourteen milliseconds. The account locks took fifty-nine, about four times slower.",
               mark=["watch"], set={"watch": {"value": 0.8}}, line=[2, 4], notes=[["left", "14 ms, then 59 ms", "danger"]]),
             B("A probable cause: each transfer takes two keys, not one, and the keys cost more time than the short work. No run measured the cause.",
               mark=["reggie"], move=[["rw", "back", 0, "back"]]),
         ]},
        {"part": 3, "title": "Long work makes the many keys win",
         "chips": ["20,000 steps in the lock", "7 transfers at once", "Measure before you choose"],
         "show": BASE + ["watch"],
         "set": {"wall": {"gone": [0, 1, 3, 4], "open": [0, 1, 3, 4]}, "watch": {"value": 0.5}},
         "beats": [
             B("Now each clerk counts a full box for each move: twenty thousand steps of work in the locks.",
               mark=["gladys"], move=[["gw", "req", 0]]),
             B("One lock took four hundred ninety to five hundred eighteen milliseconds. The account locks took two hundred sixty-seven to three hundred ninety.",
               mark=["watch"], notes=[["left", "490 to 518 ms", "plain"], ["right", "267 to 390 ms", "mint"]]),
             B("Seven transfers were in progress at the same moment. And the two designs were correct: each total was five hundred thousand cents.",
               mark=["wall", "board"]),
             B("So more locks give speed only when the work in them is long. Measure the two designs before you choose.",
               mark=["watch"], notes=[["low", "measure, then choose", "sand"]]),
             B("You keep the box keys, because a real bank does slow work for each transfer.",
               mark=["wall"]),
         ]},
        # ---- part 4: the check under the locks
        {"part": 4, "title": "Look into the box with the keys in hand",
         "chips": ["A check before the locks", "Check-then-act", "Overdrafts that hide"],
         "show": BASE,
         "code": {"title": "Output of CheckOutsideLockDemo", "lines": [
             "check, then lock and move",
             "  total 500,000 (conserved),",
             "  negative at the end: 0,",
             "  overdrafts while running: 1,927",
             "lock, then check and move",
             "  total 500,000 (conserved),",
             "  negative at the end: 0,",
             "  overdrafts while running: 0"]},
         "beats": [
             B("Reggie looks through the small window of a box: enough money. Then he walks to the hooks for the keys.",
               mark=["reggie"], move=[["rw", "ping", 0]]),
             B("In these few steps, Gladys takes the money out. Reggie pays from an empty box.",
               mark=["gladys", "wall"], set={"wall": {"open": [1], "bad": [0]}},
               move=[["gw", "req", 0, "back"], ["rw", "kill", 1200, "back"]]),
             B("In the code, a check before the locks is check-then-act: a second transfer spends the money in the gap.",
               mark=["wall"], notes=[["low", "check-then-act", "danger"]]),
             B("A demo ran two ledgers. The first one checks the balance, and only then takes the locks and moves the money.",
               mark=["wall"], line=[0]),
             B("During the run, one thousand nine hundred twenty-seven debits took an account below zero.",
               mark=["wall"], line=[3], notes=[["left", "1,927 overdrafts", "danger"]]),
             B("But later credits filled those accounts. At the end, the total was correct, and no balance was negative.",
               mark=["board"], line=[1, 2], notes=[["right", "the end looks correct", "sand"]]),
             B("The second ledger takes the locks first, then checks. It had no overdraft.",
               mark=["wall"], set={"wall": {"open": [], "bad": []}}, line=[4, 7]),
         ]},
        {"part": 4, "title": "Check each rule where it can break",
         "chips": ["`debit` throws", "One comparison", "Seven threads of eight stop"],
         "show": BASE,
         "code": {"title": "Output of the stress test", "lines": [
             "Exception in thread \"stress-0\"",
             "  java.lang.IllegalStateException:",
             "  overdraft on acc-00: 624 - 891",
             "",
             "expected: 800000L but was: 100000L"]},
         "beats": [
             B("So a test that reads only the final state sees a correct ledger. Check each rule at the place where it can break.",
               mark=["board"]),
             B("The lab class Account does this. Its debit throws an IllegalStateException when the amount is larger than the balance.",
               voice="The lab class Account does this. Its debit throws an illegal state exception when the amount is larger than the balance.",
               mark=["wall"], line=[1, 2]),
             B("The check costs one comparison.",
               mark=["wall"], notes=[["right", "one comparison", "mint"]]),
             B("Does it find the bug? A copy of the lab solution read the balance before the locks, and the stress test failed in three runs of three.",
               mark=["wall"], set={"wall": {"bad": [0]}}, notes=[["left", "failed: 3 of 3", "mint"]]),
             B("Seven of its eight threads stopped with an overdraft. Only one thread counted its transfers, so the count was wrong too.",
               mark=["reggie", "gladys"], line=[0, 4]),
         ]},
        # ---- part 5: a stress test with a start line
        {"part": 5, "title": "One bell for all clerks, then count",
         "chips": ["`CountDownLatch` two times", "All threads at the start line", "One thread ends first"],
         "show": BASE + ["bell"],
         "code": {"title": "StressTest.java", "lines": [
             "ready = new CountDownLatch(threads);",
             "go = new CountDownLatch(1);",
             "// in each worker:",
             "ready.countDown();  go.await();",
             "// ... local counts, then one slot each",
             "// in the test:",
             "ready.await();  go.countDown();",
             "for (Thread w : workers) w.join();"]},
         "beats": [
             B("How do you find such a hole before the customers do? You try it with play money, the night before.",
               mark=["board"]),
             B("In the code, this is a stress test: many threads and many operations, so that a race shows.",
               mark=["reggie", "gladys"], notes=[["low", "a stress test", "sand"]]),
             B("But if one clerk starts early, she is done before the next one starts. Then nobody runs into anybody.",
               mark=["gladys"]),
             B("So all clerks stand at a line, and nobody moves until the bell.",
               mark=["bell"], set={"bell": {"ringing": True}}, move=[["cw", "ping", 300]]),
             B("In the code, the bell is a latch. A latch is a counter that threads wait on, and at zero each thread that waits continues.",
               mark=["bell"], line=[0, 1], notes=[["right", "the bell: a latch", "sand"]]),
             B("Each worker counts down ready, and waits for go. The test waits for ready, and then counts down go one time.",
               mark=["bell"], line=[3, 6]),
             B("Each thread keeps its counts in local variables, and writes them to its own slot. After join, the test sees each slot.",
               mark=["reggie"], line=[4, 7]),
             B("A test used a ledger with no lock, and only one hundred transfers on each of eight threads.",
               mark=["wall"]),
             B("With a start line, thirty-five runs of thirty-six had a wrong total. With no start line, none of thirty-six had a wrong total.",
               mark=["board"], set={"wall": {"gone": [0, 2, 3, 5]}}, move=[["rw", "req", 0], ["gw", "req", 300]],
               notes=[["left", "35 of 36 wrong", "mint"]]),
         ]},
        {"part": 5, "title": "Four checks after the last join, and two limits",
         "chips": ["Total, balances, outcomes", "Some transfers refused", "A pass proves nothing"],
         "show": BASE + ["bell"],
         "beats": [
             B("After the joins, the test checks four things. The total is five hundred thousand cents, and no balance is negative.",
               mark=["board"], notes=[["left", "rules 1 and 2", "plain"]]),
             B("Applied plus refused is eight hundred thousand, so each transfer got an outcome. And some transfers were refused, so the overdraft branch ran.",
               mark=["wall"], notes=[["right", "800,000 outcomes", "plain"]]),
             B("The test has two limits. No check covers rule three during the run, because the total reads one account at a time.",
               mark=["wall"], notes=[["low", "rule 3: no check", "danger"]]),
             B("And a pass proves nothing. The proof is the argument that you make for each rule from the code.",
               mark=["board"]),
         ]},
        # ---- the return
        {"part": 5, "title": "The count is right, and the bank opens",
         "chips": ["Records, keys in order", "The check under the locks", "A check before its lock"],
         "show": BASE + ["slate"],
         "set": ORDER,
         "beats": [
             B("In the morning, the count is right, and the bank opens.",
               mark=["board"], set={"board": {"rows": ["500,000", "!ok"]}}),
             B("Each order is on its own paper. Each clerk takes the lower key first, and looks into a box with the keys in hand.",
               mark=["slate", "wall"], move=[["rw", "back", 0, "back"]]),
             B("In the code: a record for each transfer, and a ReentrantLock for each account, in id order. The check is in the same locks as the debit.",
               voice="In the code: a record for each transfer, and a reentrant lock for each account, in id order. The check is in the same locks as the debit.",
               mark=["wall"]),
             B("In your code, look for each check that stands before its lock.",
               mark=["reggie"], notes=[["low", "a check before its lock?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/cap1-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
