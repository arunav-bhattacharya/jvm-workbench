#!/usr/bin/env python3
"""The story video of co-11, "Coroutines meet Java: futures, Reactor, virtual threads": writes content/story/co-11.json
(rules: brief/STORY.md).

The plan:
- The place: the bicycle shop of Kurt, the day before a race. Next door is a parts shop that knows only tickets (Java).
- The people: Kurt, who repairs (the coroutine code), Lola, who rides the race, and you.
- The stake: Lola needs a front wheel by the morning. A stop must reach the work, and no person may stand and wait.
- The steps of the idea: await() waits for a Java future and takes a cancel to it; future { } gives Java a future that
  cancels the coroutine; mono { } is cold, and each subscriber runs the coroutine; a suspend function needs a door for
  Java; virtual threads, coroutines or Reactor: the code decides, not the speed (the five parts of the lesson, in order).
- The first fix that fails: get() on Dispatchers.IO (a helper stands with the ticket, and a stop does not reach the
  shop); Mono.justOrEmpty(runBlocking { }) (it works at once, one time); get() at the future door after an interrupt.
- The turn: await(), future { } in a scope that the class owns, mono { }, thin doors with their own names.
- The real thing: FutureBridge, its Java twin, ReactorBridge, BlockingDoor and ThreeWays, with their measured output.
- The cost or the limit: a cancel of a plain Java future only marks it; asDeferred().await() only waits; an interrupt
  at get() does not cancel the coroutine; each bridge is one more place where a cancel can stop.
- The return: the morning of the race, and the bicycle has two good wheels. In your code, look for a thread that
  stands with a ticket and waits.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

STORY = {
    "slug": "co-11", "lesson": "co-11", "section": 0,
    "title": "A ticket from the parts shop: coroutines meet Java",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric bicycle shop: Kurt at his repair counter, Lola, her bicycle, the parts shop, a ticket, guests, two doors and two teams.",
    "legend": [["an order", "req"], ["a result", "back"], ["a wait", "ping"], ["a cancel", "kill"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {"left": {"wide": [-196, -170]}, "right": {"wide": [196, -170]}, "low": {"wide": [0, 190]}},
    "things": {
        "kurt": {"kind": "ServiceDesk", "at": [0, 0], "name": "Kurt", "opts": {"shirt": "orange", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left", "sign": "Repair"}},
        "lola": {"kind": "Visitor", "at": [-13, 0], "name": "Lola", "tag": "over", "opts": {"shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True, "face": "right"}},
        "bike": {"kind": "Bicycle", "at": [0, -13], "name": "Bicycle of Lola", "opts": {"wheel": False}},
        "parts": {"kind": "ServiceDesk", "at": [13, 0], "name": "Parts shop (Java)", "opts": {"shirt": "green", "skin": "mid", "hair": "#2a211b", "face": "left", "sign": "Parts"}},
        "helper": {"kind": "Visitor", "at": [0, 13], "name": "Helper", "tag": "over", "opts": {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "right"}},
        "ticket": {"kind": "LetterTray", "at": [0, 13], "name": "Ticket", "tag": "over", "opts": {"letters": 1}},
        "guest1": {"kind": "ServiceDesk", "at": [0, -13], "name": "Guest 1", "opts": {"sign": "Check", "shirt": "yellow", "skin": "light", "hair": "#5a3a24", "face": "right"}},
        "guest2": {"kind": "ServiceDesk", "at": [13, 0], "name": "Guest 2", "opts": {"sign": "Check", "shirt": "blue", "skin": "deep", "hair": "#1f1a17", "face": "left"}},
        "window": {"kind": "ServiceDesk", "at": [0, -13], "name": "Blocking door", "opts": {"sign": "Wait", "shirt": "yellow", "skin": "light", "hair": "#5a3a24", "face": "right"}},
        "later": {"kind": "ServiceDesk", "at": [13, 0], "name": "Future door", "opts": {"sign": "Ticket", "shirt": "blue", "skin": "deep", "hair": "#1f1a17", "face": "left"}},
        "t1": {"kind": "Crowd", "at": [0, -13], "name": "Virtual threads", "opts": {"people": 3, "face": "right"}},
        "t2": {"kind": "Crowd", "at": [13, 0], "name": "Reactor", "opts": {"people": 3, "from": 3, "face": "left"}},
    },
    "links": {
        "lk": ["lola", "kurt"], "kb": ["kurt", "bike"], "kp": ["kurt", "parts"], "hk": ["helper", "kurt", {"variant": "dashed"}],
        "tk": ["ticket", "kurt", {"variant": "dashed"}], "g1": ["kurt", "guest1"], "g2": ["kurt", "guest2"],
        "w1": ["window", "kurt"], "w2": ["later", "kurt"], "c1": ["t1", "kurt"], "c2": ["t2", "kurt"],
    },
    "steps": [
        # ---- part 0: await()
        {"part": 0, "title": "The parts shop gives Kurt only a ticket",
         "chips": ["A Java `CompletableFuture`", "A result that is not ready", "Kurt is the coroutine"],
         "show": ["lola", "kurt", "parts", "bike"],
         "beats": [
             {"say": "Tomorrow is the race, and the bicycle of Lola has no front wheel. Kurt repairs it in his bicycle shop.",
              "mark": ["bike"], "notes": [["left", "no front wheel", "danger"]]},
             {"say": "Kurt orders a wheel at the parts shop next door, and he gets only a ticket.",
              "mark": ["parts"], "move": [["kp", "req", 0], ["kp", "back", 1200, "back"]]},
             {"say": "The parts shop is Java code. In the code, the ticket is a `CompletableFuture`: an object for a result that is not ready.",
              "mark": ["parts"], "notes": [["right", "the ticket is a future", "sand"]]},
             {"say": "And Kurt is a coroutine in Kotlin. How does Kurt wait for the ticket, and what if Lola says stop?",
              "mark": ["kurt"], "notes": [["low", "Kurt is a coroutine", "sand"]]},
         ]},
        {"part": 0, "title": "A helper waits with the ticket, deaf to stops",
         "chips": ["`get()` on `Dispatchers.IO`", "One thread waits", "The cancel has no effect"],
         "show": ["lola", "kurt", "parts", "bike", "helper"],
         "code": {"title": "Start code of the lab", "lines": ["// wrong: a thread waits in get()", "withContext(Dispatchers.IO) {", "  bakery.loavesLeft(\"rye\").get()", "}"]},
         "beats": [
             {"say": "So his helper stands at the parts shop with the ticket. Now Kurt is free, and it looks clever.",
              "mark": ["helper"], "line": [1, 2], "move": [["hk", "ping", 0]]},
             {"say": "In the code, the helper is `get()` on `Dispatchers.IO`. It does not block the caller, but it blocks one thread for the full wait.",
              "mark": ["helper"], "line": [2], "notes": [["right", "get(): a thread waits", "danger"]]},
             {"say": "Then Lola calls: stop, that is the wrong wheel! But the helper waits, and nobody stops the order.",
              "mark": ["lola"], "move": [["lk", "kill", 0], ["hk", "ping", 900]], "notes": [["left", "the stop does not arrive", "danger"]]},
             {"say": "`get()` does not see a cancel. In the demo, the cancel came at one hundred milliseconds, and the coroutine ended only when the pie was ready.",
              "mark": ["helper"], "notes": [["low", "ended: 504 to 511 ms", "danger"]]},
         ]},
        {"part": 0, "title": "With await, a stop reaches the shop",
         "chips": ["`future.await()`", "A cancel goes to the future", "`asDeferred().await()` only waits"],
         "show": ["lola", "kurt", "parts", "bike", "ticket"],
         "code": {"title": "Output of FutureBridge", "lines": ["1. await() on a Java future,", "   then cancel the coroutine:", "  future cancelled: true", "2. asDeferred().await(), then cancel:", "  future cancelled: false", "4. get() on Dispatchers.IO, then cancel:", "  future cancelled: false, and the", "  coroutine ended after 511 ms"]},
         "beats": [
             {"say": "So Kurt puts the ticket on a nail and goes on with his work. In the code, that is `await()`.",
              "mark": ["ticket"], "move": [["tk", "ping", 0]], "notes": [["low", "the nail is await()", "sand"]]},
             {"say": "`await()` pauses the coroutine until the future is complete, so no thread waits.",
              "mark": ["kurt"], "notes": [["right", "no thread waits", "mint"]]},
             {"say": "Lola says stop, and Kurt tells the parts shop at once. A cancel of the coroutine cancels the future.",
              "mark": ["parts"], "line": [0, 1, 2], "move": [["lk", "kill", 0], ["kp", "kill", 900]], "notes": [["right", "future cancelled: true", "mint"]]},
             {"say": "`asDeferred().await()` only waits, and the future goes on. Use it for a future that more than one caller uses.",
              "mark": ["ticket"], "line": [3, 4], "notes": [["left", "asDeferred: only waits", "plain"]]},
             {"say": "With `get()`, the future was not cancelled. A cancel of a plain Java future only marks it, and its code decides if the work stops.",
              "mark": ["parts"], "line": [5, 6, 7], "notes": [["low", "a Java cancel only marks", "plain"]]},
             {"say": "If the future fails, `await()` throws the exception of the future itself, with no wrapper.",
              "mark": ["kurt"]},
         ]},
        # ---- part 1: future { }
        {"part": 1, "title": "Kurt gives the parts shop a ticket",
         "chips": ["`scope.future { }`", "The door owns its scope", "Two directions"],
         "show": ["kurt", "parts", "ticket", "bike"], "set": {"bike": {"wheel": True}},
         "code": {"title": "KitchenDoor.kt", "lines": ["class KitchenDoor(...) : AutoCloseable {", "  private val scope = CoroutineScope(", "    SupervisorJob() + Dispatchers.Default)", "  fun cookAsync(order: Order) =", "    scope.future { cook(order) }", "  override fun close() = scope.cancel()", "}"]},
         "beats": [
             {"say": "The correct wheel comes. And the parts shop asks: can Kurt repair some wheels for them?",
              "mark": ["parts"], "move": [["kp", "back", 0, "back"], ["kp", "req", 1200, "back"]]},
             {"say": "They know only tickets, so Kurt gives them one. In the code, that is `future { }`, for a caller in Java.",
              "mark": ["ticket"], "line": [3, 4], "move": [["kp", "back", 0]], "notes": [["low", "future { } for Java", "sand"]]},
             {"say": "`future { }` is a builder like `async`. It starts a coroutine in a scope, and returns the result as a `CompletableFuture`.",
              "mark": ["kurt"], "line": [1, 2, 4], "notes": [["left", "a coroutine in a scope", "plain"]]},
             {"say": "The link goes in two directions. The coroutine completes the future, and a cancel of the future cancels the coroutine.",
              "mark": ["ticket"], "notes": [["right", "a string in two directions", "mint"]]},
         ]},
        {"part": 1, "title": "They cut the string, and Kurt stops",
         "chips": ["`cancel(true)` from Java", "`orTimeout` cancels too", "`close()` stops each order"],
         "show": ["kurt", "parts", "ticket", "bike"], "set": {"bike": {"wheel": True}},
         "code": {"title": "FutureBridge and its Java twin", "lines": ["3. future { } for a Java caller,", "   who cancels it:", "  [kotlin] cooking leek was cancelled", "  future cancelled: true", "java: a Java timeout cancels Kotlin:", "  TimeoutException", "  [kotlin] cooking onion was cancelled"]},
         "beats": [
             {"say": "At noon, the parts shop throws the ticket away. With a usual ticket, Kurt works on until the evening.",
              "mark": ["kurt"], "set": {"ticket": {"letters": 0}}},
             {"say": "But a string goes from this ticket to his bench. They cut it, and Kurt stops.",
              "mark": ["kurt"], "set": {"ticket": {"letters": 0}}, "move": [["kp", "kill", 0, "back"]], "notes": [["right", "the cancel reaches Kurt", "mint"]]},
             {"say": "In the demo, a kitchen cooks soup for two hundred milliseconds. The Java caller cancelled the future after fifty, and the coroutine was cancelled.",
              "mark": ["parts"], "line": [0, 1, 2, 3]},
             {"say": "A Java `orTimeout` of fifty milliseconds also failed the future, and the coroutine got a cancel. With five hundred, the caller got thirty-five bowls.",
              "mark": ["parts"], "line": [4, 5, 6], "notes": [["low", "orTimeout: a cancel", "plain"]]},
             {"say": "And when Kurt closes the shop, all open orders stop. In the code, `close()` cancels the scope that the door owns.",
              "mark": ["kurt"], "notes": [["low", "close() cancels the scope", "sand"]]},
         ]},
        # ---- part 2: mono { }
        {"part": 2, "title": "The card in the window does no work",
         "chips": ["`mono { }` is cold", "Each subscriber runs it", "Four bridges"],
         "show": ["kurt", "guest1", "guest2"], "set": {"kurt": {"sign": "Card"}},
         "code": {"title": "ReactorBridge.kt", "lines": ["fun recipeMono(book, dish): Mono<Recipe> =", "  mono { book.recipe(dish) }", "suspend fun recipeNow(dish) =", "  recipeFromReactor(dish).awaitSingle()", "fun plates() = plateFlux().asFlow()", "fun temps() = temperatures().asFlux()"]},
         "beats": [
             {"say": "Some customers use Reactor. On a card in his window, Kurt wrote: a full check before the race.",
              "mark": ["kurt"]},
             {"say": "In Reactor, a `Mono` gives one value at most, and a `Flux` gives many. Neither does work before a subscriber comes.",
              "mark": ["kurt"], "notes": [["left", "Mono: one; Flux: many", "plain"]]},
             {"say": "In the code, the card is a `Mono` from `mono { }`. The card hangs there, and he checks nothing.",
              "mark": ["kurt"], "line": [0, 1], "notes": [["low", "the card: mono { }", "sand"]]},
             {"say": "Then a guest comes with the card, and Kurt does one check. A second guest comes with the same card, and Kurt does the full check again.",
              "mark": ["guest1", "guest2"], "move": [["g1", "back", 0], ["g2", "back", 1400]], "notes": [["right", "each subscriber: one run", "plain"]]},
             {"say": "The module has bridges both ways: `awaitSingle` for a `Mono` in suspend code, and `asFlow` and `asFlux` for streams.",
              "mark": ["kurt"], "line": [2, 3, 4, 5]},
         ]},
        {"part": 2, "title": "Each guest with the card gets a new check",
         "chips": ["Two lookups for two waits", "An empty `Mono`", "Do not wrap `runBlocking`"],
         "show": ["kurt", "guest1", "guest2"], "set": {"kurt": {"sign": "Card"}},
         "code": {"title": "Output of ReactorBridge", "lines": ["  built the Mono; nothing looked up yet", "  [kotlin] looking up soup", "  awaitSingle() -> soup: 40 minutes", "  [kotlin] looking up soup", "  awaitSingle() again -> soup", "  awaitSingle() threw NoSuchElement...", "  awaitSingleOrNull() -> null", "  [reactor] subscription cancelled"]},
         "beats": [
             {"say": "In the demo, the build did no lookup. Each `awaitSingle()` is a subscriber, and each one ran the coroutine.",
              "mark": ["guest1", "guest2"], "line": [0, 1, 2, 3, 4], "notes": [["right", "2 waits, 2 lookups", "plain"]]},
             {"say": "That is good for a check, because each bicycle is different. It is bad for work that you want one time only.",
              "mark": ["kurt"]},
             {"say": "A block that returns null gives an empty `Mono`. `awaitSingle()` throws for it, and `awaitSingleOrNull()` returns null.",
              "mark": ["guest2"], "line": [5, 6], "notes": [["low", "empty: awaitSingleOrNull", "plain"]]},
             {"say": "With `asFlow`, a `take` of three stopped the collector, and that cancelled the subscription.",
              "mark": ["kurt"], "line": [7], "notes": [["low", "take(3): a cancel", "mint"]]},
             {"say": "The start code of the lab wraps `runBlocking` in `Mono.justOrEmpty`. It does the lookup at once, one time, and a subscriber cannot cancel it.",
              "mark": ["kurt"], "notes": [["left", "runBlocking inside: wrong", "danger"]]},
         ]},
        # ---- part 3: doors for Java
        {"part": 3, "title": "Java cannot use a suspend function directly",
         "chips": ["A hidden `Continuation`", "Three doors", "One real function"],
         "show": ["kurt", "window", "later"],
         "code": {"title": "RoastKitchen.kt", "lines": ["suspend fun cook(dish: String): String", "// Java sees: Object cook(String,", "//   Continuation<? super String>)", "@JvmOverloads fun cookBlocking(", "  dish: String, limitMs: Long = 2_000) =", "  runBlocking { withTimeout(limitMs) {", "    cook(dish) } }", "fun cookAsync(dish) = scope.future { ... }"]},
         "beats": [
             {"say": "And some customers know neither cards nor tickets. How do they come in?",
              "mark": ["kurt"]},
             {"say": "The compiler adds a parameter to each suspend function. Java sees a result of type `Object` and a last parameter `Continuation`: the state of the coroutine.",
              "mark": ["kurt"], "line": [0, 1, 2], "notes": [["left", "Object and a Continuation", "danger"]]},
             {"say": "So keep one suspend function with the real code, and give Java thin doors to it. Kurt has one bench and two doors.",
              "mark": ["window", "later"], "notes": [["low", "one bench, thin doors", "sand"]]},
             {"say": "At the first door, you stand and wait until your bicycle is ready. That is `runBlocking`, with a limit.",
              "mark": ["window"], "line": [3, 4, 5, 6], "move": [["w1", "req", 0]], "notes": [["left", "blocking door", "plain"]]},
             {"say": "At the second door, you get a ticket and go home: that is `future { }`. A third door, `mono { }`, is for Reactor code.",
              "mark": ["later"], "line": [7], "move": [["w2", "req", 0]], "notes": [["right", "future door", "plain"]]},
             {"say": "Give each door its own name. `@JvmOverloads` makes a Java method for each default argument.",
              "mark": ["kurt"], "line": [3]},
         ]},
        {"part": 3, "title": "A guest leaves, and only one door tells Kurt",
         "chips": ["An interrupt at each door", "The future door does not stop", "The limit of the blocking door"],
         "show": ["kurt", "window", "later"],
         "code": {"title": "Output of BlockingDoor", "lines": ["2. an interrupt at the blocking door:", "  [kotlin] the roast was cancelled", "  InterruptedException after 129 ms", "3. an interrupt at get() of the future:", "  get() ended after 106 ms", "  [kotlin] the pie is ready", "4. the limit of the blocking door:", "  TimeoutCancellationException 306 ms"]},
         "beats": [
             {"say": "Now a guest must go away in the middle of the work. Java stops a thread with an interrupt.",
              "mark": ["window", "later"]},
             {"say": "At the first door, Kurt sees it and stops. The interrupt cancelled the coroutine, and `runBlocking` threw after one hundred four to one hundred twenty-nine milliseconds.",
              "mark": ["window"], "line": [0, 1, 2], "move": [["w1", "kill", 0]], "notes": [["left", "104 to 129 ms: stopped", "mint"]]},
             {"say": "At the second door, the guest goes away, but nobody tells Kurt. The interrupt only ended `get()`, and he cooked the pie to the end.",
              "mark": ["later"], "line": [3, 4, 5], "move": [["w2", "ping", 0]], "notes": [["right", "the pie still cooks", "danger"]]},
             {"say": "So at that door, you must say it: cancel the ticket, or close the door.",
              "mark": ["later"], "move": [["w2", "kill", 0]], "notes": [["right", "cancel the future", "plain"]]},
             {"say": "The door that blocks also has its limit. A dish of one second with a limit of three hundred milliseconds gave a timeout after about three hundred ten.",
              "mark": ["window"], "line": [6, 7], "notes": [["low", "timeout: 305 to 312 ms", "plain"]]},
         ]},
        # ---- part 4: choose a model
        {"part": 4, "title": "Three teams need the same time",
         "chips": ["`ThreeWays`", "Soup, roast and salad", "The roast sets the time"],
         "show": ["kurt", "t1", "t2"], "set": {"kurt": {"name": "Coroutines"}},
         "code": {"title": "Output of ThreeWays", "lines": ["coroutines: [soup, roast, salad]", "  took 306 ms on main", "virtual threads: [soup, roast, salad]", "  took 314 ms", "Dispatchers.IO: [soup, roast, salad]", "  took 314 ms"]},
         "beats": [
             {"say": "Then Lola asks a last question: which team is the fastest? Kurt laughs, because he tried it with three teams.",
              "mark": ["t1", "t2"], "move": [["c1", "req", 0], ["c2", "req", 0]]},
             {"say": "All three solve one problem. A program with many requests waits most of its time, and a platform thread for each wait costs too much.",
              "mark": ["kurt"], "notes": [["low", "the same problem", "plain"]]},
             {"say": "A virtual thread costs little while it waits, and a coroutine pauses at a `suspend` call. Reactor makes a chain of operators.",
              "mark": ["t1", "kurt", "t2"]},
             {"say": "The demo cooks soup for one hundred milliseconds, a roast for three hundred, and salad for two hundred, at the same time. Make a guess: which way wins?",
              "mark": ["kurt"]},
             {"say": "Each way needed the time of the roast, and no more: three hundred six to three hundred twenty milliseconds.",
              "mark": ["t1", "kurt", "t2"], "line": [0, 1, 2, 3, 4, 5], "notes": [["right", "306 to 320 ms each", "plain"]]},
         ]},
        {"part": 4, "title": "The form of the code decides, not speed",
         "chips": ["One limit with `withTimeoutOrNull`", "Each bridge is a risk", "The race starts"],
         "show": ["kurt", "t1", "t2"], "set": {"kurt": {"name": "Coroutines"}},
         "code": {"title": "ThreeWays.kt", "lines": ["withTimeoutOrNull(250) { coroutineScope {", "  val soup = async { cook(\"soup\", 100) }", "  val roast = async { cook(\"roast\", 300) }", "  ...", "} }", "", "[limit] the roast was cancelled", "with a limit of 250 ms: null, 263 ms"]},
         "beats": [
             {"say": "So look at the work. For plain calls that block, take virtual threads.",
              "mark": ["t1"], "notes": [["left", "calls that block: virtual threads", "mint"]]},
             {"say": "For one limit for some calls and a clean stop of each child, take coroutines. With a limit of two hundred fifty milliseconds, the roast got a cancel.",
              "mark": ["kurt"], "line": [0, 1, 2, 6, 7], "notes": [["low", "null: 255 to 263 ms", "mint"]]},
             {"say": "With virtual threads, the Java twin must cancel each dish by hand. Keep Reactor where the program already has it.",
              "mark": ["t2"], "notes": [["right", "keep Reactor where it is", "plain"]]},
             {"say": "Use one model in each part of the program. Each bridge in a call path is one more place where a cancel can stop.",
              "mark": ["kurt"], "notes": [["low", "each bridge: a risk", "danger"]]},
             {"say": "Then it is morning. Lola stands at the start, and her bicycle has two good wheels.",
              "remove": ["t1", "t2"], "add": ["lola", "bike", "parts"], "mark": ["bike"], "set": {"kurt": {"name": "Kurt"}, "bike": {"wheel": True, "flag": True}}},
             {"say": "In your code, look for a thread that waits with a ticket, and for a cancel that stops at a bridge.",
              "mark": ["kurt"], "set": {"kurt": {"name": "Kurt"}, "bike": {"wheel": True, "flag": True}}, "notes": [["low", "a thread with a ticket?", "sand"]]},
         ]},
    ],
}

out = ROOT / "content/story/co-11.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
