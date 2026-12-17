#!/usr/bin/env python3
"""The story video of exec-07, "CompletableFuture: errors, timeouts and fan-out": writes content/story/exec-07.json
(rules: brief/STORY.md).

The plan:
- The place: your summer camp, on the evening of the big dinner and on the morning after it.
- The people: George, who cooks and phones, and Lucy, who helps when something goes wrong. Three helpers pass the food on.
- The stake: the children at table four are hungry, and the next morning there is no flour for their pancakes.
- The steps of the idea: a failure skips each plain step until a handler; four handlers replace or only look; a handler
  gets a CompletionException with your exception as its cause; orTimeout ends the wait, and the call runs on; a limit
  in the client gives the thread back; one failure decides allOf and anyOf; make each call unable to fail, then combine
  (the seven parts of the lesson, in order).
- The first fix that fails: a time limit with orTimeout. Lucy goes on in time, but George still holds the phone, and
  with two phones a fast shop gets no call.
- The turn: the limit goes into the call (the HTTP client), so the phone is free; and each call that fails becomes
  "no answer", so one closed shop does not stop the breakfast.
- The real thing: ErrorPathDemo, HandlersDemo, WrapDemo and the cause code, KeepsRunningDemo, cancel(true),
  ThreadBackDemo and HttpRequest.timeout, FanOutDemo with all, any, safe, limit and onelimit, and their outputs.
- The cost or the limit: whenComplete only looks; instanceof is wrong one stage later; cancel(true) stops no call; a
  plain step after a limit runs on the timer thread; a time limit can lose the best price.
- The return: in the morning, table four has pancakes. In your code, which orTimeout ends only the wait, and not the
  call?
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


LUCY = {"shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True}
MILL = {"sign": "Mill", "shirt": "purple", "skin": "light", "hair": "#8a8f99"}
MARKET = {"sign": "Market", "shirt": "green", "skin": "deep", "hair": "#1f1a17"}
CORNER = {"sign": "Corner", "shirt": "yellow", "skin": "mid", "hair": "#3b2a20", "bun": True, "face": "right"}
SHUT = {"sign": "closed", "bad": True, "clerk": False}
GEORGE = {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "right"}
BURNT = {"fire": {"meat": "burnt"}}
FULL = ["full", "full", "full", "full"]
SHOPS = ["lucy", "corner", "market", "mill", "cakes"]

STORY = {
    "slug": "exec-07", "lesson": "exec-07", "section": 0,
    "title": "A burned steak and a closed shop: errors, time limits and fan-out",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric summer camp. A camp fire with a grill stands at the left in front. Three helpers pass the food on from the "
           "fire to the end of the line, where Lucy stands.",
    "legend": [["food or a question", "req"], ["an answer", "back"], ["a failure", "kill"], ["a look", "ping"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {
        "left": {"wide": [-196, -170]},
        "right": {"wide": [196, -170]},
        "low": {"wide": [0, 180]},
        "midl": {"wide": [-250, 40]},
        "midr": {"wide": [250, 40]},
    },
    "things": {
        "fire": {"kind": "CampFire", "at": [0, -13], "name": "George's fire"},
        "row": {"kind": "Crowd", "at": [0, 0], "name": "Three helpers", "opts": {"people": 3, "face": "right"}},
        "lucyend": {"kind": "Person", "at": [0, 13], "name": "Lucy", "opts": dict(LUCY, face="left")},
        "lucy": {"kind": "Person", "at": [0, 0], "name": "Lucy", "opts": dict(LUCY, face="left")},
        "rowend": {"kind": "Crowd", "at": [0, 13], "name": "Three helpers", "tag": "over", "opts": {"people": 3, "face": "right"}},
        "table": {"kind": "DinnerTable", "at": [13, 0], "name": "Table 4", "opts": {"plates": ["empty", "empty", "empty", "empty"]}},
        "book": {"kind": "Ledger", "at": [-13, 0], "name": "Camp book", "tag": "over", "opts": {"rows": 3}},
        "fire2": {"kind": "CampFire", "at": [13, 0], "name": "Fire 2"},
        "timer": {"kind": "AlarmClock", "at": [-13, 0], "name": "Timer", "tag": "over"},
        "env": {"kind": "LetterTray", "at": [0, 13], "name": "Envelope", "opts": {"letters": 1}},
        "george": {"kind": "Person", "at": [0, -13], "name": "George", "opts": GEORGE},
        "phone": {"kind": "Telephone", "at": [0, 0], "name": "Phone"},
        "phones": {"kind": "Telephone", "at": [0, 0], "name": "Two phones"},
        "mate": {"kind": "Person", "at": [13, 0], "name": "Helper 2", "opts": {"shirt": "green", "skin": "mid", "hair": "#2a211b", "face": "left"}},
        "lucyr": {"kind": "Person", "at": [13, 0], "name": "Lucy", "opts": dict(LUCY, face="left")},
        "millp": {"kind": "ServiceDesk", "at": [0, 13], "opts": MILL},
        "marketp": {"kind": "ServiceDesk", "at": [-13, 0], "opts": MARKET},
        "corner": {"kind": "ServiceDesk", "at": [-13, 0], "opts": CORNER},
        "market": {"kind": "ServiceDesk", "at": [0, 13], "opts": MARKET},
        "mill": {"kind": "ServiceDesk", "at": [13, 0], "opts": MILL},
        "cakes": {"kind": "DinnerTable", "at": [0, -13], "name": "Table 4", "opts": {"plates": ["empty", "empty", "empty", "empty"]}},
    },
    "links": {
        "f1": ["fire", "row"], "f2": ["row", "lucyend"], "f3": ["row", "table"],
        "g1": ["fire", "lucy"], "g2": ["lucy", "rowend"],
        "gb": ["lucy", "book", {"variant": "dashed"}],
        "g3": ["fire2", "lucy"],
        "ge": ["env", "lucy"], "gt": ["timer", "lucy"],
        "p1": ["george", "phone"],
        "q1": ["george", "phones"], "q2": ["mate", "phones"],
        "pm": ["phone", "millp"], "qm": ["phones", "millp"], "qk": ["phones", "marketp"],
        "pt": ["timer", "phone", {"variant": "dashed"}],
        "pl": ["lucyr", "phone", {"variant": "dashed"}],
        "s1": ["lucy", "corner"], "s2": ["lucy", "market"], "s3": ["lucy", "mill"], "s4": ["lucy", "cakes"],
    },
    "steps": [
        # ---- part 0: a failure skips each step until a handler
        {"part": 0, "title": "The steak burns, and three helpers do no work",
         "chips": ["`thenApply` after a failure", "None of the three steps ran", "A handler at the end"],
         "show": ["fire", "row", "lucyend", "table"],
         "code": {"title": "ErrorPathDemo, shortened", "lines": [
             "supplyAsync(ErrorPathDemo::grill, kitchen)",
             "  .thenApply(s -> /* 1. the sauce */)",
             "  .thenApply(s -> /* 2. the plate */)",
             "  .thenApply(s -> /* 3. to table 4 */)",
             "  .exceptionally(ex -> \"an apology\");",
             "",
             "result: table 4 got an apology",
             "        and the menu"]},
         "beats": [
             B("It is the big dinner of your summer camp. George cooks a steak at the fire, and the children at table four are hungry.",
               mark=["fire", "table"]),
             B("Three helpers pass the food on: the sauce, the plate, the table. In the code, each helper is a `thenApply` step.",
               "Three helpers pass the food on: the sauce, the plate, the table. In the code, each helper is a then apply step.",
               mark=["row"], line=[1, 2, 3], move=[["f1", "req", 0], ["f2", "req", 1200]]),
             B("Then the steak burns. In the code, the grill throws an `IllegalStateException`, and its future completes with that failure.",
               "Then the steak burns. In the code, the grill throws an illegal state exception, and its future completes with that failure.",
               set=BURNT, mark=["fire"], line=[0], move=[["f1", "kill", 0]], notes=[["midl", "the steak burned", "danger"]]),
             B("Each helper only passes the note on. A `thenApply` after a failure does not call its function, and none of the three steps ran.",
               "Each helper only passes the note on. A then apply after a failure does not call its function, and none of the three steps ran.",
               set=BURNT, mark=["row"], line=[1, 2, 3], move=[["f1", "kill", 0], ["f2", "kill", 900]],
               notes=[["low", "none of the 3 steps ran", "danger"]]),
             B("`thenCompose`, `thenCombine` and `thenAccept` did the same. The failure goes down the pipeline to the first handler.",
               "Then compose, then combine and then accept did the same. The failure goes down the pipeline to the first handler.",
               set=BURNT, mark=["row"]),
             B("At the end, Lucy reads the note. In the code, she is `exceptionally`, and the best that she can give is an apology.",
               "At the end, Lucy reads the note. In the code, she is exceptionally, and the best that she can give is an apology.",
               set=BURNT, mark=["lucyend"], line=[4, 6, 7], notes=[["right", "exceptionally: at the end", "plain"]]),
         ]},
        {"part": 0, "title": "Lucy moves to the fire with a spare steak",
         "chips": ["`exceptionally` after the grill", "All three steps ran", "Put the handler near the risk"],
         "show": ["fire", "lucy", "rowend", "table"], "set": BURNT,
         "code": {"title": "Output with -Pargs=early, shortened", "lines": [
             "exceptionally sees: CompletionException:",
             "  IllegalStateException: the steak burned",
             "1. pour the sauce on the spare steak",
             "2. plate the spare steak with sauce",
             "3. carry it to table 4"]},
         "beats": [
             B("So Lucy moves next to the fire, with a spare steak. In the code, `exceptionally` stands directly after the grill.",
               "So Lucy moves next to the fire, with a spare steak. In the code, exceptionally stands directly after the grill.",
               mark=["lucy"], line=[0, 1], move=[["g1", "kill", 0]], notes=[["right", "exceptionally: after the fire", "mint"]]),
             B("A handler is a step that also runs after a failure. It gets the exception, and it returns a value that replaces the failure.",
               mark=["lucy"], notes=[["midl", "a handler: runs after a failure", "sand"]]),
             B("After the handler, each step sees a success. All three helpers work, and table four eats.",
               set={"table": {"plates": FULL}}, mark=["rowend", "table"], line=[2, 3, 4], move=[["g2", "req", 0]],
               notes=[["low", "the spare steak: all 3 steps ran", "mint"]]),
             B("So put the handler directly after the step that can fail, if a good replacement exists there.",
               set={"table": {"plates": FULL}}, mark=["lucy"]),
         ]},
        # ---- part 1: four handlers
        {"part": 1, "title": "Lucy can replace the steak in two ways",
         "chips": ["`exceptionally` and `handle`", "Replace a failure with a value", "`handle` gets a null"],
         "show": ["fire", "lucy", "rowend"], "set": BURNT,
         "code": {"title": "HandlersDemo, shortened", "lines": [
             "exceptionally after a success:",
             "  did not run, next gets \"steak\"",
             "exceptionally after a failure:",
             "  ran, next gets \"spare steak\"",
             "handle after a success:",
             "  ran, next gets \"steak, plated\"",
             "handle after a failure:",
             "  ran, next gets \"an apology\""]},
         "beats": [
             B("From her place next to the fire, Lucy can act in four ways. The demo tries each handler after a good steak and after a burned one.",
               mark=["lucy"]),
             B("With `exceptionally`, she gives a spare steak, but only after a failure. After a success, she does nothing.",
               "With exceptionally, she gives a spare steak, but only after a failure. After a success, she does nothing.",
               mark=["lucy"], line=[0, 1, 2, 3], move=[["g1", "kill", 0], ["g2", "req", 1400]],
               notes=[["right", "next step: \"spare steak\"", "mint"]]),
             B("With `handle`, she acts on each steak, good or burned. It gets a value and an exception, and one of the two is null.",
               "With handle, she acts on each steak, good or burned. It gets a value and an exception, and one of the two is null.",
               mark=["lucy"], line=[4, 5, 6, 7], notes=[["midl", "handle: runs in both cases", "sand"]]),
             B("Each of the two returns a value, and the next step gets that value.",
               mark=["rowend"], line=[3, 7], move=[["g2", "req", 0]]),
         ]},
        {"part": 1, "title": "A line in the camp book changes nothing",
         "chips": ["`whenComplete`, `exceptionallyCompose`", "Only look, or make a second call", "The burned steak goes on"],
         "show": ["fire", "lucy", "rowend", "book", "fire2"], "set": {**BURNT, "book": {"rows": 4}},
         "code": {"title": "HandlersDemo, shortened", "lines": [
             "whenComplete after a failure:",
             "  ran, next step fails:",
             "  the steak burned",
             "exceptionallyCompose after a failure:",
             "  ran, next gets \"steak from grill 2\"",
             "",
             "grill.cookAsync(order).exceptionallyCompose(",
             "  ex -> spareGrill.cookAsync(order));"]},
         "beats": [
             B("With `whenComplete`, Lucy only writes a line in the camp book. It returns nothing, so the burned steak goes on.",
               "With when complete, Lucy only writes a line in the camp book. It returns nothing, so the burned steak goes on.",
               mark=["book"], line=[0, 1, 2], move=[["gb", "ping", 0], ["g2", "kill", 1400]],
               notes=[["midl", "whenComplete: only looks", "danger"]]),
             B("So `whenComplete` is for a log line or a counter. Keep its code safe: when it threw after a success, the next step failed.",
               "So when complete is for a log line or a counter. Keep its code safe: when it threw after a success, the next step failed.",
               mark=["book"]),
             B("With `exceptionallyCompose`, she asks fire two for a new steak. Its function returns a future, and the next step gets its result.",
               "With exceptionally compose, she asks fire two for a new steak. Its function returns a future, and the next step gets its result.",
               mark=["fire2"], line=[3, 4, 6, 7], move=[["g3", "req", 0], ["g2", "req", 1600]],
               notes=[["midr", "a second call", "mint"]]),
             B("It is to `exceptionally` what `thenCompose` is to `thenApply`. The Java Development Kit has it from version twelve.",
               "It is to exceptionally what then compose is to then apply. The Java Development Kit has it from version twelve.",
               mark=["fire2"]),
             B("Which handler is correct? First, Lucy must read the note correctly.", mark=["lucy"]),
         ]},
        # ---- part 2: CompletionException
        {"part": 2, "title": "The same note arrives in an envelope",
         "chips": ["`CompletionException`", "Your exception is the cause", "`instanceof` one stage too late"],
         "show": ["fire", "lucy", "env", "timer"], "set": BURNT,
         "code": {"title": "WrapDemo, shortened", "lines": [
             "1. on the supplyAsync future",
             "     CompletionException <- ISE",
             "2. on completeExceptionally  ISE",
             "3. one stage later",
             "     CompletionException <- ISE",
             "4. after orTimeout  TimeoutException",
             "5. get()   ExecutionException <- ISE",
             "6. join()  CompletionException <- ISE"]},
         "beats": [
             B("Lucy has a rule: if a steak is only late, she serves cheese. If it burned, she calls George.",
               mark=["lucy"]),
             B("The timer rings, and she gets the bare note: too late. In the code, a handler on that future gets the `TimeoutException` as it is.",
               "The timer rings, and she gets the bare note: too late. In the code, a handler on that future gets the timeout exception as it is.",
               set={**BURNT, "timer": {"ringing": True}}, mark=["timer"], line=[5], move=[["gt", "kill", 0]],
               notes=[["left", "directly: TimeoutException", "mint"]]),
             B("But after one helper, the same note comes in an envelope. She reads only the envelope, and she does not know it.",
               mark=["env"], line=[3, 4], move=[["ge", "kill", 0]], notes=[["midr", "one stage later: an envelope", "danger"]]),
             B("The envelope is a `CompletionException`. When a step throws, the future keeps the exception in it.",
               "The envelope is a completion exception. When a step throws, the future keeps the exception in it.",
               mark=["env"], line=[0, 1]),
             B("When code calls `completeExceptionally`, the future keeps the exception as it is. One stage later, it is in an envelope too.",
               "When code calls complete exceptionally, the future keeps the exception as it is. One stage later, it is in an envelope too.",
               mark=["env"], line=[2, 3, 4]),
             B("And the two waits differ again: `get()` throws an `ExecutionException`, and `join()` throws a `CompletionException`.",
               "And the two waits differ again: get throws an execution exception, and join throws a completion exception.",
               mark=["lucy"], line=[6, 7]),
         ]},
        {"part": 2, "title": "Lucy opens the envelope before she reads",
         "chips": ["`ex.getCause()`", "Take the cause, then test the type", "Pass on what you do not know"],
         "show": ["fire", "lucy", "env"], "set": {**BURNT, "env": {"letters": 0}},
         "code": {"title": "Take the cause first", "lines": [
             ".exceptionally(ex -> {",
             "  Throwable cause =",
             "    ex instanceof CompletionException",
             "      ? ex.getCause() : ex;",
             "  if (cause instanceof TimeoutException)",
             "    return lastPrice;",
             "  throw new CompletionException(cause);",
             "})"]},
         "beats": [
             B("So `ex instanceof TimeoutException` is true in one place, and false one stage later. Lucy opens the envelope first.",
               "So a type test for the timeout exception is true in one place, and false one stage later. Lucy opens the envelope first.",
               mark=["lucy"], line=[1, 2, 3], notes=[["right", "the cause, then the type", "mint"]]),
             B("Then she tests the type of the real note. A late steak gets the last price, in the code.",
               mark=["lucy"], line=[4, 5]),
             B("If she does not know a note, she passes it on. When a handler throws, the next step fails with that exception.",
               mark=["lucy"], line=[6], move=[["g1", "kill", 0]], notes=[["midl", "not known: pass it on", "sand"]]),
             B("The `unwrap` method of the lab does the same in a loop. On a failed future, `exceptionNow()` gives the bare exception.",
               "The unwrap method of the lab does the same in a loop. On a failed future, exception now gives the bare exception.",
               mark=["env"], notes=[["low", "exceptionNow(): JDK 19", "plain"]]),
             B("The dinner is over. But there is no flour for the pancakes of the next morning.",
               mark=["fire"]),
         ]},
        # ---- part 3: orTimeout ends the wait
        {"part": 3, "title": "Lucy goes on, and George still holds the phone",
         "chips": ["`orTimeout(200, MILLISECONDS)`", "The wait ends, the call runs on", "A held thread"],
         "show": ["george", "phone", "millp", "timer", "lucyr"], "set": {"phone": {"state": "up"}},
         "code": {"title": "Output of KeepsRunningDemo", "lines": [
             "   0 ms  main  starts the call",
             " 211 ms  delayScheduler",
             "         the future completed with",
             "         TimeoutException",
             " 611 ms  io-1  the supplier answered,",
             "         and nobody waits for it"]},
         "beats": [
             B("In the morning, George phones the mill for the price of flour. In the code, a pool thread makes the call and waits.",
               mark=["george"], line=[0], move=[["p1", "req", 0], ["pm", "req", 800]]),
             B("The mill needs six hundred milliseconds. Lucy cannot wait so long, so she sets a timer to two hundred: that is `orTimeout`.",
               "The mill needs six hundred milliseconds. Lucy cannot wait so long, so she sets a timer to two hundred: that is or timeout.",
               mark=["timer"], notes=[["left", "orTimeout(200 ms)", "plain"]]),
             B("The timer rings, and Lucy goes on. The future failed at two hundred eleven milliseconds, and it looks correct.",
               set={"phone": {"state": "up"}, "timer": {"ringing": True}}, mark=["lucyr"], line=[1, 2, 3],
               move=[["pt", "kill", 0], ["pl", "kill", 900, "back"]], notes=[["left", "the future failed: 211 ms", "mint"]]),
             B("But George still holds the phone, until the mill answers at six hundred eleven milliseconds. Nobody listens to him.",
               set={"phone": {"state": "up"}, "timer": {"ringing": True}}, mark=["george"], line=[4, 5],
               move=[["pm", "back", 0, "back"]], notes=[["low", "io-1 held until 611 ms", "danger"]]),
             B("A second method, `completeOnTimeout`, completes the future with a value. It also ends only the wait.",
               "A second method, complete on timeout, completes the future with a value. It also ends only the wait.",
               set={"phone": {"state": "up"}, "timer": {"ringing": True}}, mark=["timer"]),
         ]},
        {"part": 3, "title": "A cancel does not reach George",
         "chips": ["`cancel(true)`", "The future fails, the call runs on", "A step on the timer thread"],
         "show": ["george", "phone", "millp", "lucyr"], "set": {"phone": {"state": "up"}},
         "code": {"title": "With -Pargs=cancel, shortened", "lines": [
             "cancel(true) returned true",
             "the future: CancellationException",
             "the line \"interrupted\": not printed",
             "the call returned at 601 to 611 ms"]},
         "beats": [
             B("To stop the call, Lucy calls `cancel(true)`, and it returns true. The future fails with a `CancellationException`.",
               "To stop the call, Lucy calls cancel with true, and it returns true. The future fails with a cancellation exception.",
               mark=["lucyr"], line=[0, 1], move=[["pl", "kill", 0]]),
             B("But George does not hear her. The call returned at about six hundred milliseconds, and no interrupt came.",
               mark=["george"], line=[2, 3], notes=[["low", "the call ran on", "danger"]]),
             B("The API page gives the reason: the class does not use interrupts, so the parameter of `cancel` has no effect.",
               "The A P I page gives the reason: the class uses no interrupts, so the parameter of cancel has no effect.",
               mark=["phone"], notes=[["right", "cancel(true): no interrupt", "danger"]]),
             B("And the handler after a limit runs on the timer thread of the Java Development Kit. So keep a step after a limit short.",
               mark=["lucyr"], notes=[["midl", "delayScheduler runs the step", "plain"]]),
             B("Does one held phone matter? The camp has only two.", mark=["phone"]),
         ]},
        # ---- part 4: a limit in the client
        {"part": 4, "title": "Two slow calls hold both phones",
         "chips": ["`orTimeout` on each future", "Healthy calls fail in the queue", "Threads held until 1,512 ms"],
         "show": ["george", "mate", "phones", "millp", "marketp"], "set": {"phones": {"state": "up"}},
         "code": {"title": "Output of ThreadBackDemo, shortened", "lines": [
             "   0 ms  two calls to the slow supplier",
             " 208 ms  slow 1, slow 2: the future",
             "         failed with TimeoutException",
             " 310 ms  one call to the fast supplier",
             " 525 ms  fast: the future failed",
             "         with TimeoutException",
             "1512 ms  slow 1, slow 2: the thread",
             "         is free"]},
         "beats": [
             B("The camp has two phones: a pool of two threads. George and a helper call the slow mill, and each future has a limit.",
               mark=["george", "mate"], line=[0], move=[["q1", "req", 0], ["q2", "req", 200], ["qm", "req", 900]]),
             B("The mill answers after one and a half seconds. Both futures fail in time, but both phones stay busy.",
               mark=["phones"], line=[1, 2], notes=[["midl", "two phones held", "danger"]]),
             B("Then Lucy wants the market, which answers at once. There is no free phone, so her call waits in the queue.",
               mark=["marketp"], line=[3], notes=[["left", "the market: no call", "danger"]]),
             B("Its limit ends there, and it fails too. Nobody asked the market.",
               mark=["marketp"], line=[4, 5], move=[["qk", "kill", 0, "back"]]),
             B("The two slow calls held the two phones until fifteen hundred twelve milliseconds. One slow supplier can stop a service in this way.",
               mark=["george", "mate"], line=[6, 7], notes=[["low", "held until 1,512 ms", "danger"]]),
         ]},
        {"part": 4, "title": "George puts the phone down after a limit",
         "chips": ["`HttpRequest.timeout(...)`", "The call ends, the thread is free", "Two limits, the client shorter"],
         "show": ["george", "mate", "phones", "millp", "marketp"], "set": {"phones": {"state": "down"}},
         "code": {"title": "With -Pargs=client, shortened", "lines": [
             "HttpRequest.newBuilder(uri)",
             "  .timeout(Duration.ofMillis(150))",
             "  .build();",
             "",
             "154 ms  slow 1: HttpTimeoutException,",
             "        the thread is free",
             "317 ms  fast: the call returned 21.50"]},
         "beats": [
             B("So the limit goes into the call. The HTTP client of the Java Development Kit takes a time limit on the request.",
               mark=["phones"], line=[0, 1, 2]),
             B("After one hundred fifty milliseconds, George puts the phone down. The call ends, and the thread is free.",
               mark=["george", "mate"], line=[4, 5], move=[["q1", "kill", 0, "back"], ["q2", "kill", 200, "back"]],
               notes=[["midl", "the call ends: 154 ms", "mint"]]),
             B("Now George phones the market, and he gets a price at once: twenty-one fifty.",
               set={"phones": {"state": "down"}, "marketp": {"sign": "21.50"}}, mark=["marketp"], line=[6],
               move=[["q1", "req", 0], ["qk", "req", 500], ["qk", "back", 1300, "back"]],
               notes=[["left", "the market: 21.50", "mint"]]),
             B("So a call to a different computer needs two limits. The limit on the future is for the caller, and the limit in the client is for the thread.",
               set={"marketp": {"sign": "21.50"}}, mark=["phones"], notes=[["low", "two limits", "sand"]]),
             B("Make the limit of the client the shorter one. One price is good, but is it the best price?",
               set={"marketp": {"sign": "21.50"}}, mark=["george"], notes=[["low", "the client limit: shorter", "mint"]]),
         ]},
        # ---- part 5: allOf and anyOf
        {"part": 5, "title": "The corner shop is closed, and allOf fails",
         "chips": ["`allOf(corner, market, mill)`", "Failed at 310 ms", "Two good prices lost"],
         "show": SHOPS,
         "code": {"title": "FanOutDemo with -Pargs=all", "lines": [
             "allOf(corner, market, mill);",
             "",
             "  60 ms  corner fails",
             " 113 ms  market answers 21.50",
             " 308 ms  mill answers 19.80",
             " 310 ms  all: failed with",
             "         IllegalStateException:",
             "         corner is closed today"]},
         "beats": [
             B("So Lucy asks three shops at the same time: the corner shop, the market and the mill. That is a fan-out.",
               mark=["lucy"], move=[["s1", "req", 0], ["s2", "req", 200], ["s3", "req", 400]]),
             B("The corner shop is closed today, so that call fails. The market and the mill each give a price.",
               set={"corner": SHUT, "market": {"sign": "21.50"}, "mill": {"sign": "19.80"}}, mark=["corner"], line=[2, 3, 4],
               move=[["s1", "kill", 0, "back"], ["s2", "back", 600, "back"], ["s3", "back", 1400, "back"]],
               notes=[["right", "market 21.50, mill 19.80", "plain"]]),
             B("With `allOf`, Lucy waits for all three. It completes when all three are complete, and it carries no result.",
               "With all of, Lucy waits for all three. It completes when all three are complete, and it carries no result.",
               set={"corner": SHUT, "market": {"sign": "21.50"}, "mill": {"sign": "19.80"}}, mark=["lucy"], line=[0]),
             B("Then she gets only the failure. Two good prices came back, and the request failed.",
               set={"corner": SHUT, "market": {"sign": "21.50"}, "mill": {"sign": "19.80"}}, mark=["lucy"], line=[5, 6, 7],
               notes=[["low", "allOf: failed at 310 ms", "danger"]]),
             B("It also failed late. `allOf` waited for the slowest call, about three hundred ten milliseconds.",
               "It also failed late. All of waited for the slowest call, about three hundred ten milliseconds.",
               set={"corner": SHUT, "market": {"sign": "21.50"}, "mill": {"sign": "19.80"}}, mark=["mill"], line=[4, 5]),
         ]},
        {"part": 5, "title": "anyOf takes the first answer, and it is closed",
         "chips": ["`anyOf(corner, market, mill)`", "Failed at 59 ms", "The first result, not the first success"],
         "show": SHOPS, "set": {"corner": SHUT},
         "code": {"title": "FanOutDemo with -Pargs=any", "lines": [
             "anyOf(corner, market, mill);",
             "",
             "  56 ms  corner fails",
             "  59 ms  any: failed with",
             "         IllegalStateException:",
             "         corner is closed today",
             " 103 ms  market answers 21.50",
             " 312 ms  mill answers 19.80"]},
         "beats": [
             B("With `anyOf`, Lucy takes the first answer. And the first answer is: we are closed.",
               "With any of, Lucy takes the first answer. And the first answer is: we are closed.",
               mark=["corner"], line=[0, 2], move=[["s1", "kill", 0, "back"]]),
             B("The failure came at fifty-nine milliseconds. The first result is not always the first success.",
               mark=["lucy"], line=[3, 4, 5], notes=[["low", "anyOf: failed at 59 ms", "danger"]]),
             B("The other two calls ran to their end, and nobody read their answers.",
               set={"corner": SHUT, "market": {"sign": "21.50"}, "mill": {"sign": "19.80"}}, mark=["market", "mill"], line=[6, 7],
               move=[["s2", "back", 0, "back"], ["s3", "back", 800, "back"]]),
             B("One closed shop, and no pancakes for table four. Neither method is enough for calls that can fail.",
               set={"corner": SHUT, "market": {"sign": "21.50"}, "mill": {"sign": "19.80"}}, mark=["cakes"],
               notes=[["midl", "no pancakes", "danger"]]),
         ]},
        # ---- part 6: each call unable to fail
        {"part": 6, "title": "A closed shop becomes \"no answer\"",
         "chips": ["`call.handle(...)`", "A failure becomes no answer", "The lowest price: 19.80"],
         "show": SHOPS, "set": {"corner": SHUT},
         "code": {"title": "FanOutDemo with -Pargs=safe", "lines": [
             "safe(call) = call.handle((price, ex) ->",
             "  ex == null ? Optional.of(price)",
             "             : Optional.empty());",
             "",
             "  55 ms  corner fails",
             " 106 ms  market answers 21.50",
             " 310 ms  mill answers 19.80",
             " 315 ms  safe: result 19.80"]},
         "beats": [
             B("So each call gets its own handler. In the code, `handle` returns an `Optional` with the price, or an empty one.",
               "So each call gets its own handler. In the code, handle returns an optional with the price, or an empty one.",
               mark=["lucy"], line=[0, 1, 2]),
             B("A closed shop is not a failure now. It is only \"no answer\".",
               mark=["corner"], line=[2, 4], move=[["s1", "back", 0, "back"]], notes=[["left", "an empty Optional", "mint"]]),
             B("So `allOf` cannot fail. Lucy waits for all three, and she takes the lowest price: nineteen eighty, from the mill.",
               "So all of cannot fail. Lucy waits for all three, and she takes the lowest price: nineteen eighty, from the mill.",
               set={"corner": SHUT, "market": {"sign": "21.50"}, "mill": {"sign": "19.80"}}, mark=["mill"], line=[5, 6, 7],
               move=[["s2", "back", 0, "back"], ["s3", "back", 800, "back"]], notes=[["low", "safe: 19.80 at 315 ms", "mint"]]),
             B("But the result came only after three hundred fifteen milliseconds. Where does the time limit go?",
               set={"corner": SHUT, "market": {"sign": "21.50"}, "mill": {"sign": "19.80"}}, mark=["lucy"], line=[7]),
         ]},
        {"part": 6, "title": "A limit on each call, not one for all",
         "chips": ["`safe(f.orTimeout(200, ms))`", "21.50 at 217 ms", "One limit fails the request"],
         "show": SHOPS, "set": {"corner": SHUT},
         "code": {"title": "FanOutDemo, limit and onelimit", "lines": [
             "safe(f.orTimeout(200, MILLISECONDS))",
             "",
             "limit:",
             " 217 ms  limit: result 21.50",
             " 312 ms  mill answers 19.80",
             "onelimit:",
             " 208 ms  onelimit: failed with",
             "         TimeoutException"]},
         "beats": [
             B("Lucy puts a limit of two hundred milliseconds on each call, before the handler. The mill is too slow, so it becomes no answer.",
               set={"corner": SHUT, "mill": {"sign": "late", "bad": True}}, mark=["mill"], line=[0], move=[["s3", "kill", 0, "back"]]),
             B("The result came at two hundred seventeen milliseconds, with the price of the market: twenty-one fifty.",
               set={"corner": SHUT, "mill": {"sign": "late", "bad": True}, "market": {"sign": "21.50"}}, mark=["market"], line=[2, 3],
               move=[["s2", "back", 0, "back"]], notes=[["low", "limit: 21.50 at 217 ms", "mint"]]),
             B("One limit on the combined future is different. The request failed at two hundred eight milliseconds, and the price of the market was lost.",
               set={"corner": SHUT, "mill": {"sign": "late", "bad": True}, "market": {"sign": "21.50"}}, mark=["lucy"], line=[5, 6, 7],
               notes=[["right", "one limit: failed at 208 ms", "danger"]]),
             B("So the time limit belongs on each call. And a limit has a price: the mill had nineteen eighty, and its call ran on.",
               set={"corner": SHUT, "mill": {"sign": "late", "bad": True}, "market": {"sign": "21.50"}}, mark=["mill"], line=[4],
               notes=[["midl", "the mill had 19.80", "plain"]]),
         ]},
        {"part": 6, "title": "In the morning, table four has pancakes",
         "chips": ["Handle near the risk, take the cause", "A limit in the client and on each call", "`orTimeout` alone"],
         "show": SHOPS, "set": {"corner": SHUT, "mill": {"sign": "late", "bad": True}, "market": {"sign": "21.50"}},
         "beats": [
             B("George has his price, and in the morning, table four has pancakes.",
               set={"corner": SHUT, "mill": {"sign": "late", "bad": True}, "market": {"sign": "21.50"}, "cakes": {"plates": FULL}},
               mark=["cakes"], move=[["s4", "req", 0]]),
             B("The lab builds this pattern. `QuoteAggregator` asks each supplier, reports each skipped supplier with the real cause, and returns the lowest price.",
               "The lab builds this pattern. The quote aggregator asks each supplier, reports each skipped supplier with the real cause, and returns the lowest price.",
               set={"corner": SHUT, "mill": {"sign": "late", "bad": True}, "market": {"sign": "21.50"}, "cakes": {"plates": FULL}},
               mark=["lucy"], notes=[["left", "QuoteAggregator", "sand"]]),
             B("Put a handler near the risk, and take the cause first. Give each call a limit in the client, and a limit on its future.",
               set={"corner": SHUT, "mill": {"sign": "late", "bad": True}, "market": {"sign": "21.50"}, "cakes": {"plates": FULL}},
               mark=["lucy"], notes=[["right", "two limits on each call", "mint"]]),
             B("In your code, which `orTimeout` ends only the wait, and not the call?",
               "In your code, which or timeout ends only the wait, and not the call?",
               set={"corner": SHUT, "mill": {"sign": "late", "bad": True}, "market": {"sign": "21.50"}, "cakes": {"plates": FULL}},
               mark=["cakes"], notes=[["low", "orTimeout alone?", "sand"]]),
         ]},
    ],
}

# only about half of the steps keep a code panel
for i in (1, 7, 11):
    st = STORY["steps"][i]
    st.pop("code", None)
    for b in st["beats"]:
        b.pop("line", None)

out = ROOT / "content/story/exec-07.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
