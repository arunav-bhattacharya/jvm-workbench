#!/usr/bin/env python3
"""The story video of flow-06, "Errors, completion, retries and timeouts": writes content/story/flow-06.json
(rules: brief/STORY.md).

The plan:
- The place: your petrol station on a long road in the desert. A tow firm far away, a desk with a telephone.
- The people: Linda (at the desk: the operators between the upstream and the collector, first catch), Gavin (his car
  is dead, and his sister marries this afternoon: the collector). You, at night, for the background job.
- The stake: Gavin must get to the wedding. A wrong part, a wrong count, a wait with no end, or a failure that nobody
  hears costs him the afternoon.
- The steps of the idea: catch gets the failures from above it and checks who threw (part 1); retry collects the flow
  again from the top, and retryWhen adds a backoff (part 2); onCompletion gets the cause of the end, and a good stop has
  a cause (part 3); a timeout above the retry limits one call, below it all calls, then a backup (part 4); in a
  background job a timeout is silent, so translate it (part 5).
- The first fix that fails: Linda phones again and reads her list from the top (five parts for three); the board counts
  each stop as a failure; one limit for each call still uses too much of the afternoon; at night the job ends and the
  board shows old news.
- The turn: catch asks who threw; the code after a retry accepts a copy; a CancellationException is a stop; a limit
  for all calls below the retry; translate the timeout into an exception of your own.
- The real thing: CatchNet and myCatch, RetryReplay and the backoff, CompletionCauses, FlakyBakery, SilentTimeout, in
  code panels with the output of the test Mac (virtual time).
- The cost or the limit: a caught exception ends the upstream; a retry repeats values; onCompletion sees and does not
  stop; the translated failure cancels the scope unless it has a SupervisorJob.
- The return: Gavin dances at the wedding. In your code, look for a timeout that can end with no word.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/flow-06.json").read_text())["stage"]

ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n):
    n = int(n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + words(n % 100))
    return words(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + words(n % 1000))


SAY = {
    "retry(3)": "retry of three", "retry(2)": "retry of two", "retry(0)": "retry of zero", "timeout(300.milliseconds)":
    "a timeout of three hundred milliseconds", "timeout(1.seconds)": "a timeout of one second", "@FlowPreview": "flow preview",
    "first()": "first", "single()": "single", "take(1)": "take of one", "IOException": "I O exception",
    "launchIn": "launch in", "CoroutineExceptionHandler": "coroutine exception handler", "null": "null",
}


def speak(c):
    if c in SAY:
        return SAY[c]
    c = re.sub(r"\d+", lambda m: " " + words(m.group(0)) + " ", c)
    c = c.replace("()", "").replace("(", " ").replace(")", " ").replace(".", " ").replace("{", " ").replace("}", " ")
    c = re.sub(r"([a-z])([A-Z])", r"\1 \2", c)
    return re.sub(r"\s+", " ", c).lower().strip()


def B(say, voice=None, **kw):
    b = {"say": say}
    v = voice or re.sub(r"`([^`]*)`", lambda m: speak(m.group(1)), say)
    if v != re.sub(r"`([^`]*)`", r"\1", say):
        b["voice"] = v
    b.update(kw)
    return b


THINGS = dict(ST["things"])
LINKS = dict(ST["links"])
SLOTS = dict(ST["slots"])
SLOTS["mid"] = {"wide": [0, -186]}

BASE = ["firm", "linda", "gavin", "pumps"]

STORY = {
    "slug": "flow-06", "lesson": "flow-06", "section": 0,
    "title": "A desk on a desert road: catch, retry, onCompletion and timeouts",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: catch
        {"part": 0, "title": "Gavin's car is dead, and the wedding is today",
         "chips": ["A petrol station in the desert", "A call to a far service", "A failure on the way"],
         "show": ["pumps", "gavin", "linda"],
         "beats": [
             B("Your petrol station stands on a long road in the desert. Gavin's car is dead, and his sister marries this afternoon.",
               mark=["gavin"], notes=[["right", "the wedding: this afternoon", "plain"]]),
             B("Linda sits at the desk with the telephone. She calls a tow firm far away for help.",
               mark=["linda"], add=["firm"], set={"linda": {"talk": True}}, move=[["fl", "ping", 300, "back"]]),
             B("In the code, the tow firm is the upstream: the code above an operator. Gavin is the collector, at the end of the chain.",
               mark=["firm", "gavin"], notes=[["left", "the firm is the upstream", "sand"]]),
             B("The line can fail, the firm can be slow, and nobody can answer. What does Linda do then?",
               mark=["linda"]),
         ]},
        {"part": 0, "title": "The firm does not answer, and Linda sends an old car",
         "chips": ["`catch { emit(...) }`", "The upstream fails, `catch` runs", "A timeout is caught too"],
         "show": BASE + ["loan"],
         "code": {"title": "Output of CatchNet", "lines": [
             "how the flow ends        catch runs", "the call throws IOException     yes",
             "it throws CancellationException yes", "withTimeout ends the call       yes",
             "the diner drops a plate         no", "the caller's job is cancelled   no"]},
         "beats": [
             B("Linda phones the tow firm, and nobody answers. So she gives Gavin the keys of an old car.",
               mark=["linda"], set={"linda": {"talk": True}}, move=[["fl", "ping", 200, "back"], ["fl", "kill", 1400], ["al", "req", 2600], ["lg", "req", 3600]]),
             B("In the code, Linda is `catch`. The old car is the value that she sends with `emit`.",
               mark=["loan"], notes=[["left", "the upstream fails: catch runs", "mint"]]),
             B("A test program ended a flow in five ways. When the call threw an `IOException`, `catch` ran.",
               mark=["linda"], line=[0, 1]),
             B("A limit of fifty milliseconds ended a call of one hundred. `catch` ran for that timeout too, although a timeout is a cancel exception.",
               mark=["linda"], line=[2, 3]),
             B("So `catch` does not sort the exceptions by type. It asks a different question: who threw?",
               mark=["linda"], line=[4, 5]),
         ]},
        {"part": 0, "title": "If Gavin drives into the sand, Linda does nothing",
         "chips": ["`catch` checks who threw", "A failure of the collector passes", "An action for a failed collector"],
         "show": BASE + ["loan"],
         "code": {"title": "myCatch, by hand", "lines": [
             "var fromDownstream: Throwable? = null", "try { collect { v -> try { emit(v) }",
             "  catch (e: Throwable) {", "    fromDownstream = e; throw e } } }", "catch (e: Throwable) {",
             "  if (e === fromDownstream) throw e", "  // own job cancelled: throw e", "  action(e) }"]},
         "beats": [
             B("If Gavin drives the old car into the sand, Linda does nothing. That failure is his.",
               mark=["gavin"], set={"gavin": {"sad": True}}, notes=[["right", "the collector fails: no catch", "danger"]]),
             B("In the code, an exception from the collector goes past `catch` to the caller. The cancel of its own job also goes past.",
               mark=["gavin"], line=[5, 6]),
             B("A hand-made `catch` shows how. It puts its own `try` around `emit`, and it keeps the exception that comes out of it.",
               mark=["linda"], line=[1, 2, 3]),
             B("That exception is from the collector, so it goes on. Each other exception is from the upstream, and it goes to your action.",
               mark=["linda"], line=[5, 7]),
             B("A version with no check sent the old car to a Gavin who had already failed. The flow stopped it: flow exception transparency is violated.",
               mark=["linda"], notes=[["left", "no check: violated", "danger"]]),
             B("A caught exception also ends the upstream. For one, two and three, with a failure on two, the list was one and minus one, and the three never came.",
               mark=["firm"], set={"gavin": {"sad": False}}),
         ]},
        # ---- part 1: retry
        {"part": 1, "title": "Linda phones again, and gets five parts for three",
         "chips": ["`retry(3)`", "The flow starts from the top", "The same value two times"],
         "callout": ["warn", "Careful", "Make the code after a `retry` safe for the same value two times."],
         "show": BASE + ["list"],
         "code": {"title": "Output of RetryReplay", "lines": [
             "note.retry(3).toList()", "[flour, eggs, flour, eggs, butter]", "",
             "always fails, retry(2):  3 collections", "the collector throws:    1 collection",
             "retry(0): Expected positive amount", "  of retries, but had 0"]},
         "beats": [
             B("Can Linda not simply phone again? She needs three parts from the firm: a tyre, a belt and a battery.",
               mark=["list"], set={"linda": {"talk": True}}),
             B("The line breaks after the second part. She phones again, and she reads her list from the top.",
               mark=["linda"], move=[["fl", "ping", 200, "back"], ["fl", "kill", 1300], ["fl", "ping", 2400, "back"]]),
             B("The truck brings five parts, and she ordered three. The tyre and the belt came two times.",
               mark=["firm"], set={"firm": {"load": 5}, "linda": {"talk": False}}, move=[["fl", "req", 200]], line=[0, 1],
               notes=[["left", "5 parts for 3", "danger"]]),
             B("In the code, this is `retry`: when the upstream fails, it collects the upstream again. A cold flow starts at the top for each collector.",
               mark=["list"], line=[0, 1]),
             B("Count the collections, and not the retries. For a source that always fails, `retry(2)` made three collections.",
               mark=["firm"], line=[3]),
             B("When the collector threw, `retry` did nothing, and the caller saw the exception. `retry(0)` failed at once.",
               mark=["gavin"], line=[4, 5, 6]),
         ]},
        {"part": 1, "title": "Each wait before a new call is longer",
         "chips": ["`retryWhen { cause, attempt -> }`", "A backoff: 100, 200, 400 ms", "A copy of a value"],
         "show": BASE + ["list"], "set": {"firm": {"load": 5}},
         "code": {"title": "Measured on the test Mac", "lines": [
             "retryWhen { cause, attempt ->", "  val retry = cause is IOException", "    && attempt < 3",
             "  if (retry) delay(100L shl attempt)", "  retry }", "", "calls at 0, 100, 300, 700 ms",
             "then the original IOException"]},
         "beats": [
             B("`retry` uses `retryWhen`. Its lambda gets the cause and an attempt number, which is zero for the first failure.",
               mark=["linda"], line=[0]),
             B("A `delay` in the lambda is a backoff: a longer wait before each new call. Here the waits are one hundred, two hundred and four hundred milliseconds.",
               mark=["linda"], line=[3], move=[["fl", "ping", 200, "back"], ["fl", "ping", 1200, "back"], ["fl", "ping", 2400, "back"]]),
             B("For a firm that never answers, the calls came at zero, one hundred, three hundred and seven hundred milliseconds. Then the original exception came out.",
               mark=["firm"], line=[6, 7], notes=[["left", "0, 100, 300, 700 ms", "plain"]]),
             B("Reactor ends with a different type, and it adds jitter, a random part of each wait. In Flow, you write that policy.",
               mark=["linda"]),
             B("And the parts that came two times? A mark next to each part that came is enough.",
               mark=["list"], notes=[["right", "keep ids, skip copies", "mint"]]),
             B("Code that gives the same result for one copy or two copies of a value is idempotent. Put such code after each retry.",
               mark=["list"]),
         ]},
        # ---- part 2: onCompletion
        {"part": 2, "title": "Five good calls, and the board says five failures",
         "chips": ["`onCompletion { cause -> }`", "A stop also has a cause", "A good order in the wrong row"],
         "show": BASE + ["calls"],
         "code": {"title": "CompletionCauses.kt", "lines": [
             "loaves(kind)", "  .onCompletion { cause ->", "    if (cause == null) tally.ok()", "    else tally.failed(cause) }",
             "  .first()", "", "ok=0 failed=5"]},
         "beats": [
             B("Linda has a board for good calls and failed calls. Gavin needs one truck, so she hangs up after the first truck.",
               mark=["calls"], move=[["fl", "req", 200], ["lg", "req", 1400]]),
             B("Five calls each get a truck. Make a guess: what does the board say?",
               mark=["calls"]),
             B("It says five failed calls, and no good call.",
               mark=["calls"], set={"calls": {"rows": ["good 0", "failed 5"]}}, move=[["lc", "kill", 200]], line=[6],
               notes=[["left", "ok=0 failed=5", "danger"]]),
             B("In the code, the board is `onCompletion`. It runs one time, when the flow ends, and it gets the cause of the end.",
               mark=["calls"], line=[1, 2, 3]),
             B("`first()` stops the upstream with an exception, as `take` does. So the board saw an exception in each good order.",
               mark=["linda"], line=[4]),
         ]},
        {"part": 2, "title": "A stop is not a failure",
         "chips": ["`null`, a cancel, or a failure", "Read the cause in this order", "`onCompletion` stops nothing"],
         "show": BASE + ["calls"], "set": {"calls": {"rows": ["good 0", "failed 5"]}},
         "code": {"title": "Output of CompletionCauses", "lines": [
             "how the flow ended      cause", "no failure              null", "the upstream threw      IOException",
             "the collector threw     IllegalState...", "above take(1), first()  AbortFlowException",
             "below take(1)           null", "the job was cancelled   JobCancellation..."]},
         "beats": [
             B("Above `take(1)` or `first()`, the cause is an abort flow exception. Below `take(1)`, the cause is null.",
               mark=["calls"], line=[4, 5]),
             B("The abort flow exception is a cancel exception. So read the cause in this order: null is good, a cancel exception is a stop, and each other type is a failure.",
               mark=["calls"], line=[1, 2, 4]),
             B("With that third branch, the board said five stops and no failure.",
               mark=["calls"], set={"calls": {"rows": ["stop 5", "failed 0"]}}, notes=[["right", "stopped=5 failed=0", "mint"]]),
             B("`onCompletion` sees an exception, but it does not stop it. For a value in its place, use `catch`.",
               mark=["linda"]),
             B("On an empty flow, `first()` threw: no such element. On two values, `single()` threw too.",
               mark=["calls"]),
             B("But what about a firm that is only slow?", mark=["firm"]),
         ]},
        # ---- part 3: timeouts
        {"part": 3, "title": "A limit for each call still costs the afternoon",
         "chips": ["`timeout(300.milliseconds)`", "Above the retry: each call", "The predicate must name it"],
         "show": BASE + ["second"],
         "code": {"title": "Output of FlakyBakery", "lines": [
             "each call needs 1,000 ms", "", ".timeout(300.milliseconds)  // each call", ".retryWithBackoff()",
             "", "calls at 0, 400, 900, 1,600 ms", "backup at 1,900 ms", "the loaf at 1,930 ms"]},
         "beats": [
             B("The firm is very slow today: each call needs one thousand milliseconds. Linda gives each call a limit of three hundred, waits, and phones again.",
               mark=["linda"], set={"linda": {"talk": True}}, line=[0, 2, 3], move=[["fl", "ping", 200, "back"], ["fl", "ping", 1300, "back"], ["fl", "ping", 2400, "back"]]),
             B("In the code, this limit stands above the retry. Each call ended at its three hundred milliseconds, and `retryWhen` got the timeout.",
               mark=["linda"], line=[2]),
             B("The predicate must name it. A timeout is a timeout cancellation exception, and not an `IOException`.",
               mark=["linda"], notes=[["left", "name both types", "sand"]]),
             B("Four calls and three waits use too much of the afternoon. She calls the second firm only at one thousand nine hundred milliseconds.",
               mark=["gavin"], line=[5, 6, 7], notes=[["right", "the truck at 1,930 ms", "danger"]]),
             B("For a wrong order, she does not phone again. Such an order failed after twenty milliseconds, with one call and no backup.",
               mark=["linda"]),
         ]},
        {"part": 3, "title": "One limit for all calls, then a second firm",
         "chips": ["`timeout(1.seconds)` below the retry", "One limit for all calls and waits", "A wait with no end"],
         "show": BASE + ["second"],
         "code": {"title": "Output of FlakyBakery", "lines": [
             ".timeout(300.milliseconds)", ".retryWithBackoff()", ".timeout(1.seconds)   // all calls",
             ".catch { emitAll(backup.order(...)) }", "", "calls at 0, 400, 900 ms", "backup at 1,000 ms",
             "the loaf at 1,030 ms"]},
         "beats": [
             B("So she also sets one limit for all the calls: one second. That limit stands below the retry.",
               mark=["linda"], line=[2], notes=[["left", "1 s for all calls", "mint"]]),
             B("When it ends, she phones a second firm, and its truck comes. In the code, this is the backup in `catch`.",
               mark=["second"], line=[3], move=[["sl", "ping", 200, "back"], ["sl", "req", 1300], ["lg", "req", 2400]]),
             B("The call to the backup moved from one thousand nine hundred to one thousand milliseconds. The truck came at one thousand thirty.",
               mark=["second"], line=[5, 6, 7], notes=[["right", "the truck at 1,030 ms", "mint"]]),
             B("The timer of a timeout waits for each next value. It does not run while the collector works.",
               mark=["gavin"]),
             B("When the backup also fails, the caller gets only the second failure. A Java twin with Reactor gave the same shape in real time.",
               mark=["second"]),
             B("And at night, who makes the calls?", mark=["linda"], set={"linda": {"talk": False}}),
         ]},
        # ---- part 4: a silent timeout
        {"part": 4, "title": "At night a timeout ends the job, and nobody hears",
         "chips": ["`launchIn(scope)`", "A timeout is a cancel", "Old news on the board"],
         "show": ["firm", "linda", "you", "pumps", "road"], "set": {"linda": {"person": False, "name": "Night machine"}},
         "code": {"title": "Output of SilentTimeout", "lines": [
             "== a timeout leaves launchIn", "  handler heard: nothing", "  job cancelled=true, scope active=true",
             "== an IOException leaves launchIn", "  handler heard: IOException", "  job cancelled=true, scope active=false"]},
         "beats": [
             B("At night, a machine makes the calls. It writes the next truck on a board at the road.",
               mark=["linda", "road"], move=[["fl", "ping", 200, "back"], ["lr", "req", 1400]]),
             B("In the code, this is a background job with `launchIn`. Its scope has an exception handler, which writes each failure to the log.",
               mark=["linda"]),
             B("The firm does not answer in time, and the machine stops. The board shows old news, and nobody knows.",
               mark=["road"], set={"road": {"rows": ["old", "news"]}}, move=[["fl", "kill", 200]], line=[0, 1],
               notes=[["left", "handler heard: nothing", "danger"]]),
             B("A timeout is a kind of cancel, and a coroutine that ends with a cancel is cancelled, not failed. So the handler gets nothing, and the scope stays active.",
               mark=["linda"], line=[2]),
             B("An `IOException` at the same place reached the handler.",
               mark=["linda"], line=[3, 4, 5]),
         ]},
        {"part": 4, "title": "Translate the timeout, and the bell rings",
         "chips": ["`catch` that throws `BakeryTimeout`", "The handler hears the failure", "A scope that ends with it"],
         "show": ["firm", "linda", "you", "pumps", "road"],
         "set": {"linda": {"person": False, "name": "Night machine"}, "road": {"rows": ["old", "news"]}},
         "code": {"title": "SilentTimeout.kt", "lines": [
             "breadUpdates()   // has a timeout", "  .catch { e ->", "    if (e is TimeoutCancellationException)",
             "      throw BakeryTimeout(e)", "    else throw e }", "  .launchIn(refresherScope)", "",
             "handler heard: BakeryTimeout"]},
         "beats": [
             B("So translate the timeout into an exception of your own, in a `catch` at the end of the chain.",
               mark=["linda"], line=[1, 2, 3]),
             B("Then the bell rings, and you see the failure. The handler heard the new exception.",
               mark=["you"], set={"linda": {"ring": True}}, move=[["ly", "ping", 200]], line=[7],
               notes=[["right", "the handler hears it", "mint"]]),
             B("The scope was not active after it, because a failed child cancels its parent. Use a `SupervisorJob` if the other jobs must continue.",
               mark=["linda"]),
             B("Reactor does not have this trap. Its timeout is an ordinary error, and the error consumer got it.",
               mark=["road"]),
             B("In a test, compare the type of a timeout, and not its message. The message is different in a test clock and in real time.",
               mark=["you"]),
         ]},
        {"part": 4, "title": "Gavin dances at the wedding",
         "chips": ["`catch`, `retry`, `timeout`", "Who threw, from the top, how long", "A failure with no word"],
         "show": BASE + ["second"], "set": {"linda": {"person": True, "name": "Linda", "ring": False}},
         "beats": [
             B("Gavin dances at the wedding. The second firm brought his car in time.",
               mark=["gavin"], move=[["sl", "req", 200], ["lg", "req", 1300]]),
             B("Linda asks who threw, phones again from the top with a longer wait, and stops at one limit for all calls.",
               mark=["linda"], notes=[["left", "catch asks who threw", "sand"], ["right", "retry starts at the top", "sand"]]),
             B("In your code, which timeout can end with no word?",
               mark=["linda"], notes=[["low", "a timeout with no word?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/flow-06.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
