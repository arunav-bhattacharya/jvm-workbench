#!/usr/bin/env python3
"""The story video of flow-04, "Buffering": writes content/story/flow-04.json (rules: brief/STORY.md).

The plan:
- The place: your sushi bar on a full evening. A cook at her board, a belt for plates, and a guest at the end of it.
- The people: Naomi (the cook: the producer), Warren (the guest: the collector). Two named people only.
- The stake: Warren paid for 200 plates. When his telephone rings, Naomi stands still; a wrong rule for a full belt
  loses plates that he paid for.
- The steps of the idea: buffer(n) is a second coroutine and a channel with n places, n + 1 values ahead (part 1); a
  full buffer waits, or loses the oldest or the new value (part 2); conflate has one place, and buffer with a drop
  policy and no size also has one (part 3); buffers in sequence fuse into one channel (part 4); collectLatest cancels
  the old block and waits for its cleanup inside emit (part 5); after a cancel, a collector that does not suspend
  still gets the values in the buffer (part 6).
- The first fix that fails: a rule "the oldest plate goes into the bin" keeps Naomi fast, and Warren gets 11 of 200
  plates; a drop rule with no number gives one place; a rule written at the end of two belts changes the full belt.
- The turn: select the rule by the cost of one lost value, and write the size and the rule in one call.
- The real thing: AheadProbe and handMadeBuffer, DropPolicies, Conflate, Fusion, LatestJoin and transformLatest,
  CancelBehindBuffer, in code panels with the output of the test Mac.
- The cost or the limit: a buffer costs memory and keeps backpressure only with SUSPEND; a long cleanup makes each
  value late in collectLatest; the values in a buffer come after a cancel unless the collector suspends or
  cancellable() follows.
- The return: Naomi works, the belt holds, and each paid plate comes. In your code, ask which value you can lose.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/flow-04.json").read_text())["stage"]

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
    "buffer()": "buffer with no size", "buffer(10).buffer(20)": "buffer ten, then buffer twenty",
    "buffer(10).conflate()": "buffer ten, then conflate", "buffer(10, DROP_OLDEST)": "buffer ten with drop oldest",
    "buffer(onBufferOverflow = DROP_OLDEST)": "buffer with drop oldest and no size", "DROP_OLDEST": "drop oldest",
    "DROP_LATEST": "drop latest", "SUSPEND": "suspend", "Channel.BUFFERED": "channel buffered",
    "Channel.UNLIMITED": "channel unlimited", "buffer(Channel.UNLIMITED)": "buffer unlimited",
    "withContext(NonCancellable)": "with context non cancellable", "kotlinx.coroutines.channels.defaultBuffer": "the default buffer property",
    "join()": "join", "emitAllImpl": "emit all impl", "onBackpressureBuffer(10)": "on backpressure buffer ten",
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
THINGS.update({"clock": {"kind": "Stopwatch", "at": [0, -13], "name": "Test clock"}})
LINKS = dict(ST["links"])
SLOTS = dict(ST["slots"])
SLOTS["mid"] = {"wide": [0, -186]}

ALL = ["naomi", "belt", "warren", "bin", "rule"]
NW = {"nw": "hide"}

STORY = {
    "slug": "flow-04", "lesson": "flow-04", "section": 0,
    "title": "A belt between the cook and the guest: buffer, conflate, fusion and collectLatest",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: buffer(n)
        {"part": 0, "title": "Warren's telephone rings, and Naomi stands still",
         "chips": ["A sushi bar with no belt", "Zero plates ahead", "A producer that stands still"],
         "show": ["naomi", "warren"], "set": {"warren": {"plate": True}},
         "beats": [
             B("It is a full evening in your sushi bar. Warren paid for two hundred plates, and Naomi makes them one at a time.",
               mark=["warren"], notes=[["right", "200 paid plates", "plain"]]),
             B("Naomi carries each plate to Warren, and she waits until he takes it.",
               mark=["naomi"], move=[["nw", "req", 200], ["nw", "ping", 1400, "back"]]),
             B("Then his telephone rings, and he holds plate one. Naomi cannot make the next plate.",
               mark=["naomi"], set={"warren": {"phone": True}}, move=[["nw", "ping", 300, "back"]],
               notes=[["left", "no belt: 0 ahead", "danger"]]),
             B("In the code, Naomi is the producer and Warren is the collector. With no buffer, `emit` is a call into the collector.",
               mark=["naomi", "warren"]),
             B("So you buy a belt. How far can Naomi go ahead now?",
               mark=["naomi"]),
         ]},
        {"part": 0, "title": "Ten places on the belt, eleven plates ahead",
         "chips": ["`buffer(10)`", "n in the channel, 1 outside", "A belt that fills up"],
         "show": ALL[:3], "links": NW,
         "set": {"warren": {"plate": True, "phone": True}, "naomi": {"state": "work"}},
         "code": {"title": "Output of AheadProbe", "lines": [
             "emit calls that returned while the", "collector held value 1:", "  no buffer     0", "  buffer(0)     1",
             "  buffer(10)   11", "  buffer()     65", "  buffer(Channel.UNLIMITED)  200"]},
         "beats": [
             B("She puts each plate on the belt, and she goes back to her board.",
               mark=["belt"], set={"belt": {"plates": 4}}, move=[["nb", "req", 200], ["nb", "req", 1300]]),
             B("The belt has ten places. Make a guess: how many plates does she make while Warren holds plate one?",
               mark=["belt"], line=[0, 1]),
             B("A test program counted the `emit` calls that returned. With no buffer, the count was zero, and with `buffer(10)`, eleven.",
               mark=["belt"], line=[2, 4], set={"belt": {"plates": 10}}, move=[["nb", "req", 200], ["nb", "req", 1200]],
               notes=[["left", "no buffer: 0", "danger"], ["right", "buffer(10): 11", "mint"]]),
             B("Ten plates are on the belt, and one is in his hand. Then Naomi waits again.",
               mark=["naomi"], move=[["nb", "ping", 300, "back"]]),
             B("`buffer()` with no size gave sixty-five, and `buffer(Channel.UNLIMITED)` gave all two hundred. The unlimited belt never stops Naomi, and its memory has no limit.",
               mark=["belt"], line=[5, 6]),
         ]},
        {"part": 0, "title": "Behind the belt is a second coroutine",
         "chips": ["`produce(capacity = n)`", "`emit` is now a `send`", "A size from a system property"],
         "show": ALL[:3], "links": NW,
         "set": {"warren": {"plate": True, "phone": True}, "belt": {"plates": 10}},
         "code": {"title": "handMadeBuffer", "lines": [
             "fun <T> Flow<T>.handMadeBuffer(n: Int) =", "  flow { coroutineScope {", "    val channel = produce(capacity = n)",
             "      { collect { send(it) } }", "    channel.consumeEach { emit(it) }", "  } }"]},
         "beats": [
             B("In the code, `buffer(n)` runs all code above it in a second coroutine. There, the `emit` of Naomi is a `send` into a channel.",
               mark=["naomi"], line=[2, 3]),
             B("A channel is a queue between coroutines with n places. A `send` returns when a place is free.",
               mark=["belt"], line=[2], notes=[["left", "the belt is a channel", "sand"]]),
             B("The coroutine of the collector takes each value from the channel, and it calls the real `emit`.",
               mark=["warren"], line=[4]),
             B("So the count is n plus one. A hand-made version of ten places also gave eleven.",
               mark=["belt"], notes=[["right", "ahead: n + 1", "sand"]]),
             B("`buffer(0)` has no place, so a `send` waits for a `receive`. The second coroutine is still there, so one `emit` returned.",
               voice="Buffer of zero has no place, so a send waits for a receive. The second coroutine is still there, so one emit returned.",
               mark=["belt"]),
             B("`buffer()` uses sixty-four places, and a system property can change that size for the whole program. The documentation discourages it, so write the number in the call.",
               mark=["belt"]),
         ]},
        # ---- part 1: three policies
        {"part": 1, "title": "A full belt: wait, or lose a plate",
         "chips": ["`BufferOverflow`", "Wait, or lose a value", "Values that a person paid for"],
         "show": ALL, "links": NW,
         "set": {"belt": {"plates": 10}, "warren": {"plate": True, "phone": True}},
         "code": {"title": "Output of DropPolicies", "lines": [
             "buffer(10)               SUSPEND", "  200 values: [1, 2, 3] ... [199, 200]", "buffer(10, DROP_OLDEST)",
             "   11 values: [1, 191, 192] ... [200]", "buffer(10, DROP_LATEST)", "   11 values: [1, 2, 3] ... [10, 11]"]},
         "beats": [
             B("Then the belt is full, and Naomi stands still again. In the code, a full buffer has an overflow policy.",
               mark=["naomi"], move=[["nb", "ping", 300]]),
             B("The default is `SUSPEND`: the producer waits for a free place, and nothing is lost.",
               mark=["rule"], line=[0, 1], notes=[["left", "SUSPEND: all 200", "mint"]]),
             B("You do not want Naomi to wait. So you write a new rule: when the belt is full, the oldest plate goes into the bin.",
               mark=["bin"], set={"rule": {"rows": ["oldest", "in bin"]}, "naomi": {"state": "work"}, "bin": {"ticket": "X"}},
               move=[["nb", "req", 200], ["bb", "kill", 1300], ["nb", "req", 2400], ["bb", "kill", 3500]]),
             B("That is `DROP_OLDEST`, and now she never waits. Then Warren puts the telephone away, and he counts: eleven plates of two hundred.",
               mark=["warren"], line=[2, 3], set={"warren": {"phone": False, "sad": True}},
               notes=[["right", "DROP_OLDEST: 189 lost", "danger"]]),
             B("He got plate one and the newest ten. With `DROP_LATEST`, the belt keeps its first ten plates, and each new plate is lost.",
               mark=["belt"], line=[4, 5]),
         ]},
        {"part": 1, "title": "Select the rule by the cost of one plate",
         "chips": ["`SUSPEND` for paid plates", "A lost value, or a wait", "A buffer that fails"],
         "callout": ["next", "Rule", "Select the policy by the cost of one lost value."],
         "show": ALL, "links": NW,
         "set": {"belt": {"plates": 10}, "warren": {"plate": True}, "rule": {"rows": ["cook", "waits"]}},
         "beats": [
             B("So select the rule by the cost of one lost value.",
               mark=["rule"], notes=[["mid", "cost of one lost value", "sand"]]),
             B("A paid plate is a guest with no dinner. So paid plates get `SUSPEND`: the cook waits, and all two hundred come.",
               mark=["warren"], notes=[["left", "paid plate: SUSPEND", "mint"]]),
             B("A temperature on a screen is different. An old temperature has no use when a newer one is there, so a screen can lose old values.",
               mark=["bin"], notes=[["right", "old reading: lose it", "plain"]]),
             B("Reactor, a Java library, has the same two drop policies with the same names, and it gave the same plates.",
               mark=["belt"]),
             B("But its buffer of ten with no policy failed after eleven values: the receiver is overrun. A full Kotlin buffer with `SUSPEND` does not fail.",
               mark=["belt"], notes=[["low", "Reactor: overrun, fails", "danger"]]),
         ]},
        # ---- part 2: conflate
        {"part": 2, "title": "For a free taste, only the newest plate counts",
         "chips": ["`conflate()`", "One place, the newest value", "A policy with no number"],
         "show": ALL, "links": NW,
         "set": {"belt": {"plates": 1, "places": 1, "sign": "1", "name": "Taste belt"}, "rule": {"rows": ["oldest", "in bin"]},
                 "warren": {"phone": True}},
         "code": {"title": "Output of Conflate", "lines": [
             "conflate()", "  2 values: [1, 200]", "buffer(onBufferOverflow = DROP_OLDEST)", "  2 values: [1, 200]  capacity=-2",
             "buffer(64, DROP_OLDEST)", "  65 values: [1, 137] ... [199, 200]"]},
         "beats": [
             B("Naomi also makes free plates to taste, and nobody wants an old one. For these, you buy a belt with one place.",
               mark=["belt"]),
             B("A new plate replaces the plate that waits there, and Naomi never waits. In the code, this is `conflate()`.",
               mark=["belt"], move=[["nb", "req", 200], ["bb", "kill", 1400]], line=[0]),
             B("Warren is on the telephone, so he tastes only the first plate and the last one: plate one and plate two hundred.",
               mark=["warren"], set={"warren": {"plate": True}}, move=[["bw", "req", 300]], line=[1],
               notes=[["left", "conflate: [1, 200]", "mint"]]),
             B("Your order form has a trap. A drop rule with no number, `buffer(onBufferOverflow = DROP_OLDEST)`, also gives one place.",
               mark=["rule"], line=[2, 3], notes=[["right", "no size: one place", "danger"]]),
             B("Its size is the default, and with a drop policy the default channel has one place. So the guest got plate one and plate two hundred again.",
               mark=["belt"], line=[3]),
             B("If you want sixty-four places, write the number. `buffer(64, DROP_OLDEST)` gave sixty-five plates: plate one and the newest sixty-four.",
               voice="If you want sixty-four places, write the number. Buffer sixty-four with drop oldest gave sixty-five plates: plate one and the newest sixty-four.",
               mark=["belt"], line=[4, 5]),
         ]},
        {"part": 2, "title": "conflate loses plates only while Warren is busy",
         "chips": ["`conflate()` and a slow screen", "A started drawing goes on", "A fast collector loses nothing"],
         "show": ["naomi", "belt", "warren", "clock", "rule"], "links": NW,
         "set": {"belt": {"plates": 1, "places": 1, "sign": "1", "name": "Taste belt"}, "rule": {"rows": ["oldest", "in bin"]},
                 "clock": {"value": 0.2}},
         "code": {"title": "Output of Conflate", "lines": [
             "three values, one each 100 ms:", "a drawing of 300 ms: [1, 3]    at 700 ms",
             "a drawing of  50 ms: [1, 2, 3] at 350 ms"]},
         "beats": [
             B("`conflate()` loses a plate only while the collector is busy. A test clock shows it: three plates come, one each one hundred milliseconds.",
               mark=["clock"], line=[0]),
             B("Warren needs three hundred milliseconds for each plate. He was busy with plate one when plates two and three came, so plate three replaced plate two.",
               mark=["warren"], set={"warren": {"plate": True}, "clock": {"value": 0.7}}, line=[1], notes=[["left", "300 ms: [1, 3]", "plain"]]),
             B("A plate that he started is not taken away. The run ended at seven hundred milliseconds.",
               mark=["warren"], line=[1]),
             B("A faster Warren, with fifty milliseconds for each plate, got all three plates.",
               mark=["warren"], line=[2], notes=[["right", "50 ms: [1, 2, 3]", "mint"]]),
             B("A Java twin with a queue of one place got plates one and three. It needed seven hundred thirteen to seven hundred twenty-six milliseconds.",
               mark=["clock"], set={"clock": {"value": 0.75}}),
         ]},
        # ---- part 3: fusion
        {"part": 3, "title": "You order two belts, and the builder brings one",
         "chips": ["`buffer(10).buffer(20)`", "Two sizes become one size", "A last rule for the full belt"],
         "show": ALL, "links": NW, "set": {"belt": {"plates": 8}},
         "code": {"title": "Output of Fusion", "lines": [
             "buffer(10).buffer(20)  capacity=30  ahead 31", "buffer(10).buffer()    capacity=10  ahead 11",
             "buffer(10).conflate()  capacity=0   got 2", "buffer(5).flowOn(IO)   capacity=5   ahead 6", "",
             "buffer(10).map { it }.buffer(20)  ahead 32"]},
         "beats": [
             B("For the next party, you order a belt with ten places, and directly after it a belt with twenty.",
               mark=["belt"]),
             B("The builder brings one belt with thirty places. Naomi went thirty-one plates ahead.",
               mark=["belt"], set={"belt": {"sign": "30", "plates": 10}}, line=[0], notes=[["left", "10 + 20 = 30 places", "mint"]]),
             B("In the code, this is fusion. An operator with a channel looks at the flow before it, and puts its settings into that channel.",
               mark=["belt"], line=[0, 3], notes=[["right", "fusion: one channel", "sand"]]),
             B("Two sizes add. A buffer with no size gives way to a size, and `flowOn` uses the same channel.",
               mark=["belt"], line=[1, 3]),
             B("An operator between two buffers stops the fusion. With a `map` between them, Naomi went thirty-two plates ahead: ten plus one plus twenty plus one.",
               mark=["belt"], line=[5]),
         ]},
        {"part": 3, "title": "A rule at the end changes the full belt",
         "chips": ["`buffer(10).conflate()`", "A policy replaces the settings", "Two plates of two hundred"],
         "show": ALL, "links": NW, "set": {"belt": {"plates": 10, "sign": "30"}},
         "code": {"title": "Output of Fusion", "lines": [
             "buffer(10).conflate()", "  capacity=0, onBufferOverflow=DROP_OLDEST", "  got 2 of 200", "",
             "buffer(10, DROP_OLDEST)   // one call"]},
         "beats": [
             B("Then a helper writes the rule for the free plates at the end of the order. Now it counts for the full belt.",
               mark=["rule"], set={"rule": {"rows": ["oldest", "in bin"]}, "belt": {"sign": "1", "plates": 1, "places": 1}}),
             B("Warren gets two of his paid plates, and the bin gets all the others.",
               mark=["bin"], set={"bin": {"ticket": "X"}}, move=[["bb", "kill", 200], ["bb", "kill", 1300]], line=[2],
               notes=[["left", "conflate last: 2 of 200", "danger"]]),
             B("In the code, a policy that is not `SUSPEND` replaces all settings before it. So `buffer(10).conflate()` is only `conflate()`.",
               mark=["rule"], line=[0, 1]),
             B("One sentence of the documentation says that the size stays. The run showed a capacity of zero and two values.",
               mark=["belt"], line=[1, 2]),
             B("So write the size and the rule in one call: `buffer(10, DROP_OLDEST)`.",
               mark=["rule"], line=[4], set={"rule": {"rows": ["10", "oldest"]}}, notes=[["right", "size and rule: one call", "mint"]]),
         ]},
        # ---- part 4: collectLatest
        {"part": 4, "title": "Warren leaves his plate, and Naomi waits",
         "chips": ["`collectLatest { }`", "Cancel, clean up, then start", "A long cleanup, a late value"],
         "show": ["naomi", "warren", "clock", "rule"],
         "set": {"warren": {"half": True}, "rule": {"rows": ["newest", "first"], "name": "Warren's wish"}, "clock": {"value": 0.3}},
         "code": {"title": "Output of LatestJoin", "lines": [
             "t=200 emit 2", "t=200 cancelled 1 (ChildCancelledException)", "t=250 cleanup of 1 finished", "t=250 start 2",
             "t=350 emit 3", "...", "t=700 done 3"]},
         "beats": [
             B("Now Warren sits next to Naomi, with no belt. When a new plate comes, he leaves the old one half eaten.",
               mark=["warren"], move=[["nw", "req", 200]]),
             B("But first he must wipe his place. The wipe takes fifty milliseconds, and Naomi holds the new plate until his place is clean.",
               mark=["naomi"], set={"warren": {"half": False, "wipe": True}}, move=[["nw", "ping", 300, "back"]],
               notes=[["left", "the wipe: 50 ms", "plain"]]),
             B("In the code, this is `collectLatest`. A new value cancels the old block, and the wipe runs in a block that a cancel does not stop.",
               mark=["warren"], line=[1]),
             B("Plates come each one hundred milliseconds, and each plate needs three hundred. Make a guess: when does Naomi give out plate three?",
               mark=["clock"]),
             B("Most people say three hundred milliseconds. The test clock said three hundred fifty.",
               mark=["clock"], line=[2, 3, 4], set={"clock": {"value": 0.5}, "warren": {"wipe": False, "half": True}},
               notes=[["right", "emit 3 at 350 ms", "danger"]]),
         ]},
        {"part": 4, "title": "The wait for the cleanup is inside emit",
         "chips": ["`transformLatest`", "`cancel()`, then `join()`", "Work that must not stop"],
         "show": ["naomi", "warren", "clock", "rule"],
         "set": {"warren": {"half": True}, "rule": {"rows": ["newest", "first"], "name": "Warren's wish"}, "clock": {"value": 0.5}},
         "code": {"title": "transformLatest, in the library", "lines": [
             "flow.collect { value ->", "  previousFlow?.apply {", "    cancel(ChildCancelledException())",
             "    join()   // the old block, and cleanup", "  }", "  previousFlow = launch(...) {",
             "    collector.transform(value) }", "}"]},
         "beats": [
             B("The cause is in the source of `transformLatest`, the operator below `collectLatest`.",
               mark=["warren"], line=[0]),
             B("For each new value, it cancels the old block, and then `join()` waits until the old block is done, with its cleanup.",
               mark=["warren"], line=[2, 3]),
             B("This code runs in the `collect` of the upstream, so the `join()` is inside the `emit` of Naomi. She cannot go on before the wipe is complete.",
               mark=["naomi"], line=[0, 3], move=[["nw", "ping", 300, "back"]]),
             B("With a wipe of zero milliseconds, plate three came at three hundred. With one hundred fifty, it came at four hundred fifty.",
               mark=["clock"], notes=[["left", "wipe 0: 300 ms", "plain"], ["mid", "wipe 150: 450 ms", "danger"]]),
             B("Reactor's `switchMap` does not wait for a cleanup. In real time, its plate three came at three hundred seventeen to three hundred thirty-three milliseconds.",
               mark=["clock"]),
             B("So keep the cleanup short, and use `collectLatest` only for work that you can throw away. A log that must get each line needs a buffer.",
               mark=["rule"], notes=[["right", "only work you can lose", "sand"]]),
         ]},
        # ---- part 5: values after a cancel
        {"part": 5, "title": "After Warren says stop, more plates come",
         "chips": ["`buffer().cancellable()`", "The channel gives its values", "Work after a cancel"],
         "show": ALL[:3], "links": NW, "set": {"belt": {"plates": 9}, "warren": {"plate": True}},
         "code": {"title": "Output of CancelBehindBuffer", "lines": [
             "flow { }                   0 after cancel", "flow { }.buffer(10)        9 after cancel",
             "flow { }.buffer()         63 after cancel", "flow { }.buffer()", "  .cancellable()           0 after cancel"]},
         "beats": [
             B("At the belt, Warren says stop at plate three. Naomi stops, but the belt still brings him nine more plates.",
               mark=["belt"], set={"belt": {"plates": 5}}, move=[["bw", "kill", 200], ["bw", "kill", 1300]], line=[1],
               notes=[["left", "buffer(10): 9 after the stop", "danger"]]),
             B("In the code, the collector cancels its own coroutine at value three, and it does not suspend. Behind `buffer()`, sixty-three values came after the cancel.",
               mark=["warren"], line=[2]),
             B("A cancel is a mark on the job. Code sees the mark at a suspension point, or at a check.",
               mark=["warren"]),
             B("A plain `flow { }` checks in each `emit`, so the first row has zero. The loop that empties the channel checks only one time, before it starts.",
               voice="A plain flow checks in each emit, so the first row has zero. The loop that empties the channel checks only one time, before it starts.",
               mark=["belt"], line=[0]),
             B("With `cancellable()` after the buffer, somebody looks before each plate. Then no plate comes after the stop.",
               mark=["belt"], line=[3, 4], notes=[["right", "cancellable(): 0", "mint"]]),
             B("A collector that suspends also sees the mark. With a `yield()` after each value, no value came after the cancel.",
               mark=["warren"]),
         ]},
        {"part": 5, "title": "Each paid plate comes, and Naomi never waits long",
         "chips": ["`buffer(n)`, `conflate()`, `collectLatest`", "The rule decides what is lost", "A lost value nobody chose"],
         "show": ALL, "links": NW,
         "set": {"naomi": {"state": "work"}, "warren": {"phone": True}, "belt": {"plates": 8}},
         "beats": [
             B("The next evening, his telephone rings again. Naomi works, the belt holds, and each paid plate comes.",
               mark=["naomi"], move=[["nb", "req", 200], ["nb", "req", 1300]]),
             B("The belt is a buffer: Naomi goes ahead by its size plus one. The rule on the board says what happens when it is full.",
               mark=["belt", "rule"], notes=[["left", "ahead: size + 1", "sand"]]),
             B("In your code, which value can you lose? The answer selects the rule.",
               mark=["rule"], notes=[["right", "which value can you lose?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/flow-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
