#!/usr/bin/env python3
"""The story video of jmm-01, "Why your loop never stops: caches and reordering": writes content/story/jmm-01.json
(rules: brief/STORY.md).

The plan:
- The place: your chocolate factory, on a Friday evening, with one board in the middle of the floor.
- The people: you (main), who write on the board; Gina, the expert packer (the C2 compiler); Hank, who started today
  (the interpreter).
- The stake: the store is full, you write stop, and Gina still packs three seconds later; the boxes grow to the ceiling.
- The steps of the idea: a plain stop flag never reaches the loop; the JIT compiler reads the flag one time; the old
  value lives in a register, and not in a cache; two threads each read 0 because of the store buffer; a call in the
  loop hides the bug; three layers reorder, and one contract sets the limit (the six parts of the lesson, in order).
- The first fix that fails: blame the photocopy of the board (the cache); later, a sip of water after each box
  (a call in the loop), which works for two years.
- The turn: Hank stops and Gina does not, so the compiler is the cause; the notepad at her hand is a register.
- The real thing: StopFlagDemo, its output with and without -Xint, the hoisting of the read, ReorderDemo,
  Thread.yield() in the loop, WriteOrderDemo, in code panels.
- The cost or the limit: nobody read the machine code of C2; the store buffer test does not tell which layer swapped
  the lines; a loop that stops after a call stops by luck; a clean test on one computer proves little.
- The return: Friday again, you write stop in the red frame, and Gina goes home. In your code, look for a loop that
  reads a plain flag, and for its link to the write.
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


RED = {"top": "#f4a59c", "side": "#e5534b"}
WOOD = None

STORY = {
    "slug": "jmm-01", "lesson": "jmm-01", "section": 0,
    "title": "The board says stop, and Gina still packs: why a loop never stops",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor of a chocolate factory. A board with one word stands in the middle. Two packers stand behind their tables in front of it, and you stand behind it.",
    "legend": [["a change", "write"], ["a look at the board", "ping"]],
    "view": {"wide": [-350, -214, 700, 428], "phone": [-170, -214, 340, 448]},
    "slots": {"left": {"wide": [-196, -192], "phone": [0, -196]}, "right": {"wide": [196, -192], "phone": [0, -165]},
              "low": {"wide": [0, 190], "phone": [0, 216]}},
    "things": {
        "board": {"kind": "WallBoard", "at": [0, 0], "phone": [-2, 2], "name": "Board", "opts": {"rows": ["go"]}},
        "you": {"kind": "Person", "at": [-13, 0], "phone": [-11, 3], "name": "You (main)", "opts": {"shirt": "green", "skin": "light", "hair": "#5a3a24", "face": "right"}},
        "gina": {"kind": "PackDesk", "at": [0, -13], "phone": [1, -8], "name": "Gina", "opts": {"shirt": "purple", "skin": "mid", "hair": "#2a211b", "bun": True, "face": "right", "pad": "", "boxes": 3}},
        "hank": {"kind": "PackDesk", "at": [13, 0], "phone": [8, -1], "name": "Hank", "opts": {"shirt": "blue", "skin": "deep", "hair": "#1f1a17", "face": "left", "boxes": 1}},
        "store": {"kind": "Container", "at": [13, 0], "phone": [8, -1], "name": "Full store"},
        "copy": {"kind": "Docs", "at": [13, 0], "phone": [7, -1], "name": "Photocopy: stop"},
        "book": {"kind": "RecipeBook", "at": [-13, 0], "phone": [-11, 3], "name": "Rule book"},
        "second": {"kind": "House", "at": [13, 0], "phone": [7, 0], "name": "Second factory", "opts": {"smoke": True}},
    },
    "links": {"yb": ["you", "board"], "gb": ["gina", "board"], "hb": ["hank", "board"],
              "cb": ["board", "copy", {"variant": "dashed"}], "rb": ["book", "board", {"variant": "dashed"}]},
    "steps": [
        # ---- part 0: a plain stop flag
        {"part": 0, "title": "You write stop, and Gina still packs",
         "chips": ["A plain `static boolean stop`", "The worker loops until stop", "A loop that never ends"],
         "show": ["board", "you", "gina", "store"],
         "code": {"title": "StopFlagDemo.java", "lines": [
             "static boolean stop;           // plain", "", "Thread worker = new Thread(() -> {",
             "  while (!stop) spins++;", "});", "worker.start();", "Thread.sleep(1_000);", "stop = true;"]},
         "beats": [
             B("It is Friday evening in your chocolate factory. Gina packs box after box, until the board says stop.",
               mark=["gina"], move=[["gb", "ping", 0], ["gb", "ping", 1600]]),
             B("In the code, the board is a plain field, and Gina is a worker thread. She loops until the field is true.",
               mark=["board"], line=[0, 2, 3, 4]),
             B("The store is full. So after one second, you write stop on the board.",
               mark=["you"], line=[6, 7], set={"board": {"rows": ["!stop"]}}, move=[["yb", "write", 0]]),
             B("Make a guess: does Gina stop?", mark=["gina"], set={"board": {"rows": ["!stop"]}}),
             B("Three seconds later, Gina still packs. No alarm rings, and the boxes grow to the ceiling.",
               mark=["gina"], set={"board": {"rows": ["!stop"]}, "gina": {"boxes": 9}},
               notes=[["low", "still running 3 s later", "danger"]]),
         ]},
        {"part": 0, "title": "No exception, and one core stays busy",
         "chips": ["`main` wrote `true`", "The worker still reads `false`", "No warning at all"],
         "show": ["board", "you", "gina", "store"],
         "set": {"board": {"rows": ["!stop"]}, "gina": {"boxes": 9}},
         "code": {"title": "Output of StopFlagDemo", "lines": [
             "main set stop = true", "worker still running 3 s later? true"]},
         "beats": [
             B("Each of three launches printed the same two lines. Main wrote true, and the worker still read false.",
               mark=["board"], line=[0, 1]),
             B("The program printed no exception and no warning. One core of the processor stayed busy with a loop that cannot end.",
               mark=["gina"], notes=[["low", "no exception, no warning", "danger"]]),
             B("The subject is visibility. Can a read in one thread see a write of a second thread?",
               mark=["gina", "you"], notes=[["right", "visibility", "sand"]]),
             B("For a plain field, Java gives no promise. The Java Memory Model promises visibility only when something links the two threads.",
               mark=["board"], notes=[["right", "visibility", "sand"], ["right", "the JMM: a link, or no promise", "plain"]]),
         ]},
        {"part": 0, "title": "A red frame on the board, and she stops",
         "chips": ["`static volatile boolean stop`", "Each read gets the newest value", "No slower in this loop"],
         "show": ["board", "you", "gina", "store"],
         "set": {"gina": {"boxes": 3}},
         "code": {"title": "The fix, in Java and in Kotlin", "lines": [
             "static volatile boolean stop;     // Java", "", "@Volatile var stop = false        // Kotlin"]},
         "beats": [
             B("So you paint a red frame on the board: at this board, look before each box.",
               mark=["board"], set={"board": {"mat": RED}}),
             B("In the code, the red frame is one word, `volatile`. Each read of a `volatile` field gets the newest value.",
               mark=["board"], line=[0], set={"board": {"mat": RED}}, notes=[["left", "the red frame is volatile", "sand"]]),
             B("Kotlin has no such keyword. The annotation `@Volatile` does the same job.",
               "Kotlin has no such keyword. The volatile annotation does the same job.",
               mark=["board"], line=[2], set={"board": {"mat": RED}}),
             B("You write stop, and Gina stops, in three runs of three.",
               mark=["gina"], set={"board": {"mat": RED, "rows": ["!stop"]}}, move=[["yb", "write", 0], ["gb", "ping", 900]],
               notes=[["low", "volatile: stopped in 3 runs of 3", "mint"]]),
             B("Is she slower now? With the red frame, she still did three billion passes in one second.",
               mark=["gina"], set={"board": {"mat": RED, "rows": ["!stop"]}},
               notes=[["low", "3.0 to 3.1 billion passes", "mint"]]),
             B("But why did your best packer not look before?", mark=["gina"], set={"board": {"mat": RED, "rows": ["!stop"]}}),
         ]},
        # ---- part 1: the JIT compiler reads the flag one time
        {"part": 1, "title": "The beginner stops, and the expert does not",
         "chips": ["`java -Xint`", "One instruction at a time", "The same computer, another result"],
         "show": ["board", "you", "gina", "hank"],
         "code": {"title": "Output of StopFlagDemo with -Xint", "lines": [
             "worker saw stop after 243,777,532 spins", "main set stop = true", "worker still running 3 s later? false"]},
         "beats": [
             B("To learn that, you remove the red frame. Then Hank, who started today, does the same job.",
               mark=["hank"]),
             B("He reads his job card line by line: look, pack, look again. You write stop, and he stops.",
               mark=["hank"], line=[0, 2], set={"board": {"rows": ["!stop"]}, "hank": {"boxes": 2}},
               move=[["hb", "ping", 0], ["hb", "ping", 1200], ["yb", "write", 1800], ["hb", "ping", 2600]]),
             B("In the code, Hank is the interpreter. The flag `-Xint` turns off the JIT compiler, and the worker stopped in three runs of three.",
               "In the code, Hank is the interpreter. The flag X int turns off the JIT compiler, and the worker stopped in three runs of three.",
               mark=["hank"], line=[0], set={"board": {"rows": ["!stop"]}, "hank": {"boxes": 2}},
               notes=[["right", "the interpreter: 229 to 246 million passes", "mint"]]),
             B("The computer, the processor and the memory were the same. Only the compiler changed.",
               mark=["gina", "hank"], set={"board": {"rows": ["!stop"]}, "hank": {"boxes": 2}, "gina": {"boxes": 9}}),
         ]},
        {"part": 1, "title": "Only the C2 compiler hangs the loop",
         "chips": ["C1: fast, little optimization", "C2: the code that runs most", "Only C2 hangs"],
         "show": ["board", "you", "gina", "hank"],
         "set": {"board": {"rows": ["!stop"]}, "hank": {"boxes": 2}, "gina": {"boxes": 9}},
         "beats": [
             B("HotSpot, the JVM of the standard JDK, has two JIT compilers. C1 compiles fast and optimizes little.",
               "HotSpot, the JVM of the standard JDK, has two JIT compilers. C one compiles fast and optimizes little.",
               mark=["hank"]),
             B("C2 compiles the code that runs most, and it optimizes much more. Gina is the C2 compiler.",
               "C two compiles the code that runs most, and it optimizes much more. Gina is the C two compiler.",
               mark=["gina"], notes=[["left", "Gina is C2", "sand"]]),
             B("With C1 only, the worker also stopped in three runs of three. The loop hangs only when C2 is on.",
               "With C one only, the worker also stopped in three runs of three. The loop hangs only when C two is on.",
               mark=["gina"], notes=[["left", "Gina is C2", "sand"], ["low", "C1 only: stopped, 3 of 3", "mint"]]),
             B("And javac did not move the read. The bytecode reads the field inside the loop.",
               mark=["board"]),
         ]},
        {"part": 1, "title": "Gina reads the board one time, before the loop",
         "chips": ["No line of the loop writes `stop`", "Hoisting", "Legal for one thread alone"],
         "show": ["board", "you", "gina", "hank"],
         "set": {"board": {"rows": ["!stop"]}, "hank": {"boxes": 2}, "gina": {"boxes": 9}},
         "code": {"title": "What the compiled code can do", "lines": [
             "// what you wrote", "while (!stop) {", "    spins++;", "}", "", "// what the compiled code can do",
             "if (!stop) {", "    while (true) { spins++; } }"]},
         "beats": [
             B("Gina is an expert. Nothing in her own work changes the board, so she looks one time.",
               mark=["gina"], line=[0, 1, 2, 3]),
             B("C2 sees that no line of the loop writes the field. So it reads the field one time, before the loop.",
               "C two sees that no line of the loop writes the field. So it reads the field one time, before the loop.",
               mark=["gina"], line=[6, 7]),
             B("This change has a name: hoisting.", mark=["gina"], line=[6, 7], notes=[["left", "hoisting", "sand"]]),
             B("Each optimizer follows one rule. It can change the code in each way that one thread, alone, cannot see.",
               mark=["gina"], notes=[["left", "hoisting", "sand"], ["right", "one thread alone sees no change", "plain"]]),
             B("The limit: nobody read the machine code of C2. The evidence is the three runs.",
               "The limit: nobody read the machine code of C two. The evidence is the three runs.",
               mark=["gina"]),
             B("But she is not alone. So where does she read that old word?", mark=["gina"]),
         ]},
        # ---- part 2: caches, store buffers and registers
        {"part": 2, "title": "The photocopy is not old",
         "chips": ["A cache", "Cache coherence", "The write arrives in microseconds"],
         "show": ["board", "you", "gina", "copy"],
         "set": {"board": {"rows": ["!stop"]}, "gina": {"boxes": 9}},
         "beats": [
             B("First, you blame her photocopy of the board. Each packer has one, and perhaps hers is old.",
               mark=["copy"]),
             B("In the code, a photocopy is a cache: a small, fast memory with copies of the data that the core used.",
               mark=["copy"], notes=[["right", "the photocopy is a cache", "sand"]]),
             B("When the board changes, the office replaces each copy. The hardware keeps the caches in agreement.",
               mark=["copy"], move=[["cb", "write", 0]], notes=[["right", "the photocopy is a cache", "sand"], ["right", "cache coherence", "plain"]]),
             B("A test measured the time from the write to the end of a loop. In fifteen runs, it was less than thirty microseconds.",
               mark=["board"], move=[["cb", "write", 0]], notes=[["low", "709 to 29,375 ns", "mint"]]),
             B("And Hank used the same caches, and he stopped. So the photocopy is not the cause.",
               mark=["copy"]),
         ]},
        {"part": 2, "title": "The old word is on her notepad",
         "chips": ["A register", "A store buffer", "No rule updates a register"],
         "show": ["board", "you", "gina", "copy"],
         "set": {"board": {"rows": ["!stop"]}, "gina": {"boxes": 9}},
         "beats": [
             B("Then you see the notepad at her hand. She wrote the word go on it one time, and she reads only that.",
               mark=["gina"], set={"gina": {"pad": "go"}}),
             B("In the code, the notepad is a register: a storage slot of the core, and the fastest place for a value.",
               mark=["gina"], set={"gina": {"pad": "go"}}, notes=[["left", "the notepad is a register", "sand"]]),
             B("No hardware rule updates a register, and main cannot write to a register of a second core.",
               mark=["gina"], set={"gina": {"pad": "go"}}, notes=[["low", "the register: stop = false", "danger"]]),
             B("So the old value stays for as long as the loop runs.", mark=["gina"], set={"gina": {"pad": "go"}}),
             B("But another thing on each table worries you: the out tray. In the code, the tray is a store buffer.",
               mark=["gina"], set={"gina": {"pad": "", "boxes": 0, "tray": True}},
               notes=[["left", "the tray is a store buffer", "sand"]]),
         ]},
        # ---- part 3: the store buffer test
        {"part": 3, "title": "One person must stay at lunch",
         "chips": ["`x = 1; r1 = y;`", "Each order gives a 1", "Both 0 is not possible"],
         "show": ["board", "you", "gina", "hank"],
         "set": {"board": {"rows": ["", ""]}, "gina": {"pad": "", "boxes": 0}, "hank": {"boxes": 0}},
         "code": {"title": "ReorderDemo.java (cut)", "lines": [
             "// thread A          // thread B", "x = 1;               y = 1;", "r1 = y;              r2 = x;"]},
         "beats": [
             B("One person must stay here at lunch. So each one writes a note for the board, and then looks for the other note.",
               mark=["board"], line=[0, 1, 2], move=[["gb", "write", 0], ["hb", "write", 300]]),
             B("In the code, two threads share two fields, and each field starts at zero. Each thread writes one, and then it reads the other.",
               mark=["gina", "hank"], line=[1, 2]),
             B("Play the four lines by hand, in each order that you like. Keep the two lines of each thread in their order.",
               mark=["board"]),
             B("The second person who looks reads after the first note. So an empty factory is not possible, in any order.",
               mark=["gina", "hank"], move=[["gb", "ping", 0], ["hb", "ping", 900]],
               notes=[["right", "both read 0: not possible", "plain"]]),
         ]},
        {"part": 3, "title": "Then one day, the factory is empty",
         "chips": ["524,288 trials", "Each thread reads 0", "`volatile`: never"],
         "show": ["board", "you", "gina", "hank"],
         "set": {"board": {"rows": ["", ""]}, "gina": {"pad": "", "boxes": 0, "tray": True}, "hank": {"boxes": 0, "tray": True}},
         "code": {"title": "Output of ReorderDemo (cut)", "lines": [
             "run 1: both read 0 in 108,576 trials", "  with plain fields, 0 with volatile",
             "run 2: both read 0 in   9,837 trials", "run 3: both read 0 in  15,649 trials", "  (of 524,288)"]},
         "beats": [
             B("Make a guess: in how many lunches is the factory empty?", mark=["board"]),
             B("Then one day, the factory is empty. Each note was still in a tray when the other person looked.",
               mark=["gina", "hank"], line=[0], set={"gina": {"person": False}, "hank": {"person": False}},
               notes=[["low", "both read 0: 9,837 to 108,576", "danger"]]),
             B("The demo ran the test more than five hundred thousand times. In nine runs, each thread read zero in about ten thousand to one hundred thousand trials.",
               mark=["board"], line=[0, 2, 3, 4], set={"gina": {"person": False}, "hank": {"person": False}}),
             B("With `volatile` fields, the count was zero in each run. The Java Memory Model forbids that result.",
               "With volatile fields, the count was zero in each run. The Java Memory Model forbids that result.",
               mark=["board"], line=[1], set={"board": {"mat": RED, "rows": ["!Gina", ""]}, "gina": {"person": False, "tray": False}, "hank": {"tray": False}},
               move=[["gb", "write", 0]], notes=[["low", "volatile: 0 in each run", "mint"]]),
         ]},
        {"part": 3, "title": "The tray, or the compiler: the test cannot tell",
         "chips": ["A write waits in the tray", "The reads come first", "Two causes, both permitted"],
         "show": ["board", "you", "gina", "hank"],
         "set": {"board": {"rows": ["", ""]}, "gina": {"pad": "", "boxes": 0, "tray": True}, "hank": {"boxes": 0, "tray": True}},
         "beats": [
             B("The usual cause is the store buffer. Thread A puts its write into the tray, and then it reads the other field: zero.",
               mark=["gina"]),
             B("Thread B does the same. The two writes arrive after the two reads.",
               mark=["hank"], move=[["gb", "write", 900], ["hb", "write", 1100]]),
             B("The limit: the test does not tell which layer swapped the lines.", mark=["board"]),
             B("With the interpreter only, the plain count was zero in nine runs. The JIT compiler can also swap a write and a read.",
               mark=["hank"], notes=[["right", "-Xint: 0 in nine runs", "plain"]]),
             B("So you want more red paint. But Hank knows a cheaper way.", mark=["hank"]),
         ]},
        # ---- part 4: a call in the loop hides the bug
        {"part": 4, "title": "A sip of water, and she stops",
         "chips": ["`Thread.yield()` in the loop", "The flag stays plain", "About 8 million passes"],
         "show": ["board", "you", "gina", "hank"],
         "set": {"gina": {"boxes": 3}, "hank": {"boxes": 3}},
         "code": {"title": "StopFlagDemo, with one call", "lines": [
             "static boolean stop;     // still plain", "", "while (!stop) {",
             "    Thread.yield();      // new: one call", "    spins++;", "}"]},
         "beats": [
             B("Hank says that Gina only needs water: one sip after each box. You try it, and you write stop.",
               mark=["gina"], set={"gina": {"water": True}}, move=[["yb", "write", 900]]),
             B("After the sip, she looks at the board, and she stops. So you buy no paint.",
               mark=["gina"], set={"board": {"rows": ["!stop"]}, "gina": {"water": True}}, move=[["gb", "ping", 0]]),
             B("In the code, the water is a call in the loop, such as `Thread.yield`. The flag stays plain.",
               "In the code, the water is a call in the loop, such as thread yield. The flag stays plain.",
               mark=["gina"], line=[0, 3], set={"board": {"rows": ["!stop"]}, "gina": {"water": True}}),
             B("The worker stopped after about eight million passes, in three runs of three.",
               mark=["gina"], line=[3], set={"board": {"rows": ["!stop"]}, "gina": {"water": True}},
               notes=[["low", "yield(): about 8 million passes", "mint"]]),
             B("A sleep of one millisecond and an on spin wait call also stopped the worker.",
               mark=["gina"], set={"board": {"rows": ["!stop"]}, "gina": {"water": True}},
               notes=[["right", "sleep(1): 671 to 677 passes", "plain"], ["right", "onSpinWait(): 3.1 billion", "plain"]]),
         ]},
        {"part": 4, "title": "The bottle is gone, and the boxes grow",
         "chips": ["No rule says that she must look", "A log line is a call", "Luck, and no link"],
         "show": ["board", "you", "gina", "hank"],
         "set": {"board": {"rows": ["!stop"]}, "gina": {"water": True, "boxes": 3}, "hank": {"boxes": 3}},
         "beats": [
             B("Why does she stop? Probably, C2 does not know what the call does, so it reads the field again after the call.",
               "Why does she stop? Probably, C two does not know what the call does, so it reads the field again after the call.",
               mark=["gina"]),
             B("That is a habit of this compiler in this JDK. No rule says that she must look.",
               mark=["gina"], notes=[["right", "sleep and yield do not link threads", "danger"]]),
             B("A log line in the loop is also a call. The loop works for two years.",
               mark=["gina"]),
             B("Then somebody takes the bottle away, or a new JDK compiles the call in a different way. The boxes grow to the ceiling again.",
               mark=["gina"], set={"gina": {"water": False, "pad": "go", "boxes": 9}},
               notes=[["low", "no call: never stopped", "danger"]]),
             B("A loop that stops by luck is still wrong. So you need a rule, and not luck.", mark=["board"],
               set={"gina": {"water": False, "pad": "go", "boxes": 9}}),
         ]},
        # ---- part 5: three layers, one contract
        {"part": 5, "title": "A second factory has other habits",
         "chips": ["javac, the JIT compiler, the processor", "x86 and ARM", "A clean test proves little"],
         "show": ["board", "gina", "second"],
         "set": {"gina": {"boxes": 3}},
         "code": {"title": "WriteOrderDemo.java (cut)", "lines": [
             "// thread A          // thread B", "x = 1;               r1 = y;", "y = 1;               r2 = x;"]},
         "beats": [
             B("Three layers are between your code and a second thread. javac keeps your order, and the JIT compiler and the processor can change it.",
               mark=["board"], notes=[["left", "javac, JIT, processor", "plain"]]),
             B("Then you open a second factory, and its people have other habits. In the code, that is another processor.",
               mark=["second"]),
             B("An x86 processor keeps the order of its writes. An ARM processor, as in an Apple Silicon Mac, does not promise that order.",
               "An x eighty-six processor keeps the order of its writes. An ARM processor, as in an Apple Silicon Mac, does not promise that order.",
               mark=["second"], notes=[["left", "javac, JIT, processor", "plain"], ["right", "x86 keeps the write order", "plain"]]),
             B("Thread A writes x and then y. If thread B reads the new y, it must also read the new x.",
               mark=["board"], line=[1, 2]),
             B("On the test Mac, thread B read the new y with the old x in fifty-seven to eight hundred nineteen trials. With `volatile`, the count was zero.",
               "On the test Mac, thread B read the new y with the old x in fifty-seven to eight hundred nineteen trials. With volatile, the count was zero.",
               mark=["second"], line=[1, 2], notes=[["low", "new y, old x: 57 to 819 of 524,288", "danger"]]),
         ]},
        {"part": 5, "title": "One rule book for each factory",
         "chips": ["The Java Memory Model", "The links between threads", "A data race"],
         "show": ["board", "gina", "second"],
         "set": {"gina": {"boxes": 3}},
         "beats": [
             B("You cannot learn the habits of each person. So you write one rule book for all.",
               mark=["book"], add=["book"], move=[["rb", "write", 600]]),
             B("In the code, that is the Java Memory Model. It is the contract above the three layers.",
               mark=["book"], notes=[["left", "the rule book is the JMM", "sand"]]),
             B("It names each link between two threads: a `volatile` field, a lock, start and join, and the concurrent classes.",
               "It names each link between two threads: a volatile field, a lock, start and join, and the concurrent classes.",
               mark=["book"], notes=[["left", "the rule book is the JMM", "sand"], ["right", "volatile, a lock, start(), join()", "plain"]]),
             B("With no link, the program has a data race. Two threads use one variable, one writes it, and nothing links the two.",
               mark=["board"], notes=[["low", "no link: a data race", "danger"]]),
             B("Give each read of shared data a link to the write that it needs. Then the layers below are not your problem.",
               mark=["book"], move=[["rb", "write", 0]]),
         ]},
        # ---- the return
        {"part": 5, "title": "Friday again, and Gina goes home",
         "chips": ["A `volatile` write", "A `volatile` read", "A link, not luck"],
         "show": ["board", "you", "gina", "store"],
         "set": {"board": {"mat": RED}, "gina": {"boxes": 3}},
         "beats": [
             B("It is Friday again, and the store is full. You write stop in the red frame.",
               mark=["you"], set={"board": {"mat": RED, "rows": ["!stop"]}}, move=[["yb", "write", 0]]),
             B("Gina looks before each box. She sees stop, and she goes home.",
               mark=["gina"], set={"board": {"mat": RED, "rows": ["!stop"]}, "gina": {"person": False}}, move=[["gb", "ping", 0]],
               notes=[["low", "a volatile write, then a volatile read", "mint"]]),
             B("In your code, look for a loop that reads a plain flag, and look for its link to the write.",
               mark=["board"], set={"board": {"mat": RED, "rows": ["!stop"]}, "gina": {"person": False}},
               notes=[["right", "a plain flag in a loop?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/jmm-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
