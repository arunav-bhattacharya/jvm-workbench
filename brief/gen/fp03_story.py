#!/usr/bin/env python3
"""The story video of fp-03, "Higher-order functions: functions in, functions out": writes content/story/fp-03.json
(rules: brief/STORY.md).

The plan:
- The place: your observatory, on the one night that a comet passes. Clouds come and go, and the telescope must take
  one good picture.
- The people: Myra (she gives the jobs: the code that calls) and Duncan (at the telescope: a higher-order function
  that takes the work on a card, or gives a card back).
- The stake: one picture of the comet, on one night only. A try that runs too early, a wrong name found at midnight,
  steps in the wrong order, an old note about the clouds, and a stop that ends the whole night.
- The steps of the idea: pass in the work, and not its result (retry, timed, the limit of work that is not safe to
  repeat); return a function that waits for the rest (gramsFor, the place of the lookup, currying); join two functions
  into one (andThen, the order, fold); keep the answers of a pure function (memoize, eggsIn, threads, the limits);
  inline removes the lambda object (56 bytes, non-local return, when not to inline) (the five parts, in order).
- The first fix that fails: retryValue with the page as a plain argument (the fetch runs before the loop).
- The turn: give the work as a lambda, and let the loop decide when to call it.
- The real thing: Retry, GramsFor, Compose, Memoize and InlineCost, with their real output.
- The cost or the limit: retry runs work that is not safe to repeat; memoize keeps old answers of an impure function
  and fills the memory; inline makes large class files and cannot help a stored lambda.
- The return: in the morning, the third try hangs on the wall, with the comet. In your code, look for a loop that you
  wrote three times with one different line, and make that line a lambda.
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


NIGHT = ["card", "duncan", "myra", "scope"]
PHOTO = NIGHT + ["photo"]

STORY = {
    "slug": "fp-03", "lesson": "fp-03", "section": 0,
    "title": "Give him the card: higher-order functions in, functions out",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric observatory at night. Duncan stands in the middle between a card on a stand and a large "
           "telescope. Myra waits in front. A picture or a notebook is at the right side.",
    "legend": [["an order or a picture", "req"], ["a try that fails", "kill"], ["a card", "mine"], ["a slow search", "slow"]],
    "view": {"wide": [-350, -226, 700, 450], "phone": [-170, -240, 340, 480]},
    "slots": {
        "left": {"wide": [-196, -206]}, "right": {"wide": [196, -206]},
        "low": {"wide": [0, 200]},
    },
    "things": {
        "card": {"kind": "NoteCard", "at": [-13, 0], "name": "The card", "tag": "over", "opts": {"title": "picture", "rows": ["open", "wait", "click"]}},
        "duncan": {"kind": "Person", "at": [0, 0], "name": "Duncan", "opts": {"shirt": "green", "skin": "light", "hair": "#a5632f", "face": "right"}},
        "myra": {"kind": "Person", "at": [0, -13], "name": "Myra", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right"}},
        "scope": {"kind": "Telescope", "at": [0, 13], "name": "Telescope"},
        "photo": {"kind": "NoteCard", "at": [13, 0], "name": "Picture", "opts": {"title": "picture", "blank": True, "color": "#a9c9ea"}},
        "book": {"kind": "LogBook", "at": [13, 0], "name": "Notebook", "opts": {"label": "stars", "lines": 0}},
        "desk": {"kind": "WorkTable", "at": [0, 0], "name": "Duncan", "opts": {"shirt": "green", "skin": "light", "hair": "#a5632f", "item": "papers"}},
        # added for the deeper steps
        "lamp": {"kind": "FloorLamp", "at": [13, 0], "name": "Lamp"},
    },
    "links": {
        "cd": ["card", "duncan"], "md": ["myra", "duncan"], "ds": ["duncan", "scope"], "dp": ["duncan", "photo"],
        "ck": ["card", "desk"], "mk": ["myra", "desk"], "ks": ["desk", "scope"], "kb": ["desk", "book"],
        "kp": ["desk", "photo"],
    },
    "steps": [
        # ---- part 0: pass in the work, and not its result
        {"part": 0, "title": "A picture is no job to try again",
         "chips": ["`retryValue(3, site.fetch(...))`", "The argument runs first", "The loop never starts"],
         "show": NIGHT, "set": {"scope": {"cloud": True}, "card": {"blank": True, "rows": [], "title": "old photo"}},
         "code": {"title": "Retry.kt, the wrong form", "lines": [
             "fun retryValue(times: Int, page: String)",
             "    : String { ... return page }",
             "",
             "retryValue(3, first.fetch(\"pancakes\"))",
             "",
             "retryValue: site timeout on call 1,",
             "  calls: 1"]},
         "beats": [
             B("Tonight a comet passes your observatory, one time only. Clouds come and go, and Myra wants one good picture.",
               mark=["scope", "myra"]),
             B("First she gives Duncan an old picture, and says: try three times. He looks at it, and there is nothing to try.",
               mark=["duncan", "card"], move=[["md", "req", 0]], notes=[["left", "nothing to try", "danger"]]),
             B("In code, the same mistake is a function with the fetched page as a plain argument.",
               mark=["card"], line=[0, 1]),
             B("Java and Kotlin compute an argument before the call. So the fetch runs before the loop starts.",
               mark=["card"], line=[3], notes=[["left", "nothing to try", "danger"], ["right", "the argument runs first", "plain"]]),
             B("The fake site had a timeout on its first two calls. The program stopped at the first timeout, with one call, and the loop did not start.",
               mark=["scope"], line=[5, 6], move=[["ds", "kill", 0]]),
         ]},
        {"part": 0, "title": "Give him a card with the work on it",
         "chips": ["`retry(3) { site.fetch(...) }`", "The loop calls the work", "`calls: 3`"],
         "show": NIGHT, "set": {"scope": {"cloud": True}},
         "flat": {"code": {"title": "Retry.kt", "lines": [
             "fun <T> retry(times: Int, block: () -> T): T {",
             "    var last: Exception? = null",
             "    repeat(times) { attempt ->",
             "        try { return block() }",
             "        catch (e: Exception) { last = e; println(...) }",
             "    }",
             "    throw IllegalStateException(\"gave up ...\", last)",
             "}",
             "",
             "retry(3) { site.fetch(\"pancakes\") }",
             "  attempt 1 failed: site timeout on call 1",
             "  attempt 2 failed: site timeout on call 2",
             "retry: page:pancakes, calls: 3"]}},
         "beats": [
             B("So Myra gives him a card with the work on it: open, wait, click. A cloud, and again a cloud, and then the comet.",
               line=[9]),
             B("In the code, the card is a lambda. Duncan is `retry`, and its parameter `block` has the type: no input, one result.",
               "In the code, the card is a lambda. Duncan is retry, and its parameter block has the type: no input, one result.",
               line=[0]),
             B("`retry` calls `block` when it wants, and as many times as it wants.",
               "Retry calls block when it wants, and as many times as it wants.",
               line=[2, 3, 4]),
             B("Two attempts failed with a timeout, and the third one gave the page. The site had three calls.",
               line=[10, 11, 12]),
             B("A function that takes a function, or returns one, is a higher-order function.", line=[0]),
             B("When the last argument is a lambda, you can write it after the parentheses. This is a trailing lambda.",
               line=[9]),
         ]},
        {"part": 0, "title": "Duncan does not read the card",
         "chips": ["`timed(label) { ... }`", "Java: `Supplier<T>.get()`", "Work that is not safe to repeat"],
         "show": PHOTO, "set": {"scope": {"star": True}, "photo": {"blank": False, "rows": ["", "comet", ""], "mark": "ok"}},
         "code": {"title": "Output of Retry", "lines": [
             "  fetch with retry took 1.62 ms",
             "",
             "Java: Supplier<T>.get() has no throws:",
             "  unreported exception IOException;",
             "  must be caught or declared to be thrown",
             "",
             "eggs taken for one egg: 2"]},
         "beats": [
             B("A second such function is `timed`, and it prints the time of any work. Around `retry`, it printed one point six two milliseconds.",
               "A second such function is timed, and it prints the time of any work. Around retry, it printed one point six two milliseconds.",
               mark=["duncan"], line=[0], notes=[["left", "1.54 to 1.63 ms in 4 runs", "plain"]]),
             B("Java uses a `Supplier`, and calls it with `get`. That method has no throws, so work with a checked exception does not compile.",
               "Java uses a Supplier, and calls it with get. That method has no throws, so work with a checked exception does not compile.",
               mark=["card"], line=[2, 3, 4]),
             B("For such work, use a `Callable`.", "For such work, use a Callable.", mark=["card"]),
             B("And Duncan does not read the card. That is the limit.", mark=["duncan", "card"]),
             B("The demo retried work that takes an egg and then fails one time. It took two eggs for one egg.",
               mark=["card"], line=[6], notes=[["right", "two eggs for one", "danger"]]),
             B("So retry only work that is safe to do again. Can Duncan also give a card back?",
               mark=["myra"], notes=[["low", "retry only safe work", "sand"]]),
         ]},
        # ---- part 1: return a function that waits for the rest
        {"part": 1, "title": "Fill in the star now, and the time later",
         "chips": ["`gramsFor(\"honey\")`", "It waits for the rest", "One lookup, at once"],
         "show": NIGHT, "set": {"card": {"title": "star", "rows": ["Vega", "time: ?", ""]}},
         "code": {"title": "GramsFor.kt", "lines": [
             "fun gramsFor(ingredient: String)",
             "    : (Int) -> Int {",
             "  val perLiter =",
             "    WEIGHT_PER_LITER.getValue(ingredient)",
             "  return { ml -> ml * perLiter / 1_000 }",
             "}",
             "gramsFor(\"honey\")(250)  = 355",
             "jugs.map(honey) = [142, 355, 1420]"]},
         "beats": [
             B("He can: at sunset, Duncan fills in the star on a card. The card waits for the time.",
               mark=["card", "duncan"], move=[["cd", "mine", 0]]),
             B("In the code of the lesson, a jug gives milliliters, and a scale gives grams. The ingredient stays the same, and the volume changes.",
               mark=["card"], line=[0, 1]),
             B("So `gramsFor` takes the ingredient, and returns a function that waits for the volume.",
               "So grams for takes the ingredient, and returns a function that waits for the volume.",
               mark=["card"], line=[0, 1, 4]),
             B("Honey with two hundred fifty milliliters gave three hundred fifty-five grams. You can also give the converter to `map`.",
               "Honey with two hundred fifty milliliters gave three hundred fifty-five grams. You can also give the converter to map.",
               mark=["card"], line=[6, 7], notes=[["right", "honey(250) = 355", "plain"]]),
             B("To fix some of the arguments is partial application.",
               mark=["card"], notes=[["right", "honey(250) = 355", "plain"], ["low", "partial application", "sand"]]),
         ]},
        {"part": 1, "title": "Look it up at once, and an error comes early",
         "chips": ["The lookup outside the lambda", "`gramsForLate(\"sand\")`", "An error at midnight"],
         "show": NIGHT, "set": {"card": {"title": "star", "rows": ["Vegga", "time: ?", ""], "mark": "bad"}},
         "code": {"title": "Output of GramsFor", "lines": [
             "gramsFor(\"sand\"):",
             "  Key sand is missing in the map.",
             "gramsForLate(\"sand\"): no error",
             "gramsForLate(\"sand\")(250):",
             "  Key sand is missing in the map.",
             "",
             "curriedGrams(\"flour\")(500) = 265"]},
         "beats": [
             B("Duncan looks up the star at once. If the name is wrong, he sees it at sunset, with tea in his hand.",
               mark=["duncan", "card"], line=[0, 1], notes=[["left", "an error at sunset", "mint"]]),
             B("In the code, the lookup is outside the lambda. So it runs one time, when you make the converter.",
               mark=["card"], line=[0, 1]),
             B("If he looks it up only with the time, the same mistake comes at midnight, under the comet.",
               mark=["scope"], move=[["ds", "kill", 0]], line=[2, 3, 4], notes=[["left", "an error at sunset", "mint"], ["right", "an error at midnight", "danger"]]),
             B("`gramsForLate` has the lookup inside the lambda. Sand gave no error at first, and an error at the first use.",
               "Grams for late has the lookup inside the lambda. Sand gave no error at first, and an error at the first use.",
               mark=["card"], line=[2, 3, 4]),
             B("So build the converters when the app starts. Then a wrong name stops the start, and not the dinner.",
               mark=["myra"]),
             B("Currying is a related idea: a chain of functions with one argument each. In Kotlin, a short lambda usually reads better.",
               mark=["card"], line=[6]),
         ]},
        # ---- part 2: join two functions into one
        {"part": 2, "title": "First zoom and then cut, or the comet is gone",
         "chips": ["`first andThen second`", "Left to right, one result", "A wrong order with no error"],
         "show": PHOTO, "set": {"card": {"title": "steps", "rows": ["zoom", "less light", "cut"]}, "scope": {"star": True}},
         "code": {"title": "Compose.kt", "lines": [
             "infix fun <A, B, C> ((A) -> B).andThen(",
             "  next: (B) -> C): (A) -> C =",
             "  { a -> next(this(a)) }",
             "val sugar = forSixGuests andThen",
             "  tenPercentLess andThen atMostTheBag",
             "",
             "recipe says 200 g -> 250 g",
             "  (cap first: 270 g)"]},
         "beats": [
             B("Each picture goes through three steps: zoom in, take light away, and cut it to the size of the frame.",
               mark=["card"], move=[["dp", "req", 0]]),
             B("One night, Duncan cuts first, and then he zooms. The picture is too large for its frame.",
               mark=["photo"], set={"photo": {"mark": "bad"}}, notes=[["left", "cut first: too large", "danger"]]),
             B("In the code, `andThen` joins two functions into one. It runs the first, and gives its result to the second.",
               "In the code, and then joins two functions into one. It runs the first, and gives its result to the second.",
               mark=["card"], line=[0, 1, 2], set={"photo": {"mark": "bad"}}),
             B("To join functions in this way is composition. Read it from left to right.",
               mark=["card"], line=[3, 4], set={"photo": {"mark": "bad"}}, notes=[["low", "composition", "sand"]]),
             B("The recipe is for four people, you cook for six, you want ten percent less sugar, and the bag has two hundred fifty grams.",
               mark=["card"], line=[3, 4], set={"photo": {"mark": "bad"}}),
             B("For two hundred grams, the correct order gave two hundred fifty. With the cap first, it gave two hundred seventy, and the bag does not have that.",
               mark=["photo"], line=[6, 7], set={"photo": {"mark": "bad"}}, notes=[["right", "cap first: 270 g", "danger"]]),
         ]},
        {"part": 2, "title": "A small test hides the wrong order",
         "chips": ["`steps.fold(...)`", "The compiler checks each joint", "No `compose` in Kotlin"],
         "show": PHOTO, "set": {"card": {"title": "steps", "rows": ["zoom", "less light", "cut"]}, "scope": {"star": True}, "photo": {"mark": "ok"}},
         "code": {"title": "Compose.kt", "lines": [
             "recipe says 100 g -> 135 g",
             "  (cap first: 135 g)",
             "",
             "val wrong = tenPercentLess compose ...",
             "// Unresolved reference 'compose'",
             "val fromList = steps.fold({ x: Int -> x })",
             "  { acc, step -> acc andThen step }",
             "fromList(200) = 250"]},
         "beats": [
             B("With a small picture, nobody sees the mistake. A test with one hundred grams gave one hundred thirty-five in the two orders.",
               mark=["myra"], line=[0, 1], notes=[["left", "100 g: no difference", "danger"]]),
             B("In Java, `andThen` and `compose` are methods of `Function`. The Kotlin standard library has none for function types.",
               "In Java, and then and compose are methods of Function. The Kotlin standard library has none for function types.",
               mark=["card"], line=[3, 4]),
             B("So the lesson writes its own `andThen`, in one line. The word `infix` lets you write it between the two functions.",
               "So the lesson writes its own and then, in one line. The word infix lets you write it between the two functions.",
               mark=["card"]),
             B("A list of steps can become one function too. Start with the function that returns its input, and join each step with `fold`.",
               "A list of steps can become one function too. Start with the function that returns its input, and join each step with fold.",
               mark=["card"], line=[5, 6, 7], notes=[["right", "fromList(200) = 250", "mint"]]),
             B("The types must fit: the result type of the first is the input type of the second. The compiler checks each joint.",
               mark=["card"]),
             B("Then Myra asks for the same star again.", mark=["myra"]),
         ]},
        # ---- part 3: keep the answers of a pure function
        {"part": 3, "title": "A notebook saves a slow search",
         "chips": ["`memoize(::kcalPer100g)`", "One search for each star", "5 lookups or 2"],
         "show": ["card", "desk", "myra", "scope", "book"], "set": {"card": {"title": "star", "rows": ["where?", "", ""]}},
         "code": {"title": "Memoize.kt", "lines": [
             "fun <A : Any, R : Any> memoize(f: (A) -> R)",
             "    : (A) -> R {",
             "  val cache = ConcurrentHashMap<A, R>()",
             "  return { a ->",
             "    cache.computeIfAbsent(a) { f(it) } }",
             "}",
             "plain     lookups: 5, 275 ms",
             "memoized  lookups: 2, 110 ms"]},
         "beats": [
             B("Duncan searched for that star one hour ago, and each search is slow. Now he writes each place in a notebook.",
               mark=["book"], set={"book": {"lines": 2}}, move=[["ks", "slow", 0], ["kb", "req", 1800]]),
             B("The next time, he opens the notebook, and the telescope can rest.",
               mark=["desk", "book"], set={"book": {"lines": 2}}, move=[["kb", "ping", 0]]),
             B("In the code, `memoize` takes a function, and returns one with the same type. It keeps each answer in a map.",
               "In the code, memoize takes a function, and returns one with the same type. It keeps each answer in a map.",
               mark=["book"], set={"book": {"lines": 2}}, line=[0, 1, 2]),
             B("The lambda captures the map, so each memoized function has its own map. The caller sees no difference, except the time.",
               mark=["book"], set={"book": {"lines": 2}}, line=[3, 4]),
             B("The demo had a food table with a search time of fifty milliseconds. Five questions for two foods gave two lookups in place of five.",
               mark=["book"], set={"book": {"lines": 2}}, line=[6, 7], notes=[["right", "2 lookups, 110 ms", "mint"]]),
         ]},
        {"part": 3, "title": "Right for stars, wrong for clouds",
         "chips": ["`eggsIn(\"fridge\")`", "`computeIfAbsent`: one step", "An old answer"],
         "show": ["card", "desk", "myra", "scope", "book"], "set": {"card": {"title": "star", "rows": ["where?", "", ""]}, "book": {"lines": 3}},
         "code": {"title": "Output of Memoize", "lines": [
             "eggs in the fridge, memoized: 6",
             "after the omelette, memoized: 6,",
             "  correct: 2",
             "8 threads, computeIfAbsent: 1 lookup(s)",
             "8 threads, look and store:  8 lookup(s)",
             "sumTo(20): IllegalStateException:",
             "  Recursive update"]},
         "beats": [
             B("Then he writes down the clouds too. He reads: clear sky, and Myra stands in the rain.",
               mark=["myra", "book"], set={"scope": {"cloud": True}}, notes=[["left", "an old answer", "danger"]]),
             B("In the code, `eggsIn` reads a number that changes. The memoized form gave six eggs, then somebody made an omelette.",
               "In the code, eggs in reads a number that changes. The memoized form gave six eggs, then somebody made an omelette.",
               mark=["book"], set={"scope": {"cloud": True}}, line=[0]),
             B("The memoized form gave six again, and the correct answer was two. Keep answers only for a pure function: stars stay, and clouds do not.",
               mark=["book"], set={"scope": {"cloud": True}}, line=[1, 2], notes=[["left", "an old answer", "danger"], ["right", "only a pure function", "sand"]]),
             B("Eight threads asked for one food at the same moment. `computeIfAbsent` is one step, and the table had one lookup.",
               "Eight threads asked for one food at the same moment. Compute if absent is one step, and the table had one lookup.",
               mark=["desk"], line=[3]),
             B("With look, and then store, in two steps, it had eight lookups.", mark=["desk"], line=[4]),
             B("The map keeps each answer until the end. And a function must not call its own memoized form.",
               mark=["book"], line=[5, 6]),
         ]},
        # ---- part 4: inline removes the lambda object
        {"part": 4, "title": "For a small job, she writes no card",
         "chips": ["`inline fun measuredInline(block)`", "Body and lambda are copied", "56 bytes for each call"],
         "show": ["card", "duncan", "myra", "scope", "lamp"], "set": {"card": {"title": "lamp", "rows": ["turn it", "down", ""]}, "scope": {"star": True}},
         "code": {"title": "Output of InlineCost", "lines": [
             "fun <T> measured(block: () -> T): T",
             "inline fun <T> measuredInline(...)",
             "",
             "with a lambda object: 56 bytes",
             "  for each call",
             "inline:               0 bytes",
             "with a lambda object, after",
             "  5,000,000 calls: 0 bytes"]},
         "beats": [
             B("And what do all these cards cost? One sheet for each, so for a small job, such as the lamp, Myra writes no card, and does it herself.",
               mark=["myra", "lamp"]),
             B("In the code, a lambda is an object, and a variable that it changes goes into a box.",
               mark=["card"], line=[0]),
             B("The demo counted the bytes for each call. With a lambda object, it was fifty-six bytes: the lambda and the box.",
               mark=["card"], line=[3, 4], notes=[["left", "56 bytes for each call", "plain"]]),
             B("Write `inline` before a small function that takes a lambda. The compiler copies the function and the lambda into the caller.",
               "Write inline before a small function that takes a lambda. The compiler copies the function and the lambda into the caller.",
               mark=["myra"], line=[1], notes=[["left", "56 bytes for each call", "plain"], ["right", "inline: 0 bytes", "mint"]]),
             B("No object is left, from the first call. After five million calls, the JIT compiler also removed the object.",
               mark=["myra"], line=[5, 6, 7]),
             B("So `inline` is a promise of the compiler. Without it, you hope for the JIT compiler.",
               "So inline is a promise of the compiler. Without it, you hope for the JIT compiler.",
               mark=["myra"], notes=[["low", "inline: a promise", "sand"]]),
         ]},
        {"part": 4, "title": "A return in it leaves the whole function",
         "chips": ["`return` in `forEach`", "A non-local return", "Large class files"],
         "show": ["card", "duncan", "myra", "scope", "lamp"], "set": {"card": {"title": "lamp", "rows": ["turn it", "down", ""]}, "scope": {"star": True}},
         "code": {"title": "InlineCost and the lesson", "lines": [
             "firstHeavy: looked at 50 and 250,",
             "  not at 30",
             "return          // leaves the function",
             "return@forEach  // leaves the lambda",
             "",
             "measured { return }",
             "// 'return' is prohibited here."]},
         "beats": [
             B("But a `return` in it leaves the whole function. Myra says stop for the lamp, and the whole night is over.",
               "But a return in it leaves the whole function. Myra says stop for the lamp, and the whole night is over.",
               mark=["myra", "duncan"], move=[["md", "kill", 0]], notes=[["right", "the night is over", "danger"]]),
             B("`forEach` and `repeat` are inline. So a `return` in their lambda leaves the function around it: a non-local return.",
               "For each and repeat are inline. So a return in their lambda leaves the function around it: a non-local return.",
               mark=["card"], line=[0, 1, 2]),
             B("With return at for each, you leave only the lambda, and the loop goes on.", mark=["card"], line=[3]),
             B("In Java, a `return` in a `forEach` lambda always leaves only the lambda. Look for this difference when you move code from Java.",
               "In Java, a return in a for each lambda always leaves only the lambda. Look for this difference when you move code from Java.",
               mark=["duncan"]),
             B("Do not write `inline` on each function. The compiler copies the body to each call, so a large body makes large class files.",
               "Do not write inline on each function. The compiler copies the body to each call, so a large body makes large class files.",
               mark=["card"], notes=[["left", "large class files", "plain"]]),
             B("And it cannot help when you store the lambda, as `memoize` does. Then an object is necessary.",
               "And it cannot help when you store the lambda, as memoize does. Then an object is necessary.",
               mark=["card"]),
         ]},
        {"part": 4, "title": "Make the one different line a card",
         "chips": ["A loop written three times", "One line is different", "Work that is not safe to repeat"],
         "show": PHOTO, "set": {"scope": {"star": True}, "photo": {"blank": False, "rows": ["", "comet", ""], "mark": "ok"}},
         "beats": [
             B("In the morning, the third try hangs on the wall, with the comet.",
               mark=["photo"], move=[["dp", "req", 0]], notes=[["right", "the comet", "mint"]]),
             B("Give the work as a card, and let the loop decide when to run it. A function can also give back a card that waits for the rest.",
               mark=["card", "duncan"]),
             B("Join cards with `andThen` in the right order, keep answers only for a pure function, and make small helpers `inline`.",
               "Join cards with and then in the right order, keep answers only for a pure function, and make small helpers inline.",
               mark=["card"]),
             B("In your code, look for a loop that you wrote three times, with one different line. Make that line a lambda.",
               mark=["myra"], notes=[["low", "one different line?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/fp-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
