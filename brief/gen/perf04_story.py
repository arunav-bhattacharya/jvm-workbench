#!/usr/bin/env python3
"""The story video of perf-04, "CPU caches, false sharing and @Contended": writes content/story/perf-04.json (rules: brief/STORY.md).

The plan:
- The place: your sandwich bar at noon. The builders of the site next door have a short lunch break.
- The people: Josie and Archie, two cooks (two threads), each with a counter of their own.
- The stake: two cooks are slower than one, the builders go back hungry, and no sandwich is wrong.
- The steps of the idea: caches move memory in lines (a board from the pantry); false sharing (one board from hand to
  hand); how far apart is far enough (64 and 128 bytes); padding with a chain of classes; @Contended works only for
  the JDK; LongAdder (the six parts of the lesson, in order).
- The first fix that fails: a second board directly next to the first; then padding fields in one class, which the
  JVM can move; then the sign @Contended, which the JVM ignores for your classes.
- The turn: two boards two hands apart, kept in place by a chain of classes; for one shared counter, a paper for
  each cook (LongAdder).
- The real thing: LayoutDemo (JOL), FalseSharingDemo, DistanceDemo, the chain of classes, ContendedDemo and
  AdderDemo, in code panels, with the numbers of the test Mac.
- The cost or the limit: padding costs memory (160 bytes in place of 32); the numbers differ on each computer;
  LongAdder loses with one thread, and its sum() can miss a write of the same moment.
- The return: the last builder is back on the site in time. In your code, look for two fields that two threads write
  in a hot loop, an array with one slot for each thread, and @Contended on your own class.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/perf-04.json").read_text())["stage"]

SPELL = [(r"\bJVM\b", "J V M"), (r"\bJDK\b", "J D K"), (r"\bJOL\b", "J O L"), (r"\bARM\b", "arm")]


def B(say, voice=None, **kw):
    b = {"say": say}
    v = voice or say
    for a, w in SPELL:
        v = re.sub(a, w, v)
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


THINGS = json.loads(json.dumps(ST["things"]))
THINGS["table"]["opts"]["food"] = True
SLOTS = dict(ST["slots"])
SLOTS.update({"low2": {"wide": [0, 160]}})
CORE = ["josie", "table", "archie", "men"]
BOTH = ["josie", "archie"]

STORY = {
    "slug": "perf-04", "lesson": "perf-04", "section": 0,
    "title": "Two cooks, one board: CPU caches, false sharing and the fix",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": ST["links"],
    "steps": [
        # ---- part 0: cache lines
        {"part": 0, "title": "The board comes with all that lies on it",
         "chips": ["Noon at the sandwich bar", "The pantry is far", "A full board, not one onion"],
         "show": CORE + ["pantry"],
         "beats": [
             B("It is noon in your sandwich bar, and the builders of the site next door stand at the door. Their break is short.",
               mark=["men"]),
             B("The pantry is far. So nobody brings one onion: you always bring a full board.",
               mark=["pantry"], move=[["pt", "req", 1200]]),
             B("For Josie alone, that is good. She takes the onion, and the pepper is there too.",
               mark=["josie"], move=[["tj", "req", 500]]),
             B("Now make a guess: with a second cook, is the bar two times as fast?",
               mark=["archie"]),
         ]},
        {"part": 0, "title": "A core moves memory in lines of bytes",
         "chips": ["A cache next to each core", "A line: 64 or 128 bytes", "Cache coherence"],
         "show": CORE + ["pantry"],
         "code": {"title": "Measured on the test Mac", "lines": [
             "$ sysctl hw.cachelinesize",
             "hw.cachelinesize: 128",
             "",
             "// the JVM expects 64 bytes",
             "// on x86 and on ARM"]},
         "beats": [
             B("In the code, the pantry is the main memory, and it is slow.",
               mark=["pantry"], notes=[["left", "the pantry: main memory", "sand"]]),
             B("Each core, a unit that runs one thread at a time, has a small and fast memory next to it: the cache.",
               mark=["table"], notes=[["right", "the table: a cache", "sand"]]),
             B("The block that moves into a cache is a cache line. In the story, the line is the board.",
               mark=["table"], notes=[["low", "a board is a cache line", "sand"]]),
             B("The JVM expects a line of sixty-four bytes. On the test Mac, the system says one hundred twenty-eight.",
               mark=["table"], line=[0, 1, 3, 4]),
             B("Many cores can have a copy of one line, to read it. To write, a core needs the only valid copy.",
               mark=BOTH),
             B("The copies of the other cores become invalid, and they must get the line again. This is cache coherence.",
               mark=["pantry"], move=[["pt", "req", 600]], notes=[["low2", "cache coherence", "plain"]]),
         ]},
        {"part": 0, "title": "Two counters lie eight bytes apart",
         "chips": ["`volatile long parsed, written`", "JOL reads the layout", "Offsets 16 and 24"],
         "show": CORE,
         "code": {"title": "Adjacent, and the output of LayoutDemo", "lines": [
             "static final class Adjacent {",
             "  volatile long parsed;",
             "  volatile long written;",
             "}",
             "Adjacent: 32 bytes",
             "  parsed  at offset  16",
             "  written at offset  24"]},
         "beats": [
             B("In the code, Josie counts the documents that she read, and Archie counts the reports that he wrote. Each counter is a field of one object.",
               mark=BOTH, line=[0, 1, 2]),
             B("Where are the two fields in memory? JOL, a small library of OpenJDK, reads it from the running JVM.",
               mark=["table"], line=[4]),
             B("An offset is the distance from the start of the object. The first sixteen bytes are the header and a gap.",
               mark=["table"], line=[5]),
             B("The two fields are eight bytes apart. So they are almost always in the same line.",
               mark=["table"], line=[5, 6], notes=[["left", "parsed at 16", "plain"], ["right", "written at 24", "plain"]]),
             B("Do not learn the offsets: on JDK twenty-seven, the header is shorter, and the fields are at eight and sixteen. The distance stays eight.",
               mark=["table"]),
         ]},
        # ---- part 1: false sharing
        {"part": 1, "title": "Two cooks, one board, from hand to hand",
         "chips": ["Two threads, two counters", "Each write takes the line away", "False sharing"],
         "show": CORE + ["watch"],
         "beats": [
             B("The queue gets longer, so Archie comes to help. Josie cuts onions, and Archie cuts peppers.",
               mark=["archie"]),
             B("They share no food, so you expect two times the speed.",
               mark=BOTH),
             B("But both need the board. Josie takes it, Archie takes it back, and then Josie again.",
               mark=["table"], set={"table": {"knife": "right"}},
               move=[["tj", "req", 400], ["ta", "req", 1600], ["tj", "kill", 2800, "back"], ["ta", "kill", 4000, "back"]]),
             B("In the code, core one adds one to parsed. Core two wants to add one to written, but its copy is invalid, so it waits.",
               mark=["archie"]),
             B("Now the copy of core one is invalid, so its next write waits too. This goes on for each write.",
               mark=["josie"], move=[["tj", "kill", 500, "back"]]),
             B("The name is false sharing. The program shares nothing, and the hardware shares the line.",
               mark=["table"], notes=[["low", "false sharing", "sand"]]),
         ]},
        {"part": 1, "title": "Neighbors took seven times as long",
         "chips": ["`FalseSharingDemo`", "25 million writes each", "Each count is exact"],
         "show": CORE + ["watch"],
         "code": {"title": "Output of FalseSharingDemo", "lines": [
             "round 1: adjacent   922 ms",
             "         padded     139 ms",
             "round 2: adjacent 1,018 ms",
             "         padded     147 ms",
             "round 3: adjacent   949 ms",
             "         padded     133 ms",
             "(counts 25000000/25000000)"]},
         "beats": [
             B("A demo measures it. Each of two threads adds one to its own counter, twenty-five million times.",
               mark=BOTH),
             B("First the counters are neighbors. Then sixty-four bytes of padding lie between them: fields that nobody uses.",
               mark=["table"], notes=[["low", "padding: unused fields", "plain"]]),
             B("As neighbors, they took nine hundred twenty-two milliseconds. With the padding, they took one hundred thirty-nine.",
               mark=["watch"], line=[0, 1], notes=[["left", "neighbors: 922 ms", "danger"], ["right", "padded: 139 ms", "mint"]]),
             B("The same fifty million writes take about seven times as long when the counters are neighbors.",
               mark=["watch"], line=[0, 1, 2, 3, 4, 5]),
             B("Each count is exactly twenty-five million. False sharing costs time, and it never gives a wrong result.",
               mark=["men"], line=[6]),
         ]},
        {"part": 1, "title": "Measure on the computer where you run",
         "chips": ["Two cores, the same moment", "Each computer differs", "One slot for each thread"],
         "show": CORE,
         "beats": [
             B("The number is not the same on each computer. The two threads must write at the same moment, on two cores.",
               mark=BOTH),
             B("If they take turns on a busy computer, the line stays where it is. So measure on the computer where your program runs.",
               mark=["table"], notes=[["low", "measure where it runs", "sand"]]),
             B("You find false sharing in code that looks correct.",
               mark=["table"]),
             B("It can be an array with one slot for each thread, or an object with one counter for each worker.",
               mark=BOTH, notes=[["left", "one slot for each thread", "danger"], ["right", "one counter for each worker", "danger"]]),
             B("Two builders look at the clock, and go. So you buy a second board.",
               mark=["men"], set={"men": {"people": 3}}),
         ]},
        # ---- part 2: how far apart
        {"part": 2, "title": "The second board is too near",
         "chips": ["`DistanceDemo`", "Four pairs of threads", "Two steps: 64 and 128 bytes"],
         "show": CORE + ["ruler"],
         "set": {"table": {"boards": 2, "gap": "near"}, "men": {"people": 3}},
         "code": {"title": "Output of DistanceDemo", "lines": [
             "  8 bytes apart:  1493 ms",
             " 32 bytes apart:  1582 ms",
             " 64 bytes apart:   485 ms",
             "120 bytes apart:   541 ms",
             "128 bytes apart:   200 ms",
             "256 bytes apart:   226 ms"]},
         "beats": [
             B("You put the second board directly next to the first. It is better, but Archie's elbow still hits Josie's onion.",
               mark=["table"], move=[["tj", "kill", 1500, "back"]]),
             B("So you move it, and you measure the time again. And again.",
               mark=["ruler"], set={"ruler": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {}]}}),
             B("In the code, a demo puts two counters eight, thirty-two, then sixty-four bytes apart. Four pairs of threads run at the same time.",
               mark=["ruler"], line=[0, 1, 2]),
             B("At sixty-four bytes, the pairs need a third of the time. That is the first step.",
               mark=["table"], line=[1, 2], notes=[["left", "64 bytes: 485 ms", "sand"]]),
             B("At one hundred twenty-eight bytes, the time halves again: two hundred milliseconds. That is the second step.",
               mark=["table"], line=[4], set={"table": {"gap": "far"}, "ruler": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {"mark": "ok"}]}},
               move=[["tj", "req", 400], ["ta", "req", 600]], notes=[["right", "128 bytes: 200 ms", "mint"]]),
             B("The system of the test Mac says that a line has one hundred twenty-eight bytes, and this result agrees.",
               mark=["table"], line=[4, 5]),
         ]},
        {"part": 2, "title": "One hundred twenty-eight bytes are safe",
         "chips": ["One pair is too small a test", "The JVM takes 128 bytes", "Three distances, three rules"],
         "show": CORE + ["ruler"],
         "set": {"table": {"boards": 2, "gap": "far"}, "ruler": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {"mark": "ok"}]}},
         "code": {"title": "The rule", "lines": [
             "less than 64 bytes apart:",
             "  can be in one line",
             "64 bytes or more:",
             "  two lines, with lines of 64 bytes",
             "128 bytes or more:",
             "  apart on the computers we know",
             "  (64 more bytes lost)"]},
         "beats": [
             B("With one pair of threads, the second step was much smaller. So a test with two threads is too small for this question.",
               mark=BOTH),
             B("The demo cannot choose the cores, and each chip has its own rules. Take the result as a fact about this computer.",
               mark=["ruler"]),
             B("The JVM takes the double distance for its own data: one hundred twenty-eight bytes. Some processors fetch the next line too.",
               mark=["table"], notes=[["low", "the JVM: 128 bytes", "plain"]]),
             B("For you, the rule is simple. Less than sixty-four bytes apart, the two fields can be in one line.",
               mark=["table"], line=[0, 1]),
             B("Sixty-four bytes or more are two lines on a computer with lines of sixty-four bytes.",
               mark=["table"], line=[2, 3]),
             B("One hundred twenty-eight bytes or more are apart on the computers that we know, and you lose sixty-four more bytes.",
               mark=["table"], line=[4, 5, 6], notes=[["low2", "128 bytes: safe", "mint"]]),
         ]},
        # ---- part 3: a chain of classes
        {"part": 3, "title": "The cleaner moves the boards in the night",
         "chips": ["16 unused fields in one class", "The JVM can change the order", "No promise in one class"],
         "show": CORE,
         "set": {"table": {"boards": 2, "gap": "far"}},
         "code": {"title": "Output of LayoutDemo", "lines": [
             "JDK 25.0.5",
             "  parsed  at offset  16",
             "  written at offset 152",
             "JDK 21.0.13",
             "  written at offset  16",
             "  parsed  at offset 152"]},
         "beats": [
             B("You are happy, and you go home. In the night, somebody cleans the kitchen.",
               mark=["men"]),
             B("The cleaner likes a tidy table. In the morning, the boards are in a new order.",
               mark=["table"]),
             B("In the code, a class has parsed, then sixteen unused fields, then written. JDK twenty-five keeps this order.",
               mark=["table"], line=[0, 1, 2]),
             B("JDK twenty-one does not keep it. Written comes first, at sixteen, and parsed is at one hundred fifty-two.",
               mark=["table"], line=[3, 4, 5], notes=[["left", "JDK 21: a new order", "danger"]]),
             B("Here the fields are still apart. But the JVM can change the order of the fields in one class, and nothing says that it must not.",
               mark=["table"]),
         ]},
        {"part": 3, "title": "A chain of classes keeps the order",
         "chips": ["The fields of a superclass first", "Padding in its own class", "72 bytes apart on JDK 21 and 25"],
         "flat": {"code": {"title": "StageCounters.java", "lines": [
             "abstract class ParsedCounter {",
             "    volatile long parsed; }",
             "abstract class PadAfterParsed extends ParsedCounter {",
             "    long p1, p2, p3, p4, p5, p6, p7, p8; }  // 64 bytes",
             "abstract class WrittenCounter extends PadAfterParsed {",
             "    volatile long written; }",
             "abstract class PadAfterWritten extends WrittenCounter {",
             "    long q1, q2, q3, q4, q5, q6, q7, q8; }  // 64 bytes",
             "public final class StageCounters",
             "    extends PadAfterWritten { }",
             "",
             "// JOL: parsed at 16, written at 88: 72 bytes apart"]}},
         "beats": [
             B("So you build layers: a board, then empty trays, then the second board.",
               line=[0, 1]),
             B("The JVM puts the fields of a superclass before the fields of its subclass. So each block gets a class of its own.",
               line=[0, 2, 4, 6]),
             B("Eight unused long fields are sixty-four bytes of padding between parsed and written.",
               line=[2, 3]),
             B("The last block keeps the next object in memory away from written.",
               line=[6, 7]),
             B("JOL shows parsed at sixteen and written at eighty-eight, on JDK twenty-one and on JDK twenty-five. They are seventy-two bytes apart.",
               line=[11]),
             B("For a computer with lines of one hundred twenty-eight bytes, put sixteen unused fields between them.",
               line=[3]),
         ]},
        {"part": 3, "title": "Trays cost room, so pad only two fields",
         "chips": ["160 bytes in place of 32", "A million objects: 128 MB more", "Check distances with JOL"],
         "show": CORE + ["trays"],
         "set": {"table": {"boards": 2, "gap": "far", "trays": True}, "trays": {"letters": 0}},
         "beats": [
             B("The trays keep the two boards in their places. But they cost room on the table.",
               mark=["trays"], move=[["yt", "write", 700]]),
             B("In the code, the price is memory: one hundred sixty bytes for one object, in place of thirty-two.",
               mark=["table"], notes=[["left", "160 bytes, not 32", "sand"]]),
             B("For one object with counters, this is nothing. For a million objects, it is one hundred twenty-eight megabytes more.",
               mark=["table"], notes=[["right", "1,000,000 objects: 128 MB more", "danger"]]),
             B("So pad only fields that different threads write in a hot loop.",
               mark=BOTH),
             B("And check the distance in a test with JOL, because a new JDK can change the layout. Compare distances, and not offsets.",
               mark=["table"], notes=[["low", "test the distance", "mint"]]),
         ]},
        # ---- part 4: @Contended
        {"part": 4, "title": "The sign says only me, and nobody reads it",
         "chips": ["`@Contended` on your field", "The JVM ignores it", "No warning tells you"],
         "show": CORE + ["sign"],
         "set": {"table": {"boards": 2, "gap": "near"}},
         "code": {"title": "ContendedDemo", "lines": [
             "                 parsed  written  size",
             "no flag            16      24      32",
             "-XX:-Restrict",
             "    Contended     144     280     288"]},
         "beats": [
             B("A man comes to sell you a sign. Put it on a board, he says, and all others keep away.",
               mark=["sign"], move=[["st", "req", 900]]),
             B("You put it up, and the elbows meet again. Nobody says a word.",
               mark=BOTH, move=[["tj", "kill", 900, "back"], ["ta", "kill", 1100, "back"]]),
             B("In the code, the sign is the annotation `@Contended`. It says: keep this field away from all others.",
               voice="In the code, the sign is the annotation contended. It says: keep this field away from all others.",
               mark=["sign"], notes=[["low", "the sign: @Contended", "sand"]]),
             B("A demo puts it on both counters of a small class. With no flag, the fields stay at sixteen and twenty-four.",
               mark=["sign"], line=[0, 1], notes=[["left", "no flag: 16 and 24", "danger"]]),
             B("The JVM accepts it only in classes of the JDK, until you set a flag. It says nothing about that.",
               mark=["sign"], line=[2, 3], notes=[["right", "with the flag: 144 and 280", "sand"]]),
             B("So a person can add the annotation, see no error, and believe that the problem is gone.",
               mark=["table"]),
         ]},
        {"part": 4, "title": "The sign works in the kitchens of its maker",
         "chips": ["An internal package", "`--add-exports` with `--release`: error", "`Cell` of `LongAdder`"],
         "show": CORE + ["sign"],
         "set": {"table": {"boards": 2, "gap": "far", "trays": True}},
         "code": {"title": "javac, and LayoutDemo", "lines": [
             "error: exporting a package from",
             "  system module java.base is not",
             "  allowed with --release",
             "",
             "Cell (inside LongAdder): 152 bytes",
             "  value at offset 144"]},
         "beats": [
             B("There is a second problem. The annotation is in an internal package, so the compiler needs a flag to export it.",
               mark=["sign"]),
             B("And the compiler does not accept that flag together with release. Many builds use release.",
               mark=["sign"], line=[0, 1, 2]),
             B("The sign helps in the JDK itself. The class `Cell` is the inside of `LongAdder`.",
               voice="The sign helps in the J D K itself. The class Cell is the inside of long adder.",
               mark=["table"], line=[4]),
             B("Its one field, value, is at offset one hundred forty-four, in an object of one hundred fifty-two bytes. The other bytes keep it alone.",
               mark=["table"], line=[4, 5]),
             B("You bring the trays back. Now only the paper for the count is left.",
               mark=["table"]),
         ]},
        # ---- part 5: LongAdder
        {"part": 5, "title": "One paper for all marks is slow",
         "chips": ["`AtomicLong`: true sharing", "Compare-and-set, then try again", "`LongAdder`: a cell for each"],
         "show": CORE + ["tally"],
         "set": {"table": {"boards": 2, "gap": "far", "trays": True}},
         "code": {"title": "Output of AdderDemo, 4 threads", "lines": [
             "round 1: AtomicLong 580 ms",
             "         LongAdder   82 ms",
             "round 2: AtomicLong 646 ms",
             "         LongAdder   75 ms",
             "round 3: AtomicLong 573 ms",
             "         LongAdder   63 ms",
             "(each count: 40,000,000)"]},
         "beats": [
             B("For each sandwich, a cook makes a mark on one paper. So both of them wait for the pen.",
               mark=["tally"], move=[["lt", "kill", 900, "back"]]),
             B("In the code, the paper is an `AtomicLong`. All threads write one field, so this is true sharing, and padding cannot help.",
               voice="In the code, the paper is an atomic long. All threads write one field, so this is true sharing, and padding cannot help.",
               mark=["tally"], notes=[["left", "one field: true sharing", "danger"]]),
             B("A thread writes with compare-and-set: change it only if nobody changed it before me. When another thread was quicker, it tries again.",
               voice="A thread writes with compare and set: change it only if nobody changed it before me. When another thread was quicker, it tries again.",
               mark=BOTH),
             B("So each cook gets a paper of their own, and you add the papers when you close.",
               mark=BOTH, set={"tally": {"marks": 10}}, move=[["tj", "write", 700, "back"], ["ta", "write", 900, "back"]]),
             B("In the code, that is a `LongAdder`. After the first failed try, it makes a table of cells, each in a line of its own.",
               voice="In the code, that is a long adder. After the first failed try, it makes a table of cells, each in a line of its own.",
               mark=["tally"], notes=[["right", "LongAdder: a cell for each", "mint"]]),
             B("Four threads counted ten million each. The atomic long took five hundred eighty milliseconds, and the long adder took eighty-two.",
               mark=["tally"], line=[0, 1, 6]),
         ]},
        {"part": 5, "title": "A paper each is quick, and its sum can lag",
         "chips": ["One thread: `AtomicLong` wins", "`sum()` can miss a write", "A limit needs `AtomicLong`"],
         "show": CORE + ["tally"],
         "set": {"table": {"boards": 2, "gap": "far", "trays": True}, "tally": {"marks": 10}},
         "code": {"title": "ReportMetrics.java", "lines": [
             "public void record(long words) {",
             "  count.increment();",
             "  totalWords.add(words);",
             "}",
             "",
             "1 thread: LongAdder   51 to 57 ms",
             "          AtomicLong  19 to 23 ms"]},
         "beats": [
             B("Here the long adder is seven to nine times as fast. With one thread, it loses: fifty-one to fifty-seven milliseconds against nineteen to twenty-three.",
               mark=["tally"], line=[5, 6]),
             B("With nobody to wait for, the simple counter is better.",
               mark=["josie"]),
             B("Both counters are exact at the end. But sum reads the cells one after the other, so a write in the same moment can be missing.",
               mark=["tally"], notes=[["left", "sum(): no snapshot", "sand"]]),
             B("For a metric, this is no problem. When the number decides something, such as a limit, use the atomic long.",
               mark=["tally"], line=[0, 1, 2], notes=[["right", "a limit: AtomicLong", "plain"]]),
             B("The last builder takes his sandwich, and he is back on the site in time.",
               mark=["men"], move=[["tm", "back", 600]]),
             B("In your code, look for two fields that two threads write in a hot loop. Also look for an array with one slot for each thread.",
               mark=BOTH),
             B("Also look for `@Contended` on your own class. Keep the writers apart, or give each writer a cell.",
               voice="Also look for contended on your own class. Keep the writers apart, or give each writer a cell.",
               mark=["table"]),
         ]},
    ],
}

out = ROOT / "content/story/perf-04.json"
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
