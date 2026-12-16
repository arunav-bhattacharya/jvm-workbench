"""Lesson ksp-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/ksp-08.py

Each output in this lesson comes from a run of a lab demo or of the real build in labs/ksp/app on the test Mac
(Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, Gradle 9.8.2). The runs, the sources and the
choice of each figure are in brief/retrofit/ksp-08.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow, sequence, tw

UNIT = "l08"
LAB = "labs/ksp/src"
DJ, DK = f"{LAB}/demo/java/workbench/ksp/{UNIT}/demo", f"{LAB}/demo/kotlin/workbench/ksp/{UNIT}/demo"
SOL = f"{LAB}/solution/kotlin/workbench/ksp/{UNIT}"
APP = f"labs/ksp/app/src/{UNIT}"
AK, AJ = f"{APP}/kotlin/workbench/ksp/app/{UNIT}", f"{APP}/java/workbench/ksp/app/{UNIT}"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew -q :ksp:demo -Pmain=workbench.ksp.{UNIT}.demo.{cls} --offline"
KSP = "./gradlew :ksp:app:kspL08Kotlin --offline"
TESTS = "./gradlew :ksp:solutionTest --tests 'workbench.ksp.l08.*' --offline"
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

JW = f"{DJ}/WeakTestsDemoJava.java"
BT = f"{LAB}/test/kotlin/workbench/ksp/{UNIT}/BuilderProcessorTest.kt"
GOLD = f"{LAB}/test/resources/workbench/ksp/{UNIT}/golden"
KCT = "https://github.com/ZacSweers/kotlin-compile-testing"
GCT = "https://github.com/google/compile-testing"
KIT = "https://docs.gradle.org/current/userguide/test_kit.html"
KSP2 = "https://github.com/google/ksp/blob/main/docs/ksp2.md"
DIAG = "https://docs.oracle.com/en/java/javase/25/docs/api/java.compiler/javax/tools/Diagnostic.html"

# ------------------------------------------------------------------ part 1
S0 = """Test a processor on a few lines of source code, in memory. You do not need a Gradle project for each test.

A test needs four things:

- some source code
- KSP, with your processor
- the Kotlin compiler, for your code and the generated code
- the results

A library with the name kctfork does this in the JVM of the test. You give it the source code as text. It gives you an exit code, the messages, the generated files, and a class loader. A **class loader** is the object that finds the compiled classes and puts them into the program. With it, a test can call `LampBuilder`, although this class did not exist when you compiled the test.

Each test repeats the same lines for this. So the lab has a small test bench, `ProcessorBench`, which does the common work. A test then says only what is special:

""" + pair(cut(JW, "var task = ToolProvider", "return new Run"),
           'val bench = ProcessorBench(KctforkCompiler)\nval run = bench.run(lamp, processors = listOf(BuilderProcessorProvider()))\nrun.exitCode      // OK\nrun.generated     // each file, with its text') + """

The Java code is from the javac twin of this lesson. It uses only the JDK. For real projects, Google has a library for the same work, with the name compile-testing.

In the two versions, you give the processor directly to the test. The services file, which tells KSP the name of your provider, has no part in this. Part 5 shows the effect.

Such a test costs some seconds at the start. The first two compiles of our demo took about 3 seconds each, because the JVM loaded KSP and then the Kotlin compiler. The third compile took 0.2 to 0.3 seconds. We measured three times, with other work on the test Mac.

Next action: run the box below, and open the files that a test leaves."""
L0 = ("Four stages. The source text goes to KSP with your processor. Then the Kotlin compiler compiles your code and the generated code. The class loader loads the classes, and the test calls them.")
F0 = [("text", "Lamp.kt", "sky"), ("KSP", "your processor", "mint"), ("compiler", "all the code", "stone"), ("class loader", "test can call it", "acc")]
FIG0 = figure("One JVM does all the steps, from source text to a call",
              "What happens in one compile of the test bench.",
              flow(L0, F0), flow(L0, F0, wide=False),
              "From `KctforkCompiler.kt`, with kctfork 0.14.0.")

# ------------------------------------------------------------------ part 2
S1 = """Call the generated code in your test. A test that only compiles it can pass with a broken processor.

A test of a processor has four checks: the exit code, the generated text, the messages, and a call of the generated code. Which of them find a real bug? To see this, we put a bug into the builder processor. It loses the question mark of each type. So `shade(shade: String?)` becomes `shade(shade: String)`, and a lamp with no shade is not possible.

The demo reads the generated text in two ways, a quick one and an exact one:

```text
check 1, the exit code is OK:            passes   (OK)
check 2, the text contains LampBuilder:  passes
check 3, the golden file:                FAILS at line 18
    expected: public fun shade(shade: String?): LampBuilder = apply { this.shade = shade }
    actual:   public fun shade(shade: String): LampBuilder = apply { this.shade = shade }
check 4, call shade(null):               FAILS with NullPointerException
```

Checks 1 and 2 pass, and they tell the truth. The broken builder is correct Kotlin, and it has the class `LampBuilder`. They prove only that the processor did not crash.

Check 3 compares the text with a correct copy. Check 4 uses the builder as a user does. These two find the bug.

This is check 4, in the test of the lab:

""" + pair('Class<?> type = loader.loadClass("movemate.LampBuilder");\nObject builder = type.getConstructor().newInstance();\ntype.getMethod("shade", String.class).invoke(builder, (Object) null);',
           cut(BT, 'val builder = run.newInstance("movemate.LampBuilder")', 'assertThat(run.call(builder, "build")')) + """

Use the difficult values in this call: `null`, an empty list, a missing value. A lamp with a shade passes with the bug too.

We did not check the messages in this demo, because this bug gives no message. Part 4 is about them.

Next action: run the box below, and say first which checks will fail."""
L1 = ("The same call, shade(null), on two builders. The correct builder has shade: String?, and the test gets a lamp. The broken builder has shade: String, and the call throws a NullPointerException. The two builders compile.")
def lamp(good):
    def draw(s, x, y):
        s.card(x + 50, y, 220, 48, "String?" if good else "String", "sky" if good else "acc", sub="the type of shade")
        s.line(x + 160, y + 52, x + 160, y + 70, "ln", True)
        s.card(x + 50, y + 76, 220, 34, "it compiles", "stone")
        s.line(x + 160, y + 114, x + 160, y + 132, "ln", True)
        s.card(x + 50, y + 138, 220, 48, "a lamp" if good else "an exception", "mint" if good else "peach", sub="after shade(null)")
    return draw
P1 = (("correct builder", lamp(True)), ("broken builder", lamp(False)))
FIG1 = figure("The broken builder compiles, and it fails at the call",
              "The same call, `shade(null)`, on the two builders.",
              compare(L1, 192, *P1), compare(L1, 192, *P1, wide=False),
              "From `WeakTestsDemo` on the test Mac.")

# ------------------------------------------------------------------ part 3
S2 = """Keep a correct copy of the generated text in your project, and compare with it in each test. Such a copy is a golden file.

The test of the lab has two: `LampBuilder.kt.golden` and `BookshelfBuilder.kt.golden`. The function `checkGolden` has three results:

- The file does not exist. It writes the file, and the test fails one time. You read the new file before you accept it.
- The text is the same. The test passes.
- The text is different. The test fails with the number of the first line that is different.

""" + pair(cut(JW, "List<String> want", "check 3, the golden text"),
           cut(BT, "when (val result = checkGolden", "is GoldenResult.Differs ->").replace("fail<Unit>(\"Wrote the golden file ${result.file}. Read it, keep it if it's right, and run the test again.\")", "fail<Unit>(\"Wrote the golden file ...\")") + " ...   // the line, the old text, the new text\n}") + """

When you change a processor, the old copy is wrong. You do not write it by hand. Set the variable `UPDATE_GOLDEN`, and the test writes the new text:

```bash
UPDATE_GOLDEN=true ./gradlew :ksp:test --tests 'workbench.ksp.l08.*'
```

This run also fails, with the message `Wrote the golden file`. So nobody can let the variable stay on by mistake. Then read the difference in Git. If it is what you wanted, keep it.

A golden file does not know what is important. We added one space to `LampBuilder.kt.golden`. The test failed at line 16, and the builder was still correct. A new version of KotlinPoet can write the same code in a different form. Its version 2.4.0 writes `[]` in annotations, and older versions wrote `arrayOf` ([source](https://github.com/square/kotlinpoet/blob/main/docs/changelog.md)). Then many golden files fail together.

So use the two checks as a pair. The golden file tells you that something changed. The call tells you if it is important.

Next action: run the box below, and make a golden file fail."""
L2 = ("Generated text goes to checkGolden. There are three results. No file: write it, and fail one time. Same text: pass. Different text: fail, with the line.")
G2 = [("no file", "writes it, fails once", "stone"), ("same text", "passes", "mint"), ("different text", "fails, with the line", "acc")]
def golden(wide):
    if wide:
        s = Svg(700, 172, L2)
        s.card(10, 62, 170, 48, "generated text", "lilac")
        s.line(184, 86, 222, 86, "ln", True)
        s.card(228, 62, 150, 48, "checkGolden", "sky")
        for i, (t, sub, hue) in enumerate(G2):
            s.line(378, 86, 474, 30 + i * 56, "ln", True); s.card(480, 6 + i * 56, 210, 48, t, hue, sub=sub)
        return s.svg()
    s = Svg(340, 272, L2)
    s.card(10, 6, 150, 40, "generated text", "lilac"); s.line(164, 26, 194, 26, "ln", True); s.card(200, 6, 130, 40, "checkGolden", "sky")
    for i, (t, sub, hue) in enumerate(G2):
        y = 92 + i * 60
        s.line(35, y + 24, 62, y + 24, "ln", True); s.card(68, y, 262, 48, t, hue, sub=sub)
    s.line(265, 50, 265, 70, "ln"); s.line(35, 70, 265, 70, "ln"); s.line(35, 70, 35, 236, "ln")
    return s.svg()
FIG2 = figure("A golden file passes only when each character is the same",
              "The three results of `checkGolden`.",
              golden(True), golden(False),
              "From `ProcessorBench.kt` and its tests in the lab.")

# ------------------------------------------------------------------ part 4
S3 = """For a class that your processor refuses, check three things: the build failed, the text is correct, and the file and the line are correct.

The line is the part that people forget, and the user needs it most. The demo compiles `@Builder interface Shape`, with the interface on line 6:

```text
exit code: COMPILATION_ERROR
  raw:   e: Error occurred in KSP, check log for detail
  raw:   e: [ksp] /.../sources/Shape.kt:6: @Builder goes on a class, but Shape is an interface
```

There are three forms of message. A message from KSP has `[ksp]`, the file and the line. A message from the Kotlin compiler has the column too, `Use.kt:3:59`. A third form has no place at all, as in the first line here.

The folder is a temporary one, with a new name in each run. So do not compare the full text. The bench cuts each message into its fields, and it keeps only the name of the file:

""" + pair('for (var d : bad.messages) {\n    // ERROR Shape.java:6 @Builder goes on a record, but Shape is not one\n    System.out.println(d.getKind() + " Shape.java:" + d.getLineNumber() + " " + d.getMessage(null));\n}',
           'assertThat(run.exitCode).isEqualTo("COMPILATION_ERROR")\nassertThat(run.errors).contains(\n    Message(\'e\', "Shape.kt", 6, "@Builder goes on a class, but Shape is an interface"),\n)') + """

The number is the line of the declaration, and not of its annotation. KSP and javac do the same here: `@Builder` is on line 5, and the two report line 6. Count from the `package` line. The bench removes the spaces at the start of the text, so `package` is line 1.

Put more than one bad class in a test. The lab has a file with three, and the test wants three errors from one build.

The exit code has one more value. If your processor throws an exception, the code is `INTERNAL_ERROR`, and the message has no `[ksp]` and no file. So `COMPILATION_ERROR` in a test also proves that the processor did not crash.

Next action: run the box below, and compare the raw lines with the fields."""
L3 = ("One message and its fields: e is the severity, [ksp] is the source, Shape.kt is the file, 6 is the line, and then comes the text. The bench keeps the severity, the file, the line and the text.")
def message(wide):
    parts = [("e:", "severity", "stone"), ("[ksp]", "source", "stone"), ("Shape.kt", "file", "sky"), ("6", "line", "acc"), ("@Builder goes ...", "text", "mint")]
    if wide:
        s, x = Svg(700, 84, L3), 10
        for (t, name, hue), w in zip(parts, (90, 100, 130, 90, 226)):
            s.card(x, 8, w, 40, t, hue); s.text(x + w / 2, 70, name, "cap", "middle"); x += w + 11
        return s.svg()
    s = Svg(340, 226, L3)
    for i, (t, name, hue) in enumerate(parts):
        y = 6 + i * 44
        s.card(46, y, 180, 36, t, hue); s.text(242, y + 23, name, "cap", "start")
    return s.svg()
FIG3 = figure("A test checks the severity, the file, the line and the text",
              "One message of KSP, cut into its fields. The folder before the file name changes in each run.",
              message(True), message(False),
              "From `ErrorLinesDemo` on the test Mac, with KSP 2.3.14.")

# ------------------------------------------------------------------ part 5
S4 = """Test the logic of your processor in memory, and test its connection to the build with a real build. The first kind of test does not see the second kind of bug.

We made a typing error in the services file of this lesson: `BuilderProvider` for `BuilderProcessorProvider`. All 10 tests passed. The tests get the provider directly, so nobody reads the file. Then the real build failed:

```text
> com.google.devtools.ksp.processing.SymbolProcessorProvider: Provider workbench.ksp.l08.BuilderProvider not found
```

With an empty services file, the error was `e: [ksp] No providers found in processor classpath.`

Three more things exist only in a real build:

- **Incremental builds.** Each test starts from an empty folder. So a list with wrong `Dependencies` passes each test.
- Options. A test gives them directly, and Gradle does not see them.
- The tasks of a project with more than one platform.

Gradle has a library for such tests, TestKit. The test writes a small project to a folder and starts Gradle on it:

""" + pair("BuildResult result = GradleRunner.create()\n        .withProjectDir(projectDir)\n        .withArguments(\"compileKotlin\")\n        .build();\nassertEquals(TaskOutcome.SUCCESS, result.task(\":kspKotlin\").getOutcome());",
           "val result = GradleRunner.create()\n    .withProjectDir(projectDir)\n    .withArguments(\"compileKotlin\")\n    .build()\nassertThat(result.task(\":kspKotlin\")?.outcome).isEqualTo(TaskOutcome.SUCCESS)") + """

This code was not run on the test Mac. Source: [the Gradle documentation](""" + KIT + """). It also says that the build runs in a different process from the test, so it costs more time.

Write a small number of these tests: one for the services file, one for each option, and one for each aggregating output. For the last one, build, add a file, and build again. In this lab, the project `labs/ksp/app` has this job, and you start it by hand.

Next action: break the services file in the box below."""
L4 = ("Two ways to the processor. In the test, the test code gives the provider directly, and all 10 tests pass. In the real build, KSP reads the name in the services file, and a wrong name stops the build.")
def way(test):
    def draw(s, x, y):
        s.card(x + 50, y, 220, 34, "your test" if test else "Gradle and KSP", "sky")
        s.line(x + 160, y + 38, x + 160, y + 56, "ln", True)
        if test:
            s.rect(x + 50, y + 62, 220, 34, "ghost"); s.text(x + 160, y + 84, "no services file", "cap")
        else: s.card(x + 50, y + 62, 220, 34, "services file", "acc")
        s.line(x + 160, y + 100, x + 160, y + 118, "ln", True)
        s.card(x + 50, y + 124, 220, 48, "10 tests pass" if test else "the build fails", "mint" if test else "peach", sub="with the wrong name")
    return draw
P4 = (("in memory", way(True)), ("real build", way(False)))
FIG4 = figure("Only the real build reads the services file",
              "The same typing error in the services file, in the two kinds of test.",
              compare(L4, 178, *P4), compare(L4, 178, *P4, wide=False),
              "From `:ksp:solutionTest` and `:ksp:app:kspL08Kotlin` on the test Mac.")

# ------------------------------------------------------------------ part 6
S5 = """Read the generated file first when a test fails. It is the fastest way, and most errors are visible there.

Use this order:

1. Open the generated file. Each compile of the bench has a folder in `labs/ksp/build/kctfork/`, and the files are in `ksp/sources/kotlin`. They stay there until the next run of the tests.
2. Write a message from the processor with `logger.warn`. Remove it after the search.
3. Use a debugger.

Gradle shows `logger.warn` in a usual build. It shows `logger.info` only with the flag `--info`. So a search with `logger.info` gives nothing, and you can think that the code did not run.

The debugger is easy in a test. KSP, the compiler and your processor are in the JVM of the test. Set a breakpoint in `process`, and start the test in debug mode.

In a real build, the processor is in a different process. KSP is in the Gradle daemon, the process that Gradle keeps for the next build. Its documentation says to start Gradle with `-Dorg.gradle.debug=true`, and then to connect the debugger. We did not test this. Source: [the documentation of KSP2](""" + KSP2 + """).

One more tool is in the bench itself. If a generated file does not exist, `generated(path)` fails with the list of files that do exist, and with all messages. A good test bench tells you why, and not only that something is wrong. Without this, the test says `null`, and you start from zero.

If the cause is a bug, write a test for it before you repair it. Look at the test fail, and then change the processor. A test that never failed does not prove much. The worked example below shows this with a bug of the line number.

Next action: run the box below, and find the line with the names of the processors."""

L = {
 "id": "ksp-08", "format": 2,
 "title": "Testing a processor",
 "minutes": 75,
 "goal": "By the end, you can test a processor in memory with four checks, and you can say which of them find a real bug. You can keep golden files, and check an error by its file and line. You also know which bugs only a real build shows.",
 "before": [{"id": "ksp-05", "idea": "A processor refuses a bad class with `logger.error(text, symbol)`, and the user sees the file and the line."},
            {"id": "ksp-04", "idea": "The builder processor writes `LampBuilder` with KotlinPoet, with one function for each value."},
            {"id": "ksp-07", "idea": "With wrong `Dependencies`, a list is wrong only in an incremental build."}],
 "warmup": {
  "q": "A builder processor loses the `?` of `shade: String?`. Your test compiles a `Lamp`, checks that the exit code is OK, and checks that the text contains `class LampBuilder`. What does the test say?",
  "options": ["It fails, because the generated code does not compile", "It passes", "It fails, because KSP reports the type", "It passes only for a data class"],
  "answer": 1,
  "why": "A builder with `shade: String` is correct Kotlin, and it contains the class. So the two checks pass. The bug shows only when somebody calls `shade(null)`, or when you compare the text with a correct copy."
 },
 "sections": [
  {"h": "Compile in memory, with no Gradle project", "body": S0, "figure": FIG0,
   "refs": [{"title": "kctfork: Kotlin Compile Testing (GitHub)", "url": KCT, "kind": "docs"}, {"title": "compile-testing for javac (Google, GitHub)", "url": GCT, "kind": "docs"}],
   "try": {"title": "Open the files of a test", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box.",
              "Open `labs/ksp/build/kctfork/solutionTest`. Each compile has one folder, such as `l08-001`.",
              "Find the folder with `ksp/sources/kotlin/movemate/BookshelfBuilder.kt`, and read this file.",
              "In the same folder, open `sources/Bookshelf.kt`. Look at its first line."],
    "code": bash(TESTS),
    "expect": "All 10 tests pass. `BookshelfBuilder.kt` has `private var books: List<String>? = null`. The first line of `Bookshelf.kt` is `package movemate`. The bench removed the spaces at the start of each line."}},
  {"h": "Four checks, and only two find the bug", "body": S1, "figure": FIG1,
   "try": {"title": "Find the lost question mark", "minutes": 5,
    "steps": [f"Run `{run('WeakTestsDemoKt')}`.",
              f"Run the javac twin: `{run('WeakTestsDemoJava')}`. Its bug is the same: it does not see `@Nullable`.",
              "In `WeakTestsDemo.kt`, change `copy(nullable = false)` to `copy()`. Write what the four checks will say, and run it again.",
              "Change it back."],
    "code": demo("WeakTestsDemo"),
    "expect": "With the bug, checks 1 and 2 pass, and checks 3 and 4 fail. In Kotlin the difference is at line 18, and in Java at line 8. With `copy()`, check 3 says `Matches`, and all four are good."}},
  {"h": "A golden file finds each change", "body": S2, "figure": FIG2,
   "try": {"title": "One space too many", "minutes": 5,
    "steps": ["In `labs/ksp/src/test/resources/workbench/ksp/l08/golden/LampBuilder.kt.golden`, add one space before the `=` in `this.bulbs = bulbs`.",
              "Run the first command of the box, and read the failure.",
              "Run the second command. It writes the two golden files again, and two tests fail one time.",
              "Run the first command again."],
    "code": bash(TESTS, "UPDATE_GOLDEN=true " + TESTS),
    "expect": "The first run fails with `LampBuilder.kt.golden line 16:`, and then the two texts. The second run fails with `Wrote the golden file ...` in two tests. In the last run, all 10 tests pass, and the file is as it was."}},
  {"h": "Check an error by its file and line", "body": S3, "figure": FIG3,
   "refs": [{"title": "Diagnostic (Java SE 25 API)", "url": DIAG, "kind": "docs"}],
   "try": {"title": "Three builds that fail", "minutes": 5,
    "steps": ["Run the demo of the box. Find the three exit codes.",
              f"Run `{run('WeakTestsDemoJava')}`, and look at the last line. Compare the line number with the one of KSP.",
              "In `ErrorLinesDemo.kt`, add an empty line below `package movemate` in `Shape.kt`. Run the demo again, and then remove the line."],
    "code": {"lang": "kotlin", "title": "ErrorLinesDemo.kt", "src": read(f"{DK}/ErrorLinesDemo.kt"), "run": run("ErrorLinesDemoKt"), "file": f"{DK}/ErrorLinesDemo.kt",
             "alt": {"lang": "java", "title": "WeakTestsDemoJava.java (javac)", "src": read(JW), "run": run("WeakTestsDemoJava"), "file": JW}},
    "expect": "The exit codes are `COMPILATION_ERROR`, `COMPILATION_ERROR` and `INTERNAL_ERROR`. The third one has the message `the processor has a bug` and no file. KSP and javac report line 6. With one more line in the source, KSP reports line 7."}},
  {"h": "Some bugs show only in a real build", "body": S4, "figure": FIG4,
   "refs": [{"title": "Testing build logic with TestKit (Gradle)", "url": KIT, "kind": "docs"}],
   "try": {"title": "Break the services file", "minutes": 5,
    "steps": ["Open `labs/ksp/src/solution/resources/workbench/ksp/l08/SymbolProcessorProvider`. Change `BuilderProcessorProvider` to `BuilderProvider`.",
              "Run the first command of the box, and then the second one.",
              "Change the name back, and run the second command again."],
    "code": bash(TESTS, KSP),
    "expect": "All 10 tests pass with the wrong name. The real build fails with `Provider workbench.ksp.l08.BuilderProvider not found`. With the correct name, the build is green. The lab puts this file into the jar of the processor as `META-INF/services/com.google.devtools.ksp.processing.SymbolProcessorProvider`."}},
  {"h": "When a test fails, read the generated file first", "body": S5,
   "no_figure": "The part is a short list of three steps in order, and each step is one action. The list is in the text.",
   "refs": [{"title": "KSP2 introduction (KSP, GitHub)", "url": KSP2, "kind": "docs"}],
   "try": {"title": "See what KSP loads", "minutes": 4,
    "steps": ["Run the first command of the box, and find the line that starts with `i: [ksp]`.",
              "Run the second command, and look for the same line.",
              "Open `labs/ksp/app/build/generated/ksp/l08/kotlin/workbench/ksp/app/l08/LampBuilder.kt`. Compare it with the golden file."],
    "code": bash(KSP + " --rerun --info", KSP + " --rerun"),
    "expect": "With `--info`, there is the line `i: [ksp] loaded provider(s): [workbench.ksp.l08.InventoryProcessorProvider, workbench.ksp.l08.BuilderProcessorProvider]`. Without the flag, it is not there. The two builders are different in one line, the package."}}
 ],
 "analogy": "Before the move, a careful family packs one small room as a test. They take a lamp and a bookshelf, and the helper writes his cards. Then they look at the result.\n\nThe first two checks are quick: the helper finished, and there is a card with the word lamp. The golden file is a correct card from an earlier test, and they compare each letter. The last check is different: they use the card to unpack the lamp. Only then do they see that the card has no place for a lamp with no shade.\n\nThe picture breaks in one place. This test room is empty again after each test. The real house is not: on the second day, old cards are still there. So a mistake with old cards never shows in the test room.",
 "in_your_world": "Do you use a generated client, a mapper or a database class at work? One small test that calls it with `null` and with an empty list finds more than a test that reads its text.\n\nGolden files are useful for other outputs too: SQL, JSON, HTML, the text of an email. Some teams call them snapshots or approved files. The rule is the same: read the difference before you accept it, and do not let a build server write them.\n\nFor a Gradle plugin or a processor that other teams use, keep a small sample project in your repository. Build it in each run of your build server. It finds a wrong services file on the same day.",
 "mistake": "The usual mistake is a test with only the exit code and one `contains`. It is fast to write, it is green, and the report of the tests looks good. Then the first user with a special value finds the bug.\n\nLook for each test of your processor that does not call the generated code. Add one call with a difficult value. If you cannot find such a value, use `null` for each type with a question mark.",
 "compare": {
  "title": "One test of an error, with javac and with the bench",
  "java": {"title": "The same test with javac (only the JDK)", "src": 'Run bad = compile("Shape.java", """\n        package movemate;\n\n        import workbench.ksp.annotations.Builder;\n\n        @Builder\n        interface Shape {}\n        """, false);\n\n// check 1: the result\nassertFalse(bad.ok());\n// check 3: the text and the line\nvar error = bad.messages().getFirst();\nassertEquals(6, error.getLineNumber());\nassertEquals("@Builder goes on a record, but Shape is not one", error.getMessage(null));'},
  "kotlin": {"title": "ProcessorBenchTest.kt (the bench)", "src": 'val run = bench.run(\n    Source(\n        "Shape.kt",\n        """\n        package movemate\n\n        import workbench.ksp.annotations.Builder\n\n        @Builder\n        interface Shape\n        """,\n    ),\n    processors = listOf(BuilderProcessorProvider()),\n)\n\n// check 1: the result\nassertThat(run.exitCode).isEqualTo("COMPILATION_ERROR")\n// check 3: the text and the line\nassertThat(run.errors)\n    .contains(Message(\'e\', "Shape.kt", 6, "@Builder goes on a class, but Shape is an interface"))\nassertThat(run.generated).isEmpty()'},
  "note": "The two tests have the same form: source code as text, the processor given directly, and then the checks.\n\n- javac gives each message as an object with a line number. The Kotlin compiler gives text, so the bench must cut it.\n- Each of them reports the line of the declaration, and not the line of the annotation.\n- The bench also checks that no file was written. A refused class must not leave half of its code."
 },
 "worked": {
  "title": "From a bug report to a test",
  "steps": [
   {"say": "A user writes: \"My class has a private constructor. The build fails, but the message does not say where.\" Do not open the processor yet. Before you read on, say which of the four checks you need.", "code": "", "lang": ""},
   {"say": "You need the messages. Make the smallest source with the bug, and count the line of the class from `package`. Here it is line 6.",
    "code": "val safe = Source(\n    \"Safe.kt\",\n    \"\"\"\n    package movemate\n\n    import workbench.ksp.annotations.Builder\n\n    @Builder\n    class Safe private constructor(val code: String)\n    \"\"\",\n)\nval run = bench.run(safe, processors = listOf(BuilderProcessorProvider()))", "lang": "kotlin",
    "alt_lang": "java", "alt_code": "Run run = compile(\"Safe.java\", \"\"\"\n        package movemate;\n\n        import workbench.ksp.annotations.Builder;\n\n        @Builder\n        class Safe { private Safe(String code) {} }\n        \"\"\", false);"},
   {"say": "Write the check that the user wants: the text, the file and the line. Run it, and see it fail. Now you know that the test finds this bug.",
    "code": "assertThat(run.errors).contains(\n    Message('e', \"Safe.kt\", 6, \"SafeBuilder can't call Safe's private constructor. Make the constructor public or internal.\"),\n)", "lang": "kotlin",
    "alt_lang": "java", "alt_code": "assertEquals(6, run.messages().getFirst().getLineNumber());"},
   {"say": "Repair the processor. The error had no symbol, so it had no place. Give the class to the logger.",
    "code": "logger.error(text)           // before: no file and no line\nlogger.error(text, symbol)   // after: Safe.kt:6", "lang": "kotlin",
    "alt_lang": "java", "alt_code": "messager.printMessage(Diagnostic.Kind.ERROR, text);            // before\nmessager.printMessage(Diagnostic.Kind.ERROR, text, element);   // after"},
   {"say": "Run the test until it passes, and keep it. The lab has this test: one file with three bad classes, with errors on lines 6, 9 and 12.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "Write a test bench for processors",
  "minutes": 15,
  "files": ["labs/ksp/src/main/kotlin/workbench/ksp/l08/ProcessorBench.kt", "labs/ksp/src/test/kotlin/workbench/ksp/l08/ProcessorBenchTest.kt", "labs/ksp/src/test/kotlin/workbench/ksp/l08/BuilderProcessorTest.kt"],
  "run": "./gradlew :ksp:test --tests 'workbench.ksp.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. All 10 fail. The two processors in `GivenProcessors.kt` are ready, and you do not change them.",
   "Write `run` and `generated` in `ProcessorBench.kt`. No test passes yet, because each one also needs a function of the next steps.",
   "Write `parseMessage` with the three `Regex` values, in their order. Then 5 tests pass.",
   "Write `call`. It finds a function by its name and the number of its parameters. Then 6 tests pass.",
   "Write `checkGolden`. Run the tests until all 10 pass. Then run `./gradlew -q :ksp:demo -Pmain=workbench.ksp.l08.demo.WeakTestsDemoKt -Pmine=l08 --offline` with your bench."
  ],
  "hints": [
   "`Source.copy(text = text.trimIndent())` keeps the name of the file. `invariantSeparatorsPath` gives paths with `/` on each system.",
   "`regex.matchEntire(line)?.destructured` gives the groups. In the pattern for KSP, the place is optional, so an empty path means no file.",
   "In `call`, a text is the name of a class. If the method is static, the receiver is `null`. If not, it is the field `INSTANCE` of the object."
  ],
  "done_when": "All 10 tests pass, and the demo with `-Pmine=l08` finds the lost question mark with your `checkGolden` and your `call`."
 },
 "drill": {
  "title": "Four checks from memory",
  "minutes": 5,
  "prompt": "Close this page. The card processor writes `LampInventoryCard.kt` for `@Inventory data class Lamp(val name: String, val bulbs: Int, val shade: String?)`. Write one test with the four checks. For the call, use a lamp with no shade. Then write the call with Java reflection.",
  "answer": {"lang": "kotlin",
   "src": "val run = bench.run(lamp, processors = listOf(InventoryProcessorProvider()))\n\nassertThat(run.exitCode).isEqualTo(\"OK\")                                // 1. exit code\nassertMatchesGolden(run.generated(\"movemate/LampInventoryCard.kt\"),    // 2. text\n    goldenDir.resolve(\"LampInventoryCard.kt.golden\"))\nassertThat(run.messages).isEmpty()                                      // 3. messages\nval lampNoShade = run.newInstance(\"movemate.Lamp\", \"desk lamp\", 1, null)\nassertThat(run.call(\"movemate.LampInventoryCardKt\", \"inventoryCard\", lampNoShade))  // 4. call\n    .isEqualTo(\"Lamp: name=desk lamp, bulbs=1, shade=null\")",
   "alt": {"lang": "java", "src": "Class<?> lamp = loader.loadClass(\"movemate.Lamp\");\nObject lampNoShade = lamp.getConstructor(String.class, int.class, String.class)\n        .newInstance(\"desk lamp\", 1, null);\nObject card = loader.loadClass(\"movemate.LampInventoryCardKt\")\n        .getMethod(\"inventoryCard\", lamp).invoke(null, lampNoShade);\nassertEquals(\"Lamp: name=desk lamp, bulbs=1, shade=null\", card);"}}
 },
 "recap": [
  "kctfork runs KSP, your processor and the Kotlin compiler in the JVM of the test, on source code as text.",
  "The exit code and a `contains` pass with a broken builder. The golden file and a call with `null` find the bug.",
  "A golden file finds each change, also one space. The call tells you if the change is important.",
  "For an error, check the exit code, the text, the file and the line. The line is the line of the declaration.",
  "A test in memory does not see the services file, the options of Gradle and an incremental build.",
  "When a test fails, read the generated file first, then use `logger.warn`, and then a debugger."
 ],
 "quiz": [
  {"q": "A test checks that the exit code is OK and that the text contains `fun build()`. Which bug does it find?",
   "options": ["The setter of `shade` has the type `String` and not `String?`", "The processor throws an exception", "`build()` puts the name into the wrong property", "The name in the services file is wrong"], "answer": 1,
   "why": "An exception in the processor gives `INTERNAL_ERROR`. The two wrong builders compile, and they contain `fun build()`. The test gives the provider directly, so it does not read the services file."},
  {"q": "After an update of KotlinPoet, all golden files fail. The only difference is a new line at one place. The tests that call the code pass. What do you do?",
   "options": ["Delete the golden files", "Stay on the old version", "Read the differences, and write the files again with `UPDATE_GOLDEN=true`", "Change the processor until the old text comes back"], "answer": 2,
   "why": "A golden file fails for each change, and this is its job. The calls show that the change is not important. So you read it one time and accept it. Without golden files, you lose a check that found the lost question mark."},
  {"q": "In a test, `@Builder` is on line 5 and `interface Shape` on line 6. The processor calls `logger.error(text, symbol)`. Which line is in the message?",
   "options": ["6, the line of the declaration", "5, the line of the annotation", "1, the start of the file", "None, because the file is in memory"], "answer": 0,
   "why": "KSP gave `Shape.kt:6`, and javac gave line 6 too. Only the folder is temporary. So a test compares the name of the file and the line, and not the full path."},
  {"q": "A list is written with `Dependencies(aggregating = false, *files)`. Can a test in memory find this?",
   "options": ["Yes, with two classes in the source", "Yes, with a golden file", "Yes, with the flag for the log", "No, because each test starts from zero"], "answer": 3,
   "why": "From zero, KSP reads all files, so the list is complete. The mistake shows only in a second build after a new file. For this, use a real build: by hand, or with Gradle TestKit.",
   "from": "ksp-07"},
  {"q": "Your processor runs in the real build, and it does not write a file. You add `logger.info(\"here\")`, and you see nothing. What is the most probable cause?",
   "options": ["The processor is not in the build", "Gradle shows `info` only with `--info`", "The logger works only in tests", "KSP stopped before your processor"], "answer": 1,
   "why": "Gradle hides messages of the level `info` in a usual build. Use `logger.warn`, or the flag `--info`. With the flag, KSP also writes the names of the providers that it loaded, so you can check the first answer too."}
 ],
 "flashcards": [
  {"front": "What are the four checks for a processor?", "back": "The exit code, the generated text, the messages, and a call of the generated code."},
  {"front": "Which two checks pass with a builder that lost a `?`?", "back": "The exit code, and a `contains` with the name of the class."},
  {"front": "What is a golden file?", "back": "A correct copy of an output in your project. Each test compares the new output with it."},
  {"front": "How do you accept a change in a golden file?", "back": "Run the tests with `UPDATE_GOLDEN=true`, read the difference, and keep it if it is what you wanted."},
  {"front": "What do `COMPILATION_ERROR` and `INTERNAL_ERROR` tell you?", "back": "The first: the code does not compile, or a processor called `logger.error`. The second: a processor threw an exception."},
  {"front": "What does a test in memory not see?", "back": "The services file, the options in Gradle, and incremental builds."},
  {"front": "Which line does an error on a class have?", "back": "The line of the declaration, and not of the annotation. KSP and javac do the same."}
 ],
 "terms": [
  {"term": "kctfork", "plain": "A library that runs KSP and the Kotlin compiler in a test, on source code as text."},
  {"term": "Test bench", "plain": "Code that does the common work of many tests, such as a compile. Each test says only what is special."},
  {"term": "Exit code", "plain": "A word that tells you how a compile ended, such as OK or COMPILATION_ERROR."},
  {"term": "Golden file", "plain": "A correct copy of an output. The test compares the new output with it."},
  {"term": "Class loader", "plain": "The object of the JVM that finds compiled classes and puts them into the program."},
  {"term": "Services file", "plain": "A text file in a jar with the name of the provider. KSP reads it to find your processor."},
  {"term": "Gradle TestKit", "plain": "A library of Gradle that starts a real build from a test."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"Our processor has good tests. Each one compiles a class, checks for OK, and looks for the name of the generated class.\" Explain what these tests prove, what they do not see, and what you add.",
  "answer": "These tests prove that the processor did not crash and that it wrote a file with the correct name. They do not prove that the code is correct. A builder that loses the question mark of a type passes the two checks, and it fails for the first user with a null. I add a call of the generated code with difficult values, and a golden file that finds each change. I also add tests for classes that we refuse, with the text, the file and the line. And I add one real build, because a test in memory does not read the services file and never does an incremental build."
 },
 "deeper": {
  "minutes": 5,
  "body": "Why does the bench take the compiler as a parameter? `ProcessorBench(KctforkCompiler)` gets an object that can compile, and it does not make one. So three tests of the lab need no compiler at all. They give text to `parseMessage` and `checkGolden`, and they take milliseconds.\n\nYou can do the same inside a processor. Write one function that reads the KSP symbols and returns a simple data class: the name, the parameters, the types. Write a second function that makes a `FileSpec` from this data class. The second one needs no KSP, so you can test it with `toString()` and no compile. Then a small number of tests in memory is sufficient.\n\nThere is one trap with reflection. `Method.invoke` puts each exception of the called code into an `InvocationTargetException`. A test that waits for a `NullPointerException` then fails for the wrong reason. The bench takes the cause out, in the function `unwrapped`.\n\nOn JDK 25, the Kotlin compiler in kctfork prints some lines with `WARNING` and `sun.misc.Unsafe`. They are about the compiler and not about your processor."
 },
 "sources": [
  {"title": "kctfork: Kotlin Compile Testing (GitHub)", "url": KCT},
  {"title": "compile-testing for javac (Google, GitHub)", "url": GCT},
  {"title": "Testing build logic with TestKit (Gradle)", "url": KIT},
  {"title": "KSP2 introduction (KSP, GitHub)", "url": KSP2}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/ksp08_stage.py)
from ksp08_stage import STAGE
L["stage"] = STAGE
save(L, 6)
