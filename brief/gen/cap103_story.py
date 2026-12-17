#!/usr/bin/env python3
"""The story video of cap1-03, "Serve it with virtual threads": writes content/story/cap1-03.json
(rules: brief/STORY.md).

The plan:
- The place: a clinic near the harbour. A laboratory has twenty chairs, a pharmacy counter is at the right, and a
  clock on the wall shows the end time.
- The people: Lars (he needs a test and his pills, because his ship leaves today) and Eunice (she gives out the slips
  at the back).
- The stake: on a slow day of the laboratory, all people walk in at once, nobody moves, and Lars misses his ship.
- The steps of the idea: one virtual thread for each request and a written limit on each resource (part 1); one
  shared semaphore, a bulkhead (part 2); one deadline, a fallback and an interrupt (part 3); two checks at the same
  time, and the first no decides (part 4); no slow work under an account lock (part 5); ten thousand parked threads
  in one JSON dump (part 6).
- The first fix that fails: a slip for each person with no limit; a deadline with no interrupt (the people who gave
  up stay on their chairs); the answers in the order of the questions; the journal write inside the lock.
- The turn: twenty chairs for all, one end time on the card, an interrupt at the end time, the first answer decides,
  and the write before the key.
- The real thing: serveAll on newVirtualThreadPerTaskExecutor, the Bulkhead class, SafetyOutageDemoJava (12 and 20
  calls; 1,004 or 680 approved), FailFastDemoJava (568 ms and 12 ms), LockScopeDemoJava (421 ms and 23 ms), jcmd
  Thread.dump_to_file and jq (9,980 and 20).
- The cost or the limit: a time limit ends the wait and not the work; a check that never reads the interrupt runs on;
  Thread.print does not list virtual threads.
- The return: one telephone call later, Lars runs to his ship. In your code, look for a limit that nobody wrote down.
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


BASE = ["lars", "lab", "eunice", "shop"]

STORY = {
    "slug": "cap1-03", "lesson": "cap1-03", "section": 0,
    "title": "Twenty chairs and one end time: serve the ledger with virtual threads",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in " ".join(__doc__.split("The plan:")[1].split("\n  ")).strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric clinic: a laboratory with twenty chairs in the middle, Lars with a slip at the left, Eunice "
           "at the back, and a pharmacy counter at the right.",
    "legend": [["a patient", "req"], ["too late", "kill"], ["a look", "ping"], ["an answer", "back"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "lars": {"kind": "Person", "at": [-13, 0], "name": "Lars",
                 "opts": {"shirt": "green", "skin": "light", "hair": "#e0b050", "face": "right"}},
        "lab": {"kind": "ChairRoom", "at": [0, 0], "name": "Laboratory", "opts": {"tone": "green", "n": 12}},
        "eunice": {"kind": "Visitor", "at": [0, 13], "name": "Eunice", "tag": "over",
                   "opts": {"shirt": "violet", "skin": "deep", "hair": "#2a211b", "bun": True, "glasses": True, "face": "left"}},
        "shop": {"kind": "ServiceDesk", "at": [13, 0], "name": "Pharmacy",
                 "opts": {"sign": "pills", "shirt": "blue", "skin": "mid", "hair": "#8a8f99", "face": "left"}},
        "clock": {"kind": "AlarmClock", "at": [0, -13], "name": "End time", "opts": {}},
        "key": {"kind": "KeyRack", "at": [0, -13], "name": "One key", "opts": {"keys": ["*"]}},
        "list": {"kind": "NameList", "at": [0, -13], "name": "Long list", "opts": {"lines": 7}},
        # added for the deeper steps
        "book": {"kind": "Ledger", "at": [10, -4], "name": "Book", "opts": {"rows": 6}},
    },
    "links": {
        "ll": ["lars", "lab"], "el": ["eunice", "lab", {"variant": "dashed"}], "ls": ["lab", "shop"],
        "cl": ["clock", "lab", {"variant": "dashed"}], "kl": ["key", "lab", {"variant": "dashed"}],
        "nl": ["list", "lab", {"variant": "dashed"}],
        "bs": ["book", "shop", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: one virtual thread for each request
        {"part": 0, "title": "Lars must catch his ship today",
         "chips": ["A request that mostly waits", "A safety check: 20 ms or 2 s", "A slow day"],
         "show": BASE + ["clock"],
         "beats": [
             B("Lars needs a test and his pills at the clinic, because his ship leaves today. Eunice gives him a slip.",
               mark=["lars", "eunice"], move=[["el", "ping", 300]]),
             B("He waits for the laboratory, and then for the pharmacy. Most of his time here is a wait.",
               mark=["lab", "shop"], move=[["ll", "req", 0], ["ls", "req", 900]]),
             B("In the code, the clinic is the bank service, and Lars is one request for a transfer.",
               mark=["lars"], notes=[["low", "Lars is a request", "sand"]]),
             B("The laboratory is a safety service outside the bank. It says if a transfer looks like theft.",
               mark=["lab"]),
             B("It answers in twenty milliseconds on a normal day, and in two seconds on a bad day.",
               mark=["lab"], notes=[["left", "20 ms, or 2 s", "danger"]]),
             B("The pharmacy is a second check: the daily limit of the account. Then the ledger pool writes the journal.",
               mark=["shop"]),
         ]},
        {"part": 0, "title": "A slip for each person costs nothing",
         "chips": ["`newVirtualThreadPerTaskExecutor()`", "300 or 4,000 in progress", "No pool, so no limit"],
         "show": BASE + ["clock"],
         "code": {"title": "Service.java, serveAll", "lines": [
             "try (var perRequest = Executors",
             "      .newVirtualThreadPerTaskExecutor()) {",
             "  for (Transfer t : requests)",
             "    replies.add(",
             "        perRequest.submit(() -> handle(t)));",
             "  for (var f : replies) out.add(f.get());",
             "  return out;",
             "}   // close() waits for all"]},
         "beats": [
             B("How many requests are in progress? The arrival rate times the time of one request.",
               mark=["lab"]),
             B("At two thousand requests a second and one hundred fifty milliseconds each, three hundred are in progress. On the bad day, four thousand are.",
               mark=["lab"], set={"lab": {"n": 20}}, notes=[["left", "2,000/s × 0.15 s = 300", "plain"], ["left", "bad day: 4,000", "danger"]]),
             B("In the code, a slip is a virtual thread. Each request gets a new one, and no pool holds these threads.",
               mark=["eunice"], line=[0, 1, 4], notes=[["low", "a slip: a virtual thread", "sand"]]),
             B("A virtual thread is cheap, because it releases its carrier thread while it waits.",
               mark=["eunice"]),
             B("The loop collects the replies in the order of the requests, and close waits until each request has its reply.",
               mark=["lars"], line=[5, 7]),
         ]},
        {"part": 0, "title": "The old pool was a limit nobody wrote down",
         "chips": ["A semaphore, a pool, a deadline", "A limit on each resource", "4,000 calls at one moment"],
         "show": BASE + ["clock"],
         "beats": [
             B("In the old days, Eunice had few slips. Now she has one for each person, and on a slow day all of them walk into the laboratory.",
               mark=["eunice", "lab"], set={"lab": {"n": 20, "standing": 3}}, move=[["ll", "req", 0], ["ll", "req", 500]]),
             B("In the code, an old pool of two hundred threads also kept each service at two hundred callers. Nobody wrote that limit down.",
               mark=["lab"], notes=[["right", "4,000 calls at once", "danger"]]),
             B("So each scarce resource gets its own limit. The safety service gets one shared semaphore with twenty permits.",
               mark=["lab"], set={"lab": {"n": 20, "standing": 0}}, notes=[["left", "safety: 20 permits", "mint"]]),
             B("The ledger keeps its pool, with a bounded queue and a rejection rule. A full pool gives the reply busy.",
               mark=["shop"], notes=[["left", "safety: 20 permits", "mint"], ["left", "ledger: its pool", "mint"]]),
             B("And each request gets one deadline of three hundred milliseconds for its two checks.",
               mark=["clock"], notes=[["right", "deadline: 300 ms", "mint"]]),
         ]},
        # ---- part 1: a bulkhead
        {"part": 1, "title": "Twenty chairs for all, and the laboratory works",
         "chips": ["`Bulkhead.call(waitNanos, block)`", "`tryAcquire` before `try`", "A chair for each patient"],
         "show": BASE + ["clock"],
         "set": {"lab": {"n": 12}},
         "code": {"title": "Bulkhead.java", "lines": [
             "<T> T call(long waitNanos,",
             "           Callable<T> block) {",
             "  if (!inFlight.tryAcquire(waitNanos,",
             "                           NANOSECONDS))",
             "    throw new TimeoutException(",
             "        \"no permit in time\");",
             "  try { return block.call(); }",
             "  finally { inFlight.release(); } }"]},
         "beats": [
             B("The laboratory has twenty chairs. You have a test only when you sit, and when you stand up, the next one sits down.",
               mark=["lab"], move=[["ll", "req", 300]]),
             B("In the code, the chairs are one semaphore that all requests share. A limit on one slow service has the name bulkhead.",
               mark=["lab"], notes=[["low", "the chairs: a bulkhead", "sand"]]),
             B("tryAcquire waits for a permit, and not longer than the time that the caller gives.",
               voice="Try acquire waits for a permit, and not longer than the time that the caller gives.",
               mark=["lab"], line=[2, 3, 4, 5]),
             B("The call is before the try block, so a thread with no permit never gives one back.",
               mark=["lab"], line=[2]),
             B("Only the slow call holds the permit. The finally block gives it back after a result, an exception or an interrupt.",
               mark=["lab"], line=[6, 7]),
             B("Make one bulkhead for each service, and share it. If each patient brings his own chair, the limit is gone.",
               mark=["lab"], notes=[["right", "one bulkhead, shared", "mint"]]),
         ]},
        {"part": 1, "title": "On the bad day, never more than twenty",
         "chips": ["`SafetyOutageDemoJava`", "12 calls, then 20", "902 requests time out"],
         "show": BASE + ["clock"],
         "set": {"lab": {"n": 12}},
         "code": {"title": "Output of SafetyOutageDemoJava", "lines": [
             "safety service takes 20 ms:",
             "  {approved=1200}",
             "  most calls in flight: 12, slowest 32 ms",
             "safety service takes 2000 ms:",
             "  {let through=298, timed out=902}",
             "  most calls in flight: 20, slowest 309 ms"]},
         "beats": [
             B("How many permits? Twenty permits and calls of twenty milliseconds pass one thousand calls a second at most.",
               mark=["lab"], notes=[["left", "20 ÷ 0.02 s = 1,000/s", "plain"]]),
             B("A demo sends four hundred requests a second for three seconds, each on its own virtual thread.",
               mark=["lars"], move=[["ll", "req", 0], ["ll", "req", 400]]),
             B("On a normal day, twelve calls at most were in progress, and each request was approved.",
               mark=["lab"], line=[0, 1, 2], notes=[["right", "normal: 12 at most", "mint"]]),
             B("Make a guess: how many calls are in progress on the bad day?",
               mark=["lab"]),
             B("All chairs are taken, and not one person more gets in. The calls stopped at twenty in each run.",
               mark=["lab"], set={"lab": {"n": 20}}, line=[3, 5], notes=[["right", "bad day: 20, never more", "sand"]]),
             B("With no bulkhead, four hundred requests a second and a wait of three hundred milliseconds give one hundred twenty calls.",
               mark=["lab"], notes=[["left", "no bulkhead: 120 calls", "danger"]]),
             B("A request that gets no permit waits until its deadline. Then call throws a TimeoutException, and the request needs a rule.",
               voice="A request that gets no permit waits until its deadline. Then call throws a timeout exception, and the request needs a rule.",
               mark=["clock"], line=[4]),
         ]},
        # ---- part 2: deadline, fallback, interrupt
        {"part": 2, "title": "One end time on the card for all waits",
         "chips": ["`System.nanoTime() + BUDGET_NANOS`", "A fallback rule", "Two waits that add up"],
         "show": BASE + ["clock"],
         "set": {"lab": {"n": 20}},
         "code": {"title": "SafetyOutageDemoJava.java", "lines": [
             "long deadline = System.nanoTime()",
             "              + BUDGET_NANOS;   // 300 ms",
             "var call = perCall.submit(",
             "    () -> safetyCall(deadline));",
             "try { return call.get(deadline - now(),",
             "        NANOSECONDS) ? \"approved\" : ...;",
             "} catch (TimeoutException e) {",
             "  call.cancel(true); return fallback(c); }"]},
         "beats": [
             B("Eunice writes one end time on the card of Lars. It counts for all that he does here, so two waits never add up.",
               mark=["eunice", "clock"], move=[["cl", "ping", 300]]),
             B("In the code, the deadline is one number: the time now, plus the budget of three hundred milliseconds.",
               mark=["clock"], line=[0, 1], notes=[["right", "now + 300 ms", "sand"]]),
             B("Each wait in the request uses the time that is left.",
               mark=["clock"], line=[4, 5]),
             B("The bell rings, and there is no result. Now a business rule decides.",
               mark=["clock"], set={"clock": {"ringing": True}}, line=[6]),
             B("This bank lets a transfer of fifty or less go through, and tells a larger one to try again. The place of that line is a decision about risk.",
               mark=["lars"], line=[7], notes=[["left", "50.00 or less: let through", "plain"]]),
             B("On the bad day, the slowest reply took three hundred six to three hundred twenty milliseconds in three runs.",
               mark=["clock"], notes=[["left", "slowest: 306 to 320 ms", "mint"]]),
         ]},
        {"part": 2, "title": "People who gave up stay on their chairs",
         "chips": ["`call.cancel(true)`", "1,200 of 1,200 got a permit", "Chairs held for 2 seconds"],
         "show": BASE + ["clock"],
         "set": {"lab": {"n": 20}, "clock": {"ringing": True}},
         "beats": [
             B("But the people who gave up stay on their chairs. They block them, and the next ones stand.",
               mark=["lab"], set={"lab": {"red": 12, "standing": 3}}),
             B("In the code, a time limit ends the wait, and not the work. After get gives up, the call runs on and still holds a permit.",
               mark=["lab"], notes=[["low", "the wait ends, not the work", "sand"]]),
             B("So the request interrupts the call with cancel of true. The finally block of the bulkhead gives the permit back.",
               mark=["lab"], set={"lab": {"red": 0, "n": 8, "standing": 0}}, move=[["ll", "kill", 0, "back"]]),
             B("Does the interrupt matter? Make a guess: the safety service is slow only in the first second of a test.",
               mark=["clock"]),
             B("With the interrupt, all one thousand two hundred calls got a permit, and one thousand four requests were approved.",
               mark=["lab"], notes=[["right", "interrupt: 1,004 approved", "mint"]]),
             B("With no interrupt, only seven hundred eight got a permit, and six hundred eighty were approved.",
               mark=["lab"], set={"lab": {"red": 20}}, notes=[["left", "no interrupt: 680", "danger"]]),
             B("The abandoned calls held the twenty permits for two seconds, while the safety service was healthy again.",
               mark=["lab"]),
         ]},
        # ---- part 3: fan-out, fail fast
        {"part": 3, "title": "The pharmacy says no, and Lars hears nothing",
         "chips": ["`safety.get() && limits.get()`", "Two checks at the same time", "A no that waits 568 ms"],
         "show": BASE + ["clock"],
         "set": {"lab": {"n": 14}},
         "code": {"title": "Output of FailFastDemoJava", "lines": [
             "in order: get() the safety check,",
             "          then the limits check",
             "   539 ms  safety check answered",
             "   568 ms  verdict: declined",
             "fail fast: take results as they finish",
             "    12 ms  verdict: declined",
             "    13 ms  safety check interrupted"]},
         "beats": [
             B("Lars needs two answers, from the laboratory and from the pharmacy. He asks for the two at the same time.",
               mark=["lab", "shop"], move=[["ll", "req", 0], ["ls", "req", 400]]),
             B("Two checks that run together cost the time of the slower one, and not the sum. This form has the name fan-out.",
               mark=["lab", "shop"], notes=[["low", "fan-out", "sand"]]),
             B("The pharmacy says no at once: these pills are not for him. But he sits in front of the laboratory, and hears nothing.",
               mark=["shop", "lars"], set={"shop": {"bad": True, "sign": "no"}}),
             B("In the code, the trap is the order of the two get calls. The code waits for the safety check first.",
               mark=["lab"], line=[0, 1]),
             B("In a demo, the limits check said no after ten milliseconds. The client got the answer after five hundred sixty-eight.",
               mark=["shop"], line=[2, 3], notes=[["left", "in order: 568 ms", "danger"]]),
         ]},
        {"part": 3, "title": "The first no ends it, and the rest stops",
         "chips": ["`ExecutorCompletionService`", "The order of completion", "A check that never stops"],
         "show": BASE + ["clock"],
         "set": {"lab": {"n": 14}, "shop": {"bad": True, "sign": "no"}},
         "code": {"title": "FailFastDemoJava.java", "lines": [
             "var done = new ExecutorCompletionService",
             "    <Boolean>(perTask);",
             "done.submit(FailFastDemoJava::safetyCheck);",
             "done.submit(FailFastDemoJava::limitsCheck);",
             "for (int i = 0; i < 2; i++)",
             "  if (!done.take().get()) { no; break; }",
             "// finally:",
             "perTask.shutdownNow(); perTask.close();"]},
         "beats": [
             B("Why not listen to whoever speaks first? Then one no ends it, and Lars gets up from his chair.",
               mark=["lars"], move=[["ls", "back", 0, "back"]]),
             B("In the code, an ExecutorCompletionService gives each future when its task ends. So the loop sees the first no at once.",
               voice="In the code, an executor completion service gives each future when its task ends. So the loop sees the first no at once.",
               mark=["shop"], line=[0, 1, 4, 5]),
             B("Then shutdownNow interrupts the check that nobody needs. This is fail fast: stop all the work at the first failure.",
               voice="Then shutdown now interrupts the check that nobody needs. This is fail fast: stop all the work at the first failure.",
               mark=["lab"], line=[7], notes=[["right", "fail fast: 12 ms", "mint"]]),
             B("And close waits until that thread ends, so no thread lives longer than its request.",
               mark=["lab"], line=[7]),
             B("In three runs, the first form answered after more than five hundred sixty milliseconds, and fail fast after twelve to sixteen.",
               mark=["clock"]),
             B("One rule applies to each check: it must stop at an interrupt. A check that calculates and never tests the flag runs on, and close waits for it.",
               mark=["lab"], notes=[["low", "stop at an interrupt", "danger"]]),
         ]},
        # ---- part 4: no slow work under a lock
        {"part": 4, "title": "Each helper writes in the book with the key",
         "chips": ["The journal write in the lock", "1 carrier, 20 payments", "50 payments a second at most"],
         "show": BASE + ["key", "book"],
         "set": {"lab": {"n": 8}, "shop": {"sign": "pills", "bad": False}},
         "code": {"title": "Output of LockScopeDemoJava", "lines": [
             "JDK 25.0.5.0.3, 1 carrier thread",
             "journal inside synchronized",
             "  20 transfers in 442 ms, gap 15 ms",
             "journal inside ReentrantLock",
             "  20 transfers in 421 ms, gap 15 ms",
             "journal first, then the lock",
             "  20 transfers in  23 ms, gap 15 ms"]},
         "beats": [
             B("Other pills are right for Lars, and they are behind one door with one key.",
               mark=["key", "shop"], move=[["kl", "back", 0]]),
             B("Each helper takes the key, and then writes in the book. The others stand in a line and look at the pen.",
               mark=["book"], set={"key": {"keys": [""]}}, move=[["bs", "req", 0]]),
             B("In the code, the key is an account lock, and the book is the journal. The write takes twenty milliseconds.",
               mark=["key", "book"], notes=[["low", "key: lock, book: journal", "sand"]]),
             B("A demo runs twenty payments into one busy shop, with one carrier thread. A ticker wants to wake every ten milliseconds.",
               mark=["shop"], line=[0]),
             B("The gap of the ticker was fifteen milliseconds in each row. So on JDK twenty-five, no row pinned the carrier.",
               mark=["key"], line=[2, 4, 6]),
             B("On JDK twenty-one, the same class gave a gap of more than five hundred milliseconds in the synchronized row. JEP four hundred ninety-one fixed this in JDK twenty-four.",
               mark=["key"], line=[1], notes=[["left", "JDK 21: gap 511 to 549 ms", "danger"]]),
             B("But the two rows with the write in the lock took more than four hundred milliseconds, with each kind of lock.",
               mark=["book"], line=[2, 4], notes=[["right", "write in the lock: 421 ms", "danger"]]),
             B("Twenty payments wait in a line for one lock, and each one holds it for twenty milliseconds. Such a lock passes fifty payments a second at most.",
               mark=["key"]),
         ]},
        {"part": 4, "title": "Write first, then take the key for one move",
         "chips": ["The journal before the lock", "The lock for one addition", "Any wait in the lock"],
         "show": BASE + ["key", "book"],
         "set": {"lab": {"n": 8}},
         
         "beats": [
             B("So all helpers write first, at the same time. Then each one takes the key, reaches in, and hangs it back.",
               mark=["key", "book"], set={"key": {"keys": ["*"]}}, move=[["bs", "req", 0], ["kl", "back", 700]]),
             B("In the code, the journal write comes first, with no lock. The lock covers one addition.",
               mark=["key"]),
             B("The twenty payments took twenty-three milliseconds.",
               mark=["shop"], notes=[["right", "write first: 23 ms", "mint"]]),
             B("The rule: in an account lock, read and write the accounts, and do nothing else. This is true for each kind of lock, and also for virtual threads.",
               mark=["key"], notes=[["low", "only accounts in the lock", "sand"]]),
             B("To check a service that runs, record the JFR event VirtualThreadPinned.",
               voice="To check a service that runs, record the JFR event, virtual thread pinned.",
               mark=["key"]),
         ]},
        # ---- part 5: the JSON dump
        {"part": 5, "title": "Ten thousand slips, and the old list shows none",
         "chips": ["`jcmd <pid> Thread.dump_to_file`", "33 threads, no request", "A dump that misses them"],
         "show": BASE + ["list"],
         "set": {"lab": {"n": 20}},
         "code": {"title": "One entry of the JSON dump", "lines": [
             "\"virtual\": true,",
             "\"name\": \"request-0\",",
             "\"state\": \"WAITING\",",
             "\"parkBlocker\": { \"object\":",
             "  \"...CountDownLatch$Sync@3a8d3dff\" },",
             "\"stack\": [ \"...VirtualThread.park(...)\",",
             "  \"...ParkedRequestsDemoJava.handle(",
             "     ParkedRequestsDemoJava.java:23)\" ..."]},
         "beats": [
             B("Then nothing moves any more. Ten thousand people have a slip, and all of them wait.",
               mark=["lab", "eunice"]),
             B("In the code, a demo parks ten thousand requests on virtual threads, with the names request zero and up.",
               mark=["eunice"]),
             B("The command Thread dot print listed thirty-three threads, and no request: main, twelve carrier threads and threads of the JVM. It does not list virtual threads.",
               voice="The command Thread dot print listed thirty-three threads, and no request: main, twelve carrier threads and threads of the Java Virtual Machine. It does not list virtual threads.",
               mark=["list"], notes=[["left", "Thread.print: 33 threads", "danger"]]),
             B("The command for virtual threads is Thread dot dump to file, with the format JSON. It writes one entry for each thread.",
               mark=["list"], move=[["nl", "ping", 0]]),
             B("The entry says that the thread is virtual, that it waits, and which object it waits for.",
               mark=["list"], line=[0, 1, 2, 3, 4]),
             B("The stack has the newest call first. Lower down is the first line of your code.",
               mark=["list"], line=[5, 6, 7]),
         ]},
        {"part": 5, "title": "One question for each name, and three lines answer",
         "chips": ["`jq` groups the stacks", "9,980 wait for a permit", "14.9 MB that nobody reads"],
         "show": BASE + ["list"],
         "set": {"lab": {"n": 20}},
         "code": {"title": "Output of the two jq commands", "lines": [
             "10000 ...ThreadPerTaskExecutor@77a636e9",
             "   12 ForkJoinPool-1/...Container",
             "",
             "9980 ...Semaphore.acquire <-",
             "       ...handle(...java:21)",
             "  20 ...CountDownLatch.await <-",
             "       ...handle(...java:23)",
             "   1 ...Thread.sleep <- ...main(...)"]},
         "beats": [
             B("Eunice asks one question for each name: what do you wait for?",
               mark=["eunice", "list"], set={"list": {"lines": 3}}),
             B("In the code, the dump puts the threads into containers, such as your executor.",
               mark=["list"], line=[0, 1]),
             B("The ten thousand requests are in the container of the executor, and the twelve carrier threads are in the fork join pool.",
               mark=["list"], line=[0, 1]),
             B("A second command finds the first frame of your code in each stack, and counts the stacks for each wait.",
               mark=["list"], line=[3, 5]),
             B("Nine thousand nine hundred eighty requests wait for a permit, twenty are in the safety call, and main sleeps.",
               mark=["lab"], set={"list": {"lines": 3, "hot": 1}}, line=[3, 4, 5, 6, 7],
               notes=[["left", "9,980 wait for a permit", "plain"], ["right", "20 in the safety call", "danger"]]),
             B("So the bulkhead works, and the safety service is the fault. The file had fourteen point nine megabytes, and the two commands made it three lines.",
               mark=["lab"]),
         ]},
        # ---- the return
        {"part": 5, "title": "Lars runs to his ship",
         "chips": ["A virtual thread for each request", "A bulkhead and one deadline", "A limit nobody wrote down"],
         "show": BASE + ["clock"],
         "set": {"lab": {"n": 5}, "clock": {"ringing": False}},
         "beats": [
             B("One telephone call to the laboratory later, the chairs empty, and Lars runs to his ship.",
               mark=["lars"], move=[["ll", "back", 0, "back"]]),
             B("A slip for each person, twenty chairs for all, one end time on each card, and the first no ends it.",
               mark=["lab", "clock"]),
             B("In the code: a virtual thread for each request, and one shared semaphore for each slow service. One deadline with an interrupt, and no wait in a lock.",
               mark=["eunice"]),
             B("In your code, look for each limit that nobody wrote down.",
               mark=["lab"], notes=[["low", "which limit is not written?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/cap1-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
