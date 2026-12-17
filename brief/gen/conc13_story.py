#!/usr/bin/env python3
"""The story video of conc-13, "Testing and debugging concurrent code": writes content/story/conc-13.json
(rules: brief/STORY.md).

The plan:
- The place: your stadium, on an evening when the match is off and a crowd wants its money back at the refund desk.
- The people: Alex, at the refund desk; Rachel, who tests the desk; the customers have no names.
- The stake: the desk pays more than the price of a ticket, a test is red one time in a hundred with correct code, the
  desk calls the main office eight times, and in the middle of the evening nothing moves.
- The steps of the idea: a stress test makes the threads collide; check an invariant after join() with a time limit;
  wait for the event, not for a time; hold a thread at a known point with a latch; let jcstress run one small test
  millions of times; a thread dump shows what each thread waits for; a JFR recording shows who waited and for how
  long (the seven parts of the lesson, in order).
- The first fix that fails: a test with two people who never meet; then a sleep before the check; then a sleep test of
  the cache that is green in 19 of 20 runs.
- The turn: a gate that lets eight people go together; a bell in place of a clock; a fake main office that holds the
  first call; a photo and a film of the desks.
- The real thing: NaiveVsStress, RefundRace, SleepVsLatch, LoadsOnce, RefundCounterRace with jcstress, StuckTills
  with jcmd, and JfrContention with jfr, with code and output in code panels.
- The cost or the limit: a pass only says that this run found no failure; an interesting result of jcstress is not sure
  to show; one dump is one moment; the recording has no event for a deadlock.
- The return: the next match is off, Alex pays, and the total is correct. In your tests, look for a sleep before a
  check, and for a test with two threads and no start line.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def words_of(code):
    c = code.replace("()", "").replace(".", " ").replace("::", " ")
    c = re.sub(r"([a-z])([A-Z])", r"\1 \2", c)
    c = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", c)
    return c.lower()


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice is None and "`" in say:
        voice = re.sub(r"`([^`]+)`", lambda m: words_of(m.group(1)), say)
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


GATE = ["gate", "crowd", "alex", "rachel", "res"]
DESKS = ["t0", "t1", "t2", "t3"]

STORY = {
    "slug": "conc-13", "lesson": "conc-13", "section": 0,
    "title": "A gate, a bell and a photo: how to test and debug concurrent code",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric stadium. A gate stands in the middle. Customers stand in front of it, and the refund desk of Alex is behind it. Rachel, the tester, stands at the right, and a board with a result stands at the left.",
    "legend": [["a person", "req"], ["a look", "ping"], ["an event", "msg"], ["a wrong payment", "poison"]],
    "view": {"wide": [-350, -214, 700, 428], "phone": [-170, -214, 340, 448]},
    "slots": {"left": {"wide": [-196, -192]}, "right": {"wide": [196, -192]}, "low": {"wide": [0, 190]}},
    "things": {
        "gate": {"kind": "CountGate", "at": [0, 0], "name": "Gate", "opts": {"open": True}},
        "crowd": {"kind": "Crowd", "at": [0, -13], "name": "Customers", "opts": {"people": 2, "face": "right"}},
        "alex": {"kind": "ServiceDesk", "at": [0, 13], "name": "Alex", "opts": {"sign": "Refund", "shirt": "blue", "skin": "light", "hair": "#a5632f"}},
        "rachel": {"kind": "Person", "at": [13, 0], "name": "Rachel", "opts": {"face": "left", "shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True, "glasses": True}},
        "res": {"kind": "BidBoard", "at": [-13, 0], "name": "Failed tests", "opts": {"value": ""}},
        "book": {"kind": "Ledger", "at": [0, 0], "name": "Refund book", "tag": "over", "opts": {"rows": 4}},
        "clock": {"kind": "AlarmClock", "at": [-13, 0], "name": "3 ms"},
        "bell": {"kind": "Bell", "at": [0, -13], "name": "Bell of Alex"},
        "tel": {"kind": "Telephone", "at": [0, 0], "name": "Main office", "opts": {"state": "down"}},
        "mach": {"kind": "Adder", "at": [0, 0], "name": "Test machine", "tag": "over"},
        "lost": {"kind": "BidBoard", "at": [0, -13], "name": "Lost refunds", "opts": {"value": ""}},
        "t0": {"kind": "ServiceDesk", "at": [0, 0], "name": "Desk 0: Alex", "opts": {"sign": "Refund", "shirt": "blue", "skin": "light", "hair": "#a5632f"}},
        "t1": {"kind": "ServiceDesk", "at": [0, -13], "name": "Desk 1", "opts": {"sign": "Refund", "shirt": "green", "skin": "mid"}},
        "t2": {"kind": "ServiceDesk", "at": [13, 0], "name": "Desk 2", "opts": {"sign": "Refund", "shirt": "orange", "skin": "deep", "hair": "#1f1a17"}},
        "t3": {"kind": "ServiceDesk", "at": [-13, 0], "name": "Desk 3", "opts": {"sign": "Refund", "shirt": "purple", "skin": "light", "hair": "#5a3a24"}},
        "photo": {"kind": "Photo", "at": [0, 13], "name": "Photo", "tag": "over"},
        "cam": {"kind": "Camera", "at": [0, 13], "name": "Camera", "tag": "over"},
    },
    "links": {
        "cg": ["crowd", "gate"], "ga": ["gate", "alex"], "rg": ["rachel", "gate", {"variant": "dashed"}],
        "ab": ["alex", "book"], "rb": ["rachel", "book"], "bb": ["bell", "book", {"variant": "dashed"}],
        "ct": ["crowd", "tel"], "ta": ["alex", "tel"], "rt": ["rachel", "tel", {"variant": "dashed"}],
        "rm": ["rachel", "mach"], "ml": ["mach", "lost", {"variant": "dashed"}],
        "k1": ["t1", "t0"], "k2": ["t2", "t0"], "k3": ["t3", "t0"],
        "kp": ["photo", "t0", {"variant": "dashed"}], "kc": ["cam", "t0", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: a stress test
        {"part": 0, "title": "The match is off, and the refunds are wrong",
         "chips": ["A test of the refund desk", "A crowd at the desk", "A total that is wrong"],
         "show": GATE,
         "set": {"crowd": {"people": 8}},
         "beats": [
             B("The match is off this evening, and a crowd at your stadium wants its money back. Alex works at the refund desk.",
               mark=["crowd", "alex"], move=[["cg", "req", 0], ["ga", "req", 800]]),
             B("At the end of the evening, his total is wrong. But Rachel tested the desk, and her test was green.",
               mark=["rachel"], move=[["ga", "poison", 0]], notes=[["low", "a green test, a wrong total", "danger"]]),
             B("In the code, each customer is a thread, and the desk is the code under test. How can a test find this bug?",
               mark=["alex"], notes=[["left", "a customer is a thread", "sand"]]),
         ]},
        {"part": 0, "title": "Two people in the test never meet",
         "chips": ["2 threads × 1,000 hits", "The first thread ends early", "A green test, a real bug"],
         "show": GATE,
         "code": {"title": "NaiveVsStress, and its output", "lines": [
             "Thread a = new Thread(() -> 1,000 hits);", "Thread b = new Thread(() -> 1,000 hits);",
             "a.start(); b.start();", "a.join(); b.join();", "assertThat(c.count).isEqualTo(2_000);", "",
             "naive test (2 threads x 1,000,", "  no start line): failed 2 of 20 runs"]},
         "beats": [
             B("The bug is a counter with count plus plus. That is three steps: read, add and write.",
               mark=["alex"]),
             B("Rachel tested it with two people, and each person made one thousand refunds.",
               mark=["rachel"], line=[0, 1, 2, 3, 4], move=[["cg", "req", 0], ["ga", "req", 700]]),
             B("Make a guess: how often does this test fail in twenty runs?", mark=["res"]),
             B("In three runs of the demo, it failed zero, six and two times. The bug was there each time.",
               mark=["res"], line=[6, 7], set={"res": {"value": "2"}}, notes=[["low", "failed 0, 6 and 2 of 20", "danger"]]),
             B("The first person was done before the second person came. So the test ran one thread at a time.",
               mark=["crowd"], set={"res": {"value": "2"}}, move=[["cg", "req", 0], ["ga", "req", 600], ["cg", "req", 1600], ["ga", "req", 2200]]),
         ]},
        {"part": 0, "title": "A gate lets eight people go together",
         "chips": ["`CountDownLatch go = new ...(1)`", "8 threads × 100,000 hits", "One round is one sample"],
         "show": GATE,
         "set": {"crowd": {"people": 8}, "gate": {"open": False, "count": "1"}},
         "code": {"title": "NaiveVsStress, and its output", "lines": [
             "CountDownLatch go = new CountDownLatch(1);", "// each of 8 threads:", "go.await();   // the start line",
             "for (i < 100_000) c.hit();", "// main:", "go.countDown(); // all go together", "",
             "stress test: failed 20 of 20 runs"]},
         "beats": [
             B("So Rachel uses eight people, and a gate holds them at a start line.",
               mark=["gate", "crowd"], line=[0, 2], notes=[["left", "the gate is a latch", "sand"]]),
             B("The gate opens for all of them at the same moment. In the code, the gate is a `CountDownLatch` of one.",
               "The gate opens for all of them at the same moment. In the code, the gate is a count down latch of one.",
               mark=["gate"], line=[5], set={"gate": {"open": True, "count": "0"}},
               move=[["cg", "req", 0], ["cg", "req", 150], ["cg", "req", 300], ["ga", "req", 900], ["ga", "req", 1050]]),
             B("Each person makes one hundred thousand refunds, so the threads overlap for most of the run. Eight threads have twenty-eight pairs that can meet.",
               mark=["crowd"], line=[3], set={"gate": {"open": True, "count": "0"}}),
             B("She repeats the round twenty times, each with a new desk. The test failed twenty of twenty times.",
               mark=["res"], line=[7], set={"gate": {"open": True, "count": "0"}, "res": {"value": "20"}},
               notes=[["low", "failed 20 of 20", "mint"]]),
             B("That is a stress test: code on many threads together, many times, to make a race show.",
               mark=["res"], set={"gate": {"open": True, "count": "0"}, "res": {"value": "20"}},
               notes=[["right", "a stress test", "sand"]]),
         ]},
        # ---- part 1: an invariant after join()
        {"part": 1, "title": "The desk paid 160 for a ticket of 100",
         "chips": ["Read, check, then act", "A second refund in the gap", "More refund than sale"],
         "show": GATE,
         "set": {"crowd": {"people": 8}, "res": {"name": "Paid, in cents"}},
         "code": {"title": "RefundRace.java", "lines": [
             "long already = refunded.getOrDefault(id,0L);", "if (already + cents > 10_000) return false;",
             "writeAuditLine();          // a slow step", "refunded.put(id, already + cents);"]},
         "beats": [
             B("But how does Rachel see that a refund was wrong? She checks one fact that is always true.",
               mark=["rachel"]),
             B("The refunds for one sale do not add up to more than the sale. A fact that is true for each possible timing is an invariant.",
               mark=["res"], notes=[["right", "an invariant", "sand"]]),
             B("Alex looks at the sum, then he writes a line for the audit, and then he pays. Between the steps, a second customer comes.",
               mark=["alex"], line=[0, 1, 2, 3], move=[["cg", "req", 0], ["ga", "req", 600], ["cg", "req", 1300], ["ga", "poison", 1900]]),
             B("Eight threads asked for two thousand refunds of one cent each, for a sale of ten thousand cents.",
               mark=["crowd"]),
             B("When all are gone, Rachel looks. Each of sixteen thousand refunds was approved, so the desk paid one hundred sixty for a sale of one hundred.",
               mark=["res"], set={"res": {"value": "16,000", "bad": True}}, notes=[["low", "16,000 of 10,000 cents", "danger"]]),
         ]},
        {"part": 1, "title": "Check after join, and give the test a limit",
         "chips": ["The invariant after `join()`", "`@Timeout` on the test", "A pass is not a proof"],
         "show": GATE,
         "set": {"crowd": {"people": 8}, "res": {"name": "Paid, in cents", "value": "16,000", "bad": True}},
         "code": {"title": "Output of RefundRace (cut)", "lines": [
             "check-then-act, usual test:", "  failed 1 of 20, most 12,000 of 10,000", "check-then-act, stress test:",
             "  failed 20 of 20, most 16,000 of 10,000", "one compute(), stress test:", "  failed 0 of 20, most 10,000 of 10,000"]},
         "beats": [
             B("The usual test with two people failed one of twenty rounds. The stress test failed each round.",
               mark=["res"], line=[0, 1, 2, 3]),
             B("Now Alex looks and pays in one step: one `compute` call. The stress test failed zero of twenty rounds.",
               "Now Alex looks and pays in one step: one compute call. The stress test failed zero of twenty rounds.",
               mark=["alex"], line=[4, 5], set={"res": {"value": "10,000", "bad": False}}, notes=[["low", "compute(): 10,000 at most", "mint"]]),
             B("Rachel checks the invariant after `join`. `join` waits for the threads, and it makes their writes visible.",
               "Rachel checks the invariant after join. Join waits for the threads, and it makes their writes visible.",
               mark=["rachel"], set={"res": {"value": "10,000", "bad": False}}),
             B("Her test also has a time limit, with the `@Timeout` of JUnit. If the desk hangs, the test fails after some seconds.",
               "Her test also has a time limit, with the timeout annotation of J unit. If the desk hangs, the test fails after some seconds.",
               mark=["rachel"], set={"res": {"value": "10,000", "bad": False}}, notes=[["right", "@Timeout", "plain"]]),
             B("Read a pass correctly. A stress test can show that a race is there, and it cannot show that no race is there.",
               mark=["res"], set={"res": {"value": "10,000", "bad": False}}, notes=[["right", "@Timeout", "plain"], ["right", "a pass is not a proof", "danger"]]),
         ]},
        # ---- part 2: wait for the event
        {"part": 2, "title": "A clock before the check is a guess",
         "chips": ["`Thread.sleep(3)`, then assert", "The line is not there yet", "A flaky test"],
         "show": ["book", "alex", "rachel", "clock", "bell"],
         "set": {"book": {"rows": 3}},
         "code": {"title": "SleepVsLatch, and its output", "lines": [
             "worker.submit(refund);", "Thread.sleep(3);       // a guess", "assertThat(status).isEqualTo(RECORDED);", "",
             "busy threads: 12", "sleep(3 ms), then assert:", "  failed 1 of 100, in 405 ms"]},
         "beats": [
             B("After each refund, Alex writes a line in a book, in the background. Rachel wants to check that line.",
               mark=["book"], move=[["ab", "req", 0], ["rb", "ping", 1300, "back"]]),
             B("The line takes about two milliseconds. So she sets a clock to three milliseconds, and then she looks.",
               mark=["clock"], line=[0, 1, 2], set={"clock": {"ringing": True}}, move=[["rb", "ping", 900, "back"]]),
             B("On a busy evening, the line is not there. Twelve busy threads kept the computer busy, as on a build server.",
               mark=["book"], line=[4], set={"clock": {"ringing": False}}),
             B("The sleep test failed one, one and zero times of one hundred, in three runs. The code was correct each time.",
               mark=["rachel"], line=[5, 6], notes=[["low", "failed 1, 1 and 0 of 100", "danger"]]),
             B("A test that passes or fails with no change of the code is a flaky test. Nobody can repeat the failure.",
               mark=["rachel"], notes=[["right", "a flaky test", "sand"]]),
             B("A sleep of ten milliseconds failed zero times. But the hundred tests took more than one second.",
               mark=["clock"], notes=[["low", "sleep 10 ms: 0 failed, 1,381 ms", "danger"]]),
         ]},
        {"part": 2, "title": "Rachel waits for the bell, and not the clock",
         "chips": ["`recorded.await(10, SECONDS)`", "Wait for the event", "A limit far above each real time"],
         "show": ["book", "alex", "rachel", "clock", "bell"],
         "set": {"book": {"rows": 3}},
         "code": {"title": "Wait for the event", "lines": [
             "var recorded = new CountDownLatch(1);", "ledger.onRecorded(i->recorded.countDown());",
             "worker.submit(refund);", "assertThat(recorded.await(10, SECONDS))", "    .isTrue();", "",
             "latch.await(5 s): failed 0 of 100, in 215 ms"]},
         "beats": [
             B("So Alex rings a bell when the line is in the book. Rachel waits for the bell, and then she looks.",
               mark=["bell"], set={"bell": {"ringing": True}, "book": {"rows": 4}}, move=[["ab", "req", 0], ["bb", "msg", 900, "back"], ["rb", "ping", 1900, "back"]]),
             B("In the code, the bell is a latch of one. The code under test counts it down when the record is done.",
               mark=["bell"], line=[0, 1], set={"book": {"rows": 4}}, notes=[["left", "the bell is a latch", "sand"]]),
             B("The test waits on the latch, with a limit far above each real time.",
               mark=["rachel"], line=[3, 4], set={"book": {"rows": 4}}),
             B("The latch test failed zero of one hundred times, and it took two hundred twelve to two hundred twenty-one milliseconds.",
               mark=["rachel"], line=[6], set={"book": {"rows": 4}}, notes=[["low", "latch: 0 failures, 212 to 221 ms", "mint"]]),
             B("It is as fast as the code. When it fails, the cause is clear: the event did not come in ten seconds.",
               mark=["bell"], set={"book": {"rows": 4}}),
         ]},
        # ---- part 3: hold a thread at a known point
        {"part": 3, "title": "Eight people ask for one price, and luck helps",
         "chips": ["`get`, load, then `put`", "The first call ends early", "Green in 19 of 20 runs"],
         "show": ["tel", "crowd", "alex", "rachel", "res"],
         "set": {"crowd": {"people": 8}, "res": {"name": "Calls"}},
         "code": {"title": "Output of LoadsOnce (cut)", "lines": [
             "get then put,    sleep test: passed 19 of 20", "get then put,    held test : passed 0 of 20",
             "  most loads in one run: 8", "computeIfAbsent, sleep test: passed 20 of 20", "computeIfAbsent, held test : passed 20 of 20"]},
         "beats": [
             B("Eight people ask for the price of one ticket. Alex must call the main office one time, and not eight times.",
               mark=["tel"], move=[["ct", "req", 0], ["ta", "req", 1300]]),
             B("The old desk calls `get`, then the main office, then `put`. A correct desk uses `computeIfAbsent`.",
               "The old desk calls get, then the main office, then put. A correct desk uses compute if absent.",
               mark=["alex"]),
             B("Most of the time, the first call is done before the second person asks.",
               mark=["alex"], set={"res": {"value": "1"}}),
             B("A test slept one hundred milliseconds and counted the calls. For the old desk, it was green in nineteen of twenty runs.",
               mark=["res"], line=[0], set={"res": {"value": "1"}}, notes=[["low", "a sleep test: green 19 of 20", "danger"]]),
             B("A stress test needs luck in each round. For some bugs, you can take the luck out.", mark=["rachel"]),
         ]},
        {"part": 3, "title": "Rachel holds the first call until all wait",
         "chips": ["A fake with two latches", "The caller waits at a known point", "A test with no luck"],
         "show": ["tel", "crowd", "alex", "rachel", "res"],
         "set": {"crowd": {"people": 8}, "res": {"name": "Calls", "value": "1"}},
         "code": {"title": "A fake that holds its caller", "lines": [
             "class SlowBank implements Bank {", "  final CountDownLatch inCall = ...(1);", "  final CountDownLatch release = ...(1);",
             "  public Approval check(Payment p) {", "    inCall.countDown(); // 1. in the call", "    release.await();    // 2. stay here",
             "    return Approval.YES;", "  } }"]},
         "beats": [
             B("So Rachel plays the main office. She takes the first call, and she gives no answer until all eight people wait.",
               mark=["rachel", "tel"], set={"tel": {"state": "up"}}, move=[["rt", "msg", 0], ["ct", "req", 900], ["ct", "req", 1300], ["ct", "req", 1700]]),
             B("In the code, the main office is a fake with two latches. It counts down `inCall`, and then it waits on `release`.",
               "In the code, the main office is a fake with two latches. It counts down in call, and then it waits on release.",
               mark=["tel"], line=[1, 2, 4, 5], set={"tel": {"state": "up"}}, notes=[["left", "a fake that waits", "sand"]]),
             B("The test waits on `inCall`, so it knows that one thread is in the call. Then it opens `release`.",
               "The test waits on in call, so it knows that one thread is in the call. Then it opens release.",
               mark=["rachel"], line=[4, 5], set={"tel": {"state": "up"}}),
             B("Now the old desk made eight calls, in each of sixty runs. The correct desk passed each time.",
               mark=["res"], set={"res": {"value": "8", "bad": True}, "tel": {"state": "down"}},
               notes=[["low", "the held test: 8 calls", "mint"]]),
             B("When the code has no place for a latch, look at the state of the threads again and again, with a time limit.",
               mark=["rachel"], set={"res": {"value": "8", "bad": True}}),
         ]},
        # ---- part 4: jcstress
        {"part": 4, "title": "A machine plays two customers billions of times",
         "chips": ["`@JCStressTest`, `@Actor`", "One small test, many samples", "A race too small to hold"],
         "show": ["mach", "rachel", "lost"],
         "code": {"title": "RefundCounterRace.java (cut)", "lines": [
             "@JCStressTest", "@Outcome(id = \"1, 1\",", "  expect = ACCEPTABLE_INTERESTING)", "@State",
             "public class RefundCounterRace {", "  int refunds;", "  @Actor void actor1(II_Result r) { ... }",
             "  @Actor void actor2(II_Result r) { ... }"]},
         "beats": [
             B("Some errors are so small that no person can hold them. So Rachel gives the work to a machine.",
               mark=["mach"], move=[["rm", "req", 0]]),
             B("The machine is J C stress, a test tool of the OpenJDK project. It runs one small test many millions of times, and it counts each result.",
               mark=["mach"], line=[0], notes=[["left", "the machine is jcstress", "sand"]]),
             B("The test has shared state, and two actor methods that run at the same time. Each actor adds one to a refund counter.",
               mark=["mach"], line=[3, 4, 5, 6, 7]),
             B("Each actor writes what it saw into a result object. One result with a label is an outcome.",
               mark=["lost"], line=[1, 2]),
             B("Acceptable is a correct result. Interesting is a result that the test permits and wants you to see, usually the race.",
               mark=["lost"], line=[2], notes=[["right", "ACCEPTABLE, INTERESTING", "plain"]]),
         ]},
        {"part": 4, "title": "One refund was lost in almost half the samples",
         "chips": ["`FORBIDDEN` fails the test", "3,194,811,014 samples", "A result that does not show"],
         "show": ["mach", "rachel", "lost"],
         "code": {"title": "Output of jcstress (cut)", "lines": [
             "RESULT        SAMPLES    FREQ  EXPECT", "  1, 1  1,399,170,833  43.80%  Interesting",
             "  1, 2    884,840,942  27.70%  Acceptable", "  2, 1    910,799,239  28.51%  Acceptable"]},
         "beats": [
             B("Make a guess: in how many samples did the two actors both read zero?", mark=["lost"]),
             B("The run took thirty-seven seconds and had more than three billion samples. One refund was lost in almost half of them.",
               mark=["lost"], line=[1], set={"lost": {"value": "43.80%", "bad": True}}, move=[["ml", "poison", 0]],
               notes=[["low", "43.80% of 3,194,811,014", "danger"]]),
             B("With an atomic counter, the machine printed no interesting result.", mark=["mach"], line=[2, 3]),
             B("Rachel marks the lost refund as forbidden. Then one such sample makes the test red.",
               mark=["rachel"], notes=[["right", "FORBIDDEN: one sample fails", "mint"]]),
             B("The results change with the processor and with the load. An interesting result is permitted, and it is not sure to show.",
               mark=["mach"], notes=[["right", "FORBIDDEN: one sample fails", "mint"], ["right", "not sure to show", "plain"]]),
         ]},
        # ---- part 5: a thread dump
        {"part": 5, "title": "The photo shows who has the key",
         "chips": ["`jcmd <pid> Thread.print -l`", "A thread waits for an address", "All desks stand still"],
         "show": DESKS + ["photo"],
         "code": {"title": "Part of a dump of StuckTills", "lines": [
             "\"till-0\"  TIMED_WAITING (sleeping)", "  at StuckTills.slowCall(...:18)", "  Locked ownable synchronizers:",
             "  - <0x...bbe8> (a ReentrantLock...)", "", "\"till-1\"  WAITING (parking)", "  - parking to wait for <0x...bbe8>"]},
         "beats": [
             B("The stadium has four refund desks, and one key for the money box. In the middle of the evening, nothing moves.",
               mark=["t0"], move=[["k1", "kill", 0, "back"], ["k2", "kill", 200, "back"], ["k3", "kill", 400, "back"]]),
             B("Do not send everybody home. That is a restart, and it deletes the evidence.", mark=["t1", "t2"]),
             B("Take a photo. In the code, the photo is a thread dump: each thread with its name, its state and its stack.",
               mark=["photo"], move=[["kp", "ping", 0, "back"]], notes=[["left", "the photo is a thread dump", "sand"]]),
             B("The tool `jcmd` of the JDK takes it from a program that runs. You give it the number of the process.",
               "The tool J C M D of the JDK takes it from a program that runs. You give it the number of the process.",
               mark=["photo"]),
             B("Read it from the thread that waits. Desk one is in the state WAITING (parking), for the lock at the address that ends in bbe8.",
               "Read it from the thread that waits. Desk one is in the state waiting, for the lock at the address that ends in b b e eight.",
               mark=["t1"], line=[5, 6]),
             B("The same address is in the list of desk zero, so desk zero owns the key. Its stack shows a sleep in a slow call.",
               mark=["t0"], line=[0, 1, 2, 3], set={"t0": {"sleep": True}}, notes=[["low", "till-0 owns the lock", "danger"]]),
         ]},
        {"part": 5, "title": "Three photos show who stands still",
         "chips": ["`cpu=` and `elapsed=`", "Alive, and no work", "One photo is one moment"],
         "show": DESKS + ["photo"],
         "set": {"t0": {"sleep": True}},
         "beats": [
             B("One dump is one photo. So take three dumps, some seconds apart.", mark=["photo"], move=[["kp", "ping", 0, "back"], ["kp", "ping", 1200, "back"]]),
             B("In three dumps, desk one had the same processor time. Its time alive went from three to eleven seconds.",
               mark=["t1"], notes=[["low", "till-1: cpu 0.16 ms each time", "plain"]]),
             B("That thread is alive, and it does no work. A busy thread used more processor time in each photo.",
               mark=["t1"], notes=[["low", "till-1: cpu 0.16 ms each time", "plain"], ["left", "busy-0: 2,812 to 11,066 ms", "plain"]]),
             B("Read the state line first. BLOCKED waits for a synchronized block, and WAITING waits for a lock or a latch.",
               "Read the state line first. Blocked waits for a synchronized block, and waiting waits for a lock or a latch.",
               mark=["photo"], notes=[["right", "read the state line first", "plain"]]),
             B("If the threads are in a deadlock, the end of the dump names the threads of the circle.",
               mark=["photo"]),
         ]},
        # ---- part 6: a JFR recording
        {"part": 6, "title": "The film shows who waited, and for how long",
         "chips": ["`jcmd <pid> JFR.start`, `jfr print`", "Events of each wait", "A monitor with no fair order"],
         "show": DESKS + ["cam"],
         "code": {"title": "Output of JfrContention, and jfr print", "lines": [
             "JavaMonitorEnter: 3 events, 1996 ms waiting", "ThreadPark: 332 events, 1680 ms waiting", "",
             "jdk.JavaMonitorEnter {", "  duration = 997 ms", "  previousOwner = \"ledger-2\"", "  eventThread = \"ledger-4\"", "}"]},
         "beats": [
             B("On an evening that is slow, and not stuck, one photo is not sufficient. So you make a film.",
               mark=["cam"], move=[["kc", "ping", 0, "back"]]),
             B("In the JDK, the film is a recording of the Java Flight Recorder. It records events of the JVM into a file.",
               "In the JDK, the film is a recording of the Java Flight Recorder. It records events of the Java Virtual Machine into a file.",
               mark=["cam"], notes=[["left", "the film is a JFR recording", "sand"]]),
             B("In a test, six threads worked for one second. Three shared a synchronized block, and three shared a ReentrantLock.",
               mark=["t1", "t2", "t3"]),
             B("The lock gave three hundred thirty-two short waits. The monitor gave three waits, and they add up to almost two seconds.",
               mark=["cam"], line=[0, 1], notes=[["low", "monitor: 3 waits, 1,996 ms", "danger"]]),
             B("The longest wait was nine hundred ninety-seven milliseconds of the one second. The owner before it took the key back again and again.",
               mark=["t1"], line=[4, 5, 6], move=[["k1", "kill", 0, "back"]]),
             B("A synchronized block has no fair order, and this is starvation, with numbers. A single dump showed only two blocked threads.",
               mark=["t0"], notes=[["right", "starvation, with numbers", "danger"]]),
             B("One limit: the recording has no event type for a deadlock. For a deadlock, take a thread dump.",
               mark=["cam"], notes=[["right", "starvation, with numbers", "danger"], ["right", "no event for a deadlock", "plain"]]),
         ]},
        # ---- the return
        {"part": 6, "title": "The total is correct at the next match",
         "chips": ["A gate, a bell, a held call", "The test finds the race", "A sleep before a check"],
         "show": GATE,
         "set": {"crowd": {"people": 8}, "res": {"name": "Paid, in cents", "value": "10,000"}},
         "beats": [
             B("The next match is off, and the crowd runs to the desk. Alex pays, and the total is correct.",
               mark=["alex"], move=[["cg", "req", 0], ["ga", "req", 800]], notes=[["low", "10,000 of 10,000 cents", "mint"]]),
             B("Rachel tests with a gate for eight people and a bell in place of a clock. A fake holds the first call.",
               mark=["rachel"]),
             B("When the desks stop, she takes three photos. When they are slow, she makes a film.", mark=["rachel"]),
             B("In your code, look for a sleep before a check, and for a test with two threads and no start line.",
               mark=["rachel"], notes=[["right", "a sleep before a check?", "sand"], ["left", "two threads, no start line?", "sand"]]),
         ]},
    ],
}

# keep about half of the steps with a code panel
for n in (4, 8, 10):
    st = STORY["steps"][n - 1]
    st.pop("code", None)
    for b in st["beats"]:
        b.pop("line", None)

out = ROOT / "content/story/conc-13.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
