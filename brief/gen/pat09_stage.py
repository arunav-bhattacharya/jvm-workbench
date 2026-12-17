"""The stage of lesson pat-09, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat09.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your teapot shop in an old town.
  The people      Edna, who bought a teapot, Nathan, the assistant, and Vivian, the manager.
  The stake       Edna cancels her order, and the van brings the teapot. And the teapot has a crack.
  The search      who knows all the rules of an order, and who can answer a complaint?
  The first fix   try again at the front of the line when the office is busy. Edna gets two new teapots for one complaint.
  The turn        one card with all the rules, one line of people where each answers or passes on, and a book that always gets its line.
  The return      Edna drinks her tea from one good teapot, and the book has each visit. Which `default` answers for a new state in your code?

What each object is in code: the board has the states of an order, the card over it is the transition function, the people are handlers, the
book is a handler that writes after the reply, and the locked cash box is an exception.
Each number in the text below is a number of the lesson text.

How code is said: `default` is "default", `next` is "next", `finally` is "finally", `null` is "null".

Nathan is in the middle, between Edna and Vivian. The board or the book is at the upper right, and the teapot is at the lower left.
"""

import pathlib as _pl, sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from pat09_uml import state, chain
# the "In the code" beat of a chapter shows the UML class diagram of its pattern in place of the shop (key "uml" of the
# beat: the parts that the voice names). The picture has no mark of its own: the beat marks it.
UML_S = {"svg": state(True, mark=()), "phone": state(False, mark=())}
UML_C = {"svg": chain(True, mark=()), "phone": chain(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric teapot shop. An assistant sits at a desk between an old customer and the desk of the manager. A board with five columns stands behind him, and a teapot is on a table.",
    "legend": [["a complaint", "req"], ["an answer", "back"], ["an error", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "edna": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Edna", "tag": "over", "opts": {"shirt": "pink", "skin": "light", "hair": "#8d8d93", "bun": True, "glasses": True, "face": "right"}},
        "nat": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Nathan", "opts": {"sign": "to 5.00", "clerk": True}},
        "viv": {"kind": "StampDesk", "at": [13, 0], "phone": [9, -1], "name": "Vivian: to 50.00", "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "bun": True, "paper": True}},
        "plan": {"kind": "PlanBoard", "at": [0, 13], "phone": [-1, 9], "name": "Board of the orders", "tag": "over", "opts": {"at": 1}},
        "book": {"kind": "Ledger", "at": [0, 13], "phone": [-1, 9], "name": "Book of complaints", "tag": "over"},
        "pot": {"kind": "Teapot", "at": [0, -13], "phone": [1, -9], "name": "Teapot"},
    },
    "links": {
        "en": ["edna", "nat"],
        "nv": ["nat", "viv"],
        "np": ["nat", "plan"],
        "nb": ["nat", "book"],
        "pn": ["pot", "nat", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Edna cancels the order, and the van still brings the teapot",
            "chips": ["`next(state, event)`", "One function has all rules", "A button that forgets the van"],
            "show": ["edna", "nat", "plan", "pot"],
            "uml": UML_S,
            "beats": [
                {"say": "Edna ordered a teapot, and then she cancels it. Nathan moves her card to the last column.",
                 "mark": ["edna"], "set": {"plan": {"at": 5}}, "move": [["en", "req", 1600], ["np", "req", 3700]]},
                {"say": "But the teapot was in the van already. The driver delivers it, and the card moves again.",
                 "mark": ["plan"], "set": {"plan": {"at": 4, "bad": True}}, "notes": [["left", "cancel on the road: accepted", "danger"]]},
                {"say": "Each button of the shop knew only its own rule. So you hang one card over the board, with all the moves.",
                 "mark": ["plan"], "set": {"plan": {"at": 3, "bad": False}}},
                {"say": "In the code, the card is one function. It takes the state and the event, and it gives the next state.",
                 "mark": ["plan"], "uml": ["ctx.transition", "st", "ev", "s"], "notes": [["right", "cancel on the road: refused", "mint"]]},
                {"say": "Now the shop gets a sixth place for a card.",
                 "mark": ["nat"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "A new column comes, and the old label is wrong",
            "chips": ["A `switch` with no `default`", "The compiler lists the work", "A quiet, wrong label"],
            "callout": ["next", "Rule", "Write no `default` on a `switch` over your own states."],
            "show": ["edna", "nat", "plan", "pot"],
            "beats": [
                {"say": "Some returns must wait, so you add the column: on hold. Which labels and rules must change now?",
                 "mark": ["plan"]},
                {"say": "Nathan has a label for all that he does not know: it is in the bin. So the board says that of Edna's parcel.",
                 "mark": ["plan"], "set": {"plan": {"at": 5, "bad": True, "card": "in bin"}}, "notes": [["left", "with a default: no build error", "danger"]]},
                {"say": "She reads it, and she is not pleased. Her parcel is on a shelf, and it waits.",
                 "mark": ["edna"], "move": [["en", "kill", 700, "back"]]},
                {"say": "In the code, his label is a `default`. Without it, the build stops at each place that needs a rule.",
                 "voice": "In the code, his label is a default. Without it, the build stops at each place that needs a rule.",
                 "mark": ["nat"], "set": {"plan": {"bad": False, "card": "on hold"}}, "notes": [["right", "with no default: 2 build errors", "mint"]]},
                {"say": "Then Edna opens the parcel, and the teapot has a crack.",
                 "mark": ["pot"], "set": {"pot": {"crack": True}}},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "Nathan cannot answer it, so he asks Vivian",
            "chips": ["`next.passOn(c)`", "Answer, or pass it on", "A reply that does not come back"],
            "show": ["edna", "nat", "viv", "book", "pot"],
            "uml": UML_C,
            "set": {"pot": {"crack": True}},
            "beats": [
                {"say": "She comes to the counter. Nathan can settle 5.00 or less, and this teapot cost more.",
                 "voice": "She comes to the counter. Nathan can settle five or less, and this teapot cost more.",
                 "mark": ["edna"], "move": [["en", "req", 1200]]},
                {"say": "So he says: one moment, and he passes it on to Vivian, the manager. She can go up to 50.00, and she says yes.",
                 "voice": "So he says: one moment, and he passes it on to Vivian, the manager. She can go up to fifty, and she says yes.",
                 "mark": ["viv"], "move": [["nv", "req", 1600], ["nv", "back", 5500, "back"]]},
                {"say": "The answer comes back through Nathan. On its way, it goes into the book.",
                 "mark": ["book"], "move": [["nb", "req", 2900], ["en", "back", 4400, "back"]], "notes": [["left", "after next: the reply is there", "plain"]]},
                {"say": "In the code, this is a chain of handlers. Each one gives an answer, or it calls `next`, the rest of the chain.",
                 "voice": "In the code, this is a chain of handlers. Each one gives an answer, or it calls next, the rest of the chain.",
                 "mark": ["nat"], "uml": ["h", "next", "c"]},
                {"say": "More people join this line. Does their order count?",
                 "mark": ["nat"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "The wrong order uses up Edna's only complaint",
            "chips": ["`List.of(receipt, once, ...)`", "The list gives the order", "A check that writes too early"],
            "show": ["edna", "nat", "viv", "book", "pot"],
            "set": {"pot": {"crack": True}},
            "beats": [
                {"say": "It does. One check wants a receipt, and one check permits one complaint for each order.",
                 "mark": ["nat"]},
                {"say": "Edna forgot her receipt. The first check wrote down her number, and the second one sent her home.",
                 "mark": ["edna"], "move": [["en", "req", 900], ["en", "kill", 4100, "back"]]},
                {"say": "She comes back with the receipt, and she hears: we sorted this already. Nobody did.",
                 "mark": ["edna"], "move": [["en", "req", 700], ["en", "kill", 3000, "back"]], "notes": [["left", "write first: 1 of 2 is sorted", "danger"]]},
                {"say": "So first the checks that only read, and then the checks that write. No compiler finds this error.",
                 "mark": ["book"], "notes": [["right", "read first: 2 of 2 are sorted", "mint"]]},
                {"say": "Now Vivian says yes, and she calls the head office. The line is busy.",
                 "mark": ["viv"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "The whole line starts again, and Edna gets two teapots",
            "chips": ["`next`: call it one time", "`next` is the full rest", "A `null` in place of an answer"],
            "show": ["edna", "nat", "viv", "book", "pot"],
            "set": {"pot": {"crack": True}},
            "beats": [
                {"say": "Nathan is kind, so he tries again. But he starts the full line again, from the front.",
                 "mark": ["nat"], "move": [["nv", "req", 1500], ["nv", "kill", 2700, "back"], ["nv", "req", 4000]]},
                {"say": "Each time, a person in the line puts a new teapot in the post. So Edna gets two.",
                 "mark": ["pot"], "set": {"pot": {"crack": False, "n": 2}}, "notes": [["left", "retry first: 2 sent", "danger"]]},
                {"say": "In the code, `next` is not the next person. It is the full rest of the chain.",
                 "voice": "In the code, next is not the next person. It is the full rest of the chain.",
                 "mark": ["nat"]},
                {"say": "Put the retry directly in front of the one call that it repeats. And a handler never answers with nothing.",
                 "mark": ["viv"], "set": {"pot": {"n": 1}}, "move": [["nv", "req", 900]], "notes": [["right", "retry last: 1 sent", "mint"]]},
                {"say": "Then one morning, Vivian finds no answer at all. The cash box is locked.",
                 "mark": ["viv"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "The cash box is locked, and the book still has its line",
            "chips": ["`finally { lines.add(...) }`", "It runs after an exception", "A visit that nobody sees"],
            "show": ["edna", "nat", "viv", "book", "pot"],
            "set": {"pot": {"crack": True}},
            "beats": [
                {"say": "The bad news goes back through the line, and it goes past the book. The page stays empty.",
                 "mark": ["book"], "move": [["nv", "kill", 500, "back"], ["en", "kill", 2500, "back"]], "notes": [["left", "plain book: no line", "danger"]]},
                {"say": "Nobody knows that Edna was there. And you want to read about that visit.",
                 "mark": ["edna"]},
                {"say": "In the code, the bad news is an exception, and it skips the lines after `next`. So write in a `finally` block.",
                 "voice": "In the code, the bad news is an exception, and it skips the lines after next. So write in a finally block.",
                 "mark": ["book"], "move": [["nb", "req", 4600]], "notes": [["right", "with finally: 1 line", "mint"]]},
                {"say": "The next day, the box is open. Edna drinks her tea from one good teapot, and the book has each visit.",
                 "mark": ["pot"], "set": {"pot": {"crack": False}}},
                {"say": "In your code, which `default` gives an answer for a state that is new?",
                 "voice": "In your code, which default gives an answer for a state that is new?",
                 "mark": ["nat"]},
            ],
        },
    ],
}
