"""Lesson boot-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/boot-04.py

Each result in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, Kotlin 2.4.21). No JDK with CRaC is on this Mac, so each fact about a real checkpoint comes from the CRaC
documentation, and the text says so. The runs, the sources and the choice of each figure are in brief/retrofit/boot-04.md.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, compare, figure, flow, sequence

UNIT = "l04"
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

CR = "https://github.com/CRaC/docs/blob/master/"
README, FD, BEST = CR + "README.md", CR + "fd-policies.md", CR + "best-practices.md"
API = "https://github.com/CRaC/org.crac/blob/master/src/main/java/org/crac/package-info.java"
CJDK = "https://github.com/openjdk/crac/blob/crac/README.md"
AZUL = "https://www.azul.com/products/components/crac/"
SNAP = "https://docs.aws.amazon.com/lambda/latest/dg/snapstart-runtime-hooks-java.html"
QBUILD = "https://github.com/quarkusio/quarkus/blob/main/docs/src/main/asciidoc/building-native-image.adoc"

# ------------------------------------------------------------------ part 1
S0 = """Measure your service two times: just after its start, and again after many requests. A JVM that just started is slow, and each new JVM is slow again.

`WarmupDemo` starts a new JVM, and does the same work in ten rounds. In each round, it checks the last digit of 20,000 parcel numbers. One run on the test Mac:

```text
round  1:  14,001 us
round  2:   2,560 us
round  3:   2,684 us
round  4:   2,382 us
round  5:   1,947 us
...
round 10:   1,886 us
```

The first round took 14 ms, and the last ones took about 2 ms. The code was the same in each round. The JVM changed.

At the start, the interpreter runs each method. It reads the bytecode one instruction at a time, and counts the calls. A method with many calls is hot. C1, the quick compiler, makes machine code for it. If the method stays hot, C2 makes better machine code from what the JVM saw. This time is the warm-up.

You can turn parts of it off with a flag. We ran each setup three times, and other work on the Mac changed the numbers:

| Setup | Round 1 | Last rounds |
|---|---|---|
| default, C1 and C2 | 14 to 32 ms | 1.9 to 4.6 ms |
| `-XX:TieredStopAtLevel=1`, C1 only | 12 to 26 ms | 2.8 to 6.8 ms |
| `-Xint`, interpreter only | 130 to 310 ms | 116 to 245 ms |

With the interpreter only, no round is quick. With C1 only, the code is soon quick, but C2 makes it faster again.

What do the other tools do about this? AppCDS does nothing for it. The AOT cache of JDK 25 gives the compilers the numbers from the training, so they can start earlier. But each new JVM still compiles. A native image has machine code from the start, and no C2 that learns from real work.

One more idea is left: do not throw the warm JVM away.

Next action: run the box below, and compare round 1 with round 10."""
R0 = [("round 1", 14.0, "14.0 ms", "stone"), ("round 2", 2.56, "2.6 ms", "stone"), ("round 5", 1.95, "1.9 ms", "stone"), ("round 10", 1.89, "1.9 ms", "stone")]
L0 = "Time for equal rounds of work in one new JVM. Round 1: 14.0 ms. Round 2: 2.6 ms. Round 5: 1.9 ms. Round 10: 1.9 ms."
FIG0 = figure("The first round takes seven times as long as the last",
              "The same work in one new JVM, in milliseconds.",
              bars(R0, 14.0, L0, 0), bars(R0, 14.0, L0, 0, wide=False),
              "From `WarmupDemo` on the test Mac, JDK 25.0.5. Two more runs had the same form, with 17 and 32 ms in the first round.")

# ------------------------------------------------------------------ part 2 (the video is at this index)
S1 = """Let one JVM become warm, save it to disk, and start each copy from there. This is CRaC, Coordinated Restore at Checkpoint.

A checkpoint writes a running JVM into a folder. A restore makes a new process from this folder. The new process goes on at the point where the old one stopped. Its heap, its classes and its machine code are all there.

It takes three commands:

```bash
java -XX:CRaCCheckpointTo=cr -jar tracker.jar     # start, and allow a checkpoint
jcmd tracker.jar JDK.checkpoint                   # after some real work: write the folder cr, and end
java -XX:CRaCRestoreFrom=cr                       # each start after that
```

Do not trust the answer of `jcmd`. It says `Command executed successfully` also when the checkpoint failed. The console of your service has the truth.

How fast is it? The CRaC project measured four programs with an early version, on a laptop with JDK 14. These are the times to the first operation:

| Program | Normal start | Restore |
|---|---|---|
| Spring Boot | 3,898 ms | 38 ms |
| Micronaut | 1,001 ms | 46 ms |
| Quarkus | 980 ms | 33 ms |
| a job for XML | 4,352 ms | 53 ms |

Nothing in this part is measured on the test Mac, because it has no JDK with CRaC. The source is the documentation of the CRaC project.

It has a price:

- CRaC is not in the normal OpenJDK. You need a JDK that has it, for example one of the Zulu builds from Azul.
- It works on Linux. There it uses the tool CRIU, which saves a process. This tool needs the rights of the user `root`.
- The processor must have the same features as at the checkpoint. A flag sets a smaller set of features.
- The folder has all the memory of the process, with each password in it. Keep it as safe as a heap dump.

And one thing cannot go into the folder: the other end of a connection. The database is on another computer, and it closed the connection long ago. So a checkpoint stops when a file or a socket is open. Your code must close them first. That is the word "coordinated" in the name.

Next action: list the connections and files that your service keeps open."""
ST1 = [(("warm JVM", "a warm JVM"), ("real work", "after some real work"), "sky"), (("checkpoint", "checkpoint"), ("saves it", "saves the process"), "stone"),
       (("a folder", "a folder"), ("on the disk", "heap, classes, machine code"), "acc"), (("restore", "restore"), ("each start", "at each start"), "stone"), (("warm copy", "a warm copy"), ("no warm-up", "with no warm-up"), "sky")]
L1 = "The way of a warm JVM. After some real work, a checkpoint saves the process to a folder on the disk, with its heap, classes and machine code. A restore makes a new process from the folder. The copy is warm."
FIG1 = figure("One warm JVM is saved, and each copy starts warm",
              "The way from the first JVM to its copies.",
              flow(L1, ST1), flow(L1, ST1, wide=False),
              "You can use one folder for many restores. Source: the documentation of the CRaC project.")

# ------------------------------------------------------------------ part 3
S2 = """Close each connection before the checkpoint, and open it again after the restore. CRaC calls two methods of your code for this.

The library `org.crac` has the interface `Resource`. Your class implements it, and registers itself at the global context. The context is the list of all resources:

```java
public final class DepotPool implements Resource {
    public DepotPool() { Core.getGlobalContext().register(this); }
    @Override public void beforeCheckpoint(Context<? extends Resource> c) { closeAll(); }
    @Override public void afterRestore(Context<? extends Resource> c) { connect(); }
}
```

```kotlin
class DepotPool : Resource {
    init { Core.getGlobalContext().register(this) }
    override fun beforeCheckpoint(c: Context<out Resource>) = closeAll()
    override fun afterRestore(c: Context<out Resource>) = connect()
}
```

In which order? The last registered resource gets the first call of `beforeCheckpoint`. For `afterRestore`, the order turns around. This is useful. A listener reads messages and saves them through the pool, so it was made after the pool. It must stop before the pool closes, and start after the pool is open.

`HookOrderDemo` is a small model of the context with three parts of the parcel service. It follows the rules from the documentation:

```text
checkpoint requested
  beforeCheckpoint: stats reporter
  beforeCheckpoint: scan listener
  beforeCheckpoint: database pool
  -- snapshot written --
  afterRestore:     database pool
  afterRestore:     scan listener
  afterRestore:     stats reporter
```

With the argument `leak`, the reporter forgets its socket. Then the model says `checkpoint refused, still open: [stats reporter]`, and still calls `afterRestore` for each part. So the service goes on as before. The real context does the same. It also calls each resource when another one throws an exception.

Can you turn this check off? A file with rules can tell CRaC to close or to ignore something that is open. Use it only for a library that you cannot change. For a socket, CRaC cannot open it again by itself.

(The rules of the real context are not measured on the test Mac. Source: the CRaC documentation.)

Next action: run the box below one time as it is, and one time with `leak`."""
PA2 = [("context", "stone"), (("database pool", "pool"), "lilac"), (("scan listener", "listener"), "sky")]
RO2 = [("call*", 0, 2, "1. close"), ("call", 0, 1, "2. close"), ("note", 0, ("write the image", "write it"), "butter"), ("call", 0, 1, "3. open"), ("call", 0, 2, "4. open")]
L2 = "Three parties: the context, the database pool and the scan listener. First the context tells the listener to close. Second it tells the pool to close. Then the image is written. Third it tells the pool to open. Fourth it tells the listener to open."
FIG2 = figure("The last one in the list closes first, and opens last",
              "The service made the pool first, and the listener after it.",
              sequence(L2, PA2, RO2), sequence(L2, PA2, RO2, wide=False),
              "The same order as in `HookOrderDemo`. The third part of the demo, the reporter, closes before the listener.")

# ------------------------------------------------------------------ part 4
S3 = """Keep your hook object in a field. If nothing else holds it, the garbage collector takes it away, and its methods never run.

The reason is the list in the global context. It holds each resource with a weak reference. The lesson on reachability has the rule: a weak reference does not keep an object alive.

Often the hook is a small object inside a larger one. This version is wrong:

```java
Core.getGlobalContext().register(new Resource() { ... });   // nobody holds this object
```

```kotlin
Core.getGlobalContext().register(object : Resource { ... })   // nobody holds this object
```

The repair is one field in the pool. The service holds the pool, and the pool holds its hook:

```java
private final Resource hook = new Resource() { ... };
DepotPool() { Core.getGlobalContext().register(hook); }
```

```kotlin
private val hook = object : Resource { ... }
init { Core.getGlobalContext().register(hook) }
```

`WeakHookDemo` is a model of such a list. It makes two pools, one of each version, and then runs a garbage collection:

```text
hooks in the context:           2
hooks after a collection:       1
pool with the hook in a field:  closed
pool with no field:             still open
```

The second pool has open connections, and nobody closes them. With the real CRaC, the checkpoint then fails. That is good luck, because you see it. A hook that makes a new id after the restore fails in silence.

Why does CRaC use a weak reference here? The context has no method to remove a resource. With a strong reference, each closed pool stays in memory for all time.

Kotlin has one more trap. It runs the properties and the `init` blocks of a class from the top to the bottom. So write the `hook` above the `init` block that registers it.

(The weak reference of the real context is not measured on the test Mac. Source: the CRaC guide to best practices.)

Next action: run the box below, and find the line that keeps the first hook alive."""
def hold(field):
    def draw(s, x, y):
        s.card(x + 2, y + 6, 110, 40, "context", "stone")
        s.card(x + 208, y + 6, 110, 40, "pool", "lilac")
        s.card(x + 90, y + 106, 140, 40, "hook", "mint" if field else "stone")
        s.line(x + 66, y + 50, x + 118, y + 100, "ln-b", True)
        s.text(x + 40, y + 80, "weak", "cap")
        if field:
            s.line(x + 254, y + 50, x + 202, y + 100, "ln", True)
            s.card(x + 252, y + 64, 66, 28, "field", "acc")
        else:
            s.text(x + 266, y + 80, "no field", "cap")
    return draw
L3 = "Two pools. In the first, the context has a weak arrow to the hook, and a field of the pool has a strong arrow to it, so the hook stays. In the second, only the weak arrow of the context goes to the hook. No arrow comes from the pool, so the garbage collector takes the hook away."
A3, B3 = ("The pool holds the hook: it stays", hold(True)), ("Nobody holds it: it goes away", hold(False))
FIG3 = figure("A field of the pool keeps the hook alive",
              "A solid arrow keeps an object alive. A dotted arrow does not.",
              compare(L3, 152, A3, B3), compare(L3, 152, A3, B3, wide=False),
              "The result of `WeakHookDemo`: one of two hooks was left after a garbage collection.")

# ------------------------------------------------------------------ part 5
S4 = """After a restore, make each value again that must be different in each copy. All copies come from one folder, so they start with the same memory.

Think of an id that the service makes at its start, and writes into each event. Ten copies from one folder all have this id. Then two events of two copies can have the same number.

`CopyIdsDemo` is a model with a normal JVM. It writes the state of a service into bytes one time, and makes three copies from these bytes:

```text
with no hook:
  copy 1: event 0fb51b12-42, wait 26 ms
  copy 2: event 0fb51b12-42, wait 26 ms
  copy 3: event 0fb51b12-42, wait 26 ms
with afterRestore:
  copy 1: event 12f72a77-42, wait 226 ms
  copy 2: event 640ce690-42, wait 101 ms
  copy 3: event fa849cab-42, wait 204 ms
```

Without a hook, the three copies make the same event id. Even the random wait is the same, because the state of the random numbers is also in memory.

With the hook, each copy makes a new id and a new `Random`. The ticket number is still 42 in each copy. That is correct here, because the id in front of it is different.

Look for these values in your service:

- an id for this copy, or a random number generator that your code made
- a counter that other systems see
- a password or a token that ends after an hour or a day
- the name and the address of the computer
- a time that the service read at its start

Is this the same trap as static code in a native image? Yes, it has the same form. A value is made one time, and many processes use it. There it is the build, and here it is the checkpoint.

AWS Lambda has a service with this idea, SnapStart. It saves a function after its start, and makes each copy from that. It uses the same two methods and the same order. (Not measured on the test Mac. Source: the AWS documentation.)

Next action: run the box below, and compare the three event ids."""
def copies(hook):
    def draw(s, x, y):
        s.card(x + 95, y + 2, 130, 34, "the image", "butter")
        if hook:
            s.card(x + 85, y + 44, 150, 28, "afterRestore", "acc")
        for k, dx in enumerate((2, 110, 218)):
            s.line(x + (130, 160, 190)[k], y + (76 if hook else 40), x + dx + 50, y + 104, "ln", True)
            txt = ("id 12f7", "id 640c", "id fa84")[k] if hook else "id 0fb5"
            s.card(x + dx, y + 110, 100, 50, f"copy {k + 1}", "mint" if hook else "stone", sub=txt)
    return draw
L4 = "One image and three copies. With no hook, all three copies have the id 0fb5. With the hook afterRestore, the copies have three different ids: 12f7, 640c and fa84."
A4, B4 = ("No hook: one id for all", copies(False)), ("With a hook: an id for each", copies(True))
FIG4 = figure("Without a hook, each copy has the same id",
              "Three copies from one image, and the first part of their ids.",
              compare(L4, 164, A4, B4), compare(L4, 164, A4, B4, wide=False),
              "From `CopyIdsDemo`, a model of a restore with a normal JVM. Your ids will be different.")

# ------------------------------------------------------------------ part 6
S5 = """Measure first, and then take the cheapest tool that is enough. For most services, that is a normal JVM with an AOT cache.

| Tool | You need | Change of your code | The price |
|---|---|---|---|
| nothing | any JDK | none | the full start |
| AppCDS | JDK 13 or later | none | one more step in the build |
| AOT cache | JDK 24, better 25.0.4 or later | none | a training run for each JAR |
| native image | GraalVM or Mandrel | metadata, static code | a long build, less speed at full load |
| CRaC | Linux and a JDK with CRaC | two methods for each connection | rights for CRIU, a folder with secrets |

Go through these questions in order, and stop at the first yes:

1. Does the service start only now and then, and nobody waits for it? Then do nothing.
2. Is the start quick enough with an archive? On JDK 25, make an AOT cache. On JDK 21, make an AppCDS archive.
3. Must it start in a few milliseconds, or is memory your limit? Then try a native image.
4. Must each new copy have its full speed at once, and do you control the Linux machine? Then try CRaC.

Why does the archive come first? It changes no code, and a wrong cache does not stop your program. In our measurement, the AOT cache brought the first answer after 82 ms in place of 110.

The two last tools can win much more. They also cost more work, and each has a limit that you must test. A native image does not find a class that nobody listed. A checkpoint fails when one socket is open.

Can you use two of them together? AppCDS and an AOT cache are two forms of the same thing, so take one. A native image has no JVM, so the other tools do not fit it.

One case to try: a job runs each night for 40 minutes, and uses the processor all the time. Its start takes 4 seconds. Which tool? None. The start is less than 1% of the time, and a native image can make the 40 minutes longer.

Next action: write down how often your service starts, who waits for it, and what it holds open."""

# ------------------------------------------------------------------ the record
L = {
 "id": "boot-04", "format": 2, "title": "CRaC, and choosing a startup strategy", "minutes": 65,
 "goal": "You can say what CRaC saves and what it cannot save. You can write hooks that close and open connections in the right order, and choose a start-up tool for a given service.",
 "before": [
  {"id": "boot-02", "idea": "The AOT cache helps a new JVM to start, and this JVM still compiles its own machine code."},
  {"id": "boot-03", "idea": "A value that the build makes one time is the same in each start."},
  {"id": "mem-03", "idea": "A weak reference does not keep an object alive."}
 ],
 "warmup": {
  "q": "A new JVM does the same work ten times, 20,000 checks in each round. The first round took 14 ms. How long did the last round take?",
  "options": ["About 14 ms, because the work is the same", "About 10 ms, because the data is in the cache now", "About 2 ms, because machine code runs now", "More than 14 ms, because the heap is full"],
  "answer": 2,
  "why": "It took 1.9 ms. In the first round, the interpreter ran most of the code. Then the JIT compiler made machine code. Each new JVM does this again, and CRaC is a way to keep the result."
 },
 "sections": [
  {"h": "A started JVM is still cold", "body": S0, "figure": FIG0,
   "refs": [{"title": "JEP 515: Ahead-of-Time Method Profiling", "url": "https://openjdk.org/jeps/515", "kind": "read"}],
   "try": {"title": "Watch a JVM get warm", "minutes": 4, "steps": [
     "Run the demo. Write down round 1 and round 10.",
     "Guess the form of the ten numbers with `-Xint`. Then run `" + run("WarmupDemo", "-Xint") + "`.",
     "Do the same with `-Pargs=-XX:TieredStopAtLevel=1`.",
     "Run each one again. Which differences stay?"],
    "code": demo("WarmupDemo"),
    "expect": "With the default, round 1 is by far the slowest, and the rounds from 5 on are almost equal. With `-Xint`, all rounds are slow. With C1 only, the last rounds are slower than with the default: 2.8 and 1.9 ms in our first runs. Other work on your computer changes the numbers, and the forms stay."}},
  {"h": "CRaC saves a warm JVM to disk and brings it back", "body": S1, "figure": FIG1,
   "refs": [{"title": "CRaC documentation: results and the steps for a user", "url": README, "kind": "docs"}, {"title": "The CRaC project of OpenJDK: the tool CRIU and its rights", "url": CJDK, "kind": "docs"}, {"title": "Azul: the JDK builds with CRaC", "url": AZUL, "kind": "docs"}]},
  {"h": "Resources must let go before the checkpoint", "body": S2, "figure": FIG2,
   "refs": [{"title": "org.crac: the rules of the global context", "url": API, "kind": "docs"}, {"title": "CRaC: the rules for open files and sockets", "url": FD, "kind": "docs"}],
   "try": {"title": "Hooks in order, and a forgotten socket", "minutes": 3, "steps": [
     "Read `main`. In which order does the service make its three parts?",
     "Guess the six lines with a hook, then run the demo.",
     "Run `" + run("HookOrderDemo", "leak") + "`. Guess first: does `afterRestore` run?"],
    "code": demo("HookOrderDemo"),
    "expect": "The reporter closes first, then the listener, then the pool. After the snapshot, the order turns around. With `leak`, the line `-- checkpoint refused, still open: [stats reporter] --` comes in place of the snapshot. The three calls of `afterRestore` still run, so the service has its connections again."}},
  {"h": "Keep the hook in a field", "body": S3, "figure": FIG3,
   "refs": [{"title": "CRaC: best practices, a resource as an inner class", "url": BEST, "kind": "docs"}],
   "try": {"title": "Lose a hook", "minutes": 3, "steps": [
     "Read the two pools. What is the only difference?",
     "Guess how many hooks are left after `System.gc()`.",
     "Run the demo.",
     "Give the second pool a field for its hook, and run it again."],
    "code": demo("WeakHookDemo"),
    "expect": "Two hooks before the collection, and one after it. The first pool is `closed`, and the second one is `still open`. After your change, both hooks stay and both pools are `closed`."}},
  {"h": "Each copy needs its own values", "body": S4, "figure": FIG4,
   "refs": [{"title": "AWS Lambda: hooks for SnapStart", "url": SNAP, "kind": "docs"}],
   "try": {"title": "Three copies of one service", "minutes": 3, "steps": [
     "Read `Service`. Mark the fields that must be different in each copy.",
     "Guess: is the random wait equal in the first three lines?",
     "Run the demo.",
     "Remove the line with `new Random()` from `afterRestore`, and run it again."],
    "code": demo("CopyIdsDemo"),
    "expect": "The first three lines are equal, also in the wait. The last three have different ids and almost always different waits. After your change, the ids are different and the three waits are equal again."}},
  {"h": "Choosing a start-up strategy", "body": S5,
   "no_figure": "five tools with the same three properties: a table shows them best",
   "refs": [{"title": "Quarkus guide: JVM, AOT cache and native image in one table", "url": QBUILD, "kind": "docs"}],
   "try": {"title": "Measure before you choose", "minutes": 3, "steps": [
     "Run the first command three times. It measures one start of the parcel service from outside.",
     "Run the second command three times. It turns the archive of the JDK off.",
     "Write down the smallest and the largest `first 200` of each. Do the two groups overlap?",
     "Answer the four questions of the text for a service of your own."],
    "code": {"lang": "bash", "title": "terminal", "src": "./gradlew -q :startup:demo -Pmain=workbench.startup.l01.demo.FirstRequestTimer --offline\n./gradlew -q :startup:demo -Pmain=workbench.startup.l01.demo.FirstRequestTimer -Pargs=-Xshare:off --offline", "run": ""},
    "expect": "In our six runs, other programs had much work. The first command gave 91, 163 and 253 ms, and the second one 137, 238 and 249 ms. The two groups overlap, so six single starts prove nothing here. On a quiet computer, the groups come apart. `StartRangeDemo` of the lesson on slow starts takes the middle of 15 starts."}}
 ],
 "analogy": "Think of a shop at eleven in the morning. The shelves are full, the coffee machine is hot, and the seller knows where each thing is. Now you take a photo. The next day, you step into the photo, and the shop is at once as it was at eleven. That is a checkpoint and a restore.\n\nA phone call cannot be in the photo. You hold the phone, but the other person ended the call yesterday. So everybody must end their calls before the photo.\n\nHere the picture breaks. You can step into one photo ten times at once. Then there are ten sellers, and each one thinks that she has ticket number 42.",
 "in_your_world": "You meet this when the number of copies of a service goes up and down with the load. The new copies come at the moment when the load is high, and they are slow just then. Look at the response times in the first minute of a new copy.\n\nIf you think about CRaC, search the code for pools, clients, listeners and open log files. Each one needs the two methods. Some frameworks already have them for their own parts. Your own code is your work.",
 "mistake": "The usual mistake is to trust `jcmd`. It says `Command executed successfully`, and somebody puts the folder into the release. But the checkpoint failed, because a log file was open. The folder is empty or old.\n\nThe fix is a test in the build. Make the checkpoint, restore it one time, and send a real request. Read the console of the service too, because only there you see which file or socket was open.",
 "compare": {
  "title": "A hook in a field, in Java and in Kotlin",
  "java": {"title": "WeakHookDemo.java", "src": textwrap.dedent(re.search(r"    static class PoolWithField \{.*?\n    \}\n", read(f"{SRC}/demo/{P}/WeakHookDemo.java"), re.S).group(0)).strip()},
  "kotlin": {"title": "WeakHookDemo.kt", "src": re.search(r"private class PoolWithField \{.*?\n\}\n", read(f"{SRC}/demo/{K}/WeakHookDemo.kt"), re.S).group(0).strip()},
  "note": "In both versions, the pool holds the hook, and the context holds it only weakly.\n\nThe order of the lines is different. Java sets all fields first, and then runs the body of the constructor. Kotlin runs properties and `init` blocks from the top to the bottom. If the `init` block is above the property, the compiler stops with an error for a direct use. The real interface has two methods, so a lambda does not work in either language."
 },
 "worked": {
  "title": "Make the scan listener safe for a checkpoint",
  "steps": [
   {"say": "List what reaches outside of the process. The listener reads messages from a queue, so it has a socket. It saves them through the pool, which has sockets too. The service also has an id for its events. The id has no socket, but it must be different in each copy.",
    "code": "pool       sockets to the database   close, then connect\nlistener   a socket to the queue     stop, then start\nid         only memory               make a new one after the restore", "lang": "text"},
   {"say": "Write the hook of the listener. First it stops reading, and then it closes the connection. After the restore, it makes a new reader. The service makes the listener after the pool, so the order of the calls is right.",
    "code": "final class ScanListener {\n    private volatile QueueReader reader = newReader();\n    private final Resource hook = new Resource() {\n        @Override public void beforeCheckpoint(Context<? extends Resource> c) { stopReading(); reader.close(); }\n        @Override public void afterRestore(Context<? extends Resource> c) { reader = newReader(); startReading(); }\n    };\n    ScanListener() { Core.getGlobalContext().register(hook); }\n}",
    "lang": "java", "alt_lang": "kotlin",
    "alt_code": "class ScanListener {\n    @Volatile private var reader = newReader()\n    private val hook = object : Resource {\n        override fun beforeCheckpoint(c: Context<out Resource>) { stopReading(); reader.close() }\n        override fun afterRestore(c: Context<out Resource>) { reader = newReader(); startReading() }\n    }\n    init { Core.getGlobalContext().register(hook) }\n}"},
   {"say": "Make the id again after the restore. So the id cannot be a `final` field. `CopyIdsDemo` has this code, and its output shows three different ids.",
    "code": "void afterRestore() {\n    instanceId = UUID.randomUUID().toString().substring(0, 8);\n    jitter = new Random();\n}", "lang": "java", "alt_lang": "kotlin",
    "alt_code": "fun afterRestore() {\n    instanceId = newId()\n    jitter = Random()\n}"},
   {"say": "Try it with a real checkpoint. These commands need a JDK with CRaC on Linux, so they did not run on the test Mac. Look at the console of the service, and not only at `jcmd`.",
    "code": "java -XX:CRaCCheckpointTo=cr -jar tracker.jar &\ncurl -s localhost:8080/track/PX-1042        # some real work\njcmd tracker.jar JDK.checkpoint             # then read the console of the service\njava -XX:CRaCRestoreFrom=cr", "lang": "bash"}
  ]
 },
 "lab": {
  "title": "Build a context, and a pool that survives a checkpoint",
  "minutes": 15,
  "files": ["labs/startup/src/main/kotlin/workbench/startup/l04/SimContext.kt", "labs/startup/src/main/kotlin/workbench/startup/l04/DepotConnectionPool.kt"],
  "run": "./gradlew :startup:test --tests 'workbench.startup.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. Seven of the eight fail. The method `borrow` already works.",
   "Write `SimContext.checkpointRestore`. Follow the four rules in its comment.",
   "Run `SimContextTest`, until its four tests pass.",
   "Repair `DepotConnectionPool`: register it, close each socket in `beforeCheckpoint`, and open new ones in `afterRestore`.",
   "Run all eight tests."
  ],
  "hints": [
   "`resources.asReversed()` gives the list from the end to the start.",
   "Keep each exception in a list. At the end, make one `CheckpointException` and call `addSuppressed` for each one.",
   "When the checkpoint fails, `afterRestore` still runs for each resource. Its exceptions go into the same `CheckpointException`."
  ],
  "done_when": "All eight tests of `SimContextTest` and `DepotConnectionPoolTest` pass."
 },
 "drill": {
  "title": "Hooks for a reporter, from memory", "minutes": 5,
  "prompt": "Close this page. A `StatsReporter` sends numbers over a socket every 10 seconds. Write its hook with `org.crac`. Before the checkpoint, stop the timer and close the socket. After the restore, start both again. Make sure that the hook stays alive.",
  "answer": {"lang": "java",
   "src": "final class StatsReporter {\n    private Socket socket;\n    private ScheduledExecutorService timer;\n    private final Resource hook = new Resource() {            // a field, so it stays alive\n        @Override public void beforeCheckpoint(Context<? extends Resource> c) throws Exception {\n            timer.shutdown();\n            timer.awaitTermination(5, TimeUnit.SECONDS);      // no thread uses the socket now\n            socket.close();\n        }\n        @Override public void afterRestore(Context<? extends Resource> c) throws Exception { start(); }\n    };\n\n    StatsReporter() throws Exception {\n        start();\n        Core.getGlobalContext().register(hook);\n    }\n\n    private void start() throws Exception {\n        socket = new Socket(\"stats.example\", 8125);\n        timer = Executors.newSingleThreadScheduledExecutor();\n        timer.scheduleAtFixedRate(this::send, 10, 10, TimeUnit.SECONDS);\n    }\n\n    private void send() { /* write the numbers to the socket */ }\n}",
   "alt": {"lang": "kotlin",
    "src": "class StatsReporter {\n    private lateinit var socket: Socket\n    private lateinit var timer: ScheduledExecutorService\n    private val hook = object : Resource {                    // a field, so it stays alive\n        override fun beforeCheckpoint(c: Context<out Resource>) {\n            timer.shutdown()\n            timer.awaitTermination(5, TimeUnit.SECONDS)       // no thread uses the socket now\n            socket.close()\n        }\n        override fun afterRestore(c: Context<out Resource>) = start()\n    }\n\n    init {\n        start()\n        Core.getGlobalContext().register(hook)\n    }\n\n    private fun start() {\n        socket = Socket(\"stats.example\", 8125)\n        timer = Executors.newSingleThreadScheduledExecutor()\n        timer.scheduleAtFixedRate(::send, 10, 10, TimeUnit.SECONDS)\n    }\n\n    private fun send() { /* write the numbers to the socket */ }\n}"}}
 },
 "recap": [
  "A new JVM is slow until the JIT compiler has made machine code, and each new process does this again.",
  "CRaC writes a warm JVM to disk and starts copies from there, on Linux and with a JDK that has it.",
  "Close each file and socket in `beforeCheckpoint`, and open it in `afterRestore`: the last registered one closes first.",
  "The context holds a hook only weakly, so keep the hook in a field.",
  "All copies start with the same memory, so make ids and random numbers again after the restore.",
  "Measure first, and start with an AOT cache, because it changes no code."
 ],
 "quiz": [
  {"q": "You want machine code from an earlier run in a new process, on JDK 25. Which tool gives it to you?",
   "options": ["An AOT cache from a good training run", "An AppCDS archive with your own classes", "A CRaC image from a warm JVM", "The archive of the JDK"],
   "answer": 2, "from": "boot-02",
   "why": "The CRaC image has all the memory of the process, and the machine code is a part of it. The AOT cache of JDK 25 has classes, lambdas and profiles. The compilers start earlier with it, but each new JVM still compiles."},
  {"q": "A service registers a pool, then a listener, then a reporter. Which one gets the first call of `beforeCheckpoint`?",
   "options": ["The pool", "The listener", "The reporter", "All three at the same time"],
   "answer": 2,
   "why": "The order is the reverse of the registration. A part that came later often uses an earlier one, so it must stop first. After the restore, the pool gets the first call."},
  {"q": "Nobody wrote a hook for an open connection. What does CRaC do with its default settings?",
   "options": ["It saves the connection, and it works after the restore", "It closes the connection, and opens it after the restore", "It prints an error and makes no checkpoint", "It ends the process with no image"],
   "answer": 2,
   "why": "An open file or socket makes the checkpoint fail. The context then calls `afterRestore` for each resource, and the service goes on. `HookOrderDemo` shows this with the argument `leak`."},
  {"q": "A hook is registered as `register(new Resource() { ... })`, and nothing else holds it. What can happen?",
   "options": ["The compiler stops, because the object has no name", "The hook runs two times", "The pool can never be collected", "The hook goes away at a garbage collection, and never runs"],
   "answer": 3,
   "why": "The context has only a weak reference. In the demo, one of two hooks was left after a collection, and the pool of the other one stayed open. A field in the pool repairs it."},
  {"q": "A web service on JDK 25 starts some times each day. The speed at full load is important, and nobody has time to change the code. What do you try first?",
   "options": ["A native image", "CRaC with a hook for each connection", "An AOT cache, trained with requests in the build", "An archive that each server makes at its first stop"],
   "answer": 2,
   "why": "The AOT cache changes no code, and the JIT compiler still works. In the Quarkus measurement, a native image had 59% fewer requests per second at full load. CRaC needs hooks and a special JDK."}
 ],
 "flashcards": [
  {"front": "What is the warm-up of a JVM?", "back": "The time until the JIT compiler has made machine code for the hot methods. Each new JVM has it."},
  {"front": "What does a CRaC image hold?", "back": "All the memory of the process: heap, classes and machine code. It does not hold the other end of a connection."},
  {"front": "The order of the CRaC hooks?", "back": "`beforeCheckpoint` from the last registered to the first. `afterRestore` from the first to the last."},
  {"front": "A socket is open at the checkpoint. What happens?", "back": "The checkpoint fails with an error, and the process goes on."},
  {"front": "Why does a hook need a field?", "back": "The global context has only a weak reference to it. Without a field, the garbage collector takes it away."},
  {"front": "`jcmd` says `Command executed successfully`. Is the checkpoint there?", "back": "Perhaps not. `jcmd` always says this. Read the console of the service."},
  {"front": "Which values do you make again after a restore?", "back": "Ids, random numbers, tokens and times: each value that must be different in each copy."}
 ],
 "terms": [
  {"term": "Warm-up", "plain": "The time when a new JVM still makes machine code, so the program is slower than later."},
  {"term": "CRaC", "plain": "Coordinated Restore at Checkpoint: save a running JVM, and start copies from it."},
  {"term": "Checkpoint", "plain": "The moment when a running process is written to disk."},
  {"term": "Restore", "plain": "To make a new process from a checkpoint. It goes on where the old one stopped."},
  {"term": "CRIU", "plain": "The Linux tool that CRaC uses to save and restore a process."},
  {"term": "Resource", "plain": "In CRaC, an object with the methods `beforeCheckpoint` and `afterRestore`."},
  {"term": "Global context", "plain": "The list of all resources. It calls their methods in the right order."},
  {"term": "SnapStart", "plain": "A service of AWS Lambda that starts copies of a function from a saved one."}
 ],
 "explain_back": {
  "prompt": "A colleague asks: CRaC starts in 40 ms, so why do we not use it for each service? Answer in your own words.",
  "answer": "CRaC is so quick because it brings back all the memory of a warm JVM. This has a price. Each file and socket must be closed before the checkpoint and opened after it, so each pool and listener needs a hook. All copies have the same memory, so ids and tokens must be made again. It works only on Linux with a JDK that has CRaC, and the tool below it needs special rights. The folder has our passwords in it. The AOT cache changes no code, and a wrong cache does not stop the service. So I start with the cache, and take CRaC only when a new copy must have full speed at once."
 },
 "deeper": {
  "minutes": 8,
  "body": "These facts are from the CRaC documentation, and not from a run on the test Mac.\n\nOther threads can use a pool while its hook runs. The guide shows a repair with a `ReadWriteLock`. Each user of the pool takes the read lock. `beforeCheckpoint` takes the write lock, and `afterRestore` gives it back. So the other threads wait, and do not see a closed connection.\n\nThe rules for open files are in a text file, and the property `jdk.crac.resource-policies` gives its name. A rule has a type, for example `file` or `socket`, and an action: `error`, `ignore`, `close` or `reopen`. The first rule that fits is used. For a socket, `reopen` closes it and then gives an exception after the restore.\n\nWhen is the JVM warm enough for a checkpoint? The project gives this way: put the new version into real work for a small part of the requests. Then make the checkpoint, and put the folder into the release. It is the same idea as the training run for an AOT cache. A path that nobody used is still cold after the restore.\n\nThe library `org.crac` also works on a JDK with no CRaC. You can register resources there, and nothing calls them. Only a request for a checkpoint fails. So one JAR works in both places."
 },
 "sources": [
  {"title": "CRaC documentation: results, commands and the flow", "url": README},
  {"title": "org.crac: the rules of the global context", "url": API},
  {"title": "CRaC: the rules for open files and sockets", "url": FD},
  {"title": "CRaC: best practices", "url": BEST},
  {"title": "AWS Lambda: hooks for SnapStart", "url": SNAP}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/boot04_stage.py)
from boot04_stage import STAGE
L["stage"] = STAGE
save(L, 6)
