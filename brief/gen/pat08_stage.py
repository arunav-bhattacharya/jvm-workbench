"""The stage of lesson pat-08, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat08.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your windmill, where you sell bread.
  The people      Della, the miller, and Ernest, the baker in the valley.
  The stake       an order for bread comes in, and Ernest must hear of it. A customer waits for two breads.
  The search      who must hear about an order, how long does Della wait, and what stays after a storm?
  The first fix   a bell that all can hear. It is quick to build, and Della must wait for each listener.
  The turn        news goes out by bell, and work goes out on a slip. A slip stays on the pin, and it has a number.
  The return      the slip comes two times, Ernest looks at the number, and he bakes two. Which listener does important work in your code?

What each object is in code: Della is the code that publishes, the bell is the event bus, the people in the valley are listeners, the
board is a `StateFlow`, the pin is the history or the outbox, and Ernest is the receiver.
Each number in the text below is a number of the lesson text.

How code is said: `StateFlow` is "state flow", `SharedFlow` is "shared flow", `try` is "try", `close()` is "close".

Della's mill is in the middle, between the customers and Ernest. The bell or the board is at the upper right, and later the pin is there.
"""

import pathlib as _pl, sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from pat08_uml import observer, command
# the "In the code" beat of a chapter shows the UML class diagram of its pattern in place of the mill (key "uml" of the
# beat: the parts that the voice names). The picture has no mark of its own: the beat marks it.
UML_O = {"svg": observer(True, mark=()), "phone": observer(False, mark=())}
UML_C = {"svg": command(True, mark=()), "phone": command(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric windmill in the middle. Listeners stand on one side, and a baker with an oven is on the other side. A bell is behind the mill.",
    "legend": [["news or a slip", "req"], ["an answer", "back"], ["an error", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "ears": {"kind": "Crowd", "at": [-13, 0], "phone": [-9, 1], "name": "Listeners", "opts": {"people": 3}},
        "mill": {"kind": "Windmill", "at": [0, 0], "phone": [0, 0], "name": "Della's mill"},
        "ern": {"kind": "Cook", "at": [13, 0], "phone": [9, -1], "name": "Ernest", "opts": {"station": "board", "shirt": "orange", "skin": "light", "hair": "#8d8d93", "face": "left"}},
        "bell": {"kind": "Bell", "at": [0, 13], "phone": [-1, 9], "name": "Bell", "tag": "over"},
        "board": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Board: last sale", "tag": "over", "opts": {"rows": ["nothing", "", ""]}},
        "pin": {"kind": "SlipPin", "at": [0, 13], "phone": [-1, 9], "name": "Pin", "tag": "over", "opts": {"slips": []}},
    },
    "links": {
        "me": ["mill", "ears"],
        "mr": ["mill", "ern"],
        "bm": ["mill", "bell"],
        "mb": ["mill", "board"],
        "mp": ["mill", "pin"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Della rings one bell, and a broken listener stops nobody",
            "chips": ["`bus.publish(event)`", "The desk knows no listener", "One error that stops the others"],
            "uml": UML_O,
            "show": ["ears", "mill", "ern", "bell"],
            "beats": [
                {"say": "Bread orders come to your windmill. Della, the miller, runs to three people and tells each one by name.",
                 "mark": ["mill"], "move": [["me", "req", 2500], ["me", "req", 3500], ["me", "req", 4500]]},
                {"say": "One day, the second one is ill, and she stops at his door. Ernest, the baker, hears nothing and bakes nothing.",
                 "mark": ["ern"], "move": [["me", "kill", 1200]], "notes": [["left", "no try: the others get nothing", "danger"]]},
                {"say": "So you hang up a bell. She rings it one time, and each person who wants to know comes and listens.",
                 "mark": ["bell"], "set": {"bell": {"ringing": True}}, "move": [["bm", "req", 1700], ["me", "req", 3300], ["mr", "req", 3300]]},
                {"say": "In the code, this is an observer. A `try` is around each call, so no listener stops the others.",
                 "voice": "In the code, this is an observer. A try is around each call, so no listener stops the others.",
                 "mark": ["bell"], "notes": [["right", "a try for each: all others hear it", "mint"]], "uml": ["subj.publish"]},
                {"say": "And who takes a name off the list?",
                 "mark": ["ears"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "The guests went home, and the bell still rings for them",
            "chips": ["`subscribe()` gives a handle", "The owner closes the handle", "An object that cannot go away"],
            "uml": UML_O,
            "show": ["ears", "mill", "ern", "bell"],
            "beats": [
                {"say": "Nobody does. Each visitor of the mill listens for news, and then goes home.",
                 "mark": ["ears"], "set": {"ears": {"people": 8}}},
                {"say": "But the name stays on the list, and Della keeps a chair and a coat for each one. The mill gets full.",
                 "mark": ["mill"], "notes": [["left", "1,000 stay: 1,000 calls, 101 MB", "danger"]]},
                {"say": "So each visitor gets a ticket. At the door, the ticket takes the name off the list.",
                 "mark": ["ears"], "set": {"ears": {"people": 3}}, "move": [["me", "back", 1500, "back"]], "notes": [["right", "each one leaves: 0 calls, 0 MB", "mint"]]},
                {"say": "In the code, the ticket is a handle with `close()`. A listener in the list keeps its owner in memory.",
                 "voice": "In the code, the ticket is a handle with close. A listener in the list keeps its owner in memory.",
                 "mark": ["ears"], "uml": ["subj.subscribe", "has"]},
                {"say": "The list is short again. But why is Della so slow today?",
                 "mark": ["mill"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "Della waits, because one listener writes a letter",
            "chips": ["`mailer.submit(...)`", "It runs on your thread", "A task that gets lost"],
            "show": ["ears", "mill", "ern", "bell"],
            "beats": [
                {"say": "She rings, and then she stands still. One listener writes a letter to the customer, and she waits for the last word.",
                 "mark": ["mill"], "set": {"bell": {"ringing": True}}, "move": [["me", "req", 800], ["me", "back", 5400, "back"]], "notes": [["left", "an email as a listener: 302 ms", "danger"]]},
                {"say": "In the code, the bell is a loop of normal calls on one thread. No listener runs at the same time.",
                 "mark": ["bell"]},
                {"say": "Give the letter to a helper, and the listener comes back at once.",
                 "mark": ["ears"], "move": [["me", "req", 300], ["me", "back", 1500, "back"]], "notes": [["right", "email on its own thread: 0.12 ms", "mint"]]},
                {"say": "The price: if a storm stops the mill, the letter on the helper's desk is gone.",
                 "mark": ["ears"]},
                {"say": "And Ernest wants to see the orders, not only hear them.",
                 "mark": ["ern"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "The board shows the last sale, and one bread is missing",
            "chips": ["`StateFlow`, `SharedFlow`", "The last value, or each event", "Two equal sales, one value"],
            "show": ["ears", "mill", "ern", "board"],
            "beats": [
                {"say": "So Della writes each sale on a board. Two breads go out, one after the other, and then jam.",
                 "mark": ["board"], "set": {"board": {"rows": ["bread", "", ""]}}, "move": [["mb", "req", 1500], ["mb", "req", 3000], ["mb", "req", 4500]]},
                {"say": "The board says bread, and for the second one she changes nothing. Ernest counts one bread, and he is wrong.",
                 "mark": ["ern"], "set": {"board": {"rows": ["jam", "", ""]}}, "move": [["mr", "kill", 3700]], "notes": [["left", "StateFlow: 2 of 3 sales", "danger"]]},
                {"say": "For a guest, the last value is sufficient. For Ernest, each sale counts.",
                 "mark": ["ears"], "notes": [["right", "SharedFlow: 3 of 3 sales", "mint"]]},
                {"say": "In the code, the board is a `StateFlow`. It drops an equal value, and a `SharedFlow` does not.",
                 "voice": "In the code, the board is a state flow. It drops an equal value, and a shared flow does not.",
                 "mark": ["board"]},
                {"say": "News is for all. But who does the work?",
                 "mark": ["mill"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "A slip goes on the pin only after the work is done",
            "chips": ["`c.apply(s); history.push(c)`", "Work first, then record", "Bread that nobody took"],
            "uml": UML_C,
            "callout": ["next", "Rule", "Record a command only after it worked."],
            "show": ["ears", "mill", "ern", "pin"],
            "beats": [
                {"say": "For work, Della writes slips: put 12 on the shelf, sell 5. After the work, the slip goes on a metal pin.",
                 "voice": "For work, Della writes slips: put twelve on the shelf, sell five. After the work, the slip goes on a metal pin.",
                 "mark": ["pin"], "set": {"pin": {"slips": ["put 12", "sell 5"]}}, "move": [["mp", "req", 2000], ["mp", "req", 4200]]},
                {"say": "One helper puts the slip on the pin first. Then the shelf is too empty, and the sale fails.",
                 "mark": ["pin"], "set": {"pin": {"slips": ["put 12", "sell 5", "sell 40"], "bad": 2}}, "move": [["mp", "kill", 1000]]},
                {"say": "He takes the top slip to undo it, and he puts back 40 breads that nobody took.",
                 "voice": "He takes the top slip to undo it, and he puts back forty breads that nobody took.",
                 "mark": ["mill"], "notes": [["left", "record first: 47 after one undo", "danger"]]},
                {"say": "In the code, a slip is a command, and the pin is the history. Record it only after it worked.",
                 "mark": ["pin"], "set": {"pin": {"slips": ["put 12", "sell 5"], "bad": None}}, "notes": [["right", "record after: 12 after one undo", "mint"]], "uml": ["cmd", "h", "inv.history"]},
                {"say": "And the slip for Ernest must go down to the valley.",
                 "mark": ["ern"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "The slip comes two times, and Ernest looks at the number",
            "chips": ["`if (!done.add(order))`", "Save it, then send it", "Four breads for an order of two"],
            "show": ["ears", "mill", "ern", "pin"],
            "set": {"pin": {"name": "Pin: the outbox"}},
            "beats": [
                {"say": "A storm comes. An order for 2 breads is on the pin, so it is not lost.",
                 "voice": "A storm comes. An order for two breads is on the pin, so it is not lost.",
                 "mark": ["pin"], "set": {"pin": {"slips": ["bake 2"]}}},
                {"say": "The messenger brings the slip to Ernest, but the storm stops him before he makes his mark. So he brings it again.",
                 "mark": ["ern"], "move": [["mr", "req", 900], ["mr", "req", 4600]]},
                {"say": "Ernest bakes 4 breads. With the mark first, the storm can take the slip, and he bakes none.",
                 "voice": "Ernest bakes four breads. With the mark first, the storm can take the slip, and he bakes none.",
                 "mark": ["ern"], "set": {"ern": {"state": "work"}}, "notes": [["left", "no check: 4 for an order of 2", "danger"]]},
                {"say": "So he writes down each order number. The second slip has a number that he knows, and the customer gets two.",
                 "mark": ["ern"], "move": [["mr", "req", 700], ["mr", "back", 2800, "back"]], "notes": [["right", "with the check: 2", "mint"]]},
                {"say": "In your code, which listener does work that must not be lost?",
                 "mark": ["ears"]},
            ],
        },
    ],
}
