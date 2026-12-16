"""Lesson cls-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cls-01.py

Each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21). The order of the search in the loaders of the JDK comes from the source code of JDK 25.
The runs, the sources and the choice of each figure are in brief/retrofit/cls-01.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure, iso, sequence, tw

UNIT = "l01"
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

API = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/ClassLoader.html"
JVMS = "https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-5.html"
JLS = "https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html#jls-12.4.1"
BCL = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/classes/jdk/internal/loader/BuiltinClassLoader.java"

# ------------------------------------------------------------------ part 1
S0 = """To find where a class comes from, call `getClassLoader()` on it. The answer is the class loader that defined it: the object that found the bytes of the class file and made a `Class` from them.

The example of this lesson is a program for a theatre. It has a call sheet, a script, and scenes that come as plugins. The JVM (Java Virtual Machine, the program that runs your compiled code) loads each class of it only when some code needs the class.

The JDK has three class loaders:

| Loader | What it loads | `getClassLoader()` gives |
|---|---|---|
| Bootstrap | `java.base`: `String`, `List` and the other basic classes | `null` |
| Platform | other modules of the JDK, such as `java.sql` | the platform loader |
| App | your class path: your code and each library | the app loader |

A module is a named group of packages. Kotlin adds no loader: `kotlin.Unit` is in a library jar, so the app loader loads it.

Each loader has a parent. The parent of the app loader is the platform loader, and the parent of the platform loader is the bootstrap loader. The default `loadClass` method does three things:

1. It looks for the class in the list of classes that it already loaded.
2. It asks its parent. The parent does the same.
3. If no parent has the class, it looks for the bytes itself.

The name of this is parent-first delegation. `LoaderTour` asked each loader directly on the test Mac (Apple M2 Max, OpenJDK 25.0.5). The app loader found all three classes, and `String` still came from the bootstrap loader. The bootstrap loader found only `String`.

What occurs when a jar contains a false `java.lang.String`? `StrayClassDemo` writes such a file, with a text in it that is not a class. The loader of that folder gave the correct `String`, because a parent had it. It never opened the file. For `theatre.Crown`, no parent had the class, so the loader opened its own false file and failed.

The three loaders of the JDK have one shortcut. They know the module of each package of the JDK, and they go directly to its loader. Not measured on the test Mac. Source: `BuiltinClassLoader` of JDK 25.

Next action: run the box below, and find the row where a loader finds only one class."""
L0 = ("The search for the class LoaderTour. Your code asks the app loader. The app loader asks the platform loader, and the platform loader asks the bootstrap loader. "
      "The two parents answer no. Then the app loader finds the class on the class path, and gives the Class to your code.")
PA0 = [(("Your code", "Code"), "sky"), (("App loader", "App"), "stone"), (("Platform loader", "Platform"), "stone"), (("Bootstrap", "Boot"), "stone")]
R0 = [("call", 0, 1, ("load LoaderTour", "load")), ("call", 1, 2, ("do you have it?", "have it?")), ("call", 2, 3, ("do you have it?", "have it?")),
      ("reply", 3, 2, "no"), ("reply", 2, 1, "no"), ("note", 1, ("finds it on the class path", "on the class path"), "acc"), ("reply", 1, 0, ("the Class", "Class"))]
FIG0 = figure("The app loader looks in your class path only after its two parents say no",
              "The search for one class of your program, from the top to the bottom.",
              sequence(L0, PA0, R0), sequence(L0, PA0, R0, wide=False),
              "The answers are from `LoaderTour` on the test Mac: JDK 25.0.5. The order is the order of the default `loadClass`.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """To load a class is not to run its start-up code. The JVM does three steps with a class, and only the last one runs code that you wrote.

1. Loading finds the bytes and makes a `Class` object from them, with `defineClass`.
2. Linking makes the class ready. It has three parts, and the list below gives them.
3. Initialization runs the static initializer: each static field with a value and each `static {}` block, from the top to the bottom. The compiler puts them in one method with the name `<clinit>`, from "class init".

These are the parts of linking:

- Verification checks the instructions in the class file. No instruction can use a number as a reference.
- Preparation makes the static fields, with the values `0`, `false` or `null`.
- Resolution changes each name in the code, such as "method `fire` in class `Lights`", into a direct link.

The JVM does each step as late as the rules permit. `StepsLogDemo` runs a small puzzle with the log of the JVM on, and the figure shows its result. `new Lazy[3]` loaded `Lazy`, and did no more. The first call of `Lazy.touch()` linked it and initialized it.

These uses initialize a class:

- a new object, or a call of a static method;
- a read or a write of a static field that is not a constant;
- a lookup by name, such as `Class.forName(name)`;
- the initialization of a subclass.

A constant is different. It is a `static final` primitive or `String` with a value that the compiler can calculate. `MAX_CAST = 12` is a constant: the compiler copies the 12 into the class that reads it. In the log, a read of `MAX_CAST` did not even load `Limits`. `Integer CAP = 12` is not a constant, because it calls `Integer.valueOf`. In Kotlin, `const val` is a constant, and a `val` is not.

One more case is easy to get wrong. `Child.parentValue` initialized only `Parent`, the class that has the field.

Late steps also give late errors. `LazyStepsDemo` made a class with a wrong instruction, and `defineClass` accepted it. The `VerifyError` came at the first use. In the same demo, a scene used a class `FogMachine` that was not there. The scene loaded and played. It failed only when a call reached the line with the fog.

Next action: write your answer for each of the eight steps of the puzzle, and then run the box."""
L1 = ("How far four uses take a class. Reading the constant Limits.MAX_CAST does not load the class. new Lazy[3] goes to the end of loading. getDeclaredMethods goes to the end of linking. "
      "Reading Limits.CAP goes through loading and linking to initialization, and the static initializer runs.")
def reach(wide):
    st = [("Loading", "bytes to Class"), ("Linking", "check, prepare"), ("Initialization", "run <clinit>")]
    uses = [("Limits.MAX_CAST", 0, "not loaded"), ("new Lazy[3]", 1, "loaded"), ("getDeclaredMethods()", 2, "linked"), ("Limits.CAP", 3, "your code runs" if wide else "code runs")]
    if wide:
        s, x0, cw = Svg(700, 246, L1), 196, 164
        for i, (a, b) in enumerate(st):
            s.card(x0 + i * (cw + 4), 8, cw - 4, 48, a, "stone", sub=b)
        for i in range(4):
            s.line(x0 + i * (cw + 4) - 4, 64, x0 + i * (cw + 4) - 4, 238, "axis")
        for r, (name, n, end) in enumerate(uses):
            y = 86 + r * 44
            s.text(10, y + 4.5, name, "lbl", "start")
            xe = x0 + n * (cw + 4) - 4
            w = tw(end, "lbl") + 16
            if n == 0:
                s.card(xe + 10, y - 14, w, 28, end, "ghost")
            elif n == 3:
                s.line(x0 - 4, y, xe - w - 12, y, "ln", True); s.card(xe - w - 6, y - 14, w, 28, end, "acc")
            else:
                s.line(x0 - 4, y, xe - w - 12, y, "ln", True); s.card(xe - w - 6, y - 14, w, 28, end, "lilac")
        return s.svg()
    s, x0, cw = Svg(340, 310, L1), 10, 107
    for i, a in enumerate(("Load", "Link", "Initialize")):
        s.card(x0 + i * cw, 6, cw - 4, 36, a, "stone", "lbl sm")
    for i in range(1, 4):
        s.line(x0 + i * cw - 2, 48, x0 + i * cw - 2, 302, "axis")
    for r, (name, n, end) in enumerate(uses):
        y = 66 + r * 64
        s.card(x0, y - 14, tw(name, "lbl sm") + 14, 24, name, "", "lbl sm")
        xe = x0 + n * cw - 2
        w = tw(end, "cap sm") + 14
        yy = y + 28
        if n == 0:
            s.card(x0, yy - 13, w, 26, end, "ghost", "cap sm")
        elif n == 1:
            s.line(x0, yy, xe - w - 8, yy, "ln", True); s.card(xe - w - 4, yy - 13, w, 26, end, "lilac", "cap sm")
        else:
            s.line(x0, yy, xe - w - 10, yy, "ln", True); s.card(xe - w - 4, yy - 13, w, 26, end, "acc" if n == 3 else "lilac", "cap sm")
    return s.svg()
FIG1 = figure("Only the read of `CAP` goes all the way to your start-up code",
              "Four uses of a class, and the last step that each one starts.",
              reach(True), reach(False),
              "From two demos on the test Mac: JDK 25.0.5. In `LazyStepsDemo`, the check of linking failed at `getDeclaredMethods()`. The other three uses are from `StepsLogDemo`.")

# ------------------------------------------------------------------ part 3
S2 = """Put each static field above the line that uses it. The static initializer runs from the top to the bottom, and a field below the current line still has the value 0.

The theatre has a call sheet. It tells each player how many minutes before the show to arrive. The leads come 90 minutes early and the chorus 45. For all other roles, the sheet gives a default of 60, and a setting can change it:

""" + pair(jv("CallSheetDemo", "static final class CallSheet", "getOrDefault") + "\n}", kt("CallSheetDemo", "class KCallSheet", "toInt()") + "\n    }\n}") + """

Ask it about the violin, a role that is not in the map. On the test Mac, for Java and for Kotlin:

```text
CHORUS: 45
VIOLIN: 0
DEFAULT_MINUTES now: 60
```

The violinist arrives when the show starts, and no line threw an exception. Why 0? The figure shows the order. Preparation gave `DEFAULT_MINUTES` the value 0. The next static line made the call sheet, and its constructor copied that 0. Then the last line changed the field to 60, too late for the copy.

The field is `static final`, and your code still saw two values of it. `final` does not protect you here: the static initializer itself can read a field before it writes the field.

Change the line of `DEFAULT_MINUTES` to `= 60`, and the demo prints 60 for the violin. The order is still wrong. But 60 is a constant now, so the compiler copied it into the constructor. So this bug frequently starts on the day when a person changes a constant to a setting.

The correct repair is to move one line. `INSTANCE` must be below each static field that its constructor reads. You do this in the lab.

The same rule is true for two classes. When `A` reads a static field of `B`, then `B` runs its static initializer first, in the middle of the one of `A`.

Next action: run the box below, and then make the bug go away with one wrong repair and one correct repair."""
L2 = ("The static lines of CallSheet in two orders. Wrong: the second line makes the call sheet and reads DEFAULT_MINUTES, which is 0, and the third line sets it to 60. "
      "Correct: the second line sets DEFAULT_MINUTES to 60, and the third line makes the call sheet and reads 60.")
def order(good):
    def draw(s, x, y):
        x += 10                                            # the drawing is 300 units wide, in a box of 320
        s.text(x + 100, y + 12, "static lines", "cap sm mute")
        s.text(x + 272, y + 12, "default", "cap sm mute")
        rows = [("map of the roles", "0", None), ("new CallSheet()", "0", "read"), ("DEFAULT_MINUTES", "60", "write")]
        if good:
            rows = [rows[0], ("DEFAULT_MINUTES", "60", "write"), ("new CallSheet()", "60", "read")]
        for i, (t, v, kind) in enumerate(rows):
            yy = y + 22 + i * 54
            s.card(x, yy, 200, 34, t, "sky")
            s.card(x + 244, yy, 56, 34, v, "acc" if kind == "read" and not good else "lilac" if v == "60" else "stone")
            if i:
                s.line(x + 100, yy - 17, x + 100, yy - 3, "ln", True)
            if kind == "read":
                s.line(x + 241, yy + 17, x + 204, yy + 17, "ln-r", True)
            if kind == "write":
                s.line(x + 203, yy + 17, x + 240, yy + 17, "ln", True)
    return draw
FIG2 = figure("The constructor reads the default one line before the default is set",
              "The value of `DEFAULT_MINUTES` at each static line. A dashed arrow is a read, and a solid arrow is a write.",
              compare(L2, 172, ("Wrong order", order(False)), ("Correct order", order(True))),
              compare(L2, 172, ("Wrong order", order(False)), ("Correct order", order(True)), wide=False),
              "From `CallSheetDemo` (0 minutes) and the solution of the lab (60 minutes) on the test Mac.")

# ------------------------------------------------------------------ part 4
S3 = """Search the log for the first error of a class, and not for the most frequent one. A class that fails in its static initializer stays broken until the program stops.

The theatre has a class that reads the script from a file when it starts:

""" + pair(jv("ScriptFileDemo", "static class Script", "static final String TEXT") + "\n    // load throws IllegalStateException when the file is missing\n}", kt("ScriptFileDemo", "object KScript", "val TEXT") + "\n    // load throws IllegalStateException when the file is missing\n}") + """

`ScriptFileDemo` reads `Script.TEXT` two times with no file. Then it writes the file, and reads a third time. On the test Mac, with JDK 25:

```text
1: java.lang.ExceptionInInitializerError
   cause: java.lang.IllegalStateException: script file missing: hamlet.txt
2: java.lang.NoClassDefFoundError: Could not initialize class ...ScriptFileDemo$Script
   cause: java.lang.ExceptionInInitializerError: Exception java.lang.IllegalStateException:
          script file missing: hamlet.txt [in thread "main"]
the file is there now: true
3: java.lang.NoClassDefFoundError: ...the same as 2
```

The first use got the real cause. The JVM then marked the class as broken. Each later use gets `NoClassDefFoundError`, also with the file in its place. The JVM does not try again.

In a service, this means hundreds of `NoClassDefFoundError` lines, and one `ExceptionInInitializerError` near the start of the log. The cause of line 2 is a help from newer versions: JDK 17.0.21, 21 and 25 printed it, and JDK 11 printed `null`.

The name of the error misleads, because the jar is there. Read the text after the name:

| Error | What it means |
|---|---|
| `ClassNotFoundException` | your code asked for a name, for example with `Class.forName`, and no loader had it |
| `NoClassDefFoundError`, cause `ClassNotFoundException` | the compiler had the class, and now the JVM does not find it: look for a missing jar |
| `NoClassDefFoundError: Could not initialize class` | the class is there, and its static initializer failed before |

The rows 1 and 2 are from `LazyStepsDemo`.

So keep static initializers small: constants and fixed tables. Read files and settings in normal code that runs when the program starts. A failure there is a normal exception, and you can try again.

Next action: run the box below, and find the one line that names the file."""
L3 = ("Three reads of Script.TEXT. The first read starts the static initializer. It throws, because the file is missing, and your code gets ExceptionInInitializerError. "
      "The JVM marks the class as broken. Then the file comes. The second read does not start the static initializer again, and your code gets NoClassDefFoundError.")
PA3 = [("Your code", "sky"), ("JVM", "stone"), (("Static initializer", "<clinit>"), "lilac")]
R3 = [("call", 0, 1, "read Script.TEXT"), ("call", 1, 2, ("run it, one time", "run it")), ("reply", 2, 1, ("throws: no file", "throws")), ("reply", 1, 0, ("ExceptionInInitializerError", "first error")),
      ("note", 1, ("marks the class as broken", "class is broken"), "acc"), ("note", 0, ("writes the file", "writes file"), "sky"), ("call", 0, 1, "read Script.TEXT"), ("reply", 1, 0, ("NoClassDefFoundError", "second error"))]
FIG3 = figure("The file comes back, and the JVM does not run the static initializer again",
              "Two reads of `Script.TEXT`, before and after the file is there.",
              sequence(L3, PA3, R3), sequence(L3, PA3, R3, wide=False),
              "From `ScriptFileDemo` on the test Mac: JDK 25.0.5. The first error is `ExceptionInInitializerError`, and the second is `NoClassDefFoundError`.")

# ------------------------------------------------------------------ part 5
S4 = """When a program stops at the start with no error, look for `Class initialization monitor` in a thread dump. Two static initializers that need each other can wait for ever.

The JVM runs a static initializer in one thread. Each other thread that needs the class waits for the end. This is why a holder class is safe with no `volatile`. It is also a lock that your source does not show.

In the theatre, the number of actors comes from the number of costumes, and the number of costumes comes from the number of actors:

""" + pair(jv("InitDeadlockDemo", "static class Cast", "needs Cast") + "\n}", kt("InitDeadlockDemo", "object KCast", "needs KCast") + "\n}") + """

One thread starts with `Cast`, and another thread starts with `Costumes` at the same time. Each one runs its own static initializer and waits for the other class. On the test Mac:

```text
cast     state=RUNNABLE at workbench.bytecode.l01.InitDeadlockDemo$Cast.<clinit>(InitDeadlockDemo.java:10)
costumes state=RUNNABLE at workbench.bytecode.l01.InitDeadlockDemo$Costumes.<clinit>(InitDeadlockDemo.java:15)
deadlock detector: found nothing
```

Two things hide the problem. The state is `RUNNABLE`, and that looks like a thread at work. And `findDeadlockedThreads()`, the deadlock detector of the JDK, does not know these locks.

`jstack` prints the stack of each thread. It tells the truth one line below the state:

```text
"cast" #22 ... in Object.wait()
   java.lang.Thread.State: RUNNABLE
	at ...InitDeadlockDemo$Cast.<clinit>(InitDeadlockDemo.java:10)
	- waiting on the Class initialization monitor for ...InitDeadlockDemo$Costumes
```

With one thread, the same two classes do not stop. The thread starts `Cast`, then `Costumes`, and there it reads `Cast.ACTORS` again in the middle. It gets 0, as in the part on the order. The demo with one thread printed `ACTORS=0, COUNT=0`, with no error. So a circle is wrong also when it does not stop.

To repair it, break the circle. One of the two values must be a constant, or a parameter of normal code. With `COUNT = 36` as a constant, the demo ended, and printed 36 and 12.

Next action: run the box below, and read the state of the two threads."""
L4 = ("Two threads and two classes. The thread cast starts the static initializer of Cast. The thread costumes starts the one of Costumes. "
      "Then the thread cast needs Costumes and waits, and the thread costumes needs Cast and waits.")
PA4 = [(("Thread cast", "cast"), "mint"), (("Class Cast", "Cast"), "butter"), (("Class Costumes", "Costumes"), "butter"), (("Thread costumes", "costumes"), "mint")]
R4 = [("call", 0, 1, ("runs <clinit>", "runs")), ("call", 3, 2, ("runs <clinit>", "runs")), ("call", 0, 2, ("needs COUNT, and waits", "needs COUNT")), ("call*", 3, 1, ("needs ACTORS, and waits", "needs ACTORS"))]
FIG4 = figure("Each thread runs one class and waits for the class of the other thread",
              "Two threads start at the same time. `cast` and `costumes` are the names of the threads.",
              sequence(L4, PA4, R4), sequence(L4, PA4, R4, wide=False),
              "From `InitDeadlockDemo` and `jstack` on the test Mac: JDK 25.0.5. No arrow comes back.")

# ------------------------------------------------------------------ part 6
S5 = """When a class "cannot be cast to" itself, read the two loader names at the end of the message. The same name with two loaders is two classes.

For the JVM, a class is a pair: its full name, and the loader that defined it. So a loader of your own can define a second copy of a class. A program with plugins does this on purpose. The theatre loads each scene as a plugin, and each plugin gets its own static fields.

Such a loader is child-first. It defines the classes of the plugin itself, and it asks its parent for all other classes:

""" + pair("""@Override
protected Class<?> loadClass(String name, boolean resolve) throws ClassNotFoundException {
    synchronized (getClassLoadingLock(name)) {
        Class<?> c = findLoadedClass(name);                                // 1. this loader has it already
        if (c == null && name.startsWith(prefix)) c = findClass(name);      // 2. the plugin: define it here
        return c != null ? c : super.loadClass(name, resolve);              // 3. all other classes: parent first
    }
}""", """override fun loadClass(name: String, resolve: Boolean): Class<*> =
    synchronized(getClassLoadingLock(name)) {
        var c = findLoadedClass(name)                                       // 1. this loader has it already
        if (c == null && name.startsWith(prefix)) c = findClass(name)       // 2. the plugin: define it here
        c ?: super.loadClass(name, resolve)                                 // 3. all other classes: parent first
    }""") + """

The lock stops two threads that want to define one class at the same time.

`TwoLoadersDemo` loads a class `Counter` with two such loaders. It calls `hit()` two times on an object from `plugin-1`. Then it casts this object to the `Counter` of the app loader. On the test Mac, with the long names cut:

```text
same name: true
c1 == c2: false, c1 == Counter.class: false
hits: plugin-1=2, plugin-2=0, app=0
class ...Counter cannot be cast to class ...Counter
  (...Counter is in unnamed module of loader 'plugin-1' @7fbe847c;
   ...Counter is in unnamed module of loader 'app')
```

One file gave three classes, and each class has its own field `hits`. The number after the `@` changes in each run.

How do two plugins talk to the program, then? They share an interface. The parent defines the interface one time, and the child-first loader must not define it again. The lab does this with `Supplier`: the object from loader `A` is not a `ScenePlugin` of the app, but it is a `Supplier`.

Next action: write the three values of `hits` that you expect, and then run the box."""
I5 = iso("cls-01", "loaders")
FIG5 = figure("One file, two loaders, two classes: an object of one does not pass as the other",
              "Two stage managers work from one drawing. Each one has an own till: the static field `hits`.",
              I5["svg"], I5["phone"],
              "From `TwoLoadersDemo` on the test Mac: JDK 25.0.5. The app loader has a third copy of the class, with `hits` at 0.", legend=I5["legend"])

# ------------------------------------------------------------------ the record
L = {
 "id": "cls-01", "format": 2,
 "title": "Class loading: loaders, delegation, linking and initialization",
 "minutes": 75,
 "goal": "By the end, you can say which loader defines a class, and predict when its static initializer runs. You can also read a `NoClassDefFoundError`, a start that stops for ever, and a class that \"cannot be cast to\" itself.",
 "before": [{"id": "jmm-05", "idea": "A holder class builds its value at the first use, because the JVM initializes each class one time, in one thread."},
            {"id": "conc-06", "idea": "A deadlock is two threads that each wait for a lock of the other."}],
 "warmup": {
  "q": "`Limits` has `static final int MAX_CAST = 12;`, `static final Integer CAP = 12;` and a `static {}` block that prints \"init\". Another class prints `Limits.MAX_CAST`, and then `Limits.CAP`. When does \"init\" come?",
  "options": ["Before the first value, because each use of a class runs its start-up code", "Between the two values", "Never, because the two fields are `static final`", "Two times, one time for each field"],
  "answer": 1,
  "why": "`InitPuzzle` printed nothing at `MAX_CAST`, and `Limits.<clinit>` at `CAP`. The compiler copied the 12 of `MAX_CAST` into the class that reads it. `CAP` is an `Integer`, so its value comes from a call of `Integer.valueOf`. A read of it is a real use of `Limits`. The start-up code runs one time at most."
 },
 "sections": [
  {"h": "Three class loaders, and each one asks its parent first", "body": S0, "figure": FIG0,
   "refs": [{"title": "ClassLoader (Java SE 25 API)", "url": API, "kind": "docs"}, {"title": "BuiltinClassLoader.java of JDK 25", "url": BCL, "kind": "docs"}],
   "try": {"title": "Ask each loader", "minutes": 4,
    "steps": ["Write the loader that you expect for `String`, `java.sql.Connection`, the demo class and `kotlin.Unit`.",
              "Run the command of the box from the `labs` folder. Compare the first four lines with your list.",
              "Read the table. Find the loader that finds only one class.",
              f"Run `{run('StrayClassDemo')}`. Find the line that proves that the false `String` stayed closed."],
    "code": demo("LoaderTour"),
    "expect": "`String` has the bootstrap loader, `java.sql.Connection` the platform loader, and the other two the app loader. In the table, the bootstrap loader finds only `String`. The program had 937 loaded classes, and the Kotlin twin 994: your numbers can be different. `StrayClassDemo` prints `java.lang.String: the String of the JDK`, and then `Incompatible magic value` for the false `Crown`."}},
  {"h": "Loading, linking and initialization: only the last step runs your code", "body": S1, "figure": FIG1,
   "refs": [{"title": "JVM Specification SE 25, chapter 5: Loading, Linking, and Initializing", "url": JVMS, "kind": "docs"},
            {"title": "JLS SE 25, section 12.4.1: When Initialization Occurs", "url": JLS, "kind": "docs"}],
   "try": {"title": "The initialization puzzle", "minutes": 5,
    "steps": ["Read `main` in the code of the box. For each of the eight steps, write the `<clinit>` line that you expect, or \"nothing\".",
              "Run the command of the box, and compare.",
              f"Run `{run('StepsLogDemo')}`. It shows the same eight steps with the log of the JVM.",
              "Change `CAP` to `static final int CAP = 12;` (in Kotlin, `const val CAP = 12`). Run the two commands again."],
    "code": demo("InitPuzzle"),
    "expect": "Step 1 prints only `Parent.<clinit>`. Step 2 prints `Child.<clinit>`, step 4 `Limits.<clinit>`, and step 8 `Lazy.<clinit>`. The other steps print nothing. In the log, step 5 has `load Lazy`, and step 8 has `verify Lazy` and `initialize Lazy`. After the change, step 4 prints nothing, and the log has no line for `Limits`."}},
  {"h": "The static initializer runs from the top to the bottom", "body": S2, "figure": FIG2,
   "try": {"title": "Two repairs for the violinist", "minutes": 4,
    "steps": ["Run the command of the box. Find the role that gets 0 minutes.",
              "Change the value of `DEFAULT_MINUTES` to `60`, with no call (in Kotlin, also add `const`). Run it again.",
              "Put the old value back. Move the line of `INSTANCE` below the line of `DEFAULT_MINUTES`, and run it again.",
              "Say why only one of the two repairs stays correct when the setting comes back."],
    "code": demo("CallSheetDemo"),
    "expect": "`VIOLIN: 0` at first. With the constant, `VIOLIN: 60`, because the compiler copied the value. With the moved line, also `VIOLIN: 60`, and now the setting works too."}},
  {"h": "A static initializer that fails breaks the class for good", "body": S3, "figure": FIG3,
   "try": {"title": "Bring the file back", "minutes": 4,
    "steps": ["Write the result that you expect for the third read, after the file is there.",
              "Run the command of the box. Compare the three answers.",
              f"Run `{run('LazyStepsDemo')}`. Find the two errors for a class that is not there.",
              "For each error of the two runs, say if you look for a jar or for an earlier error."],
    "code": demo("ScriptFileDemo"),
    "expect": "Read 1 gives `ExceptionInInitializerError`. The reads 2 and 3 give `NoClassDefFoundError: Could not initialize class`, also with the file there. `LazyStepsDemo` prints `NoClassDefFoundError` with the cause `ClassNotFoundException` for the fog machine, and `ClassNotFoundException: theatre.Crown` for `Class.forName`."}},
  {"h": "Two static initializers can wait for each other for ever", "body": S4, "figure": FIG4,
   "try": {"title": "Find the hidden lock", "minutes": 5,
    "steps": ["Run the command of the box. Read the state of each thread, and the line of the detector.",
              f"Run `{run('InitDeadlockDemo', 'wait')}`. It prints a `jstack` command and waits for 30 seconds.",
              "Run that `jstack` command in a second terminal. Search for `Class initialization monitor`.",
              "Replace the two lines of `Costumes` with `static final long COUNT = 36;` (in Kotlin, `const val COUNT = 36L`). Run the box again."],
    "code": demo("InitDeadlockDemo"),
    "expect": "The two threads have `state=RUNNABLE` in a `<clinit>`, and the detector `found nothing`. The demo ends only because its threads are daemon threads. In the dump, each thread waits for the class of the other one. After the change, the demo prints `36` and `12`, and the two threads have `state=TERMINATED`."}},
  {"h": "The same class file with two loaders is two classes", "body": S5, "figure": FIG5,
   "refs": [{"title": "Quarkus: Class Loading Reference", "url": "https://quarkus.io/guides/class-loading-reference", "kind": "read"}],
   "try": {"title": "Three counters from one file", "minutes": 4,
    "steps": ["Write the three values of `hits` that you expect after two calls of `hit()`.",
              "Run the command of the box, and compare.",
              "Find the two loader names in the last message.",
              "In `loadClass`, read the first line. Say which class the two loaders share with the app."],
    "code": demo("TwoLoadersDemo"),
    "expect": "`hits: plugin-1=2, plugin-2=0, app=0`. The message names the loaders `'plugin-1'` and `'app'`. The two loaders share each class except `Counter`, because the first line gives all other names to the parent."}}
 ],
 "analogy": "Picture a small theatre. A scene needs a crown. The stage manager does not make one at once. The stage manager asks the props department of the company, and the props department asks the store of the building. These three are the app loader, the platform loader and the bootstrap loader.\n\nA new prop has three steps. A person brings it. The JVM calls that loading. The crew checks it, and gives it an empty place with a label on the props table. The JVM calls that linking.\n\nThen there is one dress rehearsal, and only there the actors work. The JVM calls that initialization.\n\nThe picture breaks in two places. A theatre repeats a bad rehearsal, and the JVM does not. And two crowns from one drawing are equal, but two classes from one file are strangers.",
 "in_your_world": "You meet this in a service that answers each request with `Could not initialize class`. One setting was missing at the start, and a static field read it. The repair is the setting and a new start, not a new jar.\n\nSome programs have more than one class loader: an application server, a tool with live reload, a program with plugins. There, two copies of one library can be in the program at the same time, and a cast between them fails.",
 "mistake": "The usual mistake is to see `NoClassDefFoundError` and look for a missing jar. The text after the name decides. `Could not initialize class` means that the JVM found the class, and that its static initializer failed before.\n\nTo fix it, search for the first `ExceptionInInitializerError` in the log, and read its cause. Then move that work out of the static initializer, into code that runs at the start and can fail with a normal exception.",
 "compare": {
  "title": "When the start-up code runs, in Java and Kotlin",
  "java": {"title": "InitPuzzle.java", "src": jv("InitPuzzle", "static class Limits", "static { System.out.println(\"    Limits") + "\n}\n\n// Limits.MAX_CAST   prints nothing\n// Limits.CAP        prints \"Limits.<clinit>\""},
  "kotlin": {"title": "InitPuzzle.kt", "src": kt("InitPuzzle", "object KLimits", "init {") + "\n}\n\n// KLimits.MAX_CAST   prints nothing\n// KLimits.CAP        prints \"KLimits.<clinit>\""},
  "note": "Kotlin has no `static`. An `object` is a class with one static field, `INSTANCE`, and its `init` blocks are in the static initializer. So the rules of the JVM are the same.\n\nOnly a `const val` is a constant for the caller. A `val` in an `object` has a getter, so a read of it is a real use of the class. This is true also for the plain number 12.\n\nA companion object puts its fields into the outer class. So the Kotlin call sheet of part 3 has the same wrong 0."
 },
 "worked": {
  "title": "From a NoClassDefFoundError back to its cause",
  "steps": [
   {"say": "The theatre program prints this for each request. Is a jar missing? Write your answer before you read on.",
    "code": "java.lang.NoClassDefFoundError: Could not initialize class ...ScriptFileDemo$Script\nCaused by: java.lang.ExceptionInInitializerError: Exception java.lang.IllegalStateException:\n    script file missing: hamlet.txt [in thread \"main\"]", "lang": "text"},
   {"say": "No jar is missing. The text `Could not initialize class` says that the JVM found the class and ran its static initializer before. The cause gives the first failure: a file. Find the line that reads it.",
    "code": jv("ScriptFileDemo", "static class Script", "To be, or not") + "\n    }\n}", "lang": "java", "alt_code": kt("ScriptFileDemo", "object KScript", "To be, or not") + "\n    }\n}", "alt_lang": "kotlin"},
   {"say": "Move the read into a constructor. The program makes one `Scripts` object when it starts. A missing file is now a normal exception, with a clear stack trace, and the program can try again.",
    "code": "final class Scripts {\n    private final String text;\n\n    Scripts(Path file) { text = Script.load(file); }   // normal code, normal exception\n\n    String text() { return text; }\n}", "lang": "java",
    "alt_code": "class Scripts(file: Path) {\n    val text: String = KScript.load(file)              // normal code, normal exception\n}", "alt_lang": "kotlin"},
   {"say": "Is the new class safe? `Script.load` is a static method, so a call of it initializes `Script`, and the old field `TEXT` still reads the file. Move `load` to `Scripts`, and delete `Script`. A class with no static field has no static initializer that can fail.",
    "code": "final class Scripts {\n    private final String text;\n\n    Scripts(Path file) {\n        if (!Files.exists(file)) throw new IllegalStateException(\"script file missing: \" + file);\n        text = \"To be, or not to be\";\n    }\n\n    String text() { return text; }\n}", "lang": "java",
    "alt_code": "class Scripts(file: Path) {\n    val text: String\n\n    init {                                             // this init runs for each object, not for the class\n        check(Files.exists(file)) { \"script file missing: $file\" }\n        text = \"To be, or not to be\"\n    }\n}", "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Repair the call sheet, then load one class two times",
  "minutes": 15,
  "files": ["labs/bytecode/src/main/java/workbench/bytecode/l01/CallSheet.java", "labs/bytecode/src/main/java/workbench/bytecode/l01/IsolatingLoader.java"],
  "run": "./gradlew :bytecode:test --tests 'workbench.bytecode.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. Of 10 tests, 8 fail: one gives 0 and not 60, and seven stop at `UnsupportedOperationException`.",
   "In `CallSheet.java`, move one line, so that the constructor reads the real `DEFAULT_MINUTES`. Change no number.",
   "In `IsolatingLoader.java`, write `findClass`. Read the class file through the parent, and give the bytes to `defineClass`.",
   "Write `loadClass`: the lock, then `findLoadedClass`, then `findClass` for names with the prefix, then the parent for all others.",
   "Run the tests again, until all 10 pass. Then read the test `castAcrossLoadersFails`, and find the two classes of the cast."
  ],
  "hints": [
   "The path of a class file is `name.replace('.', '/') + \".class\"`. `getParent().getResourceAsStream(path)` gives `null` when there is no file: throw `ClassNotFoundException` then.",
   "`LinkageError: attempted duplicate class definition` means that your loader defined one name two times. Call `findLoadedClass` first.",
   "For a name with the prefix, do not call `super.loadClass` first. The parent finds the copy of the app, and the two loaders give the same class."
  ],
  "done_when": "All 10 tests in `ClassLoadingTest` pass."
 },
 "drill": {
  "title": "A child-first loader from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. Write `loadClass(String name, boolean resolve)` for a loader that defines the classes under `prefix` itself, and asks its parent for all others. Then check two things: the lock, and the search for a class that the loader already defined.",
  "answer": {
   "lang": "java",
   "src": "@Override\nprotected Class<?> loadClass(String name, boolean resolve) throws ClassNotFoundException {\n    synchronized (getClassLoadingLock(name)) {\n        Class<?> c = findLoadedClass(name);                    // 1. this loader has it already\n        if (c == null && name.startsWith(prefix)) {\n            c = findClass(name);                               // 2. the plugin: define it here\n        }\n        if (c == null) return super.loadClass(name, resolve);  // 3. all others: parent first\n        if (resolve) resolveClass(c);\n        return c;\n    }\n}",
   "alt": {"lang": "kotlin",
    "src": "override fun loadClass(name: String, resolve: Boolean): Class<*> =\n    synchronized(getClassLoadingLock(name)) {\n        var c = findLoadedClass(name)                           // 1. this loader has it already\n        if (c == null && name.startsWith(prefix)) {\n            c = findClass(name)                                 // 2. the plugin: define it here\n        }\n        if (c == null) return super.loadClass(name, resolve)    // 3. all others: parent first\n        if (resolve) resolveClass(c)\n        c\n    }"}
  }
 },
 "recap": [
  "The JDK has three class loaders: bootstrap, platform and app. Each one asks its parent first, so a jar cannot replace a class of the JDK.",
  "Loading, linking and initialization are three steps, and each one comes late. Only initialization runs your code, and a read of a constant does not start it.",
  "The static initializer runs from the top to the bottom. A field below the current line still has the value 0.",
  "A failure in the static initializer breaks the class until the program stops. Look for the first error, `ExceptionInInitializerError`.",
  "Two static initializers that need each other can stop two threads. The threads look `RUNNABLE`, and only a thread dump shows the lock.",
  "A class is its name and its loader. One file with two loaders gives two classes, and a cast between them fails."
 ],
 "quiz": [
  {"q": "`Parent` has `static int seats = 290;` and prints \"Parent\" in a `static {}` block. `Child extends Parent` prints \"Child\" in its own block. A new JVM reads `Child.seats`. What comes out?",
   "options": ["\"Parent\", and then \"Child\"", "Only \"Child\", because the code names `Child`", "Only \"Parent\"", "Nothing, because `seats` is static"], "answer": 2,
   "why": "A read of a static field initializes the class that declares the field. That is `Parent`, also when the code says `Child.seats`. `InitPuzzle` showed this in its first step. `new Child()` initializes the two of them, the parent first."},
  {"q": "Since the start, each request of a service logs `NoClassDefFoundError: Could not initialize class theatre.SeatPlan`. What do you look for first?",
   "options": ["A jar with `SeatPlan` that is missing from the class path", "The first `ExceptionInInitializerError`, and its cause", "A second copy of `SeatPlan` in another jar", "A loader that does not ask its parent first"], "answer": 1,
   "why": "The JVM found the class, and its static initializer failed one time. Each later use gets this error. The first error has the real cause. A missing jar gives a `NoClassDefFoundError` with the cause `ClassNotFoundException`."},
  {"q": "A test of a plugin fails: `class theatre.Scene cannot be cast to class theatre.Scene`, with the loaders `'plugin-1'` and `'app'`. What is the repair?",
   "options": ["Compile the two sides again with one version of `Scene`", "Start the JVM again, because its list of classes is broken", "Give `Scene` a constructor with no parameter", "Let the parent define a shared interface, and cast to that"], "answer": 3,
   "why": "Two loaders defined `Scene`, so there are two classes. A new compile changes nothing, because the bytes were never the problem. When only the parent defines the interface, the two sides use the same one."},
  {"q": "At the start, two threads of a service do not continue. They are `RUNNABLE` in a `<clinit>`, and `findDeadlockedThreads()` gives `null`. What is the probable cause?",
   "options": ["Two static initializers that need each other", "A loop that uses the CPU, because the threads are `RUNNABLE`", "Two threads in one `synchronized` method", "A long pause of the garbage collector"], "answer": 0,
   "why": "A thread that waits for the initialization of a class shows `RUNNABLE`, and the detector of the JDK does not see this lock. `jstack` shows `waiting on the Class initialization monitor for` the other class."},
  {"q": "A holder idiom has `static final Table INSTANCE = new Table();` in a nested class `Holder`. Why does the JVM not build the table when the outer class starts?",
   "options": ["Another class loader loads each nested class", "`Holder` is its own class, and nothing uses it before `instance()` reads the field", "The JIT compiler removes static fields that no code uses", "The JVM sets each `static final` field at its first read"], "answer": 1,
   "why": "A nested class has its own static initializer. The start of the outer class does not touch it. The first read of `Holder.INSTANCE` is a use of `Holder`, so the JVM initializes it then, one time and in one thread.",
   "from": "jmm-05"}
 ],
 "flashcards": [
  {"front": "Which loader defines `java.lang.String`, and how do you see it?", "back": "The bootstrap loader. `String.class.getClassLoader()` gives `null`."},
  {"front": "In what order does the default `loadClass` search?", "back": "The classes that it already loaded, then its parent, then its own `findClass`."},
  {"front": "Does a read of `static final int MAX = 12;` initialize its class?", "back": "No. It is a constant, and the compiler copied the 12 into the caller. `static final Integer MAX = 12;` is not a constant."},
  {"front": "A static initializer throws. What do the first use and the later uses get?", "back": "The first use: `ExceptionInInitializerError`. Each later use: `NoClassDefFoundError: Could not initialize class`. The JVM does not try again."},
  {"front": "How do you see a deadlock of two static initializers?", "back": "In a thread dump: `RUNNABLE`, and `waiting on the Class initialization monitor for ...`. The deadlock detector finds nothing."},
  {"front": "Why can a `static final` field have the value 0 for a constructor?", "back": "The constructor runs in the static initializer, above the line that sets the field."},
  {"front": "Two loaders define `theatre.Scene` from the same bytes. Is it one class?", "back": "No. A class is its name and its defining loader. A cast between the two fails."}
 ],
 "terms": [
  {"term": "Class loader", "plain": "An object that finds the bytes of a class and makes a `Class` from them. The JDK has three."},
  {"term": "Parent-first delegation", "plain": "A loader asks its parent for a class before it looks for the bytes itself."},
  {"term": "Defining loader", "plain": "The loader that made the class with `defineClass`. It is a part of the identity of the class."},
  {"term": "Linking", "plain": "The second step: check the instructions, make the static fields, and connect the names."},
  {"term": "Initialization", "plain": "The last step: the JVM runs the static initializer, one time."},
  {"term": "<clinit>", "plain": "The method with all static start-up code of a class. The compiler makes it."},
  {"term": "Constant", "plain": "A `static final` primitive or `String` that the compiler can calculate. The compiler copies it into each class that reads it."},
  {"term": "Child-first loader", "plain": "A loader that defines some classes itself before it asks its parent. Plugins use it."}
 ],
 "explain_back": {
  "prompt": "A person on your team sees `NoClassDefFoundError: Could not initialize class CallSheet`, and wants to add `call-sheet.jar` to the class path. Explain what the error says, how you find the cause, and how you prevent it.",
  "answer": "The JVM found `CallSheet`, so a jar does not help. Its static initializer ran one time and threw an exception. The JVM marked the class as broken, and each later use gets this error. I look for the first `ExceptionInInitializerError` in the log, or I read the cause of this error. Then I move the work that failed, such as a file or a setting, into normal code that runs at the start. There it fails with a normal exception, and the program can try again."
 },
 "deeper": {
  "minutes": 8,
  "body": "Two demos show two more rules.\n\nA loader stays in memory while any object of its classes is in use. `PluginLeakDemo` loads a plugin with 10 MB in a static field, and then lets go of it. The loader was gone after the garbage collection.\n\nThen the demo puts one object of the plugin into a static list of the program. The loader was still in memory after 10 collections, with its 10 MB. After `REGISTRY.clear()`, it went. So a plugin that puts an object into a list of the program must take it out again.\n\nAn interface has its own rule for initialization. `InterfaceInitDemo` makes an object of a class with two interfaces. The interface with a default method was initialized, before the class. The interface with no default method was not. It waited for the first read of its field.\n\n```bash\n" + run("PluginLeakDemo") + "\n" + run("InterfaceInitDemo") + "\n```\n\nEach demo has a Kotlin twin with the same result: add `Kt` to the name of the class."
 },
 "sources": [
  {"title": "JVM Specification SE 25, chapter 5: Loading, Linking, and Initializing", "url": JVMS},
  {"title": "JLS SE 25, section 12.4: Initialization of Classes and Interfaces", "url": JLS},
  {"title": "ClassLoader (Java SE 25 API)", "url": API},
  {"title": "BuiltinClassLoader.java of JDK 25: the search of the app loader and the platform loader", "url": BCL},
  {"title": "Quarkus: Class Loading Reference", "url": "https://quarkus.io/guides/class-loading-reference"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/cls01_stage.py)
from cls01_stage import STAGE
L["stage"] = STAGE
save(L, 5.9)
