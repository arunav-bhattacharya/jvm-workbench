"""The stage of lesson flow-02: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/flow-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the fashion show of your town, behind and in front of a red curtain.
  The people      Rita, who sends out the dresses; Gordon, the guard at the curtain; Sheila, who buys for a large store. It is your show.
  The stake       the best dress never comes out, Sheila goes home without it, and the evening looks like a success.
  The search      who held the last dress? The guard, who asks three questions about each dress.
  The first fix   the side door, which has no guard. Dresses go out there, also when the show is over.
  The turn        Sheila's note "no more" needs a free way back. Rita hid each note in a bin, and the bin was the fault.
  The return      no bin, the next show: the note goes through, and the best dress comes out.
                  In your code, where is a `catch` with an `emit` in its `try` block?

What each object is in code: the rack and Rita are the block of `flow { }`, Gordon is the `SafeCollector`, Sheila is the collector, the side
door is an operator with no checker (`unsafeFlow`), the bin is a `catch` around `emit`, the note is the exception of `take`, the lamp is `finally`.
Each number in the text below is a number of the lesson text.

How code is said: `SafeCollector` is "safe collector", `flow { }` is "the flow builder", `asFlow()` is "as flow", `cancellable()` is "cancellable".

The rack, Rita, the curtain and Sheila stand on one line. The bin or the lamp is at the lower left, and a board is at the upper right.
"""

# "req" is a dress on its way, "kill" is a no, "write" is a question of the guard, "back" is the note "no more"

RITA = {"shirt": "pink", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right"}
SHEILA = {"shirt": "#8fb8e8", "skin": "light", "hair": "#8d8d93", "glasses": True, "look": -1}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric fashion show. A rack with dresses, a woman and a red curtain with a guard stand on one line. "
           "A guest on a golden chair sits in front of the curtain.",
    "legend": [["a dress", "req"], ["a no", "kill"], ["a question", "write"], ["the note: no more", "back"]],
    "view": {"wide": [-350, -206, 700, 440], "phone": [-170, -220, 340, 464]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 228]},
    },
    "things": {
        "rack": {"kind": "DressRack", "at": [-15, 0], "phone": [-10, 2], "name": "Dresses", "tag": "over"},
        "rita": {"kind": "Person", "at": [-5, 0], "phone": [-2, 2], "name": "Rita", "opts": RITA},
        "gordon": {"kind": "CurtainDoor", "at": [4, 0], "phone": [-2, -6], "name": "Gordon"},
        "sheila": {"kind": "ShowSeat", "at": [15, 0], "phone": [6, -6], "name": "Sheila", "opts": SHEILA},
        "bin": {"kind": "Bin", "at": [0, -15], "phone": [6, 2], "name": "Rita's bin"},
        "lamp": {"kind": "FloorLamp", "at": [0, -15], "phone": [6, 2], "name": "Rack lamp"},
        "book": {"kind": "Ledger", "at": [0, 15], "phone": [-2, 10], "name": "Order book", "tag": "over"},
        "board": {"kind": "WallBoard", "at": [0, 15], "phone": [-2, 10], "name": "Three questions", "tag": "over",
                  "opts": {"rows": ["on?", "a no?", "team?"]}},
    },
    "links": {
        "dr": ["rack", "rita"],
        "rg": ["rita", "gordon"],
        "gs": ["gordon", "sheila"],
    },
    "steps": [
        {   # chapter 1, part 1: a catch around emit
            "part": 0,
            "title": "Rita hides a no, and the best dress never comes out",
            "chips": ["`try { emit(dish) } catch`", "The next value is refused too", "A lost value, and no error"],
            "show": ["rack", "rita", "gordon", "sheila", "bin", "book"],
            "beats": [
                {"say": "It is the fashion show of your town. Sheila buys for a large store, and she sits in front of the curtain.",
                 "mark": ["sheila"]},
                {"say": "Rita sends out one dress at a time. Sheila loves the first one, and she sends the second one back.",
                 "mark": ["sheila"], "set": {"rack": {"dresses": 2}, "sheila": {"card": "no"}}, "move": [["rg", "req", 300], ["gs", "req", 1500], ["gs", "kill", 4600, "back"], ["rg", "kill", 5700, "back"]]},
                {"say": "Rita puts the no in her bin, and sends the last dress. It is the best one, and it never comes out.",
                 "mark": ["bin"], "set": {"rack": {"dresses": 1}, "bin": {"ticket": "X"}, "sheila": {"card": ""}}, "move": [["rg", "req", 2900]],
                 "notes": [["left", "collect returned normally", "danger"]]},
                {"say": "In the code, the bin is a `catch` around `emit`. The evening looks fine, and Sheila has one dress.",
                 "voice": "In the code, the bin is a catch around emit. The evening looks fine, and Sheila has one dress.",
                 "mark": ["book"]},
                {"say": "So who held the last dress?", "mark": ["gordon"]},
            ],
        },
        {   # chapter 2, part 2: the three checks
            "part": 1,
            "title": "A guard asks three questions about each dress",
            "chips": ["`SafeCollector.emit`", "Three checks, then your code", "Three different exceptions"],
            "show": ["rack", "rita", "gordon", "sheila", "bin", "board"],
            "set": {"rack": {"dresses": 1}, "bin": {"ticket": "X"}},
            "beats": [
                {"say": "Gordon did. He is the guard at the curtain, and he asks three questions about each dress.",
                 "mark": ["gordon"], "move": [["rg", "write", 2300, "back"]]},
                {"say": "Is the show still on? Did Sheila send an earlier dress back?",
                 "mark": ["board"], "notes": [["left", "check 1: is the coroutine active?", "sand"], ["right", "check 2: did an earlier emit throw?", "sand"]]},
                {"say": "And is this the team that started the show? He never looks at the dress itself.",
                 "mark": ["board"], "notes": [["low", "check 3: is it the context of collect?", "sand"]]},
                {"say": "In the code, Gordon is the `SafeCollector`. `flow { }` puts him in front of your collector.",
                 "voice": "In the code, Gordon is the safe collector. The flow builder puts him in front of your collector.",
                 "mark": ["gordon"]},
                {"say": "The last dress failed at the second question, because Rita hid a no. And the third question?",
                 "mark": ["rita"], "move": [["rg", "kill", 900, "back"]]},
            ],
        },
        {   # chapter 3, part 3: the context check
            "part": 2,
            "title": "Rita changes only her name tag, and the guard stops her",
            "chips": ["`withContext(...)` in `flow`", "Each element must be the same", "A refusal on the same thread"],
            "show": ["rack", "rita", "gordon", "sheila", "bin", "board"],
            "set": {"rack": {"dresses": 3}},
            "beats": [
                {"say": "In the next show, Rita puts on a new name tag. She is the same woman, and she stands in the same place.",
                 "mark": ["rita"], "set": {"rita": {"name": "Rita, new tag"}}},
                {"say": "Gordon stops her. The show started with a different tag, so for him this is a different team.",
                 "mark": ["gordon"], "move": [["rg", "req", 200], ["rg", "kill", 1500, "back"]],
                 "notes": [["left", "withContext(CoroutineName): refused", "danger"]]},
                {"say": "In the code, he compares each element of the context: the dispatcher, and also the name.",
                 "mark": ["board"], "notes": [["right", "coroutineScope: passed", "mint"]]},
                {"say": "He does this for Sheila. She chose her hall, and nobody must carry her chair to a different one.",
                 "mark": ["sheila"]},
                {"say": "Rita does not like all these questions. And then she finds the side door.",
                 "mark": ["rita"], "set": {"rita": {"name": "Rita"}}},
            ],
        },
        {   # chapter 4, part 4: unsafeFlow and cancellable. The first fix that fails
            "part": 3,
            "title": "The side door has no guard, and it stays open after the show",
            "chips": ["`asFlow()`, `map`, `take`", "A flow with no checker", "Values after a cancel"],
            "show": ["rack", "rita", "gordon", "sheila", "bin", "board"],
            "set": {"rack": {"dresses": 4}, "gordon": {"guard": False, "open": True, "name": "Side door"}},
            "beats": [
                {"say": "Nobody asks a question at the side door. The helpers of the house use it, because they never talk to Sheila.",
                 "mark": ["gordon"], "move": [["rg", "req", 900], ["gs", "req", 2100]]},
                {"say": "In the code, such helpers are `map`, `take` and `asFlow()`: they have no checker.",
                 "voice": "In the code, such helpers are map, take and as flow: they have no checker.",
                 "mark": ["gordon"]},
                {"say": "Then the show stops after dress 3. But two more dresses come out, because nobody asks if the show is still on.",
                 "voice": "Then the show stops after dress three. But two more dresses come out, because nobody asks if the show is still on.",
                 "mark": ["sheila"], "set": {"rack": {"dresses": 1}, "sheila": {"gone": True}}, "move": [["gs", "kill", 2600], ["gs", "kill", 3900]],
                 "notes": [["left", "a cancel at 3, and 5 values", "danger"]]},
                {"say": "So you put one question back at this door. That is `cancellable()`.",
                 "voice": "So you put one question back at this door. That is cancellable.",
                 "mark": ["gordon"], "notes": [["right", "with cancellable(): 3 values", "mint"]]},
                {"say": "But what if Sheila stays, and wants no more dresses?", "mark": ["sheila"], "set": {"sheila": {"gone": False}}},
            ],
        },
        {   # chapter 5, part 5: take. The turn
            "part": 4,
            "title": "Sheila's note goes back to the rack, and it has her name on it",
            "chips": ["`take(2)`", "An exception with an owner", "Somebody hides the note"],
            "show": ["rack", "rita", "gordon", "sheila", "lamp", "book"],
            "set": {"rack": {"dresses": 2}},
            "beats": [
                {"say": "She wants two dresses, and she has two. So she writes a note: no more.",
                 "mark": ["sheila"], "set": {"sheila": {"card": "end"}}},
                {"say": "The note goes back the same way. Gordon lets it through, and Rita turns off the lamp at the rack.",
                 "mark": ["lamp"], "set": {"lamp": {"on": False}}, "move": [["gs", "back", 300, "back"], ["rg", "back", 1700, "back"]],
                 "notes": [["left", "emit(2) threw AbortFlowException", "sand"]]},
                {"say": "In the code, `take` throws the note as an exception, and it goes through the open `emit`. The lamp is `finally`.",
                 "voice": "In the code, take throws the note as an exception, and it goes through the open emit. The lamp is the finally block.",
                 "mark": ["lamp"]},
                {"say": "Her name is on the note. So Sheila takes it back at the end, and the evening has no error.",
                 "mark": ["sheila"], "notes": [["right", "collect returned, with no exception", "mint"]]},
                {"say": "That works only when nobody hides a note.", "mark": ["rita"]},
            ],
        },
        {   # chapter 6, part 6: 1,000 emit calls, and the return
            "part": 5,
            "title": "One note in the bin, and 1,000 dresses for an empty chair",
            "chips": ["`catch` with `take(1)`", "The loop does not stop", "1,000 calls for one value"],
            "callout": ["warn", "Rule", "Do not put a `catch` around `emit`. Put it at the place of the failure."],
            "show": ["rack", "rita", "gordon", "sheila", "bin", "book"],
            "set": {"rack": {"dresses": 4}},
            "beats": [
                {"say": "And Rita still has her bin. Sheila wants one dress, her note goes into the bin, and Sheila goes home.",
                 "mark": ["bin"], "set": {"bin": {"ticket": "X"}, "sheila": {"gone": True}}, "move": [["rg", "back", 2700, "back"]]},
                {"say": "Rita carries 1,000 dresses to the curtain that night, and Gordon sends 999 of them back.",
                 "voice": "Rita carries one thousand dresses to the curtain that night, and Gordon sends almost all of them back.",
                 "mark": ["rita", "gordon"], "move": [["rg", "req", 200], ["rg", "kill", 1500, "back"], ["rg", "req", 2800], ["rg", "kill", 4100, "back"]],
                 "notes": [["left", "catch around emit: 1,000 calls", "danger"]]},
                {"say": "So you take the bin away. Rita lets each note go through, and one dress is one walk.",
                 "mark": ["rita"], "remove": ["bin"], "add": ["lamp"], "set": {"lamp": {"on": False}},
                 "notes": [["right", "finally around the loop: 1 call", "mint"]]},
                {"say": "In the next show, Sheila keeps a no on her own chair, and the best dress comes out.",
                 "mark": ["sheila"], "set": {"sheila": {"gone": False, "card": "yes"}, "lamp": {"on": True}, "rack": {"dresses": 1}}, "move": [["rg", "req", 2100], ["gs", "req", 3300]]},
                {"say": "In your code, where is an `emit` inside a `try` block with a `catch`?",
                 "voice": "In your code, where is an emit inside a try block with a catch?", "mark": ["rita"]},
            ],
        },
    ],
}
