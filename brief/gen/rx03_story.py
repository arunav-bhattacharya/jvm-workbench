#!/usr/bin/env python3
"""The story video of rx-03, "Transforming streams: map, flatMap, concatMap": writes content/story/rx-03.json
(rules: brief/STORY.md).

The plan:
- The place: your photo shop, on the day after a wedding. The grandmother of the bride flies home tonight.
- The people: Frida (she works in the shop: the operator) and Nancy (the bride: the subscriber).
- The stake: the wedding album must be ready, and in the correct order, before the plane leaves.
- The steps of the idea: map and filter work on one item at a time; flatMap subscribes to each inner and gives the
  results in the order of completion; flatMap makes no threads, and its limit is its demand; concatMap and
  flatMapSequential keep the input order at two different costs; switchMap cancels the old work (the five parts of
  the lesson, in order).
- The first fix that fails: map with a print job gives an album of tickets; flatMap gives an album in the wrong
  order; flatMap with no limit sends all pictures at one time; concatMap keeps the order but is too slow; flatMap
  for the cover shows an old wish.
- The turn: flatMap with a limit; flatMapSequential for an order of the output only; switchMap for the newest wish.
- Sequence diagrams: flatMap subscribes to all inners at once (order of completion); flatMap(f, 2) requests
  two, then one for each inner that ends; concatMap one inner at a time; switchMap cancels the old lookup.
- The real thing: MapFilterDemo, MapVsFlatMapDemo, FlatMapThreadsDemo, OrderingDemo and SwitchMapDemo in code
  panels, with the output of the test Mac.
- The cost or the limit: a limit that is too low is slow (7.6 seconds in place of 391 ms); flatMapSequential holds
  early results in memory, and one slow item holds all others; a cancel does not stop a service on a different
  computer, and switchMap gives no backpressure.
- The return: the grandmother reads the album in order on the plane. In your code, look for a flatMap with no
  limit, and ask: does the work need the order, or only the result?
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

# OrderingDemo: the source sends 3, 1, 2, and item i takes i x 100 ms (the wedding, the dance, the cake)
I3, I1, I2 = "item 3: 300 ms", "item 1: 100 ms", "item 2: 200 ms"
FLATMAP = seq(["flatMap", I3, I1, I2], [
    {"from": "flatMap", "to": I3, "label": "subscribe"},
    {"from": "flatMap", "to": I1, "label": "subscribe"},
    {"from": "flatMap", "to": I2, "label": "subscribe"},
    {"from": I1, "to": "flatMap", "label": "onNext(1)", "kind": "async"},
    {"from": I2, "to": "flatMap", "label": "onNext(2)", "kind": "async"},
    {"from": I3, "to": "flatMap", "label": "onNext(3)", "kind": "async"},
], label="A sequence diagram: flatMap subscribes to three inners at once, and the results come in the order of completion")
CONCATMAP = seq(["concatMap", I3, I1, I2], [
    {"from": "concatMap", "to": I3, "label": "subscribe"},
    {"from": I3, "to": "concatMap", "label": "onNext(3): 308 ms", "kind": "async"},
    {"from": "concatMap", "to": I1, "label": "subscribe"},
    {"from": I1, "to": "concatMap", "label": "onNext(1): 414 ms", "kind": "async"},
    {"from": "concatMap", "to": I2, "label": "subscribe"},
    {"from": I2, "to": "concatMap", "label": "onNext(2): 624 ms", "kind": "async"},
], label="A sequence diagram: concatMap subscribes to one inner at a time, so the times add up")

# FlatMapThreadsDemo: flatMap(f, 2) requests two, then one more for each inner that completes
DEMAND = seq(["source", "flatMap(f, 2)", "inners"], [
    {"from": "flatMap(f, 2)", "to": "source", "label": "request(2)"},
    {"from": "source", "to": "flatMap(f, 2)", "label": "onNext(1)", "kind": "async"},
    {"from": "source", "to": "flatMap(f, 2)", "label": "onNext(2)", "kind": "async"},
    {"from": "inners", "to": "flatMap(f, 2)", "label": "inner 1: onComplete", "kind": "async"},
    {"from": "flatMap(f, 2)", "to": "source", "label": "request(1)"},
    {"from": "source", "to": "flatMap(f, 2)", "label": "onNext(3)", "kind": "async"},
    {"from": "inners", "to": "flatMap(f, 2)", "label": "inner 2: onComplete", "kind": "async"},
    {"from": "flatMap(f, 2)", "to": "source", "label": "request(1)"},
], label="A sequence diagram: flatMap with a limit of two requests two items, then one item for each inner that completes")

# SwitchMapDemo: the prefix cro cancels the lookup for cr in the same millisecond
SWITCH = seq(["search box", "switchMap", "lookup cr", "lookup cro"], [
    {"from": "search box", "to": "switchMap", "label": "cr: 105 ms", "kind": "async"},
    {"from": "switchMap", "to": "lookup cr", "label": "subscribe"},
    {"from": "lookup cr", "to": "switchMap", "label": "cr-match0: 179 ms", "kind": "async"},
    {"from": "search box", "to": "switchMap", "label": "cro: 215 ms", "kind": "async"},
    {"from": "switchMap", "to": "lookup cr", "label": "cancel(): 215 ms"},
    {"from": "switchMap", "to": "lookup cro", "label": "subscribe"},
    {"from": "lookup cro", "to": "switchMap", "label": "cro-match0 to 2", "kind": "async"},
], label="A sequence diagram: switchMap cancels the lookup for cr when cro arrives, and subscribes to the lookup for cro")
ST = json.loads((ROOT / "content/lessons/rx-03.json").read_text())["stage"]

SAY = {"take(2)": "take of two", "hide()": "hide", "flatMap(f, 4)": "flat map with a limit of four",
       "Flux<Mono<String>>": "a flux of monos", "Long.MAX_VALUE": "long max value"}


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
THINGS.update({"plane": {"kind": "Plane", "at": [0, 13], "name": "Plane"}})
LINKS = dict(ST["links"])

P = ["photos", "frida", "album", "nancy"]
WITH_BIN = P + ["bin"]
WITH_PRINTS = P + ["prints"]

STORY = {
    "slug": "rx-03", "lesson": "rx-03", "section": 0,
    "title": "A wedding album before the plane: map, flatMap, concatMap and switchMap",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": ST["slots"], "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: map and filter
        {"part": 0, "title": "Nancy needs her album before the plane leaves",
         "chips": ["A stream of pictures", "One picture at a time", "A late album"],
         "show": P + ["plane"],
         "beats": [
             B("Nancy married yesterday, and her grandmother flies home tonight. Nancy wants the wedding album before the plane leaves.",
               mark=["nancy", "plane"]),
             B("The pictures of the wedding are in your photo shop. Frida takes them from the pile, one picture at a time.",
               mark=["frida"], move=[["pf", "req", 0], ["pf", "req", 1200]]),
             B("Each picture goes into the album, in the order of the day. The order tells the story of the wedding.",
               mark=["album"], move=[["fa", "req", 0]], set={"album": {"pages": ["3", "", ""]}},
               notes=[["right", "the order tells the story", "plain"]]),
             B("Can Frida make the album in time, and in the correct order?", mark=["plane"]),
         ]},
        {"part": 0, "title": "The bin is filter, and the stamp is map",
         "chips": ["`filter` and `map`", "One item in, one item out", "A slow function holds all"],
         "show": WITH_BIN,
         "code": {"title": "MapFilterDemo.java", "lines": [
             "Flux.range(1, 10)",
             "  .doOnRequest(n -> print(\"asked \" + n))",
             "  .filter(loaf -> loaf % 3 == 0)",
             "  .map(loaf -> \"sliced loaf-\" + loaf)",
             "  .take(2)",
             "  .subscribe(s -> print(\"got \" + s));"]},
         "beats": [
             B("A dark picture goes into the bin. A good picture gets a stamp with the date.",
               mark=["frida"], move=[["pf", "req", 0], ["fb", "kill", 1200], ["pf", "req", 2200], ["fa", "req", 3400]]),
             B("In the code, the pictures are a `Flux`. The bin is the operator `filter`, and it removes items.",
               mark=["bin"], line=[2], notes=[["left", "the bin is filter", "sand"]]),
             B("The stamp is the operator `map`. It changes each item into a new item.",
               mark=["frida"], line=[3], notes=[["right", "the stamp is map", "sand"]]),
             B("The two operators are synchronous. Your function gets one item, and it returns before the next item comes.",
               mark=["photos"], notes=[["low", "synchronous: one at a time", "plain"]]),
             B("The demo is a bakery. An oven makes ten loaves, `filter` keeps every third loaf, and `take(2)` keeps two.",
               mark=["photos"], line=[0, 2, 4]),
         ]},
        {"part": 0, "title": "Two loaves asked, and six loaves came",
         "chips": ["`doOnRequest` before `filter`", "`filter` asks for a replacement", "More work than results"],
         "show": WITH_BIN,
         "code": {"title": "Output of MapFilterDemo", "lines": [
             "  oven asked for 2",
             "got sliced loaf-3",
             "got sliced loaf-6",
             "",
             "with hide() before the filter:",
             "  requests 2, 1, 1, 1 and 1"]},
         "beats": [
             B("Nancy asks for two pictures. How many pictures does Frida take from the pile?",
               mark=["nancy"], move=[["nf", "msg", 0]]),
             B("She takes six. Each dark picture goes into the bin, and she takes a new picture for it.",
               mark=["bin"], move=[["pf", "req", 0], ["fb", "kill", 900], ["pf", "req", 1600], ["fb", "kill", 2500]],
               notes=[["left", "2 asked, 6 came", "plain"]]),
             B("In the code, `take(2)` sent one request for two loaves. The oven sent six loaves for that request.",
               mark=["photos"], line=[0, 1, 2]),
             B("A loaf that `filter` removes does not count. So `filter` gets a replacement for each loaf that it removes.",
               mark=["bin"], line=[1, 2]),
             B("Here, Reactor used a shortcut, and no new request went up. With `hide()`, the shortcut is off, and the demo printed five requests.",
               mark=["frida"], line=[4, 5]),
         ]},
        {"part": 0, "title": "The stamp is quick, and a print needs minutes",
         "chips": ["The function of `map`", "No `null`, no wait", "A blocked stream"],
         "show": WITH_BIN,
         "code": {"title": "MapFilterDemo, part two", "lines": [
             "Flux.just(\"rye\", \"spelt\")",
             "  .map(f -> f.equals(\"rye\")",
             "      ? \"dark bread\" : null)",
             "",
             "made dark bread",
             "error: NullPointerException:",
             "  The mapper [...] returned",
             "  a null value."]},
         "beats": [
             B("Two rules apply to the function of `map`. First, it cannot return null.",
               mark=["frida"], line=[1, 2]),
             B("In the demo, the mapper returned null for spelt, and the stream failed with a null pointer exception.",
               mark=["bin"], line=[5, 6, 7], notes=[["left", "map returned null: an error", "danger"]]),
             B("To skip an item, use `handle` in place of `map`. The Kotlin twin of the demo did that, and it printed only dark bread.",
               mark=["frida"], line=[4]),
             B("Second, the function must be quick, and it must not block. The next item waits until your function returns.",
               mark=["photos"], notes=[["right", "map: quick, no wait", "plain"]]),
             B("A stamp takes no time. But a print needs minutes in a machine, and `map` cannot wait for it.",
               mark=["frida"]),
         ]},
        # ---- part 1: flatMap
        {"part": 1, "title": "With map, the album gets only print tickets",
         "chips": ["`map(cake -> ice(cake))`", "A stream of `Mono` objects", "No work starts"],
         "show": WITH_PRINTS,
         "code": {"title": "MapVsFlatMapDemo.java", "lines": [
             "// cake i takes i x 100 ms",
             "Mono<String> ice(int cake) { ... }",
             "",
             "Flux<Mono<String>> forms =",
             "    cakes.map(cake -> ice(cake));",
             "",
             "map: 3 items of type Mono,",
             "  icing started for 0 cakes"]},
         "beats": [
             B("A print is slow. So, for each picture, Frida writes a print ticket.",
               mark=["frida"]),
             B("With `map`, Frida puts each ticket into the album. Nancy opens it, and she sees only tickets.",
               mark=["album"], set={"album": {"pages": ["3", "1", "2"], "tickets": True}}, move=[["fa", "msg", 0]],
               notes=[["left", "an album of tickets", "danger"]]),
             B("In the code, the print job is a method that returns a `Mono`. A ticket is that `Mono`, and nobody subscribes to it.",
               mark=["album"], line=[1]),
             B("The lesson uses an icing machine for cakes. Cake one needs one hundred milliseconds, and cake three needs three hundred.",
               mark=["prints"], line=[0]),
             B("`map` gave three items of the type `Mono`, and icing started for zero cakes. The type shows the fault: `Flux<Mono<String>>`.",
               mark=["album"], line=[3, 4, 6, 7]),
         ]},
        {"part": 1, "title": "flatMap prints all at once, in the wrong order",
         "flat": {"svg": FLATMAP},
         "chips": ["`flatMap(cake -> ice(cake))`", "Results in the order of completion", "The cake before the wedding"],
         "show": WITH_PRINTS,
         "code": {"title": "Output of MapVsFlatMapDemo", "lines": [
             "  cake 1 is iced after 113 ms",
             "  cake 2 is iced after 214 ms",
             "  cake 3 is iced after 314 ms",
             "flatMap: [cake 1, cake 2, cake 3],",
             "  icing started for 3 cakes"]},
         "beats": [
             B("`flatMap` takes each ticket to a machine. In the code, it subscribes to each `Mono`.",
               mark=["prints"], set={"prints": {"busy": 3}}, move=[["fm", "msg", 0], ["fm", "msg", 500], ["fm", "msg", 1000]], n=3, hi=["m0", "m1", "m2"]),
             B("It does three things. It calls your function for each item, and it subscribes to each result at once.",
               mark=["frida"], notes=[["low", "1. call  2. subscribe at once", "plain"]], n=3, hi=["m0", "m1", "m2"]),
             B("Third, it sends each result down when the result arrives. The publisher that your function returns is the inner publisher.",
               mark=["album"], notes=[["low", "3. send when it arrives", "plain"]], n=3, hi=["p:item 3: 300 ms", "p:item 1: 100 ms", "p:item 2: 200 ms"]),
             B("The wedding needs three minutes, the dance one minute, and the cake two. Make a guess: which picture comes first?",
               mark=["prints"], n=3, hi=["p:item 3: 300 ms", "p:item 1: 100 ms", "p:item 2: 200 ms"]),
             B("Three machines print at the same time, and the album is ready early. The last cake came after three hundred fourteen milliseconds, not six hundred.",
               mark=["prints"], line=[0, 1, 2], set={"prints": {"busy": 0}, "album": {"pages": ["1", "2", "3"]}},
               move=[["fm", "req", 0, "back"], ["fa", "req", 900]], notes=[["right", "3 jobs: 314 ms, not 600 ms", "mint"]], n=6, hi=["m3", "m4", "m5"]),
             B("Then Nancy opens the album. First comes the dance, then the cake, and the wedding is last.",
               mark=["album", "nancy"], line=[3], set={"nancy": {"sad": True}}, n=6, hi=["m3", "m4", "m5"]),
         ]},
        {"part": 1, "title": "The quick result comes first, and one failure ends all",
         "chips": ["`flatMap` and its order", "No promise of the input order", "One error cancels the rest"],
         "show": WITH_PRINTS, "set": {"album": {"pages": ["1", "2", "3"]}, "nancy": {"sad": True}},
         "beats": [
             B("The output order of `flatMap` is the order of completion. It is not the input order.",
               mark=["album"], notes=[["left", "the order of completion", "sand"]]),
             B("The Javadoc of `flatMap` says that it does not necessarily preserve the original order.",
               mark=["album"]),
             B("In three runs, the first cake came after one hundred seven to one hundred fourteen milliseconds. The times change with the load on the computer.",
               mark=["prints"], notes=[["right", "first cake: 107 to 114 ms", "plain"]]),
             B("And one failure ends the stream. When a machine breaks, Frida stops all the machines.",
               mark=["prints"], set={"prints": {"busy": 0}}, move=[["fm", "kill", 0, "back"]]),
             B("In a test run, the first inner failed after fifty milliseconds. `flatMap` cancelled the other two, and it sent the error down.",
               mark=["frida"], notes=[["right", "1 error: 2 inners cancelled", "danger"]]),
             B("For now, no machine breaks. But Frida wants to be faster still.", mark=["frida"]),
         ]},
        # ---- part 2: no threads, the limit is demand
        {"part": 2, "title": "Frida sends all the pictures, and the lights go out",
         "chips": ["`flatMap(f)` with no limit", "256 calls in flight", "A shared service that fails"],
         "show": WITH_PRINTS,
         "code": {"title": "Measured on the test Mac", "lines": [
             "600 calls of 120 ms each:",
             "",
             "flatMap(f)      256 in flight",
             "                385 to 391 ms",
             "flatMap(f, 10)   10 in flight",
             "                about 7.6 s"]},
         "beats": [
             B("Frida sends all the pictures of the day at one time. The machines take them, and the lights go out.",
               mark=["prints"], set={"prints": {"dark": True}},
               move=[["fm", "msg", 0], ["fm", "msg", 400], ["fm", "msg", 800], ["fm", "msg", 1200]]),
             B("In the code, `flatMap` with no second argument has a limit of two hundred fifty-six inners at one time.",
               mark=["prints"], line=[2], notes=[["left", "no limit: 256 in flight", "danger"]]),
             B("A test with three items does not find this. It shows only under real load, when the inner calls a shared service.",
               mark=["prints"], line=[2, 3]),
             B("So give `flatMap` a second argument. With `flatMap(f, 4)`, four inners are in flight at most.",
               mark=["frida"], set={"prints": {"dark": False, "busy": 4}}, notes=[["right", "flatMap(f, 4): 4 at most", "mint"]]),
             B("The limit has a cost. Six hundred calls ran in less than half a second with no limit, and in about seven point six seconds with a limit of ten.",
               mark=["prints"], line=[4, 5]),
             B("So pick the number from the service: how many calls can it take at one time?", mark=["prints"]),
         ]},
        {"part": 2, "title": "The limit of flatMap is its demand",
         "flat": {"svg": DEMAND},
         "chips": ["`doOnRequest` before `flatMap`", "The first request is the limit", "One more for each end"],
         "show": WITH_PRINTS, "set": {"prints": {"busy": 2}},
         "code": {"title": "Output of FlatMapThreadsDemo", "lines": [
             "  flatMap(f)    requests: 256",
             "  flatMap(f, 2) requests: 2 1 1 1 1",
             "  concatMap(f)  requests: 1 1 1 1 1 1"]},
         "beats": [
             B("How does the limit work? Frida asks the pile for two pictures, because two machines are free.",
               mark=["frida"], move=[["pf", "msg", 0, "back"], ["pf", "req", 1000]], n=3, hi=["m0", "m1", "m2"]),
             B("When a machine is done, she asks for one more picture.",
               mark=["photos"], move=[["fm", "req", 0, "back"], ["pf", "msg", 900, "back"], ["pf", "req", 1800]], n=5, hi=["m3", "m4"]),
             B("In the code, the limit works through demand. `flatMap` first requests as many items as its limit.",
               mark=["frida"], line=[0, 1], n=5, hi=["m0"]),
             B("Then it requests one more item for each inner that completes. With a limit of two, the requests were two, one, one, one and one.",
               mark=["photos"], line=[1], notes=[["left", "requests: 2 1 1 1 1", "plain"]], n=8, hi=["m4", "m7"]),
             B("With no limit, it requested two hundred fifty-six items at once. Item three cannot come before an inner ends.",
               mark=["photos"], line=[0], n=8, hi=["m3", "m4", "m5"]),
         ]},
        {"part": 2, "title": "Frida prints nothing herself: flatMap makes no threads",
         "chips": ["`fromCallable` or `Mono.delay` inners", "The inner gives the threads", "Inners that block run in a row"],
         "show": WITH_PRINTS,
         "code": {"title": "Output of FlatMapThreadsDemo", "lines": [
             "1. synchronous inners:",
             "  iced cake 1 on main",
             "  iced cake 2 on main",
             "  iced cake 3 on main",
             "2. asynchronous inners:",
             "  iced cake 3 on parallel-3",
             "  iced cake 2 on parallel-2",
             "  iced cake 1 on parallel-1"]},
         "beats": [
             B("Frida only carries tickets. The machines do the work at the same time, and Frida prints nothing herself.",
               mark=["frida"], notes=[["left", "flatMap makes no threads", "sand"]]),
             B("In the first part of the demo, each inner is a `fromCallable`. The three inners ran on `main`, one after the other.",
               mark=["frida"], line=[0, 1, 2, 3]),
             B("In the second part, each inner is `Mono.delay`: a timer that ends on a thread of Reactor.",
               mark=["prints"], line=[4, 5, 6, 7], set={"prints": {"busy": 3}}),
             B("So the work at the same time comes from the inner publishers, such as a timer or a network call that does not block.",
               mark=["prints"], notes=[["right", "the inners give the threads", "plain"]]),
             B("`flatMap` only subscribes to many inners before the first one ends. The lights stay on, but the cake is still first.",
               mark=["album"], set={"album": {"pages": ["1", "2", "3"]}}),
         ]},
        # ---- part 3: concatMap and flatMapSequential
        {"part": 3, "title": "concatMap keeps the order, and the plane is gone",
         "flat": {"svg": CONCATMAP},
         "chips": ["`concatMap(f)`", "One inner at a time", "The times add up"],
         "show": WITH_PRINTS,
         "code": {"title": "Output of OrderingDemo", "lines": [
             "source 3, 1, 2; item i takes i x 100 ms",
             "",
             "flatMap    -> [1, 2, 3] about 300 ms",
             "concatMap  -> [3, 1, 2] about 600 ms",
             "  items after [308, 414, 624] ms"]},
         "beats": [
             B("With `concatMap`, Frida prints one picture, waits for it, and then starts the next picture.",
               mark=["frida"], set={"prints": {"busy": 1}}, move=[["fm", "msg", 0], ["fm", "req", 1500, "back"], ["fm", "msg", 2400]], n=2, hi=["m0", "m1"]),
             B("The order is correct: the wedding, the dance, the cake. But the plane is gone.",
               mark=["album", "nancy"], set={"album": {"pages": ["3", "1", "2"]}, "prints": {"busy": 0}},
               notes=[["left", "the order is good, and slow", "danger"]], n=6, hi=["m1", "m3", "m5"]),
             B("In the code, `concatMap` subscribes to one inner at a time. It requests one item, and it waits until the inner of that item completes.",
               mark=["prints"], line=[3], n=6, hi=["m0", "m2", "m4"]),
             B("The times add up: three hundred, then one hundred, then two hundred milliseconds. The run took about six hundred milliseconds.",
               mark=["prints"], line=[3, 4], notes=[["right", "concatMap: about 600 ms", "plain"]], n=6, hi=["m1", "m3", "m5"]),
             B("So ask one question. Does the work need the order, or only the result?", mark=["nancy"], n=6),
         ]},
        {"part": 3, "title": "flatMapSequential prints at once and holds early pictures",
         "chips": ["`flatMapSequential(f, n)`", "Results wait for the ones before", "Memory and a slow head"],
         "show": WITH_PRINTS,
         "code": {"title": "Output of OrderingDemo", "lines": [
             "flatMapSequential -> [3, 1, 2]",
             "  in about 300 ms",
             "  items after [313, 313, 313] ms",
             "",
             "any order, at once: flatMap(f, n)",
             "in order, at once:  flatMapSequential",
             "one after the other: concatMap(f)"]},
         "beats": [
             B("Here, only the album needs the order. So all the machines print, and Frida holds each early picture in her hand.",
               mark=["frida"], set={"prints": {"busy": 3}}, move=[["fm", "msg", 0], ["fm", "req", 1300, "back"]]),
             B("The wedding goes in first, then the dance, then the cake, and the plane is still at the airport.",
               mark=["album"], set={"album": {"pages": ["3", "1", "2"]}, "prints": {"busy": 0}},
               move=[["fa", "req", 0], ["fa", "req", 700], ["fa", "req", 1400]], notes=[["left", "in order, about 300 ms", "mint"]]),
             B("In the code, `flatMapSequential` subscribes to all inners at once. It holds a result until all the results before it are out.",
               mark=["frida"], line=[0, 1, 2]),
             B("That has two costs. A result that is ready early waits in memory, and one slow item at the front holds all the items behind it.",
               mark=["frida"], notes=[["right", "early results wait in memory", "plain"]]),
             B("And it puts the results in order, not the work. A tall cake needs `concatMap`, because a layer goes on only when the layer under it is firm.",
               mark=["prints"], line=[6]),
             B("With `flatMapSequential`, the test of the lesson counted four layers in work at one time.",
               mark=["prints"], line=[4, 5, 6]),
         ]},
        # ---- part 4: switchMap
        {"part": 4, "title": "Nancy changes her wish, and an old cover arrives",
         "chips": ["`flatMap` for each new wish", "Old work continues", "An old result arrives late"],
         "show": WITH_PRINTS, "set": {"album": {"cover": "?"}},
         "code": {"title": "SwitchMapDemo with flatMap", "lines": [
             "// typed: cr, then cro 100 ms later",
             "",
             "[cr-match0, cr-match1, cro-match0,",
             " cr-match2, cro-match1, cro-match2]"]},
         "beats": [
             B("For the cover, Nancy wants the kiss. Then she wants the car, and then the dog.",
               mark=["nancy"], move=[["nf", "msg", 0], ["nf", "msg", 1200], ["nf", "msg", 2400]]),
             B("With `flatMap`, each wish goes to a machine, and the car comes out last. The album shows an old wish.",
               mark=["album"], set={"album": {"cover": "car"}, "prints": {"busy": 2}}, move=[["fa", "kill", 900]],
               notes=[["left", "an old wish on the cover", "danger"]]),
             B("The real case is the search box on a website. Each prefix that a customer types starts a lookup.",
               mark=["nancy"], line=[0]),
             B("The customer typed c r, and then c r o. With `flatMap`, six suggestions came, and two old ones came after the new prefix.",
               mark=["album"], line=[2, 3], notes=[["right", "2 old results came late", "danger"]]),
         ]},
        {"part": 4, "title": "With switchMap, a new wish cancels the old print",
         "flat": {"svg": SWITCH},
         "chips": ["`switchMap(prefix -> suggestions(prefix))`", "Cancel the old, subscribe to the new", "Only the newest result"],
         "show": WITH_PRINTS, "set": {"album": {"cover": "?"}},
         "code": {"title": "Output of SwitchMapDemo", "lines": [
             "typed cr after 105 ms",
             "show cr-match0 after 179 ms",
             "typed cro after 215 ms",
             "  cancelled lookup for cr after 215 ms",
             "show cro-match0 after 279 ms",
             "show cro-match1 after 336 ms",
             "show cro-match2 after 406 ms"]},
         "beats": [
             B("With `switchMap`, each new wish cancels the old print. The dog is on the cover.",
               mark=["prints"], set={"album": {"cover": "dog"}, "prints": {"busy": 1}}, move=[["fm", "kill", 0], ["fa", "req", 1400]],
               notes=[["left", "switchMap: the newest wish", "mint"]], n=2, hi=["m0", "m1"]),
             B("In the code, `switchMap` cancels the inner of the item before. Then it subscribes to a new inner.",
               mark=["frida"], line=[2, 3], n=6, hi=["m4", "m5"]),
             B("The lookup for c r showed one suggestion. `switchMap` cancelled it in the same millisecond when c r o arrived.",
               mark=["album"], line=[1, 2, 3], n=6, hi=["m2", "m3", "m4"]),
             B("After that, only suggestions for c r o came.", mark=["album"], line=[4, 5, 6], n=7, hi=["m6"]),
             B("Use `switchMap` when a new item makes the old work useless.", mark=["nancy"], n=7),
         ]},
        {"part": 4, "title": "A cancel stops your program, not the far machine",
         "chips": ["`switchMap` and its source", "No backpressure", "Work that still finishes far away"],
         "show": P + ["plane"], "set": {"album": {"pages": ["3", "1", "2"]}},
         "beats": [
             B("`switchMap` has two limits. A cancel stops the inner in your program, and a machine in a different town can still finish.",
               mark=["album"], notes=[["left", "a far service can finish", "plain"]]),
             B("Also, `switchMap` gives no backpressure to its source. In a test run, it sent one request for `Long.MAX_VALUE` items.",
               mark=["photos"], notes=[["right", "1 request: Long.MAX_VALUE", "plain"]]),
             B("The album is ready, and in order. On the plane, the grandmother reads the story of the wedding, page by page.",
               mark=["plane"], set={"plane": {"fly": True}, "nancy": {"sad": False}}, move=[["fa", "req", 0]]),
             B("In your code, look for each `flatMap` with no limit around a shared service.",
               mark=["frida"], notes=[["left", "flatMap with no limit?", "sand"]]),
             B("Then ask one question: does the work need the order, or only the result?",
               mark=["album"], notes=[["right", "the order, or the result?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/rx-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
