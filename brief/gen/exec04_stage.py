"""The stage of lesson exec-04: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-04.py reads STAGE and writes it as the key "stage" of the record.

The scene is the analogy of the lesson: a takeaway counter with a screen. Ticket 42 is a Future, the screen shows its
state, the customer is the caller, a cook is a worker thread, and the red note of the manager is an interrupt. One step
for each part of the lesson, in the order of the parts. Each number in the text below is a number of the lesson text.

The screen is in the middle, at the place of the rail of exec-01, and the cooks and the manager are the same. An upper
arm can be the customer, the manager or the third cook: it changes from step to step, and the places do not.
"""

# packets: "req" is an order, "kill" is the stop of the manager, "poison" is a failure, "back" is an answer
ORDER, STOP, NOTE0, NOTE1, NOTE2, DROP = "cs", "ms", "s0", "s1", "s2", "cb"

COOK1 = {"skin": "light", "hair": "#5a3a24", "face": "right", "order": "42"}
COOK2 = {"skin": "deep", "hair": "#1f1a17", "face": "left", "glasses": True, "order": "42"}
COOK3 = {"skin": "mid", "hair": "#2a211b", "order": "42"}
BOARD = {"station": "board"}
WORK = {"state": "work"}
REST = {"state": "idle"}
RUN = {"word": "RUNNING", "tone": "amber"}

STAGE = {
    "labels": ["Which call?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric takeaway counter. A dark screen in the middle shows the number 42 and one word. A customer or a "
           "manager stands behind it, and cooks with white hats stand at their stations in front of it.",
    "legend": [["an order", "req"], ["a stop from the manager", "kill"], ["a failure", "poison"], ["an answer", "back"]],
    "view": {"wide": [-350, -206, 700, 390], "phone": [-170, -200, 340, 402]},
    "slots": {
        "top": {"wide": [0, -184], "phone": [0, -178]},
        "left": {"wide": [-262, -70], "phone": [0, 142]},
        "right": {"wide": [262, -70], "phone": [0, 173]},
    },
    "things": {
        "screen": {"kind": "OrderScreen", "at": [0, 0], "phone": [0, 0], "opts": {"ticket": "42", **RUN}},
        "you": {"kind": "Waiter", "at": [-10, 0], "phone": [-8, 0], "name": "Customer", "tag": "over",
                "opts": {"customer": True, "face": "right", "skin": "light", "hair": "#6a4a33"}},
        "boss": {"kind": "Waiter", "at": [0, 10], "phone": [0, 8], "name": "Manager", "tag": "over",
                 "opts": {"manager": True, "face": "left", "skin": "light", "hair": "#8a8f99"}},
        "c1": {"kind": "Cook", "at": [0, -10], "phone": [0, -8], "name": "Cook 1", "opts": COOK1},
        "c2": {"kind": "Cook", "at": [10, 0], "phone": [8, 0], "name": "Cook 2", "opts": COOK2},
        "c0": {"kind": "Cook", "at": [-11, 0], "phone": [-10, 2], "name": "Cook 3", "opts": {**COOK3, **BOARD, "face": "right"}},
        "c3": {"kind": "Cook", "at": [0, 11], "phone": [-2, 10], "name": "Cook 3", "opts": {**COOK3, "face": "left"}},
        "c4": {"kind": "Cook", "at": [10, 0], "phone": [8, 0], "name": "Cook 3", "opts": {**COOK3, **BOARD, "face": "left"}},   # step 3
        "bin": {"kind": "Bin", "at": [10, 0], "phone": [8, 0], "name": "Bin"},
    },
    "links": {
        "cs": ["you", "screen", {"heads": "end"}],
        "ms": ["boss", "screen", {"heads": "none", "variant": "dashed"}],
        "s0": ["screen", "c0", {"heads": "end", "prefer": "V"}],
        "s1": ["screen", "c1", {"heads": "end"}],
        "s2": ["screen", "c2", {"heads": "end"}],
        "s3": ["screen", "c3", {"heads": "end", "prefer": "U"}],
        "s4": ["screen", "c4", {"heads": "end"}],
        "cb": ["c1", "bin", {"heads": "end", "prefer": "U"}],
    },
    "steps": [
        {   # part 1: a time limit on get
            "part": 0,
            "title": "You leave after five minutes, and the cook makes the burger",
            "chips": ["`get` with a time limit", "218 ms: gave up, 633 ms: card charged", "The task runs on"],
            "show": ["screen", "you", "c2"],
            "set": {"c2": WORK},
            "beats": [
                {"say": "You order a burger, and you get ticket 42 at once. How long do you wait?",
                 "voice": "You order a burger, and you get ticket forty-two at once. How long do you wait?",
                 "mark": ["screen"], "move": [["cs", "req", 0], ["s2", "req", 1100]],
                 "notes": [["top", "the ticket is a Future", "sand"]]},
                {"say": "After five minutes, you leave. Nobody tells the kitchen, so the cook makes the burger.",
                 "dim": ["you"], "mark": ["c2"],
                 "notes": [["top", "the customer is gone, the cook works", "danger"]]},
                {"say": "Those five minutes are the time limit of `get`. They end your wait, and nothing more.",
                 "voice": "Those five minutes are the time limit of get. They end your wait, and nothing more.",
                 "dim": ["you"], "mark": ["screen"],
                 "notes": [["top", "get(200 ms): TimeoutException", "sand"]]},
                {"say": "In one run, a shop gave up at 218 ms. The bank charged the card at 633 ms.",
                 "voice": "In one run, a shop gave up on a payment. The bank charged the card after that.",
                 "dim": ["you"], "mark": ["c2"],
                 "notes": [["left", "218 ms: the shop gives up", "plain"], ["right", "633 ms: the card is charged", "danger"]]},
                {"say": "So who tells the cook to stop?", "dim": ["you"], "mark": ["c2"]},
            ],
        },
        {   # part 2: cancel(true) sends an interrupt
            "part": 1,
            "title": "A stop note works only if the cook reads it",
            "chips": ["`cancel(true)` sends an interrupt", "0 to 1 ms, or 621 ms more", "A task that never reads the flag"],
            "show": ["screen", "boss", "c0", "c1", "c2"],
            "set": {"c0": WORK, "c2": {**BOARD, **WORK}},
            "beats": [
                {"say": "Three cooks work on order 42. The manager puts a stop note on each station.",
                 "voice": "Three cooks work on order forty-two. The manager puts a stop note on each station.",
                 "mark": ["boss"], "move": [["ms", "kill", 0], ["s0", "kill", 1100], ["s1", "kill", 1100], ["s2", "kill", 1100]],
                 "notes": [["top", "the note is an interrupt", "sand"]]},
                {"say": "The first cook waits for the oven, sees the note, and stops.",
                 "set": {"c0": {"note": True}, "c1": {"note": True, "order": ""}, "c2": {"note": True}}, "mark": ["c1"],
                 "notes": [["top", "a task that waits: it stops", "mint"]]},
                {"say": "The second cook looks up after each onion, and stops too. But the third cook never looks up.",
                 "set": {"c2": {**REST, "order": ""}}, "mark": ["c0"],
                 "notes": [["top", "never reads the flag: it goes on", "danger"]]},
                {"say": "In Java, the note is an interrupt, and `cancel(true)` sends it. Two tasks stopped in 1 ms, and the third ran for 621 ms more.",
                 "voice": "In Java, the note is an interrupt, and the call cancel sends it. Two tasks stopped at once, and the third ran to its end.",
                 "mark": ["c0"],
                 "notes": [["left", "621 ms more", "danger"], ["top", "Java cannot stop a thread by force", "plain"]]},
                {"say": "What does the ticket say now?", "mark": ["screen"]},
            ],
        },
        {   # part 3: a cancelled Future does not tell what the task did
            "part": 2,
            "title": "The screen says cancelled, and the cook still works",
            "chips": ["`isCancelled()` and `isDone()`", "The state changes at once", "The work can run to its end"],
            "callout": ["next", "Rule", "If you must know what the task did, let the task record its own result."],
            "show": ["screen", "you", "c4"],
            "set": {"c4": WORK, "screen": {"word": "CANCELLED", "tone": "red"}},
            "beats": [
                {"say": "Read the screen: order 42 is cancelled. Is the kitchen quiet?",
                 "voice": "Read the screen: order forty-two is cancelled. Is the kitchen quiet?",
                 "mark": ["screen"],
                 "notes": [["top", "the state changes at once", "sand"]]},
                {"say": "Look at the third cook: the knife still moves. The screen does not look into the kitchen.",
                 "mark": ["c4"],
                 "notes": [["top", "cancelled and done, and the task runs", "danger"]]},
                {"say": "With `cancel(false)`, nobody even sends a note. A task that runs goes on to its end.",
                 "voice": "With cancel false, nobody even sends a note. A task that runs goes on to its end.",
                 "mark": ["c4"],
                 "notes": [["top", "cancel(false): no interrupt", "plain"]]},
                {"say": "A real kitchen knows if it made the burger. A cancelled `Future` says only that no caller gets a result.",
                 "voice": "A real kitchen knows if it made the burger. A cancelled future says only that no caller gets a result.",
                 "mark": ["screen"],
                 "notes": [["top", "no result for a caller, and no more", "sand"]]},
                {"say": "And a cook can also lose the note.", "mark": ["c4"]},
            ],
        },
        {   # part 4: the lost interrupt flag
            "part": 3,
            "title": "The cook wakes, drops the stop note, and starts again",
            "chips": ["`sleep` clears the flag", "18 polls after the stop, or 0", "An empty `catch`"],
            "show": ["screen", "boss", "c1", "bin"],
            "set": {"c1": {**BOARD, **REST}},
            "beats": [
                {"say": "This cook looks for a note before each dish, and sleeps between two dishes. That seems safe.",
                 "mark": ["c1"],
                 "notes": [["top", "a loop that reads the flag", "sand"]]},
                {"say": "The note comes during the sleep. The cook wakes, throws it into the bin, and starts the next dish.",
                 "set": {"c1": WORK}, "mark": ["bin"],
                 "move": [["ms", "kill", 0], ["s1", "kill", 1100], ["cb", "kill", 3000]],
                 "notes": [["top", "the stop request is lost", "danger"]]},
                {"say": "That is an empty `catch`. Before `sleep` throws, it clears the flag.",
                 "voice": "That is an empty catch. Before sleep throws, it clears the flag.",
                 "mark": ["c1"],
                 "notes": [["top", "sleep clears the interrupt flag", "danger"]]},
                {"say": "One statement in the `catch` repairs it: set the flag again. Then the cook reads the note, and stops.",
                 "voice": "One statement in the catch repairs it: set the flag again. Then the cook reads the note, and stops.",
                 "set": {"c1": {**REST, "note": True, "order": ""}}, "mark": ["c1"],
                 "notes": [["top", "set the flag again: 0 polls after the stop", "mint"]]},
                {"say": "Next, the customer looks at the screen.", "mark": ["screen"]},
            ],
        },
        {   # part 5: state()
            "part": 4,
            "title": "One look at the screen tells you how the order ended",
            "chips": ["`state()`, with no wait", "Four words, and one method for each", "`RUNNING` can mean not started"],
            "show": ["screen", "you", "c2"],
            "set": {"c2": WORK},
            "beats": [
                {"say": "The customer does not want to wait. One look at the screen is enough.",
                 "mark": ["you"], "move": [["cs", "req", 1500]],
                 "notes": [["top", "state() returns at once", "sand"]]},
                {"say": "In code, that look is `state()`. But `RUNNING` can also mean that no cook started.",
                 "voice": "In code, that look is the call state. But running can also mean that no cook started.",
                 "mark": ["screen"],
                 "notes": [["top", "RUNNING: the task did not end", "plain"]]},
                {"say": "Success means that the burger is ready, and `resultNow()` gives it to you.",
                 "voice": "Success means that the burger is ready, and the call result now gives it to you.",
                 "set": {"screen": {"word": "SUCCESS", "tone": "green"}, "c2": {**REST, "order": ""}},
                 "mark": ["screen"], "notes": [["top", "resultNow() returns the value", "mint"]]},
                {"say": "Failed means that there is no burger, and `exceptionNow()` tells you why.",
                 "voice": "Failed means that there is no burger, and the call exception now tells you why.",
                 "set": {"screen": {"word": "FAILED", "tone": "red"}},
                 "mark": ["screen"], "notes": [["top", "exceptionNow() returns the exception", "danger"]]},
                {"say": "A cancelled order has no result and no exception. Next, one order goes to three cooks.",
                 "set": {"screen": {"word": "CANCELLED", "tone": "grey"}},
                 "mark": ["screen"], "notes": [["top", "CANCELLED: the two methods throw", "plain"]]},
            ],
        },
        {   # part 6: invokeAny and invokeAll
            "part": 5,
            "title": "Three cooks get one order, and the first good dish wins",
            "chips": ["`invokeAny` or `invokeAll`", "The first success, at 210 ms", "A call from a task of the same pool"],
            "show": ["screen", "you", "c1", "c2", "c3"],
            "set": {"c1": WORK, "c2": WORK, "c3": WORK},
            "beats": [
                {"say": "You want a fast answer, so three cooks get the order. The second cook ends first, with a burnt dish.",
                 "set": {"c2": {**REST, "order": ""}},
                 "mark": ["c2"], "move": [["cs", "req", 0], ["s1", "req", 1100], ["s2", "req", 1100], ["s3", "req", 1100], ["s2", "poison", 4400, "back"]],
                 "notes": [["top", "beta: a failure at 103 ms", "danger"]]},
                {"say": "A failure is no answer. Then the third cook brings a good dish, and you take it.",
                 "set": {"screen": {"word": "SUCCESS", "tone": "green"}, "c3": {**REST, "order": ""}},
                 "mark": ["c3"], "move": [["s3", "back", 2700, "back"], ["cs", "back", 3800, "back"]],
                 "notes": [["top", "gamma: the first success, at 210 ms", "mint"]]},
                {"say": "That is `invokeAny`. The first cook is late, and gets a stop note.",
                 "voice": "That call is invoke any. The first cook is late, and gets a stop note.",
                 "set": {"c1": {**REST, "order": "", "note": True}},
                 "mark": ["c1"], "move": [["s1", "kill", 0]],
                 "notes": [["top", "alpha: interrupted", "plain"]]},
                {"say": "Its partner, `invokeAll`, waits for each cook, or for a time limit.",
                 "voice": "Its partner, invoke all, waits for each cook, or for a time limit.",
                 "mark": ["screen"],
                 "notes": [["top", "invokeAll: one Future for each task", "sand"]]},
                {"say": "Do not call them from a task of the same pool. All the threads can wait for work that never starts.",
                 "mark": ["screen"],
                 "notes": [["top", "3 threads wait, 9 subtasks in the queue", "danger"]]},
            ],
        },
    ],
}
