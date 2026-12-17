#!/usr/bin/env python3
"""The story video of flow-05, "Flattening and combining": writes content/story/flow-05.json (rules: brief/STORY.md).

The plan:
- The place: your car garage on the first day of the holidays. Ten cars wait, and four new car lifts stand ready.
- The people: Keith (the mechanic at the door: the lambda of flatMapMerge, in the coroutine that reads the outer
  flow), Janet (she types the tyre pressure into her book: the collector of zip and combine). Two named people.
- The stake: ten families want to drive to the sea. A slow garage costs them the day; a wrong screen gives a hard
  tyre; one broken telephone line closes the street door too.
- The steps of the idea: the flatMapMerge lambda runs for one value at a time, so the slow call belongs in the inner
  flow (part 1); flatMapConcat, flatMapMerge and flatMapLatest take the next value in three ways (part 2); zip pairs
  by position and holds its first flow, combine uses the newest value of each flow (part 3); a slow collector makes
  combine skip values and slow its sources (part 4); merge gives each value when it comes, and one failure cancels
  the other flows (part 5).
- The first fix that fails: four lifts, and Keith repairs each car at the door (1,000 ms, as before); a screen that
  makes pairs (zip) holds the gauge; a book behind combine has gaps.
- The turn: the lambda only builds the inner flow; the slow work goes into the inner flow (300 ms). The newest value
  of each side (combine), with buffer or conflate after it on purpose.
- The real thing: Burners and mergeLanes, FlatMapTrio, OvenDial, SlowBoard, OneFails, in code panels with the output
  of the test Mac (virtual time).
- The cost or the limit: flatMapMerge changes the order; flatMapLatest throws away half-done work; combine skips
  values behind a slow collector; one failure in one scope cancels all the flows.
- The return: at noon, ten families are at the sea. In your code, look at where the slow call is: in the lambda, or
  in its flow.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/flow-05.json").read_text())["stage"]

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
    "flatMapMerge(concurrency = 4)": "flat map merge with a concurrency of four", "DEFAULT_CONCURRENCY": "default concurrency",
    "buffer()": "buffer", "collect { value -> emitAll(value) }": "collect, and emit all of each inner flow",
    "buffer(3)": "buffer of three", "buffer(10)": "buffer of ten", "conflate()": "conflate",
    "flowOf(plate)": "flow of plate", "Flux.zip": "flux zip", "Flux.combineLatest": "flux combine latest",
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

GARAGE = ["queue", "keith", "lifts"]
TYRES = ["air", "screen", "target", "janet", "book"]

STORY = {
    "slug": "flow-05", "lesson": "flow-05", "section": 0,
    "title": "Four lifts and one mechanic: flatMap, zip, combine and merge",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: the lambda of flatMapMerge
        {"part": 0, "title": "Ten cars wait, and you buy four lifts",
         "chips": ["`flatMapMerge(concurrency = 4)`", "Four cars at the same time?", "A day as long as before"],
         "show": GARAGE, "set": {"lifts": {"cars": 0}},
         "beats": [
             B("It is the first day of the holidays. Ten families want to drive to the sea, and ten cars stand at your garage.",
               mark=["queue"], notes=[["left", "10 cars", "plain"]]),
             B("Keith is your mechanic. Each repair takes one hundred milliseconds, so you buy four lifts for him.",
               mark=["lifts"], notes=[["right", "4 lifts, 100 ms each", "plain"]]),
             B("In the code, the line of cars is the outer flow. For each car, a lambda returns an inner flow, and `flatMapMerge` collects the inner flows into one flow.",
               mark=["queue", "lifts"]),
             B("`concurrency` is the number of inner flows that it collects at the same time. Here it is four: one lift is one lane.",
               mark=["lifts"], notes=[["low", "a lift is a lane", "sand"]]),
             B("Make a guess: how long do ten cars take on four lifts?",
               mark=["keith"]),
         ]},
        {"part": 0, "title": "Keith repairs each car at the door",
         "chips": ["The slow call in the lambda", "The lambda runs before a lane", "Four empty lifts"],
         "show": GARAGE,
         "code": {"title": "mergeLanes, by hand", "lines": [
             "channelFlow {", "  val permits = Semaphore(lanes)", "  collect { value ->", "    val inner = transform(value)",
             "    permits.acquire()", "    launch { inner.collect { send(it) } }", "  }", "}"]},
         "beats": [
             B("The day is as long as before: one thousand milliseconds, with one car on the lifts at most.",
               mark=["lifts"], set={"lifts": {"cars": 1}}, notes=[["left", "in the lambda: 1,000 ms", "danger"]]),
             B("You find Keith at the door. He repairs each car there, and then he looks for a lift.",
               mark=["keith"], move=[["qk", "req", 200], ["kl", "req", 1500]]),
             B("Build the operator by hand, and you see the cause. One coroutine reads the outer flow, and it calls the lambda for one value at a time.",
               mark=["keith"], line=[2, 3]),
             B("Only after the lambda, it takes a permit and starts a coroutine for the inner flow. That coroutine is the lane.",
               mark=["lifts"], line=[4, 5]),
             B("In the code, Keith is the lambda. The documentation of `flatMapMerge` says that it calls transform sequentially.",
               mark=["keith"], line=[3]),
         ]},
        {"part": 0, "title": "Keith gives out keys, and four lifts work",
         "chips": ["`flow { emit(stove.cook(dish)) }`", "The slow work in the inner flow", "A limit that you did not write"],
         "callout": ["next", "Rule", "The lambda only builds the inner flow. Put the slow work in the inner flow."],
         "show": GARAGE,
         "code": {"title": "Output of Burners", "lines": [
             "flatMapMerge(4) { dish ->", "  val plate = stove.cook(dish)", "  flowOf(plate) }       1,000 ms", "",
             "flatMapMerge(4) { dish ->", "  flow { emit(stove.cook(dish)) } }", "                       300 ms"]},
         "beats": [
             B("Now Keith only gives out a key. The repair is on the lift, four cars together.",
               mark=["lifts"], set={"lifts": {"cars": 4}}, move=[["kl", "req", 0], ["kl", "req", 600], ["kl", "req", 1200], ["kl", "req", 1800]]),
             B("In the code, the lambda returns a flow that makes the slow call. The ten cars took three hundred milliseconds.",
               mark=["lifts"], line=[4, 5, 6], notes=[["right", "in the flow: 300 ms", "mint"]]),
             B("The first version made the slow call in the lambda, and it took one thousand.",
               mark=["keith"], line=[0, 1, 2]),
             B("The lambda only builds the inner flow. Put the slow work in the inner flow.",
               mark=["keith"], notes=[["low", "the lambda only builds", "mint"]]),
             B("A Java twin with Reactor's `flatMap` in real time gave the same picture: about one thousand milliseconds, and about three hundred.",
               mark=["lifts"]),
             B("With no `concurrency` argument, the limit is sixteen. So write the number of lifts that your garage has.",
               mark=["lifts"], notes=[["left", "no argument: 16 lanes", "plain"]]),
         ]},
        # ---- part 1: concat, merge, latest
        {"part": 1, "title": "One car after the other is slow",
         "chips": ["`flatMapConcat`", "The outer flow waits inside `emit`", "A wrong guess about the time"],
         "show": GARAGE, "set": {"lifts": {"cars": 1}},
         "code": {"title": "Output of FlatMapTrio", "lines": [
             "three orders, 100 ms apart, and", "each inner flow takes 200 ms:", "", "flatMapConcat   order 2 at 300 ms",
             "                end at 800 ms", "buffer().flatMapConcat", "                end at 600 ms"]},
         "beats": [
             B("Keith can work in three ways. Three cars come, one hundred milliseconds apart, and each repair takes two hundred.",
               mark=["keith"], line=[0, 1]),
             B("With `flatMapConcat`, the next car waits at the door until this one is done. Make a guess: when does car two come in?",
               mark=["queue"], move=[["qk", "ping", 200]]),
             B("Most people say one hundred milliseconds. The test clock said three hundred, and the day ended at eight hundred.",
               mark=["queue"], line=[3, 4], notes=[["left", "concat: car 2, 300 ms", "danger"]]),
             B("The source of `flattenConcat` is one line: `collect { value -> emitAll(value) }`. The inner flow runs inside the `emit` of the outer flow.",
               mark=["keith"]),
             B("So the wait for the next car starts only when the repair is done. With `buffer()` before `flatMapConcat`, the day ended at six hundred.",
               mark=["lifts"], line=[5, 6], notes=[["right", "buffer first: 600 ms", "mint"]]),
         ]},
        {"part": 1, "title": "Four lanes, or only the newest car",
         "chips": ["`flatMapMerge`, `flatMapLatest`", "Order, speed, or the newest", "Results in a new order"],
         "show": GARAGE, "set": {"lifts": {"cars": 4}},
         "code": {"title": "Output of FlatMapTrio", "lines": [
             "flatMapMerge    part 2-a at 150 ms,", "                before 1-b at 200 ms", "                end at 400 ms",
             "flatMapLatest", "  100 ms  outer emits 2", "  100 ms    inner 1 cancelled", "                end at 400 ms"]},
         "beats": [
             B("With `flatMapMerge`, each car has a lift, and a quick part leaves first. The order changes, and the day ended at four hundred milliseconds.",
               mark=["lifts"], move=[["kl", "req", 200], ["kl", "req", 1100]], line=[0, 1, 2], notes=[["left", "merge: 400 ms, new order", "plain"]]),
             B("With `flatMapLatest`, a new car pushes the old one out, half repaired. No family likes that.",
               mark=["keith"], set={"lifts": {"cars": 1}}, move=[["kl", "req", 200], ["kl", "kill", 1300, "back"]], line=[3, 4, 5]),
             B("In the code, a new value cancels the inner flow that is in work. Its source is `transformLatest`, so it also waits for the cleanup of the old flow.",
               mark=["lifts"], line=[5, 6]),
             B("That way is for a search box, where each new letter makes the old search of no use.",
               mark=["keith"], notes=[["right", "latest: a search box", "sand"]]),
             B("Reactor's `concatMap` is different. Its next order came after about two hundred milliseconds, because its timer ran while the first car was on the lift.",
               mark=["queue"]),
             B("Keith takes the lifts, and the tyres now need air.",
               mark=["lifts"], set={"lifts": {"cars": 4}}),
         ]},
        # ---- part 2: zip and combine
        {"part": 2, "title": "Janet's first screen makes pairs",
         "chips": ["`readings.zip(dial)`", "Pairs by position", "`zip` holds the faster flow"],
         "show": TYRES, "set": {"target": {"value": "180"}, "screen": {"word": "..."}},
         "code": {"title": "Output of OvenDial", "lines": [
             "zip:", "  150 of 180   at 250 ms", "  152 of 200   at 550 ms", "  then AbortFlowException", "",
             "reading 152 came at 350 ms, and not", "at 200 ms"]},
         "beats": [
             B("The tyre pressure is the work of Janet. A gauge sends the pressure each one hundred milliseconds, and a board shows the target.",
               mark=["air", "target"], move=[["as", "req", 200], ["ts", "req", 1300]]),
             B("Somebody changes the target to one hundred eighty at two hundred fifty milliseconds, and to two hundred at five hundred fifty.",
               mark=["target"], notes=[["right", "target: 180, then 200", "plain"]]),
             B("Her first screen makes pairs: the first with the first, the second with the second. In the code, that is `zip`.",
               mark=["screen"], set={"screen": {"word": "150 / 180"}}, line=[1]),
             B("The screen showed only two lines. Then the target flow ended, and `zip` stopped the gauge with the exception of `take`.",
               mark=["screen"], line=[1, 2, 3], notes=[["left", "zip: 2 lines", "danger"]]),
             B("`zip` also held the gauge. In the source, the first flow runs in the coroutine of the caller, with no buffer, so each value waits for a target.",
               mark=["air"], line=[5, 6], set={"air": {"value": 0.85}}, move=[["as", "ping", 300, "back"]]),
         ]},
        {"part": 2, "title": "The newest air next to the newest target",
         "chips": ["`combine(readings, dial)`", "The newest value of each flow", "A target that never comes"],
         "show": TYRES, "set": {"target": {"value": "180"}, "air": {"value": 0.5}},
         "code": {"title": "Output of OvenDial", "lines": [
             "combine:", "  152 of 180   at 250 ms", "  ...", "  158 of 200   at 550 ms", "  six lines", "",
             "a dial that is never turned: no line"]},
         "beats": [
             B("A new screen uses the newest value of each side. In the code, that is the `combine` operator.",
               mark=["screen"], set={"screen": {"word": "152 / 180"}}, move=[["as", "req", 200], ["ts", "req", 1300]]),
             B("It starts one coroutine for each flow, and it keeps the newest value of each. After that, each new value gives one line.",
               mark=["screen"], notes=[["right", "combine: 6 lines", "mint"]], line=[4]),
             B("The first line came at two hundred fifty milliseconds, with the value one hundred fifty-two. That value replaced the first one before the target had a value.",
               mark=["air"], line=[1]),
             B("The change of the target at five hundred fifty gave a new line at once.",
               mark=["target"], set={"target": {"value": "200"}, "screen": {"word": "158 / 200"}}, line=[3]),
             B("`combine` emits nothing before each flow has a value. With a target that never comes, it printed no line.",
               mark=["screen"], line=[6], notes=[["left", "no target: no line", "danger"]]),
             B("So use `combine` when each value needs the newest value of the other flow. Use `zip` only when value n belongs to value n.",
               mark=["screen"]),
         ]},
        # ---- part 3: a slow collector behind combine
        {"part": 3, "title": "Janet types slowly, and the screen skips values",
         "chips": ["`combine(...)` and a slow collector", "Values are skipped in batches", "A slow source, and gaps"],
         "show": TYRES, "set": {"target": {"value": "180"}, "screen": {"word": "152 / 180"}},
         "code": {"title": "Output of SlowBoard", "lines": [
             "ten readings, one each 10 ms, and a", "screen of 100 ms for each line:", "",
             "showed 1, 3, 5, 7, 9, 10", "reading 5 sent at 120 ms", "reading 10 sent at 330 ms, not 100"]},
         "beats": [
             B("Janet types each line into her book, and she needs one hundred milliseconds for a line. The gauge sends ten values, one each ten milliseconds.",
               mark=["janet"], move=[["as", "req", 200], ["as", "req", 900], ["sj", "req", 1800]], line=[0, 1]),
             B("The gauge sent ten values, and the book has six. She looks for value two, and it is not there.",
               mark=["book"], line=[3], notes=[["left", "1, 3, 5, 7, 9, 10", "danger"]]),
             B("The gauge also became slow. It sent value ten at three hundred thirty milliseconds, and not at one hundred.",
               mark=["air"], line=[4, 5], move=[["as", "ping", 300, "back"]]),
             B("In the source, each flow sends its updates into one channel. Its capacity is the number of flows: here, two.",
               mark=["screen"], notes=[["right", "a channel of 2 places", "sand"]]),
             B("A loop takes the updates in batches, and it calls your lambda one time for each batch. When the channel is full, the gauge waits.",
               mark=["screen"]),
         ]},
        {"part": 3, "title": "Write the operator that you want after combine",
         "chips": ["`combine(...).buffer(10)`", "You choose what is lost", "Pairs of flows that never suspend"],
         "show": TYRES, "set": {"target": {"value": "180"}, "screen": {"word": "160 / 180"}, "janet": {"lines": 4}},
         "code": {"title": "Output of SlowBoard", "lines": [
             "after combine(...)   the screen showed", "no operator          1, 3, 5, 7, 9, 10", ".conflate()          1 and 10",
             ".buffer(3)           8 values", ".buffer(10)          all 10, at 1,010 ms"]},
         "beats": [
             B("So `combine` with a slow collector skips values, and it slows its sources. It does not keep only the newest value, as `conflate()` does.",
               mark=["screen"], line=[1]),
             B("Write the operator that you want after `combine`. With `conflate()`, the screen showed values one and ten.",
               mark=["screen"], line=[2]),
             B("With `buffer(3)`, it showed eight. With `buffer(10)`, all ten came, the last at one thousand ten milliseconds.",
               mark=["book"], line=[3, 4], move=[["sj", "req", 200]], notes=[["right", "buffer(10): all 10", "mint"]]),
             B("For a screen, a skipped value is no loss. A book that needs each value next to its target must get each pair.",
               mark=["book"]),
             B("Reactor's `combineLatest` kept each pair: all ten lines. And for two flows that never suspend, Flow and Reactor made different pairs.",
               mark=["screen"], notes=[["left", "pairs differ: Flow, Reactor", "danger"]]),
             B("The book is complete. Then the telephone line breaks.",
               mark=["janet"]),
         ]},
        # ---- part 4: merge and one failure
        {"part": 4, "title": "Cars come from the street and by telephone",
         "chips": ["`merge(table, phone)`", "Each value when it comes", "No pairs, no order"],
         "show": GARAGE + ["phone"], "set": {"lifts": {"cars": 4}},
         "code": {"title": "Output of OneFails", "lines": [
             "merge(tableOrders, phoneOrders)", "   70 ms  phone-0", "  100 ms  table-0", "  140 ms  phone-1",
             "  ...", "  300 ms  done"]},
         "beats": [
             B("Cars come to you through two doors. A car from the street comes each one hundred milliseconds, and a car by telephone each seventy.",
               mark=["queue", "phone"], move=[["qk", "req", 200], ["pk", "req", 1100]]),
             B("In the code, that is `merge`. It makes no pairs: each value goes out when it comes.",
               mark=["keith"], line=[0, 1, 2, 3]),
             B("The first telephone car came at seventy milliseconds, and the first street car at one hundred. The day was done when the last flow ended.",
               mark=["queue"], line=[1, 2, 5]),
             B("The source of `merge` is a `channelFlow` with one `launch` for each flow.",
               mark=["keith"], notes=[["right", "one launch for each flow", "sand"]]),
         ]},
        {"part": 4, "title": "One line fails, and the street door closes",
         "chips": ["One scope for all the flows", "One failure cancels the others", "One bad car stops each lane"],
         "show": GARAGE + ["phone"], "set": {"lifts": {"cars": 4}},
         "code": {"title": "Output of OneFails", "lines": [
             "  200 ms      kitchen got table-1", "  210 ms    table ended:", "    JobCancellationException",
             "  210 ms  the caller caught", "    IllegalStateException:", "    the phone line is down"]},
         "beats": [
             B("Now the telephone line breaks at two hundred ten milliseconds. Make a guess: what happens at the street door?",
               mark=["phone"], move=[["pk", "kill", 200]]),
             B("The street door closes too, and the last family stands outside. The caller got the exception of the telephone flow.",
               mark=["queue"], set={"queue": {"cars": 1}}, move=[["qk", "kill", 200, "back"]], line=[1, 2, 3, 4, 5],
               notes=[["left", "one failure stops both", "danger"]]),
             B("`combine` and `flatMapMerge` did the same. Each operator starts its coroutines in one scope.",
               mark=["keith"]),
             B("In a scope, a child that fails cancels its parent, and the parent cancels the other children.",
               mark=["keith"]),
             B("So you put a `catch` in the inner flow of each lift. A bad car stops one lift, and three go on.",
               mark=["lifts"], set={"lifts": {"bad": 4}}, notes=[["right", "catch inside: one lane ends", "mint"]]),
             B("A `catch` after the operator gets the failure only when the other lanes are cancelled. Reactor did the same.",
               mark=["lifts"]),
         ]},
        {"part": 4, "title": "Ten families reach the sea by noon",
         "chips": ["`flatMapMerge`, `combine`, `merge`", "Lanes, newest values, one scope", "A slow call in the wrong place"],
         "show": GARAGE, "set": {"lifts": {"cars": 4}},
         "beats": [
             B("Keith gives out keys, the four lifts work, and each bad car stops only its own lift.",
               mark=["keith", "lifts"], move=[["qk", "req", 200], ["kl", "req", 1100]]),
             B("At noon, ten families are at the sea.",
               mark=["queue"], set={"lifts": {"cars": 0}, "queue": {"cars": 0}}),
             B("In your code, is the slow call in the lambda, or in its flow?",
               mark=["keith"], notes=[["low", "in the lambda, or flow?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/flow-05.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
