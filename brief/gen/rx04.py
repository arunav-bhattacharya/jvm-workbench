"""Lesson rx-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/rx04.py

Each number and each output in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Reactor 3.8.8). The runs are listed in brief/retrofit/rx-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, tw

lab = "labs/reactive/src"
P = "java/workbench/reactive/l04"
K = "kotlin/workbench/reactive/l04"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :reactive:demo -Pmain=workbench.reactive.l04.{name}"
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

# One helper that the kit (fig2.py) does not have: a time line with lanes.
def timeline(wide, span, ticks, lanes, label):
    """Lanes on one time scale, in ms. lanes: (name, [(ms, text, hue, mode)]). mode "c" puts the card
    with its centre at the time, and mode "l" puts its left edge at the time."""
    n = len(lanes)
    if wide:
        x0, x1, row, top = 180, 680, 48, 54
        s = Svg(700, top + (n - 1) * row + 30, label)
        X = lambda ms: x0 + ms * (x1 - x0) / span
        for ms in ticks:
            s.line(X(ms), 24, X(ms), top + (n - 1) * row + 22, "axis")
            s.text(X(ms), 16, f"{ms} ms", "cap mute")
        for i, (name, marks) in enumerate(lanes):
            yc = top + i * row
            s.text(10, yc + 4.5, name, "lbl", "start")
            s.line(x0, yc, 690, yc, "axis")
            for ms, text, hue, mode in marks:
                text = text[0] if isinstance(text, tuple) else text
                w = max(26, tw(text) + 16)
                s.card(X(ms) - (w / 2 if mode == "c" else 0), yc - 14, w, 28, text, hue)
        return s.svg()
    x0, x1, row, top = 14, 326, 64, 30
    s = Svg(340, top + n * row, label)
    X = lambda ms: x0 + ms * (x1 - x0) / span
    for ms in ticks[::2]:
        s.text(max(X(ms), 24), 15, f"{ms} ms", "cap sm mute")
    for i, (name, marks) in enumerate(lanes):
        y = top + i * row
        s.text(x0, y + 16, name, "lbl", "start")
        s.line(x0, y + 40, x1, y + 40, "axis")
        for ms, text, hue, mode in marks:
            text = text[1] if isinstance(text, tuple) else text
            w = max(24, tw(text) + 14)
            s.card(min(max(4, X(ms) - (w / 2 if mode == "c" else 0)), 336 - w), y + 27, w, 26, text, hue)
    return s.svg()

# ------------------------------------------------------------------ part 1
J_4 = """Flux<String> screen = Flux.merge(counter, web);
Flux<String> sheet  = Flux.concat(counter, web);
Flux<String> pairs  = Flux.zip(counter, web, (c, w) -> c + "+" + w);
Flux<String> board  = Flux.combineLatest(counter, web, (c, w) -> c + "+" + w);"""
K_4 = """val screen: Flux<String> = Flux.merge(counter, web)
val sheet: Flux<String> = Flux.concat(counter, web)
val pairs: Flux<String> = Flux.zip(counter, web) { c, w -> "$c+$w" }
val board: Flux<String> = Flux.combineLatest(counter, web) { c, w -> "$c+$w" }"""

S0 = """Ask two questions about each operator that joins streams. When does it subscribe to each source? When does it send an item?

| Operator | Subscribes to the second source | Sends an item |
|---|---|---|
| `merge` | at once | when an item arrives from a source |
| `concat` | after the first source completes | when an item arrives |
| `zip` | at once | when it has one item from each source |
| `combineLatest` | at once | after each new item, with the newest item of the other source |

The kitchen of the bakery gets orders from two sources: the shop counter and the website. `FourWaysDemo` gives the same two sources to the four operators. The counter sends `c0`, `c1` and `c2` after 30, 60 and 90 ms. The website sends `w0`, `w1` and `w2` after 40, 80 and 120 ms.

""" + pair(J_4, K_4) + """

On the test Mac, one run printed:

```text
merge         6 items in 130 ms: [c0, w0, c1, w1, c2, w2]
concat        6 items in 220 ms: [c0, c1, c2, w0, w1, w2]
zip           3 items in 134 ms: [c0+w0, c1+w1, c2+w2]
combineLatest 5 items in 134 ms: [c0+w0, c1+w0, c1+w1, c2+w1, c2+w2]
```

Read the four lines with the two questions:

- `merge` mixed the orders by the time of arrival.
- `concat` started the website only after the counter completed, so it took 90 ms longer.
- `zip` made pairs by position: the first with the first, the second with the second.
- `combineLatest` sent a new pair after each change. The order `c0` sent nothing, because the website had no item yet.

`merge` and `concat` pass the items with no change. `zip` and `combineLatest` make a new value from one item of each source.

Next action: run the box below, and write the number of items for each operator before you read the output."""

L0 = ("A time line with four lanes. The counter sends c0, c1 and c2 at 30, 60 and 90 ms. The website sends w0, w1 and w2 at 40, 80 and 120 ms. "
      "merge sends each order at its arrival: c0, w0, c1, w1, c2, w2. zip sends c0 with w0 at 40 ms, c1 with w1 at 80 ms and c2 with w2 "
      "at 120 ms: each pair comes with the website order.")
COUNTER, WEBSITE = ((30, "c0"), (60, "c1"), (90, "c2")), ((40, "w0"), (80, "w1"), (120, "w2"))
def arrivals(wide):
    """Four lanes on one scale in ms, with a thin line at each arrival, so that an item of merge or zip is below its order.
    In the lane of zip, a dashed line is the counter order that waits. On the phone, merge has two rows: the cards are too near."""
    hue = lambda t: "peach" if t[0] == "c" else "sky"
    if wide:
        s, X, h, w1, w2, y = Svg(700, 226, L0), (lambda ms: 150 + (ms - 30) * 5.1), 30, 36, 72, 30
    else:
        s, X, h, w1, w2, y = Svg(340, 288, L0), (lambda ms: 22 + (ms - 30) * 2.8), 28, 32, 60, 22
    def card(x, y, w, t, hue):
        s.rect(x, y, w, h, "card " + hue)
        s.text(x + w / 2, y + h / 2 + 4.5, t, "cap sm" + (" on-acc" if hue == "acc" else ""))
    names, ys = ("Counter", "Website", "merge", "zip"), []
    for name in names:
        if wide:
            s.text(10, y + h / 2 + 4.5, name, "lbl", "start")
        else:
            s.text(10, y + 14, name, "lbl", "start")
            y += 20
        ys.append(y)
        y += h + (20 if wide else 10) + (h + 4 if name == "merge" and not wide else 0)
    for ms, _ in COUNTER + WEBSITE:
        s.text(X(ms), 14, str(ms), "cap sm mute")
        top = 20
        for name, yl in zip(names, ys):              # on the phone, the line stops at the name of a lane
            if not wide and X(ms) < 12 + tw(name):
                if yl - 20 > top:
                    s.line(X(ms), top, X(ms), yl - 18, "axis")
                top = yl
        s.line(X(ms), top, X(ms), ys[3] + h, "axis")
    s.text(690 if wide else 334, 14, "ms", "cap sm mute", "end")
    for ms, t in COUNTER + WEBSITE:
        card(X(ms) - w1 / 2, ys[t[0] == "w"], w1, t, hue(t))
        card(X(ms) - w1 / 2, ys[2] + (h + 4 if t[0] == "w" and not wide else 0), w1, t, hue(t))
    for i, ((c, _), (w, _)) in enumerate(zip(COUNTER, WEBSITE)):
        start = max(X(c), X(WEBSITE[i - 1][0]) + w2 + 4) if i else X(c)      # no line under the card of the pair before it
        s.line(start, ys[3] + h / 2, X(w) - 3, ys[3] + h / 2, "ln-r")
        card(X(w), ys[3], w2, f"c{i}+w{i}", "mint" if i else "acc")
    return s.svg()
FIG0 = figure("merge sends each order when it arrives, and zip waits for the partner",
              "Each thin line is the time of one arrival, in ms. In the lane of `zip`, a dashed line is an order that waits.",
              arrivals(True), arrivals(False),
              "The times of the orders are the waits in `FourWaysDemo`. On the test Mac, `merge` sent 6 items in 130 ms, and `zip` sent 3 items in 134 ms.")

# ------------------------------------------------------------------ part 2
J_MC = """Flux<String> screen   = Flux.merge(counterOrders, webOrders);   // the two at once, by arrival
Flux<String> daySheet = Flux.concat(collected, waiting);        // waiting starts after collected completes"""
K_MC = """val screen: Flux<String> = Flux.merge(counterOrders, webOrders)     // the two at once, by arrival
val daySheet: Flux<String> = Flux.concat(collected, waiting)        // waiting starts after collected completes"""

S1 = """Use `merge` for sources that have no end. Use `concat` when the second source must start late.

""" + pair(J_MC, K_MC) + """

`Flux.concat(a, b)` subscribes to `b` only after `a` completes. That fits a second source that costs something, such as a slow search that must not start early. `Flux.merge(a, b)` subscribes to all its sources at once.

`MergeConcatDemo` prints the time of each subscription. On the test Mac, one run printed these lines for `concat`:

```text
concat:
  [  0 ms] counter subscribed
  [100 ms] web subscribed
  [counter-0, counter-1, counter-2, web-0, web-1, web-2], done at about 230 ms
  orders after [33, 70, 100, 142, 184, 227] ms
```

The website got its subscriber after 100 ms, in the millisecond of the last counter order. Its clock of 40 ms started then, so its orders came after 142, 184 and 227 ms. With `merge`, the two sources got their subscribers after 2 ms, and the run was done at about 130 ms.

The trap is a first source with no end. A live stream of counter orders never sends `onComplete`, so `concat` never subscribes to the second source. In a scratch run of one second, `concat` behind such a source passed 33 counter orders and no web order. `merge` passed all three web orders in the same second.

`Flux.mergeSequential(a, b)` is between the two. It subscribes to all its sources at once, and it sends the items source by source. The demo printed this line for it:

```text
  orders after [40, 65, 100, 100, 100, 129] ms
```

The orders `web-0` and `web-1` arrived early and waited in a buffer. They came out in the millisecond when the counter completed.

Next action: run the box below, and write the time of the `web subscribed` line for each operator before you read the output."""

def late(wide):
    label = ("A time line with two lanes for concat. The counter source sent its orders after 33, 70 and 100 ms. concat subscribed "
             "to the web source after 100 ms, when the counter source completed. The web source sent its orders after 142, 184 and 227 ms.")
    lanes = [("Counter source", [(33, "0", "peach", "c"), (70, "1", "peach", "c"), (100, "2", "peach", "c")]),
             ("Web source", [(100, ("subscribed", "start"), "acc", "c"), (142, "0", "sky", "c"), (184, "1", "sky", "c"), (227, "2", "sky", "c")])]
    return timeline(wide, 240, [0, 50, 100, 150, 200], lanes, label)

FIG1 = figure("concat subscribed to the web source after 100 ms, when the counter source completed",
              "One lane for each source of `concat`. A card with a number is one order, at the time when it came out.",
              late(True), late(False),
              "One run of `MergeConcatDemo` on the test Mac. In three runs in Java, the web source got its subscriber after 95 to 100 ms. The last order came after 224 to 227 ms. The times change with the load.")

# ------------------------------------------------------------------ part 3
J_ZIP = """Mono<Quote> quote = Mono.zip(prices.forCake(cake), delivery.feeTo(address), tax.rateFor(address))
        .map(t -> new Quote(t.getT1(), t.getT2(), t.getT3()));"""
K_ZIP = """val quote: Mono<Quote> = Mono.zip(prices.forCake(cake), delivery.feeTo(address), tax.rateFor(address))
    .map { t -> Quote(t.t1, t.t2, t.t3) }"""

S2 = """Use `Mono.zip` to start many calls at once and to get one result from all of them. This is a fan-out. The order page of the bakery needs three lookups for a quote: the price, the delivery fee and the tax rate.

""" + pair(J_ZIP, K_ZIP) + """

`Mono.zip` subscribes to all its sources at once. It sends one tuple when each source has a value. A tuple is a small object with one value for each source, and you read the values with `getT1()`, `getT2()` and `getT3()`.

`FanOutDemo` runs three lookups of 100, 300 and 200 ms in two ways. On the test Mac, one run printed:

```text
one after the other:
  [  1 ms] price lookup starts
  [113 ms] delivery fee lookup starts
  [429 ms] tax rate lookup starts
  quote [24.00, 3.50, 0.08] after 634 ms
Mono.zip:
  [  0 ms] price lookup starts
  [  0 ms] delivery fee lookup starts
  [  0 ms] tax rate lookup starts
  quote [24.00, 3.50, 0.08] after 303 ms
```

With `Mono.zip`, the quote was ready with the slowest lookup, and not after the sum of the three. In three runs, the times were 634 to 635 ms and 303 to 306 ms.

`Flux.zip` does the same for streams, item by item. It completes when one source completes, so an item with no partner has no use. `ZipDemo` gave `Flux.zip` the sources 1, 2, 3 and a, b, and it printed `[[1,a], [2,b]]`.

Next action: run the box below, and write the two times before you read the output."""

L2 = ("A time line with two groups. One after the other: the price lookup starts at 1 ms, the delivery fee lookup at 113 ms and the tax rate "
      "lookup at 429 ms, and the quote comes at 634 ms. Mono.zip: the three lookups start at 0 ms and need 100, 300 and 200 ms, and the "
      "quote comes at 303 ms.")
def fan_out(wide):
    """Two groups of three lookups on one scale in ms. A dashed line marks the time of the quote."""
    k, row, h = (680 / 640 if wide else 320 / 640), 34, 28
    s = Svg(700 if wide else 340, 290, L2)
    X = lambda ms: 10 + ms * k
    groups = (("One after the other", ((1, 113, "price"), (113, 429, "delivery fee"), (429, 634, "tax rate")), 634, "stone"),
              ("Mono.zip", ((0, 100, "price"), (0, 300, "delivery fee"), (0, 200, "tax rate")), 303, "acc"))
    for g, (name, spans, quote, hue) in enumerate(groups):
        y0 = g * 146
        s.text(10, y0 + 16, name, "lbl", "start")
        for i, (a, b, t) in enumerate(spans):
            y = y0 + 28 + i * row
            s.rect(X(a) + 1, y, (b - a) * k - 2, h, "card sky")
            s.text((X(a) + X(b)) / 2, y + h / 2 + 4.5, t, "cap sm")
        s.line(X(quote) + 4, y0 + 24, X(quote) + 4, y0 + 28 + 3 * row, "ln-r")
        if g == 0:
            s.card(X(quote) - 138, y0 + 28, 130, h, f"quote: {quote} ms", hue)
        else:
            s.card(X(quote) + 12, y0 + 28 + row, 130, h, f"quote: {quote} ms", hue)
    s.line(10, 137, 690 if wide else 330, 137, "axis")
    return s.svg()
FIG2 = figure("Mono.zip starts the three lookups at once, so the quote comes after 303 ms and not after 634 ms",
              "Each bar is one lookup, and its left edge is its start. The two groups have the same scale.",
              fan_out(True), fan_out(False),
              "One run of `FanOutDemo` on the test Mac. The lengths below `Mono.zip` are the waits in the code: 100, 300 and 200 ms. Three runs gave 634 to 635 ms and 303 to 306 ms. The times change with the load.")

# ------------------------------------------------------------------ part 4
J_EMPTY = """Mono<String> safeDiscount = discount.defaultIfEmpty("0.00");            // empty means "no discount"
Mono<String> safePrice = price.switchIfEmpty(
        Mono.error(() -> new IllegalStateException("missing price")));   // empty is an error"""
K_EMPTY = """val safeDiscount: Mono<String> = discount.defaultIfEmpty("0.00")         // empty means "no discount"
val safePrice: Mono<String> = price.switchIfEmpty(
    Mono.error { IllegalStateException("missing price") })               // empty is an error"""

S3 = """Decide what an empty source means before you give it to `Mono.zip`. If one source completes with no value, the zip completes with no value and no error.

The Javadoc of `Mono.zip` says that an empty completion of a source "will cause other sources to be cancelled".

`ZipDemo` zips a price, a delivery fee and a discount. This customer has no discount, so the discount `Mono` is empty. On the test Mac, the demo printed:

```text
  price lookup cancelled
Mono.zip result: null
```

Here `null` means "completed empty". The zip did not wait for the price lookup of 200 ms. In a scratch run with a clock, the empty result came after 1 to 8 ms. A web page then shows an empty answer, `block()` returns `null`, and the log has no line.

Say in code what empty means for each source:

""" + pair(J_EMPTY, K_EMPTY) + """

The demo does the two on the discount, and it printed:

```text
with defaultIfEmpty: [24.00,3.50,0.00]
  price lookup cancelled
with switchIfEmpty: missing discount
```

A `Mono<Void>` is always empty, so it cannot be a source of `Mono.zip`. A scratch run zipped a save of 20 ms, which returns `Mono<Void>`, with a price lookup of 100 ms. The zip completed empty after 22 to 29 ms and cancelled the price lookup. `save.then(price)` gave the price after 136 to 140 ms. To wait for many `Mono<Void>` jobs, use `Mono.when(a, b)`.

Next action: run the box below, and write each line of the output before you read it."""

def empty(wide):
    label = ("Three sources go into Mono.zip. The price lookup of 200 ms is cancelled. The delivery fee lookup needs 100 ms. "
             "The discount lookup is empty. Mono.zip completes empty, with no value and no error.")
    src = [("Price lookup", "200 ms: cancelled"), ("Delivery fee lookup", "100 ms"), ("Discount lookup", "empty: only onComplete")]
    if wide:
        s = Svg(700, 186, label)
        for i, (t, sub) in enumerate(src):
            s.card(20, 10 + i * 60, 200, 46, t, "stone", sub=sub)
        s.card(295, 70, 110, 46, "Mono.zip", "sky")
        s.card(480, 70, 200, 46, "Completes empty", "acc", sub="no value and no error")
        s.line(220, 33, 291, 84, "ln", head=True).line(220, 93, 291, 93, "ln", head=True).line(220, 153, 291, 102, "ln", head=True)
        s.line(405, 93, 476, 93, "ln", head=True)
        return s.svg()
    s = Svg(340, 300, label)
    for i, (t, sub) in enumerate(src):
        s.card(50, 8 + i * 50, 240, 44, t, "stone", sub=sub)
    s.line(170, 152, 170, 172, "ln", head=True)
    s.card(115, 176, 110, 40, "Mono.zip", "sky")
    s.line(170, 216, 170, 236, "ln", head=True)
    s.card(50, 240, 240, 46, "Completes empty", "acc", sub="no value and no error")
    return s.svg()

FIG3 = figure("One empty source made Mono.zip complete empty, with no value and no error",
              "The three sources of the zip in `ZipDemo`, and what the zip sent downstream.",
              empty(True), empty(False),
              "`ZipDemo` on the test Mac printed `price lookup cancelled` and `Mono.zip result: null` in three runs of three. The Kotlin twin printed the same lines.")

# ------------------------------------------------------------------ part 5
J_CL = """Flux<BigDecimal> shown = Flux.combineLatest(weightsInKg, pricesPerKg, BigDecimal::multiply);"""
K_CL = """val shown: Flux<BigDecimal> = Flux.combineLatest(weightsInKg, pricesPerKg) { w, p -> w.multiply(p) }"""

S4 = """Use `combineLatest` for a value that must follow each change of its inputs. After each source has one item, each new item goes out with the newest item of the other source.

The example is the price board of the bakery. It shows the weight of a cake times the price for one kilogram:

""" + pair(J_CL, K_CL) + """

`CombineLatestDemo` runs `zip` and `combineLatest` on the same inputs. The weight is 1.5 kg at the start and 2.0 kg after 300 ms. The price is 20.00 after 100 ms, 22.00 after 200 ms and 21.00 after 400 ms. On the test Mac, one run printed:

```text
zip:           [30.000, 44.000] after [107, 305] ms
combineLatest: [30.000, 33.000, 44.000, 42.000] after [108, 217, 311, 427] ms
```

`zip` made pairs by position: 1.5 x 20.00, and then 2.0 x 22.00. It never showed 33, and it never used the price of 21.00. `combineLatest` showed each state of the inputs: 1.5 x 20.00, 1.5 x 22.00, 2.0 x 22.00 and 2.0 x 21.00.

`combineLatest` has two limits:

1. It sends nothing until each source has one item. In a scratch run, a price source with no item gave an empty list. With `startWith(new BigDecimal("19.00"))` on that source, the output was `[28.500, 38.000]`.
2. A new item from each source starts an output. When only one source must do that, use `withLatestFrom`. In a copy of the demo, `weights.withLatestFrom(prices, BigDecimal::multiply)` printed `[44.000]`.

The first weight came before a price was there, so `withLatestFrom` dropped it.

Next action: run the box below, and write the two lists before you read the output."""

def board(wide):
    label = ("A time line with four lanes. The weight is 1.5 kg at the start and 2.0 kg after 300 ms. The price for one kilogram is 20 "
             "after 100 ms, 22 after 200 ms and 21 after 400 ms. zip sent 30 after 107 ms and 44 after 305 ms. combineLatest sent 30 "
             "after 108 ms, 33 after 217 ms, 44 after 311 ms and 42 after 427 ms.")
    lanes = [("Weight, kg", [(0, "1.5", "peach", "l"), (300, "2.0", "peach", "c")]),
             ("Price for 1 kg", [(100, "20", "peach", "c"), (200, "22", "peach", "c"), (400, "21", "peach", "c")]),
             ("zip", [(107, "30", "mint", "c"), (305, "44", "mint", "c")]),
             ("combineLatest", [(108, "30", "mint", "c"), (217, "33", "acc", "c"), (311, "44", "mint", "c"), (427, "42", "mint", "c")])]
    return timeline(wide, 450, [0, 100, 200, 300, 400], lanes, label)

FIG4 = figure("combineLatest showed 33 after the price changed to 22, and zip never showed it",
              "Two lanes of input, and one lane of output for each operator. A card in an output lane is one total on the board.",
              board(True), board(False),
              "One run of `CombineLatestDemo` on the test Mac. The inputs are at the delays in the code. In three runs, `combineLatest` sent 33 after 206 to 217 ms. The times change with the load.")

# ------------------------------------------------------------------ part 6
J_ERR = """Mono<Tuple2<String, String>> strict  = Mono.zip(price, deliveryFee);            // the first error ends it
Mono<Tuple2<String, String>> patient = Mono.zipDelayError(price, deliveryFee);  // the other source completes first"""
K_ERR = """val strict: Mono<Tuple2<String, String>> = Mono.zip(price, deliveryFee)             // the first error ends it
val patient: Mono<Tuple2<String, String>> = Mono.zipDelayError(price, deliveryFee)  // the other source completes first"""

S5 = """Expect the first error of a source to end the combined stream. The operator cancels the other sources and sends the error downstream.

""" + pair(J_ERR, K_ERR) + """

A scratch run on the test Mac zipped a price lookup that fails after 50 ms with a delivery fee lookup of 300 ms. It printed:

```text
  fee lookup cancelled at 59
  Mono.zip failed: price service down at 60
  fee lookup done at 311
  Mono.zipDelayError failed: price service down at 312
```

`Mono.zip` gave the error after 60 ms and cancelled the fee lookup. `Mono.zipDelayError` let the fee lookup complete, and it gave the same error after 312 ms. In three runs, the times were 51 to 60 ms and 310 to 312 ms.

`merge` follows the same rule. In the scratch run, a counter source failed after its first order. `Flux.merge` ended after 37 to 43 ms with one item, and it cancelled the web source. `Flux.mergeDelayError` passed all three web orders and then gave the error.

Choose between the two forms with one question: do the other results have a use after a failure?

- Yes: use a `DelayError` form. An example is a night job that must process each file.
- No: use the plain form. An example is a quote with no price.

The two forms do not try the failed source again.

Next action: do the task of this lesson, which starts with the zip of three lookups."""

ROWS5 = [("The price lookup fails after", 50, "50 ms", "stone"), ("The delivery fee lookup needs", 300, "300 ms", "stone"),
         ("Mono.zip gave the error after", 60, "60 ms", "mint"), ("Mono.zipDelayError gave it after", 312, "312 ms", "peach")]
ROWS5P = [("Price lookup fails after", 50, "50 ms", "stone"), ("Delivery fee lookup needs", 300, "300 ms", "stone"),
          ("Mono.zip: error after", 60, "60 ms", "mint"), ("Mono.zipDelayError: error after", 312, "312 ms", "peach")]
L5 = ("Times in ms. The price lookup is set to fail after 50 ms, and the delivery fee lookup needs 300 ms. Mono.zip gave the error "
      "after 60 ms. Mono.zipDelayError gave the error after 312 ms.")
FIG5 = figure("Mono.zip gave the error after 60 ms, and Mono.zipDelayError gave it after 312 ms",
              "The first two bars are the waits in the code, in ms. The last two bars are the measured times to the error.",
              bars(ROWS5, 312, L5, 2), bars(ROWS5P, 312, L5, 2, wide=False),
              "One scratch run on the test Mac, with Reactor 3.8.8. Three runs gave 51 to 60 ms and 310 to 312 ms. The times change with the load.")

# ------------------------------------------------------------------ compare, worked, drill
CJ = """Mono<Quote> quote = Mono.zip(
                price.switchIfEmpty(missing("price")),                 // empty is an error
                deliveryFee.switchIfEmpty(missing("delivery fee")),
                discount.defaultIfEmpty(BigDecimal.ZERO))              // empty means "no discount"
        .map(t -> new Quote(t.getT1(), t.getT2(), t.getT3()));

static <T> Mono<T> missing(String what) {
    return Mono.error(() -> new IllegalStateException("missing " + what));
}"""
CK = """val quote: Mono<Quote> = Mono.zip(
        price.switchIfEmpty(missing("price")),                 // empty is an error
        deliveryFee.switchIfEmpty(missing("delivery fee")),
        discount.defaultIfEmpty(BigDecimal.ZERO))              // empty means "no discount"
    .map { t -> Quote(t.t1, t.t2, t.t3) }

private fun <T : Any> missing(what: String): Mono<T> =
    Mono.error { IllegalStateException("missing $what") }"""
W0J = """Mono<Quote> quote(String cake, String address) {
    return Mono.zip(prices.forCake(cake), delivery.feeTo(address), tax.rateFor(address))
            .map(t -> new Quote(t.getT1(), t.getT2(), t.getT3()));
}"""
W0K = """fun quote(cake: String, address: String): Mono<Quote> =
    Mono.zip(prices.forCake(cake), delivery.feeTo(address), tax.rateFor(address))
        .map { t -> Quote(t.t1, t.t2, t.t3) }"""
W2J = """Mono<Quote> quote(String cake, String address) {
    return Mono.zip(
                    prices.forCake(cake).switchIfEmpty(missing("price")),
                    delivery.feeTo(address).switchIfEmpty(missing("delivery fee")),
                    tax.rateFor(address).switchIfEmpty(missing("tax rate")))
            .map(t -> new Quote(t.getT1(), t.getT2(), t.getT3()));
}

private static <T> Mono<T> missing(String what) {
    return Mono.error(() -> new IllegalStateException("missing " + what));   // made only for an empty source
}"""
W2K = """fun quote(cake: String, address: String): Mono<Quote> =
    Mono.zip(
        prices.forCake(cake).switchIfEmpty(missing("price")),
        delivery.feeTo(address).switchIfEmpty(missing("delivery fee")),
        tax.rateFor(address).switchIfEmpty(missing("tax rate")))
        .map { t -> Quote(t.t1, t.t2, t.t3) }

private fun <T : Any> missing(what: String): Mono<T> =
    Mono.error { IllegalStateException("missing $what") }                    // made only for an empty source"""
W3J = """StepVerifier.create(orderPage.quote("chocolate", "new-area-7"))
        .expectErrorMessage("missing tax rate")     // this case completed empty before the fix
        .verify(Duration.ofSeconds(1));"""
W3K = """StepVerifier.create(orderPage.quote("chocolate", "new-area-7"))
    .expectErrorMessage("missing tax rate")         // this case completed empty before the fix
    .verify(Duration.ofSeconds(1))"""
DJ = """Mono<Quote> quote(Mono<BigDecimal> price, Mono<BigDecimal> deliveryFee, Mono<BigDecimal> taxRate) {
    return Mono.zip(
                    price.switchIfEmpty(missing("price")),
                    deliveryFee.switchIfEmpty(missing("delivery fee")),
                    taxRate.switchIfEmpty(missing("tax rate")))
            .map(t -> new Quote(t.getT1(), t.getT2(), t.getT3()));
}

static <T> Mono<T> missing(String what) {
    return Mono.error(() -> new IllegalStateException("missing " + what));
}"""
DK = """fun quote(price: Mono<BigDecimal>, deliveryFee: Mono<BigDecimal>, taxRate: Mono<BigDecimal>): Mono<Quote> =
    Mono.zip(
        price.switchIfEmpty(missing("price")),
        deliveryFee.switchIfEmpty(missing("delivery fee")),
        taxRate.switchIfEmpty(missing("tax rate")))
        .map { t -> Quote(t.t1, t.t2, t.t3) }

private fun <T : Any> missing(what: String): Mono<T> =
    Mono.error { IllegalStateException("missing $what") }"""

REF = "https://github.com/reactor/reactor-core/blob/3.8.x/"
MONO = REF + "reactor-core/src/main/java/reactor/core/publisher/Mono.java"
FLUX = REF + "reactor-core/src/main/java/reactor/core/publisher/Flux.java"

L = {
 "id": "rx-04",
 "format": 2,
 "title": "Combining streams: zip, merge, concat, combineLatest",
 "minutes": 60,
 "goal": "By the end, you can start calls at the same time with `Mono.zip` and not lose an empty result. You can choose between `merge`, `concat`, `zip` and `combineLatest` from two facts: when each source gets its subscriber, and when an item comes out.",
 "before": [
  {"id": "rx-03", "idea": "`flatMap` subscribes to many inner publishers at once, and `concatMap` subscribes to one at a time."},
  {"id": "rx-02", "idea": "A `Mono` can complete with no value: it sends only `onComplete`."}
 ],
 "warmup": {
  "q": "The order page builds a quote with `Mono.zip(price, deliveryFee, discount)`. The price and the delivery fee arrive. This customer has no discount, so `discount` completes empty. What does the zip do?",
  "options": ["It fails with `NoSuchElementException`, because one of its three values is not there",
              "It sends a tuple with `null` in the third position",
              "It completes empty, with no value and no error, and it cancels the other lookups",
              "It waits with no end for the discount"],
  "answer": 2,
  "why": "On the test Mac, `ZipDemo` printed `price lookup cancelled` and `Mono.zip result: null`, and `null` there means \"completed empty\". `Mono.zip` needs one value from each source. A stream cannot send `null` as an item, so the zip has no value for the third position and completes empty. The quote is lost, and no error shows it."
 },
 "sections": [
  {"h": "Four ways to join two streams: merge, concat, zip and combineLatest", "body": S0, "figure": FIG0,
   "refs": [{"title": "Flux Javadoc source, reactor-core 3.8.x (merge, concat, mergeSequential, combineLatest, zip)", "url": FLUX, "kind": "docs"}],
   "try": {"title": "Join the same two sources in four ways", "minutes": 3,
    "steps": ["Read `FourWaysDemo`, and write the number of items that you expect from each operator.",
              "Run the command of the box from the `labs` folder.",
              "Find the operator that took about 90 ms longer, and write the cause."],
    "code": jv("FourWaysDemo"),
    "expect": "`merge` and `concat` print 6 items, `zip` prints 3 and `combineLatest` prints 5. On the test Mac, `concat` took 220 to 224 ms, and the other three took 123 to 137 ms. `concat` subscribes to the website only after the counter completes, so the clock of the website starts 90 ms late."}},
  {"h": "Items as they arrive with merge, and one source after the other with concat", "body": S1, "figure": FIG1,
   "try": {"title": "Find the moment when the second source starts", "minutes": 4,
    "steps": ["Read `MergeConcatDemo`. For each operator, write the time of the `web subscribed` line that you expect.",
              "Run the command of the box from the `labs` folder.",
              "In `counter()`, change `take(3)` to `take(6)`, and run the demo again.",
              "Find the new time of `web subscribed` for `concat`."],
    "code": jv("MergeConcatDemo"),
    "expect": "`merge` and `mergeSequential` subscribe to the website in the first 5 ms. `concat` does it after about 95 to 100 ms, and it is done at about 220 to 230 ms. With six counter orders, a copy of the demo on the test Mac printed `web subscribed` for `concat` after 185 to 190 ms. `mergeSequential` then sent the last counter order and all three web orders in the same millisecond."}},
  {"h": "Mono.zip starts all its calls at once", "body": S2, "figure": FIG2,
   "refs": [{"title": "Mono Javadoc source, reactor-core 3.8.x (zip, zipDelayError, when)", "url": MONO, "kind": "docs"}],
   "try": {"title": "Measure a fan-out", "minutes": 3,
    "steps": ["Read `FanOutDemo`, and write the two times to the quote that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Change the wait of the delivery fee from 300 to 500 in the two chains, and run the demo again."],
    "code": jv("FanOutDemo"),
    "expect": "The first chain starts each lookup after the lookup before it, and the quote comes after about 635 ms. With `Mono.zip`, all three lookups start in the first millisecond, and the quote comes after about 305 ms. With a delivery fee of 500 ms, a copy of the demo printed 819 to 833 ms and 502 to 511 ms."}},
  {"h": "An empty source makes Mono.zip complete empty", "body": S3, "figure": FIG3,
   "try": {"title": "Lose a quote, and get it back", "minutes": 4,
    "steps": ["Read `ZipDemo`. Write each line that you expect, and write whether the price lookup completes.",
              "Run the command of the box from the `labs` folder.",
              "Change the empty discount to `Mono.just(\"2.00\")`, and run the demo again."],
    "code": jv("ZipDemo"),
    "expect": "The first run prints `Flux.zip: [[1,a], [2,b]]`, then `price lookup cancelled` and `Mono.zip result: null`. `defaultIfEmpty` gives `[24.00,3.50,0.00]`, and `switchIfEmpty` gives `missing discount` after a second cancel. With a discount of 2.00, a copy of the demo printed `[24.00,3.50,2.00]` two times, each after 202 to 210 ms. It printed no cancel line and no third line, because the last zip prints only an error."}},
  {"h": "A new value after each change with combineLatest", "body": S4, "figure": FIG4,
   "try": {"title": "Compare zip with combineLatest", "minutes": 3,
    "steps": ["Read `CombineLatestDemo`, and write the two lists of totals that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Mark the total that `zip` never shows."],
    "code": jv("CombineLatestDemo"),
    "expect": "`zip` prints `[30.000, 44.000]`, and `combineLatest` prints `[30.000, 33.000, 44.000, 42.000]`. The times are near 100, 200, 300 and 400 ms. `zip` never shows 33.000 and 42.000. The three decimal places come from `BigDecimal`: it keeps one place of the weight and two places of the price."}},
  {"h": "The first error ends the combined stream", "body": S5, "figure": FIG5}
 ],
 "analogy": "Two belts arrive at the packing table of a bakery. One packer boxes each item when it arrives: that is `merge`. One packer empties the first belt before she starts the second: that is `concat`. One packer makes gift boxes with one loaf and one jar in each: that is `zip`. The picture breaks when a belt arrives empty. A real packer says that the jam is not there, and `Mono.zip` completes with no word.",
 "in_your_world": "You meet these operators when one answer needs data from many places. Examples are a page that needs a price, a fee and a tax rate, and a screen that shows orders from two feeds. Search your code for `Mono.zip(`, and ask for each source what an empty result means. Search also for `concat` with a live feed as its first source.",
 "mistake": "The usual mistake is a `Mono.zip` with a source that can be empty. It shows as a page with no data and no error in the log, only for some customers. A test with a value for each source does not find it. Put `switchIfEmpty` or `defaultIfEmpty` on each source before the zip. Then add a test with an empty source: in the task of this lesson, such a test failed with `expected: onError(); actual: onComplete()`.",
 "compare": {
  "title": "A quote that cannot complete empty, in Java and Kotlin",
  "java": {"title": "OrderPage.java", "src": CJ},
  "kotlin": {"title": "OrderPage.kt", "src": CK},
  "note": "The Reactor calls are the same in the two languages. In Kotlin, you read a tuple with properties: `t.t1`, `t.t2`, `t.t3`. The lambda of `Mono.error { ... }` is the supplier form, so the exception is made only for an empty source. On the test Mac, `SafeQuoteDemo` and its Kotlin twin printed `all three values: 24.00 + 3.50, tax rate 0.08` and `no tax rate:      error: missing tax rate`."
 },
 "worked": {
  "title": "Make a quote fail with a message",
  "steps": [
   {"say": "The order page starts three lookups for a quote. In this example, customers in a new delivery area get an empty page, and the log has no error. Read the method, and find the source that can be empty.",
    "code": W0J, "lang": "java", "alt_code": W0K, "alt_lang": "kotlin"},
   {"say": "The new area has no tax rate yet, so `tax.rateFor(address)` completes empty. `Mono.zip` then completes empty and cancels the other two lookups. The `map` never runs. Decide for each source: here, a quote with no price, no delivery fee or no tax rate is an error.", "code": "", "lang": ""},
   {"say": "Write that decision on each source, before the zip. On the test Mac, `SafeQuoteDemo` ran this pattern with an empty tax rate and printed `error: missing tax rate`.",
    "code": W2J, "lang": "java", "alt_code": W2K, "alt_lang": "kotlin"},
   {"say": "Keep the fix with a test for the empty case. `new-area-7` is the area with no tax rate. Before the fix, such a test fails with `expected: onError(); actual: onComplete()`.",
    "code": W3J, "lang": "java", "alt_code": W3K, "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Four operators for the order page of the bakery",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/OrderPage.java", f"{lab}/main/{P}/Quote.java"],
  "run": "./gradlew :reactive:test --tests 'workbench.reactive.l04.*'",
  "steps": [
   "Read the Javadoc of the four methods in `OrderPage`, and run the tests. On the test Mac, all five tests failed with `UnsupportedOperationException` before the fix.",
   "Write `quote`: start the three lookups at once, and build a `Quote`. For an empty lookup, fail with `IllegalStateException(\"missing <name>\")`.",
   "Write `kitchenScreen`: the orders of the counter and of the website, in the order of arrival.",
   "Write `daySheet`: the collected orders, and then the orders that wait. Do not subscribe to the second source early.",
   "Write `cakePrice`: a new total after each change of the weight or of the price. Run the tests until all five pass."
  ],
  "hints": [
   "`expected: onError(); actual: onComplete()` means that the zip got an empty source. Put `switchIfEmpty(Mono.error(...))` on each source.",
   "`PublisherProbe should not have been subscribed but it was` means that `daySheet` subscribes to the two sources at once. `merge` and `mergeSequential` do that.",
   "`predicate failed on value: 44.000` means that `cakePrice` did not send 33. `zip` waits for a new item from each source."
  ],
  "done_when": "All five tests in `OrderPageTest` pass."
 },
 "drill": {
  "title": "Write the safe fan-out from memory",
  "minutes": 4,
  "prompt": "Close this page. Write `Mono<Quote> quote(Mono<BigDecimal> price, Mono<BigDecimal> deliveryFee, Mono<BigDecimal> taxRate)`. The three lookups must run at the same time. An empty source must fail with an `IllegalStateException(\"missing ...\")` that names the source.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "`merge` subscribes to all its sources at once and sends each item when it arrives.",
  "`concat` subscribes to the next source only after the source before it completes. Behind a source with no end, the next source never starts.",
  "`Mono.zip` subscribes to all its sources at once, so a fan-out takes as long as its slowest call.",
  "If one source of `Mono.zip` completes empty, the zip completes empty and cancels the others. Use `switchIfEmpty` or `defaultIfEmpty` on each source.",
  "`combineLatest` sends a new value after each change of an input. `zip` makes pairs by position.",
  "The first error ends each of these operators and cancels the other sources. A `DelayError` form lets the other sources complete first."
 ],
 "quiz": [
  {"q": "In `Mono.zip(price, deliveryFee)`, the price lookup fails after 50 ms, and the delivery fee needs 2 seconds. What occurs?",
   "options": ["The zip waits 2 seconds for the delivery fee, and then it fails with the error of the price lookup",
               "The zip fails after about 50 ms and cancels the delivery fee lookup",
               "The zip sends the delivery fee with `null` for the price", "The zip calls the price lookup again"],
   "answer": 1,
   "why": "The first error ends the zip and cancels the other sources. In a scratch run on the test Mac, with a delivery fee of 300 ms, the error came after 51 to 60 ms. A wait for the delivery fee is the rule of `Mono.zipDelayError`: there, the error came after 310 to 312 ms."},
  {"q": "The day sheet must show the collected orders, and then the orders that wait. The search for those is slow and must not start before the collected list is complete. Which line fits?",
   "options": ["`Flux.merge(collected, waiting)`", "`Flux.mergeSequential(collected, waiting)`", "`Flux.concat(collected, waiting)`", "`Flux.zip(collected, waiting)`"],
   "answer": 2,
   "why": "`concat` subscribes to `waiting` only after `collected` completes. `mergeSequential` gives the same output order, and it subscribes to the two sources at once. With it, the test of the task said `PublisherProbe should not have been subscribed but it was`."},
  {"q": "The counter orders and the web orders are two streams with no end. The kitchen screen uses `Flux.concat(counterOrders, webOrders)`. What does it show?",
   "options": ["Only counter orders", "Counter orders and web orders, mixed by the time of arrival", "Nothing until the two streams complete", "Web orders first, because there are fewer of them"],
   "answer": 0,
   "why": "`concat` waits for the end of the first source before it subscribes to the second. A stream with no end never completes. In a scratch run of one second, `concat` passed 33 counter orders and no web order."},
  {"q": "The weights are 1.5 kg at the start and 2.0 kg after 300 ms. The prices are 20.00 after 100 ms and 22.00 after 200 ms. What does `Flux.combineLatest(weights, prices, BigDecimal::multiply)` send?",
   "options": ["`30, 44`", "`30, 33, 44`", "`30, 33`", "`40, 44, 30, 33`"],
   "answer": 1,
   "why": "It sends nothing before each source has one item: 1.5 x 20.00 = 30 after 100 ms. Then each change sends a new total with the newest value of the other source: 33 after 200 ms and 44 after 300 ms. `zip` gives only `30, 44`."},
  {"q": "`Flux.mergeSequential(a, b)` subscribes to all its sources at once and sends their items source by source. Which operator does the same with inner publishers?",
   "options": ["`flatMap`", "`concatMap`", "`flatMapSequential`", "`flatMap` with a limit of 1"],
   "answer": 2,
   "why": "`flatMapSequential` subscribes to its inners at once and holds results to keep the input order. `concatMap` and `flatMap` with a limit of 1 subscribe to one inner at a time, as `concat` does with its sources.",
   "from": "rx-03"}
 ],
 "flashcards": [
  {"front": "What does `Mono.zip` do when one source completes empty?", "back": "It completes empty at once, with no value and no error, and it cancels the other sources."},
  {"front": "How do you make an empty source fail in a `Mono.zip`?", "back": "Put `.switchIfEmpty(Mono.error(...))` on that source before the zip. Use `defaultIfEmpty(x)` if empty has a default value."},
  {"front": "`merge` and `concat`: when does the second source get its subscriber?", "back": "`merge`: at once, with the first source. `concat`: only after the first source completes."},
  {"front": "`Flux.concat(endless, other)`: what occurs with `other`?", "back": "It never gets a subscriber, because `endless` never completes."},
  {"front": "When does `combineLatest` send a value?", "back": "After each source has one item, and then after each new item of a source, with the newest item of the others."},
  {"front": "Why can a `Mono<Void>` not be a source of `Mono.zip`?", "back": "It always completes empty, so the zip completes empty. Use `Mono.when(...)` or `then(...)`."},
  {"front": "What does a `DelayError` form change?", "back": "The other sources complete before the error goes downstream. The plain form cancels them at the first error."}
 ],
 "terms": [
  {"term": "Fan-out", "plain": "To start many calls that do not depend on each other at once, and to join their results."},
  {"term": "Tuple", "plain": "A small object with one value for each source of a zip: `getT1()`, `getT2()`."},
  {"term": "zip", "plain": "It joins one item from each source by position. It completes when one source completes."},
  {"term": "merge", "plain": "It subscribes to all sources at once and sends their items in the order of arrival."},
  {"term": "concat", "plain": "It subscribes to each source only after the source before it completes."},
  {"term": "combineLatest", "plain": "It sends a new value after each new item of a source, from the newest item of each source."},
  {"term": "DelayError form", "plain": "A form of an operator that lets the other sources complete before it sends an error."}
 ],
 "explain_back": {
  "prompt": "The order page of a teammate uses `Mono.zip` on three lookups. Sometimes it shows nothing, and the log has no error. Explain the cause and the fix.",
  "answer": "`Mono.zip` needs a value from each source. If one lookup completes with no value, the zip completes empty at once and cancels the other lookups. No error goes downstream, so the log has no line and the page has no data. The fix is a decision for each lookup, written before the zip. Use `switchIfEmpty(Mono.error(...))` where empty is an error, and `defaultIfEmpty(...)` where empty has a default value. Then add a test with an empty stub for each lookup."
 },
 "deeper": {
  "minutes": 4,
  "body": "Three more results from the scratch runs on the test Mac show how a `Mono<Void>` and time work together.\n\n`Mono.when(save, print)` waits for jobs that return `Mono<Void>`. The save took 20 ms and the print took 60 ms. `Mono.when(save, print).then(Mono.just(ticket))` gave the ticket after 62 to 66 ms, so the jobs ran at the same time.\n\n`then` runs its argument after the first job. With a save of 20 ms and a price lookup of 100 ms, `save.then(price)` gave the price after 136 to 140 ms. That is the sum of the two waits.\n\n`mergeDelayError` keeps the items of the good sources. A counter source failed after its first order. `Flux.mergeDelayError(32, counter, web)` sent `[counter-0, web-0, web-1, web-2]` and gave the error after 124 to 130 ms. The plain `merge` sent `[counter-0]` and gave the error after 37 to 43 ms."
 },
 "sources": [
  {"title": "Mono Javadoc source, reactor-core 3.8.x", "url": MONO},
  {"title": "Flux Javadoc source, reactor-core 3.8.x", "url": FLUX},
  {"title": "Reactor reference: testing with StepVerifier, TestPublisher and PublisherProbe (source)", "url": REF + "docs/modules/ROOT/pages/testing.adoc"},
  {"title": "Reactor 3 reference guide", "url": "https://projectreactor.io/docs/core/release/reference/index.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/rx04_stage.py)
from rx04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/rx-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
