#!/usr/bin/env python3
"""The story video of vt-02, "How virtual threads work: carriers and continuations": writes content/story/vt-02.json
(rules: brief/STORY.md).

The plan:
- The place: your hair salon, on a full Saturday. Stella wants red hair before the wedding of her sister this evening.
- The people: Tess and Nadia (the two hairdressers) and Stella (a customer).
- The stake: when Tess comes back to Stella, she does not know where she stopped, washes the hair again, and the
  colour runs out; Stella can miss the wedding.
- The steps of the idea: a continuation keeps the line and the frames, and run() goes on after yield(); a carrier
  mounts and unmounts virtual threads; a virtual thread wakes on any carrier, and its code cannot tell; it lets go of
  its carrier only at a blocking call of the JDK, not in a loop that calculates; the saved frames are a small object on
  the heap (the five parts of the lesson, in order).
- The first fix that fails: Tess stands next to Stella while the colour soaks (a platform thread that waits); then
  Stella tells only Tess what she wants (a value in the ThreadLocal of the carrier).
- The turn: a card for each customer with a mark on the line where the work stopped: a continuation, which any free
  hairdresser can read.
- The real thing: Continuation.run() and yield() in ContinuationDemo, the output of CarrierDemo, LetGoDemo and
  StackOnHeapDemo, the rules of JEP 444, and the jcmd command, in code panels.
- The cost or the limit: no time slicing, so a loop keeps its carrier; a file read also keeps it; the size of a card
  follows the depth of the stack.
- The return: Tess takes the card of Stella, cuts the hair short as the card says, and Stella leaves in time. In your
  code, look for each loop that never stops to wait, and for code that depends on its carrier.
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


SALON = ["tess", "stella", "nadia", "card", "next"]

STORY = {
    "slug": "vt-02", "lesson": "vt-02", "section": 0,
    "title": "A card for each customer: how a virtual thread leaves its carrier and comes back",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric hair salon. A customer sits in front of a mirror in the middle, with a hairdresser at each side. A card with three lines stands behind her.",
    "legend": [["work on a customer", "req"], ["a card", "write"], ["a clock that rings", "ping"]],
    "view": {"wide": [-350, -200, 700, 430], "phone": [-170, -214, 340, 444]},
    "slots": {"left": {"wide": [-196, -180], "phone": [0, -196]}, "right": {"wide": [196, -180], "phone": [0, -165]},
              "low": {"wide": [0, 208], "phone": [0, 212]}},
    "things": {
        "tess": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Tess", "opts": {"shirt": "green", "skin": "light", "hair": "#d9a441", "bun": True, "face": "right"}},
        "stella": {"kind": "SalonChair", "at": [0, 0], "phone": [0, 0], "name": "Stella"},
        "nadia": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Nadia", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "card": {"kind": "RideCard", "at": [0, 13], "phone": [0, 8], "name": "Stella's card", "tag": "over", "opts": {"name": "Stella", "done": 1}},
        "next": {"kind": "SalonChair", "at": [0, -11], "phone": [0, -8], "name": "Next customer", "opts": {"skin": "deep", "hair": "#3b2a20", "cape": {"top": "#f7e3ea", "side": "#e9b3c6"}}},
        "clock": {"kind": "AlarmClock", "at": [0, 13], "phone": [0, 8], "name": "The wedding", "tag": "over"},
        "nadia4": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Nadia", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "braid": {"kind": "SalonChair", "at": [-13, 0], "phone": [-8, 0], "name": "Long braid", "opts": {"state": "braid", "skin": "deep", "hair": "#3b2a20", "cape": {"top": "#f7e3ea", "side": "#e9b3c6"}}},
        "stella4": {"kind": "SalonChair", "at": [12, 0], "phone": [8, 0], "name": "Stella", "opts": {"state": "soak"}},
        "cabinet": {"kind": "Cabinet", "at": [0, -13], "phone": [0, -8], "name": "Cards", "opts": {"open": 1}},
        # added for the deeper steps
        "third": {"kind": "SalonChair", "at": [0, 12], "name": "Third customer", "opts": {"skin": "mid", "hair": "#5a3a24", "cape": {"top": "#dbe8f5", "side": "#a9c2dd"}}},
    },
    "links": {
        "ts": ["tess", "stella"], "ns": ["nadia", "stella"], "cs": ["card", "stella", {"variant": "dashed"}],
        "nb": ["nadia4", "braid"], "n4": ["nadia4", "stella4", {"variant": "dashed"}], "c4": ["card", "nadia4", {"variant": "dashed"}],
        "xs": ["cabinet", "stella", {"variant": "dashed"}],
        "tn": ["tess", "next"], "nn": ["nadia", "next"], "t3": ["tess", "third"], "n3": ["nadia", "third"],
    },
    "steps": [
        # ---- part 0: a Thread and a continuation
        {"part": 0, "title": "Tess comes back, and she starts again",
         "chips": ["A task that stops in the middle", "The place is lost", "The work runs twice"],
         "show": ["tess", "stella", "nadia", "next", "clock"],
         "beats": [
             B("It is a full Saturday in your hair salon. The sister of Stella marries this evening, and Stella wants red hair.",
               mark=["stella"], notes=[["right", "the wedding: this evening", "plain"]]),
             B("Tess puts the colour on, and now it must soak. So Tess helps the next customer.",
               mark=["tess"], set={"stella": {"state": "soak"}}, move=[["ts", "req", 0], ["tn", "req", 1600]]),
             B("When she comes back, she does not know where she stopped. She washes the hair again, and the colour runs out.",
               mark=["stella"], set={"stella": {"state": "plain"}}, move=[["ts", "kill", 0]], notes=[["low", "the work starts again", "danger"]]),
             B("How can a hairdresser leave a customer in the middle, and later go on from the same step?",
               mark=["tess"]),
         ]},
        {"part": 0, "title": "A card keeps the line and the values",
         "chips": ["`jdk.internal.vm.Continuation`", "`run()` and `yield()`", "An internal class"],
         "show": ["tess", "stella", "nadia", "next"],
         "code": {"title": "ContinuationDemo.java", "lines": [
             "Continuation checkout =",
             "    new Continuation(scope, () -> {",
             "  int items = 3;",
             "  println(\"reserved \" + items);",
             "  Continuation.yield(scope);  // stop",
             "  println(\"charged for \" + items);",
             "});",
             "checkout.run();  checkout.run();"]},
         "beats": [
             B("So you give each customer a card. It has one line for each step, and a mark where the work stopped.",
               add=["card"], mark=["card"], set={"stella": {"state": "soak"}}, move=[["cs", "write", 0]],
               notes=[["right", "a card for each customer", "plain"]]),
             B("A method that stops in the middle must keep two things: the line where it is, and its local variables.",
               mark=["card"]),
             B("Each method call that did not return yet has a frame with these two things. The frames of a thread make its stack.",
               mark=["card"], line=[2], notes=[["left", "a frame: line + variables", "sand"]]),
             B("In the code, the card is a continuation: a task with its frames, which can stop and go on later.",
               mark=["card"], line=[0, 1], notes=[["right", "the card: a continuation", "sand"]]),
             B("The JDK has an internal class for it. `run()` starts the task, or goes on at the line where it stopped.",
               "The JDK has an internal class for it. Run starts the task, or goes on at the line where it stopped.",
               mark=["card"], line=[7]),
             B("`yield()`, inside the task, stops the task and returns to the caller of `run()`. The frames stay.",
               "Yield, inside the task, stops the task and returns to the caller of run. The frames stay.",
               mark=["card"], line=[4]),
         ]},
        {"part": 0, "title": "The second run goes on after the yield",
         "chips": ["`ContinuationDemo`", "`items` is still 3", "Not for a normal build"],
         "show": SALON, "set": {"stella": {"state": "soak"}},
         "code": {"title": "Output of ContinuationDemo", "lines": [
             "main: first run()",
             "  task: reserved 3 items, on main",
             "main: run() returned, done = false",
             "main: second run()",
             "  task: charged for 3 items, on main",
             "main: run() returned, done = true"]},
         "beats": [
             B("Make a guess: after the yield, the second `run()` starts the task again, or goes on?",
               "Make a guess: after the yield, the second run starts the task again, or goes on?",
               mark=["card"], line=[3]),
             B("It goes on after the yield, and the variable `items` is still three. JDK twenty-one and twenty-five printed the same lines.",
               "It goes on after the yield, and the variable items is still three. JDK twenty-one and twenty-five printed the same lines.",
               mark=["card"], line=[4, 5], notes=[["low", "second run(): items is still 3", "mint"]]),
             B("A virtual thread is a normal `Thread` object that holds such a continuation.",
               "A virtual thread is a normal thread object that holds such a continuation.",
               mark=["stella"], notes=[["left", "a customer: a virtual thread", "sand"]]),
             B("When your task comes to a blocking call, the JDK calls `yield()` for you.",
               "When your task comes to a blocking call, the JDK calls yield for you.",
               mark=["card"]),
             B("Your own code cannot use the class in a normal build. Java does not export its package, and it can change in each release.",
               mark=["card"]),
             B("For your code, a virtual thread is a thread. On the test Mac, `isVirtual()` and `isDaemon()` returned true.",
               "For your code, a virtual thread is a thread. On the test Mac, is virtual and is daemon returned true.",
               mark=["stella"]),
         ]},
        # ---- part 1: carriers
        {"part": 1, "title": "When the colour soaks, the hairdresser takes another card",
         "chips": ["A carrier", "Mount and unmount", "A hand that only waits"],
         "show": SALON, "set": {"stella": {"state": "soak"}},
         "beats": [
             B("You have two hairdressers and many customers. The rule is short: when a colour soaks, put the card down and take another.",
               mark=["tess", "nadia"], move=[["tn", "req", 0]]),
             B("So nobody stands next to Stella now. Her hair gets red, and that needs no hands.",
               mark=["stella"]),
             B("In the code, a hairdresser is a carrier: a platform thread that runs virtual threads, one at a time.",
               mark=["tess", "nadia"], notes=[["left", "a hairdresser: a carrier", "sand"]]),
             B("To mount a virtual thread is to run its continuation on the carrier. Its frames are then on the stack of the carrier.",
               mark=["tess"], move=[["ts", "req", 0]], notes=[["right", "mount", "plain"]]),
             B("To unmount is the opposite. At a blocking call, the continuation yields, the JDK copies the frames to the heap, and the carrier is free.",
               "To unmount is the opposite. At a blocking call, the continuation yields, the JDK copies the frames to the heap, and the carrier is free.",
               mark=["card"], move=[["cs", "write", 0]], notes=[["right", "unmount: the carrier is free", "mint"]]),
             B("The scheduler of the JDK is a `ForkJoinPool` only for virtual threads. By default, it has one carrier for each core.",
               "The scheduler of the JDK is a fork join pool only for virtual threads. By default, it has one carrier for each core.",
               mark=["tess", "nadia"], notes=[["low", "one carrier for each core", "plain"]]),
             B("It runs the ready virtual threads first in, first out.",
               mark=["card"]),
         ]},
        {"part": 1, "title": "Two hairdressers serve three customers",
         "chips": ["`sleep(50)`", "Two carriers, three virtual threads", "No thread waits for the sleep"],
         "show": ["tess", "stella", "nadia", "next", "third"],
         "code": {"title": "Two carriers, three virtual threads", "lines": [
             "1. C1 mounts VT1, C2 mounts VT2",
             "2. VT1 calls sleep(50): it unmounts",
             "3. VT3 arrives: C1 mounts it",
             "4. VT2 ends, and C2 is free;",
             "   the 50 ms of VT1 end",
             "5. C2 mounts VT1, and VT1 goes on",
             "   after its sleep"]},
         "beats": [
             B("Follow two carriers and three virtual threads. Tess takes Stella, and Nadia takes the next customer.",
               mark=["tess", "nadia"], line=[0], move=[["ts", "req", 0], ["nn", "req", 0]]),
             B("The colour of Stella soaks. In the code, she calls sleep for fifty milliseconds, and she unmounts.",
               mark=["stella"], line=[1], set={"stella": {"state": "soak"}}),
             B("A third customer arrives, and Tess takes her while Stella waits.",
               mark=["third"], line=[2], move=[["t3", "req", 0]]),
             B("Nadia ends with her customer, so Nadia is free. The fifty milliseconds of Stella end, and Stella is ready again.",
               mark=["nadia"], line=[3, 4]),
             B("Nadia takes Stella, and goes on after the sleep.",
               mark=["nadia", "stella"], line=[5, 6], move=[["ns", "req", 0]]),
             B("No thread of the operating system waited for Stella. Two thousand sleeps of one hundred milliseconds took about one hundred twenty milliseconds.",
               mark=["stella"], notes=[["low", "2,000 sleeps: 118 to 124 ms", "mint"]]),
         ]},
        {"part": 1, "title": "Eight customers wait at the same time",
         "chips": ["`CarrierDemo`", "8 sleeps of 50 ms: 74 ms", "A sleep that holds a carrier"],
         "show": SALON, "set": {"stella": {"state": "soak"}},
         "code": {"title": "Output of CarrierDemo (cut down)", "lines": [
             "before: VirtualThread[#23,checkout-0]",
             "  /runnable@ForkJoinPool-1-worker-1",
             "after:  VirtualThread[#23,checkout-0]",
             "  /runnable@ForkJoinPool-1-worker-6",
             "",
             "8 virtual threads on 8 carriers,",
             "all finished after 74 ms"]},
         "beats": [
             B("`CarrierDemo` starts eight virtual threads. Each one prints the current thread, sleeps fifty milliseconds, and prints it again.",
               "Carrier demo starts eight virtual threads. Each one prints the current thread, sleeps fifty milliseconds, and prints it again.",
               mark=["stella"], line=[0, 2]),
             B("The text of a virtual thread names its carrier after the at sign.",
               mark=["tess"], line=[1, 3], notes=[["right", "the carrier: after @", "plain"]]),
             B("Make a guess: eight sleeps of fifty milliseconds. How long does the run take?",
               mark=["card"]),
             B("Seventy-four milliseconds. The sleeps overlapped, because a virtual thread that sleeps holds no carrier.",
               mark=["card"], line=[5, 6], notes=[["low", "8 sleeps of 50 ms: 74 ms", "mint"]]),
             B("With twenty-four virtual threads, three runs used twelve carriers: one for each core.",
               mark=["tess", "nadia"], notes=[["left", "24 virtual, 12 carriers", "plain"]]),
         ]},
        # ---- part 2: any carrier
        {"part": 2, "title": "Nadia goes on where Tess stopped",
         "chips": ["`Thread.currentThread()`", "A new carrier after the sleep", "Code that needs one carrier"],
         "show": SALON, "set": {"stella": {"state": "soak"}},
         "code": {"title": "Output of CarrierDemo (cut down)", "lines": [
             "checkout-0: before @worker-1",
             "            after  @worker-6",
             "checkout-6: before @worker-7",
             "            after  @worker-7",
             "",
             "runs 1, 2, 3: 7, 5 and 8 of 8 moved"]},
         "beats": [
             B("The clock of Stella rings. Tess is busy, so Nadia comes.",
               mark=["nadia"], move=[["cs", "ping", 0]]),
             B("Nadia reads the card, finds the mark, and goes on from that line.",
               mark=["nadia"], set={"card": {"done": 2}}, move=[["cs", "write", 0], ["ns", "req", 1400]]),
             B("Stella has her eyes shut, and she feels no change. It is the same chair and the same card.",
               mark=["stella"]),
             B("In the demo, checkout zero slept on worker one and woke on worker six. Only one thread of eight came back to its carrier.",
               mark=["card"], line=[0, 1, 2, 3], notes=[["left", "worker-1, then worker-6", "plain"]]),
             B("In the next two runs, five and then eight of the eight threads moved. Nothing told them.",
               mark=["card"], line=[5]),
             B("When the sleep ends, the virtual thread goes back to the queue. The carrier that is free at that time mounts it.",
               mark=["nadia"]),
         ]},
        {"part": 2, "title": "Nadia does not know what Stella told Tess",
         "chips": ["`currentThread()`, `ThreadLocal`", "The carrier is hidden", "Values on the carrier"],
         "show": SALON, "set": {"stella": {"state": "soak"}, "card": {"done": 2}},
         "code": {"title": "Two thread dumps", "lines": [
             "jcmd <pid> Thread.print",
             "  the carriers, and none of",
             "  100 virtual threads",
             "",
             "jcmd <pid> Thread.dump_to_file",
             "  -format=json <file>",
             "  all 100 virtual threads"]},
         "beats": [
             B("But Stella told Tess, and only Tess, that she wants it short. Nadia does not know that.",
               mark=["tess"], move=[["ts", "ping", 0, "back"]], notes=[["right", "only Tess knows", "danger"]]),
             B("In the code, the JDK hides the carrier. `Thread.currentThread()` returns the virtual thread, before and after the sleep.",
               "In the code, the JDK hides the carrier. Thread dot current thread returns the virtual thread, before and after the sleep.",
               mark=["stella"]),
             B("A `ThreadLocal` is a variable with one value for each thread. The values of the carrier are not available to the virtual thread.",
               "A thread local is a variable with one value for each thread. The values of the carrier are not available to the virtual thread.",
               mark=["nadia"], notes=[["low", "no ThreadLocal of the carrier", "plain"]]),
             B("So write on the card what must stay. And use the carrier in the text of a thread only when you debug.",
               mark=["card"], move=[["cs", "write", 0, "back"]]),
             B("Does a move cost time? With one carrier, no thread can move, and the times were the same as with twelve.",
               mark=["tess", "nadia"], notes=[["left", "1 carrier: 72 to 82 ms", "plain"]]),
             B("A thread dump hides virtual threads too. The plain `Thread.print` listed none of one hundred virtual threads.",
               "A thread dump hides virtual threads too. The plain thread dot print listed none of one hundred virtual threads.",
               mark=["card"], line=[0, 1, 2]),
             B("The JSON dump to a file listed all one hundred.",
               "The J S O N dump to a file listed all one hundred.",
               mark=["card"], line=[4, 5, 6]),
         ]},
        # ---- part 3: where a virtual thread lets go
        {"part": 3, "title": "The long braid keeps Nadia, and the clock rings",
         "chips": ["`LetGoDemo` with one carrier", "B waits 175 ms", "No time slicing"],
         "show": ["braid", "stella4", "nadia4", "card"], "set": {"card": {"done": 2}},
         "code": {"title": "Output of LetGoDemo", "lines": [
             "Thread.sleep           B after   2 ms",
             "BlockingQueue.poll     B after   0 ms",
             "sleep in synchronized  B after   0 ms",
             "socket read            B after   0 ms",
             "loop that calculates   B after 175 ms"]},
         "beats": [
             B("At four o'clock, Tess eats her lunch, so Nadia is alone. A customer asks for a very long braid.",
               mark=["braid"], move=[["nb", "req", 0]]),
             B("A braid has no pause, so the hands of Nadia are always busy.",
               mark=["nadia4"], move=[["nb", "req", 0]]),
             B("The clock of Stella rings, and nobody comes. The salon has no rule that takes Nadia from a braid.",
               mark=["stella4"], move=[["n4", "ping", 0, "back"]], notes=[["right", "nobody comes", "danger"]]),
             B("`LetGoDemo` gives the scheduler one carrier. Thread A waits two hundred milliseconds, and thread B starts twenty milliseconds later.",
               "Let go demo gives the scheduler one carrier. Thread A waits two hundred milliseconds, and thread B starts twenty milliseconds later.",
               mark=["nadia4"], line=[0, 1, 2, 3, 4]),
             B("When A waits in a loop that calculates, B gets the carrier after one hundred seventy to one hundred seventy-six milliseconds.",
               mark=["braid"], line=[4], notes=[["low", "a loop: B waits 175 ms", "danger"]]),
             B("Virtual threads have no time slicing. The scheduler never takes a carrier from a thread that calculates.",
               mark=["braid"], line=[4]),
         ]},
        {"part": 3, "title": "A sleep, a queue, a lock or a socket frees the hands",
         "chips": ["`VirtualThread.parkNanos`", "Unmount at a blocking call", "A file read keeps the carrier"],
         "show": ["braid", "stella4", "nadia4", "card"], "set": {"card": {"done": 2}},
         "code": {"title": "Output of LetGoDemo", "lines": [
             "Thread.sleep           B after   2 ms",
             "BlockingQueue.poll     B after   0 ms",
             "sleep in synchronized  B after   0 ms",
             "socket read            B after   0 ms",
             "loop that calculates   B after 175 ms"]},
         "beats": [
             B("A sleep, a queue or a socket read is different. There, B got the carrier after zero to two milliseconds.",
               mark=["nadia4"], line=[0, 1, 3], notes=[["right", "0 to 2 ms", "mint"]]),
             B("The JDK team changed the blocking methods of the class library. Each one tests if the current thread is virtual.",
               "The JDK team changed the blocking methods of the class library. Each one tests if the current thread is virtual.",
               mark=["nadia4"]),
             B("If it is, the method yields the continuation, and no thread of the operating system blocks. Below `sleep`, `parkNanos` does this.",
               "If it is, the method yields the continuation, and no thread of the operating system blocks. Below sleep, park nanos does this.",
               mark=["card"], line=[0]),
             B("A `ReentrantLock` and a `Semaphore` also let go. A sleep in a `synchronized` block lets go on JDK twenty-five.",
               "A reentrant lock and a semaphore also let go. A sleep in a synchronized block lets go on JDK twenty-five.",
               mark=["nadia4"], line=[2]),
             B("On JDK twenty-one, B waited one hundred eighty-one milliseconds there. The virtual thread was pinned: it kept its carrier during the wait.",
               "On JDK twenty-one, B waited one hundred eighty-one milliseconds there. The virtual thread was pinned: it kept its carrier during the wait.",
               mark=["stella4"], line=[2], notes=[["low", "JDK 21: pinned, 181 ms", "danger"]]),
             B("A file read also keeps the carrier. So Nadia stops after each part of the braid.",
               mark=["nadia4"]),
             B("And where are all the cards that wait?",
               mark=["card"]),
         ]},
        # ---- part 4: the saved stack
        {"part": 4, "title": "The cards wait in a cabinet",
         "chips": ["`jdk.internal.vm.StackChunk`", "Frames copied to the heap", "A full stack for each platform thread"],
         "show": ["tess", "stella", "nadia", "card", "cabinet"], "set": {"stella": {"state": "soak"}, "card": {"done": 2}},
         "beats": [
             B("They are in a cabinet at the wall. A card is small, so the cabinet holds thousands of them.",
               mark=["cabinet"], move=[["xs", "write", 0]], notes=[["right", "thousands of cards", "plain"]]),
             B("In the code, the cabinet is the heap, and the lines of a card are the frames of the stack.",
               mark=["cabinet"], notes=[["left", "the cabinet: the heap", "sand"]]),
             B("When a virtual thread unmounts, the JDK copies its frames into a stack chunk. That is an object of the class `StackChunk`.",
               "When a virtual thread unmounts, the JDK copies its frames into a stack chunk. That is an object of the class stack chunk.",
               mark=["card"], move=[["xs", "write", 0, "back"]]),
             B("The garbage collector manages it as it manages each object. When the thread mounts again, the JDK copies frames back.",
               "The garbage collector manages it as it manages each object. When the thread mounts again, the JDK copies frames back.",
               mark=["cabinet"]),
             B("A hairdresser needs a room of her own for the full day. A platform thread reserves its full stack at the start: two megabytes.",
               mark=["tess"], notes=[["low", "platform thread: 2 MB", "danger"]]),
         ]},
        {"part": 4, "title": "A card grows with its lines",
         "chips": ["`StackOnHeapDemo`", "Depth 1 or depth 200", "A rough measure"],
         "show": ["tess", "stella", "nadia", "card", "cabinet"], "set": {"stella": {"state": "soak"}, "card": {"done": 2}},
         "code": {"title": "Output of StackOnHeapDemo (cut down)", "lines": [
             "10,000 parked virtual threads:",
             "depth   1: about  21 MB of heap",
             "           (2,293 bytes each)",
             "depth 200: about 120 MB of heap",
             "           (12,635 bytes each)",
             "",
             "histogram: StackChunk  1,592 bytes",
             "           VirtualThread  168 bytes"]},
         "beats": [
             B("`StackOnHeapDemo` parks ten thousand virtual threads, each at a chosen depth of method calls, and reads the used heap.",
               "Stack on heap demo parks ten thousand virtual threads, each at a chosen depth of method calls, and reads the used heap.",
               mark=["cabinet"], line=[0]),
             B("Make a guess: two hundred times the depth costs how many times the memory?",
               mark=["card"]),
             B("About three to six times. At depth one, a thread used about two thousand two hundred bytes.",
               mark=["card"], line=[1, 2, 3, 4], notes=[["left", "depth 1: about 2,200 bytes", "plain"]]),
             B("Each thread that waits has a fixed part: the thread object, and the frames of the JDK methods that wait.",
               "Each thread that waits has a fixed part: the thread object, and the frames of the JDK methods that wait.",
               mark=["card"], line=[6, 7]),
             B("At depth one thousand, one virtual thread that waits used about nineteen kilobytes. That is about one percent of two megabytes.",
               mark=["cabinet"], notes=[["right", "depth 1,000: about 19 KB", "mint"]]),
             B("The demo reads the heap after `System.gc()`. That measure is rough, and your numbers can be different.",
               "The demo reads the heap after system dot g c. That measure is rough, and your numbers can be different.",
               mark=["cabinet"]),
         ]},
        {"part": 4, "title": "Stella leaves for the wedding in time",
         "chips": ["A continuation on a carrier", "Unmount at a blocking call", "Loops that never wait"],
         "show": ["tess", "stella", "nadia", "card", "cabinet"], "set": {"stella": {"state": "soak"}, "card": {"done": 2}},
         "beats": [
             B("Then Tess takes the card of Stella, and cuts the hair short, as the card says.",
               mark=["tess"], set={"stella": {"state": "done"}, "card": {"done": 3}}, move=[["cs", "write", 0], ["ts", "req", 1400]]),
             B("Stella leaves for the wedding in time, with red hair.",
               mark=["stella"], notes=[["right", "in time", "mint"]]),
             B("A virtual thread is a thread with a continuation. It leaves its carrier at a blocking call, and any free carrier takes it back.",
               mark=["card"]),
             B("In your code, look for each loop that never stops to wait, and for code that depends on its carrier.",
               mark=["nadia"], notes=[["low", "a loop that never waits?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/vt-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
