"""Lesson perf-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/perf-02.py

Each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21; the decisions of C2 also with OpenJDK 21.0.13). The runs, the sources and the
choice of each figure are in brief/retrofit/perf-02.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l02"
SRC = "labs/performance/src"
P = f"java/workbench/performance/{UNIT}"
K = f"kotlin/workbench/performance/{UNIT}"
read = lambda p: (ROOT / p).read_text()
run = lambda cls, args="": f"./gradlew -q :performance:demo -Pmain=workbench.performance.{UNIT}.{cls}{' -Pargs=' + args if args else ''} --offline"
def demo(name, args=""):
    """A Java demo Foo.java and its Kotlin twin Foo.kt (class FooKt), read from the lab files."""
    d = {"lang": "java", "title": f"{name}.java", "src": read(f"{SRC}/demo/{P}/{name}.java"), "run": run(name, args), "file": f"{SRC}/demo/{P}/{name}.java"}
    d["alt"] = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{SRC}/demo/{K}/{name}.kt"), "run": run(name + "Kt", args), "file": f"{SRC}/demo/{K}/{name}.kt"}
    return d
def cut(path, first, last):
    """The lines of a lab file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(f"{SRC}/{path}").splitlines()
    a = next(i for i, r in enumerate(rows) if first in r)
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last): return cut(f"demo/{P}/{name}.java", first, last)
def kt(name, first, last): return cut(f"demo/{K}/{name}.kt", first, last)
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 6 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")
def bash(*lines): return {"lang": "bash", "title": "terminal", "src": "\n".join(lines), "run": ""}

HS = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/hotspot/share"
INL, CALL = HS + "/opto/bytecodeInfo.cpp", HS + "/opto/doCall.cpp"
GLOB = HS + "/runtime/globals.hpp"
INTR = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/classes/jdk/internal/vm/annotation/IntrinsicCandidate.java"
TRAP = HS + "/runtime/deoptimization.hpp"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """Keep the rare path out of a hot method. C2 copies only small methods into their callers, and it counts each byte.

To copy a method into its caller is called inlining. C2 then compiles the two as one piece.

The report service checks the number of words of each document:

""" + pair(jv("InlineBudgetDemo", "static long check(", "return words;") + "\n}", kt("InlineBudgetDemo", "@JvmStatic fun check(", "return words") + "\n}") + """

It looks small, but it has 49 bytes of bytecode in Java, and 66 in Kotlin. Most of them make the text of the error.

C2 decides at each call site: the place in the caller where the call is. Two limits matter:

- A hot call site can take a method of up to 325 bytes. A site is hot when at least 25% of the calls of the caller get there.
- A call site that is not hot can take 35 bytes.

`InlineBudgetDemo` puts the same check at three sites, and asks C2. On the test Mac:

```text
always           check (49 bytes)   inline (hot)
oneInTwo         check (49 bytes)   inline (hot)
oneInEight       check (49 bytes)   failed to inline: too big
shortOneInEight  shortCheck (21 bytes)   inline (hot)
```

JDK 21 gives the same decisions, with fewer words. In the third line, only one call in eight gets to the check. So the limit is 35 bytes, and 49 is too much.

The last line is the repair. The code for the error has its own method:

""" + pair(jv("InlineBudgetDemo", "static long shortCheck(", "return words;") + "\n}", kt("InlineBudgetDemo", "@JvmStatic fun shortCheck(", "return words") + "\n}") + """

`badWordCount` makes the exception and returns it. The check now has 21 bytes in both languages, and fits at each site.

Do not read too much into the word `hot` in `inline (hot)`. C2 prints it for each normal yes, also at a rare site.

Next action: run the box below, and then look at the size of one check of your own with `javap -c`."""
def budget(small):
    def draw(s, x, y):
        s.rect(x + 2, y + 4, 150, 132, "card sky")
        s.text(x + 77, y + 26, "the caller", "lbl")
        if small:
            s.card(x + 12, y + 44, 130, 40, "shortCheck", "acc", sub="21 bytes")
            s.line(x + 146, y + 64, x + 194, y + 64, "ln-b")
            s.card(x + 198, y + 44, 120, 40, "badWordCount", "stone")
        else:
            s.card(x + 12, y + 44, 130, 40, "a call", "stone")
            s.line(x + 146, y + 64, x + 192, y + 64, "ln", True)
            s.card(x + 198, y + 44, 120, 40, "check", "peach", sub="49 bytes")
    return draw
L0 = "Two versions of one caller. In the first, the check has 49 bytes and stays outside, so the caller makes a call. In the second, the short check has 21 bytes and is inside the caller. Only the method for the error stays outside."
A0, B0 = ("49 bytes: C2 leaves it outside", budget(False)), ("21 bytes: C2 copies it in", budget(True))
FIG0 = figure("With the error text in its own method, the check fits into the caller",
              "The compiled caller in two versions. The check runs in one of eight calls.",
              compare(L0, 142, A0, B0), compare(L0, 142, A0, B0, wide=False),
              "From `InlineBudgetDemo` on the test Mac, JDK 25.0.5. JDK 21.0.13 decided the same.")

# ------------------------------------------------------------------ part 2
S1 = """Think of an inlined method as a method that C2 can see through. The call itself costs little. What C2 can leave out after the copy is worth more.

This method makes a small object, and its caller needs only two numbers of it:

""" + pair(jv("AfterInlineDemo", "static Range range", "return r.high()") + "\n}", kt("AfterInlineDemo", "fun range(", "return r.high") + "\n}") + """

`AfterInlineDemo` counts the bytes that each call puts on the heap. The first JVM is normal. The second one has a flag that forbids the copy of `range`:

```text
range() inlined            0.0 bytes a call
range() not inlined       32.0 bytes a call
```

It is the same source code and the same result. In the first JVM, C2 saw both methods as one piece. It saw that the object never leaves `spread`. So it made no object, and kept the two numbers in registers.

The name of this check is escape analysis: does an object get out of the code that C2 sees? C2 can answer only when the methods are copied in. A method that it does not copy is a wall.

Other work needs the copy too. C2 can calculate with a constant that the caller passes. It can take a check out of a loop when the value never changes. For all of that, it must see the two sides of the call.

There is a limit on the other side. C2 stops after 15 methods inside each other, and it does not copy a method whose machine code is already large. So "make all methods tiny" is not the goal. Write clear methods, and look at the few that a profile shows.

Next action: run the box below, and find the line where the object is gone."""
def heap(inl):
    def draw(s, x, y):
        if inl:
            s.rect(x + 2, y + 4, 176, 100, "card sky")
            s.text(x + 90, y + 26, "spread()", "lbl")
            s.card(x + 14, y + 42, 152, 46, "range()", "mint", sub="two numbers")
        else:
            s.card(x + 2, y + 4, 176, 36, "spread()", "sky")
            s.line(x + 90, y + 44, x + 90, y + 63, "ln", True)
            s.card(x + 2, y + 68, 176, 36, "range()", "mint")
        s.rect(x + 216, y + 4, 102, 100, "card butter")
        s.text(x + 267, y + 26, "heap", "lbl")
        if not inl:
            s.line(x + 182, y + 81, x + 210, y + 81, "ln", True)
            s.card(x + 223, y + 66, 88, 30, "32 bytes", "acc")
    return draw
L1 = "Two versions of one call. In the first, range is a separate method and puts an object of 32 bytes on the heap. In the second, range is inside spread as two numbers, and the heap gets nothing."
A1, B1 = ("range() is not inlined", heap(False)), ("range() is inlined", heap(True))
FIG1 = figure("After the copy, the object never gets to the heap",
              "What one call of `spread` does, with and without the copy of `range`.",
              compare(L1, 112, A1, B1), compare(L1, 112, A1, B1, wide=False),
              "From `AfterInlineDemo` on the test Mac, JDK 25.0.5: 32.0 and 0.0 bytes for each call, the same in three runs, in Java and in Kotlin.")

# ------------------------------------------------------------------ part 3
S2 = """Count the types that get to a call. With one or two, C2 can copy the method in. With three, it usually cannot.

The loop of the report service calls `b.millis()` for each block. `Block` is an interface, so the source code does not say which method runs. C2 looks at the notes of C1: which types came to this call site?

`TypeProfileDemo` gives the same loop four mixes of blocks:

```text
one type
   Paragraph::millis   inline (hot)
two types
   Heading::millis   inline (hot)
   Paragraph::millis   inline (hot)
three types
   Block::millis   failed to inline: virtual call
three, one with 96%
   Paragraph::millis   inline (hot)
```

Read the lines with these three rules:

- One type: C2 copies its method in, with a quick check in front: is this block a paragraph? Such a call is monomorphic.
- Two types: C2 copies both in, with two checks. This is bimorphic.
- Three or more: the call is megamorphic. C2 makes a virtual call: the program looks up the method in the class of the object each time. If one type has 90% or more, C2 copies that one in.

What does it cost? `MegamorphicBench` reads a document of 1,024 blocks. In three runs on the test Mac, one type took 764 to 877 ns, and two types took 1,121 to 1,570 ns. Three types took 4,150 to 4,542 ns. The Mac had much other work, and the error of each number was larger than the number. So use only the order: three types cost some times more.

The word `final` does not help here. A `record` is always final, and so is a class in Kotlin. C2 still needs to know which class comes to the call.

This is no reason to write fewer classes. It matters in a loop that runs millions of times, and not at a call that takes a millisecond.

Next action: run the box below, and change the fourth mix to 80%."""
R2 = [("1 type", 777, "777 ns", "stone"), ("2 types", 1570, "1,570 ns", "stone"), ("3 types", 4542, "4,542 ns", "stone")]
L2 = "The time for one document of 1,024 blocks. One type at the call: 777 nanoseconds. Two types: 1,570. Three types: 4,542."
FIG2 = figure("The third type makes the call slow",
              "The time to read one document of 1,024 blocks, in nanoseconds, for the number of types at the call.",
              bars(R2, 4542, L2, 2), bars(R2, 4542, L2, 2, wide=False),
              "From the first of three runs of `MegamorphicBench` on the test Mac with much other work, JDK 25.0.5. The error of each value is large, and the order was the same in each run.")

# ------------------------------------------------------------------ part 4
S3 = """When C2 was wrong about your code, the program goes on with the correct result. The JVM throws the machine code away, and makes new code with new notes.

C2 makes code only for that which the notes show. For all other cases it puts an uncommon trap. `DeoptDemo` goes into two of these traps. This is the loop:

""" + pair(jv("DeoptDemo", "long ms = blocks[i]", "else total"), kt("DeoptDemo", "val ms = blocks[i]", "else total")) + """

In phase 1, the document has only paragraphs, and no block is folded. In phase 2, one block is folded, so the reader skips it. In phase 3, headings and quotes come. These are the important lines, shortened:

```text
phase 2: one folded block per document
... cid=  24  level=4 ... readingMillis ... trap_bci=27 unstable_if reinterpret
33   24       4       ...DeoptDemo::readingMillis (52 bytes)   made not entrant: uncommon trap
37   27       4       ...DeoptDemo::readingMillis (52 bytes)
phase 3: headings and quotes arrive
... cid=  27  level=4 ... readingMillis ... trap_bci=16 class_check maybe_recompile
43   27       4       ...DeoptDemo::readingMillis (52 bytes)   made not entrant: uncommon trap
43   33       4       ...DeoptDemo::readingMillis (52 bytes)
```

`unstable_if` is a branch that C2 left out: instruction 27 is the `if (folded[i])`. `class_check` is a type that did not come before: instruction 16 is the call of `millis()`.

The trap moves the call to the interpreter, at the exact instruction, with all its local variables. This step is called deoptimization. Then the method gets new notes, and C2 compiles it again. Here the new code was there after 4 ms in phase 2, and after less than 1 ms in phase 3.

Some traps after a start are normal. They are normal too when a new kind of input comes the first time. The same method again and again, hours after the start, is worth a look. Java Flight Recorder has a view for it, `deoptimizations-by-reason`.

The JVM also has a limit. After 400 compiles of one method, the method stays in the interpreter. Not measured on the test Mac. Source: the flag `PerMethodRecompilationCutoff` in `globals.hpp`.

Next action: run the box below, and match each `trap_bci` to a line of the loop."""
F3 = [(("C2 code", "C2 code"), "number 24", "mint"), (("A trap fires", "A trap fires"), "a folded block", "acc"), (("Interpreter", "Interpreter"), "same call goes on", "stone"), (("New notes", "New notes"), "C1, or interpreter", "sky"), (("C2 code", "C2 code again"), "number 27", "mint")]
L3 = "The life of one method after a wrong guess, in five stages. C2 code number 24 runs. A trap fires at a folded block. The same call goes on in the interpreter. New notes come from C1 or the interpreter. New C2 code, number 27, runs."
def deopt(wide):
    if not wide: return flow(L3, F3, wide=False)
    s, w = Svg(700, 172, L3), 190
    X = [26, 255, 484]
    s.card(X[0], 10, w, 52, F3[0][0][0], "mint", sub=F3[0][1])
    s.line(X[0] + w + 5, 36, X[1] - 6, 36, "ln", True)
    s.card(X[1], 10, w, 52, F3[1][0][0], "acc", sub=F3[1][1])
    s.line(X[1] + w + 5, 36, X[2] - 6, 36, "ln", True)
    s.card(X[2], 10, w, 52, F3[2][0][0], "stone", sub=F3[2][1])
    s.line(X[2] + w / 2, 67, X[2] + w / 2, 104, "ln", True)
    s.card(X[2], 110, w, 52, F3[3][0][0], "sky", sub=F3[3][1])
    s.line(X[2] - 5, 136, X[1] + w + 6, 136, "ln", True)
    s.card(X[1], 110, w, 52, F3[4][0][0], "mint", sub=F3[4][1])
    return s.svg()
FIG3 = figure("A trap sends the call to the interpreter, and C2 starts again with new notes",
              "The way of `readingMillis` in phase 2 of the demo.",
              deopt(True), deopt(False),
              "From `DeoptDemo` on the test Mac, JDK 25.0.5. The numbers of the compiles change with each run.")

# ------------------------------------------------------------------ part 5
S4 = """Call the method of the JDK in hot code, and do not write the loop again. For some methods, the JVM has machine code that people wrote by hand.

Such a method is an intrinsic. Its Java code is in the JDK, and the interpreter runs it. C2 does not compile that code. It puts in the instructions that it has ready.

`IntrinsicsDemo` uses three of them in the report service, and prints what C2 says:

```text
java.lang.Long::bitCount (61 bytes)   (intrinsic)
java.lang.Math::addExact (32 bytes)   (intrinsic)
java.util.Arrays::equals (43 bytes)   (intrinsic)
```

| Method | Its work in the report service |
|---|---|
| `Long.bitCount` | counts the text styles of a document: one bit for each style |
| `Math.addExact` | adds the words of many documents, and throws if the sum is too large |
| `Arrays.equals` | compares two texts, byte by byte |

What do you lose with your own loop? `HandLoopDemo` compares two equal texts of 64 KB. On the test Mac, the loop took 19 to 41 microseconds in four runs, and `Arrays.equals` took 2.3 to 4.1. In each run, the method of the JDK was 8 to 12 times as fast. The loop looks at one byte in each lap, and the ready code looks at many bytes in one step.

The size in bytes does not matter here. 61 bytes are above the limit of 35, but C2 does not copy them.

Kotlin gets the same code. `contentEquals` calls `Arrays.equals`, and `countOneBits` calls `Long.bitCount`. The Kotlin demo prints the same three lines.

In the source code of the JDK, such methods have the annotation `@IntrinsicCandidate`. Its text says that a JVM is free to use the Java code in place of the ready code. So this is no promise for each processor.

Next action: run the box below, and then search one hot method of yours for a loop over bytes."""

# ------------------------------------------------------------------ the record
CP = "performance/build/classes/java/demo"
L = {
 "id": "perf-02", "format": 2,
 "title": "Inlining, deoptimization and intrinsics",
 "minutes": 65,
 "goal": "By the end, you can say why C2 copies a method into its caller or not, and make a hot method small enough. You can count the types at a call, and say what the third one costs. You can also read a deoptimization in the log, and say if it is normal.",
 "before": [{"id": "perf-01", "idea": "C1 code takes notes about branches and types, and C2 uses these notes. `made not entrant: uncommon trap` says that C2 left something out."},
            {"id": "cls-02", "idea": "`javap -c` prints the bytecode of a method with the number of each instruction."}],
 "warmup": {
  "q": "A loop calls `block.millis()` millions of times. Until now, only paragraphs and headings came to this call. Now a third of all blocks are quotes. What does C2 do with the call?",
  "options": ["Nothing, because its code already fits each `Block`", "It throws the code away, and compiles the call with no copy of the methods", "It copies all three methods in, because they are short", "It leaves the method in the interpreter from now on"],
  "answer": 1,
  "why": "The code had copies for two types, and a trap for all others. The first quote fires the trap. In the new notes, three types have about the same part, so C2 makes a virtual call. `TypeProfileDemo` shows it: `failed to inline: virtual call`."
 },
 "sections": [
  {"h": "Inlining: copying a small method into its caller, within a budget", "body": S0, "figure": FIG0,
   "refs": [{"title": "bytecodeInfo.cpp (JDK 25): the rules of C2 for inlining", "url": INL, "kind": "read"}],
   "try": {"title": "Ask C2 about one check", "minutes": 5,
    "steps": ["Read the four callers of the demo. Write for each one if C2 takes the check.",
              "Run the command of the box, and compare.",
              "Change `(i & 7)` to `(i & 3)` in `oneInEight`, so one call in four gets there. Run it again, and then put the 7 back."],
    "code": demo("InlineBudgetDemo"),
    "expect": "The four lines of the text, the same in each run. One call in four is 25%, the exact limit, and then C2 says `inline (hot)`. The Kotlin check has 66 bytes, because `format` is an inline function and `kotlinc` copies its body into the check."}},
  {"h": "What C2 can do after the copy", "body": S1, "figure": FIG1,
   "refs": [{"title": "bytecodeInfo.cpp (JDK 25): the limits for depth and for large machine code", "url": INL, "kind": "read"}],
   "try": {"title": "Make an object disappear", "minutes": 4,
    "steps": ["Write how many bytes a call of `spread` needs. A `Range` has two numbers of 8 bytes, and a header.",
              "Run the command of the box.",
              "Add a field `static Range last;`, and write `last = r;` in `spread`. Run it again: what does the first line say now? Then take it out."],
    "code": demo("AfterInlineDemo"),
    "expect": "0.0 and 32.0 bytes a call. The flag `-XX:CompileCommand=dontinline` forbids the copy in the second JVM. With the field `last`, the object gets out of the method, so the first line also says 32.0 bytes."}},
  {"h": "C2 bets on the types it has seen at each call", "body": S2, "figure": FIG2,
   "refs": [{"title": "doCall.cpp (JDK 25): one type, two types, and the type with 90%", "url": CALL, "kind": "read"}],
   "try": {"title": "Count the types at a call", "minutes": 5,
    "steps": ["Run the command of the box, and find the one call that C2 does not copy.",
              "Change the fourth mix to 800, 100 and 100. Run it again, and then put the numbers back.",
              f"Run `{run('MegamorphicBench')}`. It takes about 10 seconds. JMH prints some warnings about `sun.misc.Unsafe`, and you can ignore them."],
    "code": demo("TypeProfileDemo"),
    "expect": "The four answers of the text. With 80%, the fourth mix also says `virtual call`, because 80 is below 90. In the benchmark, three types take about 4 to 6 times as long as one. The numbers move much with the load of the computer."}},
  {"h": "When a bet loses: uncommon traps and deoptimization", "body": S3, "figure": FIG3,
   "refs": [{"title": "deoptimization.hpp (JDK 25): the list of reasons", "url": TRAP, "kind": "read"},
            {"title": "globals.hpp (JDK 25): the limit of 400 compiles", "url": GLOB, "kind": "read"}],
   "try": {"title": "Fire two traps", "minutes": 4,
    "steps": ["Write which phase brings the first `uncommon trap` for a line with tier 4.",
              "Run the command of the box. Find the two reasons, `unstable_if` and `class_check`.",
              "Find the next line with tier 4 and no `%` after each trap. That is the new code."],
    "code": demo("DeoptDemo"),
    "expect": "Phase 2 has `trap_bci=27 unstable_if`, and phase 3 has `trap_bci=16 class_check`. Some lines come two times, because there is one version for the loop (`%`) and one for new calls. The log and the program write at the same time, so a line can be cut. In Kotlin the method has 68 bytes, and the traps are at 43 and 32."}},
  {"h": "Intrinsics: JDK methods with ready machine code", "body": S4,
   "no_figure": "Three methods with the same property are a table, and the two times are one sentence.",
   "refs": [{"title": "IntrinsicCandidate.java (JDK 25): what the annotation promises", "url": INTR, "kind": "read"}],
   "try": {"title": "Your loop against the JDK", "minutes": 4,
    "steps": ["Write how many times as fast `Arrays.equals` is, in your opinion.",
              "Run the command of the box two times.",
              f"Run `{run('IntrinsicsDemo')}`, and find `Arrays::equals` in its output."],
    "code": demo("HandLoopDemo"),
    "expect": "Your loop took 19 to 41 microseconds on the test Mac, and `Arrays.equals` took 2.3 to 4.1. The numbers move with the load, and the method of the JDK was 8 to 12 times as fast in each run. The Kotlin twin gave about 8 to 15 times."}}
 ],
 "analogy": "Picture a cook with a book of recipes. One recipe says: \"make the sauce of page 12\". The cook makes this dish all day, so she copies the sauce into the recipe. Now she sees both at once, and cuts the onions for both at the same time. This is the copy that C2 makes.\n\nHer card has little room, so she copies only short recipes. If page 12 has a long text for the case that the sauce burns, she does not copy it. Put that text on a page of its own, and the sauce fits.\n\nAlmost each guest takes fries, so she keeps fries ready. That is the type profile. When a guest wants rice, she goes back to the book. That is a trap.\n\nThe picture breaks in one place. A real cook can skip the text for the fire. C2 counts it.",
 "in_your_world": "You meet this when a profile shows a small method that takes much time. Ask two questions. Does C2 copy it in? How many types get to the call?\n\nLook at checks and log lines in hot methods. They often make a long text for a case that never comes. Move that text into its own method.\n\nMost code does not need this. A call that reads a database takes milliseconds, and the copy saves nanoseconds. Write clear code first, and look at these rules only for the methods that a profile shows.",
 "mistake": "The usual mistake is to make a class `final`, or to join methods by hand, because \"calls are slow\". C2 copies a short method in by itself, with or without `final`. One large method is worse: above 325 bytes, C2 copies it nowhere.\n\nThe fix is to ask C2. Run the program with `-XX:+UnlockDiagnosticVMOptions -XX:+PrintInlining`, and look for the name of your method. `too big` and `virtual call` are two different problems, and they need two different repairs.",
 "compare": {
  "title": "The short check in Java and in Kotlin",
  "java": {"title": "InlineBudgetDemo.java", "src": jv("InlineBudgetDemo", "static long shortCheck(", "MAX_WORDS, words));") + "\n}"},
  "kotlin": {"title": "InliningDemo.kt", "src": kt("InliningDemo", "fun requireWordCountSplit", "got %d\".format")},
  "note": "The two short checks have 21 bytes, and C2 copies both. The long versions are different: 49 bytes in Java and 66 in Kotlin. `String.format` of Kotlin is an `inline` function, so its body is in your method before the JVM sees it.\n\nKotlin has `require(words > 0) { \"...\" }`. It is an inline function too, so the code for the message is in your method. In a very hot check, use a method of your own for the message."
 },
 "worked": {
  "title": "Find out why C2 does not copy a check",
  "steps": [
   {"say": "Ask the JVM. `InliningDemo` calls a long check and a short check from one method, each in one of eight calls. Keep the lines about the checks.",
    "code": run("InliningDemo"), "lang": "bash"},
   {"say": "C1 and C2 both say what they decided. C1 says `callee is too large`. The lines of C2 come after the compile with tier 4. The number after the `@` is the instruction of the call.",
    "code": "83   17       4       ...InliningDemo::summarize (37 bytes)\n      @ 15   ...InliningDemo::requireWordCountInline (49 bytes)   failed to inline: too big\n      @ 30   ...InliningDemo::requireWordCountSplit (21 bytes)   inline (hot)", "lang": "text"},
   {"say": "`too big` means: the call site is not hot, and the method has more than 35 bytes. At a hot site, the words are `hot method too big`, and the limit is 325.",
    "code": "if (size > max_inline_size) {\n  if (max_inline_size > default_max_inline_size) {\n    set_msg(\"hot method too big\");\n  } else {\n    set_msg(\"too big\");", "lang": "text"},
   {"say": "Where do the 49 bytes come from? `javap -c` shows it. The test of the number ends at instruction 10. All after it makes the text: an array, two objects for the numbers, and the call of `String.format`.",
    "code": f"javap -c -p -cp {CP} workbench.performance.l02.InlineBudgetDemo | grep -A 24 'long check('", "lang": "bash"},
   {"say": "Move that code into `badWordCount`. Return the exception, and throw it in the check. Then `javac` knows that the method ends there. Keep the text of the error as it is: a person can have an alert that looks for it.",
    "code": jv("InlineBudgetDemo", "static long shortCheck(", "return words;") + "\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": kt("InlineBudgetDemo", "@JvmStatic fun shortCheck(", "return words") + "\n}"}
  ]
 },
 "lab": {
  "title": "Fit two hot checks into the inlining budget",
  "minutes": 15,
  "files": ["labs/performance/src/main/java/workbench/performance/l02/DocumentGuards.java"],
  "run": "./gradlew :performance:test --tests 'workbench.performance.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. Two of the four fail: `requireWordCount` has 49 bytes, and `requireTitle` has 68. The limit of the test is 35.",
   "Look at the sizes yourself with the `javap` command in the comment of `DocumentGuards`. The number of the last instruction plus one is the size.",
   "Move the text of the error out of `requireWordCount`, into a private static method that returns the exception.",
   "Do the same for `requireTitle`. A `null` title must still give `got null`.",
   "Run the tests until all four pass."
  ],
  "hints": [
   "The form that fits: `if (bad) throw badWordCount(words); return words;`.",
   "The choice between `null` and the length belongs in the second method too. Give it the title, and not the length.",
   "In the reference answer, the two methods have 21 and 27 bytes."
  ],
  "done_when": "All four tests in `DocumentGuardsTest` pass."
 },
 "drill": {
  "title": "Make a check small from memory",
  "minutes": 5,
  "prompt": "Close this page. Write a method `requirePage(int page, int last)`. It returns `page` when it is from 1 to `last`. If not, it throws an `IllegalArgumentException` with both numbers in the text. The hot method must fit into 35 bytes of bytecode. Then say what C2 prints for it at a call site that is not hot.",
  "answer": {"lang": "java", "src": "static int requirePage(int page, int last) {\n    if (page < 1 || page > last) throw badPage(page, last);   // a short test, and one call\n    return page;\n}\n\nprivate static IllegalArgumentException badPage(int page, int last) {\n    return new IllegalArgumentException(\"page must be 1 to \" + last + \", got \" + page);\n}\n// C2 prints: requirePage (18 bytes)   inline (hot)",
   "alt": {"lang": "kotlin", "src": "fun requirePage(page: Int, last: Int): Int {\n    if (page < 1 || page > last) throw badPage(page, last)    // a short test, and one call\n    return page\n}\n\nprivate fun badPage(page: Int, last: Int) =\n    IllegalArgumentException(\"page must be 1 to $last, got $page\")\n// C2 prints: requirePage (18 bytes)   inline (hot)"}}
 },
 "recap": [
  "C2 copies a method of up to 325 bytes at a hot call site, and of up to 35 bytes at the others. The text of an error counts too, so give it its own method.",
  "After the copy, C2 sees both sides of the call. In the demo, an object of 32 bytes was then never made.",
  "With one or two types at a call, C2 copies the methods in. With three, it makes a virtual call, unless one type has 90%.",
  "For a case that the notes never showed, C2 puts a trap. The trap gives the call to the interpreter, and C2 compiles the method again.",
  "An intrinsic has ready machine code in the JVM. `Arrays.equals` was 8 to 12 times as fast as a loop of our own."
 ],
 "quiz": [
  {"q": "A method of 60 bytes runs in each call of its caller. A method of 40 bytes runs in one of ten calls. Which ones does C2 copy in?",
   "options": ["Only the one with 40 bytes", "Only the one with 60 bytes", "Both of them", "None of them"], "answer": 1,
   "why": "A call that runs each time is hot, so the limit is 325 bytes, and 60 fits. One call in ten is below 25%. There the limit is 35 bytes, and 40 is too big."},
  {"q": "A hot loop calls `shape.area()`. Circles are 94% of the shapes, and squares and triangles are 3% each. What does C2 do?",
   "options": ["It copies in the method of the circle", "It makes a virtual call for each shape", "It copies all three methods in", "It does not compile the loop"], "answer": 0,
   "why": "Three types come to the call, but one of them has more than 90%. C2 copies that one in, and the others take a slower way. `TypeProfileDemo` shows the same with 96%."},
  {"q": "A method makes a small `Point`, reads its two fields, and drops it. A colleague wants to replace it with two local variables, to save the object. What do you check first?",
   "options": ["If `Point` is `final`", "If the heap is large enough", "If the method is `static`", "If each call puts bytes on the heap at all"], "answer": 3,
   "why": "If C2 copies the code in, it can see that the object never gets out, and makes none. In our demo, that was 0 bytes a call. Count the bytes of the warm program before you make the code less clear."},
  {"q": "The log shows `readingMillis ... made not entrant: uncommon trap` one time, ten seconds after the first document with a table. What do you do?",
   "options": ["Give the JVM a larger code cache", "Turn C2 off with a flag", "Nothing: a new kind of input came, and C2 compiled the method again", "Make the class of the table `final`"], "answer": 2, "from": "perf-01",
   "why": "C2 left the table out, because the notes did not have one. The trap fires at the first table, and the method gets new code. One time is normal. The same line again and again is worth a look."},
  {"q": "`Arrays.equals` has 43 bytes, and the call site runs in one of twenty calls. Does the size matter for C2?",
   "options": ["Yes, 43 is above 35, so C2 makes a call", "No, because C2 has ready machine code for this method", "Yes, but only in Kotlin", "No, because all methods of the JDK are below the limit"], "answer": 1,
   "why": "The method is an intrinsic. C2 puts in the ready code, and does not compile the 43 bytes. The log has the word `(intrinsic)` in such a line."}
 ],
 "flashcards": [
  {"front": "What does the word inlining mean?", "back": "The compiler copies a method into its caller, and compiles the two as one piece."},
  {"front": "Which two sizes decide if C2 copies a method in?", "back": "325 bytes at a hot call site (25% of the calls of the caller or more), and 35 bytes at the others."},
  {"front": "Why does the text of an error make a check slower?", "back": "C2 counts all bytes of the method, also the ones that never run. A large method is not copied in."},
  {"front": "What does escape analysis ask?", "back": "Does an object get out of the code that C2 sees? If not, C2 can leave the object out."},
  {"front": "Monomorphic, bimorphic, megamorphic: what is the difference?", "back": "One, two, or three and more types at one call site. C2 copies the methods in for the first two."},
  {"front": "What does `unstable_if` say in a deoptimization log?", "back": "C2 left a branch out because it never ran, and then it ran."},
  {"front": "What is an intrinsic?", "back": "A JDK method for which the JVM has machine code ready, such as `Arrays.equals` or `Long.bitCount`."}
 ],
 "terms": [
  {"term": "Inlining", "plain": "To copy a method into its caller, so that the compiler sees both as one piece."},
  {"term": "Call site", "plain": "One place in the bytecode where a call is."},
  {"term": "Escape analysis", "plain": "The check if an object gets out of the compiled code. If it does not, C2 can leave it out."},
  {"term": "Type profile", "plain": "The notes for one call: which types came, and how often."},
  {"term": "Megamorphic", "plain": "A call that gets three or more types, with no type that has 90%."},
  {"term": "Virtual call", "plain": "A call that looks up the method in the class of the object each time."},
  {"term": "Deoptimization", "plain": "The change from machine code back to the interpreter in the middle of a call."},
  {"term": "Intrinsic", "plain": "A method of the JDK for which the JVM has ready machine code."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"I split the check into two methods. Now there is one more call, so it must be slower.\" Explain why the split can make the code faster, and how you show it.",
  "answer": "The second method runs only for an error, so in normal work there is no more call. The first method got much smaller: 21 bytes in place of 49. C2 copies a method of up to 35 bytes into a caller also when the call is rare. So now the check is a part of the caller, and there is no call at all. C2 also sees through it, and can leave other work out. I show it with `-XX:+PrintInlining`: the line changed from `too big` to `inline (hot)`."
 },
 "deeper": {
  "minutes": 8,
  "body": "Ask C2 about one method of a large program. `-XX:+PrintInlining` prints all methods, and that is too much. This flag prints one:\n\n```bash\njava -XX:+UnlockDiagnosticVMOptions '-XX:CompileCommand=PrintInlining,*Hot::readingMillis' \\\n  -cp " + CP + " workbench.performance.l01.Hot child\n```\n\nThe star stands for the package. Use the name of your class and your method.\n\nA second good source is `bytecodeInfo.cpp`. The method `should_inline` has the two limits of this lesson in about 60 lines, and `should_not_inline` has the reasons against a copy."
 },
 "sources": [
  {"title": "bytecodeInfo.cpp (JDK 25): the rules of C2 for inlining", "url": INL},
  {"title": "doCall.cpp (JDK 25): one type, two types, and the type with 90%", "url": CALL},
  {"title": "deoptimization.hpp (JDK 25): the reasons of a trap", "url": TRAP},
  {"title": "globals.hpp (JDK 25): PerMethodRecompilationCutoff", "url": GLOB},
  {"title": "IntrinsicCandidate.java (JDK 25)", "url": INTR}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/perf02_stage.py)
from perf02_stage import STAGE
L["stage"] = STAGE
save(L, 5.6)
