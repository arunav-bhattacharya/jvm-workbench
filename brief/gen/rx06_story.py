#!/usr/bin/env python3
"""The story video of rx-06, "Schedulers: publishOn, subscribeOn and blocking calls": writes content/story/rx-06.json
(rules: brief/STORY.md).

The plan:
- The place: your travel agency, in the evening. Zack's school football team plays the final tomorrow in a city far
  away, and the team has no beds.
- The people: Zack (the coach, with his team: the caller) and Cathy (the clerk who takes the order: the thread that
  calls subscribe). The front desks and the back room are the two teams of helpers.
- The stake: beds for the full team before the last cheap beds are gone, and a timer that must ring in time.
- The steps of the idea: with no scheduler, each step runs on the thread of the last signal; publishOn moves the
  steps below it, and subscribeOn moves the source; parallel for a calculation, boundedElastic for a wait; a blocking
  call needs subscribeOn on its own Mono; block() in a chain is refused on parallel; virtual threads with one
  property and the same limit (the six parts of the lesson, in order).
- The first fix that fails: the calls go to the front desks (parallel), and the timer is late; one form for all
  hotels (one subscribeOn on the outer Flux); a clerk who waits for the price (block in a step); more helpers with
  the old door limit (virtual threads, limit 120).
- The turn: the back room for each wait; a small form for each hotel (subscribeOn on each inner Mono) with a limit;
  flatMap in place of block; a larger limit, set by the hotels.
- Sequence diagrams: the thread of each signal with publishOn, and with subscribeOn on the last line.
- The real thing: ThreadTourDemo, PublishSubscribeDemo, SchedulersDemo, BlockingCallDemo, BlockInParallelDemo and
  CapDemo in code panels, with the output of the test Mac.
- The cost or the limit: subscribeOn does not move a source with its own thread; the check of block() does not see
  Thread.sleep or Mono.just; block() on boundedElastic still holds a thread; the other side decides the limit.
- The return: the team sleeps and plays. In your code, look for each blocking call, and ask on which thread it
  waits.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

# PublishSubscribeDemo, run 1: the subscription and the source stay on main; publishOn moves the item to single-1
PUBLISH = seq(["doOnNext (after)", "publishOn", "range"], [
    {"from": "doOnNext (after)", "to": "publishOn", "label": "subscribe: main"},
    {"from": "publishOn", "to": "range", "label": "subscribe: main"},
    {"from": "range", "to": "publishOn", "label": "onNext(1): main", "kind": "async"},
    {"from": "publishOn", "to": "publishOn", "label": "into the queue"},
    {"from": "publishOn", "to": "doOnNext (after)", "label": "onNext(1): single-1", "kind": "async"},
], label="A sequence diagram: publishOn takes the item on main and gives it to the step below on single-1")

# PublishSubscribeDemo, run 2: subscribeOn on the last line moves the trip up, so the source runs on boundedElastic-1
SUBSCRIBE = seq(["subscribeOn", "publishOn", "range"], [
    {"from": "subscribeOn", "to": "subscribeOn", "label": "subscribe: main"},
    {"from": "subscribeOn", "to": "publishOn", "label": "subscribe: boundedElastic-1"},
    {"from": "publishOn", "to": "range", "label": "subscribe: boundedElastic-1"},
    {"from": "range", "to": "publishOn", "label": "onNext(1): boundedElastic-1", "kind": "async"},
    {"from": "publishOn", "to": "subscribeOn", "label": "onNext(1): single-1", "kind": "async"},
], label="A sequence diagram: subscribeOn moves the subscription up to boundedElastic-1; publishOn moves the item to single-1")
ST = json.loads((ROOT / "content/lessons/rx-06.json").read_text())["stage"]

SAY = {"block()": "block", "subscribe()": "subscribe", "Schedulers.parallel()": "schedulers parallel",
       "Schedulers.boundedElastic()": "schedulers bounded elastic", "Schedulers.single()": "schedulers single",
       "Thread.sleep": "thread sleep", "Mono.just": "mono just", "flatMap(..., 20)": "flat map with a limit of twenty"}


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
LINKS = dict(ST["links"])
ALL = ["zack", "cathy", "desks", "room", "timer"]

STORY = {
    "slug": "rx-06", "lesson": "rx-06", "section": 0,
    "title": "Beds for the team: which thread does the work in a Reactor chain",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": ST["slots"], "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: no scheduler
        {"part": 0, "title": "Zack needs beds for his team tonight",
         "chips": ["An order at a travel agency", "Cathy does each step", "No beds before the final"],
         "show": ALL,
         "beats": [
             B("Zack has a school football team, and tomorrow is the final. It is in a city far away, and the team has no beds.",
               mark=["zack"]),
             B("He runs into your travel agency, and Cathy takes the order. She finds the hotels, she counts, and she writes.",
               mark=["cathy"], move=[["zc", "req", 0]]),
             B("Your agency also has three front desks, a back room with telephones, and a timer.",
               mark=["desks", "room", "timer"]),
             B("Who does each step of the order? And who waits on the telephone?", mark=["cathy"]),
         ]},
        {"part": 0, "title": "With no scheduler, Cathy does every step",
         "chips": ["`Flux.range(1, 2).map(...)`", "Every step on `main`", "One item at a time"],
         "show": ALL,
         "code": {"title": "Output of ThreadTourDemo", "lines": [
             "1. no scheduler anywhere",
             "  source emits 1             on main",
             "  subscriber gets 10         on main",
             "  source emits 2             on main",
             "  subscriber gets 20         on main"]},
         "beats": [
             B("With no plan for helpers, Cathy does every step herself, one order line at a time.",
               mark=["cathy"], notes=[["left", "Cathy does every step", "plain"]]),
             B("In the code, a thread is a path of work in a program. It runs one piece of code at a time.",
               mark=["cathy"], notes=[["right", "Cathy is a thread", "sand"]]),
             B("A chain has no threads of its own. With no scheduler, each step runs on the thread that called `subscribe()`.",
               mark=["cathy"], line=[0]),
             B("The demo prints the thread of each step. Each step ran on `main`, one item at a time.",
               mark=["cathy"], line=[1, 2, 3, 4]),
             B("The `subscribe` call returned after the last item.", mark=["zack"], line=[4]),
         ]},
        {"part": 0, "title": "After the timer rings, a front desk continues",
         "chips": ["`Mono.delay(Duration.ofMillis(10))`", "The thread of the last signal", "A thread that nobody named"],
         "show": ALL,
         "code": {"title": "Output of ThreadTourDemo", "lines": [
             "2. after a timer (Mono.delay)",
             "  timer fires                on parallel-1",
             "  map after the timer        on parallel-1",
             "3. flatMap over three timers",
             "  downstream gets 1          on parallel-2",
             "  downstream gets 2          on parallel-3",
             "  downstream gets 3          on parallel-4"]},
         "beats": [
             B("But when the timer rings, a person at a front desk does the next steps.",
               mark=["timer", "desks"], set={"timer": {"ringing": True}}, move=[["tc", "req", 0], ["cd", "req", 1000]]),
             B("In the code, a timer sends its signal later, on a thread of Reactor. `Mono.delay`, `timeout` and the waits of a backoff are timers.",
               mark=["timer"], line=[0, 1]),
             B("The timer sent its item on parallel one, and the map below it ran on that thread too. No line of the chain names a thread.",
               mark=["desks"], line=[1, 2], notes=[["left", "after a timer: parallel-1", "plain"]]),
             B("A `flatMap` over three timers got its three items on three threads, but one at a time.",
               mark=["desks"], line=[3, 4, 5, 6]),
             B("So the thread of a step is the thread of the last signal. Can Cathy decide who does the work?",
               mark=["cathy"], notes=[["right", "the thread of the last signal", "sand"]]),
         ]},
        # ---- part 1: publishOn and subscribeOn
        {"part": 1, "title": "publishOn hands the next steps to a new team",
         "flat": {"svg": PUBLISH},
         "chips": ["`publishOn(Schedulers.single())`", "The steps below it move", "The steps above stay"],
         "show": ALL,
         "code": {"title": "PublishSubscribeDemo", "lines": [
             "Flux.range(1, 1)",
             "  .doOnNext(i -> where(\"source\"))",
             "  .publishOn(Schedulers.single())",
             "  .doOnNext(i -> where(\"after publishOn\"))",
             "",
             "1. publishOn(single) in the middle",
             "  source                 on main",
             "  after publishOn        on single-1"]},
         "beats": [
             B("She can, with two lines on the order form. A scheduler is an object that gives threads to a chain.",
               mark=["cathy"], notes=[["left", "a scheduler gives threads", "sand"]], n=0),
             B("`publishOn` says: from here on, a different team does the work. Cathy finds the hotels, and the front desks count the price.",
               mark=["desks"], line=[2], move=[["cd", "req", 0]], n=3, hi=["p:publishOn"]),
             B("In the code, `publishOn` puts each item in a queue. A thread of the scheduler carries it to the steps below.",
               mark=["desks"], line=[2, 3], n=5, hi=["m3", "m4"]),
             B("The steps above it do not change. The source ran on `main`, and the step after `publishOn` ran on single one.",
               mark=["cathy"], line=[6, 7], notes=[["right", "publishOn: the steps below", "plain"]], n=5, hi=["m2", "m4"]),
         ]},
        {"part": 1, "title": "subscribeOn decides who starts the work",
         "flat": {"svg": SUBSCRIBE},
         "chips": ["`subscribeOn(Schedulers.boundedElastic())`", "The source moves", "Two calls, or a timer source"],
         "show": ALL,
         "code": {"title": "PublishSubscribeDemo", "lines": [
             "  .publishOn(Schedulers.single())",
             "  .doOnNext(i -> where(\"after publishOn\"))",
             "  .subscribeOn(Schedulers.boundedElastic())",
             "",
             "2. subscribeOn written last",
             "  source         on boundedElastic-1",
             "  after publishOn        on single-1"]},
         "beats": [
             B("`subscribeOn` says who starts the work. It can stand on the last line of the form, and it still moves the start.",
               mark=["room"], set={"room": {"calls": 1}}, move=[["cr", "req", 0]], notes=[["left", "subscribeOn: the source", "plain"]], n=2, hi=["m1"]),
             B("In the code, a subscription goes up the chain, from the subscriber to the source. `subscribeOn` moves that trip to a thread of the scheduler.",
               mark=["room"], line=[2], n=3, hi=["m1", "m2"]),
             B("So the source ran on bounded elastic one, although `subscribeOn` is the last line. Below `publishOn`, the item was on single one again.",
               mark=["room"], line=[4, 5, 6], n=5, hi=["m3", "m4"]),
             B("If a form has two of them, the one nearest to the source wins.", mark=["cathy"],
               notes=[["right", "two subscribeOn: nearest wins", "danger"]], n=5),
             B("And a source with its own thread does not move. A `Mono.delay` with `subscribeOn` still sent its item on parallel one.",
               mark=["timer"], n=5),
             B("So write `subscribeOn` one time, on the line after the source. Now the old hotels: they answer only by telephone.",
               mark=["cathy"], n=5),
         ]},
        # ---- part 2: pick the scheduler by the work
        {"part": 2, "title": "The front desks hold telephones, and nobody counts",
         "chips": ["24 blocking calls on `parallel`", "12 threads for 12 cores", "Calls wait for a free thread"],
         "show": ALL,
         "code": {"title": "Output of SchedulersDemo", "lines": [
             "1. the sizes (12 cores)",
             "  parallel         12 threads",
             "  boundedElastic   at most 120 threads,",
             "                   then a queue of 100000",
             "2. 24 blocking calls of 100 ms",
             "  parallel         252 ms on 12 threads",
             "  boundedElastic   109 ms on 24 threads"]},
         "beats": [
             B("Cathy gives the calls to the front desks. Everybody there holds a telephone, and nobody calculates.",
               mark=["desks"], set={"desks": {"phone": True}}, move=[["cd", "req", 0]]),
             B("In the code, a blocking call holds its thread until the answer arrives. Thread sleep and an old database driver are examples.",
               mark=["desks"], notes=[["left", "a blocking call holds its thread", "plain"]]),
             B("The front desks are `Schedulers.parallel()`: one thread for each core. On the test Mac, that is twelve threads.",
               mark=["desks"], line=[0, 1]),
             B("The back room is `Schedulers.boundedElastic()`. It makes threads when it needs them, up to one hundred twenty.",
               mark=["room"], line=[2, 3]),
             B("Twenty-four calls of one hundred milliseconds took two hundred fifty-two milliseconds on the front desks. In the back room, they took one hundred nine.",
               mark=["room"], line=[5, 6], set={"room": {"calls": 4}}, notes=[["right", "back room: 109 ms", "mint"]]),
         ]},
        {"part": 2, "title": "The timer rings, and no hand is free",
         "chips": ["A timer of 10 ms", "`parallel` is blocked", "Every timeout of the program is late"],
         "show": ALL, "set": {"desks": {"phone": True}},
         "code": {"title": "Output of SchedulersDemo", "lines": [
             "3. a timer of 10 ms",
             "  parallel is free:",
             "    the timer came after  13 ms",
             "  parallel is blocked:",
             "    the timer came after 183 ms"]},
         "beats": [
             B("Then the timer rings, and no hand is free. It told them that the last cheap beds go now.",
               mark=["timer"], set={"timer": {"ringing": True}}, move=[["tc", "kill", 0]],
               notes=[["left", "a 10 ms timer came at 183 ms", "danger"]]),
             B("In the code, Reactor runs its timers on `parallel`. Each of its twelve threads was in a blocking call of two hundred milliseconds.",
               mark=["desks"], line=[3]),
             B("The timer of ten milliseconds came after thirteen milliseconds when `parallel` was free. When it was blocked, it came after one hundred eighty-three.",
               mark=["timer"], line=[1, 2, 3, 4]),
             B("In that time, each timeout and each wait of a backoff is late too. So never block a thread of `parallel`.",
               mark=["desks"], notes=[["right", "never block parallel", "danger"]]),
             B("Use `parallel` for work that thinks, and `boundedElastic` for work that waits. `Schedulers.single()` has one thread, for small work in order.",
               mark=["room"], set={"desks": {"phone": False}, "timer": {"ringing": False}, "room": {"calls": 4}}, move=[["cr", "req", 0]]),
         ]},
        # ---- part 3: subscribeOn on each inner Mono
        {"part": 3, "title": "One form for all hotels, and one helper calls",
         "chips": ["One `subscribeOn` on the outer `Flux`", "All calls on one thread", "8 calls in 845 ms"],
         "show": ALL,
         "code": {"title": "BlockingCallDemo, run 2", "lines": [
             "Flux.fromIterable(shops)",
             "  .flatMap(s -> Mono.fromCallable(",
             "        () -> loavesLeft(s)))",
             "  .subscribeOn(Schedulers.boundedElastic());",
             "",
             "1. no scheduler: 882 ms on 1 thread, main",
             "2. outer Flux:   845 ms on 1 thread,",
             "     boundedElastic-1"]},
         "beats": [
             B("So all the calls go to the back room, with one large form for all the hotels.",
               mark=["cathy"], move=[["cr", "req", 0]]),
             B("One helper takes the form. He calls the first hotel, waits, calls the second one, and waits again.",
               mark=["room"], set={"room": {"calls": 1}}, notes=[["left", "one for all: 8 calls in 845 ms", "danger"]]),
             B("The other helpers drink tea, and Zack looks at the clock. It is as slow as before.",
               mark=["zack"]),
             B("The lesson uses a bakery with an old stock database. Each call holds its thread for about one hundred milliseconds, and the program asks for eight shops.",
               mark=["room"], line=[0, 1, 2]),
             B("With one `subscribeOn` on the outer `Flux`, eight calls took eight hundred forty-five milliseconds on one thread. With no scheduler, they took eight hundred eighty-two.",
               mark=["room"], line=[3, 5, 6, 7]),
             B("The cause: `flatMap` subscribes to each inner `Mono` on its own thread, and `fromCallable` does the call in that subscription.",
               mark=["cathy"], line=[1, 2]),
         ]},
        {"part": 3, "title": "A small form for each hotel, and a limit",
         "chips": ["`subscribeOn` on each inner `Mono`", "One helper for each call", "A limit from the database"],
         "show": ALL,
         "code": {"title": "BlockingCallDemo, run 3", "lines": [
             "Mono<Integer> loavesLeft(String shop) {",
             "  return Mono.fromCallable(",
             "        () -> stock.loavesLeft(shop))",
             "    .subscribeOn(",
             "        Schedulers.boundedElastic());",
             "}",
             "",
             "3. each call: 117 ms on 8 threads"]},
         "beats": [
             B("So Cathy writes a small form for each hotel. Now each call has its own helper.",
               mark=["cathy", "room"], set={"room": {"calls": 4}},
               move=[["cr", "req", 0], ["cr", "req", 500], ["cr", "req", 1000], ["cr", "req", 1500]],
               notes=[["right", "one for each: 8 calls in 117 ms", "mint"]]),
             B("In the code, wrap each blocking call in `Mono.fromCallable`, and put `subscribeOn(Schedulers.boundedElastic())` on that `Mono`.",
               voice="In the code, wrap each blocking call in mono from callable, and put subscribe on bounded elastic on that mono.",
               mark=["room"], line=[1, 2, 3, 4]),
             B("`fromCallable` makes the call lazy, and `subscribeOn` gives each subscription to a thread that can wait.",
               mark=["room"], line=[1, 3]),
             B("The eight calls took one hundred seventeen milliseconds on eight threads: the time of one call.",
               mark=["zack"], line=[7]),
             B("And a hotel has few lines, so set a limit. For a database with twenty connections, write `flatMap(..., 20)`.",
               mark=["room"], notes=[["left", "flatMap(..., 20)", "plain"]]),
         ]},
        # ---- part 4: block() in a chain
        {"part": 4, "title": "A front desk waits for the price, and is refused",
         "chips": ["`block()` inside `map`", "`parallel` refuses to block", "An exception in the chain"],
         "show": ALL, "set": {"room": {"calls": 1}},
         "code": {"title": "BlockInParallelDemo", "lines": [
             "loaves.map(n -> worth(n,",
             "    pricePerLoaf().block()));",
             "",
             "1. block() inside map:",
             "  block()/blockFirst()/blockLast()",
             "  are blocking, which is not",
             "  supported in thread parallel-1"]},
         "beats": [
             B("A front desk has the number of beds. Now the clerk wants to wait there for the price.",
               mark=["desks"]),
             B("In the code, that is `block()` in a step of the chain. On a front desk, Reactor refuses it with an exception.",
               mark=["desks"], line=[0, 1], move=[["cd", "kill", 0, "back"]], notes=[["left", "block() on parallel: an exception", "danger"]]),
             B("In the demo, the count of loaves arrives from a timer, so the steps below it run on a thread of `parallel`.",
               mark=["timer"], line=[0]),
             B("Reactor marks the threads of `parallel` and `single` as threads that must not block. `block()` checks that mark.",
               mark=["desks"], line=[3, 4, 5, 6]),
         ]},
        {"part": 4, "title": "flatMap continues when the price arrives",
         "chips": ["`flatMap(n -> pricePerLoaf().map(...))`", "No wait in the chain", "Two holes in the check"],
         "show": ALL, "set": {"room": {"calls": 1}},
         "code": {"title": "Output of BlockInParallelDemo", "lines": [
             "loaves.flatMap(n -> pricePerLoaf()",
             "    .map(p -> worth(n, p)));",
             "",
             "2. flatMap instead:     250.00",
             "3. Mono.just(..).block() inside map:",
             "   250.00 (a shortcut, not a permission)",
             "4. block() after publishOn(boundedElastic):",
             "   250.00"]},
         "beats": [
             B("`flatMap` is the polite way. The clerk puts the paper down, and he takes it again when the price arrives.",
               mark=["desks"], line=[0, 1], move=[["cr", "back", 0, "back"], ["cd", "back", 1200]],
               notes=[["right", "flatMap: the result, no block", "mint"]]),
             B("`flatMap` subscribes to the price and continues when it arrives: one hundred loaves at two fifty gave two hundred fifty.",
               mark=["desks"], line=[3]),
             B("The check has two holes. `block()` on a `Mono.just` returns the stored value and does no check.",
               mark=["desks"], line=[4, 5]),
             B("And Reactor checks only its own methods. A thread sleep on a front desk gave no exception.",
               mark=["room"], notes=[["left", "Thread.sleep: no exception", "danger"]]),
             B("`block()` is permitted on a thread of `boundedElastic`, but it still holds a thread. Keep it for `main`, a test, or the edge of reactive code.",
               mark=["room"], line=[6, 7]),
         ]},
        # ---- part 5: virtual threads
        {"part": 5, "title": "Helpers that cost almost nothing, and the old door",
         "chips": ["`defaultBoundedElasticOnVirtualThreads`", "1,000 virtual threads", "Still 120 at one time"],
         "show": ALL, "set": {"room": {"calls": 4}},
         "code": {"title": "Output of CapDemo", "lines": [
             "a limit of 120, virtual threads: false",
             "1000 calls in 1029 ms, at most 120",
             "  at one time, on 120 threads",
             "",
             "a limit of 120, virtual threads: true",
             "1000 calls in 1032 ms, at most 120",
             "  at one time, on 1000 threads",
             "  loomBoundedElastic-477, virtual=true"]},
         "beats": [
             B("Zack has his price. Then the phone rings: all the school teams need beds.",
               mark=["zack"]),
             B("So Cathy wants more helpers, and she gets a new kind that costs almost nothing. In the code, they are virtual threads.",
               mark=["room"], set={"room": {"light": True}}, move=[["cr", "req", 0]]),
             B("A virtual thread is a light thread of the JDK. When it blocks, it holds no thread of the operating system.",
               mark=["room"], notes=[["left", "a virtual thread: light", "sand"]]),
             B("One property switches them on, from JDK twenty-one. The demo made one thousand blocking calls of one hundred milliseconds.",
               mark=["room"], line=[4]),
             B("Each call got a new virtual thread. But only one hundred twenty calls ran at one time, and the time did not change.",
               mark=["zack"], line=[5, 6, 7], notes=[["right", "120 at one time: 1032 ms", "danger"]]),
         ]},
        {"part": 5, "title": "The hotels decide how large the door is",
         "chips": ["`defaultBoundedElasticSize`", "A limit of 1,000", "The other side decides"],
         "show": ALL, "set": {"room": {"calls": 4, "light": True}},
         "code": {"title": "Output of CapDemo", "lines": [
             "-Dreactor.schedulers.",
             "  defaultBoundedElasticSize=1000",
             "",
             "a limit of 1000, virtual threads: true",
             "1000 calls in 186 ms, at most 1000",
             "  at one time, on 1000 threads"]},
         "beats": [
             B("The door of the back room still has the old limit: ten for each core. Cathy must make that one larger too.",
               mark=["room"], line=[0, 1]),
             B("With a limit of one thousand, the one thousand calls took one hundred eighty-six milliseconds.",
               mark=["room"], line=[3, 4, 5], notes=[["right", "1,000 at one time: 186 ms", "mint"]]),
             B("But the hotels decide how large it is. A database with twenty connections cannot answer one thousand calls at one time.",
               mark=["cathy"], notes=[["left", "the other side decides", "plain"]]),
             B("And the shape of the chain does not change. With one outer `subscribeOn`, virtual threads still made eight calls on one thread.",
               mark=["room"]),
         ]},
        {"part": 5, "title": "The team sleeps, and in the morning it plays",
         "chips": ["`publishOn`, `subscribeOn`, `boundedElastic`", "Each wait in the back room", "A wait on the wrong thread"],
         "show": ALL,
         "beats": [
             B("Each hotel gets its own call from the back room, and the front desks only count. The timer rings in time.",
               mark=["room", "desks"], set={"room": {"calls": 4}}, move=[["cr", "req", 0], ["cd", "req", 600]]),
             B("The team sleeps, and in the morning it plays the final.",
               mark=["zack"], move=[["zc", "back", 0, "back"]]),
             B("In your code, look for each blocking call. Ask one question: on which thread does it wait?",
               mark=["room"], notes=[["left", "a blocking call?", "sand"], ["right", "on which thread?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/rx-06.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
