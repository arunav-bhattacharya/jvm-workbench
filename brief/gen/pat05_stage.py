"""The stage of lesson pat-05, one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your old town with its walls and gates, on the day of the market.
  The people      Edmund, the mayor, Hetty, who writes at a gate, and Seth, a farmer with a cart.
  The stake       a sign promises Seth a toll of 8.00 at most, and he pays 11.00.
  The search      which gate adds the money, who sees a knock, and who answers for the mayor?
  The first fix   one gatekeeper learns the job from the old one, and he counts each cart two times.
  The turn        each gate has one rule and its correct place, and one porter answers for all doors of the town hall.
  The return      the gate with the limit is the last one, and Seth pays 8.00. Which of your calls never pass the door?

What each object is in code: a gate is a decorator, the town hall is the object in the layers, Hetty's book is a log, the porter is a
dynamic proxy, and the inner door is a call through `this`.
Each number in the text below is a number of the lesson text.

How code is said: `by` is "by", `this` is "this", 8.00 is "eight", 11.00 is "eleven".

The gate is in the middle, between Seth and the town hall. Hetty or the porter is at the upper right, the book is at the lower left.
"""

import pathlib as _pl, sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from pat05_uml import decorator, proxy
# the "In the code" beat of a chapter shows the UML class diagram of its pattern in place of the town (key "uml" of the
# beat: the parts that the voice names). The picture has no mark of its own: the beat marks it.
UML_D = {"svg": decorator(True, mark=()), "phone": decorator(False, mark=())}
UML_P = {"svg": proxy(True, mark=()), "phone": proxy(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric old town. A farmer with a cart stands in front of a gate in a wall. Behind the gate is the town hall with three towers.",
    "legend": [["a cart or a question", "req"], ["an answer", "back"], ["a busy door", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "seth": {"kind": "FarmCart", "at": [-13, 0], "phone": [-9, 1], "name": "Seth", "tag": "over", "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "load": 3}},
        "gate": {"kind": "CastleGate", "at": [0, 0], "phone": [0, 0], "name": "Gate", "opts": {"sign": "toll", "shirt": "purple", "skin": "mid"}},
        "hall": {"kind": "Castle", "at": [13, 0], "phone": [9, -1], "name": "Town hall"},
        "het": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Hetty", "tag": "over", "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "bun": True}},
        "book": {"kind": "Ledger", "at": [0, -13], "phone": [1, -9], "name": "Book"},
        "porter": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Porter", "opts": {"sign": "ask me", "clerk": True}},
    },
    "links": {
        "sg": ["seth", "gate"],
        "gh": ["gate", "hall"],
        "gn": ["gate", "het"],
        "gb": ["gate", "book"],
        "sp": ["seth", "porter"],
        "ph": ["porter", "hall"],
        "pb": ["porter", "book"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "The sign says 8.00 at most, and Seth pays 11.00",
            "chips": ["`new Heavy(inner, 300)`", "One gate, one rule", "The same rules, a wrong order"],
            "callout": ["next", "Rule", "The order of the layers is a part of the behavior. Test it."],
            "show": ["seth", "gate", "hall"],
            "uml": UML_D,
            "beats": [
                {"say": "It is market day in your old town. Each cart goes through the gates, and each gate has one rule.",
                 "mark": ["seth"], "move": [["sg", "req", 2600], ["gh", "req", 4200]]},
                {"say": "One gate takes a toll for the distance, one for a heavy cart. One has the sign: 8.00 at most.",
                 "voice": "One gate takes a toll for the distance, one for a heavy cart. One has the sign: eight at most.",
                 "mark": ["gate"], "set": {"gate": {"sign": "8.00"}}},
                {"say": "Seth reads the sign, and he pays 11.00. The gate for heavy carts comes after the limit.",
                 "voice": "Seth reads the sign, and he pays eleven. The gate for heavy carts comes after the limit.",
                 "mark": ["seth"], "set": {"gate": {"sign": "heavy", "m": "#8fc07a"}}, "move": [["sg", "kill", 3800]], "notes": [["left", "cap inside: 1200, 800, 1100", "danger"]]},
                {"say": "In the code, each gate is a decorator. It asks the object in it, and then it adds its own small job.",
                 "mark": ["gate"], "uml": ["start", "heavy", "cap", "start.inner", "heavy.inner", "cap.inner"]},
                {"say": "So put the limit outside. And what does Hetty see?",
                 "mark": ["gate"], "set": {"gate": {"sign": "8.00", "m": "#f0796d"}}, "notes": [["right", "cap outside: 1200, 1500, 800", "mint"]]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "Hetty writes three knocks inside, and one cart outside",
            "chips": ["`Logging(Retrying(line))`", "Inside: each attempt", "A number with two meanings"],
            "show": ["seth", "gate", "hall", "het", "book"],
            "beats": [
                {"say": "Hetty stands at a gate and writes each knock into a book. The door of the town hall is slow today.",
                 "mark": ["het"], "move": [["gb", "req", 3400]]},
                {"say": "The guard knocks two times, and nobody opens. At the third knock, the door opens.",
                 "mark": ["hall"], "set": {"hall": {"busy": True}}, "move": [["gh", "kill", 500], ["gh", "kill", 1800], ["gh", "req", 3400]]},
                {"say": "Hetty stood behind the guard, so her book has three lines for one cart.",
                 "mark": ["book"], "notes": [["left", "log inside the retry: 3 lines", "plain"]]},
                {"say": "In front of the guard, she writes only one. Both books are correct, and they answer two questions.",
                 "mark": ["het"], "notes": [["right", "log outside the retry: 1 line", "plain"]]},
                {"say": "In the code, an inner decorator sees each attempt, and an outer one sees the call. Then the guard retires.",
                 "mark": ["gate"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "The new guard learns the old habits, and counts each cart twice",
            "chips": ["`class Counting : Set by inner`", "The inner object is alone", "A parent that calls your code"],
            "show": ["seth", "gate", "hall", "book"],
            "set": {"hall": {"busy": False}},
            "beats": [
                {"say": "Hetty's book now counts the carts. The new guard has all the habits of the old one.",
                 "mark": ["gate"]},
                {"say": "The old guard called each cart of a group. So the new one counts the group, and then each cart.",
                 "mark": ["book"], "move": [["gb", "req", 2600], ["gb", "req", 3400], ["gb", "req", 4200]], "notes": [["left", "a subclass: 3 items, added=6", "danger"]]},
                {"say": "The next guard does not learn the habits. He asks the old one, and he counts alone.",
                 "mark": ["gate"], "move": [["gh", "req", 1700]], "notes": [["right", "with by: 3 items, added=3", "mint"]]},
                {"say": "In the code, the first one is a subclass, and the second one uses `by` of Kotlin. The inner object never calls you.",
                 "voice": "In the code, the first one is a subclass, and the second one uses by of Kotlin. The inner object never calls you.",
                 "mark": ["gate"]},
                {"say": "But the town hall has many doors. Does each door need a guard?",
                 "mark": ["hall"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "One porter answers for all doors, and he knocks again",
            "chips": ["`Proxy.newProxyInstance(...)`", "One handler for each method", "The real error in a wrapper"],
            "show": ["seth", "porter", "hall", "book"],
            "set": {"hall": {"busy": False}},
            "uml": UML_P,
            "beats": [
                {"say": "No. You put one porter in front of the town hall, and all questions go to him.",
                 "mark": ["porter"], "move": [["sp", "req", 2600]]},
                {"say": "The mayor's line is busy two times. The porter knocks again, and Seth asks only one time.",
                 "mark": ["porter"], "set": {"hall": {"busy": True}}, "move": [["sp", "req", 300], ["ph", "kill", 1100], ["ph", "kill", 2400], ["ph", "req", 3700], ["sp", "back", 4900, "back"]], "notes": [["left", "1 call outside, 3 calls inside", "mint"]]},
                {"say": "In the code, the porter is a proxy. The JVM makes his class, and you write one handler.",
                 "mark": ["porter"], "uml": ["proxy", "hh", "handler"]},
                {"say": "If the mayor says no, give Seth the words of the mayor, and not the envelope around them.",
                 "mark": ["seth"], "move": [["ph", "kill", 700, "back"], ["sp", "kill", 2100, "back"]], "notes": [["right", "getCause(): the real exception", "sand"]]},
                {"say": "Then Edmund, the mayor, needs a paper from the next room.",
                 "mark": ["hall"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "The mayor walks through the inner door, and no porter sees him",
            "chips": ["`this.pick(first)`", "A call inside the object", "A rule that does not run"],
            "show": ["seth", "porter", "hall", "book"],
            "beats": [
                {"say": "He walks through the door between the rooms. The porter sits outside, so he writes nothing.",
                 "mark": ["hall"], "set": {"hall": {"open": True}}},
                {"say": "Three things occurred in the house, and the porter's book has one line.",
                 "mark": ["book"], "move": [["pb", "req", 700]], "notes": [["left", "3 methods ran, the proxy saw 1", "danger"]]},
                {"say": "In the code, this is a call through `this`. It goes around the proxy, and around each rule in it.",
                 "voice": "In the code, this is a call through this. It goes around the proxy, and around each rule in it.",
                 "mark": ["hall"]},
                {"say": "So the two rooms become two houses, or Seth asks for each paper himself.",
                 "mark": ["porter"], "move": [["sp", "req", 700], ["sp", "req", 2100]], "notes": [["right", "2 calls outside: it saw 2", "mint"]]},
                {"say": "At the last gate, Seth pays 8.00, as the sign says. Which of your calls never pass the door?",
                 "voice": "At the last gate, Seth pays eight, as the sign says. Which of your calls never pass the door?",
                 "mark": ["seth"]},
            ],
        },
    ],
}
