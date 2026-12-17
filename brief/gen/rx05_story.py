#!/usr/bin/env python3
"""The story video of rx-05, "Errors, retries and timeouts": writes content/story/rx-05.json (rules: brief/STORY.md).

The plan:
- The place: your printing house, at night. A storm comes in the morning, and the newspaper must tell the families
  before the children walk to school.
- The people: Monty (at the desk with the telephone: the operators of the chain) and Elena (she drives the
  newspapers out: the subscriber).
- The stake: the newspaper must be at the doors before the morning. A torn page, an empty paper roll, a busy store
  and a silent telephone can each stop the night.
- The steps of the idea: an error ends the stream, and an error operator replaces the rest; skip a bad item in the
  Mono of that item; a retry subscribes again, so the call must be lazy; backoff waits longer before each retry;
  a timeout changes silence into an error; a timeout for each attempt and one for the full call (the six parts of
  the lesson, in order).
- The first fix that fails: one handler for the full stream loses all good pages after the bad one; retry on an
  eager client plays the same recorded message; retry with no wait calls three times in one millisecond; a retry
  with no timeout waits for ever; one timeout for the full night lets the first silent call use all of it.
- The turn: a small Mono for each item; Mono.defer; retryWhen with Retry.backoff, a filter and jitter; timeout; a
  timeout above retryWhen for each attempt and one below it for the full call; PENDING when no retry is left.
- Sequence diagrams: retry(2) subscribes three times; timeout cancels a silent call; a timeout above retryWhen
  ends one attempt, and retryWhen subscribes again.
- The real thing: ErrorsDemo, SkipBadItemsDemo, RetryDemo, BackoffDemo, TimeoutDemo, BudgetDemo and PolicyDemo in
  code panels, with the output of the test Mac.
- The cost or the limit: an error operator cannot continue a stream; onErrorContinue works only on some operators;
  a retried Flux starts again from its first item; a timeout does not say that the other side said no.
- The return: the press runs, Elena drives, the children stay at home. In your code, look for each call that can
  stay silent for ever, and for each retry with no defer and no wait.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

# RetryDemo: retry(2) subscribes again after each error, so the mill gets three calls in the first millisecond
RETRY = seq(["Subscriber", "retry(2)", "mill"], [
    {"from": "Subscriber", "to": "retry(2)", "label": "subscribe"},
    {"from": "retry(2)", "to": "mill", "label": "subscribe: call 1, 0 ms"},
    {"from": "mill", "to": "retry(2)", "label": "onError: mill down", "kind": "async"},
    {"from": "retry(2)", "to": "mill", "label": "subscribe: call 2, 0 ms"},
    {"from": "mill", "to": "retry(2)", "label": "onError: mill down", "kind": "async"},
    {"from": "retry(2)", "to": "mill", "label": "subscribe: call 3, 0 ms"},
    {"from": "mill", "to": "retry(2)", "label": "onError: mill down", "kind": "async"},
    {"from": "retry(2)", "to": "Subscriber", "label": "onError: mill down", "kind": "async"},
], label="A sequence diagram: retry(2) subscribes to the mill again after each error, three calls, then the error goes down")

# TimeoutDemo: no item in 100 ms, so timeout cancels the slow call and sends a TimeoutException
TIMEOUT = seq(["Subscriber", "timeout(100 ms)", "price service"], [
    {"from": "Subscriber", "to": "timeout(100 ms)", "label": "subscribe"},
    {"from": "timeout(100 ms)", "to": "price service", "label": "subscribe"},
    {"from": "timeout(100 ms)", "to": "price service", "label": "cancel(): 107 ms"},
    {"from": "timeout(100 ms)", "to": "Subscriber", "label": "onError(Timeout): 113 ms", "kind": "async"},
], label="A sequence diagram: timeout cancels the silent call after 100 ms and sends a TimeoutException")

# BudgetDemo, run 2: a timeout above retryWhen limits each attempt; its error makes retryWhen subscribe again
EACH = seq(["retryWhen", "timeout", "mill"], [
    {"from": "retryWhen", "to": "timeout", "label": "subscribe"},
    {"from": "timeout", "to": "mill", "label": "call 1: 0 ms"},
    {"from": "timeout", "to": "mill", "label": "cancel()"},
    {"from": "timeout", "to": "retryWhen", "label": "onError(Timeout)", "kind": "async"},
    {"from": "retryWhen", "to": "timeout", "label": "subscribe"},
    {"from": "timeout", "to": "mill", "label": "call 2: 168 ms"},
    {"from": "mill", "to": "timeout", "label": "CONFIRMED: 171 ms", "kind": "async"},
    {"from": "timeout", "to": "retryWhen", "label": "onNext(CONFIRMED)", "kind": "async"},
], label="A sequence diagram: the timeout above retryWhen ends call 1, retryWhen subscribes again, and call 2 gets the answer")
ST = json.loads((ROOT / "content/lessons/rx-05.json").read_text())["stage"]

SAY = {"retry(2)": "retry of two", "retry(3)": "retry of three", "retry(1)": "retry of one",
       "Retry.backoff": "retry backoff", ".jitter(0)": "jitter of zero", "Mono.empty()": "mono empty",
       "block()": "block", "PENDING": "pending", "CONFIRMED": "confirmed"}


def speak(c):
    if c in SAY:
        return SAY[c]
    c = c.replace("()", "").replace("(", " of ").replace(")", "").replace(".", " ")
    c = re.sub(r"([a-z])([A-Z])", r"\1 \2", c)
    return c.lower().strip()


def B(say, voice=None, **kw):
    b = {"say": say}
    v = voice or re.sub(r"`([^`]*)`", lambda m: speak(m.group(1)), say)
    if v != re.sub(r"`([^`]*)`", r"\1", say):
        b["voice"] = v
    b.update(kw)
    return b


THINGS = dict(ST["things"])
THINGS.update({"clock": {"kind": "AlarmClock", "at": [-13, 0], "name": "Clock"}})
LINKS = dict(ST["links"])
LINKS.update({"cm": ["clock", "monty"]})

ALL = ["pages", "monty", "elena", "store", "press"]
CLK = ["clock", "monty", "elena", "store", "press"]
EMPTY = {"press": {"run": False, "roll": False}}

STORY = {
    "slug": "rx-05", "lesson": "rx-05", "section": 0,
    "title": "A newspaper before the storm: errors, retries and timeouts",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": ST["slots"], "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: an error ends the stream
        {"part": 0, "title": "The newspaper must be out before the storm",
         "chips": ["A stream of pages", "Pages go to the press", "No newspaper in the morning"],
         "show": ALL,
         "beats": [
             B("It is night in your printing house, and a storm comes in the morning. The families must read about it before the children walk to school.",
               mark=["press"]),
             B("Monty gives the pages to the press, one by one. Elena waits to drive the newspapers out.",
               mark=["monty", "elena"], move=[["pm", "req", 0], ["mp", "req", 1200], ["pm", "req", 1900], ["mp", "req", 3100]]),
             B("In the code, the pages are a stream, and Monty is the chain of operators. Elena is the subscriber.",
               mark=["monty"], notes=[["left", "pages: a stream", "sand"], ["right", "Elena: the subscriber", "sand"]]),
             B("What can stop the night? A torn page, an empty roll, a busy store, or a telephone with no answer.",
               mark=["store"]),
         ]},
        {"part": 0, "title": "One torn page stops the press",
         "chips": ["`map(i -> 8 / i)` on 1, 2, 0, 4", "`onError` is the last signal", "No result for the 4"],
         "show": ALL,
         "code": {"title": "ErrorsDemo", "lines": [
             "Flux.just(1, 2, 0, 4)",
             "    .map(i -> 8 / i)  // 8 loaves, i boxes",
             "",
             "raw: 8",
             "raw: 4",
             "raw: error java.lang.ArithmeticException:",
             "  / by zero"]},
         "beats": [
             B("Then one bad page tears, and the press stops. The good pages behind it do not print.",
               mark=["press"], set={"press": {"run": False, "stop": True}}, move=[["mp", "kill", 0, "back"]],
               notes=[["left", "one bad page: the end", "danger"]]),
             B("The lesson uses a bakery. Eight loaves go into boxes, and the box counts arrive as a stream: one, two, zero and four.",
               mark=["pages"], line=[0, 1]),
             B("Zero boxes is a mistake in the data, and eight divided by zero throws an exception.",
               mark=["pages"], line=[1, 5, 6]),
             B("The demo printed eight and four, and then the error. It never divided by four.",
               mark=["press"], line=[3, 4, 5]),
             B("In the code, `onError` is a terminal signal: the last signal of a stream. After an error, no item comes.",
               mark=["press"], notes=[["right", "onError: the last signal", "plain"]]),
         ]},
        {"part": 0, "title": "An error operator replaces the rest of the night",
         "chips": ["`onErrorReturn`, `onErrorResume`, `onErrorMap`", "Something new in place of the error", "The source is at its end"],
         "show": ALL, "set": {"press": {"run": False, "stop": True}},
         "code": {"title": "Output of ErrorsDemo", "lines": [
             "perBox.onErrorReturn(-1)",
             "  -> [8, 4, -1]",
             "perBox.onErrorResume(",
             "    e -> Flux.just(100, 200))",
             "  -> [8, 4, 100, 200]",
             "perBox.onErrorMap(...)",
             "  -> IllegalStateException:",
             "     bad box count"]},
         "beats": [
             B("Monty cannot fix the torn page in the press. He can only put something behind it.",
               mark=["monty"]),
             B("`onErrorReturn` gives one value in place of the error, and then the stream completes.",
               mark=["monty"], line=[0, 1]),
             B("`onErrorResume` gives a backup stream. The demo printed eight, four, one hundred and two hundred.",
               mark=["monty"], line=[2, 3, 4], set={"press": {"run": True, "stop": False}}, move=[["mp", "req", 0]],
               notes=[["right", "a backup: 100, 200", "mint"]]),
             B("`onErrorMap` gives a clearer error, and the stream still fails.",
               mark=["monty"], line=[5, 6, 7]),
             B("No line has a result for the four. Each operator caught the error on its way down, and the source above it was at its end.",
               mark=["pages"], notes=[["left", "no result for the 4", "danger"]]),
         ]},
        {"part": 0, "title": "The type and the place decide what is caught",
         "chips": ["`onErrorReturn(Type.class, value)`", "An operator sees only the errors above it", "A bug caught by mistake"],
         "show": ALL, "set": {"press": {"run": False, "stop": True}},
         "code": {"title": "Measured on the test Mac", "lines": [
             "onErrorReturn(",
             "    IllegalStateException.class, -1)",
             "  // did not catch the",
             "  // ArithmeticException",
             "",
             "onErrorReturn(-1) before the map:",
             "  block() threw ArithmeticException"]},
         "beats": [
             B("Two things decide which errors an operator catches. The first is the type.",
               mark=["monty"]),
             B("An operator for an illegal state exception did not catch the arithmetic exception.",
               mark=["monty"], line=[0, 1, 2, 3]),
             B("So name the type of the failure that you planned for. An operator with no type also catches a null pointer exception from a bug.",
               mark=["monty"], notes=[["left", "name the type", "plain"]]),
             B("The second is the position. An operator sees only the errors of the operators above it.",
               mark=["press"], line=[5, 6]),
             B("For a log line, use `doOnError`. It runs your code, and it passes the same error on.",
               mark=["monty"], notes=[["right", "doOnError: a log line", "plain"]]),
         ]},
        # ---- part 1: skip a bad item in its own Mono
        {"part": 1, "title": "One handler for the night loses the good pages",
         "chips": ["`onErrorResume` on the full stream", "The source ends at the bad line", "5,688 good lines lost"],
         "show": ALL, "set": {"press": {"run": False, "stop": True}},
         "code": {"title": "SkipBadItemsDemo", "lines": [
             "lines.map(line -> loavesInBox(line))",
             "     .onErrorResume(e -> Mono.empty());",
             "",
             "on the stream:  [8, 4]",
             "10,000 lines, on the stream:",
             "  4311 results"]},
         "beats": [
             B("Monty needs all the good pages. His first idea is one handler for the full night.",
               mark=["monty"], line=[0, 1]),
             B("`Mono.empty()` is a publisher that completes with no item. So the error does not arrive at Elena.",
               mark=["elena"], line=[1]),
             B("But the pages after the bad page also do not arrive.", mark=["pages"], line=[3]),
             B("A night job read ten thousand order lines, and line four thousand three hundred twelve asked for zero boxes.",
               mark=["pages"], line=[4, 5]),
             B("The job gave four thousand three hundred eleven results. The error ended the source, so five thousand six hundred eighty-eight good lines never ran.",
               mark=["pages"], line=[5], notes=[["left", "5,688 good lines lost", "danger"]]),
         ]},
        {"part": 1, "title": "Each page gets its own plate",
         "chips": ["`concatMap` with a `Mono` for each line", "Only the bad `Mono` ends", "`onErrorContinue` is not the tool"],
         "show": ALL, "set": {"press": {"run": False, "stop": True}},
         "code": {"title": "SkipBadItemsDemo, the fix", "lines": [
             "lines.concatMap(line ->",
             "    Mono.fromCallable(",
             "            () -> loavesInBox(line))",
             "        .onErrorResume(e -> Mono.empty()))",
             "",
             "  skipping 0: / by zero",
             "for each item:  [8, 4, 2]",
             "10,000 lines:   9999 results"]},
         "beats": [
             B("So Monty gives each page its own plate. When a page tears, he throws away that plate, and the press goes on.",
               mark=["press"], set={"press": {"run": True, "stop": False}},
               move=[["mp", "req", 0], ["mp", "kill", 1400, "back"], ["mp", "req", 2600]]),
             B("In the code, the plate is a small `Mono` for one item. `fromCallable` changes an exception into the error signal of that `Mono`.",
               mark=["press"], line=[1, 2]),
             B("`onErrorResume` replaces the bad `Mono` with an empty one. The outer stream sees no error.",
               mark=["monty"], line=[3]),
             B("`concatMap` subscribes to one inner at a time, in the order of the input. The job gave nine thousand nine hundred ninety-nine results.",
               mark=["pages"], line=[0, 6, 7], notes=[["right", "9999 results of 10,000", "mint"]]),
             B("Monty writes the bad page on a list, for a person in the morning.", mark=["monty"], line=[5]),
             B("Reactor also has `onErrorContinue`. Do not use it here: it works only on some operators above it.",
               mark=["monty"], notes=[["left", "not onErrorContinue", "danger"]]),
         ]},
        # ---- part 2: retry subscribes again
        {"part": 2, "title": "The paper roll is empty, and the store is busy",
         "flat": {"svg": RETRY},
         "chips": ["`retry(2)`", "Two retries, three calls", "Three calls in one millisecond"],
         "show": ALL, "set": EMPTY,
         "code": {"title": "Output of RetryDemo", "lines": [
             "1. retry(2) on a mill that is down",
             "  [  0 ms] call 1 to the mill",
             "  [  0 ms] call 2 to the mill",
             "  [  0 ms] call 3 to the mill",
             "  -> java.lang.IllegalStateException:",
             "     mill down"]},
         "beats": [
             B("The pages come out. Then the paper roll is empty, and the press stops.",
               mark=["press"], n=0),
             B("Monty calls the paper store in the next town. A machine answers: we are busy, try again.",
               mark=["store"], set={"monty": {"talk": True}}, move=[["ms", "ping", 0], ["ms", "kill", 1400, "back"]], n=0),
             B("In the code, the store is a service on a different computer. Sometimes it is busy, and the same order works one minute later.",
               mark=["store"], n=0, hi=["p:mill"]),
             B("In the lesson, the service is a flour mill. `retry` subscribes to the source again after an error.",
               mark=["monty"], line=[0], n=4, hi=["m2", "m3"]),
             B("`retry(2)` means two retries, so three calls. All three calls came in the first millisecond, and then the error went to the caller.",
               mark=["store"], line=[1, 2, 3, 4, 5], notes=[["left", "3 calls in the first ms", "danger"]], n=8, hi=["m1", "m3", "m5", "m7"]),
         ]},
        {"part": 2, "title": "Monty tries again, and hears the same message",
         "chips": ["`retry(3)` on an eager client", "One stored answer", "`Mono.defer` makes a new call"],
         "show": ALL, "set": EMPTY,
         "code": {"title": "Output of RetryDemo", "lines": [
             "eagerClient().retry(3)",
             "  call 1 to the mill",
             "  -> mill busy, after 4 subscriptions",
             "",
             "Mono.defer(() -> eagerClient())",
             "    .retry(3)",
             "  call 1, call 2, call 3 to the mill",
             "  -> CONFIRMED, after 3 subscriptions"]},
         "beats": [
             B("Monty tries again, and again, and again. But he only plays the recorded message, and he never dials the number.",
               mark=["monty"], move=[["ms", "ping", 0], ["ms", "ping", 1000]]),
             B("In the code, many clients do the work when you call the method. Such a client returns a `Mono` that holds the answer.",
               mark=["monty"], line=[0]),
             B("Four subscriptions made one call to the mill. Each retry got the same stored error.",
               mark=["store"], line=[1, 2], notes=[["left", "4 tries, 1 call", "danger"]]),
             B("`Mono.defer` runs the method again for each subscription. So the third call got a yes.",
               mark=["store"], line=[4, 5, 6, 7], move=[["ms", "ping", 0], ["ms", "ping", 900], ["ms", "ping", 1800], ["ms", "req", 2700, "back"]],
               notes=[["right", "defer: call 3 is CONFIRMED", "mint"]]),
             B("So make the call lazy before you retry it.", mark=["monty"]),
         ]},
        {"part": 2, "title": "A retried stream starts again from the first item",
         "chips": ["`retry(1)` on a `Flux`", "The first items come two times", "Every caller calls at once"],
         "show": ALL, "set": EMPTY,
         "code": {"title": "Output of RetryDemo", "lines": [
             "4. an oven fails after two loaves",
             "   retry(1)",
             "  -> [rye-1, rye-2, rye-1, rye-2, rye-3]"]},
         "beats": [
             B("A retry does not continue a failed run. It starts again from the first item.",
               mark=["monty"]),
             B("In the demo, an oven failed after two loaves. With `retry(1)`, the subscriber got the first two loaves two times.",
               mark=["elena"], line=[0, 1, 2], notes=[["left", "rye-1, rye-2: two times", "danger"]]),
             B("And one more problem stays. Every printing house in the country calls the store in the same second.",
               mark=["store"], move=[["ms", "ping", 0], ["ms", "ping", 200], ["ms", "ping", 400]]),
             B("The store cannot breathe, and every call gets a busy answer.", mark=["store"]),
         ]},
        # ---- part 3: backoff
        {"part": 3, "title": "A longer wait before each new call",
         "chips": ["`retryWhen(Retry.backoff(3, 50 ms))`", "Each wait two times as long", "The retries end with an error"],
         "show": ALL, "set": EMPTY,
         "code": {"title": "Output of BackoffDemo", "lines": [
             "2. the mill is busy each time",
             "  [  0 ms] call 1 to the mill",
             "  [ 55 ms] call 2 to the mill",
             "  [164 ms] call 3 to the mill",
             "  [375 ms] call 4 to the mill",
             "  -> RetryExhaustedException:",
             "     Retries exhausted: 3/3",
             "     cause: mill busy"]},
         "beats": [
             B("So Monty waits before he calls again. After each busy answer, he waits two times as long.",
               mark=["monty"], move=[["ms", "ping", 0], ["ms", "ping", 900], ["ms", "ping", 2600]],
               notes=[["left", "waits of 50, 100, 200 ms", "plain"]]),
             B("In the code, this is `retryWhen` with `Retry.backoff`. The name of the pattern is exponential backoff.",
               mark=["monty"]),
             B("The demo used three retries and a first wait of fifty milliseconds. Three retries means four calls.",
               mark=["store"], line=[1, 2, 3, 4]),
             B("The waits were fifty-five, one hundred nine and two hundred eleven milliseconds. The timers were late on a computer with load.",
               mark=["store"], line=[2, 3, 4]),
             B("At the end, the subscriber gets a retry exhausted exception. Its cause is the last error of the mill.",
               mark=["elena"], line=[5, 6, 7], notes=[["right", "Exceptions.isRetryExhausted(e)", "plain"]]),
         ]},
        {"part": 3, "title": "Retry only a busy answer, with a random part",
         "chips": ["`.filter(...)` and jitter", "A no stays a no", "All callers wait the same time"],
         "show": ALL, "set": EMPTY,
         "code": {"title": "BackoffDemo", "lines": [
             "Mono.defer(() -> mill.order(id))",
             "  .retryWhen(Retry.backoff(3,",
             "        Duration.ofMillis(100))",
             "    .filter(e -> e instanceof",
             "        MillBusyException));",
             "",
             "3. refused: 1 call,",
             "   OrderRefused: no rye flour"]},
         "beats": [
             B("When the store says: we have no such paper, Monty stops. A new call does not change a clear no.",
               mark=["store"], move=[["ms", "ping", 0], ["ms", "kill", 900, "back"]], notes=[["left", "a refusal: 1 call", "plain"]]),
             B("In the code, the filter decides which errors get a retry. The mill refused the order, so the demo made one call.",
               mark=["monty"], line=[3, 4, 6, 7]),
             B("Each wait also gets a small random part, called jitter. If not, all the printing houses wait, and then they call together again.",
               mark=["store"], notes=[["right", "jitter: at most 50% of the wait", "mint"]]),
             B("The default jitter is at most half of the wait. In fifteen runs, the first wait was fifty-seven to seventy-nine milliseconds.",
               mark=["store"]),
             B("Keep the jitter in production. Use `.jitter(0)` only in a test that checks times.",
               mark=["monty"], line=[1, 2]),
             B("On the last try, Monty hears nothing. No yes, no busy, only music.",
               mark=["monty"], set={"store": {"shut": True}}),
         ]},
        # ---- part 4: timeout
        {"part": 4, "title": "Only music on the line, and nothing ends",
         "chips": ["A call with no timeout", "Silence sends no signal", "A wait with no end"],
         "show": CLK, "set": dict(EMPTY, store={"shut": True}),
         "beats": [
             B("The music plays and plays. Elena looks at the clock, and Monty waits.",
               mark=["elena", "clock"], set={"monty": {"talk": True}}, move=[["ms", "ping", 0]]),
             B("In the code, a retry starts after an error. Silence is no error, so no retry starts.",
               mark=["store"], notes=[["left", "silence: no error, no retry", "danger"]]),
             B("A test run had a call that never answers, with a `retryWhen` and no timeout. After three seconds, the program still waited for call one.",
               mark=["monty"], notes=[["right", "after 3 s: still in call 1", "danger"]]),
             B("Silence is the worst failure, because nothing tells you about it.", mark=["store"]),
         ]},
        {"part": 4, "title": "A timeout changes the silence into an error",
         "flat": {"svg": TIMEOUT},
         "chips": ["`timeout(Duration.ofMillis(100))`", "Cancel the call, send an error", "Stopped is not refused"],
         "show": CLK, "set": dict(EMPTY, store={"shut": True}),
         "code": {"title": "Output of TimeoutDemo", "lines": [
             "1. no timeout",
             "  [305 ms] price of flour: 0.92",
             "2. timeout(100 ms)",
             "  [107 ms] slow call cancelled",
             "  [113 ms] TimeoutException",
             "3. timeout(100 ms) with a fallback",
             "  [106 ms] slow call cancelled",
             "  [110 ms] price of the day before: 0.90"]},
         "beats": [
             B("So Monty sets a limit for the wait. When the clock rings, he puts the telephone down, and the silence becomes an error.",
               mark=["clock"], set={"clock": {"ringing": True}, "monty": {"talk": False}}, move=[["cm", "kill", 0], ["ms", "kill", 900, "back"]],
               notes=[["left", "timeout: the wait ends", "mint"]], n=2, hi=["m1"]),
             B("In the code, this is `timeout`. If no item arrives in the given time, it cancels the call and sends a timeout exception.",
               mark=["monty"], line=[2, 3, 4], n=4, hi=["m2", "m3"]),
             B("A price service answered after three hundred five milliseconds. With a timeout of one hundred, the call was cancelled after one hundred seven.",
               mark=["store"], line=[1, 3], n=4, hi=["m2"]),
             B("With `onErrorResume` for the timeout exception, the demo gave the price of the day before.",
               mark=["monty"], line=[5, 6, 7], n=4),
             B("For a `Mono`, the time starts at the subscription. For a `Flux`, it starts again after each item.",
               mark=["clock"], n=4, hi=["m0"]),
             B("But Monty stopped the wait, and the store did not say no. So each call gives the same order number, and the store sends one roll.",
               mark=["store"], notes=[["right", "the same order number", "plain"]], n=4),
         ]},
        # ---- part 5: the place of the timeout
        {"part": 5, "title": "One limit for the full night allows one call",
         "chips": ["`timeout` below or above `retryWhen`", "The full call, or each attempt", "One silent call uses all"],
         "show": CLK, "set": dict(EMPTY, store={"shut": True}),
         "code": {"title": "Output of BudgetDemo", "lines": [
             "1. one timeout below retryWhen",
             "  [  0 ms] call 1 to the mill",
             "  [511 ms] -> TimeoutException",
             "           (calls to the mill: 1)",
             "2. one timeout above retryWhen",
             "  [  0 ms] call 1 to the mill",
             "  [168 ms] call 2 to the mill",
             "  [171 ms] -> CONFIRMED (calls: 2)"]},
         "beats": [
             B("How many calls fit before the van must go? Monty first sets only one limit, for the full night.",
               mark=["clock"]),
             B("The first silent call takes all of it, and no second call starts.",
               mark=["monty"], line=[0, 1, 2, 3], notes=[["left", "one limit of 500 ms: 1 call", "danger"]]),
             B("In the code, a `timeout` below `retryWhen` limits the full call. Here, five hundred milliseconds went to call one.",
               mark=["clock"], line=[2, 3]),
         ]},
        {"part": 5, "title": "A limit for each call lets a second call start",
         "flat": {"svg": EACH},
         "chips": ["`timeout` above `retryWhen`", "Each attempt has its limit", "A timeout is one more error"],
         "show": CLK, "set": dict(EMPTY, store={"shut": True}),
         "code": {"title": "Output of BudgetDemo", "lines": [
             "1. one timeout below retryWhen",
             "  [  0 ms] call 1 to the mill",
             "  [511 ms] -> TimeoutException",
             "           (calls to the mill: 1)",
             "2. one timeout above retryWhen",
             "  [  0 ms] call 1 to the mill",
             "  [168 ms] call 2 to the mill",
             "  [171 ms] -> CONFIRMED (calls: 2)"]},
         "beats": [
             B("A `timeout` above `retryWhen` limits each attempt. Its timeout exception goes to `retryWhen` as one more error.",
               mark=["monty"], line=[4, 5, 6], n=4, hi=["m2", "m3"]),
             B("So the second call started after one hundred sixty-eight milliseconds, and it got the answer.",
               mark=["store"], line=[6, 7], set={"store": {"shut": False}}, move=[["ms", "ping", 0], ["ms", "req", 1000, "back"]],
               notes=[["right", "a limit for each: 2 calls, a yes", "mint"]], n=8, hi=["m5", "m6", "m7"]),
         ]},
        {"part": 5, "title": "Two limits, and an honest answer at the end",
         "chips": ["A timeout above and below", "Each attempt, and the full call", "No answer: PENDING"],
         "show": CLK, "set": EMPTY,
         "code": {"title": "The policy for a flour order", "lines": [
             "Mono.defer(() -> mill.order(id))",
             "  .timeout(Duration.ofMillis(500))",
             "  .retryWhen(Retry.backoff(3, ofMillis(100))",
             "    .filter(e -> isBusy(e) || isTimeout(e)))",
             "  .onErrorResume(",
             "      Exceptions::isRetryExhausted,",
             "      e -> Mono.just(\"PENDING:\" + id));"]},
         "beats": [
             B("So Monty sets two limits: a short one for each call, and a long one for all the calls together.",
               mark=["clock", "monty"], notes=[["left", "two limits", "mint"]]),
             B("With the two timeouts and a store that never answers, three calls and two waits fit in five hundred milliseconds.",
               mark=["store"], set={"store": {"shut": True}}),
             B("And if no call gets an answer, be honest: the result is not known yet. The store possibly got one of the calls.",
               mark=["store"], line=[4, 5, 6], notes=[["right", "no answer: not known", "plain"]]),
             B("The full policy gives pending for that case. It catches only the retry exhausted exception, and a refusal goes to the caller with no change.",
               mark=["monty"], line=[0, 1, 2, 3, 4, 5, 6]),
             B("On the test Mac, the policy gave pending after four calls to a mill that was busy each time.",
               mark=["store"], line=[6], notes=[["right", "PENDING:flour-2 after 4 calls", "plain"]]),
         ]},
        {"part": 5, "title": "The press runs, and Elena drives",
         "chips": ["defer, timeout, backoff, filter", "Each error handled in its place", "Silence, and a retry with no wait"],
         "show": ALL,
         "beats": [
             B("This night, the second call gets a yes, and a new roll arrives. The press runs.",
               mark=["press"], set={"press": {"run": True, "roll": True}}, move=[["ms", "req", 0, "back"], ["mp", "req", 1300]]),
             B("Elena drives, the families read, and the children stay at home.",
               mark=["elena"], move=[["me", "req", 0]]),
             B("In your code, look for each call that can stay silent for ever.",
               mark=["store"], notes=[["left", "a call with no timeout?", "sand"]]),
             B("And look for each `retry` with no `Mono.defer` and no wait.",
               mark=["monty"], notes=[["right", "a retry with no defer?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/rx-05.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
