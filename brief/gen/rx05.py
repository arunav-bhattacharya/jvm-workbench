"""Lesson rx-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/rx05.py

Each number and each output in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Reactor 3.8.8). The runs are listed in brief/retrofit/rx-05.md.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, tw

lab = "labs/reactive/src"
P = "java/workbench/reactive/l05"
K = "kotlin/workbench/reactive/l05"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :reactive:demo -Pmain=workbench.reactive.l05.{name}"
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
def from_file(name, ext, snippet):
    """The snippet must be in the demo file, so the lesson and the lab agree."""
    src = read(f"{lab}/demo/{P if ext == 'java' else K}/{name}.{ext}")
    assert snippet in src, f"not in {name}.{ext}: {snippet[:50]!r}"
    return snippet

# One helper that the kit (fig2.py) does not have: lanes on one time scale, with marks and spans.
def lanes(wide, span, ticks, rows, label):
    """rows: (name, [mark]). A mark is ("at", ms, text, hue, mode) or ("span", ms0, ms1, text, hue).
    mode: "c" puts the centre of the card at the time, "l" its left edge. A text can be a pair:
    (text of the wide drawing, text of the phone drawing)."""
    n = len(rows)
    pick = lambda t: (t[0] if wide else t[1]) if isinstance(t, tuple) else t
    if wide:
        x0, x1, row, top = 180, 680, 48, 54
        s = Svg(700, top + (n - 1) * row + 30, label)
        X = lambda ms: x0 + ms * (x1 - x0) / span
        for ms in ticks:
            s.line(X(ms), 24, X(ms), top + (n - 1) * row + 22, "axis")
            s.text(X(ms), 16, f"{ms} ms", "cap mute")
        for i, (name, marks) in enumerate(rows):
            yc = top + i * row
            s.text(10, yc + 4.5, name, "lbl", "start")
            s.line(x0, yc, 690, yc, "axis")
            for m in marks:
                if m[0] == "span":
                    s.card(X(m[1]) + 2, yc - 14, X(m[2]) - X(m[1]) - 4, 28, pick(m[3]), m[4])
                else:
                    text = pick(m[2])
                    w = max(26, tw(text) + 16)
                    s.card(X(m[1]) - (w / 2 if m[4] == "c" else 0), yc - 14, w, 28, text, m[3])
        return s.svg()
    x0, x1, row, top = 14, 326, 64, 30
    s = Svg(340, top + n * row, label)
    X = lambda ms: x0 + ms * (x1 - x0) / span
    for ms in ticks[::2]:
        s.text(max(X(ms), 24), 15, f"{ms} ms", "cap sm mute")
    for i, (name, marks) in enumerate(rows):
        y = top + i * row
        s.text(x0, y + 16, name, "lbl", "start")
        s.line(x0, y + 40, x1, y + 40, "axis")
        for m in marks:
            if m[0] == "span":
                s.card(X(m[1]) + 2, y + 27, X(m[2]) - X(m[1]) - 4, 26, pick(m[3]), m[4])
            else:
                text = pick(m[2])
                w = max(24, tw(text) + 14)
                s.card(min(max(4, X(m[1]) - (w / 2 if m[4] == "c" else 0)), 336 - w), y + 27, w, 26, text, m[3])
    return s.svg()

# ------------------------------------------------------------------ part 1
J_RAW = """Flux<Integer> perBox = Flux.just(1, 2, 0, 4).map(i -> 8 / i);       // 8 loaves in i boxes
perBox.subscribe(v -> System.out.println("raw: " + v),
        e -> System.out.println("raw: error " + e));"""
K_RAW = """val perBox: Flux<Int> = Flux.just(1, 2, 0, 4).map { i -> 8 / i }     // 8 loaves in i boxes
perBox.subscribe({ v -> println("raw: $v") },
    { e -> println("raw: error $e") })"""
J_OPS = """perBox.onErrorReturn(-1);                                      // one value, and then onComplete
perBox.onErrorResume(e -> Flux.just(100, 200));                // a backup stream
perBox.onErrorMap(ArithmeticException.class,
        e -> new IllegalStateException("bad box count", e));   // a clearer error: the stream still fails"""
K_OPS = """perBox.onErrorReturn(-1)                                       // one value, and then onComplete
perBox.onErrorResume { Flux.just(100, 200) }                   // a backup stream
perBox.onErrorMap(ArithmeticException::class.java) { e ->
    IllegalStateException("bad box count", e) }                // a clearer error: the stream still fails"""

S0 = """Expect no item after an error. An error ends the stream, and an error operator cannot continue it. The operator replaces the rest of the stream with a value, with a backup stream or with a different error.

The program of the bakery puts a tray of 8 loaves in some boxes. The box counts arrive as a stream: 1, 2, 0 and 4. Zero boxes is a mistake in the data, and `8 / 0` throws an exception.

""" + pair(J_RAW, K_RAW) + """

On the test Mac, `ErrorsDemo` printed:

```text
raw: 8
raw: 4
raw: error java.lang.ArithmeticException: / by zero
```

The program never divided by 4. `onError` is a terminal signal: the last signal of a stream. Three operators decide what the subscriber gets in place of the error:

""" + pair(J_OPS, K_OPS) + """

The demo printed:

```text
onErrorReturn: [8, 4, -1]
onErrorResume: [8, 4, 100, 200]
onErrorMap: java.lang.IllegalStateException: bad box count caused by java.lang.ArithmeticException: / by zero
```

No line has a result for the 4. Each operator caught the error on its way down and sent something different. The source above the operator was at its end.

Two things decide which errors an operator catches:

- The type. In a scratch run, `onErrorReturn(IllegalStateException.class, -1)` did not catch the `ArithmeticException`. Name the type of the failure that you planned for. An operator with no type also catches a `NullPointerException` from a bug in your code.
- The position. An operator sees only the errors of the operators above it. With `onErrorReturn(-1)` before the `map`, `block()` threw the `ArithmeticException`.

For a log line, use `doOnError`. It runs your code and passes the same error on.

Next action: run the box below, and write the four results before you read the output."""

def streams(wide):
    """The box counts as a stream, and below it what the subscriber got from each chain. The line of a stream stops at its last signal."""
    label = ("Five streams. The box counts are 1, 2 and 0, and the count 4 never comes. With no error operator, the subscriber got 8, 4 and the error. With "
             "onErrorReturn it got 8, 4 and then minus 1. With onErrorResume it got 8, 4 and then 100 and 200. With onErrorMap it got 8, 4 and a new error.")
    rows = [("the box counts", ("1", "2", "0", "4"), "sky"), ("no operator", ("8", "4", "error"), "acc"), ("onErrorReturn", ("8", "4", "-1"), "lilac"),
            ("onErrorResume", ("8", "4", "100", "200"), "lilac"), ("onErrorMap", ("8", "4", "new error"), "peach")]
    if wide:
        s, cx, ws, a, rh = Svg(700, 244, label), (264, 354, 484, 624), (56, 56, 104, 104), 184, 44
    else:
        s, cx, ws, a, rh = Svg(340, 302, label), (46, 110, 196, 286), (44, 44, 92, 70), 10, 56
    for i, (name, items, hue) in enumerate(rows):
        y = (22 if wide else 36) + i * rh + (12 if i and wide else 0)
        if wide:
            s.text(24, y + 4.5, name, "lbl", "start")
        else:
            s.text(a, y - 20, name, "lbl", "start")
        s.line(a, y, cx[len(items) - 1 - (i == 0)], y, "ln")
        for j, t in enumerate(items):
            w = ws[j]
            h = "ghost" if i == 0 and j == 3 else "sky" if i == 0 else "mint" if j < 2 else hue
            s.rect(cx[j] - w / 2, y - 14, w, 28, "card " + h, rx=14)
            s.text(cx[j], y + 4.5, t, "lbl" + (" on-acc" if h == "acc" else ""))
    if wide:
        s.line(419, 8, 419, 236, "ln-b")
    return s.svg()

FIG0 = figure("No error operator gave a result for the box count 4",
              "The stream of box counts ends at the 0. Below it: what the subscriber got from each chain of `ErrorsDemo`, from left to right.",
              streams(True), streams(False),
              "`ErrorsDemo` on the test Mac, with Reactor 3.8.8. Three runs in Java and one run in Kotlin printed the same lines.")

# ------------------------------------------------------------------ part 2
J_STREAM = """lines.map(line -> loavesInBox(line))
        .onErrorResume(e -> Mono.empty());                 // no error, and no line after the bad line"""
K_STREAM = """lines.map { line -> loavesInBox(line) }
    .onErrorResume { Mono.empty() }                        // no error, and no line after the bad line"""
J_ITEM = """lines.concatMap(line -> Mono.fromCallable(() -> loavesInBox(line))
        .onErrorResume(e -> Mono.empty()));                // only the Mono of this line ends"""
K_ITEM = """lines.concatMap { line ->
    Mono.fromCallable { loavesInBox(line) }.onErrorResume { Mono.empty() }   // only the Mono of this line ends
}"""

S1 = """Give each item its own `Mono`, and handle the error there. Then an error ends only the `Mono` of that item, and the outer stream continues.

A night job reads 10,000 order lines, and line 4,312 asks for zero boxes. The first idea is one `onErrorResume` on the full stream. `Mono.empty()` is a publisher that completes with no item, so the error does not arrive at the subscriber:

""" + pair(J_STREAM, K_STREAM) + """

The lines after the bad line also do not arrive. `SkipBadItemsDemo` runs this idea on the four box counts and on the 10,000 lines. On the test Mac, it printed:

```text
onErrorResume on the stream:   [8, 4]
10,000 lines, on the stream:   4311 results
```

The error ended the source at line 4,312, so 5,688 good lines never ran. The fix is a small publisher for each line:

""" + pair(J_ITEM, K_ITEM) + """

`concatMap` subscribes to one inner publisher at a time, in the order of the input. `fromCallable` changes an exception into the error signal of that `Mono`. The `Mono` of the bad line fails, and `onErrorResume` replaces it with an empty `Mono`. The outer stream sees no error:

```text
  skipping 0: / by zero
onErrorResume for each item:   [8, 4, 2]
10,000 lines, for each line:   9999 results
```

The line `skipping 0` comes from a `doOnError` on the inner `Mono`. In a real job, write the bad line to a list for a person there.

Reactor also has `onErrorContinue`, and the demo printed `[8, 4, 2]` for it. Do not use it for this job. Its Javadoc says that it works on the operators above it, and only on operators that support it. In a scratch run with `onErrorContinue` above the `map`, `block()` threw the `ArithmeticException`.

Next action: run the box below, and write the two numbers of results before you read the output."""

ROWS1 = [("onErrorResume on the stream", 4311, "4,311", "stone"), ("onErrorResume for each line", 9999, "9,999", "mint")]
L1 = ("Results of a job of 10,000 order lines with one bad line, line 4,312. With onErrorResume on the stream, the job gave 4,311 "
      "results. With onErrorResume in the Mono of each line, the job gave 9,999 results.")
FIG1 = figure("One bad line of 10,000 ended the job after 4,311 results",
              "The number of results of the night job, for each place of `onErrorResume`. The dashed mark is the number of lines.",
              bars(ROWS1, 10_000, L1, 0, ref=(10_000, "10,000 lines")), bars(ROWS1, 10_000, L1, 0, wide=False, ref=(10_000, "10,000 lines")),
              "`SkipBadItemsDemo` on the test Mac. Line 4,312 is the bad line. Three runs in Java and one run in Kotlin printed the same numbers.")

# ------------------------------------------------------------------ part 3 (the video is on this part)
J_EAGER = textwrap.dedent(from_file("RetryDemo", "java", """    static Mono<String> eagerClient() {
        try {
            return Mono.just(callMill());
        } catch (RuntimeException e) {
            return Mono.error(e);
        }
    }"""))
K_EAGER = from_file("RetryDemo", "kt", """private fun eagerClient(): Mono<String> =
    try {
        Mono.just(callMill())
    } catch (e: RuntimeException) {
        Mono.error(e)
    }""")
J_DEFER = """eagerClient().retry(3);                          // 4 subscriptions to one stored answer
Mono.defer(() -> eagerClient()).retry(3);        // each subscription runs the method again"""
K_DEFER = """eagerClient().retry(3)                           // 4 subscriptions to one stored answer
Mono.defer { eagerClient() }.retry(3)            // each subscription runs the method again"""

S2 = """Make the call lazy before you retry it. `retry` subscribes to its source again. It does not continue the failed run, and a `Mono` that holds a stored answer gives the same answer to each subscription.

Each morning, the program of the bakery orders flour from the mill. The ordering service of the mill is a program on a different computer. Sometimes the service is busy, and the same order works one minute later.

`RetryDemo` has four runs. The first run is `retry(2)` on a mill that is down. On the test Mac, it printed:

```text
1. retry(2) on a mill that is down
  [  0 ms] call 1 to the mill
  [  0 ms] call 2 to the mill
  [  0 ms] call 3 to the mill
  -> java.lang.IllegalStateException: mill down
```

`retry(2)` means two retries, so three calls. All three calls came in the first millisecond, and then the original exception went to the caller.

Many clients do the work when you call the method. Such a client returns a `Mono` that holds the answer:

""" + pair(J_EAGER, K_EAGER) + """

The mill of the demo is busy for the first two calls, and it confirms the third call. Runs 2 and 3 retry this client in two ways:

""" + pair(J_DEFER, K_DEFER) + """

On the test Mac, the demo printed:

```text
2. retry(3) on an eager client
  [  0 ms] call 1 to the mill
  -> java.lang.IllegalStateException: mill busy, after 4 subscriptions
3. retry(3) on the same client in Mono.defer
  [  0 ms] call 1 to the mill
  [  0 ms] call 2 to the mill
  [  0 ms] call 3 to the mill
  -> CONFIRMED, after 3 subscriptions
```

Four subscriptions made one call to the mill. Each retry got the same stored error. `Mono.defer` runs the method for each subscription, so the third call got `CONFIRMED`.

A retried `Flux` starts again from its first item. In run 4, an oven failed after two loaves, and `retry(1)` gave `[rye-1, rye-2, rye-1, rye-2, rye-3]`. The subscriber got the first two loaves two times.

Next action: run the box below, and write the number of calls for each of the four runs before you read the output."""

L2 = ("Two panels with the same three cards: retry(3), the Mono and the mill. With the eager client, 4 subscriptions go from retry(3) to a "
      "Mono that holds the stored error mill busy, and 1 call goes to the mill. With Mono.defer, 3 subscriptions go to the Mono, and each one "
      "makes a call to the mill. The third call gives CONFIRMED.")
def retries(subs, calls, result, mono, sub, hue, mill):
    """retry(3), the Mono and the mill, with one arrow for each subscription and for each call."""
    def draw(s, x, y):
        s.card(x, y, 320, 48, "retry(3)", "sky", sub=result)
        s.card(x, y + 92, 320, 48, mono, hue, sub=sub)
        s.card(x, y + 184, 320, 48, "The mill", "peach", sub=mill)
        for n, word, y0 in ((subs, "subscription", y + 52), (calls, "call", y + 144)):
            for i in range(n):
                cx = x + 80 + (i - (n - 1) / 2) * 24
                s.line(cx, y0, cx, y0 + 35, "ln", True)
            s.text(x + 160, y0 + 22, f"{n} {word}" + ("s" if n > 1 else ""), "lbl", "start")
    return draw
EAGER2 = ("Eager client", retries(4, 1, "gets the error 4 times", "Mono that holds \u201cmill busy\u201d", "a stored error", "acc", "call 1: busy"))
DEFER2 = ("The same client in Mono.defer", retries(3, 3, "gets CONFIRMED", "Mono.defer", "runs the client each time", "mint", "calls 1 and 2: busy, call 3: OK"))
FIG2 = figure("Four subscriptions to an eager client reached a stored error, and only one call reached the mill",
              "One arrow is one subscription or one call to the mill. The two versions use `retry(3)`.",
              compare(L2, 236, EAGER2, DEFER2), compare(L2, 236, EAGER2, DEFER2, wide=False),
              "`RetryDemo` on the test Mac. The mill is busy for the first two calls. Three runs in Java and one run in Kotlin printed the same numbers.")

# ------------------------------------------------------------------ part 4
J_BACKOFF = """Mono.defer(() -> mill.order(orderId))
        .retryWhen(Retry.backoff(3, Duration.ofMillis(100))      // 3 retries, and the first wait is 100 ms
                .filter(e -> e instanceof MillBusyException));   // only an error that a new call can fix"""
K_BACKOFF = """Mono.defer { mill.order(orderId) }
    .retryWhen(Retry.backoff(3, Duration.ofMillis(100))          // 3 retries, and the first wait is 100 ms
        .filter { e -> e is MillBusyException })                 // only an error that a new call can fix"""

S3 = """Use `retryWhen` with `Retry.backoff` for a call to a different computer. It waits before each retry, and each wait is two times as long as the wait before it. This pattern is exponential backoff.

""" + pair(J_BACKOFF, K_BACKOFF) + """

`BackoffDemo` uses a first wait of 50 ms and no random part. On the test Mac, one run printed these lines for a mill that is busy each time:

```text
2. the mill is busy each time
  [  0 ms] call 1 to the mill
  [ 55 ms] call 2 to the mill
  [164 ms] call 3 to the mill
  [375 ms] call 4 to the mill
  -> reactor.core.Exceptions$RetryExhaustedException: Retries exhausted: 3/3
     cause: workbench.reactive.l05.BackoffDemo$MillBusy: mill busy
```

Read three facts from these lines:

- `Retry.backoff(3, ...)` means 3 retries, so 4 calls.
- The waits were 55, 109 and 211 ms. The plan was 50, 100 and 200 ms, and the timers were late on a computer with load.
- At the end, the subscriber gets a `RetryExhaustedException`. Its cause is the last error of the mill, and `Exceptions.isRetryExhausted(e)` is the test for it.

Which errors get a retry? The filter decides. In run 3, the mill refused the order, and the filter passed only `MillBusy`. The demo made one call, and the caller got `OrderRefused: no rye flour` with no change. A new call cannot fix a refusal.

What is jitter? Jitter is a random change of each wait. The Javadoc of `RetryBackoffSpec` gives the default: "a jitter of at most 50% of the computed delay". In 15 scratch runs with this default, the three waits were 57 to 79 ms, 62 to 145 ms and 112 to 308 ms.

Keep the jitter in production. Then many clients that failed together do not call again in the same millisecond. Use `.jitter(0)` only in a test that checks times.

Next action: run the box below, and write the time of each call before you read the output."""

def waits(wide):
    label = ("A time line. The four calls to the mill came after 0, 55, 164 and 375 ms. The waits between the calls were "
             "set to 50, 100 and 200 ms.")
    rows = [("Calls to the mill", [("at", 0, "1", "sky", "c"), ("at", 55, "2", "sky", "c"), ("at", 164, "3", "sky", "c"), ("at", 375, "4", "acc", "c")]),
            ("Waits", [("span", 0, 55, ("50 ms", "50"), "stone"), ("span", 55, 164, "100 ms", "stone"), ("span", 164, 375, "200 ms", "stone")])]
    return lanes(wide, 420, [0, 100, 200, 300, 400], rows, label)

FIG3 = figure("Three retries made four calls, and each wait was two times as long as the wait before it",
              "The calls of `Retry.backoff(3, 50 ms)` with no jitter, at the measured times. A bar in the lower lane is the wait that the code asks for.",
              waits(True), waits(False),
              "One run of `BackoffDemo` on the test Mac. In three runs, the calls 2, 3 and 4 came after 55 to 60 ms, 161 to 164 ms and 366 to 375 ms. The times change with the load.")

# ------------------------------------------------------------------ part 5
J_TIMEOUT = """Mono<String> price = slowPrice.timeout(Duration.ofMillis(100))
        .onErrorResume(TimeoutException.class, e -> Mono.just("price of the day before: 0.90"));"""
K_TIMEOUT = """val price: Mono<String> = slowPrice.timeout(Duration.ofMillis(100))
    .onErrorResume(TimeoutException::class.java) { Mono.just("price of the day before: 0.90") }"""

S4 = """Put `timeout` on each call that can stay silent. If no item arrives in the given time, `timeout` cancels the call and sends a `TimeoutException`.

Why is silence the worst failure? A retry needs an error, and a silent call sends no signal. In a scratch run, a call that never answers had a `retryWhen` and no timeout. After 3 seconds, the program still waited for call 1.

`TimeoutDemo` asks a price service that answers after 300 ms:

""" + pair(J_TIMEOUT, K_TIMEOUT) + """

On the test Mac, one run printed:

```text
1. no timeout
  [305 ms] price of flour: 0.92
2. timeout(100 ms)
  [107 ms] slow call cancelled
  [113 ms] java.util.concurrent.TimeoutException: Did not observe any item or terminal signal within 100ms in 'peek' (and no fallback has been configured)
3. timeout(100 ms) with a fallback
  [106 ms] slow call cancelled
  [110 ms] price of the day before: 0.90
```

The timer stopped the wait after about 100 ms and cancelled the call. The answer of the price service never arrived. In run 3, `onErrorResume` caught only the `TimeoutException` and gave the old price.

When does the time start? For a `Mono`, it starts at the subscription. For a `Flux`, it starts again after each item. In a scratch run, three items came after 67, 132 and 195 ms. Then the source was silent, and `timeout(Duration.ofMillis(100))` sent its error after 306 ms.

The limit: a timeout says that you stopped the wait. It does not say that the mill said no. The order can arrive at the mill in the millisecond when your timer ends. So send the same order number in each attempt. Then the mill can find a repeat and deliver the flour one time.

Next action: run the box below, and write the time of each line before you read the output."""

def timer(wide):
    label = ("A time line with two lanes. The call to the price service started at 0 ms and was cancelled after 107 ms. Its answer "
             "was due after 300 ms. The timeout waited 100 ms and sent a TimeoutException after 113 ms.")
    rows = [("Price service", [("span", 0, 107, "cancelled", "stone"), ("at", 300, ("answer due", "due"), "stone", "c")]),
            ("timeout(100 ms)", [("span", 0, 100, ("waits 100 ms", "100 ms"), "sky"), ("at", 113, "TimeoutException", "acc", "l")])]
    return lanes(wide, 340, [0, 100, 200, 300], rows, label)

FIG4 = figure("The timeout sent an error after 113 ms and cancelled a call that needed 300 ms",
              "The upper lane is the call to the price service. The lower lane is the `timeout` operator of the chain.",
              timer(True), timer(False),
              "Run 2 of `TimeoutDemo` on the test Mac. In three runs, the cancel came after 100 to 110 ms and the error after 103 to 116 ms. The times change with the load.")

# ------------------------------------------------------------------ part 6
J_PLACE = textwrap.dedent(from_file("PolicyDemo", "java", """        return Mono.defer(() -> mill.order(orderId))                   // a new call for each attempt
                .timeout(Duration.ofMillis(500))                        // 500 ms for each attempt
                .retryWhen(Retry.backoff(3, Duration.ofMillis(100))     // 3 retries, so 4 attempts
                        .filter(e -> e instanceof MillBusyException || e instanceof TimeoutException))
                .onErrorResume(Exceptions::isRetryExhausted,            // no retry is left: the result is not known
                        e -> Mono.just("PENDING:" + orderId));"""))
K_PLACE = textwrap.dedent(from_file("PolicyDemo", "kt", """    Mono.defer { mill.order(orderId) }                              // a new call for each attempt
        .timeout(Duration.ofMillis(500))                            // 500 ms for each attempt
        .retryWhen(Retry.backoff(3, Duration.ofMillis(100))         // 3 retries, so 4 attempts
            .filter { e -> e is MillBusyException || e is TimeoutException })
        .onErrorResume(Exceptions::isRetryExhausted) {              // no retry is left: the result is not known
            Mono.just("PENDING:$orderId")
        }"""))
J_TWO = """Mono.defer(() -> mill.order(orderId))
        .timeout(Duration.ofMillis(100))                             // above retryWhen: each attempt
        .retryWhen(Retry.backoff(5, Duration.ofMillis(50)))
        .timeout(Duration.ofMillis(500));                            // below retryWhen: the full call"""
K_TWO = """Mono.defer { mill.order(orderId) }
    .timeout(Duration.ofMillis(100))                                 // above retryWhen: each attempt
    .retryWhen(Retry.backoff(5, Duration.ofMillis(50)))
    .timeout(Duration.ofMillis(500))                                 // below retryWhen: the full call"""

S5 = """Put a `timeout` above `retryWhen` to limit each attempt. Put a second `timeout` below `retryWhen` to limit the full call, with its waits.

""" + pair(J_TWO, K_TWO) + """

`BudgetDemo` shows what each place does. In runs 1 and 2, the mill is silent on the first call and answers the second call. On the test Mac, one run printed:

```text
1. one timeout below retryWhen: 500 ms for the full call
  [  0 ms] call 1 to the mill
  [511 ms] -> TimeoutException (calls to the mill: 1)
2. one timeout above retryWhen: 100 ms for each attempt
  [  0 ms] call 1 to the mill
  [168 ms] call 2 to the mill
  [171 ms] -> CONFIRMED (calls to the mill: 2)
```

With only the timeout below, the silent call used all 500 ms, and no retry ran. With the timeout above, the `TimeoutException` of attempt 1 went to `retryWhen` as one more error. The second call got the answer.

Run 3 has the two timeouts and a mill that never answers:

```text
3. the two timeouts, and a mill that never answers
  [  0 ms] call 1 to the mill
  [160 ms] call 2 to the mill
  [373 ms] call 3 to the mill
  [507 ms] -> TimeoutException (calls to the mill: 3)
```

Three attempts of 100 ms and two waits fit in 500 ms. The full call ended in the wait before attempt 4.

What does the caller get when no retry is left? For an order, the honest result is "not known": the mill possibly got one of the attempts. The full policy for a flour order gives `PENDING` for that case:

""" + pair(J_PLACE, K_PLACE) + """

The fallback catches only the `RetryExhaustedException`. A refusal goes to the caller with no change. On the test Mac, `PolicyDemo` printed `PENDING:flour-2` after 4 calls to a mill that was busy each time.

Next action: run the box below, and write the number of calls for each of the three runs before you read the output."""

def budget(wide):
    label = ("A time line with two lanes. Three attempts of 100 ms started after 0, 160 and 373 ms. The timeout of the full call "
             "was set to 500 ms, and it sent a TimeoutException after 507 ms.")
    rows = [("Each attempt", [("span", 0, 100, "1", "sky"), ("span", 160, 260, "2", "sky"), ("span", 373, 473, "3", "sky")]),
            ("The full call", [("span", 0, 507, ("TimeoutException after 507 ms", "error after 507 ms"), "acc")])]
    return lanes(wide, 540, [0, 100, 200, 300, 400, 500], rows, label)

FIG5 = figure("Three attempts of 100 ms fit in the 500 ms of the full call",
              "The upper lane has one bar for each attempt, from its start to its timeout. The lower lane is the timeout of the full call.",
              budget(True), budget(False),
              "Run 3 of `BudgetDemo` on the test Mac. In five runs, call 3 came after 373 to 388 ms and the error after 500 to 510 ms. The times change with the load.")

# ------------------------------------------------------------------ compare, worked, drill
def cut(name, ext, first, last):
    """The lines of a demo file from the line that starts with `first` to the line `last`, with no indent."""
    src = read(f"{lab}/demo/{P if ext == 'java' else K}/{name}.{ext}")
    a = src.index(first)
    a = src.rfind("\n", 0, a) + 1
    b = src.index(last, a) + len(last)
    return textwrap.dedent(src[a:b])
HEAD = "// A new call for each attempt, a timer for each attempt, a backoff with a filter, and a fallback\n"
CJ = HEAD + cut("PolicyDemo", "java", "static Mono<String> place(", "\n    }")
CK = HEAD + cut("PolicyDemo", "kt", "private fun place(", "\n        }")

W0J = """Mono<Void> book(Delivery delivery) {
    return courier.book(delivery, UUID.randomUUID().toString()).retry();
}"""
W0K = """fun book(delivery: Delivery): Mono<Void> =
    courier.book(delivery, UUID.randomUUID().toString()).retry()"""
W2J = """Mono<Void> book(Delivery delivery) {
    String number = delivery.bookingNumber();                         // 1. the number of the delivery, never a new one
    return Mono.defer(() -> courier.book(delivery, number))           // 2. a new call for each attempt
            .timeout(Duration.ofSeconds(1))                            // 3. no attempt waits with no end
            .retryWhen(Retry.backoff(3, Duration.ofMillis(200))        // 4. 3 retries, with jitter
                    .filter(CourierErrors::isTemporary))               //    a refusal is final
            .onErrorResume(Exceptions::isRetryExhausted,               // 5. no retry is left: a person checks it
                    e -> toCheck.add(delivery, e.getCause()));
}"""
W2K = """fun book(delivery: Delivery): Mono<Void> {
    val number = delivery.bookingNumber                               // 1. the number of the delivery, never a new one
    return Mono.defer { courier.book(delivery, number) }              // 2. a new call for each attempt
        .timeout(Duration.ofSeconds(1))                                // 3. no attempt waits with no end
        .retryWhen(Retry.backoff(3, Duration.ofMillis(200))            // 4. 3 retries, with jitter
            .filter(CourierErrors::isTemporary))                       //    a refusal is final
        .onErrorResume(Exceptions::isRetryExhausted) { e ->            // 5. no retry is left: a person checks it
            toCheck.add(delivery, e.cause!!)
        }
}"""
W3J = """StepVerifier.withVirtualTime(() -> vans.book(delivery))       // build the chain in the supplier
        .expectSubscription()
        .thenAwait(Duration.ofSeconds(10))                     // more than the sum of all waits
        .verifyComplete();                                     // no error: the delivery is in the list

// after the test: the courier saw 4 calls, each with the number cake-2041"""
W3K = """StepVerifier.withVirtualTime { vans.book(delivery) }          // build the chain in the supplier
    .expectSubscription()
    .thenAwait(Duration.ofSeconds(10))                         // more than the sum of all waits
    .verifyComplete()                                          // no error: the delivery is in the list

// after the test: the courier saw 4 calls, each with the number cake-2041"""
DJ = """Mono<String> price(String flour) {
    return Mono.defer(() -> prices.fetch(flour))                   // a new call for each attempt
            .timeout(Duration.ofSeconds(1))                         // each attempt
            .retryWhen(Retry.backoff(5, Duration.ofMillis(50))
                    .filter(e -> e instanceof IOException || e instanceof TimeoutException))
            .onErrorResume(Exceptions::isRetryExhausted, e -> Mono.just("UNKNOWN"));
}"""
DK = """fun price(flour: String): Mono<String> =
    Mono.defer { prices.fetch(flour) }                             // a new call for each attempt
        .timeout(Duration.ofSeconds(1))                             // each attempt
        .retryWhen(Retry.backoff(5, Duration.ofMillis(50))
            .filter { e -> e is IOException || e is TimeoutException })
        .onErrorResume(Exceptions::isRetryExhausted) { Mono.just("UNKNOWN") }"""

REF = "https://github.com/reactor/reactor-core/blob/3.8.x/"
MONO = REF + "reactor-core/src/main/java/reactor/core/publisher/Mono.java"
FLUX = REF + "reactor-core/src/main/java/reactor/core/publisher/Flux.java"
BACKOFF = REF + "reactor-core/src/main/java/reactor/util/retry/RetryBackoffSpec.java"
ERRORS = REF + "docs/modules/ROOT/pages/coreFeatures/error-handling.adoc"

L = {
 "id": "rx-05",
 "format": 2,
 "title": "Errors, retries and timeouts",
 "minutes": 70,
 "goal": "By the end, you can replace the rest of a failed stream and skip one bad item. You can put a timeout, a backoff with a filter and a fallback on a call to a different computer.",
 "before": [
  {"id": "rx-02", "idea": "A cold publisher does its work again for each subscription, and `Mono.defer` runs its code at each subscription."},
  {"id": "rx-03", "idea": "`concatMap` subscribes to one inner publisher at a time, in the order of the input."},
  {"id": "rx-01", "idea": "`onError` and `onComplete` are the last signals of a stream: no item arrives after one of them."}
 ],
 "warmup": {
  "q": "A client calls the mill in its method. If the call fails, the method returns `Mono.error(e)`. Your code adds `.retry(3)` to that `Mono`. The mill is busy for the first two calls, and it confirms the third call. How many calls go to the mill?",
  "options": ["4 calls: the first call and three retries",
              "3 calls: the third call gives `CONFIRMED`, and the retries stop",
              "1 call: each retry gets the same stored error",
              "2 calls: `retry` stops at the second error of the same type"],
  "answer": 2,
  "why": "On the test Mac, `RetryDemo` printed one call and `mill busy, after 4 subscriptions`. `retry` subscribes again, and a `Mono` that holds an error gives that error to each subscription. With the client in `Mono.defer`, the demo made 3 calls and printed `CONFIRMED`."
 },
 "sections": [
  {"h": "An error ends the stream, and an error operator replaces the rest", "body": S0, "figure": FIG0,
   "refs": [{"title": "Reactor reference: handling errors (source, 3.8.x)", "url": ERRORS, "kind": "docs"}],
   "try": {"title": "Handle zero boxes in four ways", "minutes": 4,
    "steps": ["Read `ErrorsDemo`, and write the line that you expect from each of its four chains.",
              "Run the command of the box from the `labs` folder.",
              "Add a chain with the operator before the `map`: `Flux.just(1, 2, 0, 4).onErrorReturn(-1).map(i -> 8 / i)`. Print its `collectList().block()`, and run the demo again."],
    "code": jv("ErrorsDemo"),
    "expect": "The first chain prints 8, 4 and the `ArithmeticException`. `onErrorReturn` gives `[8, 4, -1]`, `onErrorResume` gives `[8, 4, 100, 200]`, and `onErrorMap` gives an `IllegalStateException: bad box count`. No line has a result for the 4. In a scratch run on the test Mac, the new chain threw `java.lang.ArithmeticException: / by zero` from `block()`. The operator is above the `map`, so it does not see the error."}},
  {"h": "Skip a bad item in the Mono of that item", "body": S1, "figure": FIG1,
   "refs": [{"title": "Flux Javadoc source, reactor-core 3.8.x (onErrorContinue, onErrorResume)", "url": FLUX, "kind": "docs"}],
   "try": {"title": "Skip the bad line in three ways", "minutes": 4,
    "steps": ["Read `SkipBadItemsDemo`, and write the three lists and the two numbers that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Move the `onErrorContinue` call above the `map`: `boxCounts.onErrorContinue(...).map(i -> 8 / i)`. Run the demo again."],
    "code": jv("SkipBadItemsDemo"),
    "expect": "The demo prints `[8, 4]` for the stream and `[8, 4, 2]` for each item and for `onErrorContinue`. The job of 10,000 lines gives 4311 results on the stream and 9999 results for each line. With `onErrorContinue` above the `map`, a scratch run on the test Mac threw `java.lang.ArithmeticException: / by zero`. The operator works only on the operators above it."}},
  {"h": "A retry subscribes again, so the call must be lazy", "body": S2, "figure": FIG2,
   "refs": [{"title": "Mono Javadoc source, reactor-core 3.8.x (retry, defer)", "url": MONO, "kind": "docs"}],
   "try": {"title": "Count the calls to the mill", "minutes": 4,
    "steps": ["Read `RetryDemo`, and write the number of calls that you expect in each of its four runs.",
              "Run the command of the box from the `labs` folder.",
              "In run 1, change `retry(2)` to `retry(5)`, and run the demo again."],
    "code": jv("RetryDemo"),
    "expect": "Run 1 makes 3 calls and prints `mill down`. Run 2 makes 1 call and prints `mill busy, after 4 subscriptions`. Run 3 makes 3 calls and prints `CONFIRMED, after 3 subscriptions`. Run 4 prints `[rye-1, rye-2, rye-1, rye-2, rye-3]`. With `retry(5)`, a copy of the demo on the test Mac made 6 calls in the first millisecond."}},
  {"h": "Backoff: a longer wait before each retry", "body": S3, "figure": FIG3,
   "refs": [{"title": "RetryBackoffSpec source, reactor-core 3.8.x (the waits, the jitter, the last exception)", "url": BACKOFF, "kind": "docs"}],
   "try": {"title": "Measure the waits of a backoff", "minutes": 5,
    "steps": ["Read `BackoffDemo`. For each of its three runs, write the number of calls and the time of each call.",
              "Run the command of the box from the `labs` folder.",
              "In run 2, delete `.jitter(0)`. Run the demo two times, and compare the times of calls 2 to 4."],
    "code": jv("BackoffDemo"),
    "expect": "Run 1 makes 3 calls and prints `CONFIRMED`. Run 2 makes 4 calls and prints `Retries exhausted: 3/3` with the cause `mill busy`. Run 3 makes 1 call and prints `OrderRefused: no rye flour`. On the test Mac, the calls of run 2 came after 0, 55 to 60, 161 to 164 and 366 to 375 ms. With the default jitter, 15 scratch runs gave waits of 57 to 79 ms, 62 to 145 ms and 112 to 308 ms. Your times will be different."}},
  {"h": "A timeout changes a wait with no answer into an error", "body": S4, "figure": FIG4,
   "refs": [{"title": "Flux Javadoc source, reactor-core 3.8.x (timeout)", "url": FLUX, "kind": "docs"}],
   "try": {"title": "Stop a slow call", "minutes": 4,
    "steps": ["Read `TimeoutDemo`, and write the time that you expect for each line.",
              "Run the command of the box from the `labs` folder.",
              "In run 2, change the timeout from 100 to 400 ms. Add a line after the `block()` call that prints the time, and run the demo again."],
    "code": jv("TimeoutDemo"),
    "expect": "Run 1 prints the price after about 305 ms. Run 2 prints `slow call cancelled` and then the `TimeoutException`, the two after about 100 to 116 ms. Run 3 prints the price of the day before after about 105 to 114 ms. With a timeout of 400 ms, a copy of the demo on the test Mac printed no error and no cancel line. The `block()` call returned after 304 to 312 ms."}},
  {"h": "The place of the timeout: each attempt, or the full call", "body": S5, "figure": FIG5,
   "try": {"title": "Move the timeout", "minutes": 4,
    "steps": ["Read `BudgetDemo`, and write the number of calls that you expect in each of its three runs.",
              "Run the command of the box from the `labs` folder.",
              "In run 3, change the timeout of the full call from 500 to 1000 ms, and run the demo again."],
    "code": jv("BudgetDemo"),
    "expect": "Run 1 makes 1 call and prints `TimeoutException` after about 500 to 512 ms. Run 2 makes 2 calls and prints `CONFIRMED` after about 155 to 171 ms. Run 3 makes 3 calls and prints `TimeoutException` after about 500 to 510 ms. With 1000 ms for the full call, a copy of the demo on the test Mac made 4 calls. The calls came after about 0, 160, 370 and 676 ms, and the `TimeoutException` came after 1010 ms."}}
 ],
 "analogy": "The oven of a bakery stops when half of a tray of rye loaves is done. The packer cannot make the oven complete the tray. She can put one loaf of the day before in the box, or she can take loaves from the backup oven. She can also ask for the full tray again, and that is a retry. The picture breaks at the retry: a repaired oven continues where it stopped, and a retried stream starts from its first loaf. The picture breaks also at the timer: a baker can open the oven and look, and `timeout` cannot see the other computer.",
 "in_your_world": "You meet this policy at each call to a different computer: a web service, a database, a message queue. Search your code for `retry(` with no filter, and for `Mono.just(` above a retry. Look also for a second layer that retries, such as a job scheduler with a retry setting. If that layer runs a job 5 times and the chain makes 4 attempts, one bad minute gives 20 calls for one order. Let one layer do the retries.",
 "mistake": "The usual mistake is `.retry(3)` on a call to a different computer. It makes 4 calls with no wait: on the test Mac, three calls came in the first millisecond. It retries each error, also a refusal and a bug in your code. If the client is eager, it makes only one call. Use `Mono.defer`, a `timeout` for each attempt, and `retryWhen(Retry.backoff(...).filter(...))`.",
 "compare": {
  "title": "The full policy for one order, in Java and Kotlin",
  "java": {"title": "PolicyDemo.java", "src": CJ},
  "kotlin": {"title": "PolicyDemo.kt", "src": CK},
  "note": "The Reactor calls are the same in the two languages. In Kotlin, the last lambda of `onErrorResume` goes after the parenthesis, and `Exceptions::isRetryExhausted` is the test. On the test Mac, `PolicyDemo` printed `CONFIRMED` after 3 calls for a mill that was busy two times. For a mill that was busy each time, it printed `PENDING:flour-2` after 4 calls. A refusal gave `error: no rye flour` after 1 call, and a silent first call gave `CONFIRMED` after 2 calls. The jitter is on, so the times change: 244 to 398 ms and 686 to 940 ms in three runs."
 },
 "worked": {
  "title": "Make the booking of a courier safe to retry",
  "steps": [
   {"say": "Each evening, a job books a courier van for each cake delivery. The second argument is a booking number, and the courier uses it to find a repeat. A teammate added `retry()` after some timeouts. Find the faults before you read the next step.",
    "code": W0J, "lang": "java", "alt_code": W0K, "alt_lang": "kotlin"},
   {"say": "The method has four faults. `retry()` with no number has no end and no wait. In a scratch run on the test Mac, it made about 1,200,000 calls in one second to a call that always fails. It also retries a refusal, such as an address that the courier does not serve. No timer limits a silent attempt. And each run of `book` makes a new booking number, so the courier cannot find a repeat after a restart of the job.", "code": "", "lang": ""},
   {"say": "Build the method again in the order of this lesson. Start with the number of the delivery and a lazy call. Then add a timeout for each attempt, a backoff with a filter, and a fallback. `CourierErrors.isTemporary` is true for a timeout and for a busy answer. `toCheck` is a list that a person reads in the morning.",
    "code": W2J, "lang": "java", "alt_code": W2K, "alt_lang": "kotlin"},
   {"say": "Test the slow path with virtual time: `StepVerifier.withVirtualTime` gives the chain a clock that the test moves. The jitter is on, so move the clock more than the sum of all waits, and then check the counts. A scratch run on the test Mac ran this test against a courier that is always busy. The courier saw 4 calls with the number `cake-2041`, and the delivery was in the list. The test took about 70 ms, and the same chain took 1,498 to 1,668 ms with a real clock.",
    "code": W3J, "lang": "java", "alt_code": W3K, "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "A flour order with a timeout, a backoff and a fallback",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/FlourOrders.java", f"{lab}/main/{P}/Mill.java"],
  "run": "./gradlew :reactive:test --tests 'workbench.reactive.l05.*'",
  "steps": [
   "Read the Javadoc of `FlourOrders`, and run the tests. On the test Mac, all five tests failed with `UnsupportedOperationException` before the fix.",
   "Read `ScriptedMill` in `FlourOrdersTest`. It chooses its answer when your code calls `order()`, so write the call in `Mono.defer`.",
   "Write `place`: give each attempt 500 ms, and retry with `Retry.backoff(3, Duration.ofMillis(100)).jitter(0)`.",
   "Add a filter that passes only `MillBusyException` and `TimeoutException`. Add a fallback to `\"PENDING:\" + orderId` for `Exceptions::isRetryExhausted` only.",
   "Run the tests until all five pass."
  ],
  "hints": [
   "`[mill calls] Expecting AtomicInteger(1) to have value: 4` means that `place` calls `mill.order` only one time. Put the call in `Mono.defer`.",
   "`Did not observe any item or terminal signal within 500ms in 'retryWhen'` means that the timeout is below `retryWhen`. Move it above.",
   "`expected: onError(); actual: onNext(PENDING:flour-3)` means that the fallback catches each error. `VerifySubscriber timed out` means that the chain waits in a retry: check the filter and `.jitter(0)`."
  ],
  "done_when": "All five tests in `FlourOrdersTest` pass."
 },
 "drill": {
  "title": "Write the retry policy from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `Mono<String> price(String flour)` for the call `prices.fetch(flour)`, which can do its work when your code calls it. Each attempt gets 1 second. Retry a `TimeoutException` and an `IOException` up to 5 times, with a first wait of 50 ms. When no retry is left, give `\"UNKNOWN\"`. Then compare your code with the answer.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "An error ends a stream. `onErrorReturn`, `onErrorResume` and `onErrorMap` replace the rest of the stream, and they do not continue it.",
  "To skip a bad item, give each item its own `Mono` in `concatMap`, and put `onErrorResume` on that `Mono`.",
  "`retry` subscribes again. Put the call in `Mono.defer`, or the retry gets a stored answer and makes no new call.",
  "`Retry.backoff(3, ...)` makes 4 calls with waits that grow, and then it gives a `RetryExhaustedException`. Add a filter, and keep the jitter.",
  "`timeout` changes a silent call into a `TimeoutException` and cancels the call. It does not say that the other computer said no.",
  "A `timeout` above `retryWhen` limits each attempt, and a `timeout` below it limits the full call."
 ],
 "quiz": [
  {"q": "The box counts for a tray of 100 rolls arrive as `Flux.just(5, 10, 0, 20)`. What does `.map(i -> 100 / i).onErrorReturn(-1).collectList().block()` return?",
   "options": ["`[20, 10, -1, 5]`", "`[20, 10, -1]`", "`[20, 10, 5]`", "It throws `ArithmeticException`"],
   "answer": 1,
   "why": "The division by zero ends the source, so the count 20 never runs. `onErrorReturn` sends one value and completes. On the test Mac, the same chain with 8 loaves gave `[8, 4, -1]`."},
  {"q": "The call for the price of flour is sometimes silent. Which chain makes a new attempt after a silent attempt? (`ofMillis` and `ofSeconds` are methods of `Duration`.)",
   "options": [
    "`Mono.defer(this::price).retryWhen(Retry.backoff(3, ofMillis(100))).timeout(ofSeconds(2))`",
    "`Mono.defer(this::price).retry(3)`",
    "`Mono.defer(this::price).retryWhen(Retry.backoff(3, ofMillis(100)))`",
    "`Mono.defer(this::price).timeout(ofMillis(500)).retryWhen(Retry.backoff(3, ofMillis(100)))`"
   ],
   "answer": 3,
   "why": "Only a `timeout` above `retryWhen` changes a silent attempt into an error that the retry sees. With the timeout below, `BudgetDemo` made 1 call and gave a `TimeoutException` after about 500 ms. With no timeout, a silent call sends no error, so no retry starts."},
  {"q": "A night job must skip each order line that it cannot parse, and it must continue with the other lines. Which chain does that?",
   "options": [
    "`lines.map(this::parse).onErrorResume(e -> Mono.empty())`",
    "`lines.map(this::parse).retry()`",
    "`lines.concatMap(l -> Mono.fromCallable(() -> parse(l)).onErrorResume(e -> Mono.empty()))`",
    "`lines.map(this::parse).onErrorReturn(null)`"
   ],
   "answer": 2,
   "why": "An error in the `Mono` of one line ends only that `Mono`. On the test Mac, this form gave 9999 results for 10,000 lines with one bad line. `onErrorResume` on the stream gave 4311 results, because the error ended the source. `retry()` reads the lines again and fails at the same line."},
  {"q": "`mill.order(id)` fails each time with `MillBusyException`. What does `Mono.defer(() -> mill.order(id)).retryWhen(Retry.backoff(3, Duration.ofMillis(100)).jitter(0))` do?",
   "options": [
    "3 calls, and then the `MillBusyException` of the mill",
    "4 calls, and then a `RetryExhaustedException` with the cause `MillBusyException`",
    "3 calls, and then a `RetryExhaustedException` with no cause",
    "4 calls, and then the `MillBusyException` of the mill, with no other exception around it"
   ],
   "answer": 1,
   "why": "The 3 is the number of retries, so the chain makes 4 calls. Then the spec gives `Retries exhausted: 3/3`, and the last error of the mill is the cause. Plain `retry(3)` also makes 4 calls, and it gives the original exception."},
  {"q": "Your code builds `Mono.fromCallable(this::price).retry(2)` and stores it in a field. No code subscribes to it. How many times does `price` run?",
   "options": ["0 times", "1 time, when the chain is built", "3 times, with no wait", "2 times, one for each retry"],
   "answer": 0,
   "why": "A chain does no work before a subscription. In the task of this lesson, the test `calling place() does not call the mill until someone subscribes` checks the same rule: the mill has 0 calls before the subscription.",
   "from": "rx-02"}
 ],
 "flashcards": [
  {"front": "`Flux.just(1, 2, 0, 4).map(i -> 8 / i).onErrorReturn(-1)`: what does the subscriber get?", "back": "`8, 4, -1`, and then `onComplete`. The error ended the source, so the 4 never runs."},
  {"front": "How do you skip one bad item and continue the stream?", "back": "Give each item its own `Mono` in `concatMap` or `flatMap`, and put `onErrorResume(e -> Mono.empty())` on that `Mono`."},
  {"front": "`retry(2)` on a source that always fails: how many calls, and which error?", "back": "3 calls with no wait, and then the original error."},
  {"front": "`Retry.backoff(3, 50 ms).jitter(0)` on a source that always fails: calls, times, error?", "back": "4 calls, after 0, 50, 150 and 350 ms. Then `RetryExhaustedException` (`Retries exhausted: 3/3`) with the last error as its cause."},
  {"front": "Why can a retry make no new call to the other computer?", "back": "`retry` subscribes again. An eager client returns a `Mono` that holds a stored answer. Put the call in `Mono.defer`."},
  {"front": "`timeout` above `retryWhen`, and `timeout` below it: what does each one limit?", "back": "Above: each attempt, and the `TimeoutException` gets a retry. Below: the full call with its waits."},
  {"front": "What does a `TimeoutException` say about the other computer?", "back": "Nothing. You stopped the wait. The other computer possibly did the work, so send the same order number in each attempt."}
 ],
 "terms": [
  {"term": "Terminal signal", "plain": "`onError` or `onComplete`: the last signal of a stream."},
  {"term": "Fallback", "plain": "What the subscriber gets in place of an error: a value, a backup stream or a different error."},
  {"term": "Retry", "plain": "A new subscription to the source after an error. A cold source does its work again from the start."},
  {"term": "Exponential backoff", "plain": "A wait before each retry that is two times as long as the wait before it: 100 ms, 200 ms, 400 ms."},
  {"term": "Jitter", "plain": "A random change of each wait, so that many clients do not call again in the same millisecond."},
  {"term": "Timeout", "plain": "A limit on the wait for the next item. After the limit, the operator cancels the source and sends a `TimeoutException`."},
  {"term": "RetryExhaustedException", "plain": "The error that a `Retry` spec sends when no retry is left. Its cause is the last error of the source."}
 ],
 "explain_back": {
  "prompt": "A teammate added `.retry(3)` to the call that orders flour and says: \"Now a busy mill cannot stop the order.\" Explain what the line does, and what you write in its place.",
  "answer": "`retry(3)` subscribes again up to three times, so it makes four attempts with no wait, and then it gives the original error. It retries each error, also a refusal that a new call cannot fix. If the client did its call when the method ran, each retry gets the stored error and the mill gets one call. I put the call in `Mono.defer`, with a `timeout` for each attempt and `retryWhen(Retry.backoff(3, Duration.ofMillis(100)))` with a filter. When no retry is left, I mark the order as pending, and each attempt sends the same order number."
 },
 "deeper": {
  "minutes": 5,
  "body": "Three more results from scratch runs on the test Mac, with Reactor 3.8.8.\n\nA stream that fails now and then needs a count that starts again. A source failed two times, sent the item 3, failed two times again and sent the item 6. With `Retry.max(2)`, the stream ended with `Retries exhausted: 2/2`. With `Retry.max(2).transientErrors(true)`, the result was `[3, 6]`. This setting counts only the errors in sequence, and an item sets the count to zero.\n\nA spec can give the last real error in place of the `RetryExhaustedException`. With `.onRetryExhaustedThrow((spec, signal) -> signal.failure())`, a source that failed with an `IOException` gave that `IOException` at the end. `Exceptions.isRetryExhausted` was `false` for it.\n\n`Retry.fixedDelay(3, Duration.ofMillis(50))` waits the same time before each retry. In three runs, the four calls came after 0, 55 to 60, 114 to 120 and 166 to 179 ms. The Javadoc of [RetryBackoffSpec](" + BACKOFF + ") says that the waits and the new attempts run on a scheduler. In a scratch run, attempt 1 ran on `main`, and attempts 2 and 3 ran on the threads `parallel-1` and `parallel-2`."
 },
 "sources": [
  {"title": "Reactor reference: handling errors (source, 3.8.x)", "url": ERRORS},
  {"title": "RetryBackoffSpec source: the waits, the jitter and the last exception (reactor-core 3.8.x)", "url": BACKOFF},
  {"title": "Retry source and Javadoc (reactor-core 3.8.x)", "url": REF + "reactor-core/src/main/java/reactor/util/retry/Retry.java"},
  {"title": "Flux Javadoc source: timeout, onErrorContinue, retryWhen (reactor-core 3.8.x)", "url": FLUX},
  {"title": "Mono Javadoc source: timeout, retry, defer (reactor-core 3.8.x)", "url": MONO}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/rx05_stage.py)
from rx05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/rx-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
