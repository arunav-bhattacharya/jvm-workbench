"""Lesson boot-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/boot-02.py

Each result in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21; the counts also with OpenJDK 21.0.13 and 27.0.1). The runs, the sources and the choice of
each figure are in brief/retrofit/boot-02.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, tw

UNIT = "l02"
SRC = "labs/startup/src"
P = f"java/workbench/startup/{UNIT}/demo"
K = f"kotlin/workbench/startup/{UNIT}/demo"
read = lambda p: (ROOT / p).read_text()
run = lambda cls, args="": f"./gradlew -q :startup:demo -Pmain=workbench.startup.{UNIT}.demo.{cls}{' -Pargs=' + args if args else ''} --offline"
def demo(name, args=""):
    """A Java demo Foo.java and its Kotlin twin Foo.kt (class FooKt), read from the lab files."""
    d = {"lang": "java", "title": f"{name}.java", "src": read(f"{SRC}/demo/{P}/{name}.java"), "run": run(name, args), "file": f"{SRC}/demo/{P}/{name}.java"}
    d["alt"] = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{SRC}/demo/{K}/{name}.kt"), "run": run(name + "Kt", args), "file": f"{SRC}/demo/{K}/{name}.kt"}
    return d
def bash(*lines): return {"lang": "bash", "title": "terminal", "src": "\n".join(lines), "run": ""}
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

MAN = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/java.base/share/man/java.md"
MAN27 = "https://raw.githubusercontent.com/openjdk/jdk/master/src/java.base/share/man/java.md"
JEP = lambda n: f"https://openjdk.org/jeps/{n}"
FIX = "https://github.com/openjdk/jdk/commit/b41ba3a496b59c8058067a49617f798606f0a51c"
QK = "https://raw.githubusercontent.com/quarkusio/quarkus/3.40.1.1/docs/src/main/asciidoc/aot.adoc"
NT = chr(10)

# ------------------------------------------------------------------ part 1
S0 = """Keep the archive of the JDK on. It is on by default, and it gives the JVM hundreds of classes that are ready to use.

The archive is one file, `classes.jsa`, in the folder `lib/server` of the JDK. It holds about 1,500 classes of the JDK in the form that the JVM uses in memory. This is class data sharing, or CDS. Each JDK since version 12 has this file.

At the start, the JVM maps the file into its memory. The operating system then reads each page of the file at its first use. So the JVM does not look for these classes, and does not parse them.

`java -version` shows how much this is. On the test Mac with JDK 25, it loads 383 classes, and all 383 come from the archive. With `-Xshare:off`, it loads 398 classes and parses each one. The number is higher because the archive also holds small classes that the JVM must then make itself.

In the lesson on slow starts, the archive saved about 35 ms for the parcel service.

Does an archive also run your static code? No. Four steps make a class ready, and one step makes it fast:

1. Find the bytes of the class.
2. Parse them into the form of the JVM.
3. Verify them, if the JVM does not trust the class.
4. Run the static code, at the first active use.
5. Compile the hot methods to machine code, much later.

A CDS archive saves the steps 1 to 3 for the classes in it. The steps 4 and 5 happen in each start. So a static table that takes 200 ms still takes 200 ms with an archive. We ran `InitOrderDemo` with and without an archive, and its static code ran in the same order.

The JDK has more than one file in this folder. The JVM takes the one that fits its settings, for example the form of its object pointers.

The archive of the JDK has only classes of the JDK. Your own classes still come from the JAR, and go through all the steps.

Next action: run the box below, and see how many classes your JDK takes from the archive."""
SAVED = ("in the archive", "saved by the archive")
ST0 = [(("find, parse", "find and parse it"), SAVED, "butter"), (("verify", "verify it"), SAVED, "butter"),
       (("static code", "run its static code"), "at each start", "acc"), (("compile", "compile hot methods"), "at each start", "stone")]
L0 = "The five steps of a class. Find the bytes, parse them and verify them: the archive already has the result. Run the static code and compile the hot methods: these happen at each start."
FIG0 = figure("The archive saves the first steps, and your static code still runs",
              "The steps of one class, from its bytes to fast code.",
              flow(L0, ST0), flow(L0, ST0, wide=False),
              "The log of the JVM shows it: no class of the archive has a line for verification, and each one still runs its static code.")

# ------------------------------------------------------------------ part 2
S1 = """Put your own classes into an archive too. It takes one more run of your program, and no change of the code.

This is AppCDS, application class data sharing. It is in OpenJDK since version 10, so it also works on JDK 21. One run writes the archive at its end, and each later start uses it:

```bash
java -XX:ArchiveClassesAtExit=app.jsa -cp service.jar Main     # the training run
java -XX:SharedArchiveFile=app.jsa -cp service.jar Main        # each start after that
```

`ArchiveLadder` packs a small program into a JAR, and starts it with four setups. It counts the classes of each start:

```text
setup                  loaded  from archive
no sharing                895             0
default CDS               883           857
AppCDS (dynamic)          814           813
AOT cache                 945           945
```

With the archive of the JDK, 26 classes did not come from it. Some are classes of the program, and most of the others are made for lambdas. With AppCDS, one class is left. The fourth line is for the next part.

The archive of this demo has only 229,376 bytes. It holds what the archive of the JDK does not have, and the JVM uses the two files together.

`ServiceArchiveDemo` does the same for the parcel service, and measures the time to the first answer. The figure shows the middle values of one run. In six runs, the order of the four setups was always the same. The slowest run, with much other work on the Mac, went from 329 ms down to 167 ms.

The rules for the file are strict. The class path must contain JAR files. With a folder of class files, the JVM stops at the end of the training run and says `Cannot have non-empty directory in paths`. The JARs must also be the same, and in the same order.

There is also a flag that does all this in one command, from JDK 19: `-XX:+AutoCreateSharedArchive`. It writes the archive at the end of the first run. That is good on your own computer. It is bad for a server that starts from a disk it cannot write to.

Next action: run the box below, and compare the counts of the four setups."""

# ------------------------------------------------------------------ part 3 (the video is at this index)
S2 = """On JDK 25, make an AOT cache in place of an AppCDS archive. AOT means ahead of time. The cache holds more finished work, and it takes the same two commands:

```bash
java -XX:AOTCacheOutput=app.aot -cp service.jar Main     # training and assembly
java -XX:AOTCache=app.aot -cp service.jar Main           # each start after that
```

The work has three phases. In the training, your program runs, and the JVM writes down what it loads and links. In the assembly, a second JVM makes the cache from these notes. Your program does not run in this phase. In production, each start maps the cache.

The first command does two phases. At the end of the training, the log says `Launching child process` and then `AOTCache creation is complete`.

What is in the cache that an AppCDS archive does not have?

- Linked classes. A class file names the methods that it calls. Linking replaces each name with a pointer, and normally this happens at the first call.
- Lambdas. Without the cache, the JVM makes a class for each lambda at its first use.
- Profiles, from JDK 25. They tell the JIT compiler which methods are hot, so it can start earlier.

Look at the last table again. With the cache, the JVM loaded 945 classes, more than in each other setup. It loads all classes of the cache before `main` runs. Even the lambdas of the demo are in the list.

Project Leyden makes this, one step for each version of the JDK:

| JDK | New |
|---|---|
| 24 | the AOT cache, in two commands (JEP 483) |
| 25 | one command for the cache (JEP 514), and profiles (JEP 515) |
| 26 | a cache that also works with ZGC (JEP 516) |
| later | machine code in the cache (JEP 544, not in a release yet) |

The lines for JDK 24 and 26 are from the JEPs, and not from a run on the test Mac.

You do not need to change your code. The cache does not know classes from a class loader of your own. These load in the normal way.

Next action: run the box below, and find the two phases in the log."""
ST2 = [(("training", "training"), ("runs main", "your program runs"), "sky"), (("notes", "notes"), ("a file", "a file: app.aot.config"), "lilac"), (("assembly", "assembly"), ("new JVM", "a second JVM"), "stone"),
       (("the cache", "the cache"), "app.aot", "acc"), (("each start", "each start"), ("maps it", "maps the cache"), "sky")]
L2 = "The way to an AOT cache. In the training, your program runs. It leaves notes in a file. In the assembly, a second JVM makes the cache app.aot from the notes. Each later start maps the cache."
FIG2 = figure("One training run makes a cache for each later start",
              "The three phases of the AOT cache, and the two files between them.",
              flow(L2, ST2), flow(L2, ST2, wide=False),
              "With `-XX:AOTCacheOutput`, the JVM deletes the notes when the cache is ready. The form with two commands keeps them.")

# ------------------------------------------------------------------ part 4
S3 = """Make the training run look like real work. Send the requests that your users send, and not only a start and a stop.

The cache knows only what the training used. The lesson on slow starts showed why this matters: the first request loads 235 more classes. A training with no request does not see them.

`TrainingDemo` makes two caches for the parcel service. The first training starts the service and stops it. The second one also sends two requests. Then the demo measures the first request of each new start.

The figure shows the middle values of one run. In six runs, the second cache made the first request 18 to 39 ms shorter. The first cache changed little: 1 to 6 ms shorter in five runs, and 14 ms longer in one.

So a training with only a start does almost nothing for the first user.

How do you train a service that never ends? Stop it in the normal way. The JVM writes the cache at its exit, and an exit by `SIGTERM` is enough. This is the signal that a server gets when somebody stops it. `kill -9` ends the process with no chance to write. From JDK 26, a command writes the cache while the service runs: `jcmd <pid> AOT.end_recording`.

A good training has these properties:

- It uses each kind of request that is important at the start.
- It uses the same JARs, in the same order, as production.
- It talks to test systems, and not to the real database or the real depot.
- It runs in the build, and not on the server.

What happens with a path that the training never used? Nothing bad. Its classes load from the JAR, as without a cache. The program is correct, and only this path is slower at first.

A framework can do this for you. Quarkus 3.40 trains the cache with your integration tests. These tests start the full program and send it requests. (Not measured on the test Mac. Source: the AOT guide of Quarkus.)

Next action: run the box below, and compare the first request of the two caches."""

# ------------------------------------------------------------------ part 5
S4 = """Make a new cache for each new JAR, in the same build step. An old cache is slow in the good case. In the bad case it runs your old code.

The JVM compares each JAR with the notes in the cache: the size of the file, and its time. `StaleCacheDemo` makes an archive for a program that prints `version ONE`. Then it builds a new JAR, and starts it with the old archive:

```text
archive   JAR                                    the program prints     classes from an archive
AppCDS    the same JAR                           version ONE            469
AppCDS    a new JAR, another size                version TWO, with a fix 532
AppCDS    a new JAR, the same size and time      version ONE            469
AOT       the same JAR                           version ONE            820
AOT       a new JAR, another size                version TWO, with a fix 0
AOT       a new JAR, the same size and time      version ONE            820
```

Look at the last line. The new JAR has new code, and the JVM ran the old code. It printed no warning. JDK 21, 25 and 27 all did this.

Can that happen in real work? Yes. Many build tools give each file one fixed time, so that two builds give equal bytes. The size is then the only difference. A fix that changes one number in the code can keep the size of the JAR.

The second case is not dangerous, but it is slow. The JVM sees that the JAR changed, and does not use the archive. Here the two kinds are different. With AppCDS, the JVM keeps the archive of the JDK below, so 532 classes still come from an archive. With the AOT cache, nothing is left: 0 classes. The start is then slower than with no flag at all.

Some versions do not refuse the cache for a changed JAR at all: JDK 25.0.0 to 25.0.3, and 26.0.0 to 26.0.1. The fix is in 25.0.4 and 26.0.2. (Not measured on the test Mac. Source: the commit for the bug JDK-8377932.) So use one of these or a later one.

Next action: find the step of your build that makes the archive, and make sure that it runs after each new JAR."""

# ------------------------------------------------------------------ part 6
S5 = """Let your build prove that the cache works. The JVM says only a short warning when it does not use the cache, and the program runs on.

An AOT cache fits one JDK, one operating system, and one set of flags. `CacheFitDemo` makes one cache with the default flags. Then it starts the same program in ten ways:

| The start | Classes from the cache |
|---|---|
| the same as in training | 945 |
| `-XX:+UseSerialGC` | 945 |
| one more JAR at the end of the class path | 945 |
| the same JAR in another folder | 945 |
| `-XX:+UseZGC` | 0 |
| `-Xmx40g`, a heap of more than 32 GB | 0 |
| one more JAR at the front of the class path | 0 |
| `--add-modules jdk.compiler` | 0 |
| a debugger | 0 |
| a wrong file name | 0 |

There is no small loss in this table. A start has all 945 classes or none. JDK 27 gave the same pattern.

ZGC and a large heap use another form of object pointer, so the cache does not fit. The way out is simple: train with the same garbage collector and the same heap as in production. With a training under ZGC, the demo had its classes again under ZGC.

The JDK must be the same build too. We made a cache with one JDK 25.0.5 and started it with a JDK 25.0.5 from another company. The JVM refused it.

Two flags help you to check:

- `-Xlog:aot` prints `Opened AOT cache app.aot` when it works, and the reason when it does not.
- `-XX:AOTMode=on` stops the JVM with `Unable to use AOT cache.` when it cannot use the cache. JDK 27 also has the name `-XX:AOTMode=required`.

Use the second flag in your build, and not in production. In production, someone can add a monitoring agent that does not fit the cache. With the default mode, the service then starts slower. With `on`, it does not start.

Next action: add one start with `-XX:AOTMode=on` to the build of a service that uses a cache."""

# ------------------------------------------------------------------ the figures with numbers, and the compare of part 5
R1 = [("no archive", 149, "149 ms", "stone"), ("archive of the JDK", 110, "110 ms", "stone"), ("AppCDS", 92, "92 ms", "stone"), ("AOT cache", 82, "82 ms", "stone")]
L1 = "Time to the first answer with four setups. No archive: 149 ms. The archive of the JDK: 110 ms. AppCDS: 92 ms. AOT cache: 82 ms."
FIG1 = figure("With your own classes in the archive, the first answer comes sooner",
              "The middle value of 15 starts of the parcel service, from the launch to the first answer, in milliseconds.",
              bars(R1, R1[0][1], L1, 2), bars(R1, R1[0][1], L1, 2, wide=False),
              "From `ServiceArchiveDemo` on the test Mac, JDK 25.0.5, with other work on the Mac. Your numbers will be different.")
R3 = [("no cache", 44.5, "44.5 ms", "stone"), ("trained: start and stop", 43.7, "43.7 ms", "stone"), ("trained: with requests", 26.3, "26.3 ms", "stone")]
L3 = "Time of the first request. No cache: 44.5 ms. A cache from a start and a stop: 43.7 ms. A cache from a training with requests: 26.3 ms."
FIG3 = figure("Only a training with requests helps the first request",
              "The middle time of the first request after a start, in milliseconds.",
              bars(R3, R3[0][1], L3, 2), bars(R3, R3[0][1], L3, 2, wide=False),
              "From `TrainingDemo` on the test Mac, JDK 25.0.5: 15 starts each, with other work on the Mac.")

def places(aot):
    """One start after a refused file: where the JVM gets its classes from."""
    def draw(s, x, y):
        s.card(x + 100, y + 2, 120, 36, "the JVM", "sky")
        for dx, name, hue in ((0, "AOT cache" if aot else "AppCDS", "stone"), (105, "JDK archive", "butter"), (221, "files", "lilac")):
            s.card(x + dx, y + 96, 110 if dx == 105 else 99, 38, name, hue)
        s.text(x + 50, y + 160, "refused", "cap")
        if aot:
            s.text(x + 160, y + 160, "not used", "cap")
            s.text(x + 270, y + 160, "all classes", "cap")
        else:
            s.line(x + 160, y + 42, x + 160, y + 90, "ln", True)
            s.card(x + 103, y + 141, 114, 28, "532 classes", "acc")
            s.text(x + 270, y + 160, "the others", "cap")
        s.line(x + 190, y + 42, x + 256, y + 90, "ln", True)
    return draw
L4 = "A start with a file that does not fit its JAR. With AppCDS, the JVM refuses the file, and an arrow still goes to the archive of the JDK, for 532 classes. The other classes come from class files. With an AOT cache, the JVM refuses the cache, and no arrow goes to the archive of the JDK. All classes come from class files."
A4, B4 = ("A refused AppCDS file", places(False)), ("A refused AOT cache", places(True))
FIG4 = figure("A refused AOT cache takes the archive of the JDK away too",
              "Where the classes come from after the JVM refused a file.",
              compare(L4, 172, A4, B4), compare(L4, 172, A4, B4, wide=False),
              "From `StaleCacheDemo` on the test Mac, JDK 25.0.5, with a new JAR of another size.")

# ------------------------------------------------------------------ the record
L = {
 "id": "boot-02", "format": 2, "title": "Class data sharing and Project Leyden's AOT cache", "minutes": 70,
 "goal": "You can make an AppCDS archive on JDK 21 and an AOT cache on JDK 25. You can prove from the log that the JVM uses them. You also know what makes a cache slow, useless or wrong.",
 "before": [
  {"id": "boot-01", "idea": "A start loads hundreds of classes, and most of them come from the archive of the JDK."},
  {"id": "cls-01", "idea": "A class goes through loading, linking and initialization before its first use."},
  {"id": "cls-03", "idea": "A lambda gets its class at run time, from an `invokedynamic` instruction."}
 ],
 "warmup": {
  "q": "You fix a bug and build a new JAR. Its size changes. You start it on JDK 25.0.5 with the AOT cache from the old JAR. What happens?",
  "options": ["It runs the fixed code, with the full help of the cache", "It runs the old code, from the cache", "It runs the fixed code, and no class comes from an archive", "It does not start, because the cache does not fit"],
  "answer": 2,
  "why": "The JVM sees that the JAR changed, and refuses the cache. In our run, 0 classes came from an archive, because the archive of the JDK was also not in use. If the size and the time of the JAR are the same, it is worse: then the old code runs. The fifth part shows both cases."
 },
 "sections": [
  {"h": "The archive every JDK already ships", "body": S0, "figure": FIG0,
   "refs": [{"title": "The java command (JDK 25): class data sharing", "url": MAN, "kind": "docs"}, {"title": "JEP 341: Default CDS Archives", "url": JEP(341), "kind": "read"}],
   "try": {"title": "Look into the archive of your JDK", "minutes": 3, "steps": [
     "Run the first two commands. They find your JDK, and list its archives.",
     "Guess: does `-Xshare:off` make the number of classes larger or smaller?",
     "Run the next two commands, and compare the two numbers.",
     "Run the last command. It shows the file that the JVM opened."],
    "code": bash("JDK=$(java -XshowSettings:properties -version 2>&1 | awk '/java.home/ {print $3}')", "ls -l \"$JDK\"/lib/server/*.jsa",
                 "java -Xlog:class+load -version 2>&1 | grep -c 'shared objects file'", "java -Xshare:off -Xlog:class+load -version 2>&1 | grep -c 'source:'", "java -Xlog:cds -version 2>&1 | grep -i opened"),
    "expect": "On the test Mac with JDK 25 (Homebrew): four files, and `classes.jsa` has 15,646,720 bytes. Then 383, then 398, and a line that ends with `lib/server/classes.jsa.` JDK 21 gave two files, 394 and 430. Another build of the JDK gives other numbers."}},
  {"h": "AppCDS puts your own classes in the archive", "body": S1, "figure": FIG1,
   "refs": [{"title": "JEP 350: Dynamic CDS Archives", "url": JEP(350), "kind": "read"}],
   "try": {"title": "Count the classes of four setups", "minutes": 4, "steps": [
     "Read the method `run` of the demo. It starts a JVM and keeps the lines of its log.",
     "Guess the last column of the line for AppCDS.",
     "Run the demo two times. Which columns stay the same?",
     "Run `" + run("ServiceArchiveDemo") + "` for the times of the figure. It takes about 20 seconds."],
    "code": demo("ArchiveLadder"),
    "expect": "The counts are the same in each run: 895 and 0, 883 and 857, 814 and 813, 945 and 945. The column `wall ms` changes a lot, because it is one start for each setup. JDK 21 has no AOT cache, and gave 845 and 0, 811 and 778, 746 and 744. The Kotlin twin has 952 classes in its cache."}},
  {"h": "Leyden's AOT cache: train, assemble, then run", "body": S2, "figure": FIG2,
   "refs": [{"title": "JEP 483: Ahead-of-Time Class Loading & Linking", "url": JEP(483), "kind": "read"}, {"title": "JEP 514: Ahead-of-Time Command-Line Ergonomics", "url": JEP(514), "kind": "read"}, {"title": "JEP 515: Ahead-of-Time Method Profiling", "url": JEP(515), "kind": "read"}],
   "try": {"title": "Make an AOT cache by hand", "minutes": 4, "steps": [
     "Run the box of the last part first, because it makes `app.jar`. Then open the folder `labs/startup/build/boot02`.",
     "Run the first command. Find the line of the child process, and the size of the cache.",
     "Run the second command, and look for `Opened AOT cache`.",
     "The third command names a file that does not exist. Guess the number, then run it."],
    "code": bash("java -XX:AOTCacheOutput=hand.aot -cp app.jar workbench.startup.l02.demo.ArchiveLadder --work",
                 "java -XX:AOTCache=hand.aot -Xlog:aot -cp app.jar workbench.startup.l02.demo.ArchiveLadder --work | grep Opened",
                 "java -XX:AOTCache=nope.aot -Xlog:class+load -cp app.jar workbench.startup.l02.demo.ArchiveLadder --work | grep -c 'shared objects file'"),
    "expect": "The first command prints `Temporary AOTConfiguration recorded: hand.aot.config`, then `Launching child process ... to assemble AOT cache hand.aot`, and `AOTCache creation is complete: hand.aot 10928128 bytes`. The second prints `Opened AOT cache hand.aot.` The third prints 0. The program runs, and it does not even have the archive of the JDK."}},
  {"h": "Train with real work", "body": S3, "figure": FIG3,
   "refs": [{"title": "Quarkus 3.40 guide: AOT and AppCDS", "url": QK, "kind": "docs"}],
   "try": {"title": "Train one service in two ways", "minutes": 4, "steps": [
     "Read `train` in `ServiceArchiveDemo`. Find the line that stops the service.",
     "Guess which column changes most with a training that sends requests.",
     "Run the demo. It takes about 20 seconds.",
     "Run it again when your computer is quiet, and compare the middle values."],
    "code": demo("TrainingDemo"),
    "expect": "Two columns for each line. The last column is the first request alone. In our six runs, it was 45 to 86 ms with no cache. A training with only a start gave 44 to 82 ms, and a training with requests 26 to 47 ms. All values change with the other work on your computer."}},
  {"h": "A new JAR needs a new cache", "body": S4, "figure": FIG4,
   "refs": [{"title": "The fix for JDK-8377932: AOT cache is not rejected when JAR file has changed", "url": FIX, "kind": "read"}],
   "try": {"title": "Run new code with an old cache", "minutes": 4, "steps": [
     "Read `build` in the demo. It gives each JAR the same time.",
     "`version ONE` and `version TWO` have the same number of letters. Guess what the third start prints.",
     "Run the demo, and look at the last column for the second start of each archive.",
     "Change one letter of `version TWO` in the demo, and run it again. Which code runs now?"],
    "code": demo("StaleCacheDemo"),
    "expect": "The table of the text. After your change of a letter, the third start still prints `version ONE`, because the size did not change. JDK 21 gives the lines for AppCDS only, with 496, 559 and 496 classes. JDK 27 gives the same pattern with 467, 542 and 467, then 662, 0 and 662."}},
  {"h": "A cache fits one JDK and one set of flags", "body": S5,
   "no_figure": "ten starts with the same property: a table shows them best",
   "refs": [{"title": "The java command (JDK 25): the modes of -XX:AOTMode", "url": MAN, "kind": "docs"}, {"title": "JEP 516: Ahead-of-Time Object Caching with Any GC", "url": JEP(516), "kind": "read"}],
   "try": {"title": "Ten starts with one cache", "minutes": 4, "steps": [
     "Read the rows in the demo. Mark each one that you use in production.",
     "Run it, and compare with the table.",
     "Look at the last two lines. They use a second cache, from a training with ZGC.",
     "Run the Kotlin twin. Why does its line for another folder have 0 classes?"],
    "code": demo("CacheFitDemo"),
    "expect": "The table of the text, and then `trained and started with ZGC` with 814 classes, and `trained with ZGC, started without` with 0. The Kotlin twin has 952 classes. It has two JARs, its own and `kotlin-stdlib`, and only the first one moved to another folder. Then the JVM refuses the cache."}}
 ],
 "analogy": "Think of a corner shop. Each morning, somebody opens boxes and fills the shelves. Then the owner has an idea. In the evening, the full shelves go into the back room, and in the morning they come out again. That is an archive.\n\nThe archive of the JDK is the set of shelves that came with the shop. AppCDS adds shelves with your own goods. The AOT cache also keeps a note: which shelves were in use, and which way is quick.\n\nHere the picture breaks. An owner sees at once that the goods on the shelf are old. The JVM looks only at the size and the time of the JAR. If both are the same, it sells the old goods.",
 "in_your_world": "You meet this in a build file or in the start script of a service. Search for `SharedArchiveFile`, `AOTCache` and `Xshare`. Then start the service one time with `-Xlog:aot` or `-Xlog:cds`, and look for `Opened`. Many teams have the flag and a file that the JVM refused months ago.\n\nIt is also a question for the day when somebody adds a monitoring agent or changes the garbage collector. Then train again, and look at the log again.",
 "mistake": "The usual mistake is to make the cache one time by hand, and to copy it to each new version. The first version is fast. The next JAR has another size, so the JVM refuses the cache, and the start is slower than with no cache. Nobody sees it, because the service runs.\n\nThe fix has two lines in the build. One makes the cache from the new JAR. The other starts the program with `-XX:AOTMode=on`, and the build stops when the cache does not fit.",
 "compare": {
  "title": "A training run in Java and in Kotlin",
  "java": {"title": "ServiceArchiveDemo.java", "src": textwrap.dedent(re.search(r"    /\*\* The training run.*?\n    }\n", read(f"{SRC}/demo/{P}/ServiceArchiveDemo.java"), re.S).group(0)).strip()},
  "kotlin": {"title": "ServiceArchiveDemo.kt", "src": re.search(r"/\*\* The training run.*?\n}\n", read(f"{SRC}/demo/{K}/ServiceArchiveDemo.kt"), re.S).group(0).strip()},
  "note": "Both versions start the service with the flag, wait until it is ready, send the requests, and stop it. The JVM does not care which language made the classes.\n\nThe class path is different. A Kotlin service needs `kotlin-stdlib`, so it has at least two JARs. Both must be in the training and in production, in the same order. Kotlin makes most lambdas with `invokedynamic`, as Java does, so they go into the cache too."
 },
 "worked": {
  "title": "Put the AOT cache into a build, and break it",
  "steps": [
   {"say": "Use the same build of the JDK for the training and for production. The JVM refuses a cache from another build, also when the version number is the same.",
    "code": "$ java -version 2>&1 | tail -1\nOpenJDK 64-Bit Server VM Homebrew (build 25.0.5.0.3, mixed mode, sharing)", "lang": "text"},
   {"say": "Start the parcel service with the training flag. Send a request, and stop it with `SIGTERM`. The second JVM makes the cache after that.",
    "code": "$ java -XX:AOTCacheOutput=w.aot -cp w.jar workbench.startup.l01.demo.FirstRequestTimer --serve 8099 &\nstarted in 0.138 s\n$ curl -s localhost:8099/track\n{\"parcel\":\"PX-1042\",\"status\":\"OUT_FOR_DELIVERY\"}\n$ kill %1\nTemporary AOTConfiguration recorded: w.aot.config\n...\nAOTCache creation is complete: w.aot 15958016 bytes", "lang": "text"},
   {"say": "Now the check of the build. `AOTMode=on` stops the JVM if the cache does not fit. The main class can be a different one, so the check can be a small program in the same JAR.",
    "code": "$ java -XX:AOTMode=on -XX:AOTCache=w.aot -Xlog:aot -cp w.jar workbench.startup.l02.demo.ArchiveLadder --work | grep Opened\n[0.009s][info][aot] Opened AOT cache w.aot.", "lang": "text"},
   {"say": "Break it. `touch` changes the time of the JAR and nothing else. The check now fails, and the build stops. That is what you want.",
    "code": "$ touch w.jar\n$ java -XX:AOTMode=on -XX:AOTCache=w.aot -cp w.jar workbench.startup.l02.demo.ArchiveLadder --work\n[0.014s][warning][aot] This file is not the one used while building the AOT cache: 'w.jar', timestamp has changed\n...\nError occurred during initialization of VM\nUnable to use AOT cache.\n$ echo $?\n1", "lang": "text"},
   {"say": "Copy the JAR and the cache to the server together, and keep the time of the JAR. Start production with no `AOTMode`. Then a cache that does not fit costs time, and not the service.",
    "code": "$ java -XX:AOTCache=w.aot -cp w.jar workbench.startup.l01.demo.FirstRequestTimer --serve 8099", "lang": "text"}
  ]
 },
 "lab": {
  "title": "Write a class loader that records, and a training run",
  "minutes": 15,
  "files": ["labs/startup/src/main/kotlin/workbench/startup/l02/RecordingClassLoader.kt", "labs/startup/src/main/kotlin/workbench/startup/l02/TrainingRun.kt"],
  "run": "./gradlew :startup:test --tests 'workbench.startup.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. All ten fail with `NotImplementedError`.",
   "Write `RecordingClassLoader.loadClass`. Inside the prefix, read the class file from the parent, call `defineClass`, and record the name. Outside it, call `super.loadClass`.",
   "Write `defined()`, and run the tests of `RecordingClassLoaderTest`.",
   "Write `TrainingRun.classList`. Make a new loader, start the entry class, and call `handle` one time for each request.",
   "Write `missing`, and run all ten tests."
  ],
  "hints": [
   "Take the lock `getClassLoadingLock(name)`, and ask `findLoadedClass(name)` first. Without this, a second call tries to define the class again.",
   "`Class.forName(entryClass, true, loader)` also runs the static code of the class. With `false`, it only loads the class, and you record fewer names.",
   "The classes for `missing` are in production and not in training: one line with sets."
  ],
  "done_when": "All ten tests pass. One of them shows a class that a training with the wrong requests never sees."
 },
 "drill": {
  "title": "The commands from memory", "minutes": 4,
  "prompt": "Close this page. The JAR is `tracker.jar`, and the main class is `tracker.Main`. Write the two commands for AppCDS on JDK 21. Write the two commands for an AOT cache on JDK 25. Then write the check for the build.",
  "answer": {"lang": "bash", "src": "# JDK 21: AppCDS\njava -XX:ArchiveClassesAtExit=app.jsa -cp tracker.jar tracker.Main\njava -XX:SharedArchiveFile=app.jsa -cp tracker.jar tracker.Main\n\n# JDK 25: the AOT cache\njava -XX:AOTCacheOutput=app.aot -cp tracker.jar tracker.Main\njava -XX:AOTCache=app.aot -cp tracker.jar tracker.Main\n\n# the check: the JVM ends with an error if the cache does not fit (JDK 27: AOTMode=required)\njava -XX:AOTMode=on -XX:AOTCache=app.aot -cp tracker.jar tracker.Main"}
 },
 "recap": [
  "The archive of the JDK saves finding, parsing and verifying its classes, and your static code still runs at each start.",
  "AppCDS adds your own classes: one run with `-XX:ArchiveClassesAtExit`, then `-XX:SharedArchiveFile`, from JDK 21 and earlier.",
  "The AOT cache of JDK 25 also holds linked classes, lambdas and profiles, and `-XX:AOTCacheOutput` makes it in one command.",
  "The cache knows only what the training used, so send real requests in the training.",
  "Make the cache again for each JAR, because an old cache makes the start slow or runs the old code.",
  "A cache fits one JDK build, one garbage collector and one class path, and `-XX:AOTMode=on` in the build proves that it fits."
 ],
 "quiz": [
  {"q": "The log of a start has `source: shared objects file` for most classes of the JDK. Your own classes have `source: file:/srv/tracker.jar`. You gave the flag `-XX:SharedArchiveFile=app.jsa`. What happened?",
   "options": ["Nothing is wrong: your own classes always show their JAR", "The JVM refused your archive, and kept the one of the JDK", "Your classes are in the archive, but the log cannot show it", "Your archive took the place of the archive of the JDK"],
   "answer": 1, "from": "boot-01",
   "why": "A class from an archive has `shared objects file` as its source, also your own class. So your archive is not in use. The archive of the JDK stays, because AppCDS lies on top of it. Read the warnings at the start of the output for the reason."},
  {"q": "The training of your AOT cache only asks where parcels are. In production, a user sends a parcel to a new address. What happens?",
   "options": ["The request fails, because the class is not in the cache", "The JVM stops using the cache for all classes", "The classes for it load from the JAR, so this request is slower", "The JVM adds the new classes to the file of the cache"],
   "answer": 2,
   "why": "The cache holds what the training used. Other classes load in the normal way. The program is correct, and the first request of this kind gets no help. The JVM does not change the file later."},
  {"q": "A service uses ZGC on JDK 25. Somebody trained its AOT cache with the default garbage collector. How many classes come from the cache?",
   "options": ["None of them", "All of them", "Only the classes of the JDK", "Only the lambdas"],
   "answer": 0,
   "why": "In our run, it was 0 of 945, with JDK 25 and also with JDK 27. ZGC uses another form of object pointer. After a training with ZGC, the start with ZGC had 814 classes from the cache."},
  {"q": "Your build gives each file one fixed time. You change one digit in the code, and the new JAR has the same size. The old AOT cache is still there. What runs?",
   "options": ["The new code, because the JVM compares the bytes of the JAR", "The old code, and the JVM prints no warning", "Nothing: the JVM stops with an error", "The new code, after a warning"],
   "answer": 1,
   "why": "The JVM compares the size and the time of the JAR, and not its bytes. Both are the same, so it takes the class from the cache. Make the cache in the same step as the JAR, and this cannot happen."},
  {"q": "Where is `-XX:AOTMode=on` the right choice?",
   "options": ["In production, so that the cache is always in use", "In the training run, so that the JVM writes the file", "In the build, so that a cache that does not fit stops the build", "Nowhere: it is the default"],
   "answer": 2,
   "why": "`on` stops the JVM when it cannot use the cache. In a build, that is a good alarm. In production, one new agent can then stop the service. The default mode is `auto`, which runs on without the cache."}
 ],
 "flashcards": [
  {"front": "Which work does a CDS archive save?", "back": "Finding, parsing and verifying the classes in it. The static code and the JIT compiler still work at each start."},
  {"front": "The two commands for an AppCDS archive?", "back": "`java -XX:ArchiveClassesAtExit=app.jsa -cp app.jar Main`, then `java -XX:SharedArchiveFile=app.jsa -cp app.jar Main`."},
  {"front": "The two commands for an AOT cache on JDK 25?", "back": "`java -XX:AOTCacheOutput=app.aot -cp app.jar Main`, then `java -XX:AOTCache=app.aot -cp app.jar Main`."},
  {"front": "The JVM refuses your AOT cache. What is left?", "back": "No archive at all, also not the one of the JDK. In our run, 0 classes came from an archive."},
  {"front": "When does an old cache run old code?", "back": "When the new JAR has the same size and the same time as the old one. The JVM does not compare the bytes."},
  {"front": "An AOT cache and ZGC?", "back": "Train with ZGC too. A cache from the default collector gave 0 classes under ZGC, on JDK 25 and on JDK 27."},
  {"front": "What does `-XX:AOTMode=on` do?", "back": "It stops the JVM if the cache does not fit. Use it in the build. JDK 27 also accepts the name `required`."}
 ],
 "terms": [
  {"term": "CDS", "plain": "Class data sharing: classes in a file, in the form that the JVM uses in memory."},
  {"term": "AppCDS", "plain": "A CDS archive that also has the classes of your application."},
  {"term": "AOT cache", "plain": "A file with loaded and linked classes, lambdas and profiles, from a training run. AOT means ahead of time."},
  {"term": "Training run", "plain": "A run of your program that tells the JVM what to put into the file."},
  {"term": "Assembly", "plain": "The phase that makes the cache from the notes of the training. Your program does not run in it."},
  {"term": "Project Leyden", "plain": "The project of OpenJDK that moves work from each start to an earlier time."},
  {"term": "Linking", "plain": "The work that joins a class to the classes and methods that it names."}
 ],
 "explain_back": {
  "prompt": "A colleague wants to use the `app.aot` of the last build again, because the training takes two minutes. Explain what can happen, in the good case and in the bad case.",
  "answer": "The cache belongs to one JAR. In the good case, the new JAR has another size or another time. The JVM sees it and refuses the cache. The new code runs, but no class comes from an archive, also not from the one of the JDK. So the start is slower than with no flag. In the bad case, the size and the time are the same, for example with fixed file times in the build. Then the JVM takes the classes from the cache and runs the old code, with no warning. So the build must make the JAR and the cache together."
 },
 "deeper": {
  "minutes": 8,
  "body": "There is an older way to make an AppCDS archive, in three steps. It makes one large archive with the classes of the JDK and yours. On the test Mac it had 10,862,592 bytes, and all 813 archived classes came from it.\n\n```bash\njava -Xshare:off -XX:DumpLoadedClassList=app.classlist -cp app.jar Main\njava -Xshare:dump -XX:SharedClassListFile=app.classlist -XX:SharedArchiveFile=app.jsa -cp app.jar\njava -XX:SharedArchiveFile=app.jsa -cp app.jar Main\n```\n\nThe AOT cache also has a form with two commands for the training and the assembly. It is the only form on JDK 24. Use it when the two phases run on different machines:\n\n```bash\njava -XX:AOTMode=record -XX:AOTConfiguration=app.aotconf -cp app.jar Main\njava -XX:AOTMode=create -XX:AOTConfiguration=app.aotconf -XX:AOTCache=app.aot -cp app.jar\n```\n\nThe folder of the JDK has four archives on JDK 25. The names with `nocoops` are for a heap with large object pointers. The names with `coh` are for compact object headers, a smaller header for each object. `-XX:+UseCompactObjectHeaders` with a cache from the default settings gave 0 classes on JDK 25, and all classes on JDK 27.\n\nThe manual of JDK 25 says that profiles will come to the cache in a later release. JEP 515 put them into JDK 25, so the manual is behind here.\n\nWhat comes next? [JEP 544](https://openjdk.org/jeps/544) puts machine code into the cache, so that a start does not wait for the JIT compiler. It is not in a release yet. (Not measured on the test Mac. Source: JEP 544.)"
 },
 "sources": [
  {"title": "The java command (JDK 25): CDS and the AOT cache", "url": MAN},
  {"title": "JEP 483: Ahead-of-Time Class Loading & Linking (JDK 24)", "url": JEP(483)},
  {"title": "JEP 516: Ahead-of-Time Object Caching with Any GC (JDK 26)", "url": JEP(516)},
  {"title": "OpenJDK commit for JDK-8377932, in JDK 25.0.4 and 26.0.2", "url": FIX},
  {"title": "Quarkus 3.40 guide: AOT", "url": QK}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/boot02_stage.py)
from boot02_stage import STAGE
L["stage"] = STAGE
save(L, 5.9)
