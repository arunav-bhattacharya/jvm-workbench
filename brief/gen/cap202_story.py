#!/usr/bin/env python3
"""The story video of cap2-02, "Fan out with coroutines, inside a deadline": writes content/story/cap2-02.json
(rules: brief/STORY.md).

The plan:
- The place: your guest office in a village on a snowy night. Three inns have beds, and only the inns know the price.
- The people: Norman (a cold guest who needs a bed at a good price) and Opal (who works the telephones of the office).
  The three inns stand for the three couriers: Northline (the first inn), Eastgate (the slow inn) and Fjord (the third
  inn).
- The stake: Norman must get a bed at a good price in time; one slow or broken inn must not leave him in the snow.
- The steps of the idea: three calls at once (a fan-out with async, part 1); a clock for each call (withTimeoutOrNull,
  part 2); one broken line must not stop the others (supervisorScope, part 3); who said stop (a caught
  CancellationException and ensureActive, part 4); the last price on the wall, marked old (a stale price from the
  cache, part 5); Norman goes home, and Opal tells all three inns (scope.future and a cancel, part 6); one guest with no
  bed must not close the office (a SupervisorJob and the dispatcher as a parameter, part 7).
- The first fix that fails: one call after the other; one clock for all calls; a coroutineScope; a catch that throws
  each cancel again; a CompletableFuture with no link to the calls; a plain Job.
- The turn: async and awaitAll; a timer for each call; supervisorScope; ensureActive in the catch; STALE from the cache;
  scope.future; a SupervisorJob.
- The real thing: FanOutDemo (620 ms and 300 ms, null and [northline, null, fjord]), FailAloneDemo (failed at 50 ms,
  failed at 100 ms, a price at 300 ms), StaleDemo (OK, STALE, ERR), HangUpDemo (cancelled at 155 ms), OneFailureDemo
  (40 cancelled or 40 ok).
- The cost or the limit: a deadline can lose the lowest price; a cancel reaches a coroutine only at its next suspension
  point, and a blocked client continues; the cache of the lab has no age limit.
- The return: Norman sleeps in a warm room. In your code, look for a failure that stops its neighbours.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SAYS = [("withTimeoutOrNull", "with timeout or null"), ("coroutineScope", "coroutine scope"),
        ("supervisorScope", "supervisor scope"), ("awaitAll", "await all"), ("CancellationException", "cancellation exception"),
        ("TimeoutCancellationException", "timeout cancellation exception"), ("ensureActive()", "ensure active"),
        ("scope.future", "scope dot future"), ("SupervisorJob", "supervisor job"), ("CompletableFuture", "completable future"),
        ("StandardTestDispatcher", "standard test dispatcher"), ("Dispatchers.Default", "dispatchers dot default"),
        ("currentTime", "current time"), ("Mono.zip", "mono zip"), ("NoQuoteException", "no quote exception"),
        ("await()", "await"), ("STALE", "stale"), ("`Job`", "job"), ("`Deferred`", "deferred")]


def B(say, voice=None, **kw):
    v = voice or say
    for a, b in SAYS:
        v = v.replace(a, b)
    b = {"say": say}
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


INNS = ["nor", "opal", "one", "two", "three"]
CALLS = [["o1", "req", 200], ["o2", "req", 200], ["o3", "req", 200]]

STORY = {
    "slug": "cap2-02", "lesson": "cap2-02", "section": 0,
    "title": "Three inns, three clocks: fan out with coroutines inside a deadline",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in " ".join(__doc__.split("The plan:")[1].split("\n  ")).strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric guest office in a snowy village: a guest, a woman at a desk with telephones, three inns, a "
           "clock and a board with the prices of last time.",
    "legend": [["a question", "req"], ["an answer", "back"], ["a problem or a cancel", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]}, "low": {"wide": [0, 196]}},
    "things": {
        "nor": {"kind": "Visitor", "at": [-13, 0], "name": "Norman", "tag": "over",
                "opts": {"shirt": "blue", "skin": "light", "hair": "#a5632f", "cap": "#e5534b", "face": "right"}},
        "opal": {"kind": "CallDesk", "at": [0, 0], "name": "Opal",
                 "opts": {"talk": True, "shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True}},
        "one": {"kind": "Hotel", "at": [0, 13], "name": "First inn", "tag": "over"},
        "two": {"kind": "House", "at": [13, 0], "name": "Slow inn"},
        "three": {"kind": "House", "at": [0, -13], "name": "Third inn"},
        "clock": {"kind": "Stopwatch", "at": [0, 13], "name": "Clock", "tag": "over", "opts": {"value": 0.3}},
        "board": {"kind": "WallBoard", "at": [0, 13], "name": "Prices of last time", "tag": "over",
                  "opts": {"rows": ["LISBON", "12.41", ""]}},
    },
    "links": {"no": ["nor", "opal"], "o1": ["opal", "one"], "o2": ["opal", "two"], "o3": ["opal", "three"],
              "co": ["clock", "opal", {"variant": "dashed"}], "ob": ["opal", "board"]},
    "steps": [
        # ---- part 0: ask the three couriers at the same time
        {"part": 0, "title": "Norman needs a bed on a snowy night",
         "chips": ["The source of the prices", "Three couriers, one price", "A guest in the snow"],
         "show": INNS,
         "beats": [
             B("It snows, and Norman comes into your guest office. He is cold, and he needs a bed at a good price.",
               mark=["nor"], move=[["no", "req", 400]]),
             B("The village has three inns, and only the inns know their prices. Opal works the telephones.",
               mark=["opal"], notes=[["left", "three inns, three prices", "plain"]]),
             B("In the code, your office is the source of prices of a quote service. An inn is a courier with a price.",
               mark=["one", "two", "three"], notes=[["right", "an inn is a courier", "sand"]]),
             B("The couriers are Northline, Eastgate and Fjord. Norman wants the lowest price, and he wants it in time.",
               mark=["nor"]),
         ]},
        {"part": 0, "title": "One call after the other is slow",
         "chips": ["120, 300 and 200 ms", "The times add up", "620 ms for one price"],
         "show": INNS,
         "beats": [
             B("Opal can call the first inn, wait, and then call the next one.",
               mark=["opal"], move=[["o1", "req", 200], ["o1", "back", 900, "back"], ["o2", "req", 1600]]),
             B("The first inn needs one hundred twenty milliseconds, the slow inn three hundred, and the third inn two hundred.",
               mark=["one", "two", "three"], notes=[["left", "120, 300 and 200 ms", "plain"]]),
             B("One call after the other, Norman waits for the sum: six hundred twenty milliseconds.",
               mark=["nor"], notes=[["right", "one after another: 620 ms", "danger"]]),
             B("But Opal has three lines. Make a guess: how long does Norman wait if she calls all three together?",
               mark=["opal"]),
         ]},
        {"part": 0, "title": "Three lines at once take the slowest time",
         "chips": ["`async` and `awaitAll`", "300 ms, not 620 ms", "The slowest inn decides"],
         "show": INNS,
         "code": {"title": "BestQuote.kt and FanOutDemo", "lines": ["coroutineScope {",
                                                                   "  providers",
                                                                   "    .map { p -> async { p.quote(town) } }",
                                                                   "    .awaitAll()",
                                                                   "}", "",
                                                                   "one after another: 620 ms",
                                                                   "async, all at once: 300 ms"]},
         "beats": [
             B("She calls all three together. Norman waits three hundred milliseconds: the time of the slowest inn.",
               mark=["two"], move=CALLS + [["o2", "back", 1300, "back"]], line=[7],
               notes=[["left", "all at once: 300 ms", "mint"]]),
             B("To start many calls at once and to collect their results is a fan-out.",
               mark=["opal"], notes=[["right", "a fan-out", "plain"]]),
             B("In the code, each inn is a suspend function. It can wait, and it gives its thread back during the wait.",
               mark=["one"]),
             B("Each line is an `async`. It starts a coroutine and returns a `Deferred` at once: a result that comes later.",
               mark=["opal"], line=[2]),
             B("Then `awaitAll` waits for the three results. `coroutineScope` is the parent, and no call continues after the function returns.",
               mark=["opal"], line=[0, 3, 4]),
             B("The demo runs on virtual time, a test clock that skips each delay. The Java twin, in real time, took three hundred three to three hundred eight milliseconds.",
               mark=["opal"], line=[6, 7]),
             B("Now the slowest inn decides the time. And if one inn does not answer tonight?",
               mark=["two"]),
         ]},
        # ---- part 1: a deadline for each call
        {"part": 1, "title": "One clock for all calls loses good prices",
         "chips": ["One timer of 250 ms", "The slow inn needs 300 ms", "The result: null"],
         "show": ["nor", "opal", "two", "three", "clock"],
         "set": {"clock": {"value": 0.3}},
         "code": {"title": "Output of FanOutDemo (cut down)", "lines": ["one 250 ms timer for all:",
                                                                      "  250 ms  null"]},
         "beats": [
             B("Opal promises Norman an answer in time. She puts one clock on the desk, for all the calls.",
               mark=["clock"], set={"clock": {"value": 0.6}}, move=CALLS),
             B("In the code, a deadline is the moment when the request must have an answer. Here it is two hundred fifty milliseconds.",
               mark=["clock"], notes=[["left", "a deadline: 250 ms", "plain"]]),
             B("The clock rings while the slow inn still looks for its book. She puts down all the telephones.",
               mark=["opal"], set={"clock": {"value": 1}}, move=[["o3", "kill", 300], ["o2", "kill", 300]]),
             B("The result is null. The prices of the first and the third inn came in time, at one hundred twenty and two hundred milliseconds.",
               mark=["three"], line=[0, 1], notes=[["right", "one timer: null", "danger"]]),
         ]},
        {"part": 1, "title": "Each call gets its own clock",
         "chips": ["`withTimeoutOrNull` for each call", "12.43 from the third inn", "The lowest price, too late"],
         "show": ["nor", "opal", "two", "three", "clock"],
         "set": {"clock": {"value": 0.3}},
         "code": {"title": "BestQuote.kt and FanOutDemo", "lines": ["providers.map { p ->",
                                                                   "  async {",
                                                                   "    withTimeoutOrNull(deadline) {",
                                                                   "      p.quote(town) } } }", "",
                                                                   "a 250 ms timer for each:",
                                                                   "  250 ms  [northline 12.45, null,",
                                                                   "           fjord 12.43]"]},
         "beats": [
             B("So now each call gets its own clock. The slow inn loses its place, and the two others stay.",
               mark=["three"], move=[["o3", "back", 300, "back"], ["o2", "kill", 1200]]),
             B("In the code, `withTimeoutOrNull` is a timer around one call. At the deadline, it cancels the call and returns null.",
               mark=["clock"], line=[2, 3], notes=[["left", "a timer for each call", "mint"]]),
             B("Both forms ended at two hundred fifty milliseconds. With a timer for each, only the price of the slow inn is not there.",
               mark=["two"], line=[5, 6, 7]),
             B("Norman gets 12.43 from the third inn. The slow inn had 12.41, but too late.",
               "Norman gets twelve forty-three from the third inn. The slow inn had twelve forty-one, but too late.",
               mark=["nor"], notes=[["right", "12.43 in time", "mint"]]),
             B("That is the decision of a deadline: a price in time is better than the lowest price too late.",
               mark=["clock"]),
             B("A cancel stops a coroutine only at its next suspension point, a place where it can wait. A client that blocks its thread continues.",
               mark=["two"], notes=[["low", "a blocked call: no stop", "danger"]]),
         ]},
        # ---- part 2: let one courier fail alone
        {"part": 2, "title": "One broken line must not stop the others",
         "chips": ["`coroutineScope` or `supervisorScope`", "Failed at 50 ms", "One bad inn stops two"],
         "show": INNS,
         "code": {"title": "Output of FailAloneDemo (cut down)", "lines": ["coroutineScope, awaitAll",
                                                                        "  at  50 ms  failed:",
                                                                        "  IOException: northline 503",
                                                                        "supervisorScope",
                                                                        "  at 300 ms  answers",
                                                                        "  [null, null, eastgate 12.41]"]},
         "beats": [
             B("The snow breaks the line of the first inn. With the old rule, Opal throws all the telephones down and says sorry.",
               mark=["one"], move=[["o1", "kill", 300, "back"], ["no", "kill", 1300, "back"]]),
             B("In the code, a coroutine scope treats its children as one piece of work. When one child throws, it cancels the others.",
               mark=["opal"], line=[0, 1, 2], notes=[["left", "coroutineScope: 50 ms, fail", "danger"]]),
             B("That rule is good when you need all the answers. But Norman needs only one bed.",
               mark=["nor"]),
             B("So one broken line counts as no answer, and she still listens to the others.",
               mark=["two"], move=[["o2", "back", 600, "back"]]),
             B("In the code, that is a `supervisorScope`. Each child fails alone, and its exception stays in its deferred until you await it.",
               mark=["opal"], line=[3, 4, 5], notes=[["right", "supervisorScope: a price", "mint"]]),
             B("Cancellation still goes down: a cancel of the scope cancels each child. Only the failure of a child does not go up.",
               mark=["opal"], notes=[["low", "down: yes, up: no", "plain"]]),
         ]},
        # ---- part 3: ask whose cancel you caught
        {"part": 3, "title": "Somebody says stop, and Opal asks who",
         "chips": ["A caught `CancellationException`", "`ensureActive()`", "Failed at 100 ms"],
         "show": INNS,
         "code": {"title": "BestQuote.kt (cut down)", "lines": ["try {", "  await()",
                                                               "} catch (e: CancellationException) {",
                                                               "  currentCoroutineContext()",
                                                               "      .ensureActive()  // mine? throw",
                                                               "  null  // only the call ended",
                                                               "} catch (e: Exception) { null }"]},
         "beats": [
             B("If Norman leaves, Opal must stop. So her rule was: when I hear stop, I stop all.",
               mark=["opal"]),
             B("Then she hears stop in one of her lines. It came from the third inn: its own clock rang, and it gave up.",
               mark=["three"], move=[["o3", "kill", 400, "back"]]),
             B("In the code, the client of the third courier has a timer of one hundred milliseconds. A timer throws a cancellation exception too.",
               mark=["three"], line=[2], notes=[["left", "a timer: a cancel, too", "plain"]]),
             B("With the old rule, the catch throws each cancel again. The full request failed at one hundred milliseconds, and the price of the slow inn was lost.",
               mark=["opal"], notes=[["right", "rethrow each: failed, 100 ms", "danger"]]),
             B("So Opal looks up first: is Norman still there? Yes, so she goes on, and the slow inn has a bed.",
               mark=["nor"], move=[["no", "req", 300], ["o2", "back", 1100, "back"]]),
             B("In the code, `ensureActive()` throws if your own coroutine is cancelled, and it does nothing if not. Then the catch returns null.",
               mark=["opal"], line=[3, 4, 5], notes=[["low", "ensureActive(), then null", "mint"]]),
             B("Reactor has no such trap, because a cancel is not an error there. But an empty source ends a zip with no value.",
               mark=["opal"]),
         ]},
        # ---- part 4: the last good price, marked
        {"part": 4, "title": "No inn answers, so Opal reads the old price",
         "chips": ["A cache of live prices", "OK, STALE or ERR", "No age limit in the lab"],
         "show": ["nor", "opal", "two", "three", "board"],
         "code": {"title": "Output of StaleDemo (cut down)", "lines": ["a good day     OK LISBON 12.41",
                                                                    "nobody answers STALE LISBON 12.41",
                                                                    "nobody, no cache",
                                                                    "  ERR no quote for ATHENS",
                                                                    "the couriers are back",
                                                                    "  OK LISBON 12.39, cache: 12.39"]},
         "beats": [
             B("On some evenings, all the lines are dead. A longer wait does not help Norman, and a sorry does not help him.",
               mark=["nor"], move=[["o2", "kill", 300], ["o3", "kill", 300]]),
             B("On the wall is the last good price. She reads it to him, and she says: this one is old.",
               mark=["board"], line=[1], move=[["ob", "back", 300, "back"], ["no", "back", 1100, "back"]]),
             B("In the code, the wall is a cache: a store with the last live price of each town. A price from it is stale, and the reply says STALE.",
               mark=["board"], notes=[["left", "the wall is a cache", "sand"]]),
             B("If no old price is there, she says so. The reply is an error: no quote for Athens.",
               mark=["nor"], line=[2, 3]),
             B("Only a live price goes on the wall. Else an old price looks new again, and it can live with no end.",
               mark=["board"], line=[4, 5], notes=[["right", "only live prices go in", "mint"]]),
             B("The cache of the lab has no age limit. A cache in production needs one.",
               mark=["board"], notes=[["low", "production: add an age limit", "danger"]]),
         ]},
        # ---- part 5: a hang-up stops the calls
        {"part": 5, "title": "Norman goes home, and Opal tells all inns",
         "chips": ["`scope.future { }`", "Three calls stop at 155 ms", "Calls that run on, unread"],
         "show": INNS,
         "code": {"title": "QuoteService.kt and HangUpDemo", "lines": ["fun quote(town: String) =",
                                                                      "  scope.future {",
                                                                      "    best.quote(town) }", "",
                                                                      "client hangs up at 151 ms",
                                                                      "  eastgate cancelled at 155 ms",
                                                                      "  fjord cancelled at 155 ms",
                                                                      "  northline cancelled at 155 ms"]},
         "beats": [
             B("A friend calls Norman: come to us. He waves, and he goes out into the snow.",
               mark=["nor"], move=[["no", "kill", 400]]),
             B("Opal says never mind on each line, and the inns close their books at once.",
               mark=["opal"], move=[["o1", "kill", 300], ["o2", "kill", 300], ["o3", "kill", 300]]),
             B("In the code, the Netty handler wants a completable future, and it cancels the future when the client hangs up.",
               mark=["nor"], line=[0]),
             B("`scope.future` returns the future at once, so the event loop does not wait. Opal is the coroutine behind it.",
               mark=["opal"], line=[1, 2], notes=[["left", "Opal: the coroutine", "sand"]]),
             B("A cancel of the future cancels the coroutine, and the cancel goes down to the three calls.",
               mark=["opal"]),
             B("The client hung up at one hundred fifty-one milliseconds. The three calls stopped four milliseconds later.",
               mark=["one", "two", "three"], line=[4, 5, 6, 7], notes=[["right", "all stop at 155 ms", "mint"]]),
         ]},
        {"part": 5, "title": "Without the link, the inns search on",
         "chips": ["`supplyAsync` and `allOf`", "0 of 3 calls cancelled", "Six calls in place of three"],
         "show": INNS,
         "code": {"title": "Output of the Java twin", "lines": ["request cancelled: true,",
                                                               "  calls cancelled: 0 of 3",
                                                               "  northline answered at 326 ms,",
                                                               "  and nobody is listening"]},
         "beats": [
             B("A bad office lets the three inns search on. They look in their books, and nobody listens.",
               mark=["three"], move=CALLS),
             B("In the code, the Java twin builds the request from three supply async calls and all of.",
               mark=["opal"]),
             B("The cancel stopped only the future of the client. Zero of three calls stopped.",
               mark=["opal"], line=[0, 1], notes=[["left", "0 of 3 cancelled", "danger"]]),
             B("The first inn answered after three hundred twenty-six milliseconds, and nobody was there.",
               mark=["one"], line=[2, 3], move=[["o1", "back", 300, "back"]]),
             B("On a busy day, that is load. A client that hangs up and tries again makes six calls in place of three.",
               mark=["nor"], notes=[["right", "6 calls, not 3", "danger"]]),
         ]},
        # ---- part 6: one scope for all requests
        {"part": 6, "title": "One guest with no bed closes the office",
         "chips": ["A plain `Job`", "41 requests, 1 fails", "40 cancelled, and all later ones"],
         "show": INNS,
         "code": {"title": "Output of OneFailureDemo (cut down)", "lines": ["Job:",
                                                                         "  the request that failed:",
                                                                         "    no quote for ATHENS",
                                                                         "  the 40 other requests:",
                                                                         "    {cancelled=40}",
                                                                         "  a request after that: cancelled"]},
         "beats": [
             B("The next guests are in the office already. For one guest, Opal finds nothing, but forty others still need her.",
               mark=["opal"]),
             B("In the code, the office is the scope of the service. It starts each request, so a mistake here stops all of them.",
               mark=["opal"], notes=[["left", "the office: the scope", "sand"]]),
             B("With a plain `Job`, the office closes at that moment. A plain job is a parent that fails when a child fails.",
               mark=["opal"], line=[0, 1, 2], move=[["o1", "kill", 300], ["o2", "kill", 300], ["o3", "kill", 300]]),
             B("One request with no price cancelled the forty other requests.",
               mark=["nor"], line=[3, 4], notes=[["right", "40 good requests cancelled", "danger"]]),
             B("Each later guest finds a dark room too, because a scope with a cancelled job starts nothing. The server runs, and it answers no one.",
               mark=["nor"], line=[5], notes=[["low", "later requests: cancelled", "danger"]]),
         ]},
        {"part": 6, "title": "A supervisor job keeps the office open",
         "chips": ["`SupervisorJob()`, a dispatcher", "{ok=40}", "Real time in a test"],
         "show": INNS,
         "code": {"title": "QuoteService.kt (cut down)", "lines": ["class QuoteService(",
                                                                  "  context: CoroutineContext, ...) {",
                                                                  "  val scope = CoroutineScope(",
                                                                  "    context + SupervisorJob())",
                                                                  "}", "",
                                                                  "SupervisorJob: the 40 other: {ok=40}",
                                                                  "  a request after that: ok"]},
         "beats": [
             B("With a `SupervisorJob`, one sorry is one sorry. The forty other requests were ok, and so was the next one.",
               mark=["opal"], line=[2, 3, 6, 7], notes=[["left", "SupervisorJob: 40 ok", "mint"]]),
             B("It is the same rule as for the three inns, one level higher. The calls are in a supervisor scope, and the requests have a supervisor job.",
               mark=["opal"]),
             B("The scope also takes its dispatcher as a parameter. The dispatcher decides which threads run the coroutines.",
               mark=["opal"], line=[0, 1]),
             B("The server passes `Dispatchers.Default`. The tests pass a `StandardTestDispatcher`, and each delay runs on virtual time.",
               mark=["opal"], notes=[["right", "tests: virtual time", "plain"]]),
             B("A test of a deadline of three hundred milliseconds checks that the current time is three hundred. It ends at once.",
               mark=["clock"], add=["clock"], remove=["one"], set={"clock": {"value": 0.6}}),
             B("With dispatchers dot default in the test, the current time stayed at zero. The coroutines ran on real threads.",
               mark=["clock"], notes=[["low", "real threads: currentTime 0", "danger"]]),
         ]},
        # ---- the return
        {"part": 6, "title": "Norman sleeps in a warm room",
         "chips": ["All at once, a clock for each", "One fails alone", "A failure that stops its neighbours"],
         "show": INNS,
         "beats": [
             B("Norman's friend had no bed, so he came back. Now he sleeps in a warm room at the slow inn.",
               mark=["nor", "two"], move=[["no", "req", 300], ["o2", "req", 1000]]),
             B("Opal called all inns at once, gave each call its own clock, and let a broken line fail alone.",
               mark=["opal"], move=CALLS, notes=[["left", "async, a timer each", "mint"]]),
             B("She asked who said stop, read the old price with its mark, and told the inns when a guest left.",
               mark=["opal"], notes=[["right", "ensureActive, STALE, cancel", "mint"]]),
             B("In your code, look for a failure that stops its neighbours, and for a catch that throws each cancel again.",
               mark=["three"], notes=[["low", "a failure stops neighbours?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/cap2-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
