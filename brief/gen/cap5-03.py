"""Lesson cap5-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cap5-03.py

Each output in this lesson comes from a run of a lab demo, a lab test or a build of :injector:app on the test Mac
(Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, KotlinPoet 2.4.0, Gradle with
--offline). The runs are listed in brief/retrofit/cap5-03.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

UNIT = "l03"
SRC, APP = "labs/injector/src", "labs/injector/app/src"
J, K = f"{SRC}/demo/java/workbench/injector/{UNIT}/demo", f"{SRC}/demo/kotlin/workbench/injector/{UNIT}/demo"
SOL = f"{SRC}/solution/kotlin/workbench/injector/{UNIT}"
AJ, AK = f"{APP}/{UNIT}/java/workbench/injector/app/{UNIT}", f"{APP}/{UNIT}/kotlin/workbench/injector/app/{UNIT}"
MACHINE = "the test Mac (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14)"
read = lambda p: (ROOT / p).read_text()
def demo(name, app=False):
    """A Kotlin demo and its Java twin, read from the lab files. The Java twin has the name <name>Java."""
    j, k = (AJ, AK) if app else (J, K)
    task, pkg = (":injector:app:demo", f"workbench.injector.app.{UNIT}") if app else (":injector:demo", f"workbench.injector.{UNIT}.demo")
    run = lambda cls: f"./gradlew -q {task} -Pmain={pkg}.{cls} --offline"
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{k}/{name}.kt"), "run": run(name + "Kt"), "file": f"{k}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{j}/{name}Java.java"), "run": run(name + "Java"), "file": f"{j}/{name}Java.java"}}
def cut(path, first, last, skip=0):
    """The lines of a file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(path).splitlines()
    a = [i for i, r in enumerate(rows) if first in r][skip]
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def pair(java, kotlin):
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = [len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"]]
    m = sum(words) / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, words, f"estimate {m:.0f} min, record says {L['minutes']}")

# ------------------------------------------------------------------ part 1
S0 = """Measure the start of the program, because this is where the two designs are different. The generated plan did its work in the build. A container with reflection does it at each start.

The crew is the same for both: eight classes that KSP builds, and two routes from a module. `StartupRace` starts a new JVM for each run, seven times for each design. Each JVM makes the plan and asks for the moving day two times:

""" + pair(cut(f"{AJ}/WiringProbeJava.java", "MovingDayComponent plan", "t2 = System"), cut(f"{AK}/WiringProbe.kt", "val plan = ", "t2 = System")) + """

Here is one of the three runs:

```text
               create   first get   second get   JVM run  classes  proxy classes  annotations
generated    11.44 ms     0.00 ms     0.000 ms    152 ms      838              0            0
reflection   37.94 ms    20.52 ms     0.002 ms    198 ms     1031              6            4
```

Add the first two columns. The generated plan needs 11 ms, and the container needs 58 ms. The first request to the plan costs nothing, because its constructor already built all singletons.

I ran the race three times in Kotlin and three times in Java. The Mac had much other work, with a load of 62 to 90. The generated plan was 4 to 6 times as fast in each run. The full process was 25 to 47 ms shorter. Your times can be different, so compare the two rows.

The counts did not change between the runs. A count does not depend on other work, so it is a good measure on a busy computer.

Where do the 193 more classes come from? The log of the JVM shows groups of them: `java.lang.reflect`, and the code that reads class files and generic types. Six are proxies. The JDK makes a proxy class for each kind of annotation that it reads. Four are our annotations. The generated plan loads none of these ten.

After the start, the difference is gone. The second request costs 2 microseconds or less in each design.

Is 47 ms much? Not for a server that starts one time in a week. It is much for a command line tool, or for tests that make a new plan each time.

Next action: run the box below, and compare the two columns with counts."""
R0 = [("Generated, run 1", 11.5, "11.5 ms", "mint"), ("Reflection, run 1", 65.3, "65.3 ms", "peach"), ("Generated, run 2", 10.9, "10.9 ms", "mint"),
      ("Reflection, run 2", 47.4, "47.4 ms", "peach"), ("Generated, run 3", 11.4, "11.4 ms", "mint"), ("Reflection, run 3", 58.5, "58.5 ms", "peach")]
L0 = "The time to connect the crew in a new JVM, in milliseconds. " + " ".join(f"{a}: {t}." for a, _, t, _ in R0)
FIG0 = figure("The generated plan connects the crew in 11 ms, and reflection needs 47 ms or more", "The time to make the plan and to get the moving day. The middle of seven new JVMs.",
              bars(R0, 65.3, L0, 4), bars(R0, 65.3, L0, 4, wide=False), "Three runs of `StartupRace` on the test Mac, OpenJDK 25.0.5, with much other work on the Mac. Compare the pairs.")

# ------------------------------------------------------------------ part 2
S1 = """Ask for `Lazy<GpsUnit>` when an object is slow to build and you do not need it each day. Then the plan builds it on the first use.

The truck has a GPS. It must find the satellites first, so its constructor sleeps for 300 ms in this demo. I chose this number for the lesson. The plan builds all singletons in its constructor. So the GPS makes each start 300 ms longer, also on a day when nobody asks for the way.

The truck can ask in a different form:

""" + pair("""// Closest Java equivalent: a Supplier that the component makes
public class Truck {
    private final Supplier<GpsUnit> gps;
    @Inject
    public Truck(Driver driver, Supplier<GpsUnit> gps) { this.gps = gps; /* ... */ }
    public String directions() { return gps.get().directionsTo("the new house"); }
}""", """@Singleton
class Truck @Inject constructor(val driver: Driver, private val gps: Lazy<GpsUnit>) {
    fun directions(): String = gps.value.directionsTo("the new house")
}""") + """

`Lazy` is a box from the Kotlin standard library. The first `.value` builds the content. Each later `.value` gives the same object. With `lazy { }`, this is also true when two threads ask at the same time.

The app shows the effect:

```text
crew ready after 11 ms, GPS switched on: 0
...
first directions after 341 ms, GPS switched on: 1
second directions after 341 ms, GPS switched on: 1
```

The crew is ready with no GPS. The first person who asks for the way waits for it. The second person does not wait.

If the truck asks for `GpsUnit` itself, the crew is ready after 314 to 357 ms, and the GPS is on. So `Lazy` does not remove a cost. It moves the cost to the first use, and only a day with a first use pays.

This has a price too. A constructor that fails now fails later, when a customer waits. And if each start needs the object, `Lazy` gives you nothing. Then ask for it directly.

`Lazy` does not open a circle in our processor. If the GPS asks for a `Lazy<Truck>`, the build still says `Dependency cycle: Truck needs GpsUnit needs Truck`. A plan with a `Lazy` can work in this case, but I kept the check simple and strict.

Next action: run the box below, and compare the first lines of the two forms."""
L1 = ("When the GPS starts. With GpsUnit: the component builds the GPS and then the truck, and the crew is ready after 314 ms or more. "
      "With Lazy of GpsUnit: the component builds an empty box and the truck, and the crew is ready after 11 ms. The GPS starts when somebody asks for the way.")
def d1(lazy):
    def draw(s, x, y):
        rows = [("an empty box", "stone", None), ("Truck", "sky", None), ("ready: 11 ms", "mint", None), ("GPS: first use", "acc", "300 ms here")] if lazy else \
               [("GPS", "peach", "300 ms here"), ("Truck", "sky", None), ("ready: 314 ms", "mint", None)]
        yy = y
        for i, (t, hue, sub) in enumerate(rows):
            h = 46 if sub else 32
            if i:
                s.line(x + 160, yy - 18, x + 160, yy - 5, "ln", True)
            s.card(x + 75, yy, 170, h, t, hue, sub=sub)
            yy += h + 22
    return draw
A1, B1 = ("gps: GpsUnit", d1(False)), ("gps: Lazy<GpsUnit>", d1(True))
FIG1 = figure("Lazy moves the slow GPS behind the start", "Time goes down. An arrow means: after this.",
              compare(L1, 218, A1, B1), compare(L1, 218, A1, B1, wide=False), "From `MovingDayApp` on the test Mac. 314 ms is the fastest of three runs.")

# ------------------------------------------------------------------ part 3 (the video belongs here: index 2)
S2 = """Check each claim about generated code with a file that you can read. I made two claims: the plan uses no reflection, and one small edit does not redo everything.

For the first claim, a test reads each generated file and looks for six words:

""" + pair(cut(f"{J}/NoReflectionDemoJava.java", "static final List<String> WORDS", "List.of(") + "\n\n" + cut(f"{J}/NoReflectionDemoJava.java", "static List<String> found", "toList();") + "\n}", cut(f"{K}/NoReflectionDemo.kt", "val words", "val files") + "\n" + cut(f"{K}/NoReflectionDemo.kt", "for (file in files)", "println") + "\n}") + """

All eight files are clean. `NoReflectionDemo` also reads the container, and there it finds three of the words. So the check can fail. The log of the classes in the first part agrees: no proxies and no annotations.

The second claim is about KSP. It processes only the files that a change can affect. I put one comment at the end of `Truck.kt`. The app has 17 source files, and KSP wrote in its log:

```text
Dirty:
  .../Crew.kt
  .../MovingDayComponent.kt
  .../RouteModule.kt
  .../Truck.kt
  .../MovingDay.kt

Dirty / All: 29.41%
```

A dirty file is a file that KSP must read again. Why these five?

- `Truck.kt` changed.
- `Crew.kt` and `MovingDayComponent.kt` use the truck, and `MovingDay.kt` uses the crew.
- `RouteModule.kt` is a source of the component, and each change redoes the component.

From these files, KSP wrote four files again: the factories of the truck, the crew and the moving day, and the component. The other four factories did not change.

So the component is the price of this design. KSP writes it again after each edit. Here it is one short file. With hundreds of classes it is one long file, but it is always complete.

Next action: run the box below, and guess the dirty files for a second edit."""
L2 = ("One comment in Truck.kt. KSP writes four files again: TruckFactory, CrewFactory, MovingDayFactory and the component. "
      "Four files stay: DriverFactory, GpsUnitFactory, PackerFactory and TapeRollFactory.")
AGAIN, STAY = ("TruckFactory", "CrewFactory", "MovingDayFactory", "the component"), ("DriverFactory", "GpsUnitFactory", "PackerFactory", "TapeRollFactory")
def redo(wide):
    if wide:
        s = Svg(700, 212, L2)
        s.card(20, 88, 150, 48, "Truck.kt", "acc", sub="one comment")
        s.line(176, 112, 246, 112, "ln", True)
        for c, (name, rows, hue) in enumerate((("written again", AGAIN, "peach"), ("not touched", STAY, "stone"))):
            x = 256 + c * 222
            s.text(x + 100, 20, name, "lbl")
            for i, n in enumerate(rows):
                s.card(x, 32 + i * 42, 200, 34, n, hue)
        return s.svg()
    s = Svg(340, 306, L2)
    s.card(95, 6, 150, 48, "Truck.kt", "acc", sub="one comment")
    s.line(130, 60, 102, 86, "ln", True)
    for c, (name, rows, hue) in enumerate((("written again", AGAIN, "peach"), ("not touched", STAY, "stone"))):
        x = 8 + c * 168
        s.text(x + 78, 104, name, "lbl")
        for i, n in enumerate(rows):
            s.card(x, 116 + i * 44, 156, 34, n, hue)
    return s.svg()
FIG2 = figure("One comment in Truck.kt, and KSP writes four of eight files again", "The generated files of the app.",
              redo(True), redo(False), "From `kspSourceToOutputs.log` after one edit. Both edits of `Truck.kt` gave the same list.")

# ------------------------------------------------------------------ part 4
S3 = """Keep the type and the form of the question apart. The type says what the class wants. The form says when it wants it.

There are three forms. `GpsUnit` means: now. `Lazy<GpsUnit>` means: later, one time. The third form is a function. A packer needs a new roll of tape for each room, so it asks for a function that makes one:

""" + pair("""public class Packer {
    private final Supplier<TapeRoll> newTape;
    @Inject
    public Packer(Supplier<TapeRoll> newTape) { this.newTape = newTape; }
    public String pack(String room) { return room + " packed with tape roll #" + newTape.get().getNumber(); }
}""", cut(f"{AK}/Packer.kt", "class Packer", "fun pack") + "\n}") + """

Such a function is a provider. With three rooms, the app uses the rolls 1, 2 and 3.

What changes in the processor? First, `requestOf` takes the type apart. `Lazy<GpsUnit>` becomes the form `LAZY` and the type `GpsUnit`. A `() -> TapeRoll` has the class `kotlin.Function0`, so it becomes `PROVIDER` and `TapeRoll`.

The walk uses only the type. So the checks for a missing class and a circle stay as they are. Remove `@Inject` from the GPS, and the build says `MovingDay needs Crew needs Truck needs GpsUnit: nobody provides GpsUnit`.

Then `reference` writes the code for the form:

| The class asks for | Singleton in a `Lazy` | No `@Singleton` |
|---|---|---|
| The type | `gpsUnit.value` | `newTapeRoll()` |
| `Lazy<T>` | `gpsUnit` | `lazy { newTapeRoll() }` |
| `() -> T` | `{ gpsUnit.value }` | `{ newTapeRoll() }` |

If somebody asks for a singleton in a late form, the component holds it in a `Lazy`. All classes then share this one box:

```kotlin solo
private val gpsUnit: Lazy<GpsUnit> = lazy { GpsUnitFactory.create() }
private val truck: Truck = TruckFactory.create(driver, gpsUnit)
private fun newPacker(): Packer = PackerFactory.create({ newTapeRoll() })
```

Look at the last row of the table. A provider for a singleton gives the same object each time. The annotation on the class decides this, and not the form of the question.

Next action: do the steps in the box below. You give the tape the annotation."""
L3 = ("The processor takes Lazy of GpsUnit apart. The form LAZY goes to the writer, which writes the code gpsUnit. The type GpsUnit goes to the walk, which looks for a binding.")
def split(wide):
    if wide:
        s = Svg(700, 152, L3)
        s.card(10, 52, 190, 44, "Lazy<GpsUnit>", "acc")
        for i, (a, b, hue) in enumerate((("the form: LAZY", "what code to write", "peach"), ("the type: GpsUnit", "who provides it?", "sky"))):
            y = 14 + i * 74
            s.line(206, 66 + i * 16, 258, y + 24, "ln", True)
            s.card(266, y, 190, 48, a, hue), s.line(462, y + 24, 494, y + 24, "ln", True), s.card(502, y, 188, 48, b, "stone")
        return s.svg()
    s = Svg(340, 230, L3)
    s.card(80, 6, 180, 40, "Lazy<GpsUnit>", "acc")
    for i, (a, b, hue) in enumerate((("form: LAZY", "what to write", "peach"), ("type: GpsUnit", "who provides it?", "sky"))):
        x = 8 + i * 168
        s.line(130 + i * 80, 50, 100 + i * 140, 78, "ln", True)
        s.card(x, 86, 156, 44, a, hue), s.line(x + 78, 134, x + 78, 158, "ln", True), s.card(x, 166, 156, 44, b, "stone")
    return s.svg()
FIG3 = figure("The processor takes the question apart: a form and a type", "The form goes to the writer, and the type goes to the walk.",
              split(True), split(False), "The function `requestOf` in `Bindings.kt` of lesson 3.")

# ------------------------------------------------------------------ part 5
S4 = """Read the first lines of the KSP log before you read the percent. Sometimes it says 100%, and your edit is not the reason.

KSP needs its notes from the last run. The notes say which file looked at which class. With no notes, KSP cannot know what a change affects, so it processes all files.

When are there no notes? I found two cases on the test Mac. The first build with the log is one. The second case is less clear: the build cache of Gradle.

Here is how it occurs. You add a comment, build, and undo the comment. Now the sources are the same as before, and Gradle has the output of this state in its cache. So it copies the old output and does not start KSP:

```text
> Task :injector:app:kspL03Kotlin FROM-CACHE
```

The output is correct. But the folder with the notes and the log is gone, because it is not a part of what Gradle copied. Then comes the next edit, and the log says:

```text
Dirty / All: 100.00%
```

I did this three times, and each time the next build was a full one. The edit after it was at 29.41% again. The older text of this lesson had one such full run and no reason for it.

So a full run after an undo is normal. It costs you one build. If you want to study the log, make a new edit two times, or add `--no-build-cache` to the command.

There is one more trap. `touch Truck.kt` changes only the date of the file. Gradle compares the content, so it does nothing.

Is a full run a problem in daily work? No, the result is the same. It matters when you measure. If you compare the build times of two processors, look at the log first. If not, you compare a full run with a small one.

Next action: do the undo in the box below, and look for `FROM-CACHE`."""
L4 = ("Three builds. Build 1: an edit, with notes, 29 percent dirty. Build 2: the edit is undone, Gradle takes the output from its cache, and the notes are gone. "
      "Build 3: a new edit, with no notes, 100 percent dirty.")
def cache(wide):
    rows = (("1. An edit", "KSP runs", "29% dirty", "mint"), ("2. Undo", "FROM-CACHE", "notes are gone", "stone"), ("3. A new edit", "KSP runs", "100% dirty", "acc"))
    s = Svg(700, 118, L4) if wide else Svg(340, 268, L4)
    for i, (a, b, c, hue) in enumerate(rows):
        x, y = (10 + i * 240, 34) if wide else (70, 28 + i * 86)
        s.text(x + 100, y - 12, a, "lbl"), s.card(x, y, 200, 50, b, hue, sub=c)
        if wide and i:
            s.line(x - 34, y + 25, x - 6, y + 25, "ln", True)
    return s.svg()
FIG4 = figure("After an undo, the cache gives the output back, but not the notes", "Three builds, one after the other.",
              cache(True), cache(False), "The same three steps, done three times on the test Mac: the third build was at 100% each time.")

# ------------------------------------------------------------------ part 6
S5 = """Use one of the real tools in your work, and use this capstone to understand it. Four tools do the same job for Kotlin and Java.

I did not run these tools on the test Mac. The facts come from their own pages, which I read on 15 December 2026.

| Tool | How it makes the plan | State of its KSP support |
|---|---|---|
| Dagger | A processor writes components and factories | Stable from Dagger 2.60 and KSP 2.3.9 |
| Hilt | Built on Dagger, for Android apps | Has its own KSP processor |
| kotlin-inject | A processor writes the component | KSP is the way in its setup text |
| Koin | A plugin for the compiler changes your calls | The KSP processor is deprecated |

Dagger is the nearest relative of your processor. It has a component and an `@Inject` constructor too. It also has `Lazy` and a provider. Its page has one warning: a KSP processor cannot see the types that a kapt processor generates. So you must move those processors to KSP too.

With kotlin-inject, you write an abstract class. You get the object with the generated function `create()`. It accepts `Lazy<T>` and functions, as your processor does.

Koin went a different way. Its plugin for the compiler replaces `single<UserRepository>()` with a constructor call that has a `get()` for each parameter. KSP cannot do this, because KSP only adds new files. The `get()` calls still ask the container when the program runs. But the plugin checks the graph in the build, and this check is on by default.

To add one of the first three to a project, you write a line that you know:

```kotlin solo
dependencies {
    ksp("com.google.dagger:dagger-compiler:2.60.1")   // the version on the page of Dagger
}
```

Ask five questions about each tool for dependency injection. When does it check the plan? Does the error name your line? Does it name the circle? What does it do with two bindings for one type? What does it do at each start?

Next action: do the lab. You write the two functions for the late forms."""

DRILL_K = """class Once<T : Any>(private val make: () -> T) {
    @Volatile private var made: T? = null

    val value: T
        get() {
            made?.let { return it }                 // already built
            synchronized(this) {
                made?.let { return it }             // look again with the lock
                return make().also { made = it }    // build one time
            }
        }
}"""
DRILL_J = """final class Once<T> implements Supplier<T> {
    private final Supplier<T> make;
    private volatile T made;

    Once(Supplier<T> make) { this.make = make; }

    @Override
    public T get() {
        T result = made;
        if (result != null) return result;          // already built
        synchronized (this) {
            if (made == null) made = make.get();    // look again with the lock, build one time
            return made;
        }
    }
}"""
EDIT = "injector/app/src/l03/kotlin/workbench/injector/app/l03"
INC = "./gradlew :injector:app:compileL03Kotlin -Pksp.incremental.log=true --offline"
NR = demo("NoReflectionDemo")

# ------------------------------------------------------------------ the record
L = {
 "id": "cap5-03", "format": 2,
 "title": "Measure the payoff, then meet the real tools",
 "minutes": 70,
 "goal": "By the end, you can measure what a generated plan saves at the start, and make a slow object wait with `Lazy`. You can read in the KSP log what one edit redoes. You can also compare your processor with Dagger, Hilt, kotlin-inject and Koin.",
 "before": [{"id": "cap5-02", "idea": "The processor walks from type to type, and it stops the build when a binding is missing or when there is a circle."},
            {"id": "ksp-07", "idea": "KSP keeps notes about which file looked at which class, and it redoes only the files that a change can affect."},
            {"id": "cap4-03", "idea": "Reflection at the start costs time and classes, and a count is a better measure than a time on a busy computer."}],
 "warmup": {
  "q": "You start one crew with a generated plan and with reflection. Each design starts seven times, and you do this three times on a busy computer. Which number do you expect to be the same each time?",
  "options": ["The time to connect the crew", "The time of the full process", "The number of loaded classes", "None of them"],
  "answer": 2,
  "why": "The middle number of classes was 838 and 1,031 in each of the three Kotlin runs. The times changed: reflection needed 47 ms in one run and 65 ms in a different one. A count depends on the code, and a time also depends on the other work of the computer."
 },
 "sections": [
  {"h": "The generated plan wins at the start", "body": S0, "figure": FIG0,
   "refs": [{"title": "The java command, -Xlog (JDK 25)", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html", "kind": "docs"}],
   "try": {"title": "Run the race", "minutes": 5,
    "steps": ["Guess first: how many more classes does the container with reflection load?",
              "Run the command of the box from the `labs` folder. It starts 14 small JVMs.",
              "Run it again. Which columns changed?",
              "Run the Java demo. It is the same race with Java code."],
    "code": demo("StartupRace", app=True),
    "expect": "Two rows. The times are different on your computer, but `create` and `first get` together are smaller for the generated plan. The classes were 838 and 1031 in Kotlin, and 836 and 1030 in Java. The proxies are 0 and 6, and the annotations are 0 and 4."}},
  {"h": "A slow object can wait", "body": S1, "figure": FIG1,
   "refs": [{"title": "Lazy properties (Kotlin docs)", "url": "https://kotlinlang.org/docs/delegated-properties.html#lazy-properties", "kind": "docs"}],
   "try": {"title": "Switch the GPS on too early", "minutes": 5,
    "steps": ["Run the command of the box. Read the first line.",
              f"In `{EDIT}/Truck.kt`, change `Lazy<GpsUnit>` to `GpsUnit`, and `gps.value` to `gps`.",
              "Guess the first line, and run the app again.",
              "Undo the two changes."],
    "code": demo("MovingDayApp", app=True),
    "expect": "With `Lazy`, the first line says `GPS switched on: 0`, and the first directions come about 330 ms later. With `GpsUnit`, the first line says `GPS switched on: 1`, after more than 300 ms. The directions then cost almost nothing."}},
  {"h": "Two checks for two claims", "body": S2, "figure": FIG2,
   "refs": [{"title": "Incremental processing (Kotlin docs)", "url": "https://kotlinlang.org/docs/ksp-incremental.html", "kind": "docs"}],
   "try": {"title": "Read what one edit redoes", "minutes": 6,
    "steps": [f"Run `./gradlew :injector:app:kspL03Kotlin --rerun -Pksp.incremental.log=true --offline`. This gives KSP new notes. Then run the command of the box.",
              f"Add a comment at the end of `{EDIT}/Truck.kt`. Run `{INC}`.",
              "Open `injector/app/build/kspCaches/l03/logs/kspDirtySet.log`. Then look for `All reprocessed outputs` in `kspSourceToOutputs.log`.",
              "Do the same with `Packer.kt`. Guess the four files first. Undo the changes at the end."],
    "code": NR,
    "expect": "The demo prints `no reflection` for eight files, and three words for `ReflectionContainer.kt`. The first log says `Dirty / All: 100.00%`. After the edit of `Truck.kt`, it says `29.41%`. After the edit of `Packer.kt`, it says `29.41%` again. The four files are then the factories of the packer, the crew and the moving day, and the component."}},
  {"h": "One question has a type and a form", "body": S3, "figure": FIG3,
   "try": {"title": "Make the tape shared", "minutes": 4,
    "steps": [f"Open `{EDIT}/TapeRoll.kt`. Write `@workbench.injector.annotations.Singleton` on the line above `class TapeRoll`.",
              "Guess the numbers of the rolls in the three rooms.",
              "Run `./gradlew -q :injector:app:demo -Pmain=workbench.injector.app.l03.MovingDayAppKt --offline`.",
              "Undo the change."],
    "expect": "All three rooms use tape roll #1. The plan has `private val tapeRoll: Lazy<TapeRoll>`, and it gives the packer `{ tapeRoll.value }`. The packer still calls its function for each room, but the function gives the same roll."}},
  {"h": "After an undo, KSP starts from zero", "body": S4, "figure": FIG4,
   "try": {"title": "Lose the notes", "minutes": 4,
    "steps": [f"Add a comment at the end of `{EDIT}/Crew.kt`. Run `{INC}`.",
              "Remove the comment, and run the command again. Look for `FROM-CACHE` after the name of the task `kspL03Kotlin`.",
              "Look for the folder `injector/app/build/kspCaches/l03/logs`.",
              "Add a different comment, run the command, and read the percent in `kspDirtySet.log`. Undo the change."],
    "expect": "After the undo, the task is `FROM-CACHE`, and the folder with the logs is not there. After the new comment, the log says `Dirty / All: 100.00%`. If the second build is not `FROM-CACHE`, your cache did not have this state yet: do the steps one more time."}},
  {"h": "The real tools do the same job", "body": S5,
   "no_figure": "The part compares four tools in two properties. That is a table.",
   "refs": [{"title": "Dagger: KSP (dagger.dev)", "url": "https://dagger.dev/dev-guide/ksp", "kind": "docs"},
            {"title": "kotlin-inject (GitHub)", "url": "https://github.com/evant/kotlin-inject", "kind": "read"},
            {"title": "Koin Compiler Plugin (Koin docs)", "url": "https://insert-koin.io/docs/intro/koin-compiler-plugin", "kind": "docs"},
            {"title": "Koin Annotations with KSP (Koin docs)", "url": "https://insert-koin.io/docs/setup/annotations-ksp", "kind": "docs"}]}
 ],
 "analogy": "You wrote the plan on the evening before. In the morning, you read it, and the people start to work. Your neighbor has no plan. He reads the notes on each box in the street, and he finds out who needs whom. He gets to the new house too, but he starts later. He does this again at each move.\n\nThe GPS is a person on call. You do not wake him at seven. If somebody asks for the way, you call him, and that person waits until he is here. The tape is different: each room gets a new roll.\n\nIncremental processing is a change to one box on the next weekend. You write the card of this box again, and the full list.\n\nThe picture breaks in one place. If you lose your notes, you still remember some of them. KSP remembers nothing, and it writes all cards again.",
 "in_your_world": "Look at the start of one of your services. Count the loaded classes with `-Xlog:class+load`, and look for classes with `$Proxy` in the name. This shows how much the program finds out at each start.\n\nThen look for a slow client that the service makes at the start and does not need for each request. This is a place for `Lazy`. But keep the check of its configuration at the start, so a wrong address does not wait for the first customer.",
 "mistake": "The usual mistake is to make each slow object lazy. The start looks fast, and the first customer waits for all of them.\n\nA lazy object also hides its errors. If the constructor throws an exception, you see it on the first use, and not at the start. So ask one question first: does each run need this object? If yes, build it with the plan. If no, use `Lazy`.",
 "compare": {
  "title": "A late object in two languages",
  "java": {"title": "Truck.java", "src": """public class Truck {
    private final Supplier<GpsUnit> gps;

    @Inject
    public Truck(Driver driver, Supplier<GpsUnit> gps) { this.gps = gps; }

    public String directions() {
        return gps.get().directionsTo("the new house");
    }
}

// the plan needs a Supplier that remembers: see the drill
private final Supplier<GpsUnit> gpsUnit = new Once<>(GpsUnitFactory::create);"""},
  "kotlin": {"title": "Truck.kt", "src": """@Singleton
class Truck @Inject constructor(
    val driver: Driver,
    private val gps: Lazy<GpsUnit>,
) {
    fun directions(): String = gps.value.directionsTo("the new house")
}

// the plan uses the box from the standard library
private val gpsUnit: Lazy<GpsUnit> = lazy { GpsUnitFactory.create() }"""},
  "note": "A Java `Supplier` promises only a `get()`. It can build one object or a new one each time, and the type does not tell you. Kotlin has two types: `Lazy<T>` remembers, and `() -> T` is only a function.\n\nFor the packer, the two languages are the same. `Supplier<TapeRoll>` and `() -> TapeRoll` each give a new roll.\n\nIn Java, you can write a small class that remembers, as in the drill. Dagger has its own one, `dagger.Lazy`."
 },
 "worked": {
  "title": "Choose the form for three objects",
  "steps": [
   {"say": "The truck needs its driver each day, and he is cheap to build. Ask for the type.", "code": "class Truck @Inject constructor(val driver: Driver /* ... */)\n// the plan: TruckFactory.create(driver, ...)", "lang": "kotlin", "alt_lang": "java", "alt_code": "@Inject\npublic Truck(Driver driver /* ... */) { /* ... */ }\n// the plan: TruckFactory.create(driver, ...)"},
   {"say": "The GPS is slow, and some days nobody needs it. Ask for `Lazy`. The component holds one box, and the truck gets this box.", "code": "class Truck @Inject constructor(val driver: Driver, private val gps: Lazy<GpsUnit>)\n// the plan: private val gpsUnit: Lazy<GpsUnit> = lazy { GpsUnitFactory.create() }", "lang": "kotlin", "alt_lang": "java", "alt_code": "@Inject\npublic Truck(Driver driver, Supplier<GpsUnit> gps) { /* ... */ }\n// the plan: private final Supplier<GpsUnit> gpsUnit = new Once<>(GpsUnitFactory::create);"},
   {"say": "The packer needs a new roll for each room. Ask for a function. `TapeRoll` has no `@Singleton`, so each call builds a roll.", "code": "class Packer @Inject constructor(private val newTape: () -> TapeRoll)\n// the plan: PackerFactory.create({ newTapeRoll() })", "lang": "kotlin", "alt_lang": "java", "alt_code": "@Inject\npublic Packer(Supplier<TapeRoll> newTape) { /* ... */ }\n// the plan: PackerFactory.create(this::newTapeRoll)"}
  ]
 },
 "lab": {
  "title": "Write the late forms",
  "minutes": 15,
  "files": [f"{SRC}/main/kotlin/workbench/injector/l03/Bindings.kt", f"{SRC}/main/kotlin/workbench/injector/l03/ComponentProcessor.kt"],
  "run": "./gradlew :injector:test --tests 'workbench.injector.l03.*' --offline",
  "steps": [
   "Run the tests from the `labs` folder. All four fail with `l03 not done yet`. Two functions are empty, and the other code is the solution of the first two lessons.",
   "In `Bindings.kt`, write `requestOf`. Compare the full name of the type with `kotlin.Lazy` and `kotlin.Function0`. Now one test passes.",
   "In `ComponentProcessor.kt`, write `reference` from the table in its comment. The table has three forms and three kinds of binding. All four tests pass.",
   "Run the app with your processor: `./gradlew -q :injector:app:demo -Pmain=workbench.injector.app.l03.MovingDayAppKt -Pmine=l03 --offline`. The first line says `GPS switched on: 0`.",
   "Close the files, and write the table on paper. Compare it with your function."
  ],
  "hints": [
   "`type.arguments.singleOrNull()?.type?.resolve()` gives the type in `Lazy<GpsUnit>`.",
   "`CodeBlock.of(\"lazy { %N() }\", name)` writes `lazy { newTapeRoll() }`.",
   "If a test says `GPS on before: 1`, the component builds the GPS too early. Look at `binding.key in held` before the other singletons."
  ],
  "done_when": "All four tests in `LazyAndProvidersTest` pass. One of them reads each generated file and looks for reflection."
 },
 "drill": {
  "title": "Write a box that builds one time",
  "minutes": 5,
  "prompt": "Close this page. Write a class `Once<T>` that gets a function. Its `value` calls the function the first time, and it gives the same object after that. It must also be correct when two threads ask at the same time. Then write it in Java as a `Supplier<T>`.",
  "answer": {"lang": "kotlin", "src": DRILL_K, "alt": {"lang": "java", "title": "Once.java", "src": DRILL_J}}
 },
 "recap": [
  "The generated plan connected the crew 4 to 6 times as fast as reflection at the start, and it loaded 193 fewer classes.",
  "`Lazy<T>` builds an object on the first use. It moves a cost, and it does not remove it.",
  "A test reads the generated files for reflection, and the KSP log shows what one edit redoes: 5 of 17 files here.",
  "A question has a type and a form. The walk uses the type, and the writer uses the form.",
  "After an undo, the build cache gives the output back with no notes, so the next KSP run is a full one.",
  "Dagger, Hilt and kotlin-inject write the plan with KSP. Koin uses a plugin for the compiler, because KSP cannot change your code."
 ],
 "quiz": [
  {"q": "In the race, the first request to the generated plan took 0.00 ms. Why?",
   "options": ["The JIT compiler removed the call", "The constructor of the plan already built all singletons", "The timer cannot see times below one millisecond", "KSP built the objects during the build"],
   "answer": 1,
   "why": "Each singleton is a `private val`, and the constructor fills it. So the cost is in the column `create`. KSP writes the code in the build, but the objects are made when the program runs."},
  {"q": "`Truck` asks for `Lazy<GpsUnit>`, and the GPS has `@Singleton`. A second class asks for `GpsUnit` itself. What does this second class get in the plan?",
   "options": ["`gpsUnit.value`", "`newGpsUnit()`", "`lazyOf(gpsUnit)`", "A second GPS, because the forms are different"],
   "answer": 0,
   "why": "The component holds the GPS in one `Lazy`, and all classes share it. The second class wants the object now, so the plan opens the box. This builds the GPS at the start, so the truck saves nothing."},
  {"q": "`TapeRoll` has no `@Singleton`. A packer asks for `Lazy<TapeRoll>` and packs three rooms. How many rolls does this packer use?",
   "options": ["Three, because the class has no `@Singleton`", "None", "One, because the box keeps its content", "It depends on the other packers"],
   "answer": 2,
   "why": "The plan gives this packer its own box: `lazy { newTapeRoll() }`. The box builds one roll on the first use and keeps it. For a new roll in each room, the packer asks for `() -> TapeRoll`."},
  {"q": "You undo an edit and build. Then you make a new edit, and the KSP log says `Dirty / All: 100.00%`. What is the reason?",
   "options": ["The processor forgot to declare its sources", "The new edit changed a type that all files use", "KSP does a full run one time in each hour", "Gradle took the old output from its cache, and KSP had no notes"],
   "answer": 3,
   "why": "After the undo, the task was `FROM-CACHE`. The cache gives the output back, but not the notes and the logs. With no notes, KSP processes all files one time.",
   "from": "ksp-07"},
  {"q": "The plugin of Koin replaces `single<UserRepository>()` in your code. Why can a KSP processor not do this?",
   "options": ["KSP cannot read annotations", "KSP can only add new files", "KSP runs after the Kotlin compiler", "KSP works only with Java code"],
   "answer": 1,
   "why": "A processor reads declarations and writes new files. It cannot change a call in your function. A plugin for the compiler can do this, because it works inside the compiler.",
   "from": "kt-06"}
 ],
 "flashcards": [
  {"front": "Where does a generated plan save time?", "back": "At the start. After the start, a request costs almost nothing in each design."},
  {"front": "Why count classes on a busy computer?", "back": "The count depends on the code. A time also depends on the other work of the computer."},
  {"front": "What is the difference between `Lazy<T>` and `() -> T` in a constructor?", "back": "`Lazy<T>` builds one time and remembers. `() -> T` asks the plan again on each call."},
  {"front": "What does `Lazy` cost?", "back": "The first user waits, and an error in the constructor shows up late."},
  {"front": "Which file does KSP write again after each edit?", "back": "The component, because it is an aggregating output."},
  {"front": "When does KSP do a full run after a small edit?", "back": "When it has no notes: on the first build, and after Gradle took the output from its cache."}
 ],
 "terms": [
  {"term": "Lazy", "plain": "A box that builds its content on the first use and then keeps it."},
  {"term": "Provider", "plain": "A function that asks the plan for an object on each call."},
  {"term": "Cold start", "plain": "The start of a program in a new JVM, with no classes loaded."},
  {"term": "Proxy class", "plain": "A class that the JDK makes when the program runs, for example for an annotation."},
  {"term": "Dirty file", "plain": "A source file that KSP must read again after a change."},
  {"term": "Build cache", "plain": "A folder where Gradle keeps the outputs of old builds, to use them again."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"A request to the reflection container takes two microseconds. So generated code saves nothing.\" Explain what is correct, and what is missing.",
  "answer": "The two microseconds are correct, but they are the cost after the start. At the start, the container reads the annotations and the constructors of each class. In our race, this took 47 to 65 ms for a small crew, and the generated plan took 11 ms. The container also loaded 193 more classes. The generated plan did this reading one time, in the build. For a server that runs for a week, nobody sees the difference. For a tool or a test that starts often, it is there each time. `Lazy` is for a different cost: one object that is slow to build and not always necessary."
 },
 "deeper": {
  "minutes": 3,
  "body": "Our plan is eager: it builds each singleton in its constructor, if nobody asks for it late. This is easy to read, and an exception in a constructor stops the program at the start. A plan with a `Lazy` for each singleton starts faster, but its errors come later. Choose the moment when you want to see an error.\n\nThe log has more to show. With `-Pksp.incremental.log.graph.origin=` and the full name of a class, KSP writes a drawing of who looked at this class. The documentation of KSP has the details. I did not run this option.\n\nThe Kotlin page about KSP has a table of libraries. In the version of 23 November 2026, it says that Dagger and Hilt support KSP officially."
 },
 "sources": [
  {"title": "Dagger: KSP (dagger.dev)", "url": "https://dagger.dev/dev-guide/ksp"},
  {"title": "kotlin-inject (GitHub)", "url": "https://github.com/evant/kotlin-inject"},
  {"title": "Koin Compiler Plugin (Koin docs)", "url": "https://insert-koin.io/docs/intro/koin-compiler-plugin"},
  {"title": "Incremental processing (Kotlin docs)", "url": "https://kotlinlang.org/docs/ksp-incremental.html"},
  {"title": "Lazy properties (Kotlin docs)", "url": "https://kotlinlang.org/docs/delegated-properties.html#lazy-properties"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cap503_stage.py)
from cap503_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    save(L, 6)
