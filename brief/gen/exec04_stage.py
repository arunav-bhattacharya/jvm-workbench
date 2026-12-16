"""The stage of lesson exec-04: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your burger counter at a station, with a screen for the tickets.
  The people      Sam, a customer with a train to catch; the cooks Ida, Ravi and Otto; and you, the manager.
  The stake       Sam leaves with no burger, the kitchen makes it, and you pay for a burger that nobody eats.
  The search      who tells the cook to stop, and does the cook read it?
  The first fix   a stop note: Ida and Ravi stop, Otto never looks up, and the screen says "cancelled" while he works.
  The turn        Otto learns to look, and to put the note back when it wakes him; Sam reads the screen and does not wait.
  The return      Sam has a train again, three cooks get his order, and he eats on the train. Nobody cooks for an empty chair.

What each object is in code: ticket 42 is a Future, the screen shows its state, Sam is the thread that calls `get`, a cook
is a thread of the pool, your stop note is an interrupt, and the bin is an empty catch. Each number in the text below is a
number of the lesson text.

The screen is in the middle, at the place of the rail of exec-01. An upper arm can be Sam, you or the third cook: it
changes from step to step, and the places do not. Each cook keeps one look. Otto stands at the place of Ida in step 4 and
step 6.
"""

# packets: "req" is an order, "kill" is the stop note of the manager, "poison" is a failure, "back" is an answer
ORDER, STOP, NOTE0, NOTE1, NOTE2, DROP = "cs", "ms", "s0", "s1", "s2", "cb"

COOK1 = {"skin": "light", "hair": "#5a3a24", "face": "right", "order": "42"}
COOK2 = {"skin": "deep", "hair": "#1f1a17", "face": "left", "glasses": True, "order": "42"}
COOK3 = {"skin": "mid", "hair": "#2a211b", "order": "42"}
IDA = {"name": "Ida", "skin": "light", "hair": "#5a3a24"}     # the look of cook 1, for a different place
OTTO = {"name": "Otto", "skin": "mid", "hair": "#2a211b"}     # the look of cook 3
BOARD = {"station": "board"}
WORK = {"state": "work"}
REST = {"state": "idle"}
RUN = {"word": "RUNNING", "tone": "amber"}

STAGE = {
    "labels": ["Which call?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric burger counter. A dark screen in the middle shows the number 42 and one word. A customer or the "
           "manager stands behind it, and cooks with white hats stand at their stations in front of it.",
    "legend": [["an order", "req"], ["a stop note", "kill"], ["a failure", "poison"], ["an answer", "back"]],
    "view": {"wide": [-350, -206, 700, 390], "phone": [-170, -214, 340, 416]},
    "slots": {
        "top": {"wide": [0, -184], "phone": [0, -192]},
        "left": {"wide": [-262, -70], "phone": [0, 142]},
        "right": {"wide": [262, -70], "phone": [0, 173]},
    },
    "things": {
        "screen": {"kind": "OrderScreen", "at": [0, 0], "phone": [0, 0], "opts": {"ticket": "42", **RUN}},
        "you": {"kind": "Waiter", "at": [-10, 0], "phone": [-8, 0], "name": "Sam", "tag": "over",
                "opts": {"customer": True, "face": "right", "skin": "light", "hair": "#6a4a33"}},
        "boss": {"kind": "Waiter", "at": [0, 11], "phone": [0, 8], "name": "You", "tag": "over",
                 "opts": {"manager": True, "face": "left", "skin": "light", "hair": "#8a8f99"}},
        "c1": {"kind": "Cook", "at": [0, -10], "phone": [0, -8], "name": "Ida", "opts": COOK1},
        "c2": {"kind": "Cook", "at": [10, 0], "phone": [8, 0], "name": "Ravi", "opts": COOK2},
        "c0": {"kind": "Cook", "at": [-11, 0], "phone": [-11, 3], "name": "Otto", "opts": {**COOK3, **BOARD, "face": "right"}},
        "c3": {"kind": "Cook", "at": [0, 11], "phone": [-3, 11], "name": "Otto", "opts": {**COOK3, "face": "left"}},
        "bin": {"kind": "Bin", "at": [10, 0], "phone": [8, 0], "name": "Bin"},
    },
    "links": {
        "cs": ["you", "screen", {"heads": "end"}],
        "ms": ["boss", "screen", {"heads": "none", "variant": "dashed"}],
        "s0": ["screen", "c0", {"heads": "end", "prefer": "V"}],
        "s1": ["screen", "c1", {"heads": "end"}],
        "s2": ["screen", "c2", {"heads": "end"}],
        "s3": ["screen", "c3", {"heads": "end", "prefer": "U"}],
        "cb": ["c1", "bin", {"heads": "end", "prefer": "U"}],
    },
    "steps": [
        {   # chapter 1, part 1: Sam leaves, and the burger comes
            "part": 0,
            "title": "Sam leaves after five minutes, and Ravi makes the burger",
            "chips": ["`get` with a time limit", "218 ms: gave up, 633 ms: card charged", "The task runs on"],
            "show": ["screen", "you", "c2"],
            "set": {"c2": WORK},
            "beats": [
                {"say": "Sam orders a burger at your counter, and gets ticket 42. His train leaves soon.",
                 "voice": "Sam orders a burger at your counter, and gets ticket forty-two. His train leaves soon.",
                 "mark": ["screen"], "move": [["cs", "req", 0], ["s2", "req", 1100]],
                 "notes": [["top", "the ticket is a Future", "sand"]]},
                {"say": "After five minutes, he runs to his train. Nobody tells Ravi, so he makes a burger that nobody eats.",
                 "dim": ["you"], "mark": ["c2"],
                 "notes": [["top", "Sam is gone, and Ravi works", "danger"]]},
                {"say": "In the code, those five minutes are the time limit of `get`. They end the wait, and not the work.",
                 "voice": "In the code, those five minutes are the time limit of get. They end the wait, and not the work.",
                 "dim": ["you"], "mark": ["screen"],
                 "notes": [["top", "get(200 ms): TimeoutException", "sand"]]},
                {"say": "In one run, a shop gave up at 218 ms, and the bank charged the card at 633 ms.",
                 "voice": "In one run, a shop gave up on a payment, and the bank charged the card after that.",
                 "dim": ["you"], "mark": ["c2"],
                 "notes": [["left", "218 ms: the shop gives up", "plain"], ["right", "633 ms: the card is charged", "danger"]]},
                {"say": "You pay for that burger. So who tells the cook to stop?", "dim": ["you"], "mark": ["c2"]},
            ],
        },
        {   # chapter 2, part 2: the stop note
            "part": 1,
            "title": "A stop note works only if the cook reads it",
            "chips": ["`cancel(true)` sends an interrupt", "0 to 1 ms, or 621 ms more", "A task that never reads the flag"],
            "show": ["screen", "boss", "c0", "c1", "c2"],
            "set": {"c0": WORK, "c2": {**BOARD, **WORK}},
            "beats": [
                {"say": "You do. The next time, three cooks work on order 42, and you put a stop note on each station.",
                 "voice": "You do. The next time, three cooks work on order forty-two, and you put a stop note on each station.",
                 "mark": ["boss"], "move": [["ms", "kill", 1600], ["s0", "kill", 2700], ["s1", "kill", 2700], ["s2", "kill", 2700]],
                 "notes": [["top", "the note is an interrupt", "sand"]]},
                {"say": "Ida waits for the oven, sees the note, and stops.",
                 "set": {"screen": {"word": "CANCELLED", "tone": "red"}, "c0": {"note": True}, "c1": {"note": True, "order": ""}, "c2": {"note": True}}, "mark": ["c1"],
                 "notes": [["top", "a task that waits: it stops", "mint"]]},
                {"say": "Ravi looks up after each onion, and he stops too. But Otto never looks up.",
                 "set": {"c2": {**REST, "order": ""}}, "mark": ["c0"],
                 "notes": [["top", "never reads the flag: it goes on", "danger"]]},
                {"say": "In the code, `cancel(true)` sends the note. Two tasks stopped in 1 ms, and the third ran for 621 ms more.",
                 "voice": "In the code, the call cancel sends the note. Two tasks stopped at once, and the third ran to its end.",
                 "mark": ["c0"],
                 "notes": [["left", "621 ms more", "danger"], ["top", "Java cannot stop a thread by force", "plain"]]},
                {"say": "You do not see Otto from the counter. You see only the screen.", "mark": ["screen"]},
            ],
        },
        {   # chapter 3, part 3: the screen says cancelled
            "part": 2,
            "title": "The screen says cancelled, and Otto still works",
            "chips": ["`isCancelled()` and `isDone()`", "The state changes at once", "The work can run to its end"],
            "callout": ["next", "Rule", "If you must know what the task did, let the task record its own result."],
            "show": ["screen", "boss", "c0"],
            "set": {"c0": {**WORK, "note": True}, "screen": {"word": "CANCELLED", "tone": "red"}},
            "beats": [
                {"say": "The screen says that order 42 is cancelled. So you think that the kitchen is quiet.",
                 "voice": "The screen says that order forty-two is cancelled. So you think that the kitchen is quiet.",
                 "mark": ["screen"],
                 "notes": [["top", "the state changes at once", "sand"]]},
                {"say": "But the knife of Otto still moves. The screen does not look into the kitchen.",
                 "mark": ["c0"],
                 "notes": [["top", "cancelled and done, and the task runs", "danger"]]},
                {"say": "In the code, a cancelled `Future` says only that no caller gets a result.",
                 "voice": "In the code, a cancelled future says only that no caller gets a result.",
                 "mark": ["screen"],
                 "notes": [["top", "no result for a caller, and no more", "sand"]]},
                {"say": "With `cancel(false)`, you do not even send a note. A task that runs goes on to its end.",
                 "voice": "With cancel false, you do not even send a note. A task that runs goes on to its end.",
                 "mark": ["boss"],
                 "notes": [["top", "cancel(false): no interrupt", "plain"]]},
                {"say": "So you talk to Otto, and he promises to look for a note before each dish.", "mark": ["c0"],
                 "notes": [["top", "now the loop reads the flag", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: the lost note
            "part": 3,
            "title": "Otto wakes, drops the stop note, and starts again",
            "chips": ["`sleep` clears the flag", "18 polls after the stop, or 0", "An empty `catch`"],
            "show": ["screen", "boss", "c1", "bin"],
            "set": {"c1": {**OTTO, **BOARD, **REST}},
            "beats": [
                {"say": "Otto keeps his promise. But between two dishes, he sleeps.",
                 "mark": ["c1"],
                 "notes": [["top", "a loop that reads the flag, and sleeps", "sand"]]},
                {"say": "Your note comes during his sleep. He wakes, throws it into the bin, and starts the next dish.",
                 "set": {"screen": {"word": "CANCELLED", "tone": "red"}, "c1": WORK}, "mark": ["bin"],
                 "move": [["ms", "kill", 0], ["s1", "kill", 1100], ["cb", "kill", 3000]],
                 "notes": [["top", "the stop request is lost", "danger"]]},
                {"say": "In the code, the bin is an empty `catch`. Before `sleep` throws, it clears the flag, and the loop goes on.",
                 "voice": "In the code, the bin is an empty catch. Before sleep throws, it clears the flag, and the loop goes on.",
                 "mark": ["bin"],
                 "notes": [["top", "sleep clears the interrupt flag", "danger"]]},
                {"say": "One statement in the `catch` repairs it: set the flag again. Now Otto puts the note back, reads it, and stops.",
                 "voice": "One statement in the catch repairs it: set the flag again. Now Otto puts the note back, reads it, and stops.",
                 "set": {"c1": {**REST, "note": True, "order": ""}}, "mark": ["c1"],
                 "notes": [["top", "set the flag again: 0 polls after the stop", "mint"]]},
                {"say": "The kitchen listens to you. But what does Sam know about his order?", "mark": ["screen"]},
            ],
        },
        {   # chapter 5, part 5: Sam reads the screen
            "part": 4,
            "title": "One look at the screen tells Sam how his order ended",
            "chips": ["`state()`, with no wait", "Four words, and one method for each", "`RUNNING` can mean not started"],
            "show": ["screen", "you", "c2"],
            "set": {"c2": WORK},
            "beats": [
                {"say": "Sam is back, and he does not want to stand at the counter. One look at the screen is enough.",
                 "mark": ["you"], "move": [["cs", "req", 2600]],
                 "notes": [["top", "state() returns at once", "sand"]]},
                {"say": "In the code, that look is `state()`. But `RUNNING` can also mean that no cook started.",
                 "voice": "In the code, that look is the call state. But running can also mean that no cook started.",
                 "mark": ["screen"],
                 "notes": [["top", "RUNNING: the task did not end", "plain"]]},
                {"say": "Success: the burger is ready, and `resultNow()` gives it to Sam.",
                 "voice": "Success: the burger is ready, and the call result now gives it to Sam.",
                 "set": {"screen": {"word": "SUCCESS", "tone": "green"}, "c2": {**REST, "order": ""}},
                 "mark": ["screen"], "notes": [["top", "resultNow() returns the value", "mint"]]},
                {"say": "Failed: he gets no burger, and `exceptionNow()` tells him why.",
                 "voice": "Failed: he gets no burger, and the call exception now tells him why.",
                 "set": {"screen": {"word": "FAILED", "tone": "red"}},
                 "mark": ["screen"], "notes": [["top", "exceptionNow() returns the exception", "danger"]]},
                {"say": "Cancelled: he gets no burger and no reason. But Sam has a train again, and he needs a burger fast.",
                 "set": {"screen": {"word": "CANCELLED", "tone": "grey"}},
                 "mark": ["screen"], "notes": [["top", "CANCELLED: the two methods throw", "plain"]]},
            ],
        },
        {   # chapter 6, part 6: three cooks, and Sam eats on the train
            "part": 5,
            "title": "Three cooks get one order, and the first good burger wins",
            "chips": ["`invokeAny` or `invokeAll`", "The first success, at 210 ms", "A call from a task of the same pool"],
            "show": ["screen", "you", "c1", "c2", "c3"],
            "set": {"c1": {**OTTO, **WORK}, "c2": WORK, "c3": {**IDA, **WORK}},
            "beats": [
                {"say": "So three cooks get his order. Ravi ends first, with a burnt burger.",
                 "set": {"c2": {**REST, "order": ""}},
                 "mark": ["c2"], "move": [["cs", "req", 0], ["s1", "req", 1100], ["s2", "req", 1100], ["s3", "req", 1100], ["s2", "poison", 3400, "back"]],
                 "notes": [["top", "beta: a failure at 103 ms", "danger"]]},
                {"say": "A failure is no answer. Then Ida brings a good burger, and Sam takes it.",
                 "set": {"screen": {"word": "SUCCESS", "tone": "green"}, "c3": {**REST, "order": ""}},
                 "mark": ["c3"], "move": [["s3", "back", 2200, "back"], ["cs", "back", 3300, "back"]],
                 "notes": [["top", "gamma: the first success, at 210 ms", "mint"]]},
                {"say": "In the code, that is `invokeAny`. Otto is late, gets a stop note, and this time he reads it.",
                 "voice": "In the code, that is invoke any. Otto is late, gets a stop note, and this time he reads it.",
                 "set": {"c1": {**REST, "order": "", "note": True}},
                 "mark": ["c1"], "move": [["s1", "kill", 1800]],
                 "notes": [["top", "alpha: interrupted", "plain"]]},
                {"say": "Its partner, `invokeAll`, waits for each cook. Do not call the two from a task of the same pool.",
                 "voice": "Its partner, invoke all, waits for each cook. Do not call the two from a task of the same pool.",
                 "mark": ["screen"],
                 "notes": [["top", "same pool: 3 threads wait for 9 subtasks", "danger"]]},
                {"say": "Sam eats on the train, and nobody cooks for an empty chair. Which task in your code still works for nobody?",
                 "mark": ["you"],
                 "notes": [["top", "a time limit, a cancel, and a flag", "mint"]]},
            ],
        },
    ],
}
