"""Lesson vt-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/vt04.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5, and OpenJDK 21.0.13 where the text names JDK 21). The runs are listed in
brief/retrofit/vt-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/vthreads/src"
P = "java/workbench/vthreads/l04"
K = "kotlin/workbench/vthreads/l04"
SINGLE = f"{lab}/single/l04/NativePinDemo.java"
RUN_SINGLE = "java --enable-native-access=ALL-UNNAMED vthreads/src/single/l04/NativePinDemo.java"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :vthreads:demo -Pmain=workbench.vthreads.l04.{name}"
def kt(name):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"),
            "run": demo(f"{name}Kt"), "file": f"{lab}/demo/{K}/{name}.kt"}
def jv(name):
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{P}/{name}.java"),
            "run": demo(name), "file": f"{lab}/demo/{P}/{name}.java", "alt": kt(name)}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"

# ------------------------------------------------------------------ part 1
RATE = pair("""// the slow call runs while the thread holds the monitor of the cache
public synchronized BigDecimal rate(String pair) {     // "EURUSD": euros to dollars
    BigDecimal r = rates.get(pair);
    if (r == null) {
        r = ratesService.apply(pair);                  // about 100 ms on the network
        rates.put(pair, r);
    }
    return r;
}""",
"""// the slow call runs while the thread holds the monitor of the cache
@Synchronized                                          // the same monitor as synchronized in Java
fun rate(pair: String): BigDecimal =                   // "EURUSD": euros to dollars
    rates.getOrPut(pair) { ratesService.apply(pair) }  // about 100 ms on the network""")

S0 = f"""On JDK 21 to 23, do not hold a `synchronized` lock during a slow call: the virtual thread pins its carrier. On JDK 24 and later, the same code does not pin.

A carrier is the platform thread that runs a virtual thread. A virtual thread that waits usually unmounts: its frames move to the heap, and the carrier runs a different virtual thread. A pinned virtual thread cannot unmount. Its carrier waits with it, and runs nothing.

A shop keeps exchange rates in a cache. A miss calls a rates service on the network:

{RATE}

`synchronized` takes the monitor of the object: the lock that each Java object has. The code is correct, and each rate loads one time.

`PinningDemo` shows what the monitor costs. It runs with one carrier. One virtual thread, the ticker, records the time every 50 ms. Three more virtual threads each take a lock and sleep 100 ms inside it. If no thread pins, the longest gap between two ticks stays near 50 ms.

On the test Mac, the demo printed these lines with JDK 21.0.13, and then with JDK 25.0.5:

```text
JDK 21.0.13.0.3, 1 carrier thread
synchronized + sleep     longest gap between ticks: 337 ms   pinned events: 3
ReentrantLock + sleep    longest gap between ticks:  59 ms   pinned events: 0

JDK 25.0.5.0.3, 1 carrier thread
synchronized + sleep     longest gap between ticks:  60 ms   pinned events: 0
ReentrantLock + sleep    longest gap between ticks:  58 ms   pinned events: 0
```

On JDK 21, the ticker stopped for 327 to 338 ms in three runs. Each of the three sleeps held the only carrier for 100 ms. With a `ReentrantLock`, the lock class of `java.util.concurrent`, the gap was 59 to 60 ms. On JDK 25, the two locks gave 57 to 60 ms in six runs.

Why did the monitor pin? [JEP 491](https://openjdk.org/jeps/491) gives the cause. Up to JDK 23, the JVM recorded the carrier as the holder of a monitor, and not the virtual thread. If the virtual thread left, the next virtual thread on that carrier held the monitor too. So the JVM kept the thread on its carrier. JDK 24 changed the record to the virtual thread.

The rule depends on your JDK:

- JDK 21 to 23: put a `ReentrantLock` around a slow call.
- JDK 24 and later: leave correct `synchronized` code as it is.

A lock of each type still lets one thread in at a time. The pin is gone, and the queue at the lock is not.

Next action: run the box below, and guess the gap of each line first."""

rows0 = [("JDK 21, synchronized", 337, "337 ms", "sky"), ("JDK 21, ReentrantLock", 59, "59 ms", "sky"),
         ("JDK 25, synchronized", 60, "60 ms", "sky"), ("JDK 25, ReentrantLock", 58, "58 ms", "sky")]
aria0 = ("Bars: the longest gap between two ticks. With JDK 21, 337 milliseconds for a sleep in synchronized and 59 for a sleep "
         "in a ReentrantLock. With JDK 25, 60 milliseconds for synchronized and 58 for the ReentrantLock.")
FIG0 = figure("On JDK 21, three sleeps in synchronized stopped the ticker for 337 ms, and on JDK 25 for 60 ms",
              "The longest gap between two ticks of a ticker that wants a tick every 50 ms. One carrier, and three threads that each sleep 100 ms inside a lock.",
              bars(rows0, 337, aria0, accent=0), bars(rows0, 337, aria0, accent=0, wide=False),
              "One run of `PinningDemo` for each JDK on the test Mac. Three runs with JDK 21 gave 327 to 338 ms for `synchronized`. Your times can be different.")

# ------------------------------------------------------------------ part 2
PRICES = pair("""class PriceList {
    // this line runs in <clinit>: a network call here pins the first virtual thread that uses PriceList
    static final Map<String, BigDecimal> PRICES = loadFromPriceService();
}""",
"""object PriceList {
    // this line runs in <clinit>: a network call here pins the first virtual thread that uses PriceList
    val prices: Map<String, BigDecimal> = loadFromPriceService()
}""")

S1 = f"""Keep slow calls out of class initializers and out of methods that native code calls. On JDK 25, a wait in these two places still pins.

A static initializer is the code that sets up a class at its first use. The JVM names it `<clinit>`. The third line of `PinningDemo` uses a class with a static initializer that sleeps 200 ms. On the test Mac with JDK 25, it printed:

```text
class init that sleeps   longest gap between ticks: 217 ms   pinned events: 1
    reason: VM call to workbench.vthreads.l04.PinningDemo$SlowPriceList.<clinit> on stack
```

Six runs gave 217 to 226 ms. With JDK 21, the gap was 216 to 225 ms.

Why does it pin? The JVM calls the initializer, so a frame of the JVM is on the stack, below the frames of the initializer. The JVM can move Java frames to the heap. It cannot move a frame of its own code. [JEP 491](https://openjdk.org/jeps/491) lists this case as one that stays.

This pin is easy to write:

{PRICES}

A Kotlin `object` gets its values in a static initializer too. The Kotlin demo printed the same reason, with `SlowPriceList.<clinit>` in it.

The second case is a native frame: a frame of code in C or in a different language that is not Java. `NativePinDemo` calls the C function `qsort`, and `qsort` calls a Java method that sleeps 100 ms. On the test Mac, it printed:

```text
sleep in a callback of qsort   longest gap between ticks: 128 ms   pinned events: 1
    reason: Native or VM frame on stack
```

Three runs gave 119 to 128 ms.

What does not pin on JDK 25? In a test, three virtual threads called `Object.wait(100)` inside `synchronized`. The gap was 58 to 60 ms in three runs, with no pinned event.

The fix for the two cases is the same: move the slow call. Load a price list in a start step of the program, or on first use in a cache. Do the wait before or after the native call.

Next action: run the box below, and compare the two reasons."""

FRAMES = (("Thread.sleep", "the wait of 200 ms", "stone", "code"),
          ("SlowPriceList.<clinit>", "the static initializer", "sky", "code"),
          ("A frame of the JVM", "cannot move to the heap", "acc", "lbl"),
          ("PinningDemo.lambda$main$2", "reads SlowPriceList.READY", "sky", "code"),
          ("VirtualThread.run", "the start of the virtual thread", "stone", "code"))
def stack(wide):
    label = ("The stack of the pinned virtual thread, with the newest frame at the top: Thread.sleep, then the static "
             "initializer of SlowPriceList, then a frame of the JVM that cannot move to the heap, then the lambda of the demo "
             "that reads the class, then VirtualThread.run.")
    w, x = (320, 190) if wide else (320, 10)
    s = Svg(700 if wide else 340, 312, label)
    s.text(x + w / 2, 16, "newest frame", "cap mute")
    for i, (name, sub, hue, cls) in enumerate(FRAMES):
        s.card(x, 26 + i * 52, w, 46, name, hue, cls=cls, sub=sub)
    s.text(x + w / 2, 300, "oldest frame", "cap mute")
    return s.svg()

FIG1 = figure("A frame of the JVM is below the initializer, so the thread cannot unmount",
              "The stack of the pinned virtual thread of `PinningDemo`. The orange frame is the call of the JVM that runs the initializer.",
              stack(True), stack(False),
              "The four Java frames are from the JFR event of one run on the test Mac (JDK 25). The event does not list the frame of the JVM. Its reason says `VM call to ... <clinit> on stack`.")

# ------------------------------------------------------------------ part 3
S2 = """Record the JFR event `jdk.VirtualThreadPinned` to find each pin in a program. JFR, the Java Flight Recorder, is a recorder in the JVM. It writes events to a file while the program runs.

The settings file `lib/jfr/default.jfc` of the JDK turns this event on, with a threshold of 20 ms. So JFR records each pinned wait that takes longer than 20 ms. Two commands record a program and print its pins:

```bash
java -XX:StartFlightRecording=filename=pin.jfr -jar shop.jar
jfr print --events jdk.VirtualThreadPinned --stack-depth 10 pin.jfr
```

For the class initializer of `PinningDemo`, the second command printed this event on the test Mac with JDK 25. Some lines are left out:

```text
jdk.VirtualThreadPinned {
  duration = 206 ms
  blockingOperation = "LockSupport.park"
  pinnedReason = "VM call to workbench.vthreads.l04.PinningDemo$SlowPriceList.<clinit> on stack"
  carrierThread = "ForkJoinPool-1-worker-1" (javaThreadId = 31)
  stackTrace = [
    java.lang.Thread.sleep(long) line: 540
    workbench.vthreads.l04.PinningDemo.sleep(long) line: 83
    workbench.vthreads.l04.PinningDemo$SlowPriceList.<clinit>() line: 29
    workbench.vthreads.l04.PinningDemo.lambda$main$2() line: 43
  ]
}
```

Read three things in an event:

1. `duration`: how long the carrier waited.
2. `pinnedReason`: why the thread did not unmount.
3. The first frame of your code in `stackTrace`: the line to change.

Without `--stack-depth`, `jfr print` showed five frames in the test, and all five were frames of the JDK.

With JDK 21, the event had only the duration and the stack. The reason and the carrier are new fields of JDK 24, and [JEP 491](https://openjdk.org/jeps/491) names them.

Articles from 2023 name a different tool: the system property `-Djdk.tracePinnedThreads=full`. On the test Mac with JDK 21, it printed a stack with the text `reason:MONITOR` for the sleep in `synchronized`. With JDK 25, it printed nothing for the class initializer, and JFR recorded that pin in the same run. JEP 491 says that the property is no longer needed.

So on JDK 25, a run with this property and no output proves nothing.

Next action: run the box below, and find the line of the demo in the stack."""

def event(wide):
    """One event of JFR and its parts, in the order of the output."""
    label = ("The parts of one jdk.VirtualThreadPinned event. duration, 206 milliseconds: how long the carrier waited. pinnedReason, VM call to clinit: why the thread did "
             "not unmount. The first frames of the stack are from the JDK. PinningDemo.sleep, line 83, is the first frame of your code.")
    parts = [("duration = 206 ms", "how long the carrier waited", "sky"), ("pinnedReason = VM call", "why it did not unmount", "acc"),
             ("Thread.sleep, line 540", "a frame of the JDK", "stone"), ("PinningDemo.sleep, line 83", "the first frame of your code", "mint")]
    if wide:
        s = Svg(700, 206, label)
        s.rect(109, 6, 264, 194, "card")
        s.text(241, 25, "jdk.VirtualThreadPinned", "cap")
        for i, (a, b, hue) in enumerate(parts):
            y = 36 + i * 40
            s.card(121, y, 240, 32, a, hue)
            s.line(379, y + 16, 409, y + 16, "ln-b")
            s.text(417, y + 20.5, b, "lbl" if hue == "acc" else "cap", "start")
        return s.svg()
    s = Svg(340, 252, label)
    s.rect(10, 6, 320, 240, "card")
    s.text(170, 25, "jdk.VirtualThreadPinned", "cap")
    for i, (a, b, hue) in enumerate(parts):
        s.card(22, 36 + i * 51, 296, 46, a, hue, sub=b)
    return s.svg()

FIG2 = figure("One pin event says how long the carrier waited, why, and in which line of your code",
              "The parts of the event of `PinningDemo`, in the order of the output, and what each part tells you.",
              event(True), event(False),
              "From one recording with JDK 25 on the test Mac, with some lines left out. With JDK 21, the event had only the duration and the stack.")

# ------------------------------------------------------------------ part 4
CACHE = pair("""// SimpleDateFormat is not thread safe, so each thread keeps its own
static final ThreadLocal<SimpleDateFormat> FORMAT =
        ThreadLocal.withInitial(() -> new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSS'Z'"));""",
"""// SimpleDateFormat is not thread safe, so each thread keeps its own
val FORMAT: ThreadLocal<SimpleDateFormat> =
    ThreadLocal.withInitial { SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss.SSS'Z'") }""")

S3 = f"""Do not keep a cache in a `ThreadLocal` when each task has its own virtual thread. The cache then builds one object for each task.

A `ThreadLocal` is a variable with one value for each thread. An old pattern uses it as a cache for an object that is not thread safe:

{CACHE}

On a pool of 200 threads, this code builds 200 formatters, and each thread uses its formatter again for each request. A virtual thread is new for each task, so it starts with no value. `withInitial` then builds a formatter, the task uses it one time, and the thread ends.

`ThreadLocalCostDemo` formats 100,000 times in three ways, and it counts the formatters. On the test Mac, one run printed:

```text
ThreadLocal cache, pool of 8 platform threads  formatters built:       8   time:   164 ms
ThreadLocal cache, virtual thread per task     formatters built: 100,000   time:   216 ms
shared DateTimeFormatter, virtual threads      formatters built:       1   time:    96 ms
```

The three counts were the same in each run. No line of the output is an error. The cache did its work 100,000 times: build, use one time, discard.

A buffer in a `ThreadLocal` costs more, because it holds memory while its thread lives. A test on the test Mac gave each thread a buffer of 64 KB:

- A pool of 200 threads handled 10,000 requests, and the heap grew by 17 MB.
- 10,000 virtual threads waited at the same time, and the heap grew by 658 to 661 MB.

With 100,000 such virtual threads and a heap of 1 GB, the test ended with `OutOfMemoryError`.

Choose the first fix that fits:

1. Share one immutable object. `DateTimeFormatter` of `java.time` is immutable, so all threads can use one. This is the third line of the demo.
2. For an expensive object that is not thread safe, keep a small shared pool of objects.
3. For a cheap object, make it at the place of use.

To find the thread locals of a program, start it with `-Djdk.traceVirtualThreadLocals=true`. This property is not in the documentation of the JDK. On the test Mac with JDK 25, it printed a stack trace when a virtual thread set a value.

Next action: run the box below, and guess the three counts first."""

rows3 = [("Pool of 8 platform threads", 8, "8", "butter"), ("One virtual thread for each task", 100_000, "100,000", "butter"),
         ("One shared DateTimeFormatter", 1, "1", "butter")]
aria3 = ("Bars: formatters built for 100,000 tasks. A ThreadLocal cache on a pool of 8 platform threads built 8. The same "
         "cache with one virtual thread for each task built 100,000. One shared DateTimeFormatter is 1 object.")
FIG3 = figure("With one virtual thread for each task, the ThreadLocal cache built 100,000 formatters",
              "Formatter objects built for 100,000 tasks. The first two rows use the same `ThreadLocal` cache.",
              bars(rows3, 100_000, aria3, accent=1), bars(rows3, 100_000, aria3, accent=1, wide=False),
              "`ThreadLocalCostDemo` on the test Mac: the same counts in three runs. The bars of 8 and of 1 are too short to draw to scale.")

# ------------------------------------------------------------------ part 5
S4 = """Do not expect a shorter time for work that only calculates. Virtual threads make a wait cheap, and a calculation has no wait.

A calculation needs a core for its full time. [JEP 444](https://openjdk.org/jeps/444) says that the scheduler has one carrier for each processor by default. So on 12 cores, 12 virtual threads calculate at one time. A pool of 12 platform threads gives the same number.

`CpuBoundDemo` tests this. Each of 64 tasks calculates the SHA-256 checksum of a buffer of 1 MB, 20 times. A checksum is a short number that a function calculates from data, and the task never waits. The tasks run on a pool with one platform thread for each core, and then on one virtual thread for each task. On the test Mac, one run printed:

```text
fixed pool of 12 platform threads  64 tasks in    68 ms
virtual thread per task            64 tasks in    70 ms
```

Seven runs gave 65 to 72 ms for the pool, and 69 to 104 ms for the virtual threads. With 256 tasks, five runs gave 238 to 257 ms and 223 to 301 ms. The ranges overlap, so the test shows no gain and no loss.

Compare this with tasks that wait. `WallDemo`, from the lesson "The thread-per-request wall", runs 2,000 tasks that each sleep 100 ms. On the test Mac, a pool of 100 threads took 2,151 to 2,168 ms in three runs. One virtual thread for each task took 117 to 125 ms.

Why is the result so different? A task that sleeps needs no core while it waits, so 2,000 of them overlap on 12 carriers. A task that calculates holds a core until it ends.

JEP 444 says the same in one sentence: virtual threads give scale, and they do not give speed. They do not run code faster than platform threads.

Next action: run the box below, and guess which line is first."""

rows4 = [("Pool of 12 platform threads", 68, "68 ms", "mint"), ("One virtual thread for each task", 70, "70 ms", "mint")]
aria4 = ("Bars: 64 tasks that only calculate took 68 milliseconds on a pool of 12 platform threads, and 70 milliseconds with "
         "one virtual thread for each task.")
FIG4 = figure("64 calculations took 68 ms on a pool of 12 platform threads, and 70 ms on virtual threads",
              "Time for 64 tasks that each calculate a SHA-256 checksum of 1 MB, 20 times. The computer has 12 cores.",
              bars(rows4, 70, aria4, accent=1), bars(rows4, 70, aria4, accent=1, wide=False),
              "One run of `CpuBoundDemo` on the test Mac. Seven runs gave 65 to 72 ms for the pool and 69 to 104 ms for the virtual threads. The times change with the load of the computer.")

# ------------------------------------------------------------------ part 6
PUBLISH = pair("""private final ExecutorService cpu = Executors.newFixedThreadPool(Runtime.getRuntime().availableProcessors());

Photo publish(Photo original) throws Exception {
    Photo small = cpu.submit(() -> resizer.resize(original)).get();   // the calculation, on the pool
    return storage.save(small);                                       // the blocking call, on the virtual thread
}""",
"""private val cpu = Executors.newFixedThreadPool(Runtime.getRuntime().availableProcessors())

fun publish(original: Photo): Photo {
    val small = cpu.submit(Callable { resizer.resize(original) }).get()   // the calculation, on the pool
    return storage.save(small)                                            // the blocking call, on the virtual thread
}""")

S5 = f"""Send a long calculation to a pool of platform threads, and let the virtual thread wait for the result. On a virtual thread, the calculation holds its carrier until it ends.

[JEP 444](https://openjdk.org/jeps/444) says that the scheduler has no time sharing for virtual threads. It does not take a carrier away from a thread that calculates. The operating system does this for platform threads: it stops a thread after some milliseconds, and a different thread gets the core.

`BusyCarriersDemo` shows the cost. It starts one calculation of 1,000 ms for each core. After 20 ms, a small request starts on a new virtual thread. The demo prints how long the small request waited before its first line ran. On the test Mac, one run printed:

```text
12 calculations on virtual threads:      the small request waited   970 ms
12 calculations on a platform pool:      the small request waited     3 ms
```

In the first line, the 12 calculations held all 12 carriers. The small request waited 954 to 974 ms in six runs: the rest of a calculation.

In the second line, each virtual thread gives its calculation to a pool of platform threads, and waits in `get()`. A thread that waits in `get()` unmounts, so the carriers are free. The small request waited 0 to 30 ms in six runs.

The pattern in code:

{PUBLISH}

The limit: the pool uses all cores too. The carrier of the small request gets a core only when the operating system gives it one, and that took up to 30 ms.

How long is too long? The other requests wait as long as the calculation takes. So decide by the delay that a request can accept.

Next action: run the box below, and guess the wait of each line first."""

def carriers(pool):
    """The pool, the 12 carriers and the small request. pool: the calculations run on the platform pool."""
    def draw(s, x, y):
        def row(y0, busy):
            for i in range(12):
                s.rect(x + i * 27, y0, 23, 26, "card mint" if busy else "card", rx=4)
        if pool:
            s.text(x + 160, y + 12, "12 platform threads calculate", "cap")
            row(y + 20, True)
        else:
            s.text(x + 160, y + 37, "no pool", "cap mute")
        s.text(x + 160, y + 74, "12 carriers are free" if pool else "12 carriers calculate", "cap")
        row(y + 82, not pool)
        s.line(x + 160, y + 138, x + 160, y + 113, "ln", head=True)
        s.card(x + 30, y + 141, 260, 50, "Small request: 3 ms" if pool else "Small request: 970 ms", "sky" if pool else "acc",
               sub="gets a free carrier" if pool else "waits for a carrier")
    return draw
LABEL5 = ("Two panels. On the left, 12 calculations on virtual threads hold all 12 carriers, and a small request waits 970 milliseconds "
          "for a carrier. On the right, 12 platform threads of a pool do the calculations, the 12 carriers are free, and the small "
          "request gets a carrier after 3 milliseconds.")
VIRT5 = ("Calculations on virtual threads", carriers(False))
POOL5 = ("Calculations on a platform pool", carriers(True))
FIG5 = figure("12 calculations on virtual threads held all 12 carriers, so a small request waited 970 ms",
              "Each square is a thread, and a green square calculates. The small request starts 20 ms after 12 calculations of 1,000 ms each.",
              compare(LABEL5, 197, VIRT5, POOL5), compare(LABEL5, 197, VIRT5, POOL5, wide=False),
              "One run of `BusyCarriersDemo` on the test Mac, with 12 cores. Six runs gave 954 to 974 ms with no pool, and 0 to 30 ms with the pool. With the pool, the 12 virtual threads wait in `get()`, and they hold no carrier.")

# ------------------------------------------------------------------ the record
JFR_BOX = ("java -XX:StartFlightRecording=filename=pin.jfr \\\n"
           "     -cp vthreads/build/classes/java/demo workbench.vthreads.l04.PinningDemo init\n"
           "jfr print --events jdk.VirtualThreadPinned --stack-depth 10 pin.jfr\n")

L = {
 "id": "vt-04",
 "format": 2,
 "title": "Pinning, ThreadLocals and other traps",
 "minutes": 65,
 "goal": "By the end, you can say what pins a virtual thread on JDK 21 and on JDK 25, and find a pin with JFR. You can fix three traps: a lock around a slow call, a `ThreadLocal` cache, and a long calculation on a virtual thread.",
 "before": [
  {"id": "vt-02", "idea": "A virtual thread that waits unmounts: its frames move to the heap, and its carrier runs a different virtual thread."},
  {"id": "conc-04", "idea": "`synchronized` takes the monitor of an object, and one thread at a time holds it."},
  {"id": "conc-11", "idea": "A `ThreadLocal` is a variable with one value for each thread."}
 ],
 "warmup": {
  "q": "A program runs with one carrier thread. A ticker virtual thread records the time every 50 ms. Three more virtual threads each sleep 100 ms inside `synchronized`. On JDK 25, what is the longest gap between two ticks?",
  "options": ["About 60 ms", "About 110 ms", "About 330 ms", "More than 1 second"],
  "answer": 0,
  "why": "On the test Mac with JDK 25, the gap was 57 to 60 ms in six runs. Since JDK 24, a virtual thread that sleeps in `synchronized` unmounts, so the ticker gets the carrier. With JDK 21, the same demo gave 327 to 338 ms: each sleep held the only carrier."
 },
 "sections": [
  {"h": "On JDK 21, a sleep in synchronized pins the carrier", "body": S0, "figure": FIG0,
   "refs": [{"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": "https://openjdk.org/jeps/491", "kind": "read"}],
   "try": {"title": "Stop the ticker with a pin", "minutes": 4,
    "steps": ["Run `java -version`. Then guess the longest gap of the first two lines for your JDK.",
              "Run the command of the box from the `labs` folder.",
              "If your computer has JDK 21, run the class with its `java` command: `java -cp vthreads/build/classes/java/demo workbench.vthreads.l04.PinningDemo`."],
    "code": jv("PinningDemo"),
    "expect": "With JDK 24 or later, the first two lines show a gap near 60 ms and 0 pinned events. On the test Mac with JDK 25, the gaps were 57 to 60 ms. With JDK 21, the first line showed 327 to 338 ms and 3 pinned events, and the second line 59 to 60 ms. The third line is the subject of the next part."}},
  {"h": "A class initializer and a native frame still pin on JDK 25", "body": S1, "figure": FIG1,
   "try": {"title": "Pin with a native frame", "minutes": 4,
    "steps": ["Run `PinningDemo` with `-Pargs=init`, and read the reason line.",
              "Run the command of the box from the `labs` folder. It needs JDK 22 or later.",
              "Compare the two reason lines."],
    "code": {"lang": "java", "solo": True, "title": "NativePinDemo.java", "src": read(SINGLE), "run": RUN_SINGLE, "file": SINGLE},
    "expect": "On the test Mac with JDK 25, the class initializer gave a gap of 217 to 226 ms and the reason `VM call to workbench.vthreads.l04.PinningDemo$SlowPriceList.<clinit> on stack`. The native program gave 119 to 128 ms and the reason `Native or VM frame on stack`. Each run recorded one pinned event. The last line of the native program is `sorted: 1, 2`."}},
  {"h": "JFR records each pin, with its reason and its stack", "body": S2, "figure": FIG2,
   "try": {"title": "Read a pinned event", "minutes": 4,
    "steps": ["Run `PinningDemo` one time with Gradle, so that the classes are compiled.",
              "Run the two commands of the box from the `labs` folder.",
              "Find the frame with `<clinit>` in the stack, and read the reason."],
    "code": {"lang": "bash", "title": "Record and print the pins", "src": JFR_BOX},
    "expect": "The second command prints one `jdk.VirtualThreadPinned` event. On the test Mac with JDK 25, the duration was 206 ms, and the reason was `VM call to workbench.vthreads.l04.PinningDemo$SlowPriceList.<clinit> on stack`. The stack has `PinningDemo$SlowPriceList.<clinit>() line: 29`. With JDK 21, the event has no reason and no carrier. Your duration and thread numbers can be different."}},
  {"h": "A ThreadLocal cache builds one object for each task", "body": S3, "figure": FIG3,
   "try": {"title": "Count the formatters", "minutes": 3,
    "steps": ["Read `ThreadLocalCostDemo`, and write the three counts that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Run it two more times, and compare the times of the three lines."],
    "code": jv("ThreadLocalCostDemo"),
    "expect": "The counts are 8, then 100,000, then 1, in each run. On the test Mac, three runs took 139 to 164 ms, 172 to 216 ms and 96 to 116 ms. The times change with the load of the computer. The counts do not change."}},
  {"h": "Work that only calculates gains nothing", "body": S4, "figure": FIG4,
   "try": {"title": "Calculate on virtual threads", "minutes": 3,
    "steps": ["Read `CpuBoundDemo`, and guess which line is first.",
              "Run the command of the box from the `labs` folder two times.",
              "Add `-Pargs='256 20'` for 256 tasks, and run again."],
    "code": jv("CpuBoundDemo"),
    "expect": "The two lines take about the same time. On the test Mac, 64 tasks took 65 to 72 ms on the pool. They took 69 to 104 ms on virtual threads. 256 tasks took 238 to 257 ms and 223 to 301 ms. The line that is first can change from run to run. Your times depend on the number of cores."}},
  {"h": "A long calculation holds its carrier", "body": S5, "figure": FIG5,
   "try": {"title": "Make a small request wait", "minutes": 4,
    "steps": ["Read `BusyCarriersDemo`, and guess the wait of each line.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=3000` for calculations of 3,000 ms, and run again."],
    "code": jv("BusyCarriersDemo"),
    "expect": "On the test Mac, the small request waited 954 to 974 ms behind the virtual threads, and 0 to 30 ms with the platform pool. With calculations of 3,000 ms, it waited 2,959 to 2,977 ms and 1 to 142 ms in four runs. The first wait grows with the calculation. The second wait depends on the load of the computer."}}
 ],
 "analogy": "In a restaurant, a waiter is a carrier and an order slip is a virtual thread. A slip that waits goes on a board, and its waiter takes a different slip. Now one dish needs a hot pan, and a waiter with a hot pan in his hand cannot put the slip on the board. He stands at the stove until the dish is ready: that is a pin, and the pan is the monitor on JDK 21. The picture breaks at JDK 24: no kitchen has a board that holds a hot pan. The JVM changed its record of the holder, so the pan now goes on the board with its slip.",
 "in_your_world": "First find the JDK version of each service in production, because the rule for `synchronized` depends on it. Then search your code for `ThreadLocal.withInitial`, and for a `static` block or a Kotlin `object` that calls the network. Search also for a loop that calculates in a request handler. In a load test, start the service with `-XX:StartFlightRecording`, and print the `jdk.VirtualThreadPinned` events after the test. On JDK 21 to 23, the libraries count too: a database driver that holds a monitor during a network read pins in the same way.",
 "mistake": "The usual mistake is to apply advice from 2023 to JDK 25. A team replaces each `synchronized` with a `ReentrantLock`, and starts the service with `-Djdk.tracePinnedThreads=full` to prove that no pin is left. On the test Mac with JDK 25, `synchronized` and `ReentrantLock` gave the same gap of 57 to 60 ms, so the change gave nothing. The property printed nothing, also for the pin in a class initializer. Record the JFR event, and change only the code that an event names.",
 "compare": {
  "title": "From a monitor to a ReentrantLock, for JDK 21 to 23",
  "java": {"title": "Java: synchronized changes to ReentrantLock",
           "src": "// JDK 21 to 23: this pins for the full call of the rates service\npublic synchronized BigDecimal rate(String pair) {\n    return rates.computeIfAbsent(pair, ratesService);\n}\n\n// each JDK from 21: a thread that waits for this lock unmounts\nprivate final ReentrantLock lock = new ReentrantLock();\n\npublic BigDecimal rate(String pair) {\n    lock.lock();\n    try {\n        return rates.computeIfAbsent(pair, ratesService);   // rates is a plain HashMap\n    } finally {\n        lock.unlock();\n    }\n}"},
  "kotlin": {"title": "Kotlin: @Synchronized changes to withLock",
             "src": "// JDK 21 to 23: @Synchronized and synchronized(lock) {} are monitors, and pin in the same way\n@Synchronized\nfun rate(pair: String): BigDecimal = rates.getOrPut(pair) { ratesService.apply(pair) }\n\n// each JDK from 21: withLock does lock, try, finally and unlock\nprivate val lock = ReentrantLock()\n\nfun rate(pair: String): BigDecimal = lock.withLock {\n    rates.getOrPut(pair) { ratesService.apply(pair) }   // rates is a plain HashMap\n}"},
  "note": "The two versions make the same change: the monitor goes, and a `ReentrantLock` is around the same lines. Kotlin has no `synchronized` modifier. Its `@Synchronized` annotation and its `synchronized(lock) { }` function use the same monitor as Java. In `PinningDemo`, the Kotlin `synchronized` block gave the same result as the Java block: 60 ms and no pinned event on JDK 25.\n\n`withLock` is an `inline` function of the Kotlin standard library. It writes the `lock()`, the `try` and the `finally` for you.\n\nNo version loads two different rates at the same time, because one lock is around all loads."
 },
 "worked": {
  "title": "Find and fix a pin with a JFR recording, on JDK 21",
  "steps": [
   {"say": "A service runs on JDK 21, with one virtual thread for each request. Four requests ask the rates cache of the lab for four different rates, and the rates service takes 100 ms. Record the program with JFR, and print the pinned events. `shop.jar` is the name of the program in this example.",
    "code": "java -XX:StartFlightRecording=filename=rates.jfr -jar shop.jar\njfr print --events jdk.VirtualThreadPinned --stack-depth 12 rates.jfr", "lang": "bash", "solo": True},
   {"say": "Read one event. On the test Mac with JDK 21, the recording had four events of 104 to 110 ms: one for each rate. Go down the stack to the first frame of your code that holds a lock. Here it is `FxRateCache.rate`, a `synchronized` method.",
    "code": "jdk.VirtualThreadPinned {\n  duration = 110 ms\n  eventThread = \"\" (javaThreadId = 26, virtual)\n  stackTrace = [\n    java.lang.VirtualThread.parkOnCarrierThread(boolean, long) line: 689\n    java.lang.VirtualThread.parkNanos(long) line: 648\n    java.lang.VirtualThread.sleepNanos(long) line: 807\n    java.lang.Thread.sleep(long) line: 507\n    RatesMain.lambda$main$0(String) line: 7\n    workbench.vthreads.l04.FxRateCache.rate(String) line: 30\n    ...\n  ]\n}", "lang": "text"},
   {"say": "Replace the monitor with a `ReentrantLock`, and keep the rule that each rate loads one time. The lock still lets one caller in at a time. A thread that waits for it, or that waits inside it, now unmounts.",
    "code": "private final ReentrantLock lock = new ReentrantLock();\n\npublic BigDecimal rate(String pair) {\n    lock.lock();                                 // 1. take the lock, before the try\n    try {\n        BigDecimal r = rates.get(pair);\n        if (r == null) {\n            r = ratesService.apply(pair);        // 2. the slow call: the thread unmounts here\n            rates.put(pair, r);\n        }\n        return r;\n    } finally {\n        lock.unlock();                           // 3. always release\n    }\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "private val lock = ReentrantLock()\n\nfun rate(pair: String): BigDecimal = lock.withLock {   // 1. take the lock\n    rates[pair] ?: ratesService.apply(pair)          // 2. the slow call: the thread unmounts here\n        .also { rates[pair] = it }\n}                                                    // 3. withLock always releases"},
   {"say": "Record the program again. On the test Mac with JDK 21, the new recording had no `jdk.VirtualThreadPinned` event. The time did not change: the four rates took 443 ms before the fix and 436 ms after it. One lock is still around all loads. The fix frees the carriers for other requests. It does not make the four loads run at the same time."}
  ]
 },
 "lab": {
  "title": "Remove a monitor around a slow call, and remove a ThreadLocal cache",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/FxRateCache.java", f"{lab}/main/{P}/ReceiptStamp.java"],
  "run": "./gradlew :vthreads:test --tests 'workbench.vthreads.l04.*'",
  "steps": [
   "Run the tests, and read the messages. On the test Mac with JDK 25, two of six tests failed: the monitor test and the count of formatters. With JDK 21, the JFR test failed too.",
   "In `FxRateCache`, remove the two `synchronized` modifiers, and add a `ReentrantLock` field. In `rate` and in `size`, call `lock()` before a `try`, and call `unlock()` in the `finally`.",
   "Read the test `noPinnedEvents` in `TrapsTest`. It records `jdk.VirtualThreadPinned` while four virtual threads load four rates, and it expects no event.",
   "In `ReceiptStamp`, replace the `ThreadLocal` with one `static final DateTimeFormatter` that has `.withZone(ZoneOffset.UTC)`. Add 1 to `BUILT` at the place that builds it.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "The monitor test calls `Thread.holdsLock(cache)` in the rates service. It returns `true` only for a `synchronized` monitor of the cache, and never for a `ReentrantLock`.",
   "Keep a lock around the load. One test sends 200 virtual threads for two rates, and it expects exactly one call of the rates service for each rate.",
   "`DateTimeFormatter.ofPattern(\"yyyy-MM-dd'T'HH:mm:ss.SSS'Z'\")` needs a time zone to format an `Instant`. Format with `FORMAT.format(Instant.ofEpochMilli(epochMillis))`."
  ],
  "done_when": "All six tests in `TrapsTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Remove the monitor from memory",
  "minutes": 4,
  "prompt": "Close this page and the lab. This method runs on JDK 21: `synchronized PriceList prices() { if (list.isOld()) list = priceService.fetch(); return list; }`. Write it again so that it holds no monitor during the slow call, and does the same work. Then say in one sentence if you change it on JDK 25.",
  "answer": {"lang": "java", "src": "private final ReentrantLock lock = new ReentrantLock();\n\nPriceList prices() {\n    lock.lock();                              // before the try\n    try {\n        if (list.isOld()) list = priceService.fetch();   // can wait: the thread unmounts\n        return list;\n    } finally {\n        lock.unlock();\n    }\n}\n// On JDK 25: no change. synchronized does not pin there (JEP 491).",
             "alt": {"lang": "kotlin", "src": "private val lock = ReentrantLock()\n\nfun prices(): PriceList = lock.withLock {      // lock, try, finally, unlock\n    if (list.isOld()) list = priceService.fetch()   // can wait: the thread unmounts\n    list\n}\n// On JDK 25: no change. @Synchronized does not pin there (JEP 491)."}}
 },
 "recap": [
  "On JDK 21 to 23, a wait in `synchronized` pins the carrier. On JDK 24 and later it does not, so leave correct `synchronized` code as it is.",
  "On JDK 25, a wait in a class initializer or below a native frame still pins.",
  "The JFR event `jdk.VirtualThreadPinned` records each pin over 20 ms. On JDK 25, `-Djdk.tracePinnedThreads` prints nothing.",
  "A `ThreadLocal` cache builds one object for each virtual thread, and that is one for each task. Share one immutable object.",
  "Work that only calculates takes the same time on virtual threads and on a pool with one thread for each core.",
  "A long calculation holds its carrier, so send it to a pool of platform threads and wait for the result."
 ],
 "quiz": [
  {"q": "A service runs on JDK 25. Its old database code has `synchronized` blocks around each query. You move the request handlers to virtual threads. What do you do with these blocks?",
   "options": ["Replace each block with a `ReentrantLock` before the move, to prevent pins",
               "Leave them, and record `jdk.VirtualThreadPinned` in a load test",
               "Start the service with `-Djdk.tracePinnedThreads=full`, and fix what it prints",
               "Run each query on a new platform thread"],
   "answer": 1,
   "why": "Since JDK 24, a wait in `synchronized` does not pin. On the test Mac with JDK 25, `synchronized` and `ReentrantLock` gave the same gap of 57 to 60 ms. The trace property printed nothing on JDK 25, so only the JFR event shows the pins that are left."},
  {"q": "On JDK 25, a virtual thread reads `PriceList.PRICES` for the first time. The static initializer of `PriceList` loads the prices from the network in 2 seconds. What occurs with the carrier of that thread?",
   "options": ["It is free, because JDK 24 removed all pins",
               "It is free, because a network read always unmounts",
               "It waits for the 2 seconds, with the virtual thread on it",
               "The JVM adds a new carrier for each such wait"],
   "answer": 2,
   "why": "A wait inside a class initializer still pins: a frame of the JVM is on the stack. On the test Mac with JDK 25, a sleep of 200 ms in an initializer stopped the ticker for 217 to 226 ms. JFR gave the reason `VM call to ... <clinit> on stack`."},
  {"q": "A checkout calculates a checksum of each request with a `ThreadLocal<MessageDigest>` cache. It moves from a pool of 200 threads to one virtual thread for each request, and handles 1,000,000 requests. About how many `MessageDigest` objects does it build?",
   "options": ["200, the same number as before", "One for each carrier thread", "One, because virtual threads share thread locals", "About 1,000,000"],
   "answer": 3,
   "why": "Each request runs on a new virtual thread with no value, so `withInitial` runs one time for each request. On the test Mac, 100,000 tasks built 100,000 formatters in this way."},
  {"q": "A program on 12 cores resizes 12,000 photos. Each photo takes 50 ms of calculation with no wait. It uses `newFixedThreadPool(12)`. You change it to `newVirtualThreadPerTaskExecutor()`. What is the new time?",
   "options": ["About the same: 50 seconds", "About 50 ms, because all photos run at one time", "About 12 times shorter", "It never ends, because virtual threads cannot calculate"],
   "answer": 0,
   "why": "The scheduler has 12 carriers, so 12 photos calculate at one time: 12,000 × 50 ms / 12 = 50 s, the same as the pool. On the test Mac, 64 calculations took 65 to 72 ms on the pool and 69 to 104 ms on virtual threads."},
  {"q": "`SimpleDateFormat` is not thread safe. Which fix is correct on a pool of platform threads and also on one virtual thread for each task, with no state for each thread?",
   "options": ["A `ThreadLocal<SimpleDateFormat>`", "A `volatile SimpleDateFormat` field", "One shared `DateTimeFormatter`", "A `synchronized` block around each `format` call"],
   "answer": 2,
   "why": "An immutable object is safe for any number of threads, with no copy and no lock. The `ThreadLocal` builds one formatter for each task on virtual threads. `volatile` protects only the field, and not the state inside the formatter. The `synchronized` block is correct, but each caller waits in a queue.",
   "from": "conc-11"}
 ],
 "flashcards": [
  {"front": "What is a pinned virtual thread?", "back": "A virtual thread that waits and cannot unmount. Its carrier waits with it."},
  {"front": "Does a wait inside `synchronized` pin a virtual thread on JDK 25?", "back": "No. JEP 491 removed this pin in JDK 24. On JDK 21 to 23 it pins."},
  {"front": "What still pins a virtual thread on JDK 25?", "back": "A wait inside a class initializer (`<clinit>`), and a wait in Java code that native code called."},
  {"front": "How do you find pins on JDK 24 and later?", "back": "Record the JFR event `jdk.VirtualThreadPinned` (on by default, threshold 20 ms), and print it with `jfr print`."},
  {"front": "Why does a `ThreadLocal` cache fail with one virtual thread for each task?", "back": "Each task has a new thread with no value, so the cache builds one object for each task."},
  {"front": "Do virtual threads make a calculation faster?", "back": "No. One carrier for each core runs them, and a thread that calculates holds its carrier."},
  {"front": "Which Kotlin code replaces `@Synchronized` around a slow call on JDK 21?", "back": "`private val lock = ReentrantLock()` and `lock.withLock { ... }` from `kotlin.concurrent`."}
 ],
 "terms": [
  {"term": "Pin", "plain": "A virtual thread waits and stays on its carrier, so the carrier waits too."},
  {"term": "Monitor", "plain": "The lock that each Java object has. `synchronized` and `@Synchronized` take it."},
  {"term": "ReentrantLock", "plain": "The lock class of `java.util.concurrent`. A virtual thread that waits for it unmounts on each JDK from 21."},
  {"term": "Static initializer", "plain": "The code that sets up a class at its first use. The JVM names it `<clinit>`."},
  {"term": "Native frame", "plain": "A frame on the stack that belongs to code in C or in a different language that is not Java."},
  {"term": "JFR", "plain": "Java Flight Recorder: a recorder in the JVM that writes events to a file while the program runs."},
  {"term": "jdk.VirtualThreadPinned", "plain": "The JFR event for a pinned wait that takes longer than the threshold."}
 ],
 "explain_back": {
  "prompt": "A person in your team read an article from 2023 and wants to remove each `synchronized` before the move to virtual threads. The service runs on JDK 25. Explain what a pin is, if the change helps, and what you check.",
  "answer": "A pin is a virtual thread that waits and cannot unmount, so its carrier waits with it. On JDK 21 to 23, a wait in `synchronized` pinned. JDK 24 removed that pin, and on the test Mac with JDK 25 a sleep in `synchronized` gave the same result as a `ReentrantLock`. So the change gives nothing on JDK 25. I record `jdk.VirtualThreadPinned` in a load test, because class initializers and native frames still pin. I also search for `ThreadLocal` caches and for long calculations on virtual threads."
 },
 "deeper": {
  "minutes": 10,
  "body": "A pin can stop a full service, and not only one carrier. [JEP 491](https://openjdk.org/jeps/491) describes the case for JDK 21 to 23. A virtual thread that waits to enter a monitor also blocks its carrier. If all carriers are pinned or blocked in this way, no virtual thread can run. A thread that can release the lock then gets no carrier.\n\nEngineers at Netflix described such a case in production in 2024, in the article [Java 21 Virtual Threads: Dude, Where's My Lock?](https://netflixtechblog.com/java-21-virtual-threads-dude-wheres-my-lock-3052540e231d).\n\nJEP 491 also lists a third case that stays on JDK 24: a virtual thread that waits while a different thread initializes a class. This lesson did not test that case.\n\nThe JFR test of the lab is a pattern for your own tests. Start a `jdk.jfr.Recording`, enable `jdk.VirtualThreadPinned`, run a real piece of work on virtual threads, and stop the recording. Then check that the recording has no such event. Run the work one time before the recording starts, so that class loading is not in it."
 },
 "sources": [
  {"title": "JEP 491: Synchronize Virtual Threads without Pinning", "url": "https://openjdk.org/jeps/491"},
  {"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444"},
  {"title": "ReentrantLock (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/locks/ReentrantLock.html"},
  {"title": "jdk.jfr.Recording (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/jdk.jfr/jdk/jfr/Recording.html"},
  {"title": "Java 21 Virtual Threads: Dude, Where's My Lock? (Netflix Technology Blog)", "url": "https://netflixtechblog.com/java-21-virtual-threads-dude-wheres-my-lock-3052540e231d"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/vt04_stage.py)
from vt04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/vt-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
