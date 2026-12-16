"""Lesson cls-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cls-07.py

Each output in this lesson comes from a run of a lab demo, or of javap on its class file, on the test Mac
(Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21). The runs, the sources and the choice of each figure are in
brief/retrofit/cls-07.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, sequence, tw

UNIT = "l07"
SRC = "labs/bytecode/src"
P = f"java/workbench/bytecode/{UNIT}"
K = f"kotlin/workbench/bytecode/{UNIT}"
read = lambda p: (ROOT / p).read_text()
run = lambda cls, args="": f"./gradlew -q :bytecode:demo -Pmain=workbench.bytecode.{UNIT}.{cls}{' -Pargs=' + args if args else ''} --offline"
def demo(name):
    """A Java demo Foo.java and its Kotlin twin Foo.kt (class FooKt), read from the lab files."""
    d = {"lang": "java", "title": f"{name}.java", "src": read(f"{SRC}/demo/{P}/{name}.java"), "run": run(name), "file": f"{SRC}/demo/{P}/{name}.java"}
    d["alt"] = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{SRC}/demo/{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{SRC}/demo/{K}/{name}.kt"}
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

DIR = "https://docs.oracle.com/en/java/javase/25/docs/api/java.instrument/java/lang/instrument/"
PKG, INS = DIR + "package-summary.html", DIR + "Instrumentation.html"
JEP451, JEP498 = "https://openjdk.org/jeps/451", "https://openjdk.org/jeps/498"
BB = "https://bytebuddy.net"

# ------------------------------------------------------------------ part 1 (the video is at this index)
S0 = """To see each class of a program as it loads, start the JVM with an agent. An agent works on the class, and not on an object.

A proxy stands in front of one object. A Java **agent** is a class that the JVM calls before your `main`. You give it with a flag:

```bash
java -javaagent:agent.jar=opening-night -cp app.jar Main
```

The jar has a small text file, the manifest. Its line `Premain-Class` names the agent class. The JVM calls the method `premain` of this class. It passes the text after `=`, and an `Instrumentation`. This object can list the classes, watch them and change them.

Most agents add a `ClassFileTransformer`. From then on, the JVM gives it the bytes of each class, just before it makes the class:

""" + pair(jv("CountingAgent", "public static void premain", "AtomicInteger seen") + "\n" + jv("CountingAgent", "inst.addTransformer", "});").replace("\n", "\n    ").replace("inst.add", "    inst.add", 1) + "\n    // ...\n}",
           kt("StartupAgentDemo", "@JvmStatic", "val seen") + "\n" + textwrap.indent(kt("StartupAgentDemo", "inst.addTransformer", "})"), "    ") + "\n    // ...\n}") + """

`transform` gives back new bytes, or `null` for no change. This agent only watches. `StartupAgentDemo` starts a second JVM with it. On the test Mac:

```text
[agent] premain args=opening-night, classes already loaded: 875
[agent] loading workbench/bytecode/l07/AgentTarget (1376 bytes)
main: started
[agent] loading workbench/bytecode/l07/AgentTarget$Ticket (1667 bytes)
main: Ticket[show=Hamlet, seat=B12]
[agent] transformer saw 30 class definitions
```

`premain` runs first. At this time, the JDK had 875 classes in memory, and the agent did not see them load. Then it sees `AgentTarget`, before `main` starts. It sees the record `Ticket` just before the first use, because the JVM loads a class late.

Next action: run the box below, and compare the order of the lines with the figure."""
L0 = ("The start of a program with an agent. The JVM calls premain on the agent, and the agent adds a transformer. The JVM gives the bytes of AgentTarget to the agent, and gets null back. Then it calls main of the program. "
      "The program needs the class Ticket. The JVM gives the bytes of Ticket to the agent, gets null, and the program gets the class.")
PA0 = [("Agent", "mint"), ("JVM", "stone"), (("Your program", "Program"), "sky")]
R0 = [("call", 1, 0, "premain"), ("note", 0, ("addTransformer", "add"), "mint"), ("call", 1, 0, ("transform(AgentTarget)", "transform")), ("reply", 0, 1, ("null: no change", "null")),
      ("call", 1, 2, "main"), ("call", 2, 1, ("new Ticket(...)", "new Ticket")), ("call*", 1, 0, ("transform(Ticket)", "transform")), ("reply", 0, 1, ("null: no change", "null")), ("reply", 1, 2, "the class")]
FIG0 = figure("The agent gets the bytes of a class before the program can use it",
              "The start of `AgentTarget` with an agent, from the top to the bottom.",
              sequence(L0, PA0, R0), sequence(L0, PA0, R0, wide=False),
              "The order is from `StartupAgentDemo` with JDK 25.0.5 on the test Mac.")

# ------------------------------------------------------------------ part 2
S1 = """To change a class that the JVM already loaded, call `retransformClasses`. The next call of a method runs the new body, also on old objects.

A new transformer sees only classes that load after it. `LateTransformerDemo` shows this. The class `SeatMap` is loaded, and then we add two watchers:

""" + pair(jv("LateTransformerDemo", 'inst.addTransformer(new Watcher("watcher 1"))', "inst.retransformClasses"), kt("LateTransformerDemo", 'inst.addTransformer(KWatcher("watcher 1"))', "inst.retransformClasses")) + """

```text
after addTransformer: 42
  watcher 2 sees SeatMap, 524 bytes, loaded before: true
```

Watcher 1 sees nothing. `retransformClasses` asks the JVM to give the class to the transformers again. It asks only the transformers with the argument `true`. The manifest of the agent must also have the line `Can-Retransform-Classes: true`.

Now a real change. `LiveRetransformDemo` makes one clock, and then an agent adds a time measurement to `now()`. On the test Mac, without the lines that start with `WARNING`:

```text
before: tick
retransform supported: true
  [advice] workbench.bytecode.l07.LiveRetransformDemo$StageClock.now took 5750 ns
after:  tick   (the same object, no restart)
```

The clock is older than the agent, and its next call runs the new body. An object has no copy of the code. It points to its class, and the class has a new body now. `StageClock` is final, so no tool can make a subclass of it. An agent does not need one.

What occurs with a call that is in the middle of the method? `ActiveCallDemo` tries it with a thread that waits in `reserve()`:

```text
main: the class has its new body
ana, first call:  old body
ana, second call: new body
```

The call that started before the change ends with the old body.

Next action: run the two demos of the box, and find the line of the agent."""
L1 = ("The clock before and after the retransformation. Before, the object clock points to the class StageClock, and the body of now is: return tick. After, the same object points to the same class, and the body of now is: start the time, return tick, print the time.")
def clock(after):
    def draw(s, x, y):
        s.card(x + 10, y + 40, 90, 40, "clock", "butter", sub="object")
        s.line(x + 104, y + 60, x + 126, y + 60, "ln", True)
        s.rect(x + 132, y, 180, 120, "ghost", rx=8)
        s.text(x + 222, y + 18, "class StageClock", "cap")
        s.card(x + 144, y + 28, 156, 78, "body of now()", "acc" if after else "sky", sub="measures the time" if after else "returns tick")
    return draw
P1 = (("before", clock(False)), ("after retransformClasses", clock(True)))
FIG1 = figure("The object and the class stay, and the method gets a new body",
              "One object from before the agent, its class, and the body of its method.",
              compare(L1, 122, *P1), compare(L1, 122, *P1, wide=False),
              "From `LiveRetransformDemo` on the test Mac.")

# ------------------------------------------------------------------ part 3
S2 = """Change only the bodies of methods in a loaded class. The JVM refuses a new field or a new method.

`ShapeRulesDemo` gives new bytes to the loaded class `StageClock`, three times. It uses `redefineClasses`, which takes the new bytes directly. On the test Mac:

```text
new body: accepted
               tock, created 1
new field: class redefinition failed: attempted to change the schema (add/remove fields)
new method: class redefinition failed: attempted to add a method
at the end:    tock, created 1
```

The two refused changes throw an `UnsupportedOperationException`. After them, the class works as before.

Why this limit? Each object in memory has a fixed place for each field. A new field has no place in the objects that exist. A new body needs no place in an object.

The documentation has the full list. A retransformation must not add, remove or rename a field or a method. It must not change the parameters of a method, its modifiers, or the parent of the class.

The number `created` is a static field, and it is still 1. The text `the static initializer runs` is there one time only. So a class with a new body keeps its values, and does not start again.

Before the class loads, the limit does not exist. At the end, the demo adds a field to `NewClock`, which is not loaded yet:

```text
NewClock:      [public long workbench.bytecode.l07.ShapeRulesDemo$NewClock.calls]
```

This gives you two rules for an agent:

- If it must add a field or a method, it must come before the class. Start it with `-javaagent`.
- If it comes late, keep new data in a class of your own. The new body calls a public static method of this class.

Next action: run the box below, and find the two refused changes."""
L2 = ("The parts of a loaded class. The bodies of the methods can change. The fields, the list of methods, the parent and the modifiers cannot change.")
def shape(wide):
    W = 700 if wide else 340
    s = Svg(W, 182 if wide else 226, L2)
    if wide:
        s.rect(110, 8, 480, 166, "ghost", rx=8); s.text(350, 28, "a loaded class", "cap")
        for i, t in enumerate(["parent", "fields", "method list"]):
            s.card(128 + i * 151, 42, 142, 50, t, "stone", sub="cannot change")
        s.card(128, 104, 444, 56, "bodies of the methods", "acc", sub="can change")
    else:
        s.rect(40, 8, 260, 210, "ghost", rx=8); s.text(170, 28, "a loaded class", "cap")
        for i, (t, x, y) in enumerate([("parent", 52, 40), ("fields", 174, 40), ("method list", 52, 96)]):
            s.card(x, y, 236 if i == 2 else 114, 46, t, "stone", sub="cannot change")
        s.card(52, 152, 236, 54, "bodies of the methods", "acc", sub="can change")
    return s.svg()
FIG2 = figure("Only the bodies of the methods can change after the class is loaded",
              "The parts of a loaded class, and what an agent can do with each of them.",
              shape(True), shape(False),
              "Fields, methods and bodies: `ShapeRulesDemo` on the test Mac. The parent: the documentation of the JDK.")

# ------------------------------------------------------------------ part 4
S3 = """Start each agent of a production system with `-javaagent`. An agent that comes later gives a warning now, and a future JDK will refuse it.

A program can load an agent into a JVM that already runs. This is a dynamic load. A profiler does it, and some test libraries do it to their own JVM. `ByteBuddyAgent.install()` in our demos does it too. On JDK 25, the JVM printed this on the test Mac:

```text
WARNING: A Java agent has been loaded dynamically (.../byte-buddy-agent-1.18.17.jar)
WARNING: If a serviceability tool is in use, please run with -XX:+EnableDynamicAgentLoading to hide this warning
WARNING: If a serviceability tool is not in use, please run with -Djdk.instrument.traceUsage for more information
WARNING: Dynamic loading of agents will be disallowed by default in a future release
```

A serviceability tool is a tool that looks into a program as it runs, such as a profiler. The flag decides what occurs:

| The agent comes | Flag | JDK 25.0.5 on the test Mac |
|---|---|---|
| with `-javaagent` | none | it loads, with no warning |
| later | none | it loads, with four lines of warning |
| later | `-XX:+EnableDynamicAgentLoading` | it loads, with no warning |
| later | `-XX:-EnableDynamicAgentLoading` | it does not load |

In the last case, Byte Buddy threw `IllegalStateException: Could not self-attach to current VM`, and the program stopped. This is how the demo ends when a future JDK changes its default. The plan is in JEP 451, and it gives no version.

So decide now. A monitoring agent in production gets `-javaagent`. A test JVM with a library that loads its own agent gets the flag with the `+`. The tests of these labs have it in `labs/build.gradle.kts`.

On JDK 25, the demo prints four more lines. They are about `sun.misc.Unsafe`, an old internal class of the JDK. This is a different warning, and the flag does not hide it. Byte Buddy calls this class, and the JDK warns about it since JDK 24. On JDK 21, the same demo did not print these lines.

Next action: run the two commands of the box, and compare the ends."""

# ------------------------------------------------------------------ part 5
S4 = """Let Byte Buddy write the new body. You write an advice: a small method whose code goes into the other method.

This is the main part of `LiveRetransformDemo`:

""" + pair(jv("LiveRetransformDemo", "new AgentBuilder.Default()", ".installOn(inst);"), kt("LiveRetransformDemo", "AgentBuilder.Default()", ".installOn(inst)")) + """

- `disableClassFormatChanges` promises that no field and no method is new. This is the rule of part 3.
- `RETRANSFORMATION` also asks for classes that are already loaded.
- `type` says which classes, and `transform` says what to change.
- `installOn` adds the transformer, and changes the loaded classes now.

An advice has no object. It is a static method with an annotation:

""" + pair(jv("LiveRetransformDemo", "public static class TimingAdvice", 'where + " took "') + "\n    }\n}", kt("LiveRetransformDemo", "object KTimingAdvice", "$where took") + "\n    }\n}") + """

`OnMethodEnter` is for the start of the method, and `OnMethodExit` is for each end. `@Advice.Origin` gives the name of the method, and `@Advice.Enter` gives the result of the first part.

Byte Buddy does not call these methods. It copies their code. `AdviceBytesDemo` adds an advice with `Counter.calls++` to a method that only returns its argument. `javap -c` shows the new body:

```text
 0: getstatic     #30     // Field ...Counter.calls:I
 3: iconst_1
 4: iadd
 5: putstatic     #30     // Field ...Counter.calls:I
 8: goto          11
11: nop
12: aload_1
13: areturn
```

The first four instructions are the advice. The last two are the old body. So the code of the advice runs inside the other class. All that it uses must be visible from there.

`installOn` gives you an object with a `reset` method. It puts the old bodies back.

Next action: run the box below, and find the two parts with your own eyes."""
L4 = ("The body of play before and after the advice. Before, there are two instructions: aload_1 and areturn. After, there are four instructions from the advice first, then goto and nop, and then the same aload_1 and areturn.")
def body(after):
    def draw(s, x, y):
        if after:
            s.card(x + 30, y, 170, 62, "calls++", "acc", sub="4 instructions")
            s.card(x + 30, y + 68, 170, 28, "goto, nop", "stone")
            s.text(x + 212, y + 35, "the advice", "cap", "start"); s.text(x + 212, y + 86, "a joint", "cap", "start")
        else:
            s.rect(x + 30, y, 170, 96, "ghost"); s.text(x + 115, y + 52, "nothing", "cap")
        s.card(x + 30, y + 102, 170, 40, "aload_1, areturn", "sky"); s.text(x + 212, y + 126, "your body", "cap", "start")
    return draw
P4 = (("before", body(False)), ("after the advice", body(True)))
FIG4 = figure("The code of the advice is in the method itself",
              "The instructions of `play`, before and after Byte Buddy.",
              compare(L4, 146, *P4), compare(L4, 146, *P4, wide=False),
              "From `AdviceBytesDemo` and `javap -c` on the test Mac, with Byte Buddy 1.18.17.")

# ------------------------------------------------------------------ part 6
S5 = """Use a proxy when you control how callers get the object. Use an agent when you must see each call, or when you cannot change the code.

`FourWaysDemo` has a `SoundBoard`. Its method `playAll` calls `this.play(cue)` for three cues. So one call of `playAll` makes four calls. Each tool counts the calls that it sees. On the test Mac, the Java demo and its Kotlin twin printed the same numbers:

```text
JDK proxy                sees 1 of 4 calls
subclass that forwards   sees 1 of 4 calls
subclass is the object   sees 4 of 4 calls
agent with advice        sees 4 of 4 calls
```

The first two forward to a second object, so a call on `this` goes past them. In the last one, the count is in the method itself. Each call runs it, and it does not matter where the call comes from.

| Tool | It needs | Works for an object that exists | Final class |
|---|---|---|---|
| JDK proxy | an interface | no: a caller must get the proxy | yes, through the interface |
| Subclass | an open class | no: you make a new object | no |
| Agent | a flag, or a warning | yes | yes |

An agent has a price:

- It changes the class for all callers in the program. A proxy changes one object.
- The change is not in your source code. A person who reads the method does not see it.
- The first use is slow. The agent in the demo needed 293 to 464 milliseconds in five runs on the test Mac.

So an agent is the tool for monitoring, profiling and tests. For the rules of your own application, use the interceptors of your framework.

Next action: run the box below, and write the four numbers before you look."""
L5 = "How many of four calls each tool sees: JDK proxy 1, subclass that forwards 1, subclass that is the object 4, agent with advice 4."
R5 = [("JDK proxy", 1, "1", "stone"), ("subclass, forwards", 1, "1", "stone"), ("subclass, the object", 4, "4", "stone"), ("agent with advice", 4, "4", "sky")]
FIG5 = figure("The agent sees all four calls, and a proxy that forwards sees one",
              "The number of calls that each tool sees, for one call of `playAll` with three cues.",
              bars(R5, 4, L5, 3), bars(R5, 4, L5, 3, wide=False),
              "From `FourWaysDemo` on the test Mac. The Kotlin twin gives the same numbers.")

# ------------------------------------------------------------------ the record
ADV = "bytecode/build/advice/"
L = {
 "id": "cls-07", "format": 2,
 "title": "Java agents and instrumentation",
 "minutes": 70,
 "goal": "By the end, you can write an agent that sees each class as it loads. You can change a method of a loaded class with Byte Buddy, and say what the JVM refuses. You can also choose between a proxy and an agent.",
 "before": [{"id": "cls-05", "idea": "A subclass cannot override a final method, and a proxy that forwards misses a call on `this`."},
            {"id": "cls-06", "idea": "A transform reads the bytes of a class and writes new bytes."},
            {"id": "cls-01", "idea": "The JVM loads a class at its first use, and runs its static initializer one time."}],
 "warmup": {
  "q": "A program made a `SoundBoard` object one hour ago. Now an agent gives the method `play` a new body. The old object calls `play()` again. Which body runs?",
  "options": ["The old one: an object keeps the code from its start", "The new one: the object uses the same class, and the class changed", "None: the call throws an exception", "The new one, but only after a restart"],
  "answer": 1,
  "why": "An object has fields and a pointer to its class. It has no copy of the code. The agent changes the class, so the next call on each object runs the new body. `LiveRetransformDemo` shows this with one object."
 },
 "sections": [
  {"h": "An agent sees each class before it loads", "body": S0, "figure": FIG0,
   "refs": [{"title": "Package java.lang.instrument (Java SE 25 API)", "url": PKG, "kind": "docs"}],
   "try": {"title": "Watch the classes load", "minutes": 4,
    "steps": [f"From the `labs` folder, run `{run('StartupAgentDemo')}`. It writes the agent jar, and starts a second JVM with `-javaagent`.",
              "Say why the line about `Ticket` comes after `main: started`.",
              f"Run `{run('StartupAgentDemoKt')}`, and compare the two counts."],
    "code": demo("StartupAgentDemo"),
    "expect": "The lines have the order of the text. `Ticket` comes late, because `main` uses it after its first line. The Kotlin twin sees 11 class definitions, and the Java demo sees 30. The `toString` of a Java record uses `invokedynamic`, and the JDK makes classes for it. No warning comes, because the agent was there from the start."}},
  {"h": "Change a method of a loaded class", "body": S1, "figure": FIG1,
   "refs": [{"title": "Instrumentation (Java SE 25 API)", "url": INS, "kind": "docs"}],
   "try": {"title": "A new body for an old object", "minutes": 5,
    "steps": [f"Run `{run('LiveRetransformDemo')}`. Ignore the lines that start with `WARNING`: part 4 explains them.",
              f"Run `{run('ActiveCallDemo')}`. Say why the first call prints `old body`.",
              f"Run `{run('LateTransformerDemo')}`. Say why watcher 1 prints nothing."],
    "code": demo("LateTransformerDemo"),
    "expect": "The clock prints `tick` before and after, and the line `[advice]` comes between them. The thread `ana` was inside `reserve()` at the time of the change, so this call ends with the old body. Watcher 1 came after the class, and it has no `true`, so the JVM does not ask it again."}},
  {"h": "What the JVM refuses: a new field or a new method", "body": S2, "figure": FIG2,
   "refs": [{"title": "Instrumentation (Java SE 25 API)", "url": INS, "kind": "docs"}],
   "try": {"title": "Three changes for one class", "minutes": 4,
    "steps": [f"Run `{run('ShapeRulesDemo')}`. Read the messages for `new field` and `new method`.",
              "In `main`, put the line `new NewClock();` before the line `new AgentBuilder.Default()`. Write what you expect in the last line.",
              "Run it again, and then remove the line."],
    "code": demo("ShapeRulesDemo"),
    "expect": "First, the last line shows the field `calls`. After the change, it is `NewClock:      []`. The class is loaded now, so the transformer comes too late. No error tells you this."}},
  {"h": "An agent that comes late gives a warning", "body": S3,
   "no_figure": "Four ways to start, each with a flag and a result, are facts in rows. So they are a table.",
   "refs": [{"title": "JEP 451: Prepare to Disallow the Dynamic Loading of Agents", "url": JEP451, "kind": "docs"}, {"title": "JEP 498: Warn upon Use of Memory-Access Methods in sun.misc.Unsafe", "url": JEP498, "kind": "docs"}],
   "try": {"title": "Allow it, and then block it", "minutes": 4,
    "steps": ["Run the first command of the box. The demo starts a second JVM with the flag that allows the agent.",
              "Before you run the second command, write the last line that you expect.",
              "Run it, and read the message of the exception."],
    "code": bash(run("LiveRetransformDemo", "allowed"), run("LiveRetransformDemo", "blocked")),
    "expect": "With `allowed`, the four lines about the agent are gone, and the lines about `Unsafe` stay on JDK 25. The end is `child exited with 0`. With `blocked`, the second JVM prints `before: tick` and then the `IllegalStateException`. The end is `child exited with 1`."}},
  {"h": "Advice copies your code into the method", "body": S4, "figure": FIG4,
   "refs": [{"title": "Byte Buddy", "url": BB, "kind": "docs"}],
   "try": {"title": "See the copied code", "minutes": 5,
    "steps": [f"Run `{run('AdviceBytesDemo')}`. It writes the changed class to a file.",
              f"Run `{run('AdviceBytesDemoKt')}`, and then the two commands of the box.",
              "Find the old body in each output. In the Kotlin class, find one more instruction group that the compiler added."],
    "code": bash("javap -c -p " + ADV + "SoundBoard.class", "javap -c -p " + ADV + "KAdviceBoard.class"),
    "expect": "In the Java class, the old body is `aload_1` and `areturn` at the end. In the Kotlin class, the old body starts with `aload_1`, `ldc` and the call of `Intrinsics.checkNotNullParameter`. This is the check for `null` that the Kotlin compiler adds. The advice comes before it."}},
  {"h": "A proxy or an agent: count the calls", "body": S5, "figure": FIG5,
   "refs": [{"title": "Byte Buddy", "url": BB, "kind": "docs"}],
   "try": {"title": "Four tools, four counts", "minutes": 4,
    "steps": [f"Write four numbers: how many of the 4 calls does each tool see? Then run `{run('FourWaysDemo')}`.",
              "In `main`, remove `\"playAll\"` from `namedOneOf`. Write the new number for the agent.",
              "Run it again, and then change it back."],
    "code": demo("FourWaysDemo"),
    "expect": "First 1, 1, 4 and 4. After the change, the agent sees 3 of 4 calls: the three calls of `play`. An advice is in the methods that you chose, and in no other."}}
 ],
 "analogy": "Picture the prompt book of the theatre again. Each actor and each technician follows it. A proxy is a person who stands at the door of one room, and stops each visitor. An agent is the stage manager, who writes into the book.\n\nBefore the rehearsal, the stage manager can do anything: add a page, add a role, change a line. This is the agent with `-javaagent`. During the show, only one thing is possible: to put a new text over the text of one cue. A person in the middle of this cue ends it in the old way. The next one reads the new text.\n\nThe picture breaks in one place. A theatre can have two copies of the book. A class exists one time for each class loader, so a change is there for all objects and all callers at the same time.",
 "in_your_world": "You use agents now, also if you never wrote one. The monitoring tools for Java start with `-javaagent`. Coverage tools for tests and some mock libraries are agents too. When a stack trace or a time looks strange, look at the command line of the JVM first. An agent there can change each class that you read.\n\nLook for the warning of part 4 in the output of your tests. If it is there, a library loads an agent late. Add the agent or the flag to the test JVM now, before a new JDK makes it an error.\n\nWrite your own agent when you need a fact about code that you cannot change. One example is how often a library opens a connection.",
 "mistake": "The usual mistake is an agent that does nothing, and tells you nothing. `AgentBuilder` catches each error in your transformer, and leaves the class as it was. We removed the two annotations from the advice of `LiveRetransformDemo`. The demo printed `before: tick` and `after: tick`, with no advice and no error.\n\nAdd a listener to each `AgentBuilder`, before you look for anything else: `.with(AgentBuilder.Listener.StreamWriting.toSystemOut().withErrorsOnly())`. With it, the same demo printed `IllegalArgumentException: No advice defined by class ...TimingAdvice`. Then test that the agent did something: call the method, and check the count.",
 "compare": {
  "title": "An advice that counts calls",
  "java": {"title": "CountingAdvice.java", "src": "public class CountingAdvice {\n    @Advice.OnMethodEnter\n    static void enter(@Advice.Origin(\"#t.#m\") String method) {\n        CallCounts.hit(method);\n    }\n}\n\nResettableClassFileTransformer t = new AgentBuilder.Default()\n        .disableClassFormatChanges()\n        .with(AgentBuilder.RedefinitionStrategy.RETRANSFORMATION)\n        .type(is(SoundBoard.class))\n        .transform((builder, type, loader, module, domain) ->\n                builder.visit(Advice.to(CountingAdvice.class).on(named(\"play\"))))\n        .installOn(ByteBuddyAgent.install());"},
  "kotlin": {"title": "CountingAdvice.kt", "src": "object CountingAdvice {\n    @JvmStatic                        // without it, the method is not static\n    @Advice.OnMethodEnter\n    fun enter(@Advice.Origin(\"#t.#m\") method: String) {\n        CallCounts.hit(method)\n    }\n}\n\nval t = AgentBuilder.Default()\n    .disableClassFormatChanges()\n    .with(AgentBuilder.RedefinitionStrategy.RETRANSFORMATION)\n    .type(`is`(SoundBoard::class.java))\n    .transform { builder, _, _, _, _ ->\n        builder.visit(Advice.to(CountingAdvice::class.java).on(named(\"play\")))\n    }\n    .installOn(ByteBuddyAgent.install())"},
  "note": "An advice must be a static method. In Java, you write `static`. In Kotlin, a function of an `object` is not static, so you also write `@JvmStatic`.\n\n`is` is a keyword in Kotlin. So the matcher of Byte Buddy needs backticks.\n\nAn agent helps with Kotlin more than with Java. Each Kotlin class is final until you write `open`, so a tool that makes subclasses cannot use it. An agent does not care.\n\nA transformer by hand is a class in both languages, and not a lambda. `ClassFileTransformer` has two methods, and each of them has a default body."
 },
 "worked": {
  "title": "Who calls this method of a library?",
  "steps": [
   {"say": "A library in your application opens too many connections. You cannot change its code, and its class is final. You want to count the calls for one test run. Before you read on, choose a tool of part 6.",
    "code": "final class ConnectionFactory {          // in a jar of another team\n    Connection open(String host) { /* ... */ }\n}", "lang": "java", "alt_lang": "kotlin",
    "alt_code": "class ConnectionFactory {                // final, in a jar of another team\n    fun open(host: String): Connection { /* ... */ }\n}"},
   {"say": "No interface and a final class: a proxy is not possible. The library makes the object, so you cannot give it another one. An agent needs neither. Put the count in a class of your own, because the new body cannot have a new field.",
    "code": "public class Opens {\n    public static final LongAdder COUNT = new LongAdder();      // public: the library class uses it\n}\n\npublic class OpenAdvice {\n    @Advice.OnMethodEnter\n    static void enter() { Opens.COUNT.increment(); }\n}", "lang": "java", "alt_lang": "kotlin",
    "alt_code": "object Opens {\n    @JvmField val COUNT = LongAdder()                           // public: the library class uses it\n}\n\nobject OpenAdvice {\n    @JvmStatic\n    @Advice.OnMethodEnter\n    fun enter() { Opens.COUNT.increment() }\n}"},
   {"say": "Install it at the start of the test, with a listener for errors. Use the name of the class and not the class itself. Then the agent does not load the class too early, and it works for a class that is not public.",
    "code": "new AgentBuilder.Default()\n        .disableClassFormatChanges()\n        .with(AgentBuilder.RedefinitionStrategy.RETRANSFORMATION)\n        .with(AgentBuilder.Listener.StreamWriting.toSystemOut().withErrorsOnly())\n        .type(named(\"com.vendor.ConnectionFactory\"))\n        .transform((b, type, loader, module, domain) ->\n                b.visit(Advice.to(OpenAdvice.class).on(named(\"open\"))))\n        .installOn(ByteBuddyAgent.install());", "lang": "java", "alt_lang": "kotlin",
    "alt_code": "AgentBuilder.Default()\n    .disableClassFormatChanges()\n    .with(AgentBuilder.RedefinitionStrategy.RETRANSFORMATION)\n    .with(AgentBuilder.Listener.StreamWriting.toSystemOut().withErrorsOnly())\n    .type(named(\"com.vendor.ConnectionFactory\"))\n    .transform { b, _, _, _, _ ->\n        b.visit(Advice.to(OpenAdvice::class.java).on(named(\"open\")))\n    }\n    .installOn(ByteBuddyAgent.install())"},
   {"say": "Add `-XX:+EnableDynamicAgentLoading` to the test JVM, so that a later JDK does not refuse the agent. Then run the test and read `Opens.COUNT`. To see who calls, print a stack trace in the advice for the first ten calls. After the test, remove the agent: it is a tool for one question.",
    "code": "tasks.test { jvmArgs(\"-XX:+EnableDynamicAgentLoading\") }", "lang": "kotlin", "solo": True}
  ]
 },
 "lab": {
  "title": "Count the calls of a loaded final class",
  "minutes": 15,
  "files": ["labs/bytecode/src/main/kotlin/workbench/bytecode/l07/CallCountingAgent.kt"],
  "run": "./gradlew :bytecode:test --tests 'workbench.bytecode.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. All 6 fail with `NotImplementedError`. Read `SoundBoard` in the test folder: it is final, and `playAll` calls `play` on `this`.",
   "Write `instrumentation()` with `ByteBuddyAgent.install()`. Run the tests: one of them passes now.",
   "Add `@Advice.OnMethodEnter` to `CountingAdvice.enter`, and `@Advice.Origin(\"#t.#m\")` to its parameter.",
   "Write `countCalls` with the builder of part 5. Use `type` and `method` from the parameters.",
   "Give back an `Installed` that calls `reset` with the strategy `RETRANSFORMATION`. Run the tests until all 6 pass."
  ],
  "hints": [
   "If a test counts 0 and you see no error, add the listener from \"The mistake\". `AgentBuilder` hides the errors of your code.",
   "`reset` needs the same strategy as the installation. Without it, the loaded class keeps the advice.",
   "The test JVM has the flag `-XX:+EnableDynamicAgentLoading` from the build. In another tool, you can see the warning of part 4."
  ],
  "done_when": "All 6 tests in `CallCountingAgentTest` pass."
 },
 "drill": {
  "title": "The smallest agent from memory",
  "minutes": 5,
  "prompt": "Close this page. Write an agent class that prints the name of each class that loads, and changes nothing. Then write the line of the manifest that it needs, and the command that starts a program with it.",
  "answer": {"lang": "java",
   "src": "public class WatchAgent {\n    public static void premain(String args, Instrumentation inst) {\n        inst.addTransformer(new ClassFileTransformer() {\n            @Override\n            public byte[] transform(ClassLoader loader, String className, Class<?> redefined,\n                                    ProtectionDomain domain, byte[] bytes) {\n                System.out.println(\"loading \" + className);\n                return null;                      // no change\n            }\n        });\n    }\n}\n\n// META-INF/MANIFEST.MF:  Premain-Class: WatchAgent\n// java -javaagent:watch.jar -cp app.jar Main",
   "alt": {"lang": "kotlin", "src": "object WatchAgent {\n    @JvmStatic\n    fun premain(args: String?, inst: Instrumentation) {\n        inst.addTransformer(object : ClassFileTransformer {\n            override fun transform(\n                loader: ClassLoader?, className: String?, redefined: Class<*>?,\n                domain: ProtectionDomain?, bytes: ByteArray,\n            ): ByteArray? {\n                println(\"loading $className\")\n                return null                       // no change\n            }\n        })\n    }\n}\n\n// META-INF/MANIFEST.MF:  Premain-Class: WatchAgent\n// java -javaagent:watch.jar -cp app.jar Main"}}
 },
 "recap": [
  "An agent with `-javaagent` starts before `main`. Its transformer gets the bytes of each class before the program can use it.",
  "`retransformClasses` gives a loaded class a new body for its methods. Old objects use it from the next call on.",
  "A loaded class accepts no new field and no new method. Before the class loads, the two are possible.",
  "An agent that comes late gives a warning on JDK 25. Use `-javaagent`, or the flag `-XX:+EnableDynamicAgentLoading`.",
  "Byte Buddy copies the code of an advice into the method. So the advice is static, and it uses only public code.",
  "An agent sees each call, also on `this` and in a final class. A proxy that forwards does not."
 ],
 "quiz": [
  {"q": "Your agent retransforms the loaded class `SoundBoard`, and adds a field `private long plays` for a count. What occurs?",
   "options": ["It works for all objects", "It works only for new objects", "The JVM runs the static initializer again", "The JVM refuses it, and the class stays as it was"], "answer": 3,
   "why": "The message is `attempted to change the schema (add/remove fields)`. A loaded class accepts only new bodies. So the count goes into a public class of your own, such as `CallCounts` in the lab."},
  {"q": "A thread is in the middle of `SeatMap.reserve()` when an agent gives this method a new body. What does the thread do?",
   "options": ["It ends this call with the old body", "It continues in the new body, at the same line", "It gets an exception", "It starts the method again from the top"], "answer": 0,
   "why": "`ActiveCallDemo` shows it. The call from before the change ends with the old body, and the next call of the same thread runs the new one. The documentation of `Instrumentation` promises this."},
  {"q": "A program runs on JDK 25 with no special flag. A profiler loads an agent into it. What occurs?",
   "options": ["The JVM refuses the agent", "The agent loads, and the JVM prints a warning", "The agent loads, and nobody sees it", "The program needs a restart with `-javaagent`"], "answer": 1,
   "why": "Since JDK 21, the JVM allows it and prints four lines of warning. The last line says that a future release will not allow it by default. `-XX:+EnableDynamicAgentLoading` hides the warning, and the form with `-` refuses the agent."},
  {"q": "You must count each call of `fade()` in a final Kotlin class from a library. The class also calls `fade()` on `this`. Which tool is correct?",
   "options": ["A JDK proxy", "A subclass of Byte Buddy with `@SuperCall`", "An agent with an advice for `fade()`", "An aspect of Spring AOP"], "answer": 2,
   "why": "The class has no interface that you can use, and it is final, so a subclass is not possible. Spring AOP uses proxies too. The advice is in the method itself, so each call runs it."},
  {"q": "`runAll()` calls `this.run(cue)`. One tool is a subclass that forwards to a target. The other is a subclass with `@SuperCall`. Which of them sees the call of `run`?",
   "options": ["Only the one with `@SuperCall`", "Only the one that forwards", "The two of them", "None of them"], "answer": 0,
   "why": "With `@SuperCall`, the proxy is the object, so `this.run` finds the override. The other one calls `runAll` on a target, and `this` is the target there.",
   "from": "cls-05"}
 ],
 "flashcards": [
  {"front": "When does the JVM call `premain`?", "back": "Before `main`, for an agent that you give with `-javaagent`."},
  {"front": "What does `null` from `transform` mean?", "back": "No change: the JVM uses the bytes as they are."},
  {"front": "What can a retransformation change in a loaded class?", "back": "The bodies of its methods. It cannot add a field or a method."},
  {"front": "What occurs with a call that is in the method at the time of the change?", "back": "It ends with the old body. The next call runs the new one."},
  {"front": "Which flag allows an agent that comes late?", "back": "`-XX:+EnableDynamicAgentLoading`. It also hides the warning."},
  {"front": "Does Byte Buddy call your advice?", "back": "No. It copies the code of the advice into the method."},
  {"front": "An `AgentBuilder` does nothing and gives no error. What do you do?", "back": "Add a listener that prints errors. The builder hides them."}
 ],
 "terms": [
  {"term": "Java agent", "plain": "A class that the JVM starts with an `Instrumentation`, to watch or change other classes."},
  {"term": "Instrumentation", "plain": "The object that lets an agent add transformers, list the classes and change them."},
  {"term": "Transformer", "plain": "Code that gets the bytes of each class before it loads, and can give back new bytes."},
  {"term": "Manifest", "plain": "A small text file in a jar. For an agent, it has the name of the agent class."},
  {"term": "Retransformation", "plain": "The JVM gives a loaded class to the transformers again, and uses the new bodies."},
  {"term": "Dynamic load", "plain": "To load an agent into a JVM that already runs."},
  {"term": "Advice", "plain": "Code that Byte Buddy copies into the start or the end of a method."}
 ],
 "explain_back": {
  "prompt": "A person on your team asks: \"Can we change the code of the program in production with no restart?\" Explain what is possible, what is not, and what you think about it.",
  "answer": "We can change the bodies of methods. An agent gives the JVM new bytes for a class, and from the next call on, each object uses the new body. A call that is in the method at that time ends with the old one. We cannot add a field or a method, and the static initializer does not run again. Two things are against it. The change is not in our source code, so nobody sees it there, and it is gone after a restart. And an agent that comes late gives a warning on JDK 25, and a future JDK will refuse it. So I use an agent to measure or to find a bug, and I repair a bug with a normal release."
 },
 "deeper": {
  "minutes": 6,
  "body": "There are two methods for a new body. With `redefineClasses`, you give the new bytes, as `ShapeRulesDemo` does. With `retransformClasses`, the JVM starts from the first bytes of the class and asks each transformer. So the second one works better when there is more than one agent: each transformer gets the result of the one before it.\n\nThe manifest has one line for each permission, `Can-Redefine-Classes` and `Can-Retransform-Classes`. Not measured on the test Mac. Source: [the documentation of the package](" + PKG + ").\n\nYou can use `-javaagent` more than one time. The JVM then calls the agents in the order of the command line. Two agents that change the same method can disturb each other, so test them together.\n\nThe warning about `sun.misc.Unsafe` also has a flag. With `--sun-misc-unsafe-memory-access=deny`, the JDK throws an exception in place of the warning. We ran `LiveRetransformDemo` with it on JDK 25.0.5, the output had no warning and no error: Byte Buddy used a different way. So you can test today if a library still works without this class. The plan is in [JEP 498](" + JEP498 + ")."
 },
 "sources": [
  {"title": "Package java.lang.instrument (Java SE 25 API)", "url": PKG},
  {"title": "Instrumentation (Java SE 25 API)", "url": INS},
  {"title": "JEP 451: Prepare to Disallow the Dynamic Loading of Agents", "url": JEP451},
  {"title": "JEP 498: Warn upon Use of Memory-Access Methods in sun.misc.Unsafe", "url": JEP498},
  {"title": "Byte Buddy", "url": BB}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cls07_stage.py)
from cls07_stage import STAGE
L["stage"] = STAGE
save(L, 5.9)
