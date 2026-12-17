#!/usr/bin/env python3
"""The story video of vt-04, "Pinning, ThreadLocals and other traps": writes content/story/vt-04.json
(rules: brief/STORY.md).

The plan:
- The place: your animal clinic on a Sunday. Hazel, the only doctor, has one rule: when a pet only waits, she takes
  the next one.
- The people: Hazel (the doctor), Milo (her assistant) and you (the owner); the pets are a cat and a dog with a hurt
  paw.
- The stake: a dog with a hurt paw cries in front of the door, while Hazel stands still next to a cat that only waits.
- The steps of the idea: a sleep in synchronized pins the carrier on JDK 21 to 23; a class initializer and a native
  frame still pin on JDK 25; JFR records each pin with its reason and its stack; a ThreadLocal cache builds one object
  for each task; work that only calculates gains nothing; a long calculation holds its carrier (the six parts of the
  lesson, in order).
- The first fix that fails: trust that nothing holds Hazel (the old trace property prints nothing on JDK 25); give each
  pet its own scales (a ThreadLocal cache on virtual threads).
- The turn: the tag on the collar (a ReentrantLock, or JDK 24 and later), a log of each stop (JFR), one pair of scales
  for all (a shared immutable object), and a hospital for operations (a pool of platform threads).
- The real thing: the rate cache with synchronized, the output of PinningDemo, NativePinDemo, the JFR event,
  ThreadLocalCostDemo, CpuBoundDemo and BusyCarriersDemo, and the publish method, in code panels.
- The cost or the limit: the queue at a lock stays; a calculation needs a core for its full time; the pool for
  calculations also uses all cores.
- The return: Hazel helps the dog, and he runs home. In your code, look for what holds the carrier: a lock, a call
  from outside, or a long calculation.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


def room(x):
    return ["cat", "hazel", "dog", "milo", x]


STORY = {
    "slug": "vt-04", "lesson": "vt-04", "section": 0,
    "title": "One doctor, many pets: what pins a virtual thread to its carrier, and other traps",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric animal clinic. A doctor in a white coat stands in the middle. A cat sits on a table, and a dog with a hurt paw waits on a cushion. An assistant stands in front.",
    "legend": [["a visit", "req"], ["a call for help", "ping"], ["what holds Hazel", "kill"], ["a result or a line", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]},
              "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "cat": {"kind": "VetTable", "at": [-13, 0], "phone": [-9, 1], "name": "Cat", "tag": "over"},
        "hazel": {"kind": "Vet", "at": [0, 0], "phone": [0, 0], "name": "Hazel", "opts": {"shirt": "blue", "skin": "light", "hair": "#a5632f", "bun": True, "face": "left"}},
        "dog": {"kind": "Pet", "at": [13, 0], "phone": [8, 0], "name": "Dog", "opts": {"hurt": True}},
        "milo": {"kind": "Person", "at": [0, -13], "phone": [1, -9], "name": "Milo", "opts": {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "lab": {"kind": "PostBox", "at": [0, 13], "phone": [0, 8], "name": "Blood results", "tag": "over"},
        "phone": {"kind": "Telephone", "at": [0, 13], "phone": [0, 8], "name": "Outside call", "opts": {"state": "ring"}},
        "log": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Log", "tag": "over", "opts": {"rows": ["how long", "why", "where"]}},
        "scales": {"kind": "Scales", "at": [0, 13], "phone": [0, 8], "name": "Scales", "tag": "over"},
        "hospital": {"kind": "DoctorHouse", "at": [0, 13], "phone": [0, 8], "name": "Pet hospital", "tag": "over"},
    },
    "links": {
        "hc": ["hazel", "cat"], "hd": ["hazel", "dog"], "lh": ["lab", "hazel", {"variant": "dashed"}],
        "ph": ["phone", "hazel"], "gh": ["hazel", "log"], "sh": ["scales", "hazel", {"variant": "dashed"}],
        "oh": ["hazel", "hospital"], "mh": ["milo", "hazel", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: synchronized on JDK 21
        {"part": 0, "title": "Hazel stays with a cat that only waits",
         "chips": ["One carrier, many virtual threads", "A pet that only waits", "A pinned carrier"],
         "show": room("lab"),
         "beats": [
             B("It is Sunday, and Hazel is alone in your animal clinic. Her rule: when a pet only waits, she takes the next one.",
               mark=["hazel"], move=[["hc", "req", 0], ["hd", "req", 1600]]),
             B("In the code, Hazel is a carrier: the platform thread that runs virtual threads. Each pet is a virtual thread.",
               mark=["hazel", "cat", "dog"], notes=[["right", "Hazel: the carrier", "sand"]]),
             B("A virtual thread that waits usually unmounts. Its frames move to the heap, and the carrier runs a different virtual thread.",
               mark=["dog"], move=[["hd", "req", 0]]),
             B("The cat waits for a blood result. But the tag of the room hangs on the coat of Hazel, and with the tag, nobody can leave.",
               mark=["cat"], set={"hazel": {"tag": True}}, move=[["lh", "write", 0, "back"]]),
             B("So she stands there. The dog with the hurt paw cries in front of the door.",
               mark=["dog"], move=[["hd", "ping", 0, "back"]], notes=[["left", "the dog waits", "danger"]]),
             B("This is pinning. A pinned virtual thread cannot unmount, so its carrier waits with it and runs nothing.",
               mark=["hazel"], notes=[["low", "pinned: the carrier waits", "sand"]]),
         ]},
        {"part": 0, "title": "The tag of the room is the monitor",
         "chips": ["`synchronized` around a slow call", "The monitor of the object", "A pin on JDK 21 to 23"],
         "show": room("lab"), "set": {"hazel": {"tag": True}},
         "code": {"title": "RateCache.java", "lines": [
             "public synchronized BigDecimal rate(",
             "    String pair) {",
             "  BigDecimal r = rates.get(pair);",
             "  if (r == null) {",
             "    r = ratesService.apply(pair); // 100 ms",
             "    rates.put(pair, r);",
             "  }",
             "  return r;"]},
         "beats": [
             B("A shop keeps exchange rates in a cache. A miss calls a rates service on the network, for about one hundred milliseconds.",
               mark=["cat"], line=[2, 3, 4]),
             B("The method is `synchronized`. It takes the monitor of the object: the lock that each Java object has.",
               "The method is synchronized. It takes the monitor of the object: the lock that each Java object has.",
               mark=["hazel"], line=[0, 1], notes=[["right", "the tag: the monitor", "sand"]]),
             B("The code is correct, and each rate loads one time. But the slow call runs while the thread holds the monitor.",
               mark=["cat"], line=[4]),
             B("Up to JDK twenty-three, the JVM recorded the carrier as the holder of a monitor, and not the virtual thread.",
               mark=["hazel"], notes=[["left", "JDK 21 to 23: the carrier", "plain"]]),
             B("If the virtual thread left, the next virtual thread on that carrier held the monitor too. So the JVM kept it on its carrier.",
               mark=["hazel"]),
         ]},
        {"part": 0, "title": "Milo hangs the tag on the collar of the cat",
         "chips": ["`ReentrantLock`, or JDK 24", "The ticker stopped 337 ms", "The queue at the lock stays"],
         "show": room("lab"), "set": {"hazel": {"tag": True}},
         "code": {"title": "Output of PinningDemo (cut down)", "lines": [
             "JDK 21.0.13, 1 carrier thread",
             "synchronized + sleep   gap: 337 ms",
             "ReentrantLock + sleep  gap:  59 ms",
             "",
             "JDK 25.0.5, 1 carrier thread",
             "synchronized + sleep   gap:  60 ms",
             "ReentrantLock + sleep  gap:  58 ms"]},
         "beats": [
             B("`PinningDemo` runs with one carrier. A ticker records the time each fifty milliseconds, and three threads sleep inside a lock.",
               "Pinning demo runs with one carrier. A ticker records the time each fifty milliseconds, and three threads sleep inside a lock.",
               mark=["hazel"], line=[0]),
             B("Make a guess: on JDK twenty-one, what is the longest gap between two ticks?",
               mark=["dog"]),
             B("Three hundred thirty-seven milliseconds. Each of the three sleeps held the only carrier.",
               mark=["dog"], line=[1], notes=[["left", "JDK 21: 337 ms", "danger"]]),
             B("Milo hangs the tag on the collar of the cat. Now Hazel can go to the dog.",
               mark=["milo"], set={"hazel": {"tag": False}, "cat": {"tag": True}}, move=[["mh", "req", 0], ["hd", "req", 1600]]),
             B("In the code, that is a `ReentrantLock`: the gap was fifty-nine milliseconds. On JDK twenty-five, the two locks gave about sixty.",
               "In the code, that is a reentrant lock: the gap was fifty-nine milliseconds. On JDK twenty-five, the two locks gave about sixty.",
               mark=["cat"], line=[2, 5, 6], notes=[["right", "JDK 25: 60 ms", "mint"]]),
             B("JDK twenty-four changed the record to the virtual thread. So on JDK twenty-four and later, leave correct synchronized code as it is.",
               mark=["hazel"], notes=[["low", "JDK 24+: no pin", "mint"]]),
             B("A lock of each type still lets one thread in at a time. The pin is gone, and the queue at the lock is not.",
               mark=["cat"]),
         ]},
        # ---- part 1: class initializer and native frame
        {"part": 1, "title": "A call from outside holds her again",
         "chips": ["A static initializer, `<clinit>`", "217 ms, also on JDK 25", "A JVM frame on the stack"],
         "show": room("phone"), "set": {"cat": {"tag": True}, "phone": {"state": "up"}},
         "code": {"title": "PriceList.java and PinningDemo", "lines": [
             "class PriceList {",
             "  // this line runs in <clinit>",
             "  static final Map<String, BigDecimal>",
             "      PRICES = loadFromPriceService();",
             "}",
             "",
             "class init that sleeps   gap: 217 ms",
             "  reason: VM call to ...<clinit>"]},
         "beats": [
             B("Now she can go. Then the telephone rings: a call from outside.",
               mark=["phone"], set={"phone": {"state": "ring"}}, move=[["ph", "ping", 0]]),
             B("The other person says: one moment, please. Hazel cannot put the call down, and she cannot give it to the cat.",
               mark=["hazel", "phone"], set={"phone": {"state": "up"}}, move=[["ph", "kill", 0]]),
             B("In the code, one such call is a static initializer: the code that sets up a class at its first use.",
               mark=["phone"], line=[0, 1, 2, 3], notes=[["right", "<clinit>", "sand"]]),
             B("A network call there pins the first virtual thread that uses the class. A Kotlin `object` gets its values in the same way.",
               "A network call there pins the first virtual thread that uses the class. A Kotlin object gets its values in the same way.",
               mark=["phone"], line=[3]),
             B("In the demo, an initializer that sleeps two hundred milliseconds made a gap of two hundred seventeen, also on JDK twenty-five.",
               mark=["dog"], line=[6, 7], notes=[["left", "class init: 217 ms", "danger"]]),
             B("The JVM calls the initializer, so a frame of the JVM is on the stack. The JVM can move Java frames, but not its own.",
               mark=["hazel"], line=[7]),
         ]},
        {"part": 1, "title": "Native code that calls you also pins",
         "chips": ["`qsort` calls a Java method", "128 ms gap", "A slow call in the wrong place"],
         "show": room("phone"), "set": {"cat": {"tag": True}, "phone": {"state": "up"}},
         "code": {"title": "Output of NativePinDemo", "lines": [
             "sleep in a callback of qsort",
             "  longest gap between ticks: 128 ms",
             "  pinned events: 1",
             "  reason: Native or VM frame on stack"]},
         "beats": [
             B("The second case is a native frame: a frame of code in C, or in a different language that is not Java.",
               mark=["phone"], notes=[["right", "a native frame", "sand"]]),
             B("`NativePinDemo` calls the C function `qsort`, and `qsort` calls a Java method that sleeps one hundred milliseconds.",
               "Native pin demo calls the C function q sort, and q sort calls a Java method that sleeps one hundred milliseconds.",
               mark=["phone"], line=[0]),
             B("The gap was one hundred nineteen to one hundred twenty-eight milliseconds, and the reason names the native frame.",
               mark=["dog"], line=[1, 3], notes=[["left", "native frame: 128 ms", "danger"]]),
             B("What does not pin on JDK twenty-five? `Object.wait` inside synchronized gave a gap of about sixty milliseconds.",
               "What does not pin on JDK twenty-five? Object dot wait, inside synchronized, gave a gap of about sixty milliseconds.",
               mark=["cat"], notes=[["low", "Object.wait: no pin", "mint"]]),
             B("The fix for the two cases is the same: move the slow call. Load a price list in a start step, or on first use in a cache.",
               mark=["milo"]),
             B("But how do you find all of them?",
               mark=["milo"]),
         ]},
        # ---- part 2: JFR
        {"part": 2, "title": "Milo writes a line each time Hazel stands still",
         "chips": ["`jdk.VirtualThreadPinned`", "Each pin over 20 ms", "Nobody saw it"],
         "show": room("log"), "set": {"cat": {"tag": True}},
         "code": {"title": "Two commands", "lines": [
             "java -XX:StartFlightRecording=",
             "       filename=pin.jfr -jar shop.jar",
             "",
             "jfr print",
             "    --events jdk.VirtualThreadPinned",
             "    --stack-depth 10 pin.jfr"]},
         "beats": [
             B("In the evening, all say that nothing held Hazel today. The dog does not agree.",
               mark=["dog"], move=[["hd", "ping", 0, "back"]]),
             B("So Milo hangs up a log. He writes a line when Hazel stands still for too long.",
               mark=["log"], move=[["gh", "write", 0]], notes=[["right", "a line for each stop", "plain"]]),
             B("In the code, the log is JFR, the Java Flight Recorder. It is a recorder in the JVM that writes events to a file.",
               mark=["log"], line=[0, 1], notes=[["left", "the log: JFR", "sand"]]),
             B("Its default settings record the event `jdk.VirtualThreadPinned` for each pinned wait over twenty milliseconds.",
               "Its default settings record the event virtual thread pinned, for each pinned wait over twenty milliseconds.",
               mark=["log"], line=[4], notes=[["low", "each pin over 20 ms", "plain"]]),
             B("The first command records a program. The second command prints its pins, with ten frames of each stack.",
               mark=["log"], line=[3, 4, 5]),
         ]},
        {"part": 2, "title": "Each line says how long, why and where",
         "chips": ["`duration`, `pinnedReason`, `stackTrace`", "The first frame of your code", "A property that prints nothing"],
         "show": room("log"), "set": {"cat": {"tag": True}},
         "code": {"title": "Output of jfr print (cut down)", "lines": [
             "jdk.VirtualThreadPinned {",
             "  duration = 206 ms",
             "  pinnedReason = \"VM call to",
             "    ...SlowPriceList.<clinit> on stack\"",
             "  stackTrace = [",
             "    java.lang.Thread.sleep(long)",
             "    ...PinningDemo.sleep(long) line: 83",
             "    ...SlowPriceList.<clinit>() line: 29"]},
         "beats": [
             B("Each line of the log has three things: how long, why, and in which room.",
               mark=["log"], notes=[["right", "how long, why, where", "plain"]]),
             B("In the event, the duration says how long the carrier waited: here, two hundred six milliseconds.",
               mark=["log"], line=[1]),
             B("The pinned reason says why the thread did not unmount.",
               mark=["log"], line=[2, 3]),
             B("In the stack trace, the first frame of your code is the line to change.",
               mark=["log"], line=[7], notes=[["low", "the line to change", "mint"]]),
             B("The reason and the carrier are new fields of JDK twenty-four. On JDK twenty-one, the event had only the duration and the stack.",
               mark=["log"]),
             B("Older articles name a system property, `jdk.tracePinnedThreads`. On JDK twenty-five, it printed nothing for the class initializer.",
               "Older articles name a system property, trace pinned threads. On JDK twenty-five, it printed nothing for the class initializer.",
               mark=["milo"], notes=[["left", "the old property: silent", "danger"]]),
             B("So on JDK twenty-five, a run with that property and no output proves nothing. What else costs time?",
               mark=["milo"]),
         ]},
        # ---- part 3: ThreadLocal cache
        {"part": 3, "title": "Each pet gets new scales and uses them one time",
         "chips": ["`ThreadLocal.withInitial`", "100,000 formatters", "A cache that never repeats"],
         "show": room("scales"), "set": {"cat": {"tag": True}},
         "code": {"title": "ThreadLocalCostDemo (cut down)", "lines": [
             "static final ThreadLocal<SimpleDateFormat>",
             "  FORMAT = ThreadLocal.withInitial(",
             "    () -> new SimpleDateFormat(...));",
             "",
             "pool of 8 platform threads:",
             "  formatters built:       8",
             "virtual thread per task:",
             "  formatters built: 100,000"]},
         "beats": [
             B("The log has no line for this. Milo sees it in the bin: it is full of scales.",
               mark=["milo"]),
             B("In the old clinic, each doctor had her own scales, for years. That was clever.",
               mark=["hazel", "scales"], move=[["sh", "write", 0]]),
             B("In the code, the scales are a cache in a `ThreadLocal`: a variable with one value for each thread.",
               "In the code, the scales are a cache in a thread local: a variable with one value for each thread.",
               mark=["scales"], line=[0, 1, 2], notes=[["right", "a ThreadLocal cache", "sand"]]),
             B("A `SimpleDateFormat` is not thread safe, so each thread keeps its own. On a pool of eight threads, the demo built eight.",
               "A simple date format is not thread safe, so each thread keeps its own. On a pool of eight threads, the demo built eight.",
               mark=["scales"], line=[4, 5], notes=[["left", "pool of 8: 8 formatters", "mint"]]),
             B("Here, each pet gets its own scales. They weigh one cat, and they go into the bin.",
               mark=["cat", "scales"], move=[["sh", "kill", 0]]),
             B("A virtual thread is new for each task, so it starts with no value. One hundred thousand tasks built one hundred thousand formatters.",
               mark=["scales"], line=[6, 7], notes=[["low", "virtual: 100,000 formatters", "danger"]]),
             B("No line of the output is an error. The cache did its work one hundred thousand times: build, use one time, discard.",
               mark=["scales"]),
         ]},
        {"part": 3, "title": "One pair of scales for all",
         "chips": ["A shared `DateTimeFormatter`", "1 formatter, 96 ms", "A buffer for each thread"],
         "show": room("scales"), "set": {"cat": {"tag": True}},
         "beats": [
             B("A buffer in a thread local costs more, because it holds memory while its thread lives.",
               mark=["scales"]),
             B("With a buffer of sixty-four kilobytes, a pool of two hundred threads grew the heap by seventeen megabytes.",
               mark=["scales"], notes=[["left", "pool of 200: 17 MB", "plain"]]),
             B("Ten thousand virtual threads that waited grew it by about six hundred sixty megabytes. One hundred thousand ended with an out of memory error.",
               mark=["scales"], notes=[["right", "10,000 virtual: 658 to 661 MB", "danger"]]),
             B("So use one pair of scales for all. `DateTimeFormatter` is immutable, so all threads can share one.",
               "So use one pair of scales for all. Date time formatter is immutable, so all threads can share one.",
               mark=["scales"], move=[["sh", "write", 0]], notes=[["low", "1 shared formatter: 96 ms", "mint"]]),
             B("For an expensive object that is not thread safe, keep a small shared pool. A cheap object, make at the place of use.",
               mark=["scales"]),
             B("Then comes the first operation of the day.",
               mark=["cat"]),
         ]},
        # ---- part 4: work that only calculates
        {"part": 4, "title": "An operation takes as long as before",
         "chips": ["`CpuBoundDemo`", "68 ms against 70 ms", "A hope for more speed"],
         "show": room("lab"), "set": {"cat": {"tag": False}},
         "code": {"title": "Measured on the test Mac", "lines": [
             "CpuBoundDemo, 64 SHA-256 tasks:",
             "  fixed pool of 12 platform    68 ms",
             "  virtual thread per task      70 ms",
             "",
             "WallDemo, 2,000 sleeps of 100 ms:",
             "  pool of 100        2,151-2,168 ms",
             "  virtual threads      117-125 ms"]},
         "beats": [
             B("The cat needs an operation. You hope that the good rule makes it faster, because it made all other visits so easy.",
               mark=["cat"], move=[["hc", "req", 0]]),
             B("It does not. An operation has no moment to wait, so the hands of Hazel are busy from the first minute to the last.",
               mark=["hazel"], move=[["hc", "req", 0], ["hc", "req", 1400], ["hc", "req", 2800]]),
             B("In the code, this is work that only calculates. The scheduler has one carrier for each processor, so twelve calculate at one time.",
               mark=["hazel"], notes=[["right", "12 cores, 12 at a time", "plain"]]),
             B("Sixty-four checksum tasks took sixty-eight milliseconds on a pool of twelve platform threads, and seventy on virtual threads.",
               mark=["cat"], line=[0, 1, 2], notes=[["left", "68 ms against 70 ms", "plain"]]),
             B("Compare tasks that wait. Two thousand sleeps took about two seconds on a pool, and about one hundred twenty milliseconds on virtual threads.",
               mark=["lab"], line=[4, 5, 6]),
             B("A task that sleeps needs no core while it waits. A task that calculates holds a core until it ends.",
               mark=["hazel"], notes=[["low", "scale, not speed", "sand"]]),
             B("And who looks at the dog during the operation?",
               mark=["dog"], move=[["hd", "ping", 0, "back"]]),
         ]},
        # ---- part 5: a long calculation holds its carrier
        {"part": 5, "title": "Nobody looks at the dog during the operation",
         "chips": ["`BusyCarriersDemo`", "No time sharing", "A small request waits 970 ms"],
         "show": room("lab"), "set": {"cat": {"tag": False}},
         "code": {"title": "Output of BusyCarriersDemo", "lines": [
             "12 calculations on virtual threads:",
             "  the small request waited   970 ms",
             "12 calculations on a platform pool:",
             "  the small request waited     3 ms"]},
         "beats": [
             B("Nobody does. No rule takes Hazel away from an operation, so the dog waits until the end.",
               mark=["dog"], move=[["hd", "ping", 0, "back"]], notes=[["right", "the dog waits", "danger"]]),
             B("The scheduler has no time sharing for virtual threads. It does not take a carrier from a thread that calculates.",
               mark=["hazel"]),
             B("The operating system does this for platform threads: it stops a thread after some milliseconds, and a different thread gets the core.",
               mark=["hazel"]),
             B("`BusyCarriersDemo` starts one calculation of one second for each core. Then a small request starts on a new virtual thread.",
               "Busy carriers demo starts one calculation of one second for each core. Then a small request starts on a new virtual thread.",
               mark=["cat"], line=[0]),
             B("The small request waited nine hundred seventy milliseconds: the rest of a calculation.",
               mark=["dog"], line=[1], notes=[["low", "a small request: 970 ms", "danger"]]),
         ]},
        {"part": 5, "title": "The operation goes to the hospital",
         "chips": ["`cpu.submit(...).get()`", "The carrier is free", "Up to 30 ms on a busy core"],
         "show": room("hospital"), "set": {"cat": {"tag": False}},
         "code": {"title": "PhotoService.java", "lines": [
             "ExecutorService cpu = Executors",
             "    .newFixedThreadPool(cores);",
             "",
             "Photo small = cpu.submit(",
             "    () -> resizer.resize(original))",
             "    .get();          // on the pool",
             "return storage.save(small);",
             "                    // on the virtual thread"]},
         "beats": [
             B("So the cat goes to the pet hospital. It has doctors who do only operations.",
               mark=["hospital"], set={"cat": {"pet": "none", "name": "Table"}}, move=[["hc", "req", 0, "back"], ["oh", "req", 1400]]),
             B("In the code, the hospital is a pool of platform threads, with one thread for each core.",
               mark=["hospital"], line=[0, 1], notes=[["right", "the hospital: a pool", "sand"]]),
             B("The virtual thread gives its calculation to the pool, and waits in `get()`. A thread that waits in `get()` unmounts, so the carrier is free.",
               "The virtual thread gives its calculation to the pool, and waits in get. A thread that waits in get unmounts, so the carrier is free.",
               mark=["hazel"], line=[3, 4, 5]),
             B("Now the small request waited three milliseconds. In six runs, it waited zero to thirty milliseconds.",
               mark=["dog"], notes=[["low", "with the pool: 3 ms", "mint"]]),
             B("The limit: the pool uses all cores too, so the carrier gets a core only when the operating system gives it one.",
               mark=["hospital"]),
             B("The blocking save stays on the virtual thread. Decide by the delay that a request can accept.",
               mark=["hazel"], line=[6, 7]),
         ]},
        {"part": 5, "title": "The dog runs home on four good legs",
         "chips": ["`ReentrantLock` or JDK 24+, JFR", "One shared object", "A carrier that is held"],
         "show": room("hospital"), "set": {"cat": {"pet": "none", "name": "Table"}},
         "beats": [
             B("Hazel helps the dog. It takes one minute, and he runs home on four good legs.",
               mark=["dog"], set={"dog": {"hurt": False}}, move=[["hd", "req", 0]], notes=[["right", "the dog runs home", "mint"]]),
             B("A lock, a call from outside or a long calculation can hold a carrier. JFR tells you how long, why and where.",
               mark=["hazel"]),
             B("In your code, what holds the carrier: a lock, a call from outside, or a long calculation?",
               mark=["hazel"], notes=[["low", "what holds the carrier?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/vt-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
