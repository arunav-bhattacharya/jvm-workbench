#!/usr/bin/env python3
"""The story video of boot-01, "Why the JVM starts slowly, and how to measure it": writes content/story/boot-01.json
(rules: brief/STORY.md).

The plan:
- The place: your corner shop at seven in the morning. The shop is dark, and the goods are in their boxes.
- The people: Peggy (behind the counter: the JVM that starts) and Jake (a customer: the first user, with a bus to catch).
- The stake: Jake wants a cup of tea before his bus leaves, and each morning he waits too long.
- The steps of the idea: the work of each launch (about 800 classes, the CDS archive); when the static code of a class
  runs; the holder class for slow static work; three clocks of a start; the first request pays for its classes; the
  footprint is RSS (the six parts of the lesson, in order).
- The first fix that fails: Peggy sets up the coffee machine before she opens the door (a static field), and her
  notebook says "open" in time (the log line "started in"), but Jake still waits.
- The turn: the coffee machine goes into a closed box of its own (a holder class); measure the first cup from outside;
  Peggy makes one cup for herself before she turns the sign (a practice request).
- The real thing: ClassSourcesDemo, InitTriggersDemo, EagerService and its holder, HolderStartDemo, StartRangeDemo,
  FirstRequestCostDemo and StartFootprintDemo, in code panels, with the numbers of the test Mac.
- The cost or the limit: the holder moves the work to the first caller; one start proves nothing; a practice request
  warms only its own path; a smaller heap does not make a small JVM.
- The return: Jake drinks his tea at the bus stop. In your code, look for a static final field with a call on its
  right side, the clock that your team reports, and the RSS of your process.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/boot-01.json").read_text())["stage"]

SPELL = [(r"\bJVM\b", "J V M"), (r"\bJDK\b", "J D K"), (r"\bJIT\b", "jit"), (r"\bRSS\b", "R S S"),
         (r"\bHTTP\b", "H T T P"), (r"\bCDS\b", "C D S"), (r"\bRAM\b", "ram")]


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
CORE = ["boxes", "peggy", "jake"]
OPEN = {"peggy": {"sign": "open", "bad": False}, "door": {"closed": False}}

STORY = {
    "slug": "boot-01", "lesson": "boot-01", "section": 0,
    "title": "A corner shop at seven: why the JVM starts slowly, and how to measure it",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": ST["links"],
    "steps": [
        # ---- part 0: the work of each launch
        {"part": 0, "title": "Each morning, Peggy opens each box again",
         "chips": ["A dark shop at seven", "Box after box", "Jake's bus leaves soon"],
         "show": CORE + ["door", "shelf"],
         "beats": [
             B("It is seven in the morning, and your corner shop is dark. Jake wants a cup of tea, and his bus leaves soon.",
               mark=["jake"], move=[["ms", "ping", 2400, "back"]]),
             B("Peggy puts on the lights. Then she opens box after box, and fills the shelves.",
               mark=["peggy"], set={"shelf": {"goods": True}}, move=[["bm", "req", 900], ["mh", "req", 2000], ["bm", "req", 2800]]),
             B("In the evening, all goes back into the boxes. The next morning, she starts from zero.",
               mark=["boxes"], set={"shelf": {"goods": False}}, move=[["mh", "req", 300, "back"], ["bm", "req", 1300, "back"]]),
             B("Jake looks at his watch. Must she open so many boxes?",
               mark=["jake"]),
         ]},
        {"part": 0, "title": "One class is yours, and the JVM loads 804",
         "chips": ["`ClassSourcesDemo`", "404 before your class", "782 from the archive"],
         "show": CORE + ["door", "shelf"],
         "set": {"shelf": {"goods": True}},
         "code": {"title": "Output of ClassSourcesDemo, JDK 25", "lines": [
             "804 classes loaded,",
             "  404 of them before this class",
             "  1  file: (your classes and JARs)",
             " 16  jrt:/ (the JDK modules file)",
             "  5  other (hidden classes)",
             "782  shared objects file",
             "     (the CDS archive)"]},
         "beats": [
             B("In the code, the shop is a JVM, and each box is a class.",
               mark=["peggy", "boxes"], notes=[["low", "a box is a class", "sand"]]),
             B("A demo starts a second JVM. This JVM reads three lines of settings, formats a date, and joins some text.",
               mark=["peggy"]),
             B("Now make a guess: how many classes does it load? It loaded eight hundred four, and only one of them is yours.",
               mark=["boxes"], line=[0, 2], notes=[["left", "804 classes, 1 is yours", "danger"]]),
             B("Four hundred four classes were there before the JVM read the class of the demo.",
               mark=["boxes"], line=[1]),
             B("The JVM needs classes for text, threads, modules and class loaders before it can run a program.",
               mark=["boxes"]),
         ]},
        {"part": 0, "title": "Five jobs, again at each launch",
         "chips": ["Launcher, VM, load, verify, run", "A framework adds more", "All gone at the end"],
         "show": CORE + ["door", "shelf"],
         "set": {"shelf": {"goods": True}},
         "code": {"title": "The work of each launch", "lines": [
             "1 the launcher loads the JVM",
             "2 the JVM makes the heap, the",
             "  interpreter and its own threads",
             "3 it loads each class at first use",
             "4 it verifies your classes",
             "5 the interpreter runs your code;",
             "  the JIT compiles later"]},
         "beats": [
             B("Each launch does the same work. First, a small native program, the launcher, loads the JVM.",
               mark=["door"], line=[0]),
             B("The JVM makes the heap, the interpreter and its own threads.",
               mark=["peggy"], line=[1, 2]),
             B("It loads each class at its first use. It finds the bytes of the class, and parses them.",
               mark=["boxes"], line=[3], move=[["bm", "req", 600]]),
             B("It verifies your classes: it makes sure that each instruction is type-safe. Then the interpreter runs your code, and the JIT compiles it later.",
               mark=["peggy"], line=[4, 5, 6]),
             B("A framework adds its own work. It looks for annotations, reads settings, and makes objects by reflection.",
               mark=["shelf"]),
             B("When the process ends, all this is gone. The next launch does it again.",
               mark=["boxes"], set={"shelf": {"goods": False}}, move=[["mh", "req", 300, "back"]]),
         ]},
        {"part": 0, "title": "Some boxes come ready from the JDK",
         "chips": ["The CDS archive", "About 1,500 classes, parsed", "`-Xshare:off`: 802 from jrt"],
         "show": CORE + ["door", "shelf"],
         "code": {"title": "ClassSourcesDemo", "lines": [
             "default:",
             "  782  shared objects file",
             "   16  jrt:/",
             "-Xshare:off:",
             "  802  jrt:/  (each one parsed)"]},
         "beats": [
             B("There is one exception. The JDK ships an archive with about one thousand five hundred of its own classes, already parsed.",
               mark=["boxes"], notes=[["left", "a ready archive", "mint"]]),
             B("The JVM maps this file into memory. These are the seven hundred eighty-two classes from the shared objects file.",
               mark=["boxes"], line=[1]),
             B("With the archive off, eight hundred two classes come from the modules file. The JVM parses each one.",
               mark=["boxes"], line=[3, 4], notes=[["right", "no archive: 802 parsed", "danger"]]),
             B("The verify step is only for code that the JVM does not trust. In this demo, only the demo class and its lambda had the check.",
               mark=["peggy"]),
         ]},
        # ---- part 1: when static code runs
        {"part": 1, "title": "A box costs little until she uses its thing",
         "chips": ["`static { }` and `<clinit>`", "Loaded is not initialized", "The first active use"],
         "show": CORE + ["price", "shelf"],
         "set": OPEN,
         "code": {"title": "InitTriggersDemo, JDK 21, 25, 27", "lines": [
             "your code        loads  static code",
             "A a = null        no     no",
             "B.class           yes    no",
             "new C[3]          yes    no",
             "D.VERSION (const) no     no",
             "E.version()       yes    yes",
             "F.version         yes    yes",
             "new G()           yes    yes"]},
         "beats": [
             B("You watch Peggy. When she only reads the name on a box, nothing happens.",
               mark=["boxes"], line=[2]),
             B("But when she uses the thing in a box, she must set it up first. In the code, that work is the static code of the class.",
               mark=["peggy"], move=[["bm", "req", 600]], notes=[["low", "set-up: the static code", "sand"]]),
             B("The static code is each initializer of a static field, and each static block. The compiler puts all of it into one method, clinit.",
               mark=["peggy"]),
             B("A class loads at its first use. Its static code runs later, at the first active use, and only one time.",
               mark=["boxes"], line=[0]),
             B("A null reference loads nothing. The class literal and a new array load the class, and its static code does not run.",
               mark=["boxes"], line=[1, 2, 3], notes=[["left", "B.class: no static code", "mint"]]),
             B("A static method, a static field and new run the static code.",
               mark=["peggy"], line=[5, 6, 7], notes=[["right", "new G(): static code runs", "danger"]]),
         ]},
        {"part": 1, "title": "A copied price needs no box",
         "chips": ["A constant is copied", "One method call runs it all", "Kotlin: a companion object"],
         "show": CORE + ["price", "shelf"],
         "set": OPEN,
         "code": {"title": "InitTriggersDemo", "lines": [
             "D.VERSION  // a constant: copied into",
             "           // your class, D not loaded",
             "E.version()  // needs no field, but",
             "             // all static code of E",
             "             // runs first"]},
         "beats": [
             B("A price from her own list does not even need the box. She copied it long ago.",
               mark=["price"], move=[["mp", "back", 700]]),
             B("In the code, the compiler copies a constant of a primitive type or a string into your class. So the JVM does not even load D.",
               mark=["price"], line=[0, 1]),
             B("Look at E too. Its method needs no field, but the call is a use, so all the static code of E runs first.",
               mark=["boxes"], line=[2, 3, 4]),
             B("Kotlin has one surprise. A property of a companion object is a static field of the outer class, so the outer class makes it at its start.",
               mark=["boxes"]),
             B("The rule has a good side. The JVM runs the static code under a lock, so two threads cannot run it at the same time.",
               mark=["peggy"]),
         ]},
        # ---- part 2: the holder class
        {"part": 2, "title": "She sets up the coffee machine each morning",
         "chips": ["A static `HttpClient`", "Each start makes it", "Also when nobody calls the depot"],
         "show": CORE + ["door", "coffee"],
         "code": {"title": "EagerService.java", "lines": [
             "static class EagerService {",
             "  static final HttpClient DEPOT =",
             "    HttpClient.newHttpClient();",
             "    // runs at each start",
             "  public static void main(...) {",
             "    serve(...); sayStarted(); }",
             "  static HttpClient depot() {",
             "    return DEPOT; } }"]},
         "beats": [
             B("One box holds a very large coffee machine. Peggy sets it up each morning, before she opens the door.",
               mark=["coffee"], set={"coffee": {"on": True}}, move=[["mc", "req", 800]]),
             B("The machine needs its water, its pipes and its heat. Nobody asked for coffee this morning.",
               mark=["coffee"]),
             B("In the code, the parcel service calls the depot with an HTTP client. The client is a static field.",
               mark=["coffee"], line=[1, 2]),
             B("The JVM must run the static code before it can run main. So each start makes the client, also when nobody calls the depot.",
               mark=["peggy"], line=[3, 4], notes=[["left", "static field: 187 to 193 ms", "danger"]]),
         ]},
        {"part": 2, "title": "The machine waits in a box of its own",
         "chips": ["The holder idiom", "`HolderStartDemo`: 15 starts", "About 90 ms at each start"],
         "show": CORE + ["door", "shut"],
         "set": OPEN,
         "code": {"title": "The holder", "lines": [
             "private static class Holder {",
             "  static final HttpClient DEPOT =",
             "    HttpClient.newHttpClient();",
             "}   // runs at the first depot()",
             "static HttpClient depot() {",
             "  return Holder.DEPOT; }",
             "field:  187 to 193 ms, 2,418 classes",
             "holder:  97 to 100 ms, 1,483 classes"]},
         "beats": [
             B("So Peggy puts the machine into a closed box of its own. She opens this box only when a customer asks for coffee.",
               mark=["shut"], move=[["mb", "req", 900]]),
             B("In the code, that box is a holder class: a nested class with only this field.",
               mark=["shut"], line=[0, 1, 2], notes=[["low", "the closed box: a holder", "sand"]]),
             B("The holder is a class, so its static code runs at its first use. That is the first call of depot.",
               mark=["shut"], line=[3, 4, 5]),
             B("A demo started each version fifteen times. The static field gave one hundred eighty-seven to one hundred ninety-three milliseconds to the first answer.",
               mark=["peggy"], line=[6]),
             B("The holder gave ninety-seven to one hundred milliseconds. One line of static code cost about ninety milliseconds at each start.",
               mark=["door"], line=[7], notes=[["left", "field: 187 to 193 ms", "danger"], ["right", "holder: 97 to 100 ms", "mint"]]),
             B("Why so slow? The client loads more than nine hundred classes, many of them for encryption.",
               mark=["boxes"], line=[6, 7]),
         ]},
        {"part": 2, "title": "The first coffee customer waits",
         "chips": ["The work does not go away", "Found by accident: 155 ms", "A holder for rare objects"],
         "show": CORE + ["door", "shut"],
         "set": OPEN,
         "beats": [
             B("This field was found by accident. The first version of the demo had one, and the service said started in one hundred fifty-five milliseconds, in place of fifty-nine.",
               mark=["peggy"], notes=[["low", "started in 155 ms, not 59", "plain"]]),
             B("The holder does not remove the work. The first customer who asks for coffee waits for the machine.",
               mark=["shut"], move=[["mb", "req", 600]], notes=[["right", "the first caller pays", "sand"]]),
             B("So use a holder for an object that many starts never need. If each request needs the object, make it at the start.",
               mark=["shut"]),
             B("The shop opens much sooner now. And Jake still misses his bus.",
               mark=["jake"]),
         ]},
        # ---- part 3: three clocks
        {"part": 3, "title": "The sign says open, and the tea comes later",
         "chips": ["`-Xlog:startuptime`", "Started in, as a framework says", "The first answer with 200"],
         "show": CORE + ["watch", "shut"],
         "set": {"peggy": {"sign": "open", "bad": False}},
         "code": {"title": "StartRangeDemo, middle of 15", "lines": [
             "Create VM      15 ms   -Xlog:startuptime",
             "Started in     58 ms   the service log",
             "First 200      95 ms   from outside"]},
         "beats": [
             B("Peggy does not understand it. Her notebook says that the shop was open in time.",
               mark=["peggy"]),
             B("So you take the time at three points: the lights, the sign, and the cup in Jake's hand.",
               mark=["watch"], set={"watch": {"value": 0.6}}, move=[["mw", "write", 900], ["mw", "write", 2100], ["mw", "write", 3300]]),
             B("In the code, the first clock is create VM: fifteen milliseconds. The JVM is ready for main, and your code did not run yet.",
               mark=["watch"], line=[0], notes=[["left", "lights: 15 ms", "plain"]]),
             B("The second clock is started in: fifty-eight milliseconds. The service prints it, as a framework does.",
               mark=["peggy"], line=[1], notes=[["right", "sign: 58 ms", "sand"]]),
             B("The third clock is the first answer with the status two hundred: ninety-five milliseconds. Another process asks again and again until it comes.",
               mark=["jake"], line=[2], move=[["ms", "back", 900]], notes=[["low", "the cup: 95 ms", "danger"]]),
             B("A load balancer sends requests to the copies of a service. It waits for the third moment, and so do your users.",
               mark=["jake"], line=[2]),
             B("The second clock also starts late. The service cannot see the time that the system needs to make the process.",
               mark=["watch"], line=[1]),
         ]},
        {"part": 3, "title": "One morning proves nothing",
         "chips": ["15 starts: 91 to 153 ms", "Start two versions in turns", "No archive: 31, 93, 132 ms"],
         "show": CORE + ["watch", "shut"],
         "set": {"peggy": {"sign": "open", "bad": False}, "watch": {"value": 0.6}},
         "code": {"title": "StartRangeDemo, on the test Mac", "lines": [
             "first 200, 15 starts: 91 to 153 ms",
             "",
             "-Xshare:off",
             "  Create VM   31 ms",
             "  Started in  93 ms",
             "  First 200  132 ms"]},
         "beats": [
             B("Jake cannot drink a sign, and one morning proves nothing.",
               mark=["jake"]),
             B("Fifteen starts gave ninety-one to one hundred fifty-three milliseconds for the third clock. Other programs had much work at the same time.",
               mark=["watch"], line=[0], notes=[["left", "91 to 153 ms", "sand"]]),
             B("So start the service many times, and compare the middle values. Start two versions in turns, so the other work slows both in the same way.",
               mark=["watch"]),
             B("With no archive, the three clocks gave thirty-one, ninety-three and one hundred thirty-two milliseconds.",
               mark=["boxes"], line=[2, 3, 4, 5]),
             B("The archive of the JDK saved about thirty-five milliseconds, and about fifteen of them were before main.",
               mark=["boxes"], notes=[["right", "the archive: about 35 ms", "mint"]]),
             B("A real framework starts in seconds, and the three clocks have the same order. But what does Peggy do between the sign and the cup?",
               mark=["peggy"]),
         ]},
        # ---- part 4: the first request
        {"part": 4, "title": "The first cup needs boxes nobody opened",
         "chips": ["`FirstRequestCostDemo`", "235 more classes", "Lazy loading"],
         "show": CORE + ["tea", "shut"],
         "set": {"peggy": {"sign": "open", "bad": False}, "tea": {"cups": 0}},
         "code": {"title": "Output of FirstRequestCostDemo", "lines": [
             "ready: 1,246 classes loaded,",
             "       and no request yet",
             "request 1:  32.0 ms,  235 more classes",
             "request 2:   1.4 ms,    0 more classes",
             "request 3:   1.3 ms,    0 more classes",
             "request 4:   1.2 ms,    0 more classes",
             "request 5:   1.3 ms,    0 more classes"]},
         "beats": [
             B("Peggy looks for the tea, then for the pot, then for a cup. Each one is in a box that is still closed.",
               mark=["peggy"], move=[["bm", "req", 600], ["bm", "req", 1800], ["bm", "req", 3000]]),
             B("In the code, a demo waits until the service is ready and quiet, with one thousand two hundred forty-six classes. Then it sends five requests.",
               mark=["boxes"], line=[0, 1]),
             B("The first request took thirty-two milliseconds, and the service loaded two hundred thirty-five more classes.",
               mark=["boxes"], line=[2], notes=[["left", "request 1: 235 classes, 32.0 ms", "danger"]]),
             B("The second customer gets tea at once, because all of it stands on the counter. The second request took one point four milliseconds.",
               mark=["tea"], set={"tea": {"cups": 2}}, line=[3], move=[["mt", "back", 700]], notes=[["right", "request 2: 1.4 ms", "mint"]]),
             B("The first request needs code to read the request, call your handler and write the answer. The JVM loads it now: that is lazy loading.",
               mark=["boxes"], line=[2]),
         ]},
        {"part": 4, "title": "Peggy makes one cup before she turns the sign",
         "chips": ["A practice request", "Ready is your decision", "One path for each practice"],
         "show": CORE + ["tea", "shut"],
         "set": {"peggy": {"sign": "open", "bad": False}, "tea": {"cups": 0}},
         "code": {"title": "Three runs, on the test Mac", "lines": [
             "first request:   32 to 35 ms",
             "second request: 1.3 to 1.5 ms"]},
         "beats": [
             B("In three runs, the first request took thirty-two to thirty-five milliseconds, and the second took one point three to one point five.",
               mark=["tea"], line=[0, 1]),
             B("So Peggy makes one cup for herself, before she turns the sign. In the code, that is a practice request.",
               mark=["peggy"], set={"tea": {"cups": 1}}, move=[["mt", "req", 600]], notes=[["low", "a practice request", "mint"]]),
             B("Many services have a health check: an address that says if the service can take requests.",
               mark=["peggy"]),
             B("If your health check only says yes, the first user pays. If it makes one real request first, the users do not.",
               mark=["jake"], move=[["ms", "back", 500]]),
             B("The trick has a limit. One practice request loads only the classes of its own path, so a search and an order each need a practice.",
               mark=["boxes"], notes=[["right", "one path each", "sand"]]),
             B("And until the JIT compiler makes machine code, the interpreter runs most of your code. That takes many more requests.",
               mark=["peggy"]),
         ]},
        # ---- part 5: footprint is RSS
        {"part": 5, "title": "You pay for the corner you use",
         "chips": ["`StartFootprintDemo`", "Committed is not in RAM", "RSS: resident set size"],
         "show": CORE + ["paper", "tea"],
         "set": {"peggy": {"sign": "open", "bad": False}, "tea": {"cups": 1}},
         "code": {"title": "StartFootprintDemo, in MB", "lines": [
             "flags           used heap  all   RSS",
             "(none)            10  516  614    63",
             "-Xms2g            17 2052 2180    67",
             "-Xms2g",
             " +AlwaysPreTouch  17 2052 2180  2153",
             "-Xmx64m",
             " +UseSerialGC      6   64   98    61"]},
         "beats": [
             B("Now the rent. Your contract gives you a large space, and Peggy uses one corner of it.",
               mark=["paper"]),
             B("In the code, the contract is the committed memory: the memory that the JVM asked for. The service asked for six hundred fourteen megabytes.",
               mark=["paper"], line=[0, 1]),
             B("A page of memory comes into RAM only when the program first touches it. The corner in RAM is the resident set size, RSS: sixty-three megabytes.",
               mark=["peggy"], line=[1], notes=[["left", "committed 614 MB, RSS 63 MB", "sand"]]),
             B("A heap of two gigabytes from the start adds only four megabytes of RSS.",
               mark=["paper"], line=[2]),
             B("The flag always pre-touch makes the JVM touch each page at the start. Then the RSS is two thousand one hundred fifty-three megabytes.",
               mark=["paper"], line=[3, 4], notes=[["right", "pre-touch: 2,153 MB", "danger"]]),
         ]},
        {"part": 5, "title": "The goods are only part of the corner",
         "chips": ["Heap used: 10 MB", "The smallest heap: 61 MB", "`ps` and `jcmd`"],
         "show": CORE + ["paper", "tea"],
         "set": {"peggy": {"sign": "open", "bad": False}, "tea": {"cups": 1}},
         "code": {"title": "For any Java process", "lines": [
             "ps -o pid,rss,args -p <pid>",
             "",
             "# with -XX:NativeMemoryTracking=summary",
             "jcmd <pid> VM.native_memory summary"]},
         "beats": [
             B("The goods on the shelves are a small part of that corner. The counter and the lights need space too.",
               mark=["boxes"]),
             B("In the code, ten megabytes are in the heap, and the RSS is sixty-three. The rest is the JVM, the classes, the machine code, the stacks and the garbage collector.",
               mark=["peggy"], notes=[["left", "heap used: 10 MB", "plain"]]),
             B("With the smallest heap, the service still has sixty-one megabytes. A smaller heap does not make a small JVM.",
               mark=["peggy"], notes=[["right", "smallest heap: 61 MB", "sand"]]),
             B("A container has a limit for the pages that are in RAM. So the RSS is the number for a memory limit.",
               mark=["paper"]),
             B("Two commands give you the numbers for any Java process. The second one needs native memory tracking at the start.",
               mark=["paper"], line=[0, 2, 3]),
             B("The next morning, Jake drinks his tea at the bus stop, and the bus comes.",
               mark=["jake"], move=[["ms", "back", 400]]),
             B("In your code, look for a static final field with a call on its right side. Also look at the clock that your team reports, and at the RSS.",
               mark=["boxes"]),
         ]},
    ],
}

out = ROOT / "content/story/boot-01.json"
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
