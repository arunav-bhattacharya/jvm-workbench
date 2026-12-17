#!/usr/bin/env python3
"""The story video of rx-02, "Mono and Flux: nothing happens until you subscribe": writes content/story/rx-02.json
(rules: brief/STORY.md).

The plan:
- The place: your tailor's shop. Howard plays the violin, and his first concert comes soon.
- The people: Greta (the tailor, the source of the chain) and Howard (the customer, the subscriber).
- The stake: one black suit with gold buttons, correct and in time for the concert. Wrong buttons, two suits for one
  body, an old price, or a failure that nobody tells Howard.
- The steps of the idea: Flux and Mono and their signals; assembly builds a plan and subscribe starts it (three
  passes); an operator returns a new Flux; a cold publisher works again for each subscriber; Mono.just takes a value
  and fromCallable or defer takes a job; a subscribe with no error lambda only writes a log line (the six parts of
  the lesson, in order).
- The first fix that fails: Howard signs the old form (the filter on a line by itself); he signs two times (two
  subscriptions); the cloth is bought before he signs (Mono.just around a call).
- The turn: one chain from the source to subscribe; doOnNext in the one chain; fromCallable or defer; an error
  lambda (a telephone number on the form).
- Sequence diagrams: the signals of FirstFluxDemo, and the three passes of ThreePassesDemo (up, then down).
- The real thing: FirstFluxDemo, AssemblyDemo, ThreePassesDemo, ColdDemo and LazyDemo in code panels, with the
  output of the test Mac.
- The cost or the limit: a second run is correct only for retry; block() belongs at the edges; the error lambda is
  the last stop, it cannot replace the value or try again.
- The return: the concert, a black suit with gold buttons. In your code, look for Mono.just around a call, an
  operator whose result nobody keeps, and a subscribe with no error lambda.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

# the signals that log() printed in FirstFluxDemo, in their fixed order
SIGNALS = seq(["Subscriber", "Flux"], [
    {"from": "Subscriber", "to": "Flux", "label": "subscribe(...)"},
    {"from": "Flux", "to": "Subscriber", "label": "onSubscribe(...)", "kind": "async"},
    {"from": "Subscriber", "to": "Flux", "label": "request(unbounded)"},
    {"from": "Flux", "to": "Subscriber", "label": "onNext(rye-1)", "kind": "async"},
    {"from": "Flux", "to": "Subscriber", "label": "onNext × 2 more", "kind": "async"},
    {"from": "Flux", "to": "Subscriber", "label": "onComplete()", "kind": "async"},
], label="A sequence diagram of FirstFluxDemo: onSubscribe, request(unbounded), three onNext and onComplete")

# ThreePassesDemo: the subscription and the request go up, map first; the item comes down
PASSES = seq(["Subscriber", "map", "range"], [
    {"from": "Subscriber", "to": "map", "label": "subscribe"},
    {"from": "map", "to": "range", "label": "subscribe"},
    {"from": "Subscriber", "to": "map", "label": "request"},
    {"from": "map", "to": "range", "label": "request"},
    {"from": "range", "to": "map", "label": "item 1", "kind": "async"},
    {"from": "map", "to": "Subscriber", "label": "item 100", "kind": "async"},
], label="A sequence diagram of ThreePassesDemo: subscribe and request go up, map first and range second; the item comes down")
ST = json.loads((ROOT / "content/lessons/rx-02.json").read_text())["stage"]

# how the voice says a piece of code; other code is said from its name (camel case split, points as spaces)
SAY = {
    "Mono.just(null)": "mono just of null", "request(unbounded)": "request unbounded", "retry(3)": "retry of three",
    "range == range.map(...)": "range equals range dot map", "block()": "block", "log()": "log", "cache()": "cache",
    "Flux.interval": "flux interval", "Mono.empty()": "mono empty",
}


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
THINGS.update({
    "market": {"kind": "Stall", "at": [0, -13], "name": "Market"},
    "phone": {"kind": "Telephone", "at": [0, -13], "name": "Telephone"},
})
LINKS = dict(ST["links"])
LINKS.update({"mg": ["market", "greta"], "gp": ["greta", "phone"]})
SLOTS = dict(ST["slots"])

BASE = ["cloth", "greta", "howard", "form", "suit"]

STORY = {
    "slug": "rx-02", "lesson": "rx-02", "section": 0,
    "title": "One order form, one signature: nothing happens until you subscribe",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: Flux and Mono
        {"part": 0, "title": "Howard needs one black suit for his concert",
         "chips": ["An order at a tailor's shop", "Nothing yet", "A wrong suit, or no suit"],
         "show": ["cloth", "greta", "howard", "suit"],
         "set": {"suit": {"suits": 0}},
         "beats": [
             B("Howard plays the violin, and his first concert comes soon. He comes to your tailor's shop for a black suit.",
               mark=["howard"]),
             B("Greta is the tailor. She has cloth on the shelf, a sewing machine, and a stand for the finished suit.",
               mark=["greta"], notes=[["left", "cloth, machine, stand", "plain"]]),
             B("Greta works only from an order form. No cloth goes on the machine without a form.",
               add=["form"], mark=["form"]),
             B("Howard needs one suit, correct, before the concert. What can go wrong with a simple form?",
               mark=["howard"], notes=[["right", "one suit, in time", "sand"]]),
         ]},
        {"part": 0, "title": "A short form for one suit, a long form for many",
         "chips": ["`Flux` and `Mono`", "Two publisher types", "The type says how many items"],
         "show": BASE, "set": {"suit": {"suits": 0}},
         "code": {"title": "Flux and Mono", "lines": [
             "Flux.just(\"rye-1\", \"rye-2\", \"rye-3\")",
             "Flux.range(1, 3)",
             "Mono.just(\"chocolate cake\")",
             "Mono.empty()",
             "Mono.error(new IllegalStateException(",
             "    \"out of flour\"))"]},
         "beats": [
             B("Greta has two kinds of forms. The short form is for one suit or none, and the long form is for many shirts.",
               mark=["form"]),
             B("In the code, a form is a publisher: an object that sends items to a subscriber.",
               mark=["form"], notes=[["low", "the form is a publisher", "sand"]]),
             B("The long form is a `Flux`. It sends zero to many items.",
               mark=["form"], line=[0, 1], notes=[["left", "Flux: zero to many items", "plain"]]),
             B("The short form is a `Mono`. It sends one item at most, or no item, or only an error.",
               mark=["form"], line=[2, 3, 4, 5], notes=[["right", "Mono: one item at most", "plain"]]),
             B("Reactor is the library that gives these two types. It implements the Reactive Streams rules.",
               mark=["greta"]),
             B("The type tells the reader how many items to expect. Howard takes the short form, for one suit.",
               mark=["howard", "form"], set={"form": {"lines": 1}}),
         ]},
        {"part": 0, "title": "Each form ends with complete or with an error",
         "flat": {"svg": SIGNALS},
         "chips": ["`log()` on a `Flux`", "Signals in a fixed order", "`null` is not an item"],
         "show": BASE, "set": {"suit": {"suits": 0}, "form": {"lines": 1}},
         "code": {"title": "Output of FirstFluxDemo", "lines": [
             "(main) | onSubscribe(...)",
             "(main) | request(unbounded)",
             "(main) | onNext(rye-1)",
             "got rye-1",
             "...",
             "(main) | onComplete()",
             "done"]},
         "beats": [
             B("A form sends signals. Each item comes as `onNext`, and the end comes as `onComplete` or as `onError`.",
               mark=["greta"], notes=[["low", "onNext, then onComplete or onError", "plain"]], n=0),
             B("After `onComplete` or `onError`, no more signals come.", mark=["suit"], n=0),
             B("The operator `log()` prints each signal. On the test Mac, the demo printed `onSubscribe` first, and then `request(unbounded)`.",
               mark=["greta"], line=[0, 1], n=3, hi=["m1", "m2"]),
             B("`request(unbounded)` is a demand for all items. A subscriber that you make from lambdas asks for all items in one request.",
               mark=["howard"], line=[1], notes=[["right", "unbounded: Long.MAX_VALUE", "plain"]], n=3, hi=["m2"]),
             B("Then the three items came, and at the end, `onComplete`.", mark=["suit"], line=[2, 3, 5, 6], n=6, hi=["m3", "m4", "m5"]),
             B("A form has no line for nothing. On the test Mac, `Mono.just(null)` threw a null pointer exception.",
               mark=["form"], notes=[["left", "Mono.just(null): an exception", "danger"]], n=6),
             B("For no value, use `Mono.empty()`. Now Howard writes his wishes on the short form.",
               mark=["form"], set={"form": {"lines": 2}}, notes=[["left", "no value: Mono.empty()", "mint"]], n=6),
         ]},
        # ---- part 1: assembly and subscribe
        {"part": 1, "title": "The form is full, and Greta does nothing",
         "chips": ["`Flux.range(1, 3).map(...)`", "Assembly runs no lambda", "Work that never starts"],
         "show": BASE, "set": {"suit": {"suits": 0}, "form": {"lines": 3}},
         "code": {"title": "Output of AssemblyDemo", "lines": [
             "after assembly: map ran 0 times",
             "price 100 cents",
             "price 200 cents",
             "price 300 cents",
             "after subscribe: map ran 3 times"]},
         "beats": [
             B("Howard writes: black cloth, long sleeves, a white lining. Then he goes home.", mark=["form"]),
             B("For days, nothing occurs. Greta does not cut the cloth.", mark=["greta"],
               notes=[["left", "a full form, no work", "danger"]]),
             B("Greta is not lazy. The form has no signature, so for her it is only a plan.", mark=["form"]),
             B("Howard comes back, and he signs. Now the cloth goes through the machine, and the suit is there.",
               mark=["howard", "suit"], set={"form": {"signed": True}, "greta": {"work": True}, "suit": {"suits": 1}},
               move=[["fg", "msg", 0], ["cg", "req", 1300], ["gs", "req", 2600]]),
             B("In the code, the signature is `subscribe`. You build a chain, and none of your code runs until somebody subscribes.",
               mark=["howard"], notes=[["right", "the signature is subscribe", "sand"]]),
             B("The demo counts the runs of a `map` lambda. After the build, the lambda ran zero times.",
               mark=["form"], line=[0]),
             B("After `subscribe`, it ran three times: one time for each item.", mark=["suit"], line=[1, 2, 3, 4]),
         ]},
        {"part": 1, "title": "Build down, subscribe up, items down",
         "flat": {"svg": PASSES},
         "chips": ["`ThreePassesDemo`", "Three passes over the chain", "Each subscription runs all again"],
         "show": BASE, "set": {"suit": {"suits": 0}, "form": {"lines": 3}},
         "code": {"title": "Output of ThreePassesDemo", "lines": [
             "assembly is done",
             "subscribe reaches map",
             "subscribe reaches range",
             "request reaches map",
             "request reaches range",
             "item 1 leaves range",
             "item 100 leaves map",
             "subscriber got 100"]},
         "beats": [
             B("A chain has three passes. The first pass is assembly: you call the operators, and each call wraps the object before it.",
               mark=["form"], line=[0], notes=[["low", "1. assembly: no lambda runs", "plain"]], n=0, hi=["p:map", "p:range"]),
             B("Reactor keeps your lambda, and it does not call it. On the test Mac, the chain was a map object that holds a range object.",
               mark=["form"], line=[0], n=0, hi=["p:map"]),
             B("The second pass is the subscription. Greta reads the form from the last line up to the first line.",
               mark=["greta", "form"], set={"form": {"signed": True}}, move=[["fg", "msg", 0]],
               notes=[["low", "2. subscribe, then request: up", "plain"]], n=2, hi=["m0", "m1"]),
             B("In the code, the subscription and then the request go up: they reach `map` first, and `range` second.",
               mark=["greta"], line=[1, 2, 3, 4], n=4, hi=["m0", "m1", "m2", "m3"]),
             B("The third pass is the data. The cloth comes down through each step, and the suit is there.",
               mark=["suit"], line=[5, 6, 7], set={"greta": {"work": True}, "suit": {"suits": 1}},
               move=[["cg", "req", 0], ["gs", "req", 1300]], notes=[["low", "3. data: down", "plain"]], n=6, hi=["m4", "m5"]),
             B("The code in an operator runs for each subscription. With three subscriptions to three items, the `map` lambda ran nine times.",
               mark=["greta"], notes=[["right", "3 subscriptions: map ran 9 times", "plain"]], n=6),
         ]},
        # ---- part 2: an operator returns a new Flux
        {"part": 2, "title": "Howard signs the old form, and the buttons are plain",
         "chips": ["`filter` on a line by itself", "A new `Flux` with no subscriber", "No error, no warning"],
         "show": BASE, "set": {"suit": {"suits": 0}, "form": {"lines": 3}},
         "code": {"title": "AssemblyDemo, the wrong half", "lines": [
             "Flux<Integer> orderSizes =",
             "        Flux.just(5, 50, 500);",
             "orderSizes.filter(l -> l > 10); // lost",
             "orderSizes.subscribe(l -> print(l));",
             "",
             "big order: 5 loaves",
             "big order: 50 loaves",
             "big order: 500 loaves"]},
         "beats": [
             B("Now Howard wants gold buttons too. Greta never changes a form, so she copies it and adds the gold buttons.",
               mark=["greta"], set={"form": {"copy": True}}, move=[["fg", "msg", 0, "back"]]),
             B("The new form stands behind the old one. Howard is in a hurry, and he signs the old form in front of him.",
               mark=["howard", "form"], set={"form": {"signed": True}}, move=[["fg", "msg", 1200]]),
             B("The suit comes with plain buttons, and nobody gave a warning.",
               mark=["suit"], set={"suit": {"suits": 1}, "howard": {"sad": True}}, move=[["gs", "req", 0]],
               notes=[["left", "plain buttons, no warning", "danger"]]),
             B("In the code, each operator returns a new object. The `Flux` that you call it on does not change.",
               mark=["form"], notes=[["right", "an operator: a new Flux", "sand"]]),
             B("A bakery wants only the orders of more than ten loaves. The code calls `filter`, and then it subscribes to the old `Flux`.",
               mark=["form"], line=[2, 3]),
             B("On the test Mac, all three orders came, also the order of five loaves. The compiler gave no error.",
               mark=["suit"], line=[5, 6, 7], notes=[["left", "5, 50 and 500: the filter is lost", "danger"]]),
         ]},
        {"part": 2, "title": "One chain, and Howard signs the last form",
         "chips": ["`filter(...).subscribe(...)`", "One chain, one subscription", "A lone `retry` protects nothing"],
         "show": BASE, "set": {"suit": {"suits": 0}, "form": {"lines": 4, "gold": True}},
         "code": {"title": "AssemblyDemo, the fix", "lines": [
             "orderSizes",
             "    .filter(l -> l > 10)",
             "    .subscribe(l -> print(l));",
             "",
             "big order: 50 loaves",
             "big order: 500 loaves",
             "",
             "range == range.map(...)   // false"]},
         "beats": [
             B("So Greta writes one form, from the cloth to the gold buttons. Howard signs the last form, and the buttons are gold.",
               mark=["howard", "suit"], set={"form": {"signed": True}, "suit": {"suits": 1, "gold": True}},
               move=[["fg", "msg", 0], ["gs", "req", 1400]], notes=[["right", "one chain: source to subscribe", "mint"]]),
             B("In the code, subscribe to the result of `filter`. Then the test Mac printed only the orders of fifty and five hundred loaves.",
               mark=["suit"], line=[0, 1, 2, 4, 5]),
             B("On the test Mac, `range == range.map(...)` was false. The operator returned a second object.",
               mark=["form"], line=[7]),
             B("A `timeout` or a `retry` on a line by itself protects nothing, for the same reason.",
               mark=["form"], notes=[["left", "a lone retry: no effect", "danger"]]),
             B("In a review, read each chain as one expression, from the source to `subscribe` or to `return`.",
               mark=["greta"]),
         ]},
        # ---- part 3: a cold publisher
        {"part": 3, "title": "Two signatures on one form give two suits",
         "chips": ["`subscribe`, then `block()`", "A cold source works again", "Two results for one order"],
         "show": BASE, "set": {"form": {"lines": 4, "gold": True}, "suit": {"suits": 0, "gold": True}},
         "code": {"title": "ColdDemo", "lines": [
             "cake.subscribe(c -> log(c));  // 1",
             "String handedOver = cake.block(); // 2",
             "",
             "oven: baking ... (cake #1)",
             "shop log: cake-1",
             "oven: baking ... (cake #2)",
             "handed to the customer: cake-2",
             "cakes baked: 2"]},
         "beats": [
             B("Howard signs the form one time for the book of the shop, and one time for himself. It is the same form.",
               mark=["howard"], set={"form": {"signed": True}}, move=[["fg", "msg", 0], ["fg", "msg", 1600]]),
             B("Greta makes two suits. Howard must pay for two, and he has one body.",
               mark=["suit"], set={"suit": {"suits": 2, "gold": True}, "greta": {"work": True}},
               move=[["gs", "req", 0], ["gs", "req", 900]], notes=[["left", "2 signatures: 2 suits", "danger"]]),
             B("In the code, this is a cold publisher. A cold publisher does its work again for each subscriber, and most Reactor sources are cold.",
               mark=["greta"], notes=[["right", "cold: work for each subscriber", "sand"]]),
             B("`block()` is a subscription too. It subscribes, makes the thread of the caller wait, and returns the value.",
               mark=["howard"], line=[0, 1]),
             B("In the demo, one order gave two cakes. The shop log got cake one, and the customer got cake two.",
               mark=["suit"], line=[3, 4, 5, 6, 7]),
         ]},
        {"part": 3, "title": "A second run is good only for a retry",
         "chips": ["`doOnNext` in the one chain", "One subscription, one result", "`block()` only at the edges"],
         "show": BASE, "set": {"form": {"lines": 4, "gold": True}, "suit": {"suits": 0, "gold": True}},
         "code": {"title": "ColdDemo, the fix", "lines": [
             "String handedOver = bake(\"order-42\")",
             "    .doOnNext(c -> log(c))",
             "    .block();   // one cake",
             "",
             "// retry(3) on a fromCallable that",
             "// fails each time: 4 runs"]},
         "beats": [
             B("A second run is not always a bug. A `retry` subscribes again, and a cold source then makes a new try.",
               mark=["greta"], line=[4]),
             B("On the test Mac, a `fromCallable` that failed each time ran four times with `retry(3)`.",
               mark=["greta"], line=[4, 5], notes=[["left", "retry(3): 4 runs", "plain"]]),
             B("For the book of the shop, Greta writes a note in the one form. `doOnNext` runs a side effect for each item, and it passes the item on.",
               mark=["form"], line=[1], notes=[["right", "doOnNext: a note in the chain", "mint"]]),
             B("Now Howard signs one time. One subscription gives one suit, and the book and Howard see the same suit.",
               mark=["suit"], line=[2], set={"form": {"signed": True}, "suit": {"suits": 1, "gold": True}},
               move=[["fg", "msg", 0], ["gs", "req", 1300]], notes=[["right", "one subscription: one cake", "mint"]]),
             B("Use `block()` only at the edges of reactive code: in a `main` method, in a test, or in code that blocks.",
               mark=["howard"]),
             B("If some parts of a program need one shared result, use `cache()`.", mark=["suit"]),
         ]},
        # ---- part 4: Mono.just and fromCallable
        {"part": 4, "title": "The cloth is bought before Howard signs",
         "chips": ["`Mono.just(call())`", "The call runs at assembly", "An old value, one time"],
         "show": ["cloth", "greta", "howard", "form", "market"],
         "set": {"form": {"lines": 4, "gold": True}, "cloth": {"rolls": 2}},
         "code": {"title": "Output of LazyDemo", "lines": [
             "              at assembly  after 2",
             "just               1          1",
             "fromCallable       0          2",
             "defer              0          2"]},
         "beats": [
             B("While Howard writes, a helper of Greta runs to the market for the cloth. The form shows the price of today.",
               mark=["market"], set={"cloth": {"rolls": 5}}, move=[["mg", "req", 0], ["mg", "req", 700]]),
             B("Howard signs days later. The price is old, and if he never signs, the cloth lies in the shop for nothing.",
               mark=["cloth"], notes=[["left", "bought before the signature", "danger"]]),
             B("In the code, this is `Mono.just` around a call. Java calculates an argument before it calls the method.",
               mark=["form"]),
             B("So the call runs one time, when the code builds the `Mono`, on the thread of the caller.",
               mark=["form"], line=[1]),
             B("The demo builds the `Mono` in three ways, and it subscribes to each one two times. How many calls do you expect?",
               mark=["howard"]),
             B("`Mono.just` made one call at assembly, and no more.", mark=["market"], line=[1],
               notes=[["left", "just: 1 call, before a subscriber", "danger"]]),
             B("`fromCallable` and `defer` made no call at assembly, and one call for each subscription.",
               mark=["market"], line=[2, 3], notes=[["right", "fromCallable, defer: 0, then 2", "mint"]]),
         ]},
        {"part": 4, "title": "Give just a value, and give fromCallable a job",
         "chips": ["`just`, `fromCallable`, `defer`", "A job runs after the signature", "Two more eager factories"],
         "show": ["cloth", "greta", "howard", "form", "market"],
         "set": {"form": {"lines": 4, "gold": True}, "cloth": {"rolls": 2}},
         "code": {"title": "Which factory fits?", "lines": [
             "a value:   Mono.just(value)",
             "a call:    Mono.fromCallable(",
             "             () -> stock.countLoaves(kind))",
             "a Mono:    Mono.defer(",
             "             () -> kitchen.book(order))",
             "",
             "eager too: Mono.justOrEmpty(call())",
             "           Mono.fromFuture(future)"]},
         "beats": [
             B("`Mono.just` around a call has three costs. First, each subscriber gets the same old value.",
               mark=["cloth"], notes=[["left", "1. the same old value", "danger"]]),
             B("Second, if the call throws, the exception leaves the method that builds the `Mono`. It does not come as `onError`.",
               mark=["form"], notes=[["left", "2. no onError", "danger"]]),
             B("Third, a `retry` cannot call the supplier again.", mark=["greta"],
               notes=[["left", "3. no new try", "danger"]]),
             B("So Greta writes a job on the form, and not its result. Give a value to `Mono.just`.",
               mark=["form"], line=[0]),
             B("Give a call that returns a value to `Mono.fromCallable`. Give code that returns a `Mono` to `Mono.defer`.",
               mark=["form"], line=[1, 2, 3, 4]),
             B("Now the helper goes to the market after the signature, and the price is the price of that day.",
               mark=["market"], set={"form": {"signed": True}}, move=[["fg", "msg", 0], ["mg", "req", 1300]],
               notes=[["right", "the job runs on subscribe", "mint"]]),
             B("`fromCallable` also gives signals in two hard cases. A null result gave an empty `Mono`, and an exception gave `onError`.",
               mark=["greta"]),
             B("Two more factories are eager. `Mono.justOrEmpty` and `Mono.fromFuture` each made the call at assembly, one time.",
               mark=["form"], line=[6, 7]),
         ]},
        # ---- part 5: no error lambda
        {"part": 5, "title": "The market has no cloth, and only the book knows",
         "chips": ["`subscribe` with one lambda", "The error goes to the log", "`main` carries on"],
         "show": ["cloth", "greta", "howard", "form", "book"],
         "set": {"form": {"lines": 4, "gold": True, "signed": True}, "cloth": {"rolls": 0}},
         "code": {"title": "Output of FirstFluxDemo", "lines": [
             "cake.subscribe(c -> print(c)); // no",
             "                     // error lambda",
             "",
             "[ERROR] (main) Operator called default",
             "  onErrorDropped - ...",
             "  ErrorCallbackNotImplemented:",
             "  IllegalStateException: out of flour",
             "main carries on"]},
         "beats": [
             B("One morning, the market has no black cloth. Greta writes the failure in a book in the back room.",
               mark=["book"], move=[["cg", "kill", 0], ["gb", "kill", 1300]]),
             B("Howard hears nothing. He waits with his violin, and the concert comes closer.",
               mark=["howard"], set={"howard": {"sad": True}}),
             B("In the code, Howard gave `subscribe` no error lambda. The `Mono` failed with the message: out of flour.",
               mark=["howard"], line=[0, 1]),
             B("Reactor wrote an error line to the log. `subscribe` threw nothing, and `main` continued.",
               mark=["book"], line=[3, 4, 5, 6, 7], notes=[["left", "an ERROR line, no exception", "danger"]]),
             B("So a test that does not read the log passes.", mark=["book"]),
         ]},
        {"part": 5, "title": "A telephone number on the form brings the failure",
         "chips": ["`subscribe(next, error)`", "The failure reaches your code", "The last stop only"],
         "show": ["cloth", "greta", "howard", "form", "book"],
         "set": {"form": {"lines": 4, "gold": True, "signed": True}, "cloth": {"rolls": 0}, "howard": {"sad": True}},
         "code": {"title": "FirstFluxDemo, the fix", "lines": [
             "cake.subscribe(",
             "    c -> print(\"got \" + c),",
             "    e -> print(\"failed: \" + e));",
             "",
             "failed: java.lang.IllegalStateException:",
             "  out of flour",
             "",
             "cake.block();  // throws in main"]},
         "beats": [
             B("Why does Reactor not throw? A rule of Reactive Streams says that `onError` returns normally.",
               mark=["book"], notes=[["left", "rule 2.13: onError returns", "plain"]]),
             B("So Reactor gives the error to a hook: a method for an error with no handler. The default hook is `onErrorDropped`, and it writes the log.",
               mark=["book"]),
             B("So Howard writes his telephone number on the form: call me when it fails. In the code, that is the error lambda.",
               remove=["book"], add=["phone"], mark=["form"], line=[2], notes=[["right", "an error lambda: your code knows", "mint"]]),
             B("Now the failure reaches your code. The demo printed: failed, out of flour, and the error line in the log did not come.",
               mark=["phone"], set={"phone": {"state": "ring"}}, line=[4, 5], move=[["gp", "kill", 0], ["gh", "kill", 1000]]),
             B("`block()` is different, because it returns to your thread. On the same `Mono`, it threw the exception in `main`.",
               mark=["howard"], line=[7]),
             B("The error lambda is the last stop. It cannot replace the value, and it cannot start a new try.",
               mark=["phone"], notes=[["left", "the last stop: no new try", "plain"]]),
         ]},
        {"part": 5, "title": "One form, one signature, one suit",
         "chips": ["One chain, a lazy job, an error lambda", "One subscription, one result", "Each trap gives no error"],
         "show": BASE,
         "set": {"form": {"lines": 4, "gold": True, "signed": True}, "cloth": {"rolls": 1}, "suit": {"suits": 0, "gold": True}},
         "beats": [
             B("Greta calls, and Howard brings black cloth from his uncle.",
               mark=["howard"], move=[["gh", "msg", 0], ["cg", "req", 1300]]),
             B("At the concert, Howard stands in black, with gold buttons.",
               mark=["suit"], set={"suit": {"suits": 1, "gold": True}, "greta": {"work": True}}, move=[["gs", "req", 0]]),
             B("The form is a plan, and the signature starts the work. One chain, one signature, one result.",
               mark=["form"], notes=[["low", "nothing runs before subscribe", "mint"]]),
             B("In your code, look for `Mono.just` around a call, and for an operator whose result nobody keeps.",
               mark=["form"], notes=[["left", "Mono.just(call())?", "sand"], ["left", "a lost operator?", "sand"]]),
             B("Look also for each `subscribe` with no error lambda.", mark=["howard"],
               notes=[["right", "no error lambda?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/rx-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
