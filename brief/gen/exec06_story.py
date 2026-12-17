#!/usr/bin/env python3
"""The story video of exec-06, "CompletableFuture: composing async steps": writes content/story/exec-06.json
(rules: brief/STORY.md).

The plan:
- The place: your piano shop, on a busy day.
- The people: Ryan and Amy, your two couriers. You are there too: you are main.
- The stake: a customer wants the price of a piano in dollars, and the line behind him grows while you wait.
- The steps of the idea: a CompletableFuture takes a next step, so the caller does not wait; thenApply, thenCompose and
  thenCombine for the three forms of a step; start each independent call first, then combine; with no pool, the work
  runs on the common pool; a plain step runs on the thread that completes the stage before it; wait one time, at the
  edge, with a time limit (the six parts of the lesson, in order).
- The first fix that fails: a slip with two trips, one after the other (thenCompose for calls that do not need each
  other). Nobody waits, the price is correct, and the customer is gone.
- The turn: two trips start at the same time, and the courier who comes back last does the calculation (thenCombine);
  your own couriers (a pool of your own); you wait one time, at the counter, with a limit.
- The real thing: Future.get against supplyAsync and thenAccept, StagesDemo, CombineDemo in two modes, SharedPoolDemo,
  WhichThreadDemo, the bank callback thread, get against join, WaitInsideDemo, and their outputs.
- The cost or the limit: a plain step runs on a thread that you do not choose; the common pool is shared by the whole
  JVM; join() has no time limit and ignores an interrupt; more threads only hide a wait in a step.
- The return: the next busy day, the line moves. In your code, look for each step that calls join(), and each
  supplyAsync with no pool.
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


WAITP = {"piano": {"label": "", "tone": "wait"}}
EUR = {"piano": {"label": "100.00", "tone": "wait"}}
USD = {"piano": {"label": "108.42", "tone": "ok"}}
SHOP = ["piano", "you", "line", "ryan"]

STORY = {
    "slug": "exec-06", "lesson": "exec-06", "section": 0,
    "title": "A label with a next step: how CompletableFuture composes work",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric piano shop. A piano with a price label stands in the middle. Two couriers stand in front of it. Your desk and a "
           "line of customers are behind it.",
    "legend": [["an answer", "req"], ["a wait", "ping"], ["goes away", "kill"]],
    "view": {"wide": [-350, -184, 700, 398], "phone": [-170, -190, 340, 382]},
    "slots": {
        "left": {"wide": [-196, -164]},
        "right": {"wide": [196, -164]},
        "low": {"wide": [0, 176]},
        "midl": {"wide": [-250, 40]},
        "midr": {"wide": [250, 40]},
    },
    "things": {
        "piano": {"kind": "Piano", "at": [0, 0], "name": "Price label"},
        "you": {"kind": "ServiceDesk", "at": [-13, 0], "name": "You (main)", "opts": {"sign": "Pianos", "shirt": "green", "skin": "mid", "hair": "#2a211b", "face": "right"}},
        "line": {"kind": "Crowd", "at": [0, 13], "name": "Customers", "tag": "over", "opts": {"people": 4, "from": 3, "face": "left"}},
        "ryan": {"kind": "Person", "at": [0, -13], "name": "Ryan", "opts": {"face": "right", "shirt": "blue", "skin": "light", "hair": "#a5632f", "hold": "book"}},
        "amy": {"kind": "Person", "at": [13, 0], "name": "Amy", "opts": {"face": "left", "shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True, "hold": "book"}},
        "street": {"kind": "Crowd", "at": [0, -13], "name": "Street couriers", "opts": {"people": 8, "face": "right"}},
        "letter": {"kind": "LetterTray", "at": [13, 0], "name": "Small letter", "opts": {"letters": 1}},
        "clerk": {"kind": "ServiceDesk", "at": [13, 0], "name": "Bank clerk", "opts": {"sign": "Bank", "shirt": "purple", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left"}},
        "trip": {"kind": "LetterTray", "at": [13, 0], "name": "Trip to the bank", "opts": {"letters": 1}},
    },
    "links": {
        "ly": ["you", "piano", {"variant": "dashed"}],
        "lc": ["line", "piano", {"variant": "dashed"}],
        "lr": ["ryan", "piano"],
        "la": ["amy", "piano"],
        "ls": ["street", "piano"],
        "lb": ["clerk", "piano"],
        "lt": ["trip", "piano", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: a Future with a next step
        {"part": 0, "title": "You wait at the door, and the line grows",
         "chips": ["`future.get()`", "main waits 314 ms", "`get()` holds your thread"],
         "show": SHOP,
         "code": {"title": "A Future and get()", "lines": [
             "Future<BigDecimal> price =",
             "    io.submit(() -> prices.priceEur(cart));",
             "BigDecimal eur = price.get(); // waits",
             "",
             "Future: main waited 314 ms in get()"]},
         "beats": [
             B("It is a busy day in your piano shop. A customer asks for the price of a piano, in dollars.",
               mark=["line"]),
             B("You send Ryan, your courier, to the maker for the price. In the code, you are `main`, and Ryan is a thread of your pool.",
               "You send Ryan, your courier, to the maker for the price. In the code, you are main, and Ryan is a thread of your pool.",
               mark=["ryan"], line=[0, 1], notes=[["midl", "Ryan: a pool thread", "sand"]]),
             B("Then you wait at the door until he comes back. In the code, that wait is `get()` on a `Future`.",
               "Then you wait at the door until he comes back. In the code, that wait is get on a future.",
               set={"you": {"clerk": False}, "line": {"people": 8}}, mark=["you"], line=[2], move=[["ly", "ping", 0]]),
             B("The call took three hundred milliseconds, and `main` waited about three hundred fourteen. The line grows, and nobody serves it.",
               "The call took three hundred milliseconds, and main waited about three hundred fourteen. The line grows, and nobody serves it.",
               set={"you": {"clerk": False}, "line": {"people": 8}}, mark=["line"], line=[4], notes=[["left", "main waited 314 ms", "danger"]]),
             B("Little's law gives the cost. Four hundred checkouts in a second, times three tenths of a second, is one hundred twenty threads that only wait.",
               set={"you": {"clerk": False}, "line": {"people": 8}}, mark=["you"], notes=[["right", "400 x 0.3 s = 120 threads", "danger"]]),
         ]},
        {"part": 0, "title": "A slip with the next step sets you free",
         "chips": ["`supplyAsync` and `thenAccept`", "main is free after 1 ms", "No thread waits for the price"],
         "show": SHOP, "set": EUR,
         "code": {"title": "NextStepDemo", "lines": [
             "CompletableFuture<BigDecimal> price =",
             "  CompletableFuture.supplyAsync(",
             "      () -> prices.priceEur(cart), io);",
             "price.thenAccept(eur -> show(eur));",
             "",
             "main was free after 1 ms",
             "the next step got 100.00",
             "  after 301 ms, on io-1"]},
         "beats": [
             B("So Ryan gets a slip with the next step: write the price on the label. You go back to the line at once.",
               mark=["ryan"], move=[["lr", "req", 0]], notes=[["midl", "the slip: a next step", "sand"]]),
             B("In the code, the label is a `CompletableFuture`: a `Future` that also takes a next step.",
               "In the code, the label is a completable future: a future that also takes a next step.",
               mark=["piano"], line=[0], notes=[["midr", "the label: a CompletableFuture", "sand"]]),
             B("`supplyAsync` gives the task to the pool `io` and returns at once. `thenAccept` adds a step for the result, and it also returns at once.",
               "Supply async gives the task to the pool i o and returns at once. Then accept adds a step for the result, and it also returns at once.",
               mark=["you"], line=[1, 2, 3]),
             B("Now `main` was free after one millisecond. The step ran after about three hundred milliseconds, on the thread `io-1`.",
               "Now main was free after one millisecond. The step ran after about three hundred milliseconds, on the thread i o one.",
               mark=["you"], line=[5, 6, 7], notes=[["left", "main free after 1 ms", "mint"]]),
             B("The thread `io-1` made the call, and then it ran the step. No second thread waited for the price.",
               "The thread i o one made the call, and then it ran the step. No second thread waited for the price.",
               mark=["ryan"], line=[7]),
             B("`runAsync` runs a task with no result. A library can also make an empty `CompletableFuture`, and complete it when its answer arrives.",
               "Run async runs a task with no result. A library can also make an empty completable future, and complete it when its answer arrives.",
               mark=["piano"], notes=[["right", "complete(value) later", "plain"]]),
         ]},
        # ---- part 1: three forms of a step
        {"part": 1, "title": "A calculation on the slip is thenApply",
         "chips": ["`thenApply(n -> n * 7)`", "A value in, a value out", "A stage: a future and its step"],
         "show": SHOP, "set": EUR,
         "code": {"title": "StagesDemo", "lines": [
             "amount = six.thenApply(n -> n * 7);",
             "",
             "thenApply(n -> n * 7):        42"]},
         "beats": [
             B("But the maker gave the price in euros. For dollars, Ryan also needs the rate from the bank.",
               mark=["piano"], notes=[["low", "100.00 EUR", "plain"]]),
             B("The form of the next slip decides the method. A stage is one future together with the step that completes it.",
               mark=["piano"], notes=[["midr", "a stage: future + step", "sand"]]),
             B("A calculation is `thenApply`: one number comes in, and one number goes out.",
               "A calculation is then apply: one number comes in, and one number goes out.",
               mark=["ryan"], line=[0], move=[["lr", "req", 0]], notes=[["midl", "thenApply: plain code", "sand"]]),
             B("In the demo, six becomes forty-two. Each method returns a new `CompletableFuture` for the result of its step.",
               "In the demo, six becomes forty-two. Each method returns a new completable future for the result of its step.",
               mark=["piano"], line=[2]),
         ]},
        {"part": 1, "title": "A new trip on the slip is thenCompose",
         "chips": ["`thenCompose` and `thenCombine`", "One future, not a future in a future", "`thenApply` for a call"],
         "show": SHOP, "set": EUR,
         "code": {"title": "Output of StagesDemo", "lines": [
             "thenApply(receiptFor):",
             "  a CompletableFuture, isDone=false",
             "thenCompose(receiptFor):",
             "  receipt for 42 USD",
             "price.thenCombine(tax, sum):  108"]},
         "beats": [
             B("If the step is a new trip, the label shows no number. It shows only: Ryan is on his way.",
               set={"piano": {"label": "later", "tone": "bad"}}, mark=["piano"], notes=[["low", "a future in a future", "danger"]]),
             B("In the code, `thenApply` with a call that returns a future gives a future in a future. `join()` on the outer one gave the inner one, and it was not complete.",
               "In the code, then apply with a call that returns a future gives a future in a future. Join on the outer one gave the inner one, and it was not complete.",
               set={"piano": {"label": "later", "tone": "bad"}}, mark=["piano"], line=[0, 1]),
             B("A trip after a trip is `thenCompose`. It gives one future, and the label waits for the second answer.",
               "A trip after a trip is then compose. It gives one future, and the label waits for the second answer.",
               set=WAITP, mark=["ryan"], line=[2, 3], notes=[["midl", "thenCompose: one future", "mint"]]),
             B("If you know streams: `thenApply` is `map`, and `thenCompose` is `flatMap`.",
               "If you know streams: then apply is map, and then compose is flat map.",
               set=WAITP, mark=["piano"]),
             B("And `thenCombine` joins two futures, and runs its step with the two results. A price and a tax gave one hundred eight.",
               "And then combine joins two futures, and runs its step with the two results. A price and a tax gave one hundred eight.",
               set=WAITP, mark=["piano"], line=[4], notes=[["midr", "thenCombine: two futures", "sand"]]),
             B("One more rule: when a step throws, the steps after it do not run.",
               set=WAITP, mark=["piano"]),
         ]},
        # ---- part 2: start each call first
        {"part": 2, "title": "The price is correct, and the customer is gone",
         "chips": ["`thenCompose` for the rate", "The rate call starts at 324 ms", "A chain with no need for it"],
         "show": SHOP, "set": WAITP,
         "code": {"title": "CombineDemo chain", "lines": [
             "supplyAsync(CombineDemo::priceEur, io)",
             "  .thenCompose(p -> supplyAsync(",
             "      CombineDemo::eurToUsd, io)",
             "    .thenApply(p::multiply));",
             "",
             " 324 ms  io-1   price is 100.00 EUR",
             " 638 ms  io-2   rate is 1.0842",
             " 640 ms  main   charge 108.42 USD"]},
         "beats": [
             B("You have one courier, so you write a slip with two trips. Ryan goes to the maker, and then to the bank.",
               mark=["ryan"], line=[0, 1, 2, 3], move=[["lr", "req", 0], ["lr", "req", 1500]]),
             B("Each trip takes three hundred milliseconds. Make a guess: when is the price in dollars on the label?",
               mark=["piano"]),
             B("At six hundred forty milliseconds, the label shows one hundred eight dollars and forty-two cents. That is correct.",
               set=USD, mark=["piano"], line=[7], notes=[["low", "108.42 USD at 640 ms", "plain"]]),
             B("But the customer is gone. The rate call started only at three hundred twenty-four milliseconds, when the price arrived.",
               set={**USD, "line": {"people": 2}}, mark=["line"], line=[5, 6], move=[["lc", "kill", 0, "back"]],
               notes=[["right", "the rate starts late", "danger"]]),
             B("A step runs only when the stage before it is complete. Here the `supplyAsync` for the rate is inside a step.",
               "A step runs only when the stage before it is complete. Here the supply async for the rate is inside a step.",
               set={**USD, "line": {"people": 2}}, mark=["ryan"], line=[1, 2]),
         ]},
        {"part": 2, "title": "Start both trips, then combine the answers",
         "chips": ["`price.thenCombine(rate, ...)`", "108.42 at 334 ms", "No error shows the chain"],
         "show": SHOP + ["amy"], "set": WAITP,
         "code": {"title": "CombineDemo", "lines": [
             "price = supplyAsync(::priceEur, io);",
             "rate  = supplyAsync(::eurToUsd, io);",
             "usd = price.thenCombine(rate,",
             "          BigDecimal::multiply);",
             "",
             " 324 ms  io-1   price is 100.00 EUR",
             " 327 ms  io-2   rate is 1.0842",
             " 334 ms  main   charge 108.42 USD"]},
         "beats": [
             B("But the bank does not need the price. So you hire Amy, and the two couriers go at the same time.",
               mark=["amy"], line=[0, 1], move=[["lr", "req", 0], ["la", "req", 200]]),
             B("The courier who comes back last does the calculation. In the code, that is `thenCombine`.",
               "The courier who comes back last does the calculation. In the code, that is then combine.",
               mark=["piano"], line=[2, 3]),
             B("Now the price was there at three hundred thirty-four milliseconds. The amount is the same, and the time is almost half.",
               set=USD, mark=["piano"], line=[5, 6, 7], notes=[["low", "108.42 USD at 334 ms", "mint"]]),
             B("In three runs, the chain took about twice as long. No error and no alert shows the difference.",
               set=USD, mark=["line"], notes=[["right", "chain: 636–649 ms", "danger"]]),
             B("The work starts at the call of `supplyAsync`, and not at `thenCombine`. So start each independent call first, and then combine.",
               "The work starts at the call of supply async, and not at then combine. So start each independent call first, and then combine.",
               set=USD, mark=["ryan", "amy"], line=[0, 1], notes=[["left", "start first, then combine", "mint"]]),
             B("Use `thenCompose` only when the second call needs the first result. The charge of a card needs the amount, but the rate does not need the price.",
               "Use then compose only when the second call needs the first result. The charge of a card needs the amount, but the rate does not need the price.",
               set=USD, mark=["piano"]),
         ]},
        # ---- part 3: the common pool
        {"part": 3, "title": "Your slow trips take each courier of the street",
         "chips": ["`supplyAsync(task)`, no pool", "11 slow calls hold 11 threads", "A small task waits 303 ms"],
         "show": ["piano", "line", "street"],
         "code": {"title": "Output of SharedPoolDemo", "lines": [
             "threads in the common pool: 11",
             "11 slow calls of 300 ms, the first",
             "  on ForkJoinPool.commonPool-worker-1",
             "a small task with no pool waited",
             "  303 ms for a thread"]},
         "beats": [
             B("Now you want more couriers, and there are eleven on the street. Each shop of the street can use them.",
               mark=["street"], line=[0]),
             B("In the code, they are the common pool. A `supplyAsync` with no pool runs its task on `ForkJoinPool.commonPool()`.",
               "In the code, they are the common pool. A supply async with no pool runs its task on the fork join common pool.",
               mark=["street"], notes=[["midl", "the street: the common pool", "sand"]]),
             B("The whole Java Virtual Machine shares this pool. It has one thread fewer than the computer has cores: eleven on the test Mac.",
               mark=["street"], line=[0]),
             B("Each parallel stream uses it, and each library that calls `supplyAsync` with no pool. It is made for short computation.",
               "Each parallel stream uses it, and each library that calls supply async with no pool. It is made for short computation.",
               mark=["street"], notes=[["left", "for short work only", "plain"]]),
             B("You have eleven slow trips, so you take all eleven couriers. Then the baker next door has one small letter.",
               add=["letter"], mark=["letter"], line=[1, 2], move=[["ls", "req", 0], ["ls", "req", 400], ["ls", "req", 800]]),
             B("His letter waited three hundred three milliseconds for a courier, and he does not know why.",
               mark=["letter"], line=[3, 4], notes=[["midr", "a small task: 303 ms", "danger"]]),
         ]},
        {"part": 3, "title": "Give each call that waits its own pool",
         "chips": ["`supplyAsync(task, io)`", "With the pool io: 1 ms", "A small container"],
         "show": ["piano", "line", "ryan", "amy"],
         "code": {"title": "Measured on the test Mac", "lines": [
             "supplyAsync(() -> priceEur(cart));",
             "  // no pool: the common pool",
             "supplyAsync(() -> priceEur(cart), io);",
             "  // your pool, for calls that wait",
             "",
             "small task: 303 ms -> with io: 1 ms",
             "parallel stream: 155 ms -> 1,025 ms"]},
         "beats": [
             B("So Ryan and Amy make your trips: a pool of your own. With the pool `io`, the small task waited one millisecond.",
               "So Ryan and Amy make your trips: a pool of your own. With the pool i o, the small task waited one millisecond.",
               mark=["ryan", "amy"], line=[2, 3, 5], move=[["lr", "req", 0], ["la", "req", 300]], notes=[["midl", "with io: 1 ms", "mint"]]),
             B("A parallel stream pays too. Next to eleven slow calls, a stream of two hundred forty items took six times as long.",
               mark=["piano"], line=[6], notes=[["right", "stream: 155 to 1,025 ms", "danger"]]),
             B("A small container makes it worse. With two processors, the common pool has one thread.",
               mark=["piano"], notes=[["left", "2 CPUs: 1 thread", "plain"]]),
             B("On Java twenty-five, three calls with no pool then ran one after the other. On Java twenty-one, each got a new thread, with no limit.",
               mark=["piano"]),
             B("Neither is correct for a call that waits. Give it a fixed pool of a measured size, or a virtual thread for each task.",
               mark=["ryan", "amy"], notes=[["midr", "a pool for each call", "mint"]]),
         ]},
        # ---- part 4: which thread runs a plain step
        {"part": 4, "title": "A slip with no name goes to the last",
         "chips": ["`thenApply` takes no pool", "The last thread runs the step", "A thread that you do not choose"],
         "show": SHOP, "set": WAITP,
         "code": {"title": "Output of WhichThreadDemo", "lines": [
             "1. thenApply on a finished future:",
             "     main",
             "2. thenApply attached while running:",
             "     io-1",
             "3. thenApplyAsync(fn):",
             "     ForkJoinPool.commonPool-worker-1",
             "4. thenApplyAsync(fn, cpu):  cpu-1"]},
         "beats": [
             B("Each trip has a courier now. But who does the step on the slip, which has no name on it?",
               mark=["ryan"]),
             B("`thenApply`, `thenCompose`, `thenCombine` and `thenAccept` take no pool. So the step runs on a thread that you do not choose.",
               "Then apply, then compose, then combine and then accept take no pool. So the step runs on a thread that you do not choose.",
               mark=["piano"], notes=[["midr", "no pool: no choice", "plain"]]),
             B("If the stage still runs, the thread that completes it runs the step. Ryan comes back, and Ryan writes the label.",
               set=USD, mark=["ryan"], line=[2, 3], move=[["lr", "req", 0]], notes=[["midl", "still runs: io-1", "plain"]]),
             B("If the stage is already complete, the thread that adds the step runs it at once. Then you write the label yourself.",
               set=USD, mark=["you"], line=[0, 1], notes=[["left", "complete: main", "plain"]]),
             B("For a short step, that is correct: no queue and no change of thread. A price times a rate is such a step.",
               set=USD, mark=["piano"]),
         ]},
        {"part": 4, "title": "A slow step holds the thread of the bank",
         "chips": ["`thenApplyAsync(fn, pool)`", "`complete()` returned after 260 ms", "A slow step on a wrong thread"],
         "show": SHOP + ["clerk"], "set": WAITP,
         "code": {"title": "A test on the test Mac", "lines": [
             "bank-callback-1 calls complete()",
             "plain step of 250 ms:",
             "  complete() returned after 260 ms",
             "",
             "thenRunAsync(step, io):",
             "  complete() returned after 0 ms"]},
         "beats": [
             B("One day, the bank sends its own clerk with the rate. In the code, a client library completes its futures on its own thread.",
               mark=["clerk"], move=[["lb", "req", 0]], notes=[["midr", "a thread of the library", "sand"]]),
             B("The thread `bank-callback-1` called `complete()`, so the plain step ran on that thread.",
               "The thread bank callback one called complete, so the plain step ran on that thread.",
               mark=["clerk"], line=[0]),
             B("Your slip says: clean the piano, a step of two hundred fifty milliseconds. The clerk cleans, and the people at his bank wait.",
               mark=["clerk"], line=[1, 2], notes=[["low", "complete(): after 260 ms", "danger"]]),
             B("The `Async` variants move the step. `thenApplyAsync` with no pool gives it to the common pool.",
               "The async variants move the step. Then apply async with no pool gives it to the common pool.",
               mark=["piano"]),
             B("`thenApplyAsync` with a pool gives it to the pool that you name. With your pool, `complete()` returned after zero milliseconds.",
               "Then apply async with a pool gives it to the pool that you name. With your pool, complete returned after zero milliseconds.",
               mark=["ryan"], line=[4, 5], notes=[["low", "with a pool: 0 ms", "mint"]]),
         ]},
        # ---- part 5: wait one time, at the edge
        {"part": 5, "title": "Wait one time, at the counter, with a limit",
         "chips": ["`get(2, TimeUnit.SECONDS)`", "`get` and `join` differ", "`join()` has no limit"],
         "show": SHOP, "set": USD,
         "code": {"title": "At the edge", "lines": [
             "Receipt r = checkout",
             "    .checkout(cart, \"USD\")",
             "    .get(2, TimeUnit.SECONDS);",
             "",
             "get():  ExecutionException, a limit,",
             "        stops for an interrupt",
             "join(): CompletionException, no limit"]},
         "beats": [
             B("Somebody must wait for the result one time. Do it at the edge: the place where your code gives the result to the outside.",
               mark=["you"], notes=[["midl", "the edge: one wait", "sand"]]),
             B("A request handler, `main` or a test is an edge. There, a thread can wait with `get` and a time limit.",
               "A request handler, main or a test is an edge. There, a thread can wait with get and a time limit.",
               mark=["you"], line=[0, 1, 2], move=[["ly", "ping", 0]]),
             B("`get` throws the checked `ExecutionException`, and `join` throws the unchecked `CompletionException`. Both carry the failure as the cause.",
               "Get throws the checked execution exception, and join throws the unchecked completion exception. Both carry the failure as the cause.",
               mark=["piano"], line=[4, 6]),
             B("`get` has a time limit, and `join` has none. A thread in `join()` still waited two hundred milliseconds after an interrupt.",
               "Get has a time limit, and join has none. A thread in join still waited two hundred milliseconds after an interrupt.",
               mark=["piano"], line=[4, 5, 6], notes=[["right", "join(): no limit", "danger"]]),
             B("So `get` with a time limit is the method for the edge. But never wait inside a step.",
               "So get with a time limit is the method for the edge. But never wait inside a step.",
               mark=["you"], notes=[["left", "get with a limit", "mint"]]),
         ]},
        {"part": 5, "title": "Ryan waits for a trip that only he makes",
         "chips": ["`join()` in a step", "`io-1` is WAITING", "More threads only hide it"],
         "show": SHOP + ["trip"], "set": WAITP,
         "code": {"title": "Output of WaitInsideDemo", "lines": [
             "price.thenApply(p -> p.multiply(",
             "  supplyAsync(::eurToUsd, io).join()));",
             "",
             "no result after 1024 ms:",
             "  get(1, SECONDS) threw TimeoutException",
             "thread io-1 is WAITING",
             "after shutdownNow(): io-1 is WAITING"]},
         "beats": [
             B("One evening, only Ryan works. His slip says: wait here for the rate, and then multiply.",
               mark=["ryan"], line=[0, 1], move=[["lr", "ping", 0]]),
             B("But the trip to the bank is the next job for Ryan. He waits, and nobody goes.",
               mark=["trip"], notes=[["midr", "the rate call: in the queue", "danger"]]),
             B("In the code, the pool `io` has one thread. It runs the step, and the step waits in `join()` for the rate call.",
               "In the code, the pool i o has one thread. It runs the step, and the step waits in join for the rate call.",
               mark=["ryan"], line=[1, 5]),
             B("The rate call waits in the queue for that same thread. Neither can end, and even the interrupt of `shutdownNow()` changes nothing.",
               "The rate call waits in the queue for that same thread. Neither can end, and even the interrupt of shutdown now changes nothing.",
               mark=["trip"], line=[3, 4, 5, 6], notes=[["low", "no result after 1024 ms", "danger"]]),
             B("More threads only hide the problem. A pool of four ended three checkouts, but with four checkouts at the same time, none ended in one second.",
               mark=["line"], notes=[["right", "4 threads, 4 checkouts: none", "danger"]]),
             B("With `thenCompose`, Ryan does not wait. He makes the trip, and the price was there after about two hundred thirty milliseconds.",
               "With then compose, Ryan does not wait. He makes the trip, and the price was there after about two hundred thirty milliseconds.",
               set={"trip": {"letters": 0}, **USD}, mark=["ryan"], move=[["lt", "req", 0]], notes=[["low", "thenCompose: 226–240 ms", "mint"]]),
         ]},
        {"part": 5, "title": "On the next busy day, the line moves",
         "chips": ["Start first, combine, wait at the edge", "Your own pool for each wait", "`join()` in a step"],
         "show": SHOP + ["amy"], "set": USD,
         "beats": [
             B("On the next busy day, Ryan and Amy go at the same time. The last one back does the calculation.",
               mark=["ryan", "amy"], move=[["lr", "req", 0], ["la", "req", 300]]),
             B("They are your own couriers, so the street stays free. And only you wait, one time, at the counter, with a limit.",
               mark=["you"], notes=[["left", "one wait, with a limit", "mint"]]),
             B("Remember: `thenApply` for plain code, `thenCompose` for a step that returns a future, and `thenCombine` for two futures.",
               "Remember: then apply for plain code, then compose for a step that returns a future, and then combine for two futures.",
               mark=["piano"], notes=[["midr", "apply, compose, combine", "sand"]]),
             B("In your code, look for each step that calls `join()`, and each `supplyAsync` with no pool.",
               "In your code, look for each step that calls join, and each supply async with no pool.",
               mark=["piano"], notes=[["low", "join() in a step? no pool?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/exec-06.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
