#!/usr/bin/env python3
"""The story video of jmm-06, "VarHandles and memory ordering modes": writes content/story/jmm-06.json (rules: brief/STORY.md).

The plan:
- The place: a harbor in winter. The mail boat is the only way to a small island, and a child on the island is ill.
- The people: Leah (the shop clerk who sends the parcels: the writer thread), Meg (the doctor on the island: the reader
  thread) and Karl (a doctor on a second island).
- The stake: the medicine lies in the harbor or on the boat, and Meg waits, or Meg gets the note and an empty box.
- The steps of the idea: a VarHandle puts the access mode on each access, not on the field; four access modes, and each
  mode adds one promise; a loop needs opaque or a stronger mode; release and acquire deliver the data with the flag; a
  test on one computer cannot prove a mode; use an access mode only after a measurement, and almost never (the six
  parts of the lesson, in order).
- The first fix that fails: the word urgent on the box (a volatile field) with no label on the string (a plain get);
  then the label sure (opaque) on the note, and the medicine does not come with it.
- The turn: a label on each parcel and on each look; the label first and a signature (setRelease and getAcquire) on the
  note; and at the end the label book (volatile), because it was not slower.
- The real thing: PlainGetDemo, the SettlementSlot code, ModesDemo, HandoffDemo, ReadyFlagDemo, the runs with only C1,
  and WriteCostDemo, with their output on the test Mac, in code panels.
- The cost or the limit: release and acquire are weaker than volatile, and on the test Mac not faster; a clean test
  with only C1 or on x86 proves no mode; the lab tests passed with the wrong mode.
- The return: the box and the note go into the book, and the child sleeps. In your code, look for each VarHandle and
  each weak mode, and ask for the measurement and the jcstress test behind it.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/jmm-06.json").read_text())["stage"]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


SEND = ["leah", "boat", "meg", "med"]
NOLABEL = {"label": "", "tone": "plain", "empty": False}
SURE = {"label": "sure", "tone": "sand", "empty": False}
FIRST = {"label": "first", "tone": "mint", "empty": False}
BOOK = {"label": "book", "tone": "violet", "empty": False}

STORY = {
    "slug": "jmm-06", "lesson": "jmm-06", "section": 0,
    "title": "Labels on parcels: VarHandles and the four memory ordering modes",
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
        # ---- part 0: the mode is on each access
        {"part": 0, "title": "The medicine lies in the harbor, and Meg waits",
         "chips": ["A box with the word urgent", "No label on the string", "The box stays in the harbor"],
         "show": SEND,
         "set": {"boat": {"load": False}, "med": NOLABEL},
         "beats": [
             B("It is winter, and the mail boat is the only way to a small island. A child is ill there.",
               mark=["boat"]),
             B("Leah, in the shop at the harbor, packs medicine for Meg, the doctor on the island. She writes the word urgent on the box itself.",
               mark=["med"], move=[["mb", "write", 800]]),
             B("But the captain reads only the label on the string, and Leah forgot it. So the box lies in the harbor.",
               mark=["med"], notes=[["low", "no label: the box stays", "danger"]]),
             B("Meg looks for the boat again and again, and the medicine does not come.",
               mark=["meg"], move=[["bm", "ping", 300, "back"], ["bm", "kill", 1800, "back"]]),
         ]},
        {"part": 0, "title": "The label wins over the word on the box",
         "chips": ["`CLOSED.get(shop)` on a `volatile` field", "The mode of the call wins", "Still in the loop after 3 seconds"],
         "show": SEND,
         "set": {"boat": {"load": False}, "med": NOLABEL},
         "code": {"title": "PlainGetDemo", "lines": ["static final class Shop {", "  volatile boolean closed; }", "", "// the worker: a plain read", "while (!(boolean) CLOSED.get(shop)) { }", "", "plain: worker still in its loop", "  3 s after the write? true"]},
         "beats": [
             B("In the code, the box is a volatile field, and the label is the method that reads or writes it. The label wins.",
               mark=["med"], line=[0, 1, 4], notes=[["left", "the label is the access mode", "sand"]]),
             B("A real test has a volatile field closed. A worker loops until the field is true, but it reads the field with a plain get.",
               mark=["meg"], line=[1, 4]),
             B("In three runs, the worker was still in its loop three seconds after the write.",
               mark=["meg"], line=[6, 7], move=[["bm", "kill", 400, "back"]], notes=[["low", "still in its loop after 3 s", "danger"]]),
             B("With get opaque, and with an ordinary read of the field, the worker saw the write in each of three runs.",
               mark=["meg"], set={"med": SURE}, move=[["mb", "write", 300], ["bm", "write", 1400]]),
             B("So send each access of a field through the handle, and name the mode each time.",
               mark=["med"]),
         ]},
        {"part": 0, "title": "A VarHandle names the mode in each call",
         "chips": ["`findVarHandle(...)`, JDK 9", "Types checked at run time", "`WrongMethodTypeException`"],
         "show": SEND,
         "set": {"boat": {"load": False}, "med": SURE},
         "code": {"title": "SettlementSlot.java", "lines": ["static final VarHandle ITEM =", "  MethodHandles.lookup().findVarHandle(", "    SettlementSlot.class, \"item\",", "    Settlement.class);", "", "private Settlement item;   // plain", "", "(Settlement) ITEM.getAcquire(this);"]},
         "beats": [
             B("A VarHandle is a typed handle to one field or to one array element. It came with JDK nine.",
               voice="A var handle is a typed handle to one field or to one array element. It came with JDK nine.",
               mark=["med"], line=[0]),
             B("You look up the handle one time, inside the class, and you keep it in a static final field.",
               voice="You look up the handle one time, inside the class, and you keep it in a static final field.",
               mark=["leah"], line=[0, 1, 2, 3]),
             B("The field stays plain. Each call gets the object as its first argument, and you cast the result.",
               mark=["med"], line=[5, 7]),
             B("The compiler does not check the types of such a call; the JVM checks them when the call runs. A wrong type threw a wrong method type exception.",
               mark=["leah"], notes=[["low", "WrongMethodTypeException", "danger"]]),
             B("The atomic classes, such as atomic reference, have the same modes as methods since JDK nine.",
               mark=["med"], notes=[["right", "getOpaque, getAcquire, setRelease", "plain"]]),
         ]},
        # ---- part 1: four modes
        {"part": 1, "title": "Four labels, and each one adds a promise",
         "chips": ["plain, opaque, release and acquire, volatile", "Each mode keeps the promises below it", "A mode that is too weak"],
         "show": ["leah", "boat", "meg", "note", "book"],
         "set": {"boat": {"load": False}, "note": NOLABEL},
         "code": {"title": "The four access modes", "lines": ["volatile          one total order", "  setVolatile / getVolatile", "release, acquire  earlier writes too", "  setRelease / getAcquire", "opaque            each access happens", "  setOpaque / getOpaque", "plain             no promise", "  set / get"]},
         "beats": [
             B("The boat company has four labels. No label promises nothing about other threads: in the code, that is the plain mode.",
               mark=["note"], line=[6, 7]),
             B("The label sure means that this parcel arrives, in order, for this one variable. That is the opaque mode.",
               mark=["note"], line=[4, 5], set={"note": SURE}),
             B("The label first means that each earlier parcel arrives before this one. That is release, and the reader who signs is the acquire.",
               mark=["note"], line=[2, 3], set={"note": FIRST}),
             B("The label book means that the captain writes the parcel into one central book, for all islands. That is volatile: one total order.",
               mark=["book"], line=[0, 1], move=[["bb", "write", 600]], notes=[["right", "the book: one total order", "sand"]]),
             B("The labels are a ladder. Choose the weakest label that makes the promise you need, and never a weaker one.",
               mark=["book"], notes=[["low", "the weakest correct mode", "mint"]]),
         ]},
        {"part": 1, "title": "With the label first, both doctors hear no",
         "chips": ["`ModesDemo`, 262,144 trials", "Each writes, then reads the other", "Both read 0 in 1 to 168"],
         "show": ["karl", "boat", "meg", "note", "book"],
         "set": {"boat": {"load": False}, "note": FIRST},
         "code": {"title": "Output of ModesDemo", "lines": ["both read 0, of 262,144:", "run   plain  opaque  rel/acq  vol", "1   120,873  22,825       54    0", "2     9,481  12,388       28    0", "3     1,122  11,362      168    0"]},
         "beats": [
             B("Who needs the book? Karl, a doctor on a second island, and Meg each send a letter, and then each asks for the letter of the other.",
               mark=["karl", "meg"], move=[["nb", "write", 400], ["kb", "ping", 1800], ["bm", "ping", 1800, "back"]]),
             B("Make a guess: with the label first, can both doctors hear no?",
               mark=["karl", "meg"]),
             B("Yes: with release and acquire, the two threads read zero in one to one hundred sixty-eight trials of a run. With volatile, never.",
               mark=["note"], line=[2, 3, 4], notes=[["left", "release/acquire: 1 to 168", "danger"], ["right", "volatile: 0", "mint"]]),
             B("A release keeps the earlier writes before it, and an acquire keeps the later reads after it. Neither keeps a read after a write to a different variable.",
               mark=["note"]),
             B("So release and acquire are a weaker mode, and not volatile at a lower price. A jcstress sample records two zeros in 6.18% of its samples.",
               voice="So release and acquire are a weaker mode, and not volatile at a lower price. A J C stress sample records two zeros in six point one eight percent of its samples.",
               mark=["book"], notes=[["low", "weaker, not cheaper volatile", "danger"]]),
         ]},
        # ---- part 2: a loop needs opaque
        {"part": 2, "title": "Meg stops looking, and the box stays on board",
         "chips": ["`HandoffDemo`, a plain slot", "A loop on a plain read", "Stuck, with no exception"],
         "show": SEND,
         "set": {"boat": {"load": False}, "med": NOLABEL},
         "code": {"title": "HandoffDemo", "lines": ["Transfer t = item;   // plain", "  // nothing makes the loop read again", "", "plain: stuck after 52,816 handoffs.", "  A spinning thread stopped seeing", "  the slot change."]},
         "beats": [
             B("Meg stands at her window, and she looks for the boat again and again.",
               mark=["meg"], move=[["bm", "ping", 300, "back"], ["bm", "ping", 1500, "back"]]),
             B("After many empty looks, she stops. She says that there is no boat, and she does not lift her head.",
               mark=["meg"]),
             B("The boat stands in front of her house, and the box stays on board.",
               mark=["boat"], set={"boat": {"load": True}}, notes=[["left", "plain: stuck", "danger"]]),
             B("In a real test, a producer and a consumer handed bank transfers through a slot, and each spun on a plain read. The slot stopped after 42,840 to 58,550 handoffs.",
               voice="In a real test, a producer and a consumer handed bank transfers through a slot, and each spun on a plain read. The slot stopped after forty-two thousand to fifty-eight thousand handoffs.",
               mark=["boat"], line=[0, 3, 4, 5], notes=[["low", "stuck after 42,840 to 58,550", "danger"]]),
             B("A probable cause is the JIT compiler. It can read a plain field one time for the full loop.",
               mark=["meg"], line=[1]),
         ]},
        {"part": 2, "title": "A look with the label sure sees the boat",
         "chips": ["`ITEM.getOpaque(this)`", "Each read happens", "A plain loop is allowed to hang"],
         "show": SEND,
         "set": {"boat": {"load": True}, "med": NOLABEL},
         "code": {"title": "HandoffDemo", "lines": ["Transfer t =", "  (Transfer) ITEM.getOpaque(this);", "", "opaque: 24,912,530 transfers", "  handed over in 3 s, 0 wrong", "release: 33,118,189 transfers", "  handed over in 3 s, 0 wrong"]},
         "beats": [
             B("So a look needs a label too. With the label sure, Meg lifts her head each time, and she gets the box.",
               mark=["med"], line=[0, 1], set={"med": SURE}, move=[["bm", "ping", 300, "back"], ["bm", "write", 1500]]),
             B("The opaque slot handed over 18.8 to 27.9 million transfers in three seconds. The release slot handed over 29.8 to 33.1 million.",
               voice="The opaque slot handed over eighteen point eight to twenty-seven point nine million transfers in three seconds. The release slot handed over twenty-nine point eight to thirty-three point one million.",
               mark=["boat"], line=[3, 4, 5, 6], notes=[["right", "opaque: 18.8 to 27.9 million", "mint"]]),
             B("A plain loop is allowed to hang, and it does not always hang. The Kotlin twin, and the Java slot with only C one, did not stop.",
               mark=["meg"], notes=[["low", "allowed to hang, not always", "plain"]]),
             B("The opaque slot showed no transfer with wrong fields. But the opaque mode does not promise that.",
               mark=["med"]),
         ]},
        # ---- part 3: release and acquire deliver the data
        {"part": 3, "title": "The note arrives, and the medicine does not",
         "chips": ["`READY.setOpaque(report, 1)`", "The flag before the data", "646 to 2,420 in a run"],
         "show": SEND + ["note"],
         "set": {"boat": {"load": False}, "med": NOLABEL, "note": SURE},
         "code": {"title": "Output of ReadyFlagDemo", "lines": ["flag before data, of 1,048,576:", "run   plain  opaque  rel/acq  vol", "1     1,685   1,386        0    0", "2       839   1,372        0    0", "3     4,991   1,332        0    0"]},
         "beats": [
             B("The next week, Leah sends the medicine, and then a note: the box is there, give it to the child now.",
               mark=["note"], move=[["mb", "write", 300], ["nb", "write", 1500]]),
             B("She puts the label sure on the note. The note arrives, and the medicine does not.",
               mark=["med"], set={"med": {"empty": True}}, move=[["bm", "write", 300], ["mb", "kill", 1500]]),
             B("In the code, the note is a flag, and the medicine is the data. With opaque, the reader saw the flag before the data in six hundred forty-six to two thousand four hundred twenty trials of a run.",
               mark=["note"], line=[1, 2, 3, 4], notes=[["left", "opaque: 646 to 2,420", "danger"]]),
             B("Opaque orders the accesses of the flag, and it says nothing about the data. On an ARM computer, jcstress saw this fault in 0.68% of the samples.",
               voice="Opaque orders the accesses of the flag, and it says nothing about the data. On an ARM computer, J C stress saw this fault in zero point six eight percent of the samples.",
               mark=["meg"], notes=[["right", "ARM 0.68%, x86 0%", "plain"]]),
         ]},
        {"part": 3, "title": "The label first and a signature deliver both",
         "chips": ["`setRelease`, then `getAcquire`", "The data comes with the flag", "A release and an acquire of two flags"],
         "show": SEND + ["note"],
         "set": {"boat": {"load": False}, "med": NOLABEL, "note": SURE},
         "code": {"title": "Release and acquire", "lines": ["// the writer thread", "report.total = 1_250_000;  // 1. data", "report.count = 42;", "READY.setRelease(report, true); // 2.", "", "// the reader thread", "if ((boolean) READY.getAcquire(report))", "  publish(report.total, report.count);"]},
         "beats": [
             B("So the note gets the label first, and Meg signs for it. Now each earlier parcel is there before the note.",
               mark=["note"], set={"note": FIRST}, move=[["mb", "write", 300], ["nb", "write", 1300], ["bm", "write", 2400]]),
             B("In the code, the writer does plain writes of the data, and then set release on the flag. The reader does get acquire on the flag, and then reads the data.",
               mark=["note"], line=[1, 2, 3, 6, 7], notes=[["left", "release/acquire: 0 in each run", "mint"]]),
             B("Three rules keep it correct. First, use the same variable for the release and the acquire.",
               mark=["note"], line=[3, 6]),
             B("Second, the promise holds only when the acquire reads the released value. A reader that still sees false learns nothing, and it tries again.",
               mark=["meg"], line=[6]),
             B("Third, have one writer. When many threads write and the first one wins, use compare and set, which has the rules of volatile.",
               mark=["leah"], notes=[["low", "many writers: compareAndSet", "plain"]]),
         ]},
        # ---- part 4: a test cannot prove a mode
        {"part": 4, "title": "In summer, the wrong label is correct each time",
         "chips": ["`-XX:TieredStopAtLevel=1`", "Opaque: 0 in 9 runs", "The fault hides"],
         "show": ["leah", "boat", "meg", "board", "note"],
         "set": {"boat": {"load": False}, "note": SURE, "board": {"rows": ["summer", "0 late"]}},
         "code": {"title": "First lines with only C1", "lines": ["flag before data: plain 2,381", "  opaque 0  release/acquire 0", "both read 0: plain 6,835", "  opaque 0  release/acquire 0"]},
         "beats": [
             B("Leah tested the label sure in summer. The sea was calm, and each note came after its box.",
               mark=["board"], move=[["nb", "write", 300], ["bm", "write", 1500]]),
             B("In the code, the season is the compiler. With only C one, nine runs of each test gave zero for opaque and for release and acquire.",
               mark=["board"], line=[0, 1, 2, 3], notes=[["left", "only C1: opaque 0 in 9 runs", "mint"]]),
             B("A probable cause: each of these methods calls the volatile method in its Java body, and C two can replace that body. No run proved this.",
               mark=["note"]),
             B("Then came the winter. The same label failed on the first day.",
               mark=["board"], set={"board": {"rows": ["winter", "late"]}}, move=[["nb", "kill", 600]],
               notes=[["right", "default: opaque 1,386", "danger"]]),
         ]},
        {"part": 4, "title": "A unit test passed with the wrong label",
         "chips": ["`setOpaque` in place of `setRelease`", "Seven of seven tests passed", "x86 shows 0, ARM does not"],
         "show": ["leah", "boat", "meg", "board", "note"],
         "set": {"boat": {"load": False}, "note": SURE, "board": {"rows": ["winter", "late"]}},
         "beats": [
             B("The processor decides too. For the flag before the data, jcstress records 0 on x86, and 0.68% on ARM.",
               voice="The processor decides too. For the flag before the data, J C stress records zero on x eighty-six, and zero point six eight percent on ARM.",
               mark=["board"], notes=[["left", "x86: 0, ARM: 0.68%", "plain"]]),
             B("So code with set opaque in place of set release can pass each test on an x eighty-six server. On ARM, it can deliver an empty report.",
               mark=["note"], notes=[["right", "an empty report on ARM", "danger"]]),
             B("A test for this video put the opaque mode into the solution of the lab. All seven tests of the lab passed, in three runs.",
               mark=["leah"], notes=[["low", "wrong mode: 7 of 7 tests passed", "danger"]]),
             B("jcstress is the tool for this job. It runs methods against each other many millions of times, and it counts each result.",
               voice="J C stress is the tool for this job. It runs methods against each other many millions of times, and it counts each result.",
               mark=["boat"]),
             B("For code with access modes, run it on an ARM computer and on an x eighty-six computer.",
               mark=["boat"], notes=[["low", "jcstress on ARM and x86", "mint"]]),
         ]},
        # ---- part 5: only after a measurement
        {"part": 5, "title": "The weaker label was the slower one",
         "chips": ["`WriteCostDemo`, 100,000,000 writes", "Release: 60 to 65 ms", "A weak mode with no gain"],
         "show": SEND + ["note"],
         "set": {"boat": {"load": False}, "med": BOOK, "note": FIRST},
         "code": {"title": "Output of WriteCostDemo", "lines": ["run 3: setOpaque   38 ms", "       setRelease  61 ms", "       setVolatile 30 ms", "run 4: setOpaque   38 ms", "       setRelease  61 ms", "       setVolatile 30 ms"]},
         "beats": [
             B("Leah is tired of clever labels. She takes the time of the labels, and she expects that the weaker one is faster.",
               mark=["med", "note"], move=[["mb", "write", 300], ["nb", "write", 300]]),
             B("Make a guess: which write is faster, a release or a volatile write?",
               mark=["note"], line=[1, 2]),
             B("One hundred million release writes took sixty to sixty-five milliseconds. Volatile writes took thirty to thirty-three milliseconds.",
               mark=["note"], line=[1, 2, 4, 5], notes=[["left", "setVolatile: 30 to 33 ms", "mint"], ["right", "setRelease: 60 to 65 ms", "danger"]]),
             B("On this Mac, the weaker mode was the slower one. A different processor can give a different order, and a loop this small is a rough test.",
               mark=["boat"]),
         ]},
        {"part": 5, "title": "Use a VarHandle last, after a measurement",
         "chips": ["`java.util.concurrent`, `volatile`, a lock", "`FutureTask` uses the modes", "A weak mode in application code"],
         "show": SEND + ["note"],
         "set": {"boat": {"load": False}, "med": BOOK, "note": FIRST},
         "code": {"title": "The order of the tools", "lines": ["1 a class of java.util.concurrent", "2 a volatile field, an atomic class", "3 a lock", "4 an access mode of a VarHandle:", "  a building block, a measurement,", "  and a jcstress test"]},
         "beats": [
             B("In application code, take the tools in this order: a concurrent class, then volatile or an atomic class, then a lock.",
               mark=["boat"], line=[0, 1, 2]),
             B("An access mode comes last. It needs a low-level building block, a measurement of the cost of volatile, and a jcstress test.",
               voice="An access mode comes last. It needs a low-level building block, a measurement of the cost of volatile, and a J C stress test.",
               mark=["boat"], line=[3, 4, 5], notes=[["low", "last: after a measurement", "mint"]]),
             B("The classes of the JDK use the modes. Future task keeps its state behind a VarHandle, with compare and set and set release.",
               voice="The classes of the JDK use the modes. Future task keeps its state behind a var handle, with compare and set and set release.",
               mark=["leah"]),
             B("A VarHandle also replaces the memory methods of sun misc Unsafe. JDK twenty-three deprecated them, and JDK twenty-four warns at their first use.",
               voice="A var handle also replaces the memory methods of sun misc Unsafe. JDK twenty-three deprecated them, and JDK twenty-four warns at their first use.",
               mark=["leah"], notes=[["right", "Unsafe: deprecated in JDK 23", "plain"]]),
         ]},
        # ---- the return
        {"part": 5, "title": "The book carries the box and the note",
         "chips": ["`volatile`, or a ready class", "One total order", "A weak mode with no test"],
         "show": SEND + ["note"],
         "set": {"boat": {"load": False}, "med": BOOK, "note": BOOK},
         "beats": [
             B("That evening, the box and the note both go into the book. Meg reads the note, the box is there, and the child sleeps.",
               mark=["meg"], move=[["mb", "write", 300], ["nb", "write", 1300], ["bm", "write", 2400]]),
             B("The usual mistake is a sentence: release and acquire are volatile at a lower price. They promise less, and here they were not cheaper.",
               mark=["note"], notes=[["low", "less promise, no lower price", "danger"]]),
             B("In your code, look for each VarHandle and each weak mode. Ask for the measurement and the jcstress test behind it.",
               voice="In your code, look for each var handle and each weak mode. Ask for the measurement and the J C stress test behind it.",
               mark=["leah"], notes=[["low", "a measurement? a jcstress test?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/jmm-06.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
