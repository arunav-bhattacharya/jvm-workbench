"""Lesson ksp-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/ksp-06.py

Each output in this lesson comes from a run of a lab demo or of the real build in labs/ksp/app on the test Mac
(Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, Gradle 9.8.2). The runs, the sources and the
choice of each figure are in brief/retrofit/ksp-06.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow, sequence, tw

UNIT = "l06"
LAB = "labs/ksp/src"
DJ, DK = f"{LAB}/demo/java/workbench/ksp/{UNIT}/demo", f"{LAB}/demo/kotlin/workbench/ksp/{UNIT}/demo"
SOL = f"{LAB}/solution/kotlin/workbench/ksp/{UNIT}"
APP = f"labs/ksp/app/src/{UNIT}"
AK, AJ = f"{APP}/kotlin/workbench/ksp/app/{UNIT}", f"{APP}/java/workbench/ksp/app/{UNIT}"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew -q :ksp:demo -Pmain=workbench.ksp.{UNIT}.demo.{cls} --offline"
KSP = "./gradlew :ksp:app:kspL06Kotlin --rerun --offline"
def demo(name):
    """A KSP demo in Kotlin and its javac twin, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{DK}/{name}.kt"), "run": run(name + "Kt"), "file": f"{DK}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java (javac)", "src": read(f"{DJ}/{name}Java.java"), "run": run(name + "Java"), "file": f"{DJ}/{name}Java.java"}}
def cut(path, first, last):
    """The lines of a lab file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = next(i for i, r in enumerate(rows) if first in r)
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def pair(java, kotlin): return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def bash(*lines): return {"lang": "bash", "title": "terminal", "src": "\n".join(lines), "run": ""}
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 6 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

RECEIPT = f"{SOL}/ReceiptProcessor.kt"
CARDS = f"{SOL}/InventoryProcessor.kt"
JR = f"{DJ}/RoundsDemoJava.java"
MULTI = "https://kotlinlang.org/docs/ksp-multi-round.html"
RENV = "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/annotation/processing/RoundEnvironment.html"
FILER = "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/annotation/processing/Filer.html"

# ------------------------------------------------------------------ part 1
S0 = """A file that a processor writes in one round is visible in the next round, for each processor. A round is one pass: KSP calls `process()` on each processor, one after the other.

The lab has two processors. The receipt processor is new. For each class with `@Moving`, it writes a receipt: `Lamp` gets `LampReceipt`, with the same properties and `signedBy`. The receipt has the annotation `@Inventory`. The card processor is the one from the lesson on your first processor. It writes a card for each class with `@Inventory`.

You then use the two generated files like this:

""" + pair(cut(f"{AJ}/MovingDayJava.java", "LampReceipt lampReceipt", "LampReceipt lampReceipt") + "\n" + cut(f"{AJ}/MovingDayJava.java", "LampReceiptInventoryCardKt", "LampReceiptInventoryCardKt"),
           cut(f"{AK}/MovingDay.kt", "val lampReceipt", "val lampReceipt") + "\n" + cut(f"{AK}/MovingDay.kt", "println(lampReceipt", "println(lampReceipt")) + """

The card processor comes second in each round. Does it see `LampReceipt` in round 1? The two processors log one line for each round. These are the first four lines of the real build:

```text
w: [ksp] [receipts] round 1: wrote [LampReceipt], set aside [Van]
w: [ksp] [cards] round 1: wrote cards for [Box]
w: [ksp] [receipts] round 2: wrote [VanReceipt], set aside []
w: [ksp] [cards] round 2: wrote cards for [LampReceipt]
```

No. In round 1 it finds only `Box`, which is in your source code. In round 2 it finds `LampReceipt`.

We also changed the order of the two processors in the services file. The card for `LampReceipt` again came in round 2. So do not use the order of the processors to solve a problem between them.

javac has rounds too, with the same rule.

Next action: run the box below, and find the round of each generated file."""
L0 = ("KSP, the receipt processor and the card processor take turns. Round 1: KSP calls the receipt processor, which writes LampReceipt. KSP calls the card processor, which finds only Box. Round 2: KSP calls the receipt processor again, and then the card processor, which now finds LampReceipt.")
P0 = [("KSP", "stone"), (("receipt processor", "receipts"), "mint"), (("card processor", "cards"), "mint")]
R0 = [("call", 0, 1, ("round 1: process()", "round 1")), ("reply", 1, 0, ("writes LampReceipt", "LampReceipt")),
      ("call", 0, 2, ("round 1: process()", "round 1: process()")), ("reply", 2, 0, ("finds only Box", "finds only Box")),
      ("call", 0, 1, ("round 2: process()", "round 2")), ("reply", 1, 0, ("writes VanReceipt", "VanReceipt")),
      ("call", 0, 2, ("round 2: process()", "round 2: process()")), ("reply*", 2, 0, ("finds LampReceipt", "finds LampReceipt"))]
FIG0 = figure("The card processor finds `LampReceipt` one round after it was written",
              "The first two rounds of the real build. KSP calls one processor at a time.",
              sequence(L0, P0, R0), sequence(L0, P0, R0, wide=False),
              "From the log of `kspL06Kotlin` on the test Mac, with KSP 2.3.14. `VanReceipt` is the subject of part 3.")

# ------------------------------------------------------------------ part 2
S1 = """KSP starts a new round only if the last round wrote a file. When a round writes nothing, KSP stops.

So the last round is always an empty one. These are the other lines of the same build:

```text
w: [ksp] [receipts] round 3: wrote [], set aside []
w: [ksp] [cards] round 3: wrote cards for [VanReceipt]
w: [ksp] [receipts] round 4: wrote [], set aside []
w: [ksp] [cards] round 4: wrote cards for []
w: [ksp] [receipts] finish() after 4 rounds
```

The build has three annotated classes, and it needs four rounds. After the last one, KSP calls `finish()` on each processor. The file does not need to be Kotlin. In `LastRoundDemo`, a text file also started a new round.

How does a processor know the number of its round? It counts. KSP makes one object of your processor for the full build, so a field keeps its value from round to round:

""" + pair(cut(JR, "private int round", "private int round") + "\n\n@Override\npublic boolean process(Set<? extends TypeElement> annotations, RoundEnvironment roundEnv) {\n    round++;\n    // ...\n}",
           cut(RECEIPT, "private var round", "private var round") + "\n\nfun processReceipts(resolver: Resolver): List<KSAnnotated> {\n    round++\n    // ...\n}") + """

Keep your own values in fields, and do not keep the `Resolver`. Each round brings a new one. The documentation also says that not all symbols are good in a later round. Keep a name, and ask the new `Resolver`.

The log uses `logger.warn`, because Gradle shows warnings with no extra flag.

Next action: run the box below, and add one round to the build."""
L1 = ("Four rounds in a row, and then finish. Round 1 writes two files, round 2 writes two files, round 3 writes one file, round 4 writes no file, so KSP calls finish.")
F1 = [("round 1", "2 files", "mint"), ("round 2", "2 files", "mint"), ("round 3", "1 file", "mint"), ("round 4", "no file", "acc"), ("finish()", "one time", "stone")]
FIG1 = figure("The round that writes nothing is the last one",
              "The number of files that the two processors wrote in each round of the real build.",
              flow(L1, F1), flow(L1, F1, wide=False),
              "From the log of `kspL06Kotlin` on the test Mac: five generated files for three annotated classes.")

# ------------------------------------------------------------------ part 3
S2 = """If a class needs a type that does not exist yet, return the class from `process()`. KSP then gives it to you again in the next round. This is called deferral.

`Van` is such a class. Its property has a type that the same build writes:

```kotlin solo
""" + cut(f"{AK}/MoveMate.kt", "data class Van", "data class Van").replace("data class", "@Moving\ndata class") + """
```

In round 1 there is no `LampReceipt`. KSP gives you an error type in its place: a type that it cannot find. A processor that does not check for this stops with an exception:

```text
java.lang.IllegalArgumentException: Error type '<ERROR TYPE: LampReceipt>' is not resolvable in the current round of processing.
```

So split the classes first. `validate()` gives `false` for a class with an error type in its declaration:

""" + pair(cut(JR, "for (TypeElement type : candidates)", "else waiting.add") + "\n}",
           cut(RECEIPT, "val (ready, later)", "val (ready, later)") + "\n// ... write a receipt for each class in ready\n" + cut(RECEIPT, "waiting = later", "waiting = later") + "\nreturn later") + """

The list that you return is the list of the classes that wait. In round 2, `getSymbolsWithAnnotation` gives the classes of the new files, and the classes that waited. `LampReceipt` exists now, so `Van` is valid, and the processor writes `VanReceipt`.

javac does not give a class back. The Java processor keeps the name in a field. In the next round it looks the name up with `getTypeElement`.

A chain costs one round for each link. The worked example has a truck that needs `VanReceipt`, and it waits for two rounds.

Next action: run the box below, and compare its first two runs."""
L2 = ("The class Van in two rounds. In round 1 its property lastLoad points to LampReceipt, which does not exist, and Van waits. In round 2 the file LampReceipt exists, the arrow reaches it, and the processor writes VanReceipt.")
def van(later):
    def draw(s, x, y):
        s.card(x + 10, y + 4, 124, 48, "Van", "sky", sub="lastLoad")
        s.line(x + 138, y + 28, x + (180 if later else 166), y + 28, "ln", True)
        if later:
            s.card(x + 186, y + 4, 126, 48, "LampReceipt", "acc", sub="from round 1")
        else:
            s.rect(x + 186, y + 4, 126, 48, "ghost"); s.text(x + 249, y + 33, "no type yet", "cap")
        s.line(x + 72, y + 56, x + 72, y + 80, "ln", True)
        s.card(x + 10, y + 86, 124, 34, "VanReceipt" if later else "Van waits", "mint" if later else "stone")
    return draw
P2 = (("round 1", van(False)), ("round 2", van(True)))
FIG2 = figure("`Van` waits one round, until its type exists",
              "The same class in two rounds: what its property finds, and what the processor does.",
              compare(L2, 126, *P2), compare(L2, 126, *P2, wide=False),
              "From the log of `kspL06Kotlin` on the test Mac: `set aside [Van]` in round 1, and `wrote [VanReceipt]` in round 2.")

# ------------------------------------------------------------------ part 4
S3 = """A class that one processor returns comes back to each processor. So remember which files you wrote, and do not write one a second time.

Give `Van` the two annotations, `@Moving` and `@Inventory`. In round 1 the receipt processor returns `Van`. The card processor needs only names, so it writes `VanInventoryCard.kt` immediately, and it returns nothing.

Now remove the check from the card processor, and build:

```text
w: [ksp] [receipts] round 1: wrote [LampReceipt], set aside [Van]
w: [ksp] [cards] round 1: wrote cards for [Box, Van]
w: [ksp] [receipts] round 2: wrote [VanReceipt], set aside []
e: [ksp] kotlin.io.FileAlreadyExistsException: .../VanInventoryCard.kt
```

KSP has one list of waiting classes, and not one for each processor. In round 2 it offers `Van` for each annotation that `Van` has. The card processor finds `Van` again, writes the same file again, and KSP stops.

The check is a set of names:

""" + pair("""private final Set<String> carded = new HashSet<>();

if (!carded.add(type.getQualifiedName().toString())) continue;""",
           cut(CARDS, "private val carded", "private val carded") + "\n\n" + cut(CARDS, "if (!carded.add", "if (!carded.add")) + """

`add` gives `false` for a name that is in the set. With the check, round 2 writes only the card for `LampReceipt`, and the build is good.

This error is hard to find. Your processor is correct alone, and its tests are green. It fails in a build with a second processor that defers a class. So put the check in each processor that writes one file for each class.

In javac, you get a class two times only if you look it up yourself.

Next action: do the box below, and look for `Van` in the lines of the card processor."""
L3 = ("KSP, the receipt processor and the card processor. Round 1: the receipt processor returns Van to KSP. The card processor writes a card for Van. Round 2: KSP gives Van to the receipt processor, and also to the card processor, which did not return it.")
R3 = [("reply", 1, 0, ("round 1: returns Van", "1: returns Van")), ("reply", 2, 0, ("round 1: writes the card for Van", "1: writes the card for Van")),
      ("call", 0, 1, ("round 2: Van again", "2: Van again")), ("call*", 0, 2, ("round 2: Van again", "2: Van again"))]
FIG3 = figure("One processor returns `Van`, and the two processors get it again",
              "`Van` has the two annotations. KSP keeps one list of the classes that wait. The numbers are the rounds.",
              sequence(L3, P0, R3), sequence(L3, P0, R3, wide=False),
              "From two runs of `kspL06Kotlin` on the test Mac, with the check and without it.")

# ------------------------------------------------------------------ part 5
S4 = """Check your waiting classes in `finish()`, and log an error for each one. KSP 2.3.14 does not do it for you.

A trailer can wait for a type that nobody writes. `Piano` has no `@Moving`, so there is never a `PianoReceipt`:

```kotlin solo
data class Piano(val keys: Int)

@Moving
data class Trailer(val plate: String, val load: PianoReceipt)
```

The documentation of KSP says that KSP logs an error for each processor with classes that still wait. We removed our own check, and ran the task:

```text
w: [ksp] [receipts] round 4: wrote [], set aside [Trailer]
w: [ksp] [cards] round 4: wrote cards for []
w: [ksp] [receipts] finish() after 4 rounds

BUILD SUCCESSFUL in 2s
```

No error. The Kotlin compiler then fails with `Unresolved reference 'PianoReceipt'`. It names the type, and it does not name the cause. If your class waits for a different reason, the compiler finds nothing either. A test of the lab returns a correct class in each round, and its build is green with no file.

So keep the last list in a field, and read it at the end:

""" + pair(cut(JR, "if (roundEnv.processingOver())", "getTypeElement(name));") + "\n    }\n}",
           "override fun finish() {\n    for (symbol in waiting) {\n        logger.error(\"... was never written: a type it needs does not exist\", symbol)\n    }\n}") + """

With the check of the lab, the same build stops at the correct line:

```text
e: [ksp] .../Trailer.kt:8: TrailerReceipt was never written: Trailer still needed PianoReceipt when processing ended after 4 rounds. Check the spelling, or the annotation that should generate PianoReceipt.
```

javac has one extra round at the end, and `processingOver()` is `true` in it. The Java processor does its check there.

Next action: make the trailer in the box below, and read the error."""
L4 = ("The end of processing in two versions. KSP alone: Trailer waits after round 4, and the KSP task is green. With a check in finish: Trailer waits after round 4, finish logs an error, and the KSP task fails at Trailer.kt line 8.")
def ending(check):
    def draw(s, x, y):
        s.card(x + 40, y, 240, 34, "Trailer waits", "sky")
        s.line(x + 160, y + 38, x + 160, y + 56, "ln", True)
        if check: s.card(x + 40, y + 62, 240, 34, "finish() reads the list", "acc")
        else:
            s.rect(x + 40, y + 62, 240, 34, "ghost"); s.text(x + 160, y + 84, "nobody reads the list", "cap")
        s.line(x + 160, y + 100, x + 160, y + 118, "ln", True)
        s.card(x + 40, y + 124, 240, 48, "error" if check else "the task is green", "peach" if check else "stone", sub="Trailer.kt:8" if check else "and a file is missing")
    return draw
P4 = (("KSP alone", ending(False)), ("with your check", ending(True)))
FIG4 = figure("KSP forgets a class that still waits, so `finish()` must report it",
              "The end of the same build: `Trailer` waits for `PianoReceipt`, which nobody writes.",
              compare(L4, 178, *P4), compare(L4, 178, *P4, wide=False),
              "From two runs of `kspL06Kotlin` on the test Mac, with KSP 2.3.14.")

# ------------------------------------------------------------------ part 6
S5 = """Use `finish()` for a report, and not to write code that needs a processor. No round comes after it.

`LastRoundDemo` runs one small processor in five ways. Each line of the table is a run on the test Mac:

| What the processor does in round 1 | Then KSP calls | Result |
|---|---|---|
| nothing | `finish()` | good |
| writes a text file | round 2, and then `finish()` | good |
| nothing, and it writes `Late.kt` in `finish()` | nothing | good, but `Late` has no card |
| `logger.error` | `onError()` | the build fails |
| throws an exception | nothing | KSP stops |

Look at the third line. `Late` has `@Inventory`. The compiler compiles it, but no processor reads it. So it has no card, and KSP says nothing about it. javac does the same, and it gives a warning: `File for type 'movemate.Late' created in the last round will not be subject to annotation processing.`

The fourth line has an important result for your check. After an error, KSP calls `onError()` in place of `finish()`. So the report about the waiting classes does not come when there is a different error. Correct the first error, build again, and then you get the report.

The last line is different from the documentation. It says that KSP calls `onError()` after an exception too. In our run with KSP 2.3.14, it called nothing. So do not put important work, such as closing a file, only in these two functions.

How many rounds are too many? Each one costs a new `Resolver` and a new check of the waiting classes. Your design sets the number, with the length of the longest chain. If you can write two things in one round, do so.

Next action: run the box below, and find the two runs with no `finish()`."""

# ------------------------------------------------------------------ the record
L = {
 "id": "ksp-06", "format": 2,
 "title": "Rounds, generated code and deferral",
 "minutes": 70,
 "goal": "By the end, you can say what a round is and when KSP starts another one. You can defer a class until its type exists. You can also report a class that still waits at the end.",
 "before": [{"id": "ksp-02", "idea": "A processor finds classes by their annotation, and writes new files next to them."},
            {"id": "ksp-04", "idea": "KotlinPoet writes the code, and `toTypeName()` needs a type that KSP can find."},
            {"id": "ksp-05", "idea": "`validate()` finds a type that is missing, and `logger.error` reports a problem on the correct line."}],
 "warmup": {
  "q": "Processor A writes `LampReceipt.kt`, and the class in it has `@Inventory`. Processor B comes after A in the same build, and it writes a card for each `@Inventory` class. When does B find `LampReceipt`?",
  "options": ["In the same round, because B comes after A", "In the next round", "Never, because B sees only your own files", "Only if you build a second time"],
  "answer": 1,
  "why": "KSP reads the new files when the round is over. Then it offers them to each processor in the next round. In the log of the real build, the receipt comes in round 1 and its card in round 2. The order of A and B did not change this."
 },
 "sections": [
  {"h": "What a round writes, the next round reads", "body": S0, "figure": FIG0,
   "refs": [{"title": "Multiple round processing (KSP documentation)", "url": MULTI, "kind": "docs"}],
   "try": {"title": "Find the round of each file", "minutes": 4,
    "steps": [f"From the `labs` folder, run `{KSP}`. Read the nine lines that start with `w: [ksp]`.",
              "Open the folder `ksp/app/build/generated/ksp/l06/kotlin/workbench/ksp/app/l06`. Write the round next to the name of each file.",
              "Run the program of the box, in Kotlin or in Java."],
    "code": {"lang": "kotlin", "title": "MovingDay.kt", "src": read(f"{AK}/MovingDay.kt"), "run": "./gradlew -q :ksp:app:demo -Pmain=workbench.ksp.app.l06.MovingDayKt --offline", "file": f"{AK}/MovingDay.kt",
             "alt": {"lang": "java", "title": "MovingDayJava.java", "src": read(f"{AJ}/MovingDayJava.java"), "run": "./gradlew -q :ksp:app:demo -Pmain=workbench.ksp.app.l06.MovingDayJava --offline", "file": f"{AJ}/MovingDayJava.java"}},
    "expect": "Five files. `LampReceipt` and the card for `Box` are from round 1. `VanReceipt` and the card for `LampReceipt` are from round 2. The card for `VanReceipt` is from round 3. The program prints three cards, and the second is `LampReceipt: name=desk lamp, bulbs=1, shade=null, signedBy=Ana`. Without `--rerun`, Gradle can skip the task, and then there is no log."}},
  {"h": "An empty round is the last one", "body": S1, "figure": FIG1,
   "refs": [{"title": "Multiple round processing (KSP documentation)", "url": MULTI, "kind": "docs"}],
   "try": {"title": "Add one round", "minutes": 4,
    "steps": ["Open `labs/ksp/src/demo/kotlin/workbench/ksp/l06/demo/RoundsDemo.kt`. Below `Van` in the text `move`, add `@Moving data class Truck(val plate: String, val towing: VanReceipt)`.",
              "Write the number of rounds that you expect for run 2.",
              f"Run `{run('RoundsDemoKt')}`, and read run 2. Then remove the truck."],
    "expect": "Five rounds in place of four. `Truck` waits in round 1 and in round 2. Its receipt comes in round 3, and the card for the receipt in round 4. Round 5 writes nothing. `RoundsDemo` takes about 10 seconds, because it starts the Kotlin compiler."}},
  {"h": "Deferral: return a class that cannot be read yet", "body": S2, "figure": FIG2,
   "refs": [{"title": "Multiple round processing (KSP documentation)", "url": MULTI, "kind": "docs"}],
   "try": {"title": "Crash, and then wait", "minutes": 4,
    "steps": [f"Run `{run('RoundsDemoKt')}`, and compare run 1 with run 2.",
              "In the file, find the one difference between the classes `Eager` and `Quiet` that stops the crash.",
              f"Run the Java twin: `{run('RoundsDemoJava')}`."],
    "code": demo("RoundsDemo"),
    "expect": "Run 1 gives `INTERNAL_ERROR` and the message about `LampReceipt`. Run 2 gives `OK`, with `set aside [Van]` in round 1. The difference is `partition` with `validate`. javac also writes `VanReceipt` in round 2. Its round 4 has `processingOver=true`."}},
  {"h": "The waiting classes come back to each processor", "body": S3, "figure": FIG3,
   "refs": [{"title": "Filer (Java SE 25 API)", "url": FILER, "kind": "docs"}],
   "try": {"title": "Give `Van` a second annotation", "minutes": 5,
    "steps": ["In `labs/ksp/app/src/l06/kotlin/workbench/ksp/app/l06/MoveMate.kt`, add `@Inventory` below `@Moving` on `Van`.",
              f"Run `{KSP}`. In which round does `Van` get its card?",
              "In `labs/ksp/src/solution/kotlin/workbench/ksp/l06/InventoryProcessor.kt`, put `//` before the line with `carded.add`. Run the command again.",
              "Change the two files back."],
    "expect": "With the check, `Van` gets its card in round 1: `wrote cards for [Box, Van]`. Round 2 has only `[LampReceipt]`. Without the check, the task fails in round 2 with `kotlin.io.FileAlreadyExistsException` and the name `VanInventoryCard.kt`."}},
  {"h": "Report what still waits, in `finish()`", "body": S4, "figure": FIG4,
   "refs": [{"title": "Multiple round processing (KSP documentation)", "url": MULTI, "kind": "docs"}, {"title": "RoundEnvironment (Java SE 25 API)", "url": RENV, "kind": "docs"}],
   "try": {"title": "A trailer that waits for nothing", "minutes": 5,
    "steps": ["Make the file `Trailer.kt` of the box in `labs/ksp/app/src/l06/kotlin/workbench/ksp/app/l06`.",
              f"Run `{KSP}`, and read the line that starts with `e:`.",
              "Add `@Moving` above `Piano`. Write what changes, and run the command again.",
              "Delete `Trailer.kt`."],
    "code": {"lang": "kotlin", "solo": True, "title": "Trailer.kt", "src": "package workbench.ksp.app.l06\n\nimport workbench.ksp.annotations.Moving\n\ndata class Piano(val keys: Int)\n\n@Moving\ndata class Trailer(val plate: String, val load: PianoReceipt)", "run": ""},
    "expect": "First the task fails at `Trailer.kt:8` with the message of this part. With `@Moving` on `Piano`, round 1 writes `PianoReceipt`, and round 2 writes `TrailerReceipt`. The build is good, and it still has four rounds."}},
  {"h": "After the last round, nobody reads your file", "body": S5,
   "no_figure": "The part compares five runs with the same two properties. That is a table, and the table is in the text.",
   "refs": [{"title": "Multiple round processing (KSP documentation)", "url": MULTI, "kind": "docs"}],
   "try": {"title": "Five ends of one build", "minutes": 4,
    "steps": [f"Run `{run('LastRoundDemoKt')}`.",
              "Find the runs with no line `finish()`. For each of them, say what KSP called in its place.",
              f"Run the Java twin, `{run('LastRoundDemoJava')}`, and read its warning."],
    "code": demo("LastRoundDemo"),
    "expect": "`LOG_ERROR` has the line `onError()`. `THROW` has no line after `process() round 1`, and its result is `INTERNAL_ERROR`. `FILE_IN_FINISH` prints `Late is compiled: true, Late has a card: false`. The Java twin prints the warning about the last round."}}
 ],
 "analogy": "A family moves to a new house, and two helpers walk through the old one with clipboards. The first helper writes a receipt for each piece of furniture. The second helper writes a card for each thing that needs one. The new papers go on a pile at the door, and nobody reads the pile before the walk is over.\n\nA walk is a round. The pile at the door is the files of that round. If the pile is not empty, the helpers walk again. A box that mentions a missing receipt goes to the side: that is deferral. Before the van leaves, a careful helper looks at the side of the room. That is the check in `finish()`.\n\nThe picture breaks in one place. A real helper has a side of the room of their own. In KSP there is one for all, so each helper gets each of these boxes again.",
 "in_your_world": "Deferral is necessary when processors build on each other. One library writes a class, and your processor reads a class that uses it. In the first round, your processor sees an error type. Nothing is wrong, and the type comes one round later.\n\nThe bug of part 4 is also typical for real projects. You test your processor alone, and it is good. Then a team adds a second processor, and your processor fails with `FileAlreadyExistsException`. Look for a class that a different processor returned.\n\nWhen a generated file is missing with no error, look first at the list that `process()` returns. Find out if somebody reads that list at the end.",
 "mistake": "The usual mistake is to return the classes that wait, and to trust KSP for the rest. The documentation promises an error, and KSP 2.3.14 gives none. The build of your processor is green, and a file is missing.\n\nYou see it later, as `Unresolved reference` in code that uses the missing file. Or you see nothing, if nobody uses it. Keep the last list in a field. In `finish()`, call `logger.error` for each class, with the class as the second argument.",
 "compare": {
  "title": "Wait and report, with javac and with KSP",
  "java": {"title": "RoundsDemoJava.java (javac)", "src": cut(JR, "@Override", "return false;") + "\n}"},
  "kotlin": {"title": "ReceiptProcessor.kt (KSP)", "src": cut(RECEIPT, "fun processReceipts", "return later") + "\n}\n\n" + cut(RECEIPT, "fun reportLeftovers", "logger.error(").replace("logger.error(", "logger.error(/* the message */, cls)\n    }\n}")},
  "note": "The two processors do the same work in rounds. Three things are different.\n\n- KSP gives a class back to you. In javac you keep the name, and look it up again.\n- javac has one more round at the end, with `processingOver()`. KSP calls `finish()` in its place.\n- javac calls `process()` after an error too. KSP calls `onError()`, and not `finish()`.\n\nThe Java version has `@SupportedAnnotationTypes(\"*\")`. Without it, javac can leave the processor out of the first round when no class has the annotation."
 },
 "worked": {
  "title": "In which round does the truck get its receipt?",
  "steps": [
   {"say": "The text of the demo has three classes with `@Moving`. `Truck` needs `VanReceipt`, and `Van` needs `LampReceipt`. Write the round of each receipt before you read on.",
    "code": "@Moving data class Lamp(val name: String, val bulbs: Int, val shade: String?)\n@Moving data class Van(val plate: String, val lastLoad: LampReceipt)\n@Moving data class Truck(val plate: String, val towing: VanReceipt)", "lang": "kotlin",
    "alt_lang": "java", "alt_code": "@Moving record Lamp(String name, int bulbs, String shade) {}\n@Moving record Van(String plate, LampReceipt lastLoad) {}\n@Moving record Truck(String plate, VanReceipt towing) {}"},
   {"say": "Round 1: only `Lamp` is valid. Round 2: `LampReceipt` exists, so `Van` is valid, and `Truck` waits again. Round 3: `VanReceipt` exists, so `Truck` is valid. The answer is 1, 2 and 3: one round for each link of the chain.", "code": "", "lang": ""},
   {"say": "Each card comes one round after its receipt. So the last card comes in round 4, and round 5 is the empty one. The log of the demo agrees.",
    "code": "[receipts] round 1: wrote [LampReceipt], set aside [Van, Truck]\n[receipts] round 2: wrote [VanReceipt], set aside [Truck]\n[receipts] round 3: wrote [TruckReceipt], set aside []\n[cards] round 4: wrote cards for [TruckReceipt]\n[cards] round 5: wrote cards for []", "lang": "text"},
   {"say": "Now the usual error: `Van` has no `@Moving`. `Van` needs no receipt, so nobody writes `VanReceipt`, and `Truck` waits to the end. The check in `finish()` then names `Truck` and the missing `VanReceipt`.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Receipts over more than one round",
  "minutes": 15,
  "files": ["labs/ksp/src/main/kotlin/workbench/ksp/l06/ReceiptProcessor.kt", "labs/ksp/src/test/kotlin/workbench/ksp/l06/RoundsTest.kt"],
  "run": "./gradlew :ksp:test --tests 'workbench.ksp.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. Four of the 5 fail with `l06 not done yet`. The fifth one shows what KSP does alone, so it passes.",
   "Read `ReceiptProcessor.kt`. The fields `round` and `waiting`, the check and the code for KotlinPoet are ready for you.",
   "Write `processReceipts`: count, find, split with `validate`, write and log. Store the classes that wait in `waiting`, and return them. Then 3 tests pass.",
   "Write `reportLeftovers`: one line in the log, and then one error for each class in `waiting`. The exact texts are in the comment above it.",
   "Run the tests until all 5 pass. Then run `./gradlew :ksp:app:kspL06Kotlin -Pmine=l06 --rerun`, and compare your nine lines with part 1 and part 2."
  ],
  "hints": [
   "Kotlin prints a list as `[LampReceipt]`, so `$written` and `${later.map(::nameOf)}` give the format of the log.",
   "If round 2 stops with `Error type '<ERROR TYPE: LampReceipt>'`, you write a receipt for a class that is not valid.",
   "`-Pmine=l06` uses your processor in the real build. Without it, the build uses the solution."
  ],
  "done_when": "All 5 tests in `RoundsTest` pass, and the real build prints the same nine lines."
 },
 "drill": {
  "title": "Wait and report, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `process()` and `finish()` of a processor that defers each class that is not valid, and reports each class that still waits at the end. Then write the javac version of the two parts.",
  "answer": {"lang": "kotlin",
   "src": "private var waiting: List<KSAnnotated> = emptyList()\n\noverride fun process(resolver: Resolver): List<KSAnnotated> {\n    val (ready, later) = resolver.getSymbolsWithAnnotation(\"workbench.ksp.annotations.Moving\").toList()\n        .partition { it.validate(apiFeatures = apiFeatures) }\n    ready.forEach(::write)\n    waiting = later\n    return later                       // KSP gives these back in the next round\n}\n\noverride fun finish() {\n    for (symbol in waiting) logger.error(\"no receipt: a type is missing\", symbol)\n}",
   "alt": {"lang": "java", "src": "private final Set<String> waiting = new LinkedHashSet<>();\n\n@Override\npublic boolean process(Set<? extends TypeElement> annotations, RoundEnvironment roundEnv) {\n    Elements elements = processingEnv.getElementUtils();\n    List<TypeElement> all = new ArrayList<>();\n    for (Element e : roundEnv.getElementsAnnotatedWith(Moving.class)) all.add((TypeElement) e);\n    for (String name : waiting) all.add(elements.getTypeElement(name));      // look the names up again\n    waiting.clear();\n    for (TypeElement type : all) {\n        if (hasErrorType(type)) waiting.add(type.getQualifiedName().toString());\n        else write(type);\n    }\n    if (roundEnv.processingOver())                                           // the last round\n        for (String name : waiting)\n            processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR, \"no receipt\", elements.getTypeElement(name));\n    return false;\n}"}}
 },
 "recap": [
  "A round is one pass over all processors. A file from one round is visible in the next one.",
  "KSP starts a new round only if the last one wrote a file. So the last round is empty.",
  "If a type is missing, return the class from `process()`. KSP gives it back in the next round.",
  "A class that waits comes back to each processor, so write each file only one time.",
  "KSP 2.3.14 says nothing about a class that still waits at the end. Report it in `finish()`.",
  "No round reads a file from `finish()`. After an error, KSP calls `onError()` in place of `finish()`."
 ],
 "quiz": [
  {"q": "The last generated file of a build comes in round 4. How many rounds does the build have?",
   "options": ["4, because round 4 wrote the last file", "5, because KSP needs an empty round to stop", "One for each annotated class", "One for each processor"], "answer": 1,
   "why": "Round 4 wrote a file, so KSP starts round 5. Round 5 writes nothing, and KSP calls `finish()`. In the lab, three annotated classes need four rounds."},
  {"q": "The receipt processor returns `Van`. `Van` has `@Moving` and `@Inventory`. What does the card processor get in round 2?",
   "options": ["Only `LampReceipt`, the class of the new file", "`LampReceipt` and `Van`", "Nothing, because it returned no class", "Only `Van`, because waiting classes come first"], "answer": 1,
   "why": "KSP has one list of waiting classes for all processors. `Van` comes back for each annotation that it has. A card processor with no check then writes the same file again, and KSP stops with `FileAlreadyExistsException`."},
  {"q": "A processor returns the same correct class in each round, and it writes nothing. What does KSP 2.3.14 do?",
   "options": ["It logs an error, as the documentation says", "It starts new rounds until the memory is full", "It throws an exception in round 2", "It stops, and the build is green"], "answer": 3,
   "why": "A round with no new file is the last one, also if classes wait. The test of the lab has this processor: the result is `OK`, with no error line. So your own code must report the classes."},
  {"q": "Your processor writes a class with `@Inventory` in `finish()`. What occurs?",
   "options": ["KSP starts one more round for it", "KSP stops with an error", "It is compiled, and it gets no card", "It is written, but the compiler ignores it"], "answer": 2,
   "why": "`finish()` comes after the last round, so no processor reads the file. In `LastRoundDemo`, the class `Late` is compiled and has no card. Write such a file in a round."},
  {"q": "In round 1, a processor calls `toTypeName()` for the type of `lastLoad`, which is `LampReceipt`. It did not call `validate()`. What occurs?",
   "options": ["KSP defers the class for you", "KotlinPoet writes the name `LampReceipt`", "`toTypeName()` throws an exception, and KSP stops", "The property is left out of the receipt"], "answer": 2,
   "why": "`LampReceipt` is an error type in round 1. `toTypeName()` does not accept it: `Error type '<ERROR TYPE: LampReceipt>' is not resolvable in the current round of processing.` KSP does not defer a class by itself.",
   "from": "ksp-05"}
 ],
 "flashcards": [
  {"front": "When does KSP start a new round?", "back": "When the last round wrote at least one file. A text file counts too."},
  {"front": "What does `getSymbolsWithAnnotation` give in round 2?", "back": "The classes of the files from round 1, and the classes that a processor returned in round 1."},
  {"front": "How do you defer a class?", "back": "Return it from `process()`. KSP gives it back in the next round."},
  {"front": "What does KSP 2.3.14 say about a class that still waits at the end?", "back": "Nothing. Report it in `finish()` with `logger.error`."},
  {"front": "When does KSP call `onError()`?", "back": "At the end, in place of `finish()`, if somebody logged an error. After an exception it called neither in our run."},
  {"front": "Why can a class come to your processor two times?", "back": "A processor returned it, and this can be a different processor. The list of waiting classes is for all."},
  {"front": "What does javac have in place of `finish()`?", "back": "An extra last round in which `roundEnv.processingOver()` is `true`."}
 ],
 "terms": [
  {"term": "Round", "plain": "One pass in which KSP calls `process()` on each processor. The next round reads the files that it wrote."},
  {"term": "Resolver", "plain": "The object that gives you the classes and their types. Each round has a new one."},
  {"term": "Deferral", "plain": "To return a class from `process()`, so that KSP gives it back in the next round."},
  {"term": "Error type", "plain": "What KSP gives you for a type that it cannot find. Possibly the type comes in a later round."},
  {"term": "finish()", "plain": "The function that KSP calls one time after the last round, if nobody logged an error."},
  {"term": "processingOver()", "plain": "In javac, the function that says that this is the last round."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"My processor returns the classes that it cannot read yet. If one of them is never ready, KSP will tell me.\" Explain what occurs in KSP 2.3.14, and what you add to the processor.",
  "answer": "A class that you return comes back in the next round, with the classes of the new files. KSP starts a new round only if the last one wrote a file. When a round writes nothing, KSP stops, and it forgets the classes that still wait. The documentation promises an error, but in our test the build was green. So we keep the last list in a field, and in finish we call logger.error for each class in it. The message says which file is missing and which type the class needed. Such an error makes the build fail, at the correct line."
 },
 "deeper": {
  "minutes": 4,
  "body": "Round 1 has one more surprise on a second build. When you change one file, KSP gives your processor only a part of the classes in round 1. A processor that counts all classes then counts too few. The lesson on incremental builds shows this.\n\nA second subject is the order of the processors. We changed the two lines in the services file. The log then had the card processor first in each round, and each file came in the same round as before. The documentation makes no promise about the order, so a good processor gives the same result in each order.\n\nThe third subject is the size of a check. `validate()` looks at the full declaration of a class: its properties, its functions and its parent. So a class can wait for a type that your output does not need. You can give `validate` a function that leaves some parts out. Then the class is ready earlier, but an error type in a part that you left out is your problem. The lab does not do this."
 },
 "sources": [
  {"title": "Multiple round processing (KSP documentation)", "url": MULTI},
  {"title": "RoundEnvironment (Java SE 25 API)", "url": RENV},
  {"title": "Filer (Java SE 25 API)", "url": FILER}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/ksp06_stage.py)
from ksp06_stage import STAGE
L["stage"] = STAGE
save(L, 6)
