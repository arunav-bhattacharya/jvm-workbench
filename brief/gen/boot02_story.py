#!/usr/bin/env python3
"""The story video of boot-02, "Class data sharing and Project Leyden's AOT cache": writes content/story/boot-02.json
(rules: brief/STORY.md).

The plan:
- The place: your fire station at night. The bell rings, and a kitchen burns at the end of the town.
- The people: Ross (he drives the engine: the program at each start) and Ivy (the leader of the crew: the training
  run and the build).
- The stake: each second before the water comes, the fire grows.
- The steps of the idea: the CDS archive of the JDK; AppCDS for your own classes; the AOT cache of Project Leyden
  (train, assemble, run); train with real work; a new JAR needs a new cache; a cache fits one JDK and one set of
  flags (the six parts of the lesson, in order).
- The first fix that fails: a drill with no water (a training with no request); then a new street plan with the same
  cover (a new JAR with the same size and time), and the old plan stays on the wall.
- The turn: a drill with real hoses and water (a training with requests); a new plan after each new street plan (a
  new cache in the same build step); one start in the build with -XX:AOTMode=on.
- The real thing: java -version with and without the archive, ArchiveLadder, the commands, TrainingDemo,
  StaleCacheDemo and CacheFitDemo, in code panels, with the numbers of the test Mac.
- The cost or the limit: static code still runs at each start; the cache knows only what the training did; a refused
  cache takes the archive of the JDK away too; a cache fits all or nothing, with only a short warning.
- The return: the water comes before the fire reaches the roof. In your code, look for the build step that makes the
  cache, the requests of the training, and a start that proves the cache fits.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/boot-02.json").read_text())["stage"]

SPELL = [(r"\bJVM\b", "J V M"), (r"\bJDK\b", "J D K"), (r"\bJIT\b", "jit"), (r"\bAppCDS\b", "app C D S"),
         (r"\bCDS\b", "C D S"), (r"\bAOT\b", "A O T"), (r"\bJAR\b", "jar"), (r"\bJARs\b", "jars"),
         (r"\bZGC\b", "Z G C"), (r"\bJEP\b", "jep")]


def B(say, voice=None, **kw):
    b = {"say": say}
    v = voice or say
    for a, w in SPELL:
        v = re.sub(a, w, v)
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


THINGS = json.loads(json.dumps(ST["things"]))
SLOTS = dict(ST["slots"])
SLOTS.update({"low2": {"wide": [0, 160]}})
CORE = ["coats", "engine", "fire", "ivy"]
PLAN3 = {"rows": [{"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}]}
PLAN4 = {"rows": [{"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}]}

STORY = {
    "slug": "boot-02", "lesson": "boot-02", "section": 0,
    "title": "A fire station at night: CDS, AppCDS and the AOT cache of Project Leyden",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": ST["links"],
    "steps": [
        # ---- part 0: the archive of the JDK
        {"part": 0, "title": "The engine comes packed from the factory",
         "chips": ["The bell at night", "One thing is ready", "Each second counts"],
         "show": CORE + ["box"],
         "beats": [
             B("It is night, and the bell rings in your fire station. A kitchen burns at the end of the town.",
               mark=["fire"], set={"engine": {"lamp": True}}),
             B("Each second before the water comes, the fire grows. Ross drives the engine, and Ivy leads the crew.",
               mark=["engine", "ivy"]),
             B("One thing is ready. The engine came from the factory with each hose in its place.",
               mark=["box"], move=[["be", "mine", 1000]]),
             B("But the coats of the crew lie in a box, and Ross must start the motor at each alarm.",
               mark=["coats"]),
         ]},
        {"part": 0, "title": "The JDK ships hundreds of classes, ready",
         "chips": ["`lib/server/classes.jsa`", "Class data sharing, CDS", "383 of 383 from the archive"],
         "show": CORE + ["box"],
         "set": {"engine": {"lamp": True}},
         "code": {"title": "java -version, JDK 25, test Mac", "lines": [
             "default:      383 classes loaded,",
             "              383 from the archive",
             "-Xshare:off:  398 classes loaded,",
             "              each one parsed"]},
         "beats": [
             B("In the code, the engine is your program at each start. The packing of the factory is the archive of the JDK.",
               mark=["box"], notes=[["low", "the packing: the JDK archive", "sand"]]),
             B("The archive is one file in the JDK. It holds about one thousand five hundred classes, in the form that the JVM uses in memory.",
               mark=["box"], notes=[["left", "classes.jsa: about 1,500 classes", "plain"]]),
             B("This is class data sharing, or CDS. At the start, the JVM maps the file, so it does not look for these classes or parse them.",
               mark=["engine"]),
             B("Java version alone loads three hundred eighty-three classes, and all of them come from the archive.",
               mark=["box"], line=[0, 1], notes=[["right", "383 of 383 from the archive", "mint"]]),
             B("With the archive off, it loads three hundred ninety-eight classes, and parses each one.",
               mark=["engine"], line=[2, 3]),
         ]},
        {"part": 0, "title": "Ross still starts the motor at each alarm",
         "chips": ["Five steps make a class ready", "The archive saves steps 1 to 3", "Static code runs each time"],
         "show": CORE + ["box"],
         "set": {"engine": {"lamp": True}},
         "code": {"title": "A class gets ready in five steps", "lines": [
             "1 find the bytes of the class",
             "2 parse them",
             "3 verify them, if not trusted",
             "4 run the static code (first use)",
             "5 compile hot methods, much later",
             "",
             "a CDS archive saves steps 1 to 3"]},
         "beats": [
             B("Does an archive also run your static code? Make a guess.",
               mark=["engine"]),
             B("No. A CDS archive saves the first three steps: find, parse and verify.",
               mark=["box"], line=[0, 1, 2, 6]),
             B("The static code runs at each start, and the JIT compiles the hot methods at each start. That is the motor that Ross starts.",
               mark=["engine"], line=[3, 4], notes=[["right", "static code: each start", "danger"]]),
             B("So a static table that takes two hundred milliseconds still takes two hundred milliseconds with an archive.",
               mark=["engine"], line=[3]),
             B("And the archive of the JDK has only classes of the JDK. Your own classes still come from the JAR.",
               mark=["coats"], notes=[["left", "your classes: from the JAR", "plain"]]),
         ]},
        # ---- part 1: AppCDS
        {"part": 1, "title": "After one drill, the coats hang ready",
         "chips": ["AppCDS", "One more run, no new code", "JDK 10 and later"],
         "show": CORE + ["box"],
         "set": {"engine": {"lamp": True}},
         "code": {"title": "AppCDS, two commands", "lines": [
             "# the training run",
             "java -XX:ArchiveClassesAtExit=app.jsa \\",
             "     -cp service.jar Main",
             "# each start after that",
             "java -XX:SharedArchiveFile=app.jsa \\",
             "     -cp service.jar Main"]},
         "beats": [
             B("Ivy calls the crew to a drill. She hangs up each coat that somebody used.",
               mark=["ivy"], set={"coats": {"coats": 3}}, move=[["ie", "write", 1200]]),
             B("At the next alarm, nobody looks into a box.",
               mark=["coats"], move=[["ce", "mine", 500], ["ce", "mine", 1500]]),
             B("In the code, the drill is a training run, and the hooks are a second archive for your own classes. Its name is AppCDS.",
               mark=["coats"], notes=[["low", "the hooks: AppCDS", "sand"]]),
             B("One run writes the archive at its end. Each later start uses it.",
               mark=["ivy"], line=[0, 1, 2, 3, 4, 5]),
             B("You change no code. AppCDS is in OpenJDK since version ten, so it also works on JDK twenty-one.",
               mark=["engine"]),
         ]},
        {"part": 1, "title": "One class is left, and the answer comes sooner",
         "chips": ["`ArchiveLadder`", "813 of 814 from an archive", "Two files together"],
         "show": CORE + ["box"],
         "set": {"engine": {"lamp": True}, "coats": {"coats": 3}},
         "code": {"title": "Output of ArchiveLadder", "lines": [
             "setup             loaded  from archive",
             "no sharing           895             0",
             "default CDS          883           857",
             "AppCDS (dynamic)     814           813",
             "AOT cache            945           945"]},
         "beats": [
             B("A demo packs a small program into a JAR, and counts the classes of four kinds of start.",
               mark=["engine"], line=[0]),
             B("With the archive of the JDK, twenty-six classes did not come from it. Most of them are made for lambdas.",
               mark=["coats"], line=[2], notes=[["left", "JDK archive: 857 of 883", "sand"]]),
             B("With AppCDS, one class is left.",
               mark=["coats"], line=[3], notes=[["right", "AppCDS: 813 of 814", "mint"]]),
             B("The archive of this demo has only two hundred twenty-nine thousand bytes. The JVM uses it together with the archive of the JDK.",
               mark=["box"]),
             B("For the parcel service, the slowest run went from three hundred twenty-nine to one hundred sixty-seven milliseconds to the first answer.",
               mark=["fire"], notes=[["low", "329 ms to 167 ms", "mint"]]),
         ]},
        {"part": 1, "title": "Hooks need JAR files, in one order",
         "chips": ["No folder of class files", "The same JARs, the same order", "`-XX:+AutoCreateSharedArchive`"],
         "show": CORE,
         "set": {"engine": {"lamp": True}, "coats": {"coats": 3}},
         "code": {"title": "The rules of the file", "lines": [
             "-cp classes/  # a folder: at the end",
             "Cannot have non-empty directory",
             "  in paths",
             "",
             "# JDK 19: one command, it writes the",
             "# archive at the end of the first run",
             "-XX:+AutoCreateSharedArchive"]},
         "beats": [
             B("The rules for the file are strict. The class path must contain JAR files.",
               mark=["coats"]),
             B("With a folder of class files, the training run stops at its end. The JVM says that it cannot have a directory.",
               mark=["ivy"], line=[0, 1, 2], notes=[["left", "a folder: no archive", "danger"]]),
             B("The JARs must also be the same, and in the same order.",
               mark=["coats"]),
             B("From JDK nineteen, one flag does all this in one command. It writes the archive at the end of the first run.",
               mark=["ivy"], line=[4, 5, 6]),
             B("That is good on your own computer. It is bad for a server that starts from a disk it cannot write to.",
               mark=["engine"], notes=[["right", "a server with no write: bad", "sand"]]),
         ]},
        # ---- part 2: the AOT cache
        {"part": 2, "title": "Ivy writes one plan from her notes",
         "chips": ["Train, assemble, run", "`-XX:AOTCacheOutput`", "AOT means ahead of time"],
         "show": CORE + ["plan"],
         "set": {"engine": {"lamp": True}, "coats": {"coats": 3}},
         "code": {"title": "JDK 25, two commands", "lines": [
             "# training and assembly",
             "java -XX:AOTCacheOutput=app.aot \\",
             "     -cp service.jar Main",
             "# each start after that",
             "java -XX:AOTCache=app.aot \\",
             "     -cp service.jar Main",
             "log: Launching child process",
             "     AOTCache creation is complete"]},
         "beats": [
             B("The crew leaves sooner. But in the engine, each one still asks: what do I do first?",
               mark=["engine"], move=[["ef", "req", 600]]),
             B("So Ivy takes notes in the drill: who goes where, and who hands what to whom.",
               mark=["ivy"], move=[["ie", "write", 900], ["ie", "write", 2100]]),
             B("When the crew is in bed, she makes one plan from her notes. At the next alarm, it hangs on the wall.",
               mark=["plan"], set={"plan": PLAN3}, move=[["ep", "write", 700]]),
             B("In the code, the plan is the AOT cache of JDK twenty-five. AOT means ahead of time.",
               mark=["plan"], notes=[["low", "the plan: the AOT cache", "sand"]]),
             B("In the training, your program runs, and the JVM writes down what it loads and links.",
               mark=["ivy"], line=[0, 1, 2]),
             B("In the assembly, a second JVM makes the cache from these notes. In production, each start maps the cache.",
               mark=["plan"], line=[3, 4, 5, 6, 7]),
         ]},
        {"part": 2, "title": "The plan keeps links, lambdas and profiles",
         "chips": ["Linked classes", "Lambdas, ready", "945 classes before main"],
         "show": CORE + ["plan"],
         "set": {"engine": {"lamp": True}, "coats": {"coats": 3}, "plan": PLAN3},
         "code": {"title": "In the cache, and not in AppCDS", "lines": [
             "linked classes  each name of a called",
             "                method is a pointer",
             "lambdas         their classes, ready",
             "profiles        (JDK 25) which methods",
             "                are hot, for the JIT",
             "",
             "ArchiveLadder, AOT cache:",
             "  945 loaded, 945 from the cache"]},
         "beats": [
             B("What is in the cache that AppCDS does not have? First, linked classes.",
               mark=["plan"], line=[0, 1]),
             B("A class file names the methods that it calls. Linking replaces each name with a pointer, and normally this happens at the first call.",
               mark=["plan"], line=[0, 1]),
             B("Second, lambdas. Without the cache, the JVM makes a class for each lambda at its first use.",
               mark=["plan"], line=[2]),
             B("Third, profiles. They tell the JIT compiler which methods are hot, so it can start earlier.",
               mark=["plan"], line=[3, 4]),
             B("With the cache, the JVM loaded nine hundred forty-five classes, all of them from the cache, before main runs.",
               mark=["engine"], line=[6, 7], notes=[["right", "945 of 945 from the cache", "mint"]]),
             B("You change no code. Classes from a class loader of your own are not in the cache, and they load in the normal way.",
               mark=["coats"]),
         ]},
        {"part": 2, "title": "Project Leyden adds a step in each JDK",
         "chips": ["JEP 483, 514, 515, 516", "Machine code: later", "24 and 26: from the JEPs"],
         "show": CORE + ["plan"],
         "set": {"engine": {"lamp": True}, "coats": {"coats": 3}, "plan": PLAN3},
         "code": {"title": "Project Leyden", "lines": [
             "JDK 24  the AOT cache, two commands",
             "        (JEP 483)",
             "JDK 25  one command (JEP 514),",
             "        profiles (JEP 515)",
             "JDK 26  works with ZGC (JEP 516)",
             "later   machine code in the cache",
             "        (JEP 544, not released)"]},
         "beats": [
             B("Project Leyden makes this, one step for each version of the JDK.",
               mark=["plan"]),
             B("JDK twenty-four brought the cache, in two commands. JDK twenty-five brought one command, and the profiles.",
               mark=["plan"], line=[0, 1, 2, 3]),
             B("JDK twenty-six adds a cache that also works with the Z garbage collector.",
               voice="JDK twenty-six adds a cache that also works with the Z garbage collector.",
               mark=["plan"], line=[4]),
             B("Machine code in the cache comes later. It is not in a release yet.",
               mark=["engine"], line=[5, 6]),
             B("The lines for JDK twenty-four and twenty-six are from the proposals, and not from a run on the test Mac.",
               mark=["plan"], line=[0, 4]),
         ]},
        # ---- part 3: train with real work
        {"part": 3, "title": "The drill had no water",
         "chips": ["`TrainingDemo`: two caches", "A start and a stop only", "With two requests"],
         "show": CORE + ["plan"],
         "set": {"engine": {"lamp": True}, "coats": {"coats": 3}, "plan": PLAN3},
         "code": {"title": "TrainingDemo, six runs", "lines": [
             "the first request of a new start:",
             "",
             "training: start, stop",
             "  1 to 6 ms shorter (five runs),",
             "  14 ms longer (one run)",
             "training: start, 2 requests, stop",
             "  18 to 39 ms shorter"]},
         "beats": [
             B("The engine arrives early. Then the crew stands in front of the fire, and no water comes.",
               mark=["fire"], move=[["ef", "req", 300]]),
             B("In the drill, they sat down in the engine and got out again. Nobody opened the water.",
               mark=["engine"]),
             B("The plan knows only what the drill did. In the code, the cache knows only what the training used.",
               mark=["plan"], notes=[["low", "only what the training did", "sand"]]),
             B("A demo makes two caches. The first training only starts and stops the service, and the second one also sends two requests.",
               mark=["ivy"], line=[2, 5]),
             B("The first cache made the first request one to six milliseconds shorter in five runs, and fourteen milliseconds longer in one.",
               mark=["plan"], line=[3, 4], notes=[["left", "only a start: little", "danger"]]),
             B("The second cache made the first request eighteen to thirty-nine milliseconds shorter.",
               mark=["engine"], set={"engine": {"water": True, "lamp": True}, "plan": PLAN4}, line=[6],
               notes=[["right", "with requests: 18 to 39 ms", "mint"]]),
         ]},
        {"part": 3, "title": "A good drill has real hoses and water",
         "chips": ["`SIGTERM` writes the cache", "Test systems, not the real ones", "Train in the build"],
         "show": CORE + ["plan"],
         "set": {"engine": {"lamp": True, "water": True}, "coats": {"coats": 3}, "plan": PLAN4},
         "code": {"title": "Train a service that never ends", "lines": [
             "kill <pid>      # SIGTERM: the cache",
             "                # is written at exit",
             "kill -9 <pid>   # no chance to write",
             "",
             "# JDK 26: while the service runs",
             "jcmd <pid> AOT.end_recording"]},
         "beats": [
             B("So the next drill has real hoses and real water, in an old house outside the town.",
               mark=["engine"], move=[["ep", "write", 900]]),
             B("To train a service that never ends, stop it in the normal way. The JVM writes the cache at its exit.",
               mark=["ivy"], line=[0, 1]),
             B("An exit by the signal term is enough. Kill minus nine ends the process with no chance to write.",
               mark=["ivy"], line=[0, 2], notes=[["left", "kill -9: no cache", "danger"]]),
             B("From JDK twenty-six, one command writes the cache while the service runs.",
               mark=["ivy"], line=[4, 5]),
             B("A good training uses each important kind of request, and the same JARs in the same order. It talks to test systems, and it runs in the build.",
               mark=["plan"], notes=[["right", "real requests, test systems", "mint"]]),
             B("A path that the training never used loads from the JAR, as with no cache. Only this path is slower at first.",
               mark=["coats"]),
             B("Quarkus three point forty trains the cache with your integration tests. The test Mac did not measure this.",
               mark=["plan"]),
         ]},
        # ---- part 4: a new JAR needs a new cache
        {"part": 4, "title": "The new street plan has the old cover",
         "chips": ["`StaleCacheDemo`", "Size and time of the JAR", "The old code runs, no warning"],
         "show": CORE + ["street"],
         "set": {"engine": {"lamp": True, "water": True}, "coats": {"coats": 3}},
         "code": {"title": "Output of StaleCacheDemo", "lines": [
             "        the JAR        prints  archived",
             "AppCDS  the same       ONE     469",
             "AppCDS  another size   TWO     532",
             "AppCDS  same size+time ONE     469",
             "AOT     the same       ONE     820",
             "AOT     another size   TWO       0",
             "AOT     same size+time ONE     820"]},
         "beats": [
             B("Now the town closes a bridge, and prints a new street plan. It has the same size and the same date on its cover.",
               mark=["street"]),
             B("Ivy looks at the cover only. She sees no difference, and the old plan stays on the wall.",
               mark=["ivy"], move=[["se", "write", 1200]]),
             B("So Ross drives to the closed bridge, with the lamp on, very fast.",
               mark=["engine"], set={"street": {"closed": True}}, move=[["ef", "kill", 600]]),
             B("In the code, the street plan is your JAR. The JVM compares only the size and the time of the file with its notes.",
               mark=["street"], notes=[["low", "the street plan: your JAR", "sand"]]),
             B("A demo prints version one, and then builds a new JAR with a fix. With the same size and time, the JVM ran the old code.",
               mark=["street"], line=[3, 6], notes=[["left", "same size and time: ONE", "danger"]]),
             B("It printed no warning. JDK twenty-one, twenty-five and twenty-seven all did this.",
               mark=["engine"], line=[6]),
         ]},
        {"part": 4, "title": "Make a new cache with each new JAR",
         "chips": ["Fixed file times in builds", "A refused cache: 0 classes", "25.0.4 and 26.0.2"],
         "show": CORE + ["street"],
         "set": {"engine": {"lamp": True, "water": True}, "coats": {"coats": 3}, "street": {"closed": True}},
         "code": {"title": "When the size changes", "lines": [
             "AppCDS: archive refused,",
             "  JDK archive stays: 532 classes",
             "AOT:    cache refused,",
             "  nothing is left:     0 classes",
             "",
             "JDK 25.0.0 to 25.0.3, 26.0.0 to 26.0.1:",
             "  a changed JAR is not refused",
             "  (JDK-8377932; fix in 25.0.4, 26.0.2)"]},
         "beats": [
             B("This happens in real work. Many build tools give each file one fixed time, so two builds give equal bytes.",
               mark=["street"]),
             B("Then the size is the only difference, and a fix that changes one number can keep the size of the JAR.",
               mark=["street"]),
             B("With a new size, the JVM refuses the cache. That is correct, but it is slow.",
               mark=["engine"], line=[0, 2]),
             B("A refused AppCDS archive keeps the archive of the JDK below. A refused AOT cache takes it away too: zero classes.",
               mark=["coats"], line=[1, 3], notes=[["right", "AOT refused: 0 classes", "danger"]]),
             B("Some versions do not refuse the cache for a changed JAR at all. The fix is in twenty-five point zero point four and twenty-six point zero point two.",
               mark=["street"], line=[5, 6, 7]),
             B("So Ivy makes a new plan with each new street plan, in the same step. Make a new cache with each new JAR.",
               mark=["ivy"], notes=[["low", "new JAR, new cache", "mint"]]),
         ]},
        # ---- part 5: a cache fits one setup
        {"part": 5, "title": "The plan of one engine fits no other",
         "chips": ["`CacheFitDemo`: ten starts", "945 classes or 0", "Train like production"],
         "show": CORE + ["other"],
         "set": {"engine": {"lamp": True, "water": True}, "coats": {"coats": 3}},
         "code": {"title": "CacheFitDemo, classes from the cache", "lines": [
             "the same as in training         945",
             "-XX:+UseSerialGC                945",
             "a JAR at the end of the path    945",
             "-XX:+UseZGC                       0",
             "-Xmx40g (more than 32 GB)         0",
             "a JAR at the front of the path    0",
             "--add-modules jdk.compiler        0",
             "a debugger                        0"]},
         "beats": [
             B("Then the next town wants to copy your plan. Their engine is different, and no line fits.",
               mark=["other"], move=[["oe", "write", 1200]]),
             B("In the code, a cache fits one JDK, one operating system and one set of flags. A demo starts one cache in ten ways.",
               mark=["other"], line=[0]),
             B("The serial collector and a JAR at the end of the class path keep all nine hundred forty-five classes.",
               mark=["engine"], line=[1, 2], notes=[["left", "the same setup: 945", "mint"]]),
             B("The Z collector, a heap of forty gigabytes, a JAR at the front, an extra module or a debugger give zero.",
               voice="The Z collector, a heap of forty gigabytes, a jar at the front, an extra module or a debugger give zero.",
               mark=["other"], line=[3, 4, 5, 6, 7], notes=[["right", "another setup: 0", "danger"]]),
             B("There is no small loss. A start has all the classes, or none.",
               mark=["other"]),
             B("So train with the same collector and the same heap as in production. A JDK of the same version from another company was refused too.",
               mark=["ivy"]),
         ]},
        {"part": 5, "title": "Ivy proves the plan before an alarm",
         "chips": ["`-Xlog:aot`", "`-XX:AOTMode=on` in the build", "Not in production"],
         "show": CORE + ["other"],
         "set": {"engine": {"lamp": True, "water": True}, "coats": {"coats": 3}},
         "code": {"title": "Two flags to check", "lines": [
             "-Xlog:aot",
             "  Opened AOT cache app.aot",
             "  (or the reason when it fails)",
             "",
             "-XX:AOTMode=on",
             "  Unable to use AOT cache.",
             "  (the JVM stops)",
             "  JDK 27 also: -XX:AOTMode=required"]},
         "beats": [
             B("When the cache does not fit, the JVM prints only a short warning, and the program runs on, slower.",
               mark=["engine"]),
             B("The first flag prints opened AOT cache when it works, and the reason when it does not.",
               mark=["ivy"], line=[0, 1, 2]),
             B("The second flag stops the JVM when it cannot use the cache.",
               mark=["ivy"], line=[4, 5, 6, 7], notes=[["left", "AOTMode=on: it stops", "sand"]]),
             B("Use the second flag in your build, and not in production. Somebody can add a monitoring agent that does not fit the cache.",
               mark=["ivy"], notes=[["right", "in the build, not in production", "mint"]]),
             B("So Ivy starts the engine one time with each new plan, before it goes on the wall.",
               mark=["engine"]),
             B("The bell rings again. This time, the water comes before the fire reaches the roof.",
               mark=["fire"], set={"fire": {"fire": False}}, move=[["ef", "back", 700], ["ef", "back", 1700]]),
             B("In your build, look for the step that makes the cache after each new JAR, and for the requests of the training.",
               mark=["ivy"]),
             B("And look for one start that proves that the cache fits.",
               mark=["engine"]),
         ]},
    ],
}

out = ROOT / "content/story/boot-02.json"
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
