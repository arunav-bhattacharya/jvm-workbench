#!/usr/bin/env python3
"""The story video of jmm-03, "volatile: what it gives you and what it doesn't": writes content/story/jmm-03.json (rules: brief/STORY.md).

The plan:
- The place: your zoo, on a warm day. The tigers and a school class use the same narrow path.
- The people: Owen (the keeper of the tigers, a thread), Bella (the teacher of the class, a second thread) and you (the
  manager, who decides which sign each place gets).
- The stake: the tigers meet the children on the path; later, two children run to one seat on the train.
- The steps of the idea: the three promises of volatile, and the two threads must both use it (the store-buffer test);
  count++ on a volatile field is three steps; a check and then a write is two steps; when volatile is enough, and when
  you need an atomic class or a lock; a volatile reference covers the reference only (the five parts of the lesson, in
  order).
- The first fix that fails: a new lamp for Owen only (one volatile field); then new electric signs everywhere (volatile
  on each field), and the counts and the seats still go wrong.
- The turn: a new lamp on each side; a counter with one button (AtomicInteger); one key for the sale (a lock); a new
  plan behind the arrow (a new immutable object in a volatile reference).
- The real thing: HalfVolatileDemo, VolatileCounterDemo, LastSeatDemo, VolatileArrayDemo and their output on the test
  Mac, in code panels.
- The cost or the limit: volatile makes each step visible but joins no steps; it covers one variable, not the object
  behind a reference; a quick volatile on each field still failed two tests of the lab.
- The return: the tigers cross alone, and each child has a seat. In your code, look for each volatile field with a
  plus plus, a check and then a write, or a list that changes.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/jmm-03.json").read_text())["stage"]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


THINGS = dict(ST["things"])
LINKS = dict(ST["links"])
LINKS.update({"kc": ["key", "count", {"variant": "dashed"}]})
PATH = ["tiger", "class", "la", "lb"]
GATES = ["count", "owen", "bella", "g3", "g4"]
TRAIN = ["train", "owen", "bella", "two"]
SIGNS = ["you", "s1", "s2", "s3", "s4"]
ARROW = ["wait", "arrow", "pa", "owen"]

STORY = {
    "slug": "jmm-03", "lesson": "jmm-03", "section": 0,
    "title": "Signs in a zoo: what a volatile field promises, and what it does not",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"],
    "alt": ST["alt"],
    "legend": ST["legend"],
    "view": ST["view"],
    "slots": dict(ST["slots"], bl={"wide": [-226, 176]}),
    "things": THINGS,
    "links": LINKS,
    "steps": [
        # ---- part 0: three promises, and both threads must use volatile
        {"part": 0, "title": "Tigers and children share one narrow path",
         "chips": ["Two threads, two flags", "Each one writes, then reads", "The tigers meet the class"],
         "show": PATH,
         "set": {"la": {"on": False}, "lb": {"on": False}},
         "beats": [
             B("It is a warm day in your zoo. Owen walks his tigers, and Bella walks her school class.",
               mark=["tiger", "class"]),
             B("The two groups use the same narrow path, and the tigers must never meet the children.",
               mark=["tiger", "class"], notes=[["low", "one path, two groups", "plain"]]),
             B("So each side has a lamp. Owen turns on his lamp, and then he looks at the lamp of Bella.",
               mark=["la"], set={"la": {"on": True}}, move=[["oa", "write", 300], ["ob", "ping", 2200]]),
             B("Bella does the same. If the other lamp is dark, the group goes onto the path.",
               mark=["lb"], set={"lb": {"on": True}}, move=[["bb", "write", 300], ["ba", "ping", 2200]]),
             B("Can the two groups both see a dark lamp, and both go?",
               mark=["la", "lb"]),
         ]},
        {"part": 0, "title": "Old lamps light late, and both see dark",
         "chips": ["The store-buffer test", "`x = 1; r1 = y;`", "Each thread reads 0"],
         "show": PATH,
         "set": {"la": {"on": True}, "lb": {"on": True}},
         "code": {"title": "HalfVolatileDemo", "lines": ["// thread A (Owen)   // thread B (Bella)", "x = 1;              y = 1;", "r1 = y;             r2 = x;", "", "// can r1 and r2 both be 0?"]},
         "beats": [
             B("The lamps are old, and the light comes late. Each one looks before the other light is on, and both groups go.",
               mark=["la", "lb"], move=[["ob", "ping", 400], ["ba", "ping", 400]],
               notes=[["low", "both see dark: the tigers meet the class", "danger"]]),
             B("In the code, each lamp is a field, and an old lamp is a plain field. Owen and Bella are two threads.",
               mark=["tiger", "class"], line=[0], notes=[["left", "an old lamp: a plain field", "sand"]]),
             B("Thread A writes x, and then it reads y. Thread B writes y, and then it reads x: the store-buffer test.",
               mark=["la", "lb"], line=[1, 2]),
             B("With plain fields, the two threads each read zero. In one run, that occurred in one hundred forty-four thousand trials.",
               voice="With plain fields, the two threads each read zero. In one run, that occurred in one hundred forty-four thousand, one hundred ten trials.",
               mark=["la", "lb"], line=[4], notes=[["right", "plain: 144,110 of 524,288", "danger"]]),
         ]},
        {"part": 0, "title": "One new lamp is not sufficient",
         "chips": ["Only `x` is `volatile`", "`y` is still a data race", "5,565 to 17,068 trials"],
         "show": PATH,
         "set": {"la": {"on": True, "fresh": True}, "lb": {"on": True}},
         "code": {"title": "Output of HalfVolatileDemo", "lines": ["both read 0 in, of 524,288:", "      plain   only x    both", "run 1 144,110  17,068     0", "run 2  14,227   8,148     0", "run 3  20,942   6,592     0"]},
         "beats": [
             B("So Owen buys a new electric lamp. In the code, a new lamp is a volatile field.",
               mark=["la"], notes=[["left", "a new lamp: a volatile field", "sand"]]),
             B("Make a guess: with only x as volatile, does the count go to zero?",
               mark=["la"], line=[1]),
             B("No. In nine runs, the two threads still read zero in five thousand to seventeen thousand trials.",
               voice="No. In nine runs, the two threads still read zero in five thousand five hundred sixty-five to seventeen thousand sixty-eight trials.",
               mark=["lb"], line=[2, 3, 4], move=[["ob", "ping", 400], ["ba", "ping", 400]],
               notes=[["right", "only x: up to 17,068", "danger"]]),
             B("In one run, the count was larger than with plain fields. The field y is plain, so its write and its read are still a data race.",
               mark=["lb"], notes=[["low", "one volatile field: no fix", "danger"]]),
         ]},
        {"part": 0, "title": "Two new lamps give three promises",
         "chips": ["`volatile int x, y;`", "One sequence of `volatile` actions", "Only one side uses `volatile`"],
         "show": PATH,
         "set": {"la": {"on": True, "fresh": True}, "lb": {"on": True, "fresh": True}},
         "code": {"title": "Three promises of volatile", "lines": ["1 visibility: a read sees the last write", "2 order: data first, flag last", "3 one sequence of volatile actions", "", "both volatile: 0 in each of 9 runs"]},
         "beats": [
             B("Then Bella gets a new lamp too. Now the second one who looks always sees a light.",
               mark=["lb"], line=[4], move=[["ob", "ping", 600]], notes=[["right", "both volatile: 0", "mint"]]),
             B("A volatile field gives three promises. First, a read sees the last write, because the JIT compiler cannot keep the value in a register.",
               mark=["la", "lb"], line=[0]),
             B("Second, each plain write before a volatile write is visible after a read that sees that write: data first, flag last.",
               mark=["la"], line=[1]),
             B("Third, all volatile reads and writes are in one sequence, and each thread agrees with it. The last read in that sequence sees a light.",
               mark=["la", "lb"], line=[2], notes=[["low", "the synchronization order", "mint"]]),
             B("The promises hold only for accesses to volatile fields. So make each field of the protocol volatile, and not only one.",
               mark=["tiger", "class"], notes=[["low", "each field of the protocol", "mint"]]),
         ]},
        # ---- part 1: count++ is three steps
        {"part": 1, "title": "Two gates read 41, and each one writes 42",
         "chips": ["`visitors++` on a `volatile` field", "A read, an add, a write", "A lost update, with no error"],
         "show": GATES,
         "set": {"count": {"value": "41", "bad": False}},
         "code": {"title": "The visitor count", "lines": ["private volatile int visitors;", "", "void onVisitor() {", "  visitors++;  // read, add, write", "}"]},
         "beats": [
             B("You like the new lamps, so you buy more electric signs. The next sign shows the number of visitors, and four gates add to it.",
               mark=["count"], line=[0]),
             B("Owen reads forty-one. Before he writes, Bella also reads forty-one.",
               mark=["owen", "bella"], line=[3], move=[["c1", "ping", 300, "back"], ["c2", "ping", 1800, "back"]],
               notes=[["left", "Owen reads 41", "plain"], ["right", "Bella reads 41", "plain"]]),
             B("Owen writes forty-two, and then Bella writes forty-two. Two visitors came in, and the number went up by one.",
               mark=["count"], set={"count": {"value": "42", "bad": True}}, move=[["c1", "write", 300], ["c2", "write", 1800]],
               notes=[["low", "two visitors, one more", "danger"]]),
             B("Plus plus is three steps: a read, an add and a write. Volatile makes each step visible, but it does not join the steps.",
               mark=["count"], line=[3], notes=[["low", "a lost update, with no error", "danger"]]),
         ]},
        {"part": 1, "title": "The volatile counter lost more than half",
         "chips": ["Four threads, 1,000,000 each", "Four kinds of counter", "1,600,256 of 4,000,000"],
         "show": GATES,
         "set": {"count": {"value": "42", "bad": True}},
         "code": {"title": "Output of VolatileCounterDemo", "lines": ["expected 4,000,000 each", "plain    1,918,740", "volatile 1,600,256", "atomic   4,000,000", "adder    4,000,000"]},
         "beats": [
             B("A test runs four threads, and each thread adds one million to four counters. Make a guess: which counters show four million?",
               mark=["owen", "bella", "g3", "g4"], line=[0], move=[["c1", "write", 300], ["c2", "write", 500], ["c3", "write", 700], ["c4", "write", 900]]),
             B("The volatile counter showed one million six hundred thousand, and the plain counter showed one million nine hundred thousand.",
               voice="The volatile counter showed one million, six hundred thousand, two hundred fifty-six. The plain counter showed one million, nine hundred eighteen thousand, seven hundred forty.",
               mark=["count"], line=[1, 2], notes=[["low", "volatile: 1,600,256 of 4,000,000", "danger"]]),
             B("In three launches, each of the two lost more than half of the visitors. Volatile was not better than plain.",
               mark=["count"], line=[1, 2], notes=[["right", "each lost more than half", "danger"]]),
         ]},
        {"part": 1, "title": "A counter with one button does the three steps",
         "chips": ["`incrementAndGet()`", "One step for other threads", "`++` on a plain or `volatile` field"],
         "show": GATES,
         "set": {"count": {"value": "42", "bad": False}},
         "code": {"title": "The fix", "lines": ["private final AtomicInteger visitors =", "    new AtomicInteger();", "", "void onVisitor() {", "  visitors.incrementAndGet();", "}", "", "atomic 4,000,000   adder 4,000,000"]},
         "beats": [
             B("So you put a counter with one button on the sign. One press reads, adds and writes.",
               mark=["count"], set={"count": {"value": "43", "stamp": "+1"}}, move=[["c1", "write", 600], ["c2", "write", 1400]]),
             B("In the code, that is an atomic integer. An atomic operation is one that other threads see as not started or as complete.",
               mark=["count"], line=[0, 1, 4], notes=[["low", "incrementAndGet(): one step", "mint"]]),
             B("The atomic integer showed exactly four million in each launch, and so did the long adder.",
               mark=["count"], line=[7], notes=[["low", "atomic: 4,000,000 of 4,000,000", "mint"]]),
             B("The documentation prefers a long adder when many threads add to a sum for statistics.",
               mark=["count"], line=[7]),
         ]},
        # ---- part 2: check-then-act
        {"part": 2, "title": "Owen and Bella sell the last seat two times",
         "chips": ["`if (status != SEAT_LEFT) return;`", "Two threads pass the check", "Two children, one seat"],
         "show": TRAIN,
         "set": {"train": {"people": 3}},
         "code": {"title": "LastSeatDemo.java", "lines": ["volatile int status = SEAT_LEFT;", "volatile int sold;", "", "void sell() {", "  if (status != SEAT_LEFT) return;", "  sold = sold + 1;", "  status = FULL;", "}"]},
         "beats": [
             B("The zoo train has one free seat, and an electric sign says so. Owen and Bella sell the tickets.",
               mark=["train"], line=[0]),
             B("Owen looks at the sign: one seat. Bella looks too: one seat.",
               mark=["owen", "bella"], line=[4], move=[["t1", "ping", 300], ["t2", "ping", 1600]]),
             B("Each one sells a ticket, and then the sign changes to full. Two children run to one seat.",
               mark=["train"], line=[5, 6], remove=["two"], set={"train": {"people": 5}},
               move=[["t1", "req", 400], ["t2", "req", 900]], notes=[["low", "the last seat, sold two times", "danger"]]),
             B("The sign was correct each time. But the check and the sale are two steps, and a second thread can come between them.",
               mark=["owen", "bella"], line=[4, 5]),
             B("This fault has the name check-then-act. The code tests a condition, and then it acts as if the condition still holds.",
               mark=["train"], notes=[["low", "check-then-act", "sand"]]),
         ]},
        {"part": 2, "title": "One key makes the check and the sale one step",
         "chips": ["`synchronized void sell()`", "15,670 to 32,880 tours", "`max = Math.max(max, x)`"],
         "show": ["train", "owen", "bella", "key"],
         "set": {"train": {"people": 4}},
         "code": {"title": "Output of LastSeatDemo", "lines": ["sold two times, of 524,288 tours:", "      volatile   with a lock", "run 1   31,817             0", "run 2   17,221             0", "run 3   24,005             0"]},
         "beats": [
             B("A test ran this sale on 524,288 tours. The tours with volatile fields sold the last seat two times in up to thirty-two thousand.",
               voice="A test ran this sale on five hundred twenty-four thousand, two hundred eighty-eight tours. The tours with volatile fields sold the last seat two times in up to thirty-two thousand eight hundred eighty.",
               mark=["train"], line=[0, 2, 3, 4], notes=[["low", "volatile: 15,670 to 32,880 tours", "danger"]]),
             B("So only the person with the key looks and sells. In the code, the key is a lock: a synchronized sell method.",
               mark=["key"], move=[["tk", "mine", 300], ["t1", "req", 1500]]),
             B("With the lock, no tour sold the last seat two times.",
               mark=["train"], line=[1], notes=[["low", "with a lock: 0 tours", "mint"]]),
             B("Each statement that reads a volatile field and then writes it has the same fault. An example is `max = Math.max(max, x)`.",
               voice="Each statement that reads a volatile field and then writes it has the same fault. An example is max equals math max of max and x.",
               mark=["owen", "bella"], notes=[["right", "max = Math.max(max, x)", "danger"]]),
             B("Two threads wrote five and nine into one volatile max. The field lost the nine in twenty-eight to three hundred forty-nine trials.",
               mark=["train"], notes=[["right", "lost the 9 in 28 to 349", "danger"]]),
         ]},
        # ---- part 3: when volatile is enough
        {"part": 3, "title": "Ask two questions about each sign",
         "chips": ["Who writes it?", "Does the write use the old value?", "A rule that joins two fields"],
         "show": SIGNS,
         "code": {"title": "The lightest correct tool", "lines": ["one writer, readers: volatile", "many writers, one variable:", "  AtomicInteger or LongAdder", "two fields, one rule: a lock", "immutable, replaced whole:", "  a volatile reference"]},
         "beats": [
             B("So you walk through the zoo with a list. For each sign, you ask: who writes it, and does the write use the old value?",
               mark=["you"]),
             B("One person turns on the closed lamp, and the new state does not use the old state. A volatile field is sufficient.",
               mark=["s1"], line=[0], move=[["y1", "ping", 400]], notes=[["left", "one writer: volatile", "mint"]]),
             B("Many gates add to one number. That needs the button: an atomic class.",
               mark=["s2"], line=[1, 2], move=[["y2", "ping", 400]], notes=[["right", "many writers: atomic", "mint"]]),
             B("The seats and the word full belong together. One rule joins two fields, so that needs the key.",
               mark=["s3"], line=[3], move=[["y3", "ping", 400]], notes=[["low", "two fields, one rule: a lock", "mint"]]),
             B("Nobody changes the plan of the day. You hang up a full new plan, so a volatile reference is sufficient.",
               mark=["s4"], line=[4, 5], move=[["y4", "ping", 400]]),
         ]},
        {"part": 3, "title": "A key for the writers, and free reads",
         "chips": ["`synchronized void apply()`", "`volatile long balance`", "`+=` with no lock loses updates"],
         "show": ["count", "owen", "bella", "g4", "key"],
         "set": {"count": {"value": "43", "bad": False}},
         "code": {"title": "Rare writes, frequent reads", "lines": ["private volatile long balance;", "", "long balance() {", "  return balance;       // one read", "}", "synchronized void apply(long d) {", "  balance += d;         // with the lock", "}"]},
         "beats": [
             B("One mix of two tools helps when writes are rare and reads are frequent.",
               mark=["count"]),
             B("The writers take the key before they change the number. In the code, the write method is synchronized, so plus equals is safe.",
               mark=["key"], line=[5, 6], move=[["kc", "mine", 300], ["c1", "write", 1600]]),
             B("A reader only looks at the sign. It does one volatile read, and it waits for no lock.",
               mark=["g4"], line=[0, 3], move=[["c4", "ping", 300, "back"]]),
             B("A test ran this class with four threads, and each thread applied one, one million times. The balance was four million in each of three runs.",
               mark=["count"], notes=[["low", "4,000,000 in 3 runs of 3", "mint"]]),
         ]},
        # ---- part 4: a volatile reference covers the reference only
        {"part": 4, "title": "The arrow is electric, and the plan is paper",
         "chips": ["`volatile boolean[] open`", "Plain elements behind it", "Still in the loop after 3 seconds"],
         "show": ARROW,
         "set": {"pa": {"rows": ["seals", "bears"]}},
         "code": {"title": "VolatileArrayDemo", "lines": ["static volatile boolean[] open =", "    new boolean[4];", "", "// gate:  while (!open[0]) { }", "// main, 1 s later:", "open[0] = true;   // not a volatile write", "", "gate thread still waiting 3 s later? true"]},
         "beats": [
             B("An electric arrow shows the visitors the plan of the day. It points at plan A, on paper.",
               mark=["arrow"], move=[["wa", "ping", 600], ["aa", "ping", 1800]]),
             B("Owen changes one line of that paper. The arrow does not change, so the visitors see nothing, and they wait.",
               mark=["pa"], set={"pa": {"rows": ["!lions", "bears"]}}, move=[["oo", "write", 300], ["wa", "ping", 2200, "back"]]),
             B("In the code, the arrow is a volatile reference, and the paper is the object behind it. Volatile covers the field only.",
               mark=["arrow", "pa"], line=[0, 1], notes=[["left", "volatile covers the reference", "sand"]]),
             B("A volatile array is the same, because each element is plain. Main set the first element after one second.",
               mark=["pa"], line=[3, 4, 5]),
             B("In each of three runs, the gate thread still waited three seconds later.",
               mark=["wait"], line=[7], notes=[["low", "open[0] = true: still waiting after 3 s", "danger"]]),
         ]},
        {"part": 4, "title": "Hang up a new plan, then turn the arrow",
         "chips": ["`List.copyOf(fresh)`", "`AtomicIntegerArray`", "553 bad reads on ARM"],
         "show": ARROW,
         "set": {"pa": {"rows": ["!lions", "bears"]}},
         "code": {"title": "The first fix", "lines": ["volatile List<Tour> tours = List.of();", "", "void replaceTours(List<Tour> fresh) {", "  tours = List.copyOf(fresh);", "}  // one volatile write", "", "// or: AtomicIntegerArray,", "//     ConcurrentHashMap"]},
         "beats": [
             B("A sample test of the OpenJDK shows the same fault with an object. On an ARM computer, a reader got zero in five hundred fifty-three of about four hundred seventy-eight million samples.",
               mark=["pa"], notes=[["right", "553 of about 478 million", "danger"]]),
             B("Two fixes are correct. First, Owen writes a full new plan, and then he turns the arrow to it.",
               mark=["arrow"], remove=["pa"], add=["pb"], set={"arrow": {"value": "Plan B"}}, move=[["oo", "write", 600], ["ab", "ping", 2000]]),
             B("In the code, you build a new immutable object, and you publish it with one write of the volatile field.",
               mark=["arrow"], line=[2, 3, 4], notes=[["low", "tours = List.copyOf(fresh)", "mint"]]),
             B("Second, use a class that makes each element safe, such as an atomic integer array or a concurrent hash map.",
               mark=["pb"], line=[6, 7]),
             B("With an atomic integer array, the gate thread saw the write and stopped, in three runs of three.",
               mark=["wait"], move=[["wa", "ping", 400]], notes=[["low", "atomic array: 3 runs of 3", "mint"]]),
         ]},
        # ---- the limit and the return
        {"part": 4, "title": "Volatile on each field is a quick fix that fails",
         "chips": ["`PaymentSession`", "Two tests still failed", "296,361 of 1,600,000"],
         "show": SIGNS,
         "set": {"s1": {"fresh": True, "on": True}},
         "beats": [
             B("The usual mistake is a quick fix: volatile on each field of a class that has a race.",
               mark=["you"], move=[["y1", "write", 300], ["y2", "write", 600], ["y3", "write", 900], ["y4", "write", 1200]]),
             B("In the lab, a payment class with no volatile failed four tests of five.",
               mark=["s2"], notes=[["left", "no volatile: 4 tests of 5 failed", "danger"]]),
             B("With volatile on each of its five fields, two tests still failed. The counter of attempts showed 296,361 of 1,600,000.",
               voice="With volatile on each of its five fields, two tests still failed. The counter of attempts showed two hundred ninety-six thousand of one million six hundred thousand.",
               mark=["s2", "s3"], notes=[["right", "296,361 of 1,600,000", "danger"]]),
             B("The fix is one question for each field: who writes it, and does the write use a value that the thread read?",
               mark=["you"], notes=[["low", "who writes it, and from what?", "sand"]]),
         ]},
        {"part": 4, "title": "Each sign gets the tool that it needs",
         "chips": ["`volatile`, atomic or a lock", "Both sides use the same tool", "A `++` on a `volatile` field"],
         "show": PATH,
         "set": {"la": {"on": True, "fresh": True}, "lb": {"on": True, "fresh": True}},
         "beats": [
             B("Back on the path: two new lamps, and the tigers cross alone. On the train, each child has a seat.",
               mark=["tiger", "la", "lb"], move=[["oa", "write", 300], ["ob", "ping", 1500]]),
             B("Volatile gives visibility, order and one sequence. It does not join a read and a write, and it covers only the field.",
               mark=["la", "lb"], notes=[["low", "visible, in order, not joined", "mint"]]),
             B("In your code, look for each volatile field with a plus plus, a check and then a write, or a list that changes.",
               mark=["class"], notes=[["low", "++, check then write, a list?", "sand"]]),
         ]},
    ],
}

for st in STORY["steps"]:
    if st["show"] == PATH:   # the low slot covers the name of the lamp of Bella: use the free corner
        for b in st["beats"]:
            for n in b.get("notes", []):
                if n[0] == "low":
                    n[0] = "bl"

out = ROOT / "content/story/jmm-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
