#!/usr/bin/env python3
"""The story video of rx-04, "Combining streams: zip, merge, concat, combineLatest": writes content/story/rx-04.json
(rules: brief/STORY.md).

The plan:
- The place: your gift shop at the harbour. Roger forgot the birthday of his wife, and the ferry to her leaves soon.
- The people: Sandy (she packs the basket: the operator that joins the sources) and Roger (the customer: the
  subscriber).
- The stake: one full gift basket, and the correct price, before the ferry leaves.
- The steps of the idea: four ways to join two sources and the two questions (when does it subscribe, when does it
  send); merge and concat, and the source with no end; Mono.zip starts all calls at once; an empty source makes the
  zip complete empty; combineLatest follows each change; the first error ends the combined stream (the six parts of
  the lesson, in order).
- The first fix that fails: concat behind honey that never ends; three calls one after the other; a zip with a store
  that has no cards; zip for a price board that must follow each change.
- The turn: merge for sources with no end; Mono.zip for a fan-out; defaultIfEmpty or switchIfEmpty on each source;
  combineLatest with a first value; a DelayError form when the other results still have a use.
- Sequence diagrams: concat subscribes late; Mono.zip subscribes to all at once; an empty source and a first
  error each end the zip and cancel the other lookups.
- The real thing: FourWaysDemo, MergeConcatDemo, FanOutDemo, ZipDemo, CombineLatestDemo and the scratch run of the
  errors, in code panels, with the output of the test Mac.
- The cost or the limit: mergeSequential holds early items in a buffer; a Mono<Void> cannot be a source of zip;
  combineLatest sends nothing until each source has an item; the DelayError forms do not try again.
- The return: Roger on the ferry with his basket. In your code, look for each source of a zip that can be empty,
  and for a concat behind a source with no end.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

# MergeConcatDemo: concat subscribes to the website only when the counter completes
CONCAT = seq(["concat", "counter", "web"], [
    {"from": "concat", "to": "counter", "label": "subscribe: 0 ms"},
    {"from": "counter", "to": "concat", "label": "onNext × 3: 33, 70, 100 ms", "kind": "async"},
    {"from": "counter", "to": "concat", "label": "onComplete()", "kind": "async"},
    {"from": "concat", "to": "web", "label": "subscribe: 100 ms"},
    {"from": "web", "to": "concat", "label": "onNext × 3: 142, 184, 227 ms", "kind": "async"},
], label="A sequence diagram: concat subscribes to the web source only after the counter completes")

# FanOutDemo: Mono.zip subscribes to the three lookups at once and sends one tuple with the slowest
FANOUT = seq(["Mono.zip", "price", "fee", "tax"], [
    {"from": "Mono.zip", "to": "price", "label": "subscribe: 0 ms"},
    {"from": "Mono.zip", "to": "fee", "label": "subscribe: 0 ms"},
    {"from": "Mono.zip", "to": "tax", "label": "subscribe: 0 ms"},
    {"from": "price", "to": "Mono.zip", "label": "onNext: 100 ms", "kind": "async"},
    {"from": "tax", "to": "Mono.zip", "label": "onNext: 200 ms", "kind": "async"},
    {"from": "fee", "to": "Mono.zip", "label": "onNext: 300 ms", "kind": "async"},
    {"from": "Mono.zip", "to": "Mono.zip", "label": "one tuple: 303 ms"},
], label="A sequence diagram: Mono.zip subscribes to three lookups at once and sends one tuple after the slowest")

# ZipDemo: an empty discount completes the zip with no value, and the zip cancels the price lookup
EMPTY = seq(["Mono.zip", "price", "fee", "discount"], [
    {"from": "Mono.zip", "to": "price", "label": "subscribe"},
    {"from": "Mono.zip", "to": "fee", "label": "subscribe"},
    {"from": "Mono.zip", "to": "discount", "label": "subscribe"},
    {"from": "discount", "to": "Mono.zip", "label": "onComplete(), no value", "kind": "async"},
    {"from": "Mono.zip", "to": "price", "label": "cancel()"},
    {"from": "Mono.zip", "to": "Mono.zip", "label": "empty: result null"},
], label="A sequence diagram: an empty discount completes Mono.zip with no value, and the zip cancels the price lookup")

# a scratch run: the price fails at 50 ms, and Mono.zip cancels the fee lookup and fails at 60 ms
FIRSTERR = seq(["Mono.zip", "price", "fee"], [
    {"from": "Mono.zip", "to": "price", "label": "subscribe"},
    {"from": "Mono.zip", "to": "fee", "label": "subscribe"},
    {"from": "price", "to": "Mono.zip", "label": "onError: 50 ms", "kind": "async"},
    {"from": "Mono.zip", "to": "fee", "label": "cancel(): 59 ms"},
    {"from": "Mono.zip", "to": "Mono.zip", "label": "onError: 60 ms"},
], label="A sequence diagram: the price lookup fails, and Mono.zip cancels the fee lookup and sends the error")
ST = json.loads((ROOT / "content/lessons/rx-04.json").read_text())["stage"]

SAY = {"getT1()": "get T one", "Mono<Void>": "mono of void", "Mono.when(a, b)": "mono when",
       "save.then(price)": "save then price", "startWith": "start with"}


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


THINGS = json.loads(json.dumps(ST["things"]))
THINGS["honey"]["name"] = "Honey"
THINGS["tea"]["name"] = "Tea"
THINGS["cards"]["name"] = "Cards"
LINKS = dict(ST["links"])

TWO = ["honey", "tea", "sandy", "roger", "ferry"]
THREE = ["honey", "tea", "cards", "sandy", "roger"]
BOARD = ["honey", "tea", "sandy", "roger", "price"]

STORY = {
    "slug": "rx-04", "lesson": "rx-04", "section": 0,
    "title": "One gift basket before the ferry: merge, concat, zip and combineLatest",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": ST["slots"], "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: four ways
        {"part": 0, "title": "Roger needs a gift before the ferry leaves",
         "chips": ["Two shelves, one basket", "Things come from two places", "No gift, and the ferry is gone"],
         "show": TWO,
         "beats": [
             B("Roger forgot the birthday of his wife, and the ferry to her leaves soon. He runs into your gift shop at the harbour.",
               mark=["roger", "ferry"]),
             B("Sandy packs a gift basket. Her helpers bring honey to one shelf and tea to the other shelf.",
               mark=["sandy"], move=[["hs", "req", 0], ["ts", "req", 900]]),
             B("In the code, each shelf is a source: a stream of items. Sandy is the operator that joins the two sources.",
               mark=["honey", "tea"], notes=[["left", "a shelf is a source", "sand"]]),
             B("She can join them in four ways. Which way gives Roger a good basket in time?",
               mark=["sandy"]),
         ]},
        {"part": 0, "title": "Two questions tell the four ways apart",
         "chips": ["`merge`, `concat`, `zip`, `combineLatest`", "When it subscribes, when it sends", "The wrong way for the job"],
         "show": TWO,
         "code": {"title": "FourWaysDemo.java", "lines": [
             "Flux.merge(counter, web)",
             "Flux.concat(counter, web)",
             "Flux.zip(counter, web,",
             "    (c, w) -> c + \"+\" + w)",
             "Flux.combineLatest(counter, web,",
             "    (c, w) -> c + \"+\" + w)"]},
         "beats": [
             B("Ask two questions about each way: when does Sandy go to a shelf, and when does a thing go into the basket?",
               mark=["sandy"], notes=[["left", "when does it subscribe?", "plain"], ["right", "when does it send?", "plain"]]),
             B("With `merge`, she watches the two shelves at once, and she takes each thing when it comes.",
               mark=["sandy"], line=[0], move=[["hs", "req", 0], ["ts", "req", 500], ["hs", "req", 1000]]),
             B("With `concat`, she takes all the honey first. She goes to the tea only when the honey ends.",
               mark=["honey"], line=[1], move=[["hs", "req", 0], ["hs", "req", 600], ["ts", "req", 1500]]),
             B("With `zip`, each basket gets one jar and one box: the first with the first, the second with the second.",
               mark=["sandy"], line=[2, 3], set={"sandy": {"honey": True, "tea": True}}),
             B("With `combineLatest`, a sign shows the newest jar and the newest box, after each change.",
               mark=["sandy"], line=[4, 5]),
             B("The demo is a bakery. Orders come from the counter and from the website, and the four operators get the same two sources.",
               mark=["honey", "tea"], line=[0, 1, 2, 4]),
         ]},
        {"part": 0, "title": "Six items, six items, three pairs and five pairs",
         "chips": ["`FourWaysDemo`", "Each operator, its own result", "A late start, or a missed state"],
         "show": TWO, "set": {"sandy": {"honey": True, "tea": True}},
         "code": {"title": "Output of FourWaysDemo", "lines": [
             "counter: c0 c1 c2 at 30, 60, 90 ms",
             "web:     w0 w1 w2 at 40, 80, 120 ms",
             "",
             "merge   6 in 130 ms: c0 w0 c1 w1 c2 w2",
             "concat  6 in 220 ms: c0 c1 c2 w0 w1 w2",
             "zip     3 in 134 ms: c0+w0 c1+w1 c2+w2",
             "combineLatest 5 in 134 ms: c0+w0",
             "  c1+w0 c1+w1 c2+w1 c2+w2"]},
         "beats": [
             B("The counter sent three orders after thirty, sixty and ninety milliseconds. The website sent three after forty, eighty and one hundred twenty.",
               mark=["honey", "tea"], line=[0, 1]),
             B("`merge` mixed the orders by the time of arrival. It gave six items in one hundred thirty milliseconds.",
               mark=["sandy"], line=[3]),
             B("`concat` started the website only after the counter completed. So it took ninety milliseconds longer.",
               mark=["tea"], line=[4], notes=[["left", "concat: 220 ms", "danger"]]),
             B("`zip` made three pairs by position. `combineLatest` sent a new pair after each change: five pairs.",
               mark=["sandy"], line=[5, 6, 7]),
             B("The first counter order gave no pair, because the website had no item yet.",
               mark=["tea"], line=[6]),
             B("`merge` and `concat` pass the items with no change. `zip` and `combineLatest` make a new value from one item of each source.",
               mark=["sandy"], notes=[["right", "zip, combineLatest: a new value", "plain"]]),
         ]},
        # ---- part 1: merge and concat
        {"part": 1, "title": "concat goes to the second shelf late",
         "flat": {"svg": CONCAT},
         "chips": ["`Flux.concat(a, b)`", "`b` starts after `a` completes", "The clock of `b` starts late"],
         "show": TWO,
         "code": {"title": "Output of MergeConcatDemo", "lines": [
             "concat:",
             "  [  0 ms] counter subscribed",
             "  [100 ms] web subscribed",
             "  [counter-0, ..., web-2],",
             "    done at about 230 ms",
             "  orders after",
             "    [33, 70, 100, 142, 184, 227] ms"]},
         "beats": [
             B("`concat` is good when the second source costs something. Sandy does not call the tea farm before the honey is in.",
               mark=["tea"], n=3, hi=["m0", "m1", "m2"]),
             B("In the code, `Flux.concat(a, b)` subscribes to `b` only after `a` completes. An example is a slow search that must not start early.",
               mark=["tea"], line=[1, 2], notes=[["left", "concat: b after a", "plain"]], n=4, hi=["m2", "m3"]),
             B("The demo prints the time of each subscription. The website got its subscriber after one hundred milliseconds, when the last counter order came.",
               mark=["tea"], line=[2], n=4, hi=["m3"]),
             B("Its clock of forty milliseconds started then. So its orders came after one hundred forty-two, one hundred eighty-four and two hundred twenty-seven milliseconds.",
               mark=["tea"], line=[5, 6], move=[["ts", "req", 0], ["ts", "req", 700], ["ts", "req", 1400]], n=5, hi=["m4"]),
             B("With `merge`, the two sources got their subscribers after two milliseconds, and the run was done at about one hundred thirty.",
               mark=["sandy"], move=[["hs", "req", 0], ["ts", "req", 0]], notes=[["right", "merge: done at 130 ms", "mint"]], n=5),
         ]},
        {"part": 1, "title": "The honey never ends, and the tea never comes",
         "chips": ["`concat` behind a live source", "No `onComplete`, no second source", "A source that waits for ever"],
         "show": TWO,
         "code": {"title": "Measured on the test Mac", "lines": [
             "one second, a live counter first:",
             "  concat: 33 counter, 0 web",
             "  merge:  all 3 web orders too",
             "",
             "mergeSequential:",
             "  orders after",
             "    [40, 65, 100, 100, 100, 129] ms"]},
         "beats": [
             B("For Roger, Sandy selects `concat`: first the honey, then the tea. It looks tidy.",
               mark=["honey"], set={"sandy": {"honey": True}}, move=[["hs", "req", 0]]),
             B("But the bees work all day, and new jars come and come. She never gets to the tea, and the ferry blows its horn.",
               mark=["ferry"], move=[["hs", "req", 0], ["hs", "req", 600], ["hs", "req", 1200], ["hs", "req", 1800]],
               notes=[["left", "33 from the first, 0 from the second", "danger"]]),
             B("In the code, a live stream of orders never sends `onComplete`. So `concat` never subscribes to the second source.",
               mark=["tea"], line=[0, 1]),
             B("In one second, `concat` passed thirty-three counter orders and no web order. `merge` passed all three web orders in the same second.",
               mark=["sandy"], line=[1, 2], set={"sandy": {"honey": True, "tea": True}}, move=[["ts", "req", 0]],
               notes=[["right", "merge: the tea comes too", "mint"]]),
             B("`mergeSequential` is between the two. It subscribes to all sources at once, and it sends the items source by source.",
               mark=["sandy"], line=[4, 5, 6]),
             B("Its cost: early web orders waited in a buffer, and they came out when the counter completed.",
               mark=["tea"], line=[6]),
             B("So use `merge` for sources with no end, and `concat` only when the first source ends. But Roger needs one thing from each shelf.",
               mark=["roger"]),
         ]},
        # ---- part 2: Mono.zip fan-out
        {"part": 2, "title": "Three calls, one after the other, are slow",
         "chips": ["Three lookups in a row", "Each call waits for the one before", "The times add up"],
         "show": THREE,
         "code": {"title": "Output of FanOutDemo", "lines": [
             "one after the other:",
             "  [  1 ms] price lookup starts",
             "  [113 ms] delivery fee lookup starts",
             "  [429 ms] tax rate lookup starts",
             "  quote [24.00, 3.50, 0.08]",
             "    after 634 ms"]},
         "beats": [
             B("Roger wants honey, tea and a card. The card shelf is empty, so Sandy calls three stores in the town.",
               mark=["cards"], set={"cards": {"items": 0}}),
             B("She calls one store after the other, and Roger looks at the clock.",
               mark=["roger"], move=[["hs", "ping", 0, "back"], ["ts", "ping", 1500, "back"], ["cs", "ping", 3000, "back"]]),
             B("The real case is a quote for a cake. It needs three lookups: the price, the delivery fee and the tax rate.",
               mark=["sandy"], line=[1, 2, 3]),
             B("The lookups take one hundred, three hundred and two hundred milliseconds. Each call waits for the call before it.",
               mark=["sandy"], line=[1, 2, 3]),
             B("The times add up, and the quote came after six hundred thirty-four milliseconds.",
               mark=["roger"], line=[4, 5], notes=[["left", "one after the other: 634 ms", "danger"]]),
         ]},
        {"part": 2, "title": "Mono.zip starts all the calls at once",
         "flat": {"svg": FANOUT},
         "chips": ["`Mono.zip(price, fee, tax)`", "All calls at once, one tuple", "`Flux.zip` stops at the short side"],
         "show": THREE,
         "code": {"title": "FanOutDemo with Mono.zip", "lines": [
             "Mono.zip(prices.forCake(cake),",
             "         delivery.feeTo(address),",
             "         tax.rateFor(address))",
             "  .map(t -> new Quote(t.getT1(),",
             "         t.getT2(), t.getT3()));",
             "",
             "all 3 start at 0 ms",
             "quote [24.00, 3.50, 0.08] after 303 ms"]},
         "beats": [
             B("So Sandy calls the three stores at the same time. The basket is ready with the slowest store.",
               mark=["honey", "tea", "cards"], set={"sandy": {"honey": True, "tea": True, "card": True}, "cards": {"items": 2}},
               move=[["hs", "req", 0], ["ts", "req", 0], ["cs", "req", 0]], notes=[["right", "Mono.zip: 303 ms", "mint"]], n=3, hi=["m0", "m1", "m2"]),
             B("In the code, this is `Mono.zip`, a fan-out. It subscribes to all its sources at once.",
               mark=["sandy"], line=[0, 1, 2, 6], n=3, hi=["m0", "m1", "m2"]),
             B("It sends one tuple when each source has a value. A tuple is a small object with one value for each source.",
               mark=["sandy"], line=[3, 4], n=7, hi=["m6"]),
             B("You read the values with `getT1()`, get T two and get T three.", mark=["sandy"], line=[3, 4], n=7, hi=["m6"]),
             B("The quote came after three hundred three milliseconds: the time of the slowest lookup, not the sum.",
               mark=["roger"], line=[7], n=7, hi=["m5", "m6"]),
             B("`Flux.zip` does the same for streams, item by item. It completes when one source completes.",
               mark=["sandy"], notes=[["left", "Flux.zip: [[1,a], [2,b]]", "plain"]], n=7),
             B("Roger smiles. Then one store says: we have no cards.", mark=["cards"], set={"cards": {"items": 0}}, n=7),
         ]},
        # ---- part 3: an empty source
        {"part": 3, "title": "One store has no cards, and the basket is gone",
         "flat": {"svg": EMPTY},
         "chips": ["`Mono.zip` with an empty source", "The zip completes empty", "No data, no error, no log"],
         "show": THREE, "set": {"cards": {"items": 0}, "sandy": {"honey": True, "tea": True}},
         "code": {"title": "Output of ZipDemo", "lines": [
             "Mono.zip(price, fee, discount)",
             "  // no discount: an empty Mono",
             "",
             "  price lookup cancelled",
             "Mono.zip result: null"]},
         "beats": [
             B("That is no failure, only an empty answer. And the full basket is gone, with no word.",
               mark=["sandy"], set={"sandy": {"empty": True}}, move=[["cs", "kill", 0]], n=0),
             B("Roger stands in front of an empty table. He asks what went wrong, and nobody can tell him.",
               mark=["roger"], set={"roger": {"sad": True}}, notes=[["left", "an empty result, no error", "danger"]], n=0),
             B("In the code, one empty source makes the zip complete with no value and no error. It also cancels the other sources.",
               mark=["cards"], line=[0, 1, 3], move=[["hs", "kill", 0], ["ts", "kill", 0]], n=6, hi=["m3", "m4", "m5"]),
             B("The demo zips a price, a delivery fee and a discount. This customer has no discount, so the discount `Mono` is empty.",
               mark=["cards"], line=[0, 1], n=6, hi=["p:discount", "m3"]),
             B("The zip cancelled the price lookup and returned null. The empty result came after one to eight milliseconds.",
               mark=["sandy"], line=[3, 4], n=6, hi=["m4", "m5"]),
             B("A web page then shows an empty answer, `block()` returns null, and the log has no line.",
               mark=["roger"], line=[4], n=6, hi=["m5"]),
         ]},
        {"part": 3, "title": "Decide what empty means before you zip",
         "chips": ["`defaultIfEmpty`, `switchIfEmpty`", "Empty is a value, or an error", "`Mono<Void>` is always empty"],
         "show": THREE, "set": {"cards": {"items": 0}, "sandy": {"honey": True, "tea": True}},
         "code": {"title": "ZipDemo, the fix", "lines": [
             "discount.defaultIfEmpty(\"0.00\")",
             "price.switchIfEmpty(Mono.error(",
             "  () -> new IllegalStateException(",
             "        \"missing price\")))",
             "",
             "with defaultIfEmpty: [24.00,3.50,0.00]",
             "with switchIfEmpty: missing discount"]},
         "beats": [
             B("So decide what empty means for each source. No card can be a plain white card, or it can be an error with a name.",
               mark=["cards"]),
             B("In the code, `defaultIfEmpty` gives a value for empty. With a discount of zero, the quote came.",
               mark=["sandy"], line=[0, 5], set={"sandy": {"empty": False, "card": True}, "roger": {"sad": False}},
               notes=[["right", "defaultIfEmpty: a value", "mint"]]),
             B("`switchIfEmpty` with `Mono.error` makes empty an error, and the error has a name: missing discount.",
               mark=["cards"], line=[1, 2, 3, 6], notes=[["left", "switchIfEmpty: an error", "mint"]]),
             B("A `Mono<Void>` is always empty, so it cannot be a source of `Mono.zip`. A save returns `Mono<Void>`.",
               mark=["cards"]),
             B("A zip of a save and a price lookup completed empty after twenty-two to twenty-nine milliseconds, and it cancelled the price lookup.",
               mark=["sandy"]),
             B("To wait for many such jobs, use `Mono.when(a, b)`. With the white card, the basket is back.",
               mark=["sandy"]),
         ]},
        # ---- part 4: combineLatest
        {"part": 4, "title": "The price board must follow each change",
         "chips": ["`zip` for a price board", "Pairs by position", "An old number on the board"],
         "show": BOARD, "set": {"sandy": {"honey": True, "tea": True, "card": True}, "price": {"value": "30"}},
         "code": {"title": "Output of CombineLatestDemo", "lines": [
             "weight: 1.5 kg, then 2.0 kg at 300 ms",
             "price:  20.00 at 100 ms, 22.00 at 200,",
             "        21.00 at 400 ms",
             "",
             "zip: [30.000, 44.000]",
             "  after [107, 305] ms"]},
         "beats": [
             B("A board shows the price of the basket: the weight times the price for one kilogram.",
               mark=["price"], move=[["sp", "req", 0]]),
             B("Roger takes more honey, and you change the price of the day. The board must follow each change.",
               mark=["roger"], move=[["hs", "req", 0]]),
             B("In the demo, the weight is one and a half kilograms, and later two. The price is twenty, then twenty-two, then twenty-one.",
               mark=["price"], line=[0, 1, 2]),
             B("With `zip`, the board waits for a pair: the second weight with the second price.",
               mark=["price"], line=[4, 5]),
             B("So it never showed thirty-three, and it never used the price of twenty-one. Roger reads an old number.",
               mark=["price"], line=[4], set={"price": {"value": "30", "bad": True}}, notes=[["left", "zip: never 33", "danger"]]),
         ]},
        {"part": 4, "title": "combineLatest shows each state of the inputs",
         "chips": ["`Flux.combineLatest(weights, prices, ...)`", "A new value after each change", "Nothing before the first pair"],
         "show": BOARD, "set": {"sandy": {"honey": True, "tea": True, "card": True}, "price": {"value": "30"}},
         "code": {"title": "Output of CombineLatestDemo", "lines": [
             "combineLatest:",
             "  [30.000, 33.000, 44.000, 42.000]",
             "  after [108, 217, 311, 427] ms",
             "",
             "price with no item: []",
             "startWith(19.00): [28.500, 38.000]",
             "withLatestFrom: [44.000]"]},
         "beats": [
             B("With `combineLatest`, each new value goes out with the newest value of the other side.",
               mark=["price"], set={"price": {"value": "33"}}, move=[["sp", "req", 0]], notes=[["right", "combineLatest: each change", "mint"]]),
             B("The board showed thirty, thirty-three, forty-four and forty-two. That is each state of the weight and the price.",
               mark=["price"], line=[0, 1, 2]),
             B("It has two limits. First, it sends nothing until each source has one item.",
               mark=["price"], line=[4]),
             B("A price source with no item gave an empty list. With `startWith` of nineteen, the board showed twenty-eight and a half, then thirty-eight.",
               mark=["price"], line=[5]),
             B("Second, a new item from each source starts an output. When only one source must do that, use `withLatestFrom`.",
               mark=["honey"], line=[6]),
             B("With `withLatestFrom`, the first weight came before a price, so it was dropped. Then a jar falls.",
               mark=["honey"], line=[6], set={"honey": {"broken": True}}),
         ]},
        # ---- part 5: the first error
        {"part": 5, "title": "A jar breaks, and the first error ends the basket",
         "flat": {"svg": FIRSTERR},
         "chips": ["`Mono.zip(price, deliveryFee)`", "The first error cancels the rest", "Good results are lost"],
         "show": TWO, "set": {"honey": {"broken": True}, "sandy": {"tea": True, "card": True}},
         "code": {"title": "Measured on the test Mac", "lines": [
             "price fails at 50 ms, fee takes 300 ms",
             "",
             "  fee lookup cancelled at 59",
             "  Mono.zip failed:",
             "    price service down at 60",
             "  fee lookup done at 311",
             "  Mono.zipDelayError failed:",
             "    price service down at 312"]},
         "beats": [
             B("Honey runs over the floor. Sandy stops the basket, and she sends the tea back.",
               mark=["honey"], move=[["hs", "kill", 0], ["ts", "kill", 1200]], n=0),
             B("In the code, the first error of a source ends the combined stream. The operator cancels the other sources, and it sends the error down.",
               mark=["honey"], notes=[["left", "the first error ends it", "plain"]], n=0, hi=["p:Mono.zip"]),
             B("A test run zipped a price lookup that fails after fifty milliseconds, with a fee lookup of three hundred.",
               mark=["sandy"], line=[0], n=2, hi=["m0", "m1"]),
             B("`Mono.zip` gave the error after sixty milliseconds, and it cancelled the fee lookup.",
               mark=["tea"], line=[2, 3, 4], n=5, hi=["m2", "m3", "m4"]),
             B("For one gift, that is correct: a basket with no honey is no basket.", mark=["sandy"], n=5),
         ]},
        {"part": 5, "title": "Keep the good results with a DelayError form",
         "chips": ["`Mono.zipDelayError`, `Flux.mergeDelayError`", "The others complete, then the error", "No new try"],
         "show": TWO, "set": {"honey": {"broken": True}, "sandy": {"tea": True, "card": True}},
         "code": {"title": "Measured on the test Mac", "lines": [
             "  fee lookup done at 311",
             "  Mono.zipDelayError failed:",
             "    price service down at 312",
             "",
             "merge: 1 item, the error at 37 to 43 ms",
             "mergeDelayError: all 3 web orders,",
             "  then the error"]},
         "beats": [
             B("But a hotel orders many baskets, and the good ones still have a use. For that, use a form with delay error.",
               mark=["tea"], notes=[["right", "DelayError: the others complete", "mint"]]),
             B("`Mono.zipDelayError` let the fee lookup complete. It gave the same error after three hundred twelve milliseconds.",
               mark=["tea"], line=[0, 1, 2], move=[["ts", "req", 0], ["hs", "kill", 1500]]),
             B("`merge` follows the same rule. When the counter failed, `Flux.merge` ended with one item, and `Flux.mergeDelayError` passed all three web orders.",
               mark=["sandy"], line=[4, 5, 6]),
             B("So ask one question: do the other results have a use after a failure? For a night job that must process each file, the answer is yes.",
               mark=["sandy"]),
             B("For a quote with no price, the answer is no. And neither form tries the failed source again.",
               mark=["honey"], notes=[["left", "no new try", "plain"]]),
         ]},
        {"part": 5, "title": "Roger is on the ferry with a full basket",
         "chips": ["merge, concat, zip, combineLatest", "Two questions for each", "Empty sources, endless sources"],
         "show": TWO, "set": {"sandy": {"tea": True, "card": True}},
         "beats": [
             B("Sandy takes a new jar, and she ties a ribbon. Roger runs, and he is on the ferry with his basket.",
               mark=["ferry"], set={"sandy": {"honey": True, "ribbon": True}}, move=[["hs", "req", 0], ["sr", "req", 1300]]),
             B("For each operator, ask two questions: when does it subscribe, and when does it send?",
               mark=["sandy"], notes=[["low", "subscribe when? send when?", "mint"]]),
             B("In your code, look for each source of a zip that can be empty.",
               mark=["sandy"], notes=[["left", "an empty source?", "sand"]]),
             B("And look for each `concat` behind a source with no end.",
               mark=["honey"], notes=[["right", "concat with no end?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/rx-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
