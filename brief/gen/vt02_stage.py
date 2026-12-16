"""The stage of lesson vt-02: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/vt02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your hair salon on a full Saturday, with two hairdressers.
  The people      Tess and Nadia, the hairdressers, and Stella, a customer. You own the salon.
  The stake       Stella's sister marries this evening, and her colour must soak before Tess can go on.
  The search      Tess can help another customer while the colour soaks. But who knows then where Stella's work stopped?
  The first fix   Tess keeps it in her head. She comes back, and she starts from the first step: she washes the hair again.
  The turn        a card for each customer with the exact line where the work stopped. Each free hairdresser can take it.
  The return      a long braid holds one hairdresser, and Stella's card brings the other one. She goes to the wedding with red hair. Which
                  loop in your code never waits?

What each object is in code: a hairdresser is a carrier, a customer with her card is a virtual thread, the lines on the card are its
frames, the colour that soaks is a blocking call, the braid is a loop that calculates, and the cabinet is the heap.
Each number in the text below is a number of the lesson text.

How code is said: `yield` is "yield", `synchronized` is "synchronized".

Stella is in the middle, between Tess and Nadia. Her card is at the upper right.
"""

# "req" is the work on a customer, "write" is a card that moves, "ping" is a clock that rings

TESS = {"shirt": "green", "skin": "light", "hair": "#d9a441", "bun": True, "face": "right"}
NADIA = {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric hair salon. A customer sits in front of a mirror in the middle, with a hairdresser at each side. A card with three "
           "lines stands behind her.",
    "legend": [["work on a customer", "req"], ["a card", "write"], ["a clock that rings", "ping"]],
    "view": {"wide": [-350, -200, 700, 430], "phone": [-170, -214, 340, 444]},
    "slots": {
        "left": {"wide": [-196, -180], "phone": [0, -196]},
        "right": {"wide": [196, -180], "phone": [0, -165]},
        "low": {"wide": [0, 208], "phone": [0, 212]},
    },
    "things": {
        "tess": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Tess", "opts": TESS},
        "stella": {"kind": "SalonChair", "at": [0, 0], "phone": [0, 0], "name": "Stella"},
        "nadia": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Nadia", "opts": NADIA},
        "card": {"kind": "RideCard", "at": [0, 13], "phone": [0, 8], "name": "Stella's card", "tag": "over", "opts": {"name": "Stella", "done": 1}},
        "next": {"kind": "SalonChair", "at": [0, -11], "phone": [0, -8], "name": "Next customer",
                 "opts": {"skin": "deep", "hair": "#3b2a20", "cape": {"top": "#f7e3ea", "side": "#e9b3c6"}}},
        "clock": {"kind": "AlarmClock", "at": [0, 13], "phone": [0, 8], "name": "The wedding", "tag": "over"},
        # chapter 4: Nadia is alone, between the braid and Stella
        "nadia4": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Nadia", "opts": NADIA},
        "braid": {"kind": "SalonChair", "at": [-13, 0], "phone": [-8, 0], "name": "Long braid",
                  "opts": {"state": "braid", "skin": "deep", "hair": "#3b2a20", "cape": {"top": "#f7e3ea", "side": "#e9b3c6"}}},
        "stella4": {"kind": "SalonChair", "at": [12, 0], "phone": [8, 0], "name": "Stella", "opts": {"state": "soak"}},
        "cabinet": {"kind": "Cabinet", "at": [0, -13], "phone": [0, -8], "name": "Cards", "opts": {"open": 1}},
    },
    "links": {
        "ts": ["tess", "stella"], "ns": ["nadia", "stella"],
        "cs": ["card", "stella", {"variant": "dashed"}],
        "nb": ["nadia4", "braid"], "n4": ["nadia4", "stella4", {"variant": "dashed"}], "c4": ["card", "nadia4", {"variant": "dashed"}],
        "xs": ["cabinet", "stella", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the continuation
            "part": 0,
            "title": "Tess comes back, and she starts again from the first line",
            "chips": ["`Continuation.yield(scope)`", "The task stops, and goes on", "Work that starts again"],
            "show": ["tess", "stella", "nadia", "next", "clock"],
            "beats": [
                {"say": "It is a full Saturday in your hair salon. Stella's sister marries this evening, and Stella wants red hair.",
                 "mark": ["stella"]},
                {"say": "Tess puts the colour on, and now it must soak. So Tess helps the next customer.",
                 "mark": ["tess"], "set": {"stella": {"state": "soak"}}, "move": [["ts", "req", 400]]},
                {"say": "When she comes back, she does not know where she stopped. She washes the hair again, and the colour runs out.",
                 "mark": ["stella"], "set": {"stella": {"state": "plain"}}, "move": [["ts", "kill", 900]]},
                {"say": "So you give each customer a card. It has one line for each step, and a mark where the work stopped.",
                 "mark": ["card"], "remove": ["clock"], "add": ["card"], "set": {"stella": {"state": "soak"}}, "move": [["cs", "write", 900]],
                 "notes": [["low", "second run(): items is still 3", "mint"]]},
                {"say": "In the code, the card is a continuation. And who reads it next?", "mark": ["card"]},
            ],
        },
        {   # chapter 2, part 2: mount and unmount
            "part": 1,
            "title": "The colour soaks, and the hairdresser is free",
            "chips": ["`Thread.sleep(50)`", "Unmount, and mount the next one", "One carrier for each core"],
            "show": ["tess", "stella", "nadia", "card", "next"],
            "set": {"stella": {"state": "soak"}},
            "beats": [
                {"say": "You have two hairdressers and many customers. The rule is short: when a colour soaks, put the card down and take another.",
                 "mark": ["tess", "nadia"]},
                {"say": "So nobody stands next to Stella now. Her hair gets red, and that needs no hands.",
                 "mark": ["stella"]},
                {"say": "Her clock rings, and her card goes to the cards that are ready. The next free hairdresser takes it.",
                 "mark": ["card"], "move": [["cs", "ping", 500], ["cs", "write", 2600]],
                 "notes": [["left", "8 sleeps of 50 ms: 74 ms in all", "mint"]]},
                {"say": "In the code, a hairdresser is a carrier, and a customer is a virtual thread. To take a card is to mount it.",
                 "mark": ["tess", "stella"],
                 "notes": [["right", "24 virtual threads, 12 carriers", "sand"]]},
                {"say": "And if the next free one is not Tess?", "mark": ["nadia"]},
            ],
        },
        {   # chapter 3, part 3: wake on any carrier
            "part": 2,
            "title": "Nadia goes on where Tess stopped",
            "chips": ["`Thread.currentThread()`", "It wakes on any free carrier", "Code that counts on one carrier"],
            "show": ["tess", "stella", "nadia", "card", "next"],
            "set": {"stella": {"state": "soak"}},
            "beats": [
                {"say": "It is Nadia. She reads the card, she finds the mark, and she goes on from that line.",
                 "mark": ["nadia"], "set": {"card": {"done": 2}}, "move": [["cs", "write", 1300], ["ns", "req", 3200]],
                 "notes": [["left", "before the sleep: worker-1", "plain"], ["right", "after the sleep: worker-6", "plain"]]},
                {"say": "Stella has her eyes shut, and she feels no change. It is the same chair and the same card.",
                 "mark": ["stella"]},
                {"say": "But she told Tess, and only Tess, that she wants it short. Nadia does not know that.",
                 "mark": ["tess"], "move": [["ts", "ping", 500, "back"]]},
                {"say": "So write on the card what must stay. In the code, a virtual thread does not see the values of its carrier.",
                 "mark": ["card"], "move": [["cs", "write", 400, "back"]]},
                {"say": "Now it is four o'clock, and a customer asks for a very long braid.", "mark": ["next"], "set": {"next": {"state": "braid"}}},
            ],
        },
        {   # chapter 4, part 4: what keeps the carrier
            "part": 3,
            "title": "The long braid keeps Nadia, and Stella's clock rings",
            "chips": ["A loop that calculates", "It keeps the carrier", "The others wait for a carrier"],
            "callout": ["next", "Rule", "Only a blocking call gives the carrier back."],
            "show": ["braid", "stella4", "nadia4", "card"],
            "set": {"card": {"done": 2}},
            "beats": [
                {"say": "Tess eats her lunch, so Nadia is alone. And a braid has no pause: her hands are always busy.",
                 "mark": ["nadia4"], "move": [["nb", "req", 2400]]},
                {"say": "Stella's clock rings, and nobody comes. The salon has no rule that takes Nadia from a braid.",
                 "mark": ["stella4"], "move": [["n4", "ping", 500, "back"]],
                 "notes": [["left", "a loop: B waits 175 ms for the carrier", "danger"]]},
                {"say": "In the code, the braid is a loop that calculates. The scheduler never takes a carrier from it.",
                 "mark": ["braid"]},
                {"say": "A sleep, a queue, a lock or a socket is different. There, the hands are free at once.",
                 "mark": ["nadia4"],
                 "notes": [["right", "a sleep or a socket: 0 to 2 ms", "mint"]]},
                {"say": "So Nadia stops after each part of the braid. Where are all the cards that wait?", "mark": ["card"]},
            ],
        },
        {   # chapter 5, part 5: the frames on the heap, and the return
            "part": 4,
            "title": "A card is small, and it grows with its lines",
            "chips": ["`StackChunk`, on the heap", "The size follows the depth", "A deep stack costs more"],
            "show": ["tess", "stella", "nadia", "card", "cabinet"],
            "set": {"stella": {"state": "soak"}, "card": {"done": 2}},
            "beats": [
                {"say": "They are in a cabinet at the wall. A card is small, so the cabinet holds thousands of them.",
                 "mark": ["cabinet"], "move": [["xs", "write", 900]]},
                {"say": "A hairdresser needs a room of her own for the full day. A card needs only the lines that are on it.",
                 "mark": ["tess", "cabinet"],
                 "notes": [["left", "platform thread: 2 MB of stack", "danger"], ["right", "virtual, depth 1,000: about 19 KB", "mint"]]},
                {"say": "In the code, the cabinet is the heap, and the lines are the frames of the stack.",
                 "mark": ["cabinet"]},
                {"say": "Then Tess takes Stella's card, and cuts the hair short, as it says. Stella leaves for the wedding in time.",
                 "mark": ["stella"], "set": {"stella": {"state": "done"}, "card": {"done": 3}}, "move": [["cs", "write", 400], ["ts", "req", 1700]]},
                {"say": "In your own code, which loop never stops to wait?", "mark": ["nadia"]},
            ],
        },
    ],
}
