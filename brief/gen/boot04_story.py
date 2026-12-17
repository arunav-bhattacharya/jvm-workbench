#!/usr/bin/env python3
"""The story video of boot-04, "CRaC, and choosing a startup strategy": writes content/story/boot-04.json
(rules: brief/STORY.md).

The plan:
- The place: your coffee bar at a busy corner, with a magic camera from your grandfather. The bar opens at seven.
- The people: Rosie, who makes the coffee, and Barney, who must be at his desk at eight.
- The stake: at seven the machine is cold and the first coffee is slow, so Barney is late each day. Each new JVM is
  cold again in the same way.
- The steps of the idea: a new JVM is cold (interpreter, C1, C2, the warm-up, what other tools do); CRaC saves a warm
  JVM to a folder and restores it (the commands, the times, the price); each open connection must close before the
  checkpoint and open after the restore, the last registered first (a sequence diagram); keep the hook in a field,
  because the context holds it weakly; each copy needs its own id and Random; choose the cheapest start-up tool that is
  enough (the six parts of the lesson, in order).
- The first fix that fails: a photo of the warm bar while Rosie is on the telephone: the photo is black (an open socket
  stops the checkpoint). Then a rule on a loose paper that the cleaner throws away (a hook with no field).
- The turn: Rosie ends each call before the click and calls again after it (beforeCheckpoint and afterRestore), keeps
  the paper in her apron (a field), and each bar writes its own name after the step into the photo (afterRestore).
- The real thing: WarmupDemo, the three commands, the CRaC times, Resource and the global context, HookOrderDemo,
  WeakHookDemo, CopyIdsDemo and the table of five tools, in code panels and in one sequence diagram.
- The cost or the limit: CRaC needs Linux, a JDK with CRaC and root rights for CRIU; the folder holds each password;
  jcmd says success also when the checkpoint failed; the AOT cache changes no code and is the first choice.
- The return: seven in the morning, the bar is warm and Barney is at his desk at eight. In your code, look for each
  open connection, each hook with no field and each id that the service makes at its start.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

SPOKEN = [("CRaC", "crack"), ("CRIU", "C R I U"), ("AppCDS", "App C D S"), ("AOT", "A O T"), ("JIT", "jit"),
          ("C1", "C one"), ("C2", "C two"), ("org.crac", "org dot crack")]


def B(say, voice=None, **kw):
    """A beat. The voice spells names that a voice reads badly (CRaC is "crack")."""
    b = {"say": say}
    v = voice or say
    for a, z in sorted(SPOKEN, key=lambda p: -len(p[0])):
        v = v.replace(a, z)
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


HOOKS = seq(["context", "stats reporter", "scan listener", "database pool"], [
    {"from": "context", "to": "stats reporter", "label": "beforeCheckpoint"},
    {"from": "context", "to": "scan listener", "label": "beforeCheckpoint"},
    {"from": "context", "to": "database pool", "label": "beforeCheckpoint"},
    {"from": "context", "to": "context", "label": "write the folder"},
    {"from": "context", "to": "database pool", "label": "afterRestore"},
    {"from": "context", "to": "scan listener", "label": "afterRestore"},
    {"from": "context", "to": "stats reporter", "label": "afterRestore"},
], label="A sequence diagram of HookOrderDemo: the context closes the reporter, the listener and the pool, writes the "
         "folder, and then opens the pool, the listener and the reporter.")

BAR = ["rosie", "barney", "machine"]
HOT = {"machine": {"on": True, "cups": 2}}

STORY = {
    "slug": "boot-04", "lesson": "boot-04", "section": 0,
    "title": "A photo of the warm bar: how CRaC saves a warm JVM, and what it cannot save",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee bar. A woman stands behind a counter, with a large red coffee machine at the back. "
           "An old camera on three legs points at her, and a man waits in front.",
    "legend": [["a coffee", "back"], ["into the photo or out of it", "mine"], ["a telephone call", "ping"],
               ["a thing that fails", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "camera": {"kind": "OldCamera", "at": [-13, 0], "phone": [-8, 0], "name": "Magic camera", "tag": "over"},
        "rosie": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Rosie",
                  "opts": {"sign": "coffee", "shirt": "purple", "skin": "light", "hair": "#8a4b2a", "bun": True, "face": "left"}},
        "barney": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Barney",
                   "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "left", "glasses": True}},
        "machine": {"kind": "CoffeeMachine", "at": [0, 13], "phone": [0, 8], "name": "Coffee machine", "tag": "over"},
        "clock": {"kind": "AlarmClock", "at": [0, -13], "phone": [0, -8], "name": "Seven in the morning"},
        "photo": {"kind": "BigPhoto", "at": [0, -13], "phone": [0, -8], "name": "Photo"},
        "phone": {"kind": "Telephone", "at": [0, -13], "phone": [0, -8], "name": "Milk shop", "opts": {"state": "up"}},
        "bin": {"kind": "Bin", "at": [0, -13], "phone": [0, -8], "name": "Waste bin"},
        "form": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Your questions", "opts": {"rows": [{}, {}, {}, {}]}},
        # added for the deeper steps
        "card": {"kind": "NoteCard", "at": [0, -13], "name": "Rosie's card",
                 "opts": {"title": "coffee", "rows": ["1 grind", "2 press", "3 pour"]}},
        "vault": {"kind": "Vault", "at": [0, -13], "name": "Your safe"},
    },
    "links": {
        "cr": ["camera", "rosie"], "rb": ["rosie", "barney"], "rm": ["rosie", "machine"],
        "kr": ["clock", "rosie", {"variant": "dashed"}], "pr": ["photo", "rosie"], "hr": ["rosie", "phone"],
        "br": ["rosie", "bin", {"variant": "dashed"}], "fr": ["form", "rosie", {"variant": "dashed"}],
        "ar": ["card", "rosie", {"variant": "dashed"}], "vr": ["vault", "rosie", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: a started JVM is still cold
        {"part": 0, "title": "At seven the bar is slow, at eleven quick",
         "chips": ["The first coffees of the day", "The same work, other times", "Barney is late each day"],
         "show": BAR + ["clock"],
         "beats": [
             B("This is your coffee bar on a busy corner. Rosie makes the coffee, and Barney comes in each morning.",
               mark=["rosie", "barney"]),
             B("The bar opens at seven. Barney must be at his desk at eight.",
               mark=["clock"], move=[["rb", "req", 1200, "back"]], notes=[["left", "open at 7, desk at 8", "plain"]]),
             B("At seven, the machine is cold, and Rosie reads each step from a card. The first coffee takes much too long.",
               mark=["machine"], notes=[["right", "the first coffee: slow", "danger"]]),
             B("At eleven, the machine is hot, and her hands know each step. Each coffee is quick.",
               mark=["rosie"], set=HOT, move=[["rb", "back", 600], ["rb", "back", 1800]],
               notes=[["right", "at eleven: quick", "mint"]]),
             B("In the evening, you close the bar. The next morning, it is cold again, and Barney is late.",
               mark=["barney"], set={"machine": {"on": False, "cups": 0}}),
             B("Why is the bar so slow at seven? And can you keep the warm bar for the next morning?",
               mark=["machine"]),
         ]},
        {"part": 0, "title": "A new JVM is seven times slower at first",
         "chips": ["`WarmupDemo`", "Ten equal rounds in a new JVM", "Round 1 is the slowest"],
         "show": BAR + ["clock"],
         "code": {"title": "Output of WarmupDemo", "lines": [
             "round  1:  14,001 us", "round  2:   2,560 us", "round  3:   2,684 us", "round  4:   2,382 us",
             "round  5:   1,947 us", "...", "round 10:   1,886 us"]},
         "beats": [
             B("In the code, your bar is a JVM, a Java Virtual Machine. It is the program that runs your Java code.",
               mark=["rosie"], notes=[["left", "the bar is a JVM", "sand"]]),
             B("A coffee is one round of work. The demo `WarmupDemo` starts a new JVM and does the same round ten times.",
               mark=["machine"], notes=[["right", "10 equal rounds", "plain"]]),
             B("In each round, it checks the last digit of twenty thousand parcel numbers.",
               mark=["machine"], move=[["rb", "back", 400]]),
             B("The first round took fourteen milliseconds. Make a guess: how long did the last round take?",
               mark=["machine"], line=[0], notes=[["left", "round 1: 14 ms", "danger"]]),
             B("The last round took less than two milliseconds. The code was the same in each round, so the JVM changed.",
               mark=["rosie"], set=HOT, line=[6], notes=[["right", "round 10: 1.9 ms", "mint"]]),
         ]},
        {"part": 0, "title": "The card is the interpreter, practice is the JIT",
         "chips": ["Interpreter, C1 and C2", "Hot methods get machine code", "`-Xint` stays slow"],
         "show": ["rosie", "barney", "machine", "card"],
         "code": {"title": "Measured on the test Mac", "lines": [
             "                 round 1     last rounds", "default, C1+C2   14-32 ms    1.9-4.6 ms",
             "-XX:TieredStopAtLevel=1", "  C1 only        12-26 ms    2.8-6.8 ms", "-Xint",
             "  no compiler    130-310 ms  116-245 ms"]},
         "beats": [
             B("At the start, the interpreter runs each method. It reads the bytecode one instruction at a time, as Rosie reads her card.",
               mark=["card"], notes=[["left", "the card is the interpreter", "sand"]]),
             B("The interpreter also counts the calls of each method. A method with many calls is hot.",
               mark=["card"], notes=[["left", "many calls: a hot method", "plain"]]),
             B("For a hot method, C1, the quick compiler, makes machine code. If the method stays hot, C2 makes better machine code.",
               mark=["rosie"], set=HOT, notes=[["right", "C1 quick, C2 better", "plain"]]),
             B("Together, C1 and C2 are the JIT compiler. The time until the hot code is fast is the warm-up.",
               mark=["machine"], line=[1], notes=[["right", "the warm-up", "sand"]]),
             B("With the interpreter only, the flag `-Xint`, each round took more than one hundred milliseconds. No round was quick.",
               voice="With the interpreter only, the flag minus X int, each round took more than one hundred milliseconds. No round was quick.",
               mark=["card"], line=[4, 5], notes=[["left", "-Xint: no quick round", "danger"]]),
             B("With C1 only, the code was soon quick. With C2 too, the last rounds were faster again.",
               mark=["machine"], line=[1, 2, 3]),
         ]},
        {"part": 0, "title": "Other start-up tools leave each JVM cold",
         "chips": ["AppCDS, AOT cache, native image", "Each new JVM compiles again", "Do not throw the warm JVM away"],
         "show": BAR + ["clock"],
         "beats": [
             B("Each new JVM starts cold and does its warm-up again. What do other start-up tools do about it?",
               mark=["machine"]),
             B("AppCDS is an archive of loaded classes. It does nothing for the warm-up.",
               mark=["rosie"], notes=[["left", "AppCDS: no help here", "plain"]]),
             B("The AOT cache of JDK twenty-five gives the compilers the numbers from a training run. So they start earlier, but each new JVM still compiles.",
               mark=["rosie"], notes=[["left", "AOT cache: earlier, still compiles", "plain"]]),
             B("A native image has machine code from the start. But it has no C2 that learns from real work.",
               mark=["machine"], notes=[["right", "native image: no C2", "plain"]]),
             B("One idea is left: do not throw the warm JVM away.",
               mark=["machine"], set=HOT, notes=[["right", "keep the warm JVM", "mint"]]),
         ]},
        # ---- part 1: CRaC saves a warm JVM to disk and brings it back
        {"part": 1, "title": "A photo of the warm bar is a checkpoint",
         "chips": ["`JDK.checkpoint`", "Checkpoint, then restore", "A folder with all the memory"],
         "show": ["camera"] + BAR, "set": HOT,
         "code": {"title": "terminal", "lines": [
             "java -XX:CRaCCheckpointTo=cr \\", "     -jar tracker.jar", "# after real work: write cr, and end",
             "jcmd tracker.jar JDK.checkpoint", "# each start after that:", "java -XX:CRaCRestoreFrom=cr"]},
         "beats": [
             B("Your grandfather left you a magic camera. You can step into its photos, and all is as it was at the click.",
               mark=["camera"]),
             B("So at eleven, with the machine hot, you press the button.",
               mark=["camera"], add=["photo"], set={"camera": {"flash": True}},
               move=[["cr", "mine", 600], ["pr", "mine", 1800, "back"]]),
             B("The next morning, you step into the photo. The bar is warm at once.",
               mark=["photo"], set={"camera": {"flash": False}}, move=[["pr", "mine", 300]]),
             B("In the code, this camera is CRaC: Coordinated Restore at Checkpoint.",
               mark=["camera"], notes=[["left", "the camera is CRaC", "sand"]]),
             B("The click is a checkpoint. The JVM writes its heap, its classes and its machine code into a folder, and ends.",
               mark=["photo"], line=[0, 1, 2, 3], notes=[["left", "checkpoint: into a folder", "plain"]]),
             B("The step into the photo is a restore. It makes a new process from the folder, and the process goes on from the click.",
               mark=["photo"], line=[4, 5], notes=[["right", "restore: from the folder", "mint"]]),
         ]},
        {"part": 1, "title": "A restore starts in tens of milliseconds",
         "chips": ["Time to the first operation", "Measured by the CRaC project", "Not measured on the test Mac"],
         "show": ["camera"] + BAR + ["photo"], "set": HOT,
         "code": {"title": "From the CRaC project, JDK 14", "lines": [
             "time to the first operation:", "              normal start  restore",
             "Spring Boot     3,898 ms     38 ms", "Micronaut       1,001 ms     46 ms",
             "Quarkus           980 ms     33 ms", "a job for XML   4,352 ms     53 ms"]},
         "beats": [
             B("How fast is a restore? The CRaC project measured four programs on a laptop, with an early version.",
               mark=["photo"], line=[0, 1]),
             B("A normal start of Spring Boot needed three thousand eight hundred ninety-eight milliseconds to its first operation.",
               mark=["barney"], line=[2], notes=[["left", "Spring Boot: 3,898 ms", "danger"]]),
             B("The restore needed thirty-eight milliseconds.",
               mark=["photo"], line=[2], move=[["pr", "mine", 200]], notes=[["right", "restore: 38 ms", "mint"]]),
             B("The other three programs needed between thirty-three and fifty-three milliseconds after a restore.",
               mark=["photo"], line=[3, 4, 5]),
             B("These times come from the documentation of the project. The test Mac has no JDK with CRaC.",
               mark=["camera"]),
         ]},
        {"part": 1, "title": "The camera has a price, and the photo is black",
         "chips": ["A JDK with CRaC, on Linux", "CRIU needs root rights", "Each password is in the folder"],
         "show": ["camera"] + BAR, "set": HOT,
         "beats": [
             B("The camera has a price. CRaC is not in the normal OpenJDK.",
               mark=["camera"]),
             B("You need a JDK that has it, such as a Zulu build from Azul. And it works only on Linux.",
               mark=["camera"], notes=[["left", "a JDK with CRaC, Linux", "sand"]]),
             B("On Linux, it uses the tool CRIU to save the process. CRIU needs the rights of the user root.",
               mark=["camera"], notes=[["left", "CRIU: root rights", "plain"]]),
             B("The processor at the restore must have the same features as at the checkpoint.",
               mark=["camera"]),
             B("And each photo shows all, also the key of your safe. The folder has all the memory, with each password in it.",
               add=["vault"], mark=["vault"], notes=[["right", "the folder holds secrets", "danger"]]),
             B("Keep the folder as safe as a heap dump. Then you look at your own first photo.",
               mark=["vault"]),
             B("It is black.",
               remove=["vault"], add=["photo"], set={"photo": {"black": True}}, mark=["photo"],
               notes=[["right", "the photo is black", "danger"]]),
         ]},
        # ---- part 2: resources must let go before the checkpoint
        {"part": 2, "title": "A telephone call cannot go into the photo",
         "chips": ["`Resource` of `org.crac`", "Close before, open after", "One open socket stops all"],
         "show": ["camera"] + BAR + ["phone"], "set": HOT,
         "code": {"title": "DepotPool.java", "lines": [
             "class DepotPool implements Resource {", "  DepotPool() {",
             "    Core.getGlobalContext().register(this);", "  }",
             "  beforeCheckpoint(c) { closeAll(); }", "  afterRestore(c)     { connect(); }", "}"]},
         "beats": [
             B("Why black? At the click, Rosie had the telephone in her hand, and the milk shop was on the line.",
               mark=["phone"], move=[["hr", "ping", 300], ["hr", "kill", 2000]]),
             B("The milk shop is in another place. Its end of the call cannot be in your photo.",
               mark=["phone"], notes=[["right", "the other end: not in the photo", "danger"]]),
             B("In the code, a call is an open connection, such as a socket or a file. A checkpoint stops when one is open.",
               mark=["phone"], notes=[["left", "a call is a connection", "sand"]]),
             B("So your code must close them first. That is the word coordinated in the name.",
               mark=["rosie"]),
             B("Before the click, Rosie ends the call. After the step into the photo, she calls the milk shop again.",
               mark=["rosie"], set={"phone": {"state": "down"}}, move=[["hr", "ping", 1800]],
               notes=[["right", "end the call, then click", "mint"]]),
             B("In the code, your class implements the interface `Resource` of the library `org.crac`.",
               mark=["rosie"], set={"phone": {"state": "up"}}, line=[0]),
             B("It registers itself at the global context. The context is the list of all resources.",
               mark=["rosie"], line=[1, 2]),
             B("CRaC calls `beforeCheckpoint` before the click, and `afterRestore` after the restore.",
               voice="crack calls before checkpoint before the click, and after restore after the restore.",
               mark=["phone"], line=[4, 5]),
         ]},
        {"part": 2, "title": "The last one registered closes first",
         "chips": ["`HookOrderDemo`", "Close in reverse, open in order", "A listener with no pool"],
         "show": ["camera"] + BAR + ["phone"], "set": HOT,
         "flat": {"svg": HOOKS},
         "beats": [
             B("Your real service has three parts with a connection: a database pool, a scan listener and a stats reporter.",
               hi=["p:database pool", "p:scan listener", "p:stats reporter"], n=0),
             B("The service made the pool first. The listener saves each scan through the pool, so it came after the pool.",
               hi=["p:database pool", "p:scan listener"], n=0),
             B("At the checkpoint, the context calls the last registered resource first. The reporter closes, then the listener, then the pool.",
               hi=["m0", "m1", "m2"], n=3),
             B("With all connections closed, the JVM writes the folder.",
               hi=["m3"], n=4),
             B("After the restore, the order turns around. The pool opens first, so the listener has a pool when it starts again.",
               hi=["m4", "m5", "m6"], n=7),
             B("Rosie does the same. Before the click, she takes no new order, and then she ends the call.",
               hi=["m1", "m2"], n=7),
         ]},
        {"part": 2, "title": "One open socket refuses the checkpoint",
         "chips": ["`HookOrderDemo leak`", "`afterRestore` still runs", "`jcmd` says success"],
         "show": ["camera"] + BAR + ["phone"], "set": HOT,
         "code": {"title": "Output of HookOrderDemo leak", "lines": [
             "checkpoint requested", "  beforeCheckpoint: stats reporter", "  beforeCheckpoint: scan listener",
             "  beforeCheckpoint: database pool", "  -- checkpoint refused, still open:", "     [stats reporter] --",
             "  afterRestore:     database pool", "  afterRestore:     scan listener"]},
         "beats": [
             B("With the argument leak, the stats reporter forgets to close its socket.",
               mark=["phone"], line=[1], move=[["hr", "ping", 300]]),
             B("The model refuses the checkpoint and names the open socket.",
               mark=["camera"], line=[4, 5], move=[["cr", "kill", 300]], notes=[["left", "refused: still open", "danger"]]),
             B("It still calls `afterRestore` for each part, so the service goes on as before. The real context does the same.",
               mark=["rosie"], line=[6, 7], notes=[["right", "the service goes on", "mint"]]),
             B("A file with rules can tell CRaC to close or to ignore an open file. Use it only for a library that you cannot change.",
               mark=["camera"]),
             B("Be careful with the tool `jcmd`. It says that the command executed successfully, also when the checkpoint failed.",
               voice="Be careful with the tool J command. It says that the command executed successfully, also when the checkpoint failed.",
               mark=["camera"], notes=[["left", "Command executed successfully", "danger"]]),
             B("Only the console of your service shows the open file or socket. So add a test to the build: checkpoint, restore, and send a real request.",
               mark=["barney"], move=[["rb", "req", 300, "back"]], notes=[["right", "test: restore, then a request", "mint"]]),
         ]},
        # ---- part 3: keep the hook in a field
        {"part": 3, "title": "The cleaner throws the loose paper away",
         "chips": ["A hook with no field", "A weak reference", "The hook never runs"],
         "show": ["camera"] + BAR + ["bin"], "set": HOT,
         "code": {"title": "Output of WeakHookDemo", "lines": [
             "hooks in the context:           2", "hooks after a collection:       1",
             "pool with the hook in a field:  closed", "pool with no field:             still open"]},
         "beats": [
             B("Rosie writes her rule on a piece of paper: end each call before the click.",
               mark=["rosie"]),
             B("The paper lies on the counter, and nobody holds it. In the evening, the cleaner throws it away.",
               mark=["bin"], move=[["br", "kill", 900]], notes=[["right", "nobody holds the paper", "danger"]]),
             B("The next click comes, and nobody ends the call. The photo is black again.",
               mark=["camera"], set={"camera": {"flash": True}}, move=[["cr", "kill", 600]]),
             B("In the code, the paper is your hook, and the cleaner is the garbage collector.",
               mark=["bin"], set={"camera": {"flash": False}}, notes=[["left", "the cleaner is the GC", "sand"]]),
             B("The global context holds each hook with a weak reference. A weak reference does not keep an object alive.",
               mark=["bin"], notes=[["left", "the context holds it weakly", "plain"]]),
             B("`WeakHookDemo` registers two hooks and runs a garbage collection. Make a guess: how many hooks are left?",
               mark=["bin"], line=[0]),
             B("One hook is left. The pool with no field stays open, and nobody closes its connections.",
               mark=["bin"], line=[1, 3], notes=[["right", "after a collection: 1 of 2", "danger"]]),
         ]},
        {"part": 3, "title": "The paper goes into her apron",
         "chips": ["`private final Resource hook`", "The field keeps the hook alive", "Kotlin: hook above `init`"],
         "show": ["camera"] + BAR, "set": HOT,
         "code": {"title": "DepotPool.java and .kt", "lines": [
             "private final Resource hook =", "    new Resource() { ... };", "DepotPool() {",
             "  Core.getGlobalContext().register(hook);", "}", "// Kotlin: the hook above the init block",
             "private val hook = object : Resource {...}", "init { register(hook) }"]},
         "beats": [
             B("So Rosie puts the paper into her apron. In the code, the apron is a field of your own object.",
               mark=["rosie"], notes=[["left", "the apron is a field", "sand"]]),
             B("The service holds the pool, and the pool holds its hook in a field. Now the garbage collector leaves the hook alone.",
               mark=["rosie"], line=[0, 1, 2, 3], notes=[["right", "the hook in a field: closed", "mint"]]),
             B("Why a weak reference at all? The context has no method to remove a resource.",
               mark=["rosie"]),
             B("With a strong reference, each closed pool stays in memory for all time.",
               mark=["rosie"]),
             B("Here the lost hook is good luck, because the checkpoint fails and you see it. A lost hook that makes a new id fails with no message.",
               mark=["camera"]),
             B("Kotlin has one more trap. It runs properties and init blocks from the top to the bottom, so write the hook above the init block.",
               mark=["rosie"], line=[5, 6, 7]),
         ]},
        # ---- part 4: each copy needs its own values
        {"part": 4, "title": "Ten bars from one photo give one ticket",
         "chips": ["`CopyIdsDemo`", "All copies, one memory", "Two events with one number"],
         "show": ["camera"] + BAR + ["photo"], "set": {**HOT, "photo": {"n": 3}},
         "code": {"title": "Output of CopyIdsDemo", "lines": [
             "with no hook:", "  copy 1: event 0fb51b12-42, wait 26 ms",
             "  copy 2: event 0fb51b12-42, wait 26 ms", "  copy 3: event 0fb51b12-42, wait 26 ms"]},
         "beats": [
             B("Now the photo is good, and the bar is busy. So you make ten bars from one photo.",
               mark=["photo"], move=[["pr", "mine", 300]]),
             B("The next morning, ten bars open at once, each one warm. In each bar, Rosie thinks that the next ticket is forty-two.",
               mark=["rosie"], notes=[["left", "ten bars: ticket 42", "plain"]]),
             B("Barney goes to pay, and a stranger has the same number.",
               mark=["barney"], move=[["rb", "kill", 300]], notes=[["right", "two people, one number", "danger"]]),
             B("In the code, all copies come from one folder, so they start with the same memory.",
               mark=["photo"]),
             B("`CopyIdsDemo` writes the state of a service into bytes one time, and makes three copies from these bytes. Are the event ids different?",
               mark=["photo"], line=[0]),
             B("The three copies have the same id. The random wait is the same too, because the state of the random numbers is also in memory.",
               mark=["photo"], line=[1, 2, 3], notes=[["left", "copy 1 to 3: 0fb51b12-42", "danger"]]),
         ]},
        {"part": 4, "title": "Each copy writes its own name after the restore",
         "chips": ["`afterRestore` makes new values", "A new id, a new `Random`", "SnapStart has the same idea"],
         "show": ["camera"] + BAR + ["photo"], "set": {**HOT, "photo": {"n": 3}},
         "code": {"title": "CopyIdsDemo.java", "lines": [
             "void afterRestore() {", "  instanceId = UUID.randomUUID()", "      .toString().substring(0, 8);",
             "  jitter = new Random();", "}", "// with afterRestore:",
             "//   copy 1: event 12f72a77-42, wait 226 ms", "//   copy 2: event 640ce690-42, wait 101 ms"]},
         "beats": [
             B("So each bar writes its own name in front of the number, at once after the step into the photo.",
               mark=["rosie"], notes=[["left", "a name for each bar", "mint"]]),
             B("In the code, `afterRestore` makes a new id and a new `Random` for this copy.",
               mark=["rosie"], line=[0, 1, 2, 3, 4]),
             B("Now each copy has a different id and a different wait. The ticket number is still forty-two, and that is correct here.",
               mark=["photo"], line=[6, 7], notes=[["right", "12f72a77-42, 640ce690-42", "mint"]]),
             B("Look for these values in your service: an id of this copy, a random number generator, and a counter that other systems see.",
               mark=["rosie"]),
             B("Look also for a token with an end time, the name of the computer, and a time that the service read at its start.",
               mark=["rosie"]),
             B("AWS Lambda has the same idea in SnapStart. It uses the same two methods, in the same order.",
               voice="A W S Lambda has the same idea in SnapStart. It uses the same two methods, in the same order.",
               mark=["camera"], notes=[["left", "SnapStart: same two methods", "plain"]]),
         ]},
        # ---- part 5: choosing a start-up strategy
        {"part": 5, "title": "Many shops need only a good evening",
         "chips": ["The AOT cache", "No change of your code", "A camera for a small gain"],
         "show": ["camera"] + BAR + ["form"], "set": HOT,
         "beats": [
             B("The magic camera costs work, and each photo holds your secrets. Is it the right tool for each shop?",
               mark=["camera"]),
             B("Many shops only need a good evening. They put the things ready, and the next start is quicker.",
               mark=["form"], move=[["fr", "req", 300]]),
             B("In the code, that is the AOT cache. It changes no code, and a wrong cache does not stop your program.",
               mark=["form"], set={"form": {"rows": [{"mark": "ok"}, {}, {}, {}]}},
               notes=[["left", "AOT cache: no code change", "mint"]]),
             B("In our measurement, the AOT cache brought the first answer after eighty-two milliseconds, in place of one hundred ten.",
               mark=["form"], notes=[["right", "82 ms in place of 110", "mint"]]),
         ]},
        {"part": 5, "title": "Ask four questions, and stop at yes",
         "chips": ["Five tools, five prices", "Measure first", "The cheapest tool that is enough"],
         "show": ["camera"] + BAR + ["form"], "set": HOT,
         "flat": {"code": {"title": "Five start-up tools", "lines": [
             "tool          you need                change of your code",
             "nothing       any JDK                 none",
             "AppCDS        JDK 13 or later         none",
             "AOT cache     JDK 24, better 25.0.4   none",
             "native image  GraalVM or Mandrel      metadata, static code",
             "CRaC          Linux, a JDK with CRaC  two methods for each",
             "                                      connection",
             "",
             "the price:",
             "nothing       the full start",
             "AppCDS        one more step in the build",
             "AOT cache     a training run for each JAR",
             "native image  a long build, less speed at full load",
             "CRaC          rights for CRIU, a folder with secrets"]}},
         "beats": [
             B("Here are five start-up tools, from the cheapest to the most work. Ask four questions in order, and stop at the first yes.",
               line=[0]),
             B("First: does the service start only now and then, and nobody waits for it? Then do nothing.",
               line=[1, 9]),
             B("Second: is the start quick enough with an archive? Then make an AOT cache on JDK twenty-five, or AppCDS on JDK twenty-one.",
               line=[2, 3]),
             B("Third: must it start in a few milliseconds, or is memory your limit? Then try a native image.",
               line=[4, 12]),
             B("Fourth: must each new copy have its full speed at once, on a Linux machine that you control? Then try CRaC.",
               line=[5, 6, 13]),
             B("The last two tools can win much more, but each has a limit to test. A native image does not find a class that nobody listed.",
               line=[4]),
             B("AppCDS and an AOT cache are two forms of one thing, so take one. A native image has no JVM, so the other tools do not fit it.",
               line=[2, 3, 4]),
         ]},
        {"part": 5, "title": "At seven the bar is warm",
         "chips": ["A night job of 40 minutes", "Measure who waits", "Close, keep, make new"],
         "show": BAR + ["clock"], "set": HOT,
         "beats": [
             B("One case to try. A job runs each night for forty minutes, and its start takes four seconds.",
               mark=["machine"], notes=[["left", "40 min of work, 4 s start", "plain"]]),
             B("Which tool does it need? It needs none, because the start is less than one percent of the time.",
               mark=["machine"], notes=[["right", "start: less than 1%", "mint"]]),
             B("And a native image can make the forty minutes longer.",
               mark=["machine"]),
             B("Back in your coffee bar, it is seven again. The bar is warm, and Barney gets his coffee at once.",
               mark=["clock"], move=[["rb", "back", 300]]),
             B("At eight, Barney is at his desk.",
               mark=["barney"], notes=[["right", "at the desk at 8", "mint"]]),
             B("In your code, look for each open connection, and for each hook with no field.",
               mark=["rosie"], notes=[["left", "close it, keep it in a field", "sand"]]),
             B("Look also for each id that the service makes at its start. And ask: how often does it start, and who waits?",
               mark=["barney"], notes=[["left", "who waits for the start?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/boot-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
