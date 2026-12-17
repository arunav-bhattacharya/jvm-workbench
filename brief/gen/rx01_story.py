#!/usr/bin/env python3
"""The story video of rx-01, "Why reactive: push, pull and backpressure": writes content/story/rx-01.json
(rules: brief/STORY.md).

The plan:
- The place: your apple orchard on the day of the market. A new machine picks apples, a woman packs them at a table,
  and a van waits for the boxes.
- The people: Wayne (he drives the picking machine) and Polly (she packs by hand).
- The stake: the heap between them grows, the lowest apples go brown, and the van leaves with too few good boxes.
- The steps of the idea: plain push fills the memory, and demand fixes it (part 1); the contract of four interfaces
  and request(n), with a sequence diagram of the signals of DemandDemo (part 2); a stream that stalls on request(0), with a sequence diagram of the two
  publishers, and four rules (part 3); submit waits and offer
  drops (part 4); non-blocking code holds many calls with few threads, and no call is faster (part 5).
- The first fix that fails: a bigger shed (a queue with no limit) only moves the failure to a later time; a card
  with no limit turns backpressure off.
- The turn: Polly writes a card with a number, and Wayne sends no more apples than the card says.
- The real thing: DrowningDemo (99,054 loaves wait, then 257 at most), DemandDemo, RequestZeroDemo,
  SaturationDemo (8 of 10 dropped), WaitingCallsDemo (656, 140 and 173 ms).
- The cost or the limit: with demand the producer works at the speed of the consumer; demand never times out;
  reactive code does not make one call faster.
- The return: the van leaves full, and no apple is brown. In your code, look for the queue that has no limit.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

# the protocol of DemandDemo, signal by signal: subscribe, onSubscribe, request(2), two items, request(2), one item, end
DEMAND = seq(["Subscriber (Polly)", "Publisher (Wayne)"], [
    {"from": "Subscriber (Polly)", "to": "Publisher (Wayne)", "label": "subscribe(s)"},
    {"from": "Publisher (Wayne)", "to": "Subscriber (Polly)", "label": "onSubscribe(sub)", "kind": "async"},
    {"from": "Subscriber (Polly)", "to": "Publisher (Wayne)", "label": "request(2)"},
    {"from": "Publisher (Wayne)", "to": "Subscriber (Polly)", "label": "onNext(loaf-1)", "kind": "async"},
    {"from": "Publisher (Wayne)", "to": "Subscriber (Polly)", "label": "onNext(loaf-2)", "kind": "async"},
    {"from": "Subscriber (Polly)", "to": "Publisher (Wayne)", "label": "request(2)"},
    {"from": "Publisher (Wayne)", "to": "Subscriber (Polly)", "label": "onNext(loaf-3)", "kind": "async"},
    {"from": "Publisher (Wayne)", "to": "Subscriber (Polly)", "label": "onComplete()", "kind": "async"},
], label="A sequence diagram of DemandDemo: request(2), two items, request(2), one item and onComplete")

# request(0) to two publishers: the JDK answers with onError, and Reactor sends no signal
ZERO = seq(["Subscriber", "Reactor Flux.range", "JDK publisher"], [
    {"from": "Subscriber", "to": "JDK publisher", "label": "request(0)"},
    {"from": "JDK publisher", "to": "Subscriber", "label": "onError(IllegalArgument)", "kind": "async"},
    {"from": "Subscriber", "to": "Reactor Flux.range", "label": "request(0)"},
    {"from": "Reactor Flux.range", "to": "Reactor Flux.range", "label": "a debug log line"},
], label="A sequence diagram: request(0) gives onError from the JDK publisher and no signal from Reactor")


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


STORY = {
    "slug": "rx-01", "lesson": "rx-01", "section": 0,
    "title": "A card with a number: push, pull and backpressure in an orchard",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in " ".join(__doc__.split("The plan:")[1].split("\n  ")).strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric apple orchard. A machine with a driver picks apples at the left, and a woman packs them at a "
           "table at the right. A heap of apples grows between them, and a van waits behind.",
    "legend": [["an apple", "req"], ["a card of Polly", "msg"], ["a lost apple", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "wayne": {"kind": "AppleMachine", "at": [-13, 0], "phone": [-8, 0], "name": "Wayne"},
        "heap": {"kind": "AppleHeap", "at": [0, 0], "phone": [0, 0], "name": "Heap", "opts": {"size": 1}},
        "phone": {"kind": "Telephone", "at": [0, 0], "phone": [0, 0], "name": "Telephone"},
        "polly": {"kind": "ApplePacker", "at": [13, 0], "phone": [8, 0], "name": "Polly",
                  "opts": {"skin": "light", "hair": "#c98b45", "bun": True, "shirt": "blue"}},
        "van": {"kind": "Van", "at": [0, 13], "phone": [-1, 8], "name": "To the market", "tag": "over"},
        "tree": {"kind": "AppleTree", "at": [0, -13], "phone": [0, -8], "name": "Your orchard"},
        "shops": {"kind": "Crowd", "at": [0, -13], "phone": [0, -9], "name": "Shops", "opts": {"people": 5, "face": "right"}},
    },
    "links": {
        "wh": ["wayne", "heap"], "hp": ["heap", "polly"], "wp": ["wayne", "polly"],
        "st": ["shops", "phone"], "pt": ["phone", "polly"],
    },
    "steps": [
        # ---- part 0: plain push fills the memory
        {"part": 0, "title": "Wayne picks fast, Polly packs slowly",
         "chips": ["A producer and a consumer", "The heap grows", "Apples go brown"],
         "show": ["wayne", "heap", "polly", "van", "tree"],
         "beats": [
             B("Your apple orchard has a new machine, and tonight the van takes the boxes to the market.",
               mark=["tree", "van"], set={"wayne": {"apples": 3}}),
             B("Wayne drives the machine, and Polly packs by hand. He is fast, and she is slow.",
               mark=["wayne", "polly"], move=[["wh", "req", 0], ["wh", "req", 500], ["hp", "slow", 1200]]),
             B("Wayne does not wait for her. He drops each apple on the heap and picks the next one.",
               mark=["wayne"], set={"heap": {"size": 2}}, move=[["wh", "req", 0], ["wh", "req", 400], ["wh", "req", 800]]),
             B("By noon, the heap is as high as the roof. The lowest apples are brown.",
               mark=["heap"], set={"heap": {"size": 4}}),
             B("In the code, Wayne is the producer: the code that makes items. Polly is the consumer: the code that uses them.",
               mark=["wayne", "polly"], notes=[["low", "producer and consumer", "sand"]]),
         ]},
        {"part": 0, "title": "The heap is a queue with no limit",
         "chips": ["`packer.execute(...)`", "99,054 loaves wait", "`OutOfMemoryError`"],
         "show": ["wayne", "heap", "polly", "van", "tree"],
         "set": {"wayne": {"apples": 3}, "heap": {"size": 4}},
         "code": {"title": "DrowningDemo.java, plain push", "lines": [
             "ExecutorService packer =",
             "    Executors.newSingleThreadExecutor();",
             "for (int i = 0; i < LOAVES; i++) {",
             "  packer.execute(() -> packLoaf());",
             "  // returns at once;",
             "  // the loaf waits in the queue",
             "}"]},
         "beats": [
             B("A demo does the same in a bakery. The oven bakes one hundred thousand loaves, and the packer needs ten microseconds for each.",
               mark=["wayne"], line=[2]),
             B("execute puts the task in the queue of the executor and returns. So the oven never waits, and the queue has no limit.",
               voice="Execute puts the task in the queue of the executor and returns. So the oven never waits, and the queue has no limit.",
               mark=["heap"], line=[3, 4, 5]),
             B("The oven finished in eleven milliseconds. The packer had boxed nine hundred forty-six loaves.",
               mark=["wayne"], notes=[["left", "oven done in 11 ms", "plain"]]),
             B("And ninety-nine thousand fifty-four loaves waited in the memory, each one an object in the heap.",
               mark=["heap"], notes=[["left", "oven done in 11 ms", "plain"], ["left", "99,054 wait in memory", "danger"]]),
             B("You rent a bigger shed, and it gets full too, only later. In the code, a loop with no end on a heap of sixty-four megabytes failed in three runs of three.",
               voice="You rent a bigger shed, and it gets full too, only later. In the code, a loop with no end on a heap of sixty-four megabytes failed in three runs of three.",
               mark=["heap"], notes=[["right", "64 MB: OutOfMemoryError", "danger"]]),
         ]},
        {"part": 0, "title": "Polly writes a card, and Wayne slows down",
         "chips": ["`SubmissionPublisher` with demand", "257 wait at most", "1,179 ms: a loss?"],
         "show": ["wayne", "heap", "polly", "van", "tree"],
         "set": {"wayne": {"apples": 3}, "heap": {"size": 4}},
         "code": {"title": "Output of DrowningDemo", "lines": [
             "plain push:",
             "  oven done in    11 ms",
             "  packer boxed     946",
             "  99,054 loaves waiting in memory",
             "with demand:",
             "  oven done in 1,179 ms",
             "  packer boxed  99,743",
             "  never more than 257 waiting"]},
         "beats": [
             B("So Polly writes a card: one apple, and then wait for my next card. Wayne picks only what the card says.",
               mark=["polly"], set={"polly": {"card": "1"}}, move=[["wp", "msg", 0, "back"], ["wh", "req", 900]]),
             B("The consumer tells the producer how many items it can take, and the producer sends no more. This is backpressure.",
               mark=["polly", "wayne"], notes=[["low", "backpressure", "sand"]]),
             B("The second half of the demo uses a publisher of the JDK, and the packer asks for one loaf at a time.",
               mark=["polly"], line=[4]),
             B("Never more than two hundred fifty-seven loaves waited.",
               mark=["heap"], set={"heap": {"size": 1}}, line=[7], notes=[["right", "with demand: 257 at most", "mint"]]),
             B("But the oven took one thousand one hundred seventy-nine milliseconds. Make a guess: is that a loss?",
               mark=["wayne"], line=[1, 5]),
             B("It is not. One hundred thousand loaves at ten microseconds each are one thousand milliseconds of work in each half.",
               mark=["polly"], notes=[["left", "100,000 × 10 µs = 1,000 ms", "plain"]]),
             B("Plain push hid that work in the memory. With demand, the oven works at the speed of the packer.",
               mark=["heap"]),
         ]},
        # ---- part 1: Reactive Streams
        {"part": 1, "title": "Push, pull, and the card between them",
         "chips": ["`Iterator.next()` is pull", "Demand mixes the two", "A wait for each item"],
         "show": ["wayne", "polly", "van", "tree"],
         "set": {"wayne": {"apples": 1}, "polly": {"card": "1", "apples": 2}},
         "beats": [
             B("There is a third way. Polly walks to the machine each time and takes the next apple.",
               mark=["polly"], move=[["wp", "msg", 0, "back"], ["wp", "req", 800]]),
             B("In the code, that is pull, as Iterator next does. Her thread waits if no apple is ready.",
               voice="In the code, that is pull, as iterator next does. Her thread waits if no apple is ready.",
               mark=["polly"], notes=[["left", "pull: Iterator.next()", "plain"]]),
             B("Demand mixes pull and push. An apple that is ready goes at once, and a later apple comes when it exists.",
               mark=["wayne"], notes=[["left", "pull: Iterator.next()", "plain"], ["left", "demand: pull and push", "mint"]]),
             B("Now the card is a written contract between the two. The specification Reactive Streams writes it down.",
               mark=["polly"], notes=[["low", "Reactive Streams", "sand"]]),
         ]},
        {"part": 1, "title": "Four interfaces and seven methods",
         "chips": ["`Publisher`, `Subscriber`, `Subscription`", "Each call is a signal", "A method that returns a value"],
         "show": ["wayne", "polly", "van", "tree"],
         "set": {"wayne": {"apples": 3}, "polly": {"card": "", "apples": 0}},
         "code": {"title": "org.reactivestreams", "lines": [
             "interface Publisher<T> {",
             "  void subscribe(Subscriber<? super T> s); }",
             "interface Subscriber<T> {",
             "  void onSubscribe(Subscription s);",
             "  void onNext(T item); void onError(...);",
             "  void onComplete(); }",
             "interface Subscription {",
             "  void request(long n); void cancel(); }"]},
         "beats": [
             B("In the code, Wayne is the publisher: the source of the items. Polly is the subscriber, who gets them.",
               mark=["wayne", "polly"], line=[0, 1, 2]),
             B("The card is the subscription: the link between one publisher and one subscriber. It carries request and cancel to the publisher.",
               mark=["polly"], line=[6, 7], move=[["wp", "msg", 300, "back"]]),
             B("A fourth interface, the processor, is a subscriber and a publisher in one object.",
               mark=["wayne"]),
             B("Each method returns void, so each call is a one-way message. Such a message is a signal.",
               mark=["polly"], line=[3, 4, 5], notes=[["right", "each call: a signal", "mint"]]),
         ]},
        {"part": 1, "title": "Three apples are ready, and Wayne sends two",
         "flat": {"svg": DEMAND},
         "chips": ["`DemandDemo`", "`request(2)`, then `request(2)`", "A ready item is no permission"],
         "show": ["wayne", "polly", "van", "tree"],
         "set": {"wayne": {"apples": 3}, "polly": {"card": "", "apples": 0}},
         "code": {"title": "Output of DemandDemo", "lines": [
             "packer: subscribe",
             "oven:   onSubscribe",
             "packer: request(2)",
             "oven:   onNext(loaf-1)",
             "oven:   onNext(loaf-2)",
             "packer: request(2)",
             "oven:   onNext(loaf-3)",
             "oven:   onComplete"]},
         "beats": [
             B("Polly subscribes, and Wayne answers with onSubscribe. He has three apples ready, and he sends none, because Polly did not ask yet.",
               voice="Polly subscribes, and Wayne answers with on subscribe. He has three apples ready, and he sends none, because Polly did not ask yet.",
               mark=["wayne"], line=[0, 1], notes=[["left", "3 ready, and none moves", "plain"]], n=2, hi=["m0", "m1"]),
             B("She asks for two, and two come. The third apple is ready, and it waits.",
               mark=["polly"], set={"polly": {"card": "2", "apples": 2}, "wayne": {"apples": 1}}, line=[2, 3, 4],
               move=[["wp", "msg", 0, "back"], ["wp", "req", 900], ["wp", "req", 1500]], n=5, hi=["m2", "m3", "m4"]),
             B("Rule one point one says why. The total of the items is never more than the total that the subscriber requested.",
               mark=["wayne"], n=5, hi=["m3", "m4"]),
             B("A ready item gives the publisher no permission. Only demand does: what the subscriber requested and did not get yet.",
               mark=["polly"], notes=[["right", "demand gives permission", "mint"]], n=5, hi=["m2"]),
             B("She asks for two more and gets one, and then Wayne says: complete. A publisher can send fewer items, and then it ends the stream.",
               mark=["wayne"], set={"polly": {"apples": 3}, "wayne": {"apples": 0}}, line=[5, 6, 7],
               move=[["wp", "msg", 0, "back"], ["wp", "req", 900]], n=8, hi=["m5", "m6", "m7"]),
             B("After complete or an error, no signal comes. Reactor and RxJava implement these rules, so their parts fit together.",
               mark=["wayne", "polly"], n=8, hi=["m7"]),
         ]},
        # ---- part 2: request(0) and four rules
        {"part": 2, "title": "The card says zero, and the line stands still",
         "flat": {"svg": ZERO},
         "chips": ["`RequestZeroDemo`", "Rule 3.9: `request(0)` is an error", "A stall with no error"],
         "show": ["wayne", "polly", "van", "tree"],
         "set": {"wayne": {"apples": 3}, "polly": {"card": "0", "apples": 0}},
         "code": {"title": "Output of RequestZeroDemo", "lines": [
             "JDK SubmissionPublisher: onError",
             "  java.lang.IllegalArgumentException:",
             "  non-positive subscription request",
             "Reactor Flux.range: no signal at all,",
             "  the stream just stalls"]},
         "beats": [
             B("One morning, Polly writes a zero on her card. Wayne waits for a new card, with no end.",
               mark=["polly"], move=[["wp", "msg", 0, "back"]], n=0),
             B("Demand never times out. If the subscriber sends no request, the publisher waits for ever.",
               mark=["wayne"], n=0),
             B("Rule three point nine says that a request of zero must give an error. A demo sends it to two publishers.",
               mark=["polly"], n=1, hi=["m0"]),
             B("The publisher of the JDK rings the bell: it sends onError with an IllegalArgumentException.",
               voice="The publisher of the JDK rings the bell: it sends on error with an illegal argument exception.",
               mark=["wayne"], line=[0, 1, 2], notes=[["right", "JDK: onError", "mint"]], n=2, hi=["m1"]),
             B("Reactor said nothing, and the line stood still. Reactor three point eight point eight only writes a debug line to the log.",
               mark=["wayne"], line=[3, 4], notes=[["left", "Reactor: no signal at all", "danger"]], n=4, hi=["m2", "m3"]),
             B("So when a stream stops with no error, look first for a subscriber that requested nothing.",
               mark=["polly"], notes=[["low", "look for request(0)", "sand"]], n=4, hi=["m2"]),
         ]},
        {"part": 2, "title": "Four rules for Polly",
         "chips": ["Rules 2.13, 2.8, 1.3, 3.17", "`cancel()`, not a throw", "`Long.MAX_VALUE`"],
         "show": ["wayne", "heap", "polly", "van", "tree"],
         "set": {"wayne": {"apples": 2}, "heap": {"size": 1}, "polly": {"card": "2", "apples": 1}},
         "beats": [
             B("To stop Wayne, Polly does not throw an apple at him. She calls cancel, and her method returns normally.",
               voice="To stop Wayne, Polly does not throw an apple at him. She calls cancel, and her method returns normally.",
               mark=["polly"], move=[["wp", "msg", 0, "back"]], notes=[["left", "2.13: cancel, do not throw", "plain"]]),
             B("After cancel, apples that she asked for before can still come.",
               mark=["wayne"], move=[["wp", "req", 0]], notes=[["left", "2.13: cancel, do not throw", "plain"], ["left", "2.8: items after cancel", "plain"]]),
             B("The apples come one at a time, so the fields of the subscriber need no lock.",
               mark=["polly"], notes=[["right", "1.3: one signal at a time", "mint"]]),
             B("A card that says Long MAX VALUE means no limit. That subscriber turns backpressure off, and the old heap comes back.",
               voice="A card that says long max value means no limit. That subscriber turns backpressure off, and the old heap comes back.",
               mark=["heap"], set={"polly": {"card": "∞"}, "heap": {"size": 3}}, notes=[["right", "3.17: MAX_VALUE, no limit", "danger"]]),
             B("And if onNext throws, the exception lands on a thread of the publisher. In the task, three tests wait three seconds for a stream that never ends.",
               voice="And if on next throws, the exception lands on a thread of the publisher. In the task, three tests wait three seconds for a stream that never ends.",
               mark=["wayne"]),
         ]},
        # ---- part 3: submit and offer
        {"part": 3, "title": "A crate with two places between them",
         "chips": ["`java.util.concurrent.Flow`", "`submit` waits", "A full buffer"],
         "show": ["wayne", "heap", "polly", "van", "tree"],
         "set": {"wayne": {"apples": 3}, "heap": {"size": 0, "crate": True, "apples": 2, "sign": "2", "name": "Crate"},
                 "polly": {"card": "", "apples": 1}},
         
         "beats": [
             B("You put a crate between the two, with a fixed number of places. In the code, the crate is a buffer.",
               mark=["heap"], notes=[["low", "the crate: a buffer", "sand"]]),
             B("Java nine put a copy of the four interfaces into the JDK, in the class Flow. SubmissionPublisher is its one ready publisher.",
               voice="Java nine put a copy of the four interfaces into the JDK, in the class Flow. Submission publisher is its one ready publisher.",
               mark=["wayne"]),
             B("It keeps a buffer for each subscriber. The default size is two hundred fifty-six, and that is the reason for the two hundred fifty-seven loaves.",
               mark=["heap"], notes=[["left", "default buffer: 256", "plain"]]),
             B("With submit, Wayne stands still while the crate is full. He goes on when Polly takes an apple.",
               voice="With submit, Wayne stands still while the crate is full. He goes on when Polly takes an apple.",
               mark=["wayne"], move=[["hp", "req", 0], ["wh", "req", 700]], notes=[["right", "submit: the producer waits", "mint"]]),
             B("At the end, close sends complete to each subscriber, after the apples that wait.",
               mark=["polly"]),
         ]},
        {"part": 3, "title": "Wayne cannot wait, and eight apples fall",
         "chips": ["`offer(item, onDrop)`", "Dropped 8 of 10", "A queue with no limit"],
         "show": ["wayne", "heap", "polly", "van", "tree"],
         "set": {"wayne": {"apples": 3}, "heap": {"size": 0, "crate": True, "apples": 2, "sign": "2", "name": "Crate"},
                 "polly": {"card": "", "apples": 1}},
         "code": {"title": "Output of SaturationDemo", "lines": [
             "offer(1) -> 1",
             "offer(2) -> 2",
             "offer(3) -> -1",
             "...",
             "offer(10) -> -1",
             "dropped 8 of 10, lag 2"]},
         "beats": [
             B("With offer, Wayne does not wait. If the crate is full, the apple falls, and offer returns a negative number.",
               voice="With offer, Wayne does not wait. If the crate is full, the apple falls, and offer returns a negative number.",
               mark=["wayne"], set={"heap": {"lost": 1}}, move=[["wh", "kill", 0]]),
             B("A demo has a crate with two places, and a packer that never sends a card. Wayne offers ten apples.",
               mark=["polly"]),
             B("The first two offers fill the crate. Each one returns the lag: the number of items that wait.",
               mark=["heap"], line=[0, 1]),
             B("The other eight apples fell, and each one was good. Polly got no apple.",
               mark=["heap"], set={"heap": {"lost": 3}}, line=[2, 4, 5], move=[["wh", "kill", 0], ["wh", "kill", 500], ["wh", "kill", 1000]],
               notes=[["left", "offer: dropped 8 of 10", "danger"]]),
             B("A slow consumer leaves four choices: slow the producer, buffer up to a limit, drop items, or fail. submit is the first, and offer is the third.",
               voice="A slow consumer leaves four choices: slow the producer, buffer up to a limit, drop items, or fail. Submit is the first, and offer is the third.",
               mark=["wayne"], notes=[["right", "slow, buffer, drop, fail", "mint"]]),
             B("A heap with no limit is none of the four. It only moves the failure to a later time.",
               mark=["heap"]),
         ]},
        # ---- part 4: non-blocking
        {"part": 4, "title": "A thousand shops call, and each one waits",
         "chips": ["`WaitingCallsDemo`", "200 threads: 656 ms", "Five rounds of 120 ms"],
         "show": ["wayne", "phone", "polly", "van", "shops"],
         "set": {"wayne": {"apples": 0}, "polly": {"card": "", "apples": 4}},
         "code": {"title": "Output of WaitingCallsDemo", "lines": [
             "200 platform threads, each call blocks:",
             "  656 ms",
             "1 virtual thread for each call, blocks:",
             "  140 ms",
             "Reactor Mono.delay, no call blocks:",
             "  173 ms (the timers ran on 12 threads)"]},
         "beats": [
             B("Does all this make Polly faster? No, each box takes her the same time, and the gain is in the office, at the telephone.",
               mark=["phone"]),
             B("At noon, a thousand shops call, and each one waits for a price. Each call waits one hundred twenty milliseconds.",
               mark=["shops"], set={"phone": {"state": "ring"}}, move=[["st", "ping", 0], ["st", "ping", 500], ["st", "ping", 1000]]),
             B("Two hundred helpers each hold one telephone, and each one waits with it. The calls took six hundred fifty-six milliseconds.",
               mark=["phone"], line=[0, 1], notes=[["left", "200 threads: 656 ms", "danger"]]),
             B("A thread that blocks does no other work. So a thousand calls need five rounds of one hundred twenty milliseconds.",
               mark=["phone"], notes=[["left", "200 threads: 656 ms", "danger"], ["left", "1,000 ÷ 200 = 5 rounds", "plain"]]),
         ]},
        {"part": 4, "title": "No helper waits, and no call is faster",
         "chips": ["A callback brings the answer", "Twelve threads, a thousand timers", "A block on the event loop"],
         "show": ["wayne", "phone", "polly", "van", "shops"],
         "set": {"wayne": {"apples": 0}, "polly": {"card": "", "apples": 4}, "phone": {"state": "ring"}},
         
         "beats": [
             B("In the Reactor line, no thread waits for a call. The thread gives the request away, and a callback runs when the answer comes.",
               mark=["phone"], set={"phone": {"state": "down"}}, move=[["pt", "back", 0, "back"]]),
             B("Twelve threads ran all one thousand timers, in one hundred seventy-three milliseconds.",
               mark=["phone"], notes=[["right", "Reactor: 173 ms", "mint"]]),
             B("Virtual threads were as fast with plain blocking code: one hundred forty milliseconds. A virtual thread that blocks leaves its carrier.",
               mark=["phone"], notes=[["right", "Reactor: 173 ms", "mint"], ["right", "virtual threads: 140 ms", "mint"]]),
             B("Non-blocking code does not make one call faster. It lets a small number of threads keep many slow calls in flight.",
               mark=["shops"], notes=[["low", "not faster: fewer threads", "sand"]]),
             B("And one rule is strict. No code on an event-loop thread can block, because one blocking call stops each request of that thread.",
               mark=["phone"]),
         ]},
        # ---- the return
        {"part": 4, "title": "The van leaves full",
         "chips": ["Backpressure for a stream", "Virtual threads for a reply", "A queue with no limit"],
         "show": ["wayne", "heap", "polly", "van", "tree"],
         "set": {"wayne": {"apples": 2}, "heap": {"size": 0, "crate": True, "apples": 2, "sign": "2", "name": "Crate"},
                 "polly": {"card": "2", "apples": 6}},
         "beats": [
             B("Polly writes her cards, the crate has two places, and Wayne picks at her speed.",
               mark=["polly", "heap"], move=[["wp", "msg", 0, "back"], ["wh", "req", 800], ["hp", "req", 1400]]),
             B("The van leaves full, and no apple is brown.",
               mark=["van"]),
             B("Use reactive code for a stream that needs backpressure, a cancel, retries or timeouts. Use virtual threads for a plain request and reply.",
               mark=["tree"]),
             B("In your code, look for the queue that has no limit.",
               mark=["heap"], notes=[["low", "which queue has no limit?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/rx-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
