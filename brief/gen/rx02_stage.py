"""The stage of lesson rx-02: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/rx02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your tailor's shop, with rolls of cloth, a sewing machine and order forms.
  The people      Greta, who makes the suits, and Howard, who plays the violin.
  The stake       Howard has his first concert, and he needs a black suit for it.
  The search      the form is complete, and Greta does not work. What starts her?
  The first fix   Howard adds a wish and signs. He signs the old form, and the suit comes with no gold buttons.
  The turn        one form, with each wish in it, and one signature.
  The return      Howard stands on the stage in his suit. In your code, which line builds a form that nobody signs?

What each object is in code: the form is a `Mono` (or a `Flux`), a wish on it is an operator, the signature is `subscribe`, Greta is the source,
the suit is the value, the cloth is the data that the source needs, the book in the back room is the log.
Each number in the text below is a number of the lesson text.

How code is said: `Mono` is "a mono", `Flux` is "a flux", `subscribe` is a word, `Mono.just` is "mono just", `fromCallable` is "from callable",
`defer` is a word, `block()` is "block".

The cloth, Greta and Howard stand on one line. The form is at the upper right, and the suit (later the book) is at the lower left.
"""

# "msg" is a form or a signature on its way, "req" is cloth or a suit, "kill" is a failure

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric tailor's shop. A woman sits at a sewing machine in the middle, and a man waits at the right. "
           "Rolls of cloth, an order form and a suit on a stand are around them.",
    "legend": [["a form", "msg"], ["cloth or a suit", "req"], ["a failure", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "cloth": {"kind": "ClothShelf", "at": [-13, 0], "phone": [-8, 0], "name": "Cloth"},
        "greta": {"kind": "TailorTable", "at": [0, 0], "phone": [0, 0], "name": "Greta", "opts": {"shirt": "purple", "skin": "light", "hair": "#8d8d93", "bun": True, "glasses": True, "face": "right"}},
        "howard": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Howard", "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "form": {"kind": "OrderPaper", "at": [0, 13], "phone": [0, 8], "name": "Order form", "tag": "over", "opts": {"lines": 0}},
        "suit": {"kind": "SuitStand", "at": [0, -13], "phone": [0, -8], "name": "Suit", "opts": {"suits": 0}},
        "book": {"kind": "Ledger", "at": [0, -13], "phone": [0, -8], "name": "Log book", "opts": {"rows": 5}},
    },
    "links": {
        "cg": ["cloth", "greta"], "gh": ["greta", "howard"], "fg": ["form", "greta"], "gs": ["greta", "suit"], "gb": ["greta", "book"],
    },
    "steps": [
        {   # chapter 1, part 1: Flux and Mono
            "part": 0,
            "title": "Howard needs one suit, and the shop has two kinds of forms",
            "chips": ["`Mono<T>` and `Flux<T>`", "One item at most, or many", "An empty box in the form"],
            "show": ["cloth", "greta", "howard", "form", "suit"],
            "beats": [
                {"say": "Howard plays the violin, and his first concert comes soon. At your tailor's shop, he orders a black suit.",
                 "mark": ["howard"]},
                {"say": "Greta has two kinds of forms. The short one is for one suit or none, and the long one is for many shirts.",
                 "mark": ["greta", "form"]},
                {"say": "In the code, the short form is a `Mono`, and the long one is a `Flux`. Howard takes the short one.",
                 "voice": "In the code, the short form is a mono, and the long one is a flux. Howard takes the short one.",
                 "mark": ["form"], "set": {"form": {"lines": 1}}, "notes": [["left", "Mono: one item at most", "plain"], ["right", "Flux: zero to many items", "plain"]]},
                {"say": "Each order ends with complete, or with a failure. No suit is empty, and never null.",
                 "mark": ["greta"]},
                {"say": "He starts to write. When does she start to work?", "mark": ["form"], "set": {"form": {"lines": 2}}},
            ],
        },
        {   # chapter 2, part 2: assembly and subscribe
            "part": 1,
            "title": "The form is full, and Greta does not cut the cloth",
            "chips": ["`.subscribe { }`", "The plan first, the work later", "A plan that nobody starts"],
            "callout": ["next", "Rule", "Build a chain, and none of your code runs. The work starts at `subscribe`."],
            "show": ["cloth", "greta", "howard", "form", "suit"],
            "set": {"form": {"lines": 3}},
            "beats": [
                {"say": "Howard writes: black cloth, long sleeves, a white lining. Then he goes home, and for days nothing occurs.",
                 "mark": ["form"], "notes": [["left", "after assembly: map ran 0 times", "danger"]]},
                {"say": "Is Greta lazy? No, the form has no signature, and for her it is only a plan.",
                 "mark": ["greta"]},
                {"say": "He comes back, and he signs. She reads the form from the last line up to the first one.",
                 "mark": ["howard", "form"], "set": {"form": {"signed": True}}, "move": [["fg", "msg", 2200]]},
                {"say": "Then the cloth comes down through each step, and the suit is there.",
                 "mark": ["suit"], "set": {"greta": {"work": True}, "suit": {"suits": 1}}, "move": [["cg", "req", 500], ["gs", "req", 2300]], "notes": [["right", "after subscribe: map ran 3 times", "mint"]]},
                {"say": "In the code, the signature is `subscribe`. Now he wants gold buttons too.",
                 "voice": "In the code, the signature is subscribe. Now he wants gold buttons too.",
                 "mark": ["howard"]},
            ],
        },
        {   # chapter 3, part 3: an operator returns a new Flux. The first fix that fails
            "part": 2,
            "title": "Howard signs the old form, and the buttons are not gold",
            "chips": ["`orderSizes.filter { }`", "A new object, not a change", "A result that nobody keeps"],
            "show": ["cloth", "greta", "howard", "form", "suit"],
            "set": {"form": {"lines": 3}},
            "beats": [
                {"say": "Greta never changes a form. She copies it, adds the gold buttons, and puts the new form behind the old one.",
                 "mark": ["greta"], "set": {"form": {"copy": True}}, "move": [["fg", "msg", 3000, "back"]]},
                {"say": "Howard is in a hurry, and he signs the old form. It is in front of him, and it looks correct.",
                 "mark": ["howard", "form"], "set": {"form": {"signed": True}}, "move": [["fg", "msg", 2600]]},
                {"say": "The suit comes with plain buttons, and nobody gave a warning.",
                 "mark": ["suit"], "set": {"suit": {"suits": 1}, "howard": {"sad": True}}, "move": [["gs", "req", 300]], "notes": [["left", "the filter is lost: all 3 items come", "danger"]]},
                {"say": "In the code, each operator returns a new object. The old one stays as it was.",
                 "mark": ["form"]},
                {"say": "So build one chain, and sign the last form. This time, he signs with much care, and two times.",
                 "mark": ["form"], "set": {"form": {"copy": False, "lines": 4, "gold": True}, "howard": {"sad": False}, "suit": {"suits": 0}}, "notes": [["right", "one chain: source, filter, subscribe", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: cold
            "part": 3,
            "title": "Two signatures on one form, and two suits",
            "chips": ["`block()` is a subscription", "The work runs again", "One order that runs two times"],
            "show": ["cloth", "greta", "howard", "form", "suit"],
            "set": {"form": {"lines": 4, "gold": True, "signed": True}, "suit": {"suits": 1, "gold": True}},
            "beats": [
                {"say": "He signs one time for the book of the shop, and one time for himself. It is the same form.",
                 "mark": ["howard"], "move": [["fg", "msg", 1200], ["fg", "msg", 3600]]},
                {"say": "Greta makes two suits. He must pay for two, and he has one body.",
                 "mark": ["suit"], "set": {"suit": {"suits": 2}, "greta": {"work": True}}, "move": [["gs", "req", 400], ["gs", "req", 1200]], "notes": [["left", "2 subscriptions gave 2 results", "danger"]]},
                {"say": "In the code, this is a cold publisher: it does its work again for each subscriber. Also `block` is a signature.",
                 "voice": "In the code, this is a cold publisher: it does its work again for each subscriber. Also block is a signature.",
                 "mark": ["greta"]},
                {"say": "For a `retry`, that is good, because a new try needs new work. For the book, put a note in the one chain.",
                 "voice": "For a retry, that is good, because a new try needs new work. For the book, put a note in the one chain.",
                 "mark": ["form"], "set": {"suit": {"suits": 1}}, "notes": [["right", "doOnNext: one subscription, one result", "mint"]]},
                {"say": "And when does she buy the cloth?", "mark": ["cloth"]},
            ],
        },
        {   # chapter 5, part 5: just, fromCallable, defer
            "part": 4,
            "title": "The cloth is bought before Howard signs",
            "chips": ["`Mono.fromCallable { }`", "A value now, or a job later", "An old value for everybody"],
            "show": ["cloth", "greta", "howard", "form", "suit"],
            "set": {"form": {"lines": 4, "gold": True}, "cloth": {"rolls": 2}},
            "beats": [
                {"say": "Her helper runs to the market while Howard writes. The form shows the price of today, and he signs days later.",
                 "mark": ["cloth"], "set": {"cloth": {"rolls": 5}}},
                {"say": "Then the price is old, and if he never signs, the cloth is in the shop for nothing.",
                 "mark": ["howard"], "notes": [["left", "just: 1 call before a subscriber", "danger"]]},
                {"say": "In the code, this is `Mono.just` around a call. The call runs while you build the form.",
                 "voice": "In the code, this is mono just around a call. The call runs while you build the form.",
                 "mark": ["form"]},
                {"say": "So write a job on the form, and not its result. `fromCallable` and `defer` buy the cloth after the signature.",
                 "voice": "So write a job on the form, and not its result. From callable and defer buy the cloth after the signature.",
                 "mark": ["greta"], "set": {"form": {"signed": True}}, "move": [["fg", "msg", 4400], ["cg", "req", 5900]], "notes": [["right", "fromCallable: 0 calls at assembly", "mint"]]},
                {"say": "One problem stays: what if the market has no cloth?", "mark": ["cloth"], "set": {"cloth": {"rolls": 0}}},
            ],
        },
        {   # chapter 6, part 6: the error lambda, and the return
            "part": 5,
            "title": "The cloth is out, and only the book knows it",
            "chips": ["`subscribe(onNext, onError)`", "The failure goes to the log", "Code that goes on, with no value"],
            "show": ["cloth", "greta", "howard", "form", "book"],
            "set": {"cloth": {"rolls": 0}, "form": {"lines": 4, "gold": True, "signed": True}},
            "beats": [
                {"say": "Then Greta writes it in a book in the back room. Howard hears nothing, and he waits with his violin.",
                 "mark": ["book"], "move": [["cg", "kill", 300], ["gb", "kill", 1500]]},
                {"say": "In the code, he gave `subscribe` no error lambda. So the failure is a line in the log, and the program goes on.",
                 "voice": "In the code, he gave subscribe no error lambda. So the failure is a line in the log, and the program goes on.",
                 "mark": ["howard"], "notes": [["left", "the log: onErrorDropped", "danger"]]},
                {"say": "So he writes a telephone number on the form: call me when it fails.",
                 "mark": ["form"], "notes": [["right", "with an error lambda: your code knows", "mint"]]},
                {"say": "Greta calls, and he brings cloth from his uncle. At the concert he stands in black, with gold buttons.",
                 "mark": ["howard"], "set": {"cloth": {"rolls": 1}}, "move": [["gh", "msg", 300], ["cg", "req", 3000], ["gh", "req", 4600]]},
                {"say": "In your code, which line builds a form that nobody signs?", "mark": ["form"]},
            ],
        },
    ],
}
