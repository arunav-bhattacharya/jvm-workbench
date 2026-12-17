#!/usr/bin/env python3
"""The story video of rx-07, "Backpressure in practice": writes content/story/rx-07.json (rules: brief/STORY.md).

The plan:
- The place: your fish hall at the harbour, on the evening of the harbour feast. The money of the feast pays for a
  new lifeboat.
- The people: Wilma (at the table with ice: the subscriber, or the operator between the two sides) and Patsy (the
  cook who wants fish: the code at the end of the chain).
- The stake: fresh fish for the feast, with no fish on the floor, no old fish, and a van for each box.
- The steps of the idea: a request is a number that goes up the chain, and an operator can change it; limitRate
  changes one large request into small requests; a source that cannot slow down needs a loss policy; a buffer with no
  size does not slow the source; the limit of flatMap protects the service that you call (the five parts of the
  lesson, in order).
- The first fix that fails: "bring all of it" (a request with no limit); no rule for the boats (an overflow error);
  the yard with room for all (a buffer with no size); all vans at one time (flatMap with no limit).
- The turn: limitRate; a loss policy chosen by the cost of one lost item; a buffer with a size, or a named strategy
  in Flux.create; the limit of the van firm as the second argument of flatMap.
- Sequence diagrams: a BaseSubscriber that requests two, then one; limitRate(100) between blockLast and the
  database; Flux.interval that has no request for tick 1.
- The real thing: DemandDemo, LimitRateDemo, OverflowDemo, BacklogDemo and CourierLimitDemo in code panels, with the
  output of the test Mac.
- The cost or the limit: limitRate counts items and not time, and it cannot slow a source that does not obey; no
  onBackpressure operator slows the source; a larger limit than the service permits is not a little faster.
- The return: the town eats, and the lifeboat is paid. In your code, look for the places where items wait, and ask
  how many have room there.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

# DemandDemo, run 1: a BaseSubscriber requests two, then one more after each item
OBEY = seq(["BaseSubscriber", "Flux.range"], [
    {"from": "BaseSubscriber", "to": "Flux.range", "label": "subscribe"},
    {"from": "Flux.range", "to": "BaseSubscriber", "label": "onSubscribe", "kind": "async"},
    {"from": "BaseSubscriber", "to": "Flux.range", "label": "request(2)"},
    {"from": "Flux.range", "to": "BaseSubscriber", "label": "onNext(1)", "kind": "async"},
    {"from": "BaseSubscriber", "to": "Flux.range", "label": "request(1)"},
    {"from": "Flux.range", "to": "BaseSubscriber", "label": "onNext(2)", "kind": "async"},
    {"from": "BaseSubscriber", "to": "Flux.range", "label": "request(1)"},
    {"from": "Flux.range", "to": "BaseSubscriber", "label": "onNext(3)", "kind": "async"},
], label="A sequence diagram: request(2), then one item and request(1), again and again")

# LimitRateDemo, run 2: blockLast asks for all; limitRate(100) asks the database for 100, then 75 after 75 rows
RATE = seq(["blockLast()", "limitRate(100)", "database"], [
    {"from": "blockLast()", "to": "limitRate(100)", "label": "request(MAX_VALUE)"},
    {"from": "limitRate(100)", "to": "database", "label": "request(100)"},
    {"from": "database", "to": "limitRate(100)", "label": "75 rows", "kind": "async"},
    {"from": "limitRate(100)", "to": "database", "label": "request(75)"},
    {"from": "database", "to": "limitRate(100)", "label": "75 rows", "kind": "async"},
    {"from": "limitRate(100)", "to": "database", "label": "request(75)"},
    {"from": "limitRate(100)", "to": "blockLast()", "label": "1,000 rows, 14 requests", "kind": "async"},
], label="A sequence diagram: limitRate(100) changes a request for all into requests of 100, then 75")

# OverflowDemo, run 1: Flux.interval sends tick 1 with no demand, and the stream fails
OVERFLOW = seq(["Flux.interval", "screen"], [
    {"from": "screen", "to": "Flux.interval", "label": "subscribe"},
    {"from": "Flux.interval", "to": "screen", "label": "onNext(0)", "kind": "async"},
    {"from": "Flux.interval", "to": "Flux.interval", "label": "tick 1, and no request"},
    {"from": "Flux.interval", "to": "screen", "label": "onError: lack of requests", "kind": "async"},
], label="A sequence diagram: Flux.interval sends reading 0, has no request for tick 1, and sends an error")
ST = json.loads((ROOT / "content/lessons/rx-07.json").read_text())["stage"]

SAY = {"request(n)": "request of n", "blockLast()": "block last", "block()": "block", "take(3)": "take of three",
       "limitRate(100)": "limit rate of one hundred", "limitRate(100, 0)": "limit rate of one hundred and zero",
       "take(100)": "take of one hundred", "Long.MAX_VALUE": "long max value", "count()": "count",
       "onBackpressureBuffer(10)": "on backpressure buffer of ten", "onBackpressureBuffer()": "on backpressure buffer",
       "Flux.interval": "flux interval", "BUFFER": "buffer", "LATEST": "latest",
       "flatMap(call, 4)": "flat map with a limit of four", "flatMap(call, 20)": "flat map with a limit of twenty"}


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

COLD = ["boats", "wilma", "patsy", "cold", "bin"]
YARD = ["boats", "wilma", "patsy", "cold", "yard"]
VANS = ["boats", "wilma", "patsy", "cold", "vans"]

STORY = {
    "slug": "rx-07", "lesson": "rx-07", "section": 0,
    "title": "Fish for the harbour feast: backpressure from the cook to the boats",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": ST["slots"], "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: request(n)
        {"part": 0, "title": "Patsy cooks for the lifeboat, and Wilma asks for fish",
         "chips": ["A request for two boxes", "Two boxes come", "Too much, or too little"],
         "show": COLD,
         "beats": [
             B("Tonight is the harbour feast, and its money pays for a new lifeboat. Patsy cooks, and she needs fresh fish.",
               mark=["patsy"]),
             B("In your fish hall, Wilma has one table with ice. The table has room for a few boxes only.",
               mark=["wilma"], set={"wilma": {"fish": 1}}),
             B("She asks the cold store for two boxes, and two boxes come.",
               mark=["wilma", "cold"], set={"wilma": {"fish": 2}}, move=[["cw", "ping", 0, "back"], ["cw", "req", 1300], ["cw", "req", 1800]]),
             B("The cold store waits for her call, but the boats do not wait. How does Wilma keep the fish off the floor?",
               mark=["boats"]),
         ]},
        {"part": 0, "title": "A request is a number that goes up",
         "chips": ["`doOnRequest` after the source", "Each operator changes the number", "A request with no limit"],
         "show": COLD, "set": {"wilma": {"fish": 2}},
         "code": {"title": "Output of DemandDemo", "lines": [
             "blockLast() alone    [9223372036854775807]",
             "take(3)              [3]",
             "limitRate(10)        [10, 8, 8, 8, 8, 8]",
             "publishOn(single())  [256, 192, 192, 192]",
             "flatMap(call, 4)     [4, 1, 1, 1, 1]",
             "concatMap(call)      [1, 1, 1, 1]"]},
         "beats": [
             B("In the code, her call is `request(n)`. A subscriber tells its publisher how many items it can take, and the publisher sends no more.",
               mark=["cold"], notes=[["left", "request(n): how many", "sand"]]),
             B("The number goes up the chain, from the subscriber to the source. Each operator on the way can change it.",
               mark=["wilma"]),
             B("The demo prints the requests that reach the source, in six chains. `blockLast()` alone asked for `Long.MAX_VALUE`: no limit.",
               mark=["cold"], line=[0], notes=[["right", "Long.MAX_VALUE: no limit", "plain"]]),
             B("`take(3)` needs three items, so it asked for three.", mark=["wilma"], line=[1]),
             B("`limitRate` and `publishOn` hold a queue. They ask for one batch, and they ask again when three quarters of it is gone.",
               mark=["wilma"], line=[2, 3]),
             B("`flatMap` with a limit of four asked for four, and then for one more each time a call ended. `concatMap` asked for one at a time.",
               mark=["wilma"], line=[4, 5]),
         ]},
        {"part": 0, "title": "A source that obeys slows down by itself",
         "flat": {"svg": OBEY},
         "chips": ["`BaseSubscriber`", "`request(2)`, then `request(1)`", "Most code writes no requests"],
         "show": COLD, "set": {"wilma": {"fish": 2}},
         "code": {"title": "DemandDemo, run 1", "lines": [
             "protected void hookOnSubscribe(...) {",
             "  request(2);   // the first request",
             "}",
             "protected void hookOnNext(Integer i) {",
             "  request(1);   // one more after each",
             "}",
             "",
             "request(2) got 1 request(1) got 2 ..."]},
         "beats": [
             B("In most code, you do not write the requests. `subscribe` with a lambda, `block()` and `blockLast()` ask for all items.",
               mark=["patsy"], n=0),
             B("To write them yourself, extend `BaseSubscriber`. This one asks for two items first, and then for one more after each item.",
               mark=["wilma"], line=[0, 1, 3, 4], n=3, hi=["m1", "m2"]),
             B("The demo printed a request for two, then an item, then a request for one, and so on.",
               mark=["wilma"], line=[7], move=[["cw", "ping", 0, "back"], ["cw", "req", 1000]], n=8, hi=["m2", "m3", "m4", "m5", "m6", "m7"]),
             B("A source that obeys the requests makes fewer items when no one asks. `Flux.range` is such a source, and so is the cold store.",
               mark=["cold"], notes=[["right", "the source obeys: no code", "mint"]], n=8, hi=["p:Flux.range"]),
             B("Then backpressure works from the subscriber to the source. But Patsy is in a hurry, and she shouts: bring all of it!",
               mark=["patsy"], n=8),
         ]},
        # ---- part 1: limitRate
        {"part": 1, "title": "All the boxes come, and fish lie on the floor",
         "chips": ["`blockLast()` or `count()` at the end", "One request with no limit", "The full table at one time"],
         "show": COLD,
         "code": {"title": "Output of LimitRateDemo", "lines": [
             "1. no limitRate",
             "   1000 rows arrived, 1 request,",
             "   the largest: 9223372036854775807"]},
         "beats": [
             B("The cold store obeys, and it sends every box. The table is full, and the fish lie on the floor.",
               mark=["wilma"], set={"wilma": {"fish": 4, "over": True, "sad": True}, "cold": {"boxes": 0}},
               move=[["cw", "req", 0], ["cw", "req", 400], ["cw", "req", 800], ["cw", "req", 1200]],
               notes=[["left", "1 request, with no limit", "danger"]]),
             B("The real case is a night report that reads the order rows of one day from a database. The reader fetches as many rows as the request says.",
               mark=["cold"]),
             B("A `blockLast()` or a `count()` at the end sends a request with no limit, like Patsy. So the database fetches the full table at one time.",
               mark=["patsy"], line=[0, 1, 2]),
         ]},
        {"part": 1, "title": "limitRate asks for small parts",
         "flat": {"svg": RATE},
         "chips": ["`limitRate(100)`", "100, then 75 at a time", "`take(100)` ends the stream"],
         "show": COLD,
         "code": {"title": "Output of LimitRateDemo", "lines": [
             "2. limitRate(100)",
             "   1000 rows, 14 requests",
             "   first: [100, 75, 75, 75, 75]",
             "3. limitRate(100, 0)",
             "   1000 rows, 11 requests",
             "   first: [100, 100, 100, 100, 100]",
             "4. take(100)",
             "    100 rows,  1 request: [100]"]},
         "beats": [
             B("So Wilma stands between them, and `limitRate` is her rule. Patsy wants all, and Wilma asks for small parts.",
               mark=["wilma"], set={"wilma": {"fish": 2}, "cold": {"boxes": 8}}, move=[["cw", "ping", 0, "back"], ["cw", "req", 1000]], n=2, hi=["m0", "m1"]),
             B("When most of a part is gone, she calls for the next one. All the boxes arrive, and the floor stays clean.",
               mark=["wilma"], move=[["wp", "req", 0], ["cw", "ping", 900, "back"], ["cw", "req", 1800]],
               notes=[["right", "limitRate(100): 100, then 75", "mint"]], n=4, hi=["m2", "m3"]),
             B("`limitRate(100)` asked for one hundred rows. After seventy-five of them, it asked for seventy-five more.",
               mark=["cold"], line=[0, 1, 2], n=4, hi=["m1", "m3"]),
             B("All one thousand rows arrived, in fourteen requests.", mark=["patsy"], line=[1], n=7, hi=["m6"]),
             B("With a second argument of zero, it asks again only when the full batch arrived. That fits a service that answers in pages.",
               mark=["cold"], line=[3, 4, 5], n=7),
             B("`take(100)` also asks for one hundred rows, but it ends the stream after them.",
               mark=["wilma"], line=[6, 7], n=7),
         ]},
        {"part": 1, "title": "The rule goes on the line after the source",
         "chips": ["`rows(day).limitRate(100).concatMap(...)`", "Small requests to the database", "Items, not time"],
         "show": COLD, "set": {"wilma": {"fish": 2}},
         "code": {"title": "The night report", "lines": [
             "Flux<OrderRow> report =",
             "    orderBook.rows(day)",
             "        .limitRate(100)",
             "        .concatMap(archive::store);",
             "",
             "the source saw: 100, 75, 75, 75, ..."]},
         "beats": [
             B("In the report, `limitRate` goes on the line after the source. The database got the requests one hundred, then seventy-five, and so on.",
               mark=["cold"], line=[1, 2, 5]),
             B("The operator has two limits. It counts items, and not time: it is not a limit of calls for each second.",
               mark=["wilma"], notes=[["left", "items, not time", "plain"]]),
             B("And it cannot help with a source that does not obey requests.",
               mark=["boats"], notes=[["right", "no help for the boats", "danger"]]),
             B("The cold store can wait for a call. The boats cannot.", mark=["boats"]),
         ]},
        # ---- part 2: a loss policy
        {"part": 2, "title": "The boats do not wait, and the stream fails",
         "flat": {"svg": OVERFLOW},
         "chips": ["`Flux.interval(Duration.ofMillis(1))`", "Items that no one asked for", "An error at reading one"],
         "show": COLD, "set": {"wilma": {"fish": 2}},
         "code": {"title": "Output of OverflowDemo", "lines": [
             "1. no operator",
             "  thermometer at reading 0,",
             "  screen got [0]",
             "  then the error: Could not emit",
             "  tick 1 due to lack of requests"]},
         "beats": [
             B("The boats come in, and they unload. They do not ask Wilma if she has room.",
               mark=["boats"], set={"wilma": {"fish": 4}}, move=[["bw", "req", 0], ["bw", "req", 500], ["bw", "req", 1000]], n=0),
             B("The real case is the thermometer of an oven. It sends a reading each millisecond, and a screen needs ten milliseconds to draw one.",
               mark=["boats"], notes=[["left", "1 reading each ms", "plain"]], n=0),
             B("In the code, `Flux.interval` is the stand-in. It sends a number each millisecond, and it does not wait for a request.",
               mark=["boats"], line=[1], n=2, hi=["m1"]),
             B("With no rule between the two, reading one arrived before a request, and the stream failed.",
               mark=["wilma"], line=[2, 3, 4], notes=[["right", "no rule: an error at reading 1", "danger"]], n=4, hi=["m2", "m3"]),
         ]},
        {"part": 2, "title": "Four rules for the fish that nobody asked for",
         "chips": ["`onBackpressureBuffer`, `Drop`, `Latest`, `Error`", "The source is as fast as before", "Each rule loses something"],
         "show": COLD, "set": {"wilma": {"fish": 4}},
         "code": {"title": "Output of OverflowDemo", "lines": [
             "2. Buffer(10)  screen got [0 ... 10]",
             "     then: The receiver is overrun",
             "3. Drop        screen got 20 readings",
             "     (258 readings dropped)",
             "4. Latest      screen got 20 readings,",
             "     thermometer at reading 263",
             "5. Error       screen got [0]",
             "     then: The receiver is overrun"]},
         "beats": [
             B("So Wilma needs a rule for each box that she did not ask for. In the code, an `onBackpressure` operator is that rule.",
               mark=["wilma"]),
             B("It asks the source for all items, so the source does not fail. Then it applies one policy to each item that nobody asked for.",
               mark=["boats"]),
             B("`onBackpressureBuffer(10)` keeps ten readings. When one more arrives, it cancels the source and sends an error after the ten.",
               mark=["wilma"], line=[0, 1]),
             B("`onBackpressureDrop` throws the reading away. `onBackpressureLatest` keeps only the newest reading.",
               mark=["bin"], line=[2, 3, 4, 5], move=[["wb", "kill", 0]]),
             B("`onBackpressureError` sends an error at the first such reading.", mark=["wilma"], line=[6, 7]),
             B("The thermometer sent more than two hundred sixty readings while the screen drew twenty. No operator slowed it.",
               mark=["boats"], line=[3, 5], notes=[["left", "no rule slows the boats", "plain"]]),
         ]},
        {"part": 2, "title": "What does one lost box cost?",
         "chips": ["Latest, Drop, or a Buffer with a size", "A policy for each kind of data", "An order lost in silence"],
         "show": COLD, "set": {"wilma": {"fish": 2}},
         "beats": [
             B("So ask one question: what does one lost item cost?", mark=["wilma"]),
             B("For the temperature of the sea, keep only the latest. A new reading replaces an old one.",
               mark=["wilma"], notes=[["left", "a temperature: Latest", "mint"]]),
             B("A count of the seagulls is a sample. It can go into the bin, and you count the drops.",
               mark=["bin"], move=[["wb", "kill", 0]], notes=[["right", "a sample: Drop, and count", "mint"]]),
             B("But a box for the feast is an order. It must not go away in silence, so use a buffer with a size, because its error is visible.",
               mark=["patsy"], notes=[["left", "an order: a Buffer with a size", "mint"]]),
             B("So where can the boxes wait?", mark=["wilma"]),
         ]},
        # ---- part 3: a buffer with no size
        {"part": 3, "title": "The yard has room for all, until the sun comes up",
         "chips": ["`onBackpressureBuffer()` with no size", "No error, and a long queue", "The oldest fish first"],
         "show": YARD,
         "code": {"title": "Output of BacklogDemo", "lines": [
             "after 100 ms: 109 sent,  8 shown,",
             "              101 wait in memory",
             "after 300 ms: 335 sent, 26 shown,",
             "              309 wait in memory",
             "after 500 ms: 553 sent, 42 shown,",
             "              511 wait in memory"]},
         "beats": [
             B("Wilma puts the boxes in the yard behind the hall. It always has room, nothing is lost, and everybody is happy.",
               mark=["yard"], set={"yard": {"boxes": 5}}, move=[["bw", "req", 0], ["wy", "req", 900], ["bw", "req", 1500], ["wy", "req", 2400]]),
             B("Then the sun comes up. The pile grows and grows, and Patsy gets the oldest fish first.",
               mark=["yard", "patsy"], set={"yard": {"boxes": 12, "smell": True}, "patsy": {"sad": True}},
               move=[["wy", "req", 0], ["wy", "req", 500], ["wy", "req", 1000]], notes=[["left", "after 500 ms: 511 wait", "danger"]]),
             B("In the code, this is `onBackpressureBuffer()` with no size. It removes the error, and the source is as fast as before.",
               mark=["boats"]),
             B("The screen got each reading in order, and no error came. That looks correct, and it is the problem.",
               mark=["patsy"], line=[0, 1]),
             B("After five hundred milliseconds, the screen showed reading forty-two, and the oven was at reading five hundred fifty-three.",
               mark=["yard"], line=[4, 5]),
             B("The queue grows as long as the program runs, and the memory of a program has a limit.",
               mark=["yard"], notes=[["right", "memory has a limit", "danger"]]),
         ]},
        {"part": 3, "title": "Give the yard a size, and name the policy",
         "chips": ["`Flux.create` with a strategy", "`BUFFER` is the default", "999,990 orders in memory"],
         "show": YARD, "set": {"yard": {"boxes": 12, "smell": True}, "patsy": {"sad": True}},
         "code": {"title": "BacklogDemo, run 2", "lines": [
             "1,000,000 pushed, 10 asked for:",
             "  no strategy  999990 wait in memory",
             "  LATEST            1 wait",
             "  DROP              0 wait",
             "",
             "Flux.<Reading>create(",
             "  sink -> thermometer.onReading(...),",
             "  FluxSink.OverflowStrategy.LATEST);"]},
         "beats": [
             B("So give the yard a size. When it is full, an error comes, and a person can act on it.",
               mark=["yard"], set={"yard": {"boxes": 4, "smell": False}, "patsy": {"sad": False}},
               notes=[["right", "a size: the error is visible", "mint"]]),
             B("`Flux.create` changes a callback API into a `Flux`. A callback API calls your code for each event, and it does not look at requests.",
               mark=["boats"], line=[5, 6]),
             B("With no strategy, `Flux.create` uses `BUFFER`, and that buffer has no size. A callback pushed one million orders to a subscriber that asked for ten.",
               mark=["yard"], line=[0, 1]),
             B("Nine hundred ninety-nine thousand nine hundred ninety orders waited in memory, with no error.",
               mark=["yard"], line=[1], notes=[["left", "no strategy: 999990 wait", "danger"]]),
             B("So name the strategy on the line of the bridge. With `LATEST`, one order waited.",
               mark=["wilma"], line=[2, 7]),
             B("No rule slows the boats. Only a source that obeys `request(n)` slows down, so choose one when you can.",
               mark=["cold"]),
         ]},
        # ---- part 4: the limit of flatMap
        {"part": 4, "title": "Wilma orders all the vans, and the firm says no",
         "chips": ["`flatMap(courier::book)`", "As many as 256 open requests", "180 of 200 refused"],
         "show": VANS,
         "code": {"title": "Output of CourierLimitDemo", "lines": [
             "deliveries.flatMap(courier::book);",
             "",
             "1. flatMap(call)",
             "   20 booked, 180 refused, in 93 ms"]},
         "beats": [
             B("Now the fresh fish must go out to the kitchens of the town.", mark=["wilma"]),
             B("Wilma orders all the vans at the same time. The firm takes twenty orders, and it refuses the others.",
               mark=["vans"], move=[["wv", "req", 0], ["wv", "req", 400], ["wv", "req", 800], ["wv", "kill", 2200, "back"], ["wv", "kill", 2700, "back"]],
               notes=[["left", "no limit: 180 of 200 refused", "danger"]]),
             B("The real case is a bakery that books a courier van for each of two hundred cake deliveries. The courier permits twenty open requests, and it answers after fifty milliseconds.",
               mark=["vans"], line=[0]),
             B("In the code, `flatMap` with no limit opens as many as two hundred fifty-six calls. All two hundred requests opened at one time, and the courier refused one hundred eighty.",
               mark=["wilma"], line=[2, 3]),
         ]},
        {"part": 4, "title": "The limit of the firm is the limit of flatMap",
         "chips": ["`flatMap(courier::book, 20)`", "20 open calls, 200 of 200 booked", "A limit of 25 loses 180"],
         "show": VANS,
         "code": {"title": "Output of CourierLimitDemo", "lines": [
             "deliveries.flatMap(courier::book, 20);",
             "",
             "2. flatMap(call, 20)",
             "   200 booked, 0 refused, in 561 ms",
             "",
             "20 open calls of 50 ms:",
             "   at most 400 calls each second"]},
         "beats": [
             B("So Wilma gives the number of the firm. Then each box gets a van.",
               mark=["vans"], line=[0], move=[["wv", "req", 0], ["wv", "back", 1300, "back"], ["wv", "req", 2200]],
               notes=[["right", "a limit of 20: 200 of 200", "mint"]]),
             B("`flatMap(call, 20)` booked all two hundred vans in ten rounds of about fifty milliseconds. It stopped one hundred eighty requests that had no chance.",
               mark=["vans"], line=[2, 3]),
             B("That limit also goes up to the cold store. It sends only as fast as the vans drive.",
               mark=["cold"], move=[["cw", "ping", 0, "back"]]),
             B("Take the smallest limit on the path. Little's law gives the rate: twenty open calls of fifty milliseconds are at most four hundred calls each second.",
               mark=["wilma"], line=[5, 6]),
             B("A larger number is not a little faster. With a limit of twenty-five, the demo booked twenty vans and lost one hundred eighty.",
               mark=["vans"], notes=[["left", "a limit of 25: 20 booked", "danger"]]),
             B("Each refused call ended at once, so `flatMap` started the next call, and the courier refused it too.",
               mark=["vans"]),
         ]},
        {"part": 4, "title": "The town eats, and the lifeboat is paid",
         "chips": ["request, limitRate, a policy, a limit", "Items wait only where there is room", "A queue with no size"],
         "show": COLD,
         "beats": [
             B("Wilma asks the cold store for small parts, and the bin and the size of the yard handle the boats.",
               mark=["wilma"], set={"wilma": {"fish": 2}}, move=[["cw", "ping", 0, "back"], ["cw", "req", 1000]]),
             B("Patsy cooks, the town eats, and the lifeboat is paid.",
               mark=["patsy"], move=[["wp", "req", 0]]),
             B("In your code, look for each place where the items wait. Then ask: how many have room there?",
               mark=["wilma"], notes=[["left", "where do items wait?", "sand"], ["right", "how many have room?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/rx-07.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
