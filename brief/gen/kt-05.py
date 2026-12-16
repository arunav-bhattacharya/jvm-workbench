"""Lesson kt-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/kt-05.py

Each output and each compiler message in this lesson comes from a run or a compile of a lab demo on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with --offline). The runs are listed in
brief/retrofit/kt-05.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, flow

UNIT = "l05"
SRC = "labs/kotlin/src"
J, K = f"{SRC}/demo/java/workbench/kotlin/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/kotlin/{UNIT}/demo"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21)"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :kotlin:demo -Pmain=workbench.kotlin.{UNIT}.demo.{cls}"
def demo(name):
    """A Kotlin demo and its Java twin, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{K}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{J}/{name}Java.java"), "run": run(name + "Java"), "file": f"{J}/{name}Java.java"}}
def cut(path, first, last, skip=0):
    """The lines of a demo from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last, skip=0): return cut(f"{J}/{name}.java", first, last, skip)
def kt(name, first, last, skip=0): return cut(f"{K}/{name}.kt", first, last, skip)
def pair(java, kotlin):
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1 (the video belongs here: index 0)
S0 = """Write a contract in your own check function. Without it, the compiler forgets your check at the next line.

Some printers of the shop report their paper size, and some do not. So `lookupPaper("laser-1")` gives a `String?`: a text, or `null`. You write a function that throws an exception for `null`, and you call it before you use the paper:

""" + pair("// Java types have no null check, so the next line always compiles\nrequirePaper(paper);\nSystem.out.println(paper.toUpperCase());",
           kt("ContractsDemo", "fun requirePaperPlain", "if (paper == null)") + "\n}\n\nrequirePaperPlain(paper)\nprintln(paper.uppercase())") + """

On """ + MACHINE + """, the last line does not compile: `Only safe (?.) or non-null asserted (!!.) calls are allowed on a nullable receiver of type 'String?'.`

But `require(paper != null)` of the standard library works. Why? If you write the `if` in the same function, the compiler sees it. After that, `paper` has the type `String` for the compiler. This is a smart cast: a narrower type after a check, with no cast in your code.

The compiler does this only for a check that it can see. It does not read the body of a function that you call. That is good for you. Otherwise, a change in one body can stop the build of a different module.

A contract is a promise on the outside of the function. `require` has one. You write it as the first statement:

""" + pair("// Java has no contracts. The nearest is a method that gives the value back:\n// String paper = Objects.requireNonNull(lookupPaper(\"laser-1\"));", kt("ContractsDemo", "@OptIn(ExperimentalContracts::class)", "if (paper == null)", 0) + "\n}") + """

`returns() implies (paper != null)` says: if this function returns, `paper` is not null. Now the next line compiles, and the demo prints `paper = A4`. There is also `returns(true) implies ...`, for a function that answers yes or no.

Contracts are experimental in Kotlin 2.4, so you must agree in writing. Without `@OptIn`, the build stops with `This declaration needs opt-in.`

Next action: run the box below, and call the function with no contract."""
L0 = ("The same check in two versions. Left, with no contract: the body throws on null, and nothing comes out of the function. For the compiler, paper is still a String with a question mark, and the next line is an error. Right, with a contract: the contract is on the outside of the function, and an arrow goes from it to the next line, where paper is a String.")
def d0(s, x, y, con):
    s.rect(x + 40, y, 240, 78, "card")
    s.text(x + 160, y + 21, "requirePaper", "lbl")
    s.card(x + 60, y + 32, 200, 36, "Body: throws on null", "stone")
    if con:
        s.card(x + 40, y + 84, 240, 36, "Contract: it is not null", "acc")
        s.line(x + 160, y + 124, x + 160, y + 147, "ln", True)
    else:
        s.text(x + 160, y + 120, "nothing comes out", "cap")
    s.card(x + 40, y + 152, 240, 46, "paper: String" if con else "paper: String?", "mint" if con else "peach", sub="the next line compiles" if con else "the next line is an error")
A0, B0 = ("No contract", lambda s, x, y: d0(s, x, y, False)), ("A contract", lambda s, x, y: d0(s, x, y, True))
FIG0 = figure("The compiler reads the contract, and not the body", "What the caller knows after the call of requirePaper.",
              compare(L0, 204, A0, B0, True), compare(L0, 204, A0, B0, False), "From `ContractsDemo` on the test Mac, with `requirePaperPlain` and with `requirePaper`.")

# ------------------------------------------------------------------ part 2
S1 = """Add `callsInPlace` to the contract of a function that runs a block. Then a caller can give a value to a `val` in the block.

The shop counts the sheets of a job in a step that prints its name. The result goes into a `val` outside the block:

""" + pair(jv("InPlaceDemoJava", "static int step", "return block") + "\n}\n\n" + jv("InPlaceDemoJava", "int sheets = step", "int sheets = step"),
           kt("InPlaceDemo", "@OptIn", "    block()") + "\n}\n\n" + kt("InPlaceDemo", "val sheets: Int", "step(").replace("                                // a val with no value yet", "")) + """

In Java, a lambda cannot change a local variable, so the method gives the result back. In Kotlin, the code above works, and it prints `sheets = 500`.

Delete the contract, and the compiler has two complaints: `'val' cannot be reassigned.` and `Variable 'sheets' must be initialized.` It does not know how many times `step` runs the block. Two times is one time too many for a `val`. Zero times gives it no value. The word `inline` does not help here.

`callsInPlace(block, ...)` says two things. The block runs during this call, and nobody keeps it for later. The second argument says how many times. I compiled each kind:

| Kind | The block runs | `val` in the block | Read it after the block |
|---|---|---|---|
| `EXACTLY_ONCE` | one time | yes | yes |
| `AT_MOST_ONCE` | zero or one time | yes | no |
| `AT_LEAST_ONCE` | one time or more | no, only a `var` | yes |
| `UNKNOWN` | any number of times | no, only a `var` | no |

You use this each day. `run`, `let`, `apply` and `synchronized` have such a contract. That is why `val x: Int; run { x = 5 }` compiles.

Choose the kind that is true for each path of your function. For a message that you build only for an error, it is `AT_MOST_ONCE`. The lab has this case.

Next action: run the box below, and delete the contract."""

# ------------------------------------------------------------------ part 3
S2 = """Keep the body of a function with a contract as small as its promise. The compiler believes `returns ... implies`, and never compares it with the body.

An event of the shop is `Printed`, with a number of pages, or `Jammed`, with the name of a printer. `isPrinted` promises: if I say `true`, this is a `Printed`. Here is a version that says `true` to all events:

""" + pair(jv("LyingContractDemoJava", "static boolean lyingIsPrinted", "return true") + "\n}\n\nif (lyingIsPrinted(jammed)) {\n    Printed p = (Printed) jammed;           // you write the cast\n    System.out.println(p.getPages());\n}",
           kt("LyingContractDemo", "@OptIn", "return true") + "\n}\n\nif (jammed.lyingIsPrinted()) println(jammed.pages)      // no cast in your code") + """

It compiles, with no warning. Then the demo prints:

```text
ClassCastException: class ...Jammed cannot be cast to class ...Printed
```

Where is the cast? `javap -c` shows the instructions of a class file. In the caller, after the call of `isPrinted`, there is a `checkcast` to `Printed`. The compiler wrote it for the smart cast. In the body of `isPrinted` there is only an `instanceof`.

The contract is data for the Kotlin compiler, in the metadata of the class file. No instruction checks it.

The design document says the same: the compiler trusts contracts, and the programmer is responsible for a correct one.

For `callsInPlace`, the compiler looks a little. A block with `EXACTLY_ONCE` that does not run gives a warning: `Wrong invocation kind 'EXACTLY_ONCE' for 'block: () -> Unit' specified, the actual invocation kind is 'AT_MOST_ONCE'.` But the program runs. In a test, a `val` of the type `String` was then `null`.

So there are three rules:

- Write the condition one time in the contract, and one time in the body, in the same words.
- Read the warnings of the build for each function with a contract.
- If a plain result is sufficient, use it. A function that returns the `String` needs no contract.

Next action: run the box below, and find the line that fails."""
ST2 = [(("A Jammed event", "A Jammed event"), "job-8", "peach"), (("lyingIsPrinted", "lyingIsPrinted"), "says true", "stone"),
       (("checkcast", "checkcast"), "to Printed", "acc"), (("Exception", "Exception"), "at run time", "sky")]
L2 = "A flow with four stages. A Jammed event goes to lyingIsPrinted, which says true. The caller then has a checkcast to Printed, which the compiler wrote. This cast fails with an exception at run time."
FIG2 = figure("A false contract ends in a cast that you did not write", "The way of one event through the program.",
              flow(L2, ST2, True), flow(L2, ST2, False), "From `LyingContractDemo` and `javap -c` on the test Mac.")

# ------------------------------------------------------------------ part 4
S3 = """Use a context parameter for a value that many small functions need for one piece of work. You declare it, and the compiler passes it for you.

Each decision of the shop goes into a logbook, and each line has the name of the shift. With ordinary parameters, each function gets the two values, also when it only passes them on:

""" + pair("static String takeIn(Logbook logbook, Shift shift, Job job, String printer) {\n    boolean ok = check(logbook, shift, job, printer);       // pass the two on, by hand\n    return ok ? \"ACCEPTED\" : \"REFUSED\";\n}",
           kt("ContextParamsDemo", "context(logbook: Logbook, shift: Shift)", "return copies <=") + "\n}\n\ncontext(logbook: Logbook, shift: Shift)\nfun takeIn(job: Job, printer: String): String {\n    val ok = job.check(printer)                              // the compiler passes the two on\n    return if (ok) \"ACCEPTED\" else \"REFUSED\"\n}") + """

In `context(...)`, you give each value a name and a type. In the function, you use the name: `logbook.write(...)`. At a call, the compiler looks for a value of this type around the call. There are three places where it can find one:

- the context parameters of the function around the call,
- a block `context(console, Shift("early")) { ... }` of the standard library,
- a receiver, for example the `this` of `with(console) { ... }`.

If there is no value, the build stops: `No context argument for 'logbook: Logbook' found.`

What does the JVM see? Nothing new. `javap` prints:

```text
boolean check(Logbook, Shift, Job, String)
```

The context parameters are the first parameters. Then comes the receiver `Job`, and then the rest. So Java can call the function, and it passes all four values by hand.

Do you need no name, because you only pass the value on? Write `_` for the name. `contextOf<Logbook>()` reads such a value. The function `remark` of the demo does this.

Next action: run the box below, and then call `takeIn` outside the block."""
L3 = ("The function check in two rows. In Kotlin: context with logbook and shift, then the receiver Job, then the parameter printer. On the JVM: four parameters, Logbook, Shift, Job and String, in this order. Dotted lines connect the context with the first two parameters, the receiver with the third one, and printer with the fourth one.")
def sig(wide):
    s = Svg(700 if wide else 340, 190, L3)
    w, g, x0 = (150, 16, 26) if wide else (78, 4, 8)
    X = [x0 + i * (w + g) for i in range(4)]
    s.text(350 if wide else 170, 18, "The function in Kotlin", "cap"), s.text(350 if wide else 170, 184, "The method on the JVM", "cap")
    s.card(X[0], 28, 2 * w + g, 48, "context", "acc", sub="logbook, shift")
    s.card(X[2], 28, w, 48, "Job", "sky", sub="receiver"), s.card(X[3], 28, w, 48, "printer", "peach", sub="in ( )")
    for i, (x, t) in enumerate(zip(X, ("Logbook", "Shift", "Job", "String"))):
        s.card(x, 118, w, 48, t, ("lilac", "lilac", "sky", "peach")[i], sub=str(i + 1))
        s.line(x + w / 2, 80, x + w / 2, 114, "ln-b")
    return s.svg()
FIG3 = figure("The context parameters are the first parameters on the JVM", "The function check, with its parts in two places.",
              sig(True), sig(False), "From `ContextParamsDemo` and `javap` on the test Mac.")

# ------------------------------------------------------------------ part 5
S4 = """Give each context value its own type. The compiler looks for a type, and it never reads the name.

The shop has two logbooks: one at the front desk, and one in the back room. Which one gets the line? `ScopeDemo` has the two cases:

""" + pair(jv("ScopeDemoJava", "ScopeDemoKt.note(front, \"one", "ScopeDemoKt.note(back"), kt("ScopeDemo", "context(logbook: Logbook)", "fun note") + "\n\n" + kt("ScopeDemo", "context(front) { note", "context(back)") + "\n}") + """

It prints:

```text
front desk: one logbook
back room: two levels
```

With two levels, the nearest one gets the line. You can use this in a test: put a logbook of the test around one call.

Now put the two logbooks in one block: `context(front, back) { note("which one?") }`. There is no nearest one. The compiler does not choose, and the build stops: `Multiple potential context arguments for 'logbook: Logbook' in scope.` This is better than a line in the wrong book.

A receiver has the same rule. In `with(front) { context(back) { ... } }`, the line goes to the back room, because that block is nearer.

What occurs with a type that many things have? I wrote `context(n: String) fun q()`, and called it in `with("any text") { q() }`. It compiled, and `n` was `any text`. Nobody wanted that. So do not use `String` or `Int` as a context. Make a small class, such as `Shift`, or an interface, such as `Logbook`.

In Java, each call names its logbook, so there is no search. You write more, and each reader sees which book it is.

Next action: run the box below, and then put two logbooks at one level."""
L4 = ("A call of note in two programs. Left, two levels: a block with the front desk, and in it a block with the back room, and in that block the call. An arrow goes from the call to the back room, the nearest logbook. Right, one level: one block has the front desk and the back room side by side, and the call is below them. No arrow goes up, and the compiler gives an error.")
def d4(s, x, y, one):
    s.rect(x + 6, y, 308, 196, "card")
    if one:
        s.card(x + 18, y + 38, 136, 34, "front desk", "lilac"), s.card(x + 166, y + 38, 136, 34, "back room", "lilac")
        s.text(x + 160, y + 112, "compiler error", "lbl")
    else:
        s.card(x + 60, y + 10, 200, 34, "front desk", "lilac")
        s.rect(x + 22, y + 54, 276, 132, "card")
        s.card(x + 60, y + 62, 200, 34, "back room", "acc")
        s.line(x + 160, y + 138, x + 160, y + 101, "ln", True)
    s.card(x + 60, y + 142, 200, 34, "note(line)", "peach")
A4, B4 = ("Two levels", lambda s, x, y: d4(s, x, y, False)), ("One level", lambda s, x, y: d4(s, x, y, True))
FIG4 = figure("The nearest logbook gets the line, and two at one level are an error", "One call of note, with two logbooks around it.",
              compare(L4, 202, A4, B4, True), compare(L4, 202, A4, B4, False), "From `ScopeDemo` on the test Mac. A box is a `context` block, and what is in the box is in the block.")

# ------------------------------------------------------------------ part 6
S5 = """Use a context parameter for a value that belongs to one piece of work: the shift, the logbook, the number of the job. Give a helper that lives as long as the object to the constructor.

A good candidate is a `ThreadLocal`. This is a variable with one value for each thread. Old code keeps the name of the shift in it, so that no signature has it:

""" + pair(jv("ShiftNameDemoJava", "static void oldNote", "static void printJob").replace("\n\nstatic void printJob(Shift shift, String jobId) { shiftNote(shift, \"printing \" + jobId); }", ""),
           kt("ShiftNameDemo", "fun oldNote", "fun shiftNote").replace("/** The new way: the signature says that the function needs a shift. */\n", "")) + """

`ShiftNameDemo` prints each job two times, first on the main thread and then on a new thread:

```text
[early] printing job-7
[null] printing job-8
[early] printing job-7
[early] printing job-8
```

Line 2 is the old way on the new thread. Nobody set the name there. With the context, the shift is a parameter, so it goes with the call. If you forget it, the program does not compile.

Some things do not work, or not yet:

- A constructor and a class cannot have a context parameter.
- A property can have one only with a getter, because there is no field for the value.
- `::note` gives an error, because the function has a context parameter.
- `note(logbook = front, line = "x")` needs the option `-Xexplicit-context-arguments`.

One more limit is the same as for each parameter. I added a context parameter to a function, and did not compile the old caller again. The caller stopped with `NoSuchMethodError`. So a new context parameter in a library breaks each compiled user.

Where are you in old code? This table is from the release notes of Kotlin:

| Kotlin | What changed |
|---|---|
| 1.6.20 | context receivers, a prototype |
| 2.2.0 | context parameters, a preview with an option |
| 2.3.20 | context receivers are removed |
| 2.4.0 | context parameters are stable, but not the last two points of the list above |

Next action: run the box below, and then do the lab. There you write a contract and two context parameters."""

# ------------------------------------------------------------------ the record
L = {
 "id": "kt-05", "format": 2,
 "title": "Contracts and context parameters",
 "minutes": 65,
 "goal": "By the end, you can write a contract so that your own check gives a smart cast, and say what nobody checks in it. You can also pass a value with a context parameter, and say which value the compiler takes.",
 "before": [{"id": "kt-01", "idea": "The compiler copies an `inline` function and its lambda into each caller."},
            {"id": "kt-04", "idea": "In a lambda with a receiver, one object is `this`. The JVM sees this object as the first parameter."},
            {"id": "dop-02", "idea": "A sealed type has a fixed list of subtypes, for example `Printed` and `Jammed`."}],
 "warmup": {
  "q": "Your function `requirePaper(paper: String?)` throws an exception if `paper` is null. After the call of this function, you write `paper.uppercase()`. What occurs?",
  "options": ["It compiles, because the function throws for `null`", "It compiles, and the compiler gives a warning", "It does not compile: for the compiler, `paper` can still be null", "It compiles, and throws a `NullPointerException` at run time"],
  "answer": 2,
  "why": "The compiler does not read the body of a function that you call. On the test Mac, the build stopped with `Only safe (?.) or non-null asserted (!!.) calls are allowed on a nullable receiver of type 'String?'.` The function `require` works, because it has a contract."
 },
 "sections": [
  {"h": "The compiler does not look into your check", "body": S0, "figure": FIG0,
   "refs": [{"title": "KEEP-0139: Kotlin contracts", "url": "https://github.com/Kotlin/KEEP/blob/main/proposals/KEEP-0139-kotlin-contracts.md", "kind": "read"}],
   "try": {"title": "Use the check with no contract", "minutes": 4,
    "steps": ["Run the command of the box. Then run the Java twin, which calls the same functions.",
              "In `main`, change `requirePaper(paper)` to `requirePaperPlain(paper)`. Which line fails? Run, and undo the change.",
              "Delete the `@OptIn` line before `isPrinted`, and run. Then undo the change."],
    "code": demo("ContractsDemo"),
    "expect": "The demo prints `paper = A4`, `printed 12 pages` and `label = job-17`. In step 2, the line with `paper.uppercase()` fails, and not the call. In step 3, each part of the contract gives `This declaration needs opt-in.`"}},
  {"h": "A block that runs one time", "body": S1,
   "no_figure": "The part compares four kinds with the same three properties. That is a table, and the table is in the text.",
   "try": {"title": "Delete the promise", "minutes": 4,
    "steps": ["Run the command of the box, and then the Java twin.",
              "Delete the line with `contract`, and run. Then undo the change.",
              "Delete only the line `block()`, and leave the contract. Read the build output and the last line. Then undo the change."],
    "code": demo("InPlaceDemo"),
    "expect": "Step 2 gives `'val' cannot be reassigned.` and `Variable 'sheets' must be initialized.` Step 3 compiles with a warning about a `Wrong invocation kind`, and prints `sheets = 0`. The promise is false, and the program runs."}},
  {"h": "Nobody checks the contract", "body": S2, "figure": FIG2,
   "try": {"title": "Find the cast that you did not write", "minutes": 4,
    "steps": ["Run the command of the box, and then the Java twin. In which of the two do you see the cast in the code?",
              "Run this command in `labs`: `javap -c -p -cp kotlin/build/classes/kotlin/demo workbench.kotlin.l05.demo.LyingContractDemoKt`. In `main`, find the line after the call of `lyingIsPrinted`.",
              "Change `return true` to `return this is Printed`, and run. Then undo the change."],
    "code": demo("LyingContractDemo"),
    "expect": "The two programs print a `ClassCastException`. Only Java has the cast in the code. In `javap`, there is a `checkcast` to `Printed` before `getPages`. With the honest body, the program prints nothing: the event is `Jammed`."}},
  {"h": "Context parameters: the compiler passes them", "body": S3, "figure": FIG3,
   "refs": [{"title": "Context parameters (Kotlin documentation)", "url": "https://kotlinlang.org/docs/context-parameters.html", "kind": "docs"}],
   "try": {"title": "Follow the logbook through two calls", "minutes": 4,
    "steps": ["Run the command of the box. Then run the Java twin, and count the values in each call.",
              "Remove the comment marks from the last line of `main`, and run. How many errors do you expect? Undo the change.",
              "Run this command in `labs`: `javap -p -cp kotlin/build/classes/kotlin/demo workbench.kotlin.l05.demo.ContextParamsDemoKt`. Find the context parameters of `remark`."],
    "code": demo("ContextParamsDemo"),
    "expect": "The flyer is accepted. The 5,000 posters are refused. Step 2 gives two errors, one for `logbook: Logbook` and one for `shift: Shift`. `javap` shows `remark(Logbook, String)`: the parameter with the name `_` is also there."}},
  {"h": "The search goes by type", "body": S4, "figure": FIG4,
   "try": {"title": "Put two logbooks at one level", "minutes": 3,
    "steps": ["Run the command of the box. Before you run it, say which logbook gets each line.",
              "Remove the comment marks from the last line of `main`, and run. Undo the change.",
              "Change `with(front) { note(` to `with(front) { context(back) { note(`, and add one `}`. Run, and undo the change."],
    "code": demo("ScopeDemo"),
    "expect": "Front desk, back room, front desk. Step 2 stops the build with `Multiple potential context arguments`. In step 3, the line goes to the back room: its block is nearer than the receiver."}},
  {"h": "Where a context parameter is right", "body": S5,
   "no_figure": "The part is one rule, a list of limits and a table of versions. Nothing moves, and nothing has parts.",
   "refs": [{"title": "What's new in Kotlin 1.6.20: the prototype", "url": "https://kotlinlang.org/docs/whatsnew1620.html", "kind": "docs"},
            {"title": "What's new in Kotlin 2.4.0", "url": "https://kotlinlang.org/docs/whatsnew24.html", "kind": "docs"}],
   "try": {"title": "Lose the shift on a new thread", "minutes": 3,
    "steps": ["Run the command of the box. Find the line that lost its shift.",
              "In `main`, change `context(Shift(\"early\")) {` to `run {`, and run. How many places does the compiler find? Undo the change."],
    "code": demo("ShiftNameDemo"),
    "expect": "Line 2 is `[null] printing job-8`. In step 2, the build stops with `No context argument for 'shift: Shift' found.` at the two calls of `printJob`. The `ThreadLocal` gave you only a `null` in the logbook."}}
 ],
 "analogy": "Picture the jobs of a print shop in envelopes. A clerk opens an envelope, sees a paper size, and knows that the job has one. The next clerk did not see it. She has to open the envelope again.\n\nBut the first clerk can put a stamp on the outside: \"paper size checked\". The next clerk reads the stamp and goes on. That is a contract. A bad clerk stamps each envelope and looks at none. Nobody finds it, until a job comes to the printer with no paper size.\n\nA context parameter is the logbook of the shift. A clerk takes it at the start of the shift. Each colleague who needs it takes the nearest one.\n\nThe picture breaks in one place. A careful clerk opens a stamped envelope now and then. The compiler never does.",
 "in_your_world": "Search your Kotlin code for `!!` on the line after a call of your own check function. Each one tells the compiler a thing that the check already knows. A contract, or a check that returns the value, removes it.\n\nThen search for `ThreadLocal`. Does it hold a value that belongs to one request? It can be a context parameter.",
 "mistake": "The usual mistake is a contract on a function that became bigger. First the body was one `if`. Later somebody adds an early `return` for a special case. The contract still says \"not null\", and it is false now. The code compiles, and the failure comes far away, at the line with the cast.\n\nPut the condition of the contract in one `if` in the body, and nothing else. A new case gets a new function.",
 "compare": {
  "title": "A check and a logbook: in Java and in Kotlin",
  "java": {"title": "Accept.java", "src": "static String accept(Logbook logbook, Shift shift, String paper) {\n    requirePaper(paper);\n    logbook.write(\"[\" + shift.getName() + \"] accepted \" + paper.toUpperCase());\n    return paper;\n}\n\naccept(console, early, \"a4\");"},
  "kotlin": {"title": "Accept.kt", "src": "context(logbook: Logbook, shift: Shift)\nfun accept(paper: String?): String {\n    requirePaper(paper)                           // the contract: paper is not null after this line\n    logbook.write(\"[${shift.name}] accepted ${paper.uppercase()}\")\n    return paper\n}\n\ncontext(console, early) { accept(\"a4\") }"},
  "note": "In Java, the types do not say what can be null. The line with `toUpperCase` compiles with the check and also without it.\n\nIn Kotlin, the type `String?` makes the check necessary, and the contract carries the result of the check to the caller.\n\nThe logbook and the shift are two parameters in the two languages. Only the calls are different: Java passes them by hand."
 },
 "worked": {
  "title": "From a ThreadLocal to a context parameter",
  "steps": [
   {"say": "The name of the shift is in a `ThreadLocal`. A helper reads it. No signature says that the helper needs it. What does it read on a thread that nobody prepared?",
    "code": kt("ShiftNameDemo", "object CurrentShift", "fun oldNote"), "lang": "kotlin",
    "alt_code": jv("ShiftNameDemoJava", "static final ThreadLocal", "static void oldNote"), "alt_lang": "java"},
   {"say": "It reads `null`. The demo printed `[null] printing job-8`. Now write the need in the signature of the helper.",
    "code": kt("ShiftNameDemo", "context(shift: Shift)", "fun shiftNote"), "lang": "kotlin",
    "alt_code": jv("ShiftNameDemoJava", "static void shiftNote", "static void shiftNote"), "alt_lang": "java"},
   {"say": "Each function on the way to the helper needs the same line. The compiler shows you each place. In Java, you also change each call.",
    "code": kt("ShiftNameDemo", "context(shift: Shift)", "fun printJob", 1), "lang": "kotlin",
    "alt_code": jv("ShiftNameDemoJava", "static void printJob", "static void printJob"), "alt_lang": "java"},
   {"say": "Open the context one time, at the place that knows the shift. Both threads now print `[early]`, because the shift is a parameter of the call.",
    "code": kt("ShiftNameDemo", 'context(Shift("early"))', "thread { printJob") + "\n}", "lang": "kotlin",
    "alt_code": jv("ShiftNameDemoJava", "Shift shift = new Shift", "next.start()"), "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "A check with a contract, and a review with a context",
  "minutes": 15,
  "files": ["labs/kotlin/src/main/kotlin/workbench/kotlin/l05/Ensure.kt", "labs/kotlin/src/main/kotlin/workbench/kotlin/l05/Review.kt"],
  "run": "./gradlew :kotlin:test --tests 'workbench.kotlin.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. All seven fail. Then write the body of `ensure` with no contract (TODO 1 in `Ensure.kt`): two tests pass.",
   "In `Review.kt`, write `note` (TODO 3). Use the two context parameters by name.",
   "Write `review` (TODO 4). Use `paper.uppercase()` with no `!!`, and run. The build stops at this line.",
   "Add the contract to `ensure`, with the opt-in and the three imports (TODO 2). The build works now.",
   "Run the tests until all seven pass."
  ],
  "hints": [
   "The contract is the first statement of `ensure`: `returns() implies condition`, and `callsInPlace(lazyMessage, InvocationKind.AT_MOST_ONCE)`.",
   "Put the four `ensure` calls and the good `note` in a `try`. Catch `JobRejected`, call `note`, and return `Decision.Rejected(e.code)`.",
   "In `review`, call `note(...)` with only the text. The compiler passes the logbook and the shift."
  ],
  "done_when": "All seven tests in `ReviewTest` and `ReviewFromJavaTest` pass. The Java test passes the logbook and the shift as the first two arguments."
 },
 "drill": {
  "title": "ensureNotNull, from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `ensureNotNull(value, code, lazyMessage)`. It returns the value, and throws `JobRejected(code, message)` for `null`. After the call, the caller has a smart cast on the variable. Then write the Java version. Which part of your contract does the compiler not check?",
  "answer": {"lang": "kotlin", "src": "@OptIn(ExperimentalContracts::class)\ninline fun <T : Any> ensureNotNull(value: T?, code: String, lazyMessage: () -> String): T {\n    contract {\n        returns() implies (value != null)                       // nobody checks this line\n        callsInPlace(lazyMessage, InvocationKind.AT_MOST_ONCE)\n    }\n    if (value == null) throw JobRejected(code, lazyMessage())\n    return value\n}",
             "alt": {"lang": "java", "src": "static <T> T ensureNotNull(T value, String code, Supplier<String> message) {\n    if (value == null) throw new JobRejected(code, message.get());\n    return value;            // the caller uses the result\n}"}}
 },
 "recap": [
  "The compiler does not read the body of a function that you call. `returns() implies (x != null)` gives the caller the smart cast.",
  "`callsInPlace` says how many times a block runs. With `EXACTLY_ONCE`, the block can give a value to a `val`.",
  "Nobody compares `implies` with the body. A false contract ended in a `ClassCastException` at a cast that the compiler wrote.",
  "A context parameter is a parameter that the compiler passes. On the JVM, it comes before the receiver and the rest.",
  "The compiler looks for the type, from the near block to the outer one. Two values at one level are an error.",
  "Use a context for a value of one piece of work. A new one breaks each caller that is already compiled."
 ],
 "quiz": [
  {"q": "The body of `fun JobEvent.isPrinted()` is `return this is Printed || this is Reprinted`. Its contract says `returns(true) implies (this@isPrinted is Printed)`. What occurs for a `Reprinted` event at `if (event.isPrinted()) println(event.pages)`?",
   "options": ["The build stops, because the body is different from the contract", "The build gives a warning, and `pages` is 0", "The compiler ignores the contract, because it is false", "It compiles, and a `ClassCastException` comes at run time"],
   "answer": 3,
   "why": "The compiler trusts `implies` and writes a cast to `Printed` in the caller. A `Reprinted` is not a `Printed`, so the cast fails. The compiler gives a warning only for some errors in `callsInPlace`."},
  {"q": "Which contract of `withTrayLock` makes this code compile?\n\n```kotlin\nval total: Int\nwithTrayLock { total = countSheets() }\nprintln(total)\n```",
   "options": ["`callsInPlace(block, InvocationKind.EXACTLY_ONCE)`", "`callsInPlace(block, InvocationKind.AT_MOST_ONCE)`", "`callsInPlace(block, InvocationKind.AT_LEAST_ONCE)`", "No contract: `inline` is sufficient"],
   "answer": 0,
   "why": "A `val` needs its value one time, and the read after the block needs a value. `AT_MOST_ONCE` can be zero times, so the read fails. `AT_LEAST_ONCE` can be two times, so the `val` fails. `inline` says nothing about the number of times."},
  {"q": "How does Java call `context(logbook: Logbook) fun note(line: String)`?",
   "options": ["`note(line)`, and the logbook comes from a `ThreadLocal`", "`note(line, logbook)`", "`note(logbook, line)`", "It cannot call it"],
   "answer": 2,
   "why": "A context parameter is an ordinary parameter on the JVM, and it comes first. Java has no context, so it passes the logbook itself."},
  {"q": "`front` and `back` are two `Logbook` objects. Which line goes to `back`?",
   "options": ["`context(front, back) { note(\"x\") }`", "`context(front) { context(back) { note(\"x\") } }`", "`context(back) { with(front) { note(\"x\") } }`", "None of them: `note` needs the name of the logbook"],
   "answer": 1,
   "why": "The nearest value with the correct type gets the call. The first line has two values at one level, and that is a compiler error. In the third line, the receiver `front` is nearer."},
  {"q": "A test calls an `inline` function `ensure` directly. You correct the body of `ensure`, and compile only the module of `ensure`, and not the test. Which body does the test run?",
   "options": ["The old body, because the test has a copy of it", "The new body, because it is on the classpath", "None: it stops with `NoSuchMethodError`", "The first one that the class loader finds"],
   "answer": 0,
   "why": "The compiler copies an inline body into the caller when it compiles the caller. This is why the tests of the lab call `Callers.ensuring`, an ordinary function that is compiled with your code.",
   "from": "kt-01"}
 ],
 "flashcards": [
  {"front": "Why does your own null check give no smart cast to the caller?", "back": "The compiler does not read the body of a function that you call. The check needs a contract."},
  {"front": "What does `returns() implies (x != null)` promise?", "back": "If the function returns, `x` is not null."},
  {"front": "Which kind of `callsInPlace` lets a block give a value to a `val` that you read later?", "back": "`EXACTLY_ONCE`."},
  {"front": "Who compares `returns ... implies` with the body?", "back": "Nobody. A false one fails at run time, at a cast in the caller."},
  {"front": "Where does the compiler look for a context argument?", "back": "In the context parameters around the call, in `context(...)` blocks, and in receivers. The nearest one with the type wins."},
  {"front": "Two values of one type in `context(a, b) { ... }`: what occurs at a call?", "back": "A compiler error: `Multiple potential context arguments`."},
  {"front": "What is the JVM order of the parameters of `context(l: Logbook) fun Job.check(p: String)`?", "back": "`Logbook`, `Job`, `String`."}
 ],
 "terms": [
  {"term": "Smart cast", "plain": "After a check, the compiler uses a narrower type for a variable, with no cast in your code."},
  {"term": "Contract", "plain": "A promise of a function to its callers, in a `contract { }` block. The compiler believes it."},
  {"term": "callsInPlace", "plain": "The part of a contract that says: the block runs during this call, and this number of times."},
  {"term": "Context parameter", "plain": "A parameter in `context(...)`. The compiler finds the value and passes it."},
  {"term": "Context argument", "plain": "The value that the compiler finds for a context parameter."},
  {"term": "Opt-in", "plain": "`@OptIn(...)`: you agree to use a feature that can still change."},
  {"term": "checkcast", "plain": "The JVM instruction that checks the class of an object, and throws `ClassCastException` if it is wrong."}
 ],
 "explain_back": {
  "prompt": "A colleague asks: \"I check for null in my own function. Why must I write `!!` on the next line?\" Say in your own words why, what removes it, and what the danger is.",
  "answer": "The compiler looks at one function at a time. It does not read the body of your check, so it does not know that a return means \"not null\". The type of the variable stays `String?`. A contract on the check, `returns() implies (x != null)`, tells it. Then the next line compiles with no `!!`. The danger is that nobody compares this promise with the body. If the body has a path that returns with a null, the code still compiles, and it fails later. So keep the body as short as the promise, or let the check return the value."
 },
 "deeper": {
  "minutes": 5,
  "body": "Kotlin 2.4.21 has more forms of contracts. One of them says when a result is not null:\n\n```java\n// Java has no twin for the compiler: the promise is only a comment\n/** Gives null only for null. */\nstatic String trimmed(String text) { return text == null ? null : text.trim(); }\n```\n\n```kotlin\n@OptIn(ExperimentalContracts::class, ExperimentalExtendedContracts::class)\nfun trimmed(text: String?): String? {\n    contract { (text != null) implies (returnsNotNull()) }\n    return text?.trim()\n}\n```\n\nWith this contract, `trimmed(\"a\").length` compiles in Kotlin 2.4.21, with no `?.`. It needs the second opt-in, `ExperimentalExtendedContracts`.\n\nKotlin 2.4.0 added `returnsResultOf()`. It helps the checker that finds unused results. The release notes say that older compilers cannot read the class files. Not measured on the test Mac. Do not use it in a library.\n\nOne change can stop old code with context parameters. Two functions have the same name, and only one has a context. From Kotlin 2.3.20, the compiler does not prefer the one with the context. On the test Mac, a call in a `context` block gave `Overload resolution ambiguity`. Give the two functions different names.\n\nAn old build file can still have the option `-Xcontext-parameters`. Remove it: the compiler says that it is redundant."
 },
 "sources": [
  {"title": "KEEP-0139: Kotlin contracts (the compiler trusts a contract)", "url": "https://github.com/Kotlin/KEEP/blob/main/proposals/KEEP-0139-kotlin-contracts.md"},
  {"title": "Context parameters (Kotlin documentation)", "url": "https://kotlinlang.org/docs/context-parameters.html"},
  {"title": "What's new in Kotlin 2.2.0", "url": "https://kotlinlang.org/docs/whatsnew22.html"},
  {"title": "What's new in Kotlin 2.3.20", "url": "https://kotlinlang.org/docs/whatsnew2320.html"},
  {"title": "What's new in Kotlin 2.4.0", "url": "https://kotlinlang.org/docs/whatsnew24.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/kt05_stage.py)
from kt05_stage import STAGE
L["stage"] = STAGE
save(L, 5)
