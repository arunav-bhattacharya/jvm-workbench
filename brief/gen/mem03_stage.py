"""The stage of lesson mem-03: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/mem-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your small marina, in the evening before a storm.
  The people      Maggie, the harbour master, and Neil, who has the old boat of his grandfather.
  The stake       the night crew takes each loose boat away. Neil's boat must stay, and the others must not fill the marina.
  The search      which rope holds a boat, and which rope lets it go at the correct time?
  The first fix   rubber ropes for all the guests. They hold too long, and then they all break in one night.
  The turn        look at the rope: who must hold this boat, and who only wants to know it?
  The return      the storm passes, and Neil's boat is there. In your program, which path holds an object that nobody needs?

What each object is in code: the pier is a GC root, a rope is a reference, a boat is an object, the night crew is the garbage collector,
a name card is data in a `WeakHashMap`, the lamp at a place is native memory, the night guard is a `Cleaner`.
Each number in the text below is a number of the lesson text.

How code is said: GC is said letter by letter, `SoftReference` is "a soft reference", `WeakHashMap` is "a weak hash map",
`close` is a word, `Cleaner` is "a cleaner".

Neil's boat, the pier and the night crew stand on one line. The ring of three boats is at the upper right, with no line to the pier.
The guest boat is at the lower left.
"""

# "req" is the walk of the crew along a rope, "kill" is a rope that breaks, "msg" is a message

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric marina. A harbour master stands on a wooden pier, with a sailing boat on each side of her. "
           "Three small boats are tied only to each other, and a red crew boat waits at the right.",
    "legend": [["the crew follows a rope", "req"], ["a rope breaks", "kill"], ["a message", "msg"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "neil": {"kind": "SailBoat", "at": [-13, 0], "phone": [-9, 0], "name": "Neil's boat"},
        "pier": {"kind": "Pier", "at": [0, 0], "phone": [0, 0], "name": "Maggie's pier", "opts": {"shirt": "yellow", "skin": "light", "hair": "#8a4b2a", "bun": True}},
        "crew": {"kind": "Ship", "at": [13, 0], "phone": [8, 0], "name": "Night crew", "opts": {"mat": {"top": "#f0796d", "side": "#b84a40"}}},
        "ring": {"kind": "BoatRing", "at": [0, 13], "phone": [0, 8], "name": "Three boats", "tag": "over"},
        "guest": {"kind": "SailBoat", "at": [0, -13], "phone": [0, -9], "name": "Guest boat", "opts": {"mat": {"top": "#b9d6f3", "side": "#5d8fc7"}, "sail": "#fbe3ec"}},
    },
    "links": {
        "pn": ["pier", "neil"], "pg": ["pier", "guest"], "cp": ["crew", "pier"],
    },
    "steps": [
        {   # chapter 1, part 1: reachability
            "part": 0,
            "title": "A storm comes, and the night crew takes each loose boat away",
            "chips": ["Roots: fields and variables", "Can a root reach this object?", "A plan that needs the GC time"],
            "show": ["neil", "pier", "crew", "ring", "guest"],
            "beats": [
                {"say": "A storm comes to your marina. The night crew takes away each boat that nothing holds.",
                 "mark": ["crew"]},
                {"say": "Neil is afraid for the old boat of his grandfather. Maggie, the harbour master, tells him about the crew.",
                 "mark": ["neil"]},
                {"say": "They start at the pier, and they follow each rope. A boat that they find stays.",
                 "mark": ["pier"], "move": [["cp", "req", 300], ["pn", "req", 1700], ["pg", "req", 1700]], "notes": [["right", "a static field, a local variable: kept", "mint"]]},
                {"say": "Those three boats are tied, but only to each other. The crew takes them all.",
                 "mark": ["ring"], "set": {"ring": {"gone": True}}, "notes": [["left", "a ring of three: collected", "danger"]]},
                {"say": "In the code, the pier is a root, a rope is a reference, and the crew is the garbage collector. Is Neil's rope good?",
                 "mark": ["pier"]},
            ],
        },
        {   # chapter 2, part 2: the four kinds
            "part": 1,
            "title": "Four kinds of rope, from steel to a small bell",
            "chips": ["`WeakReference(photo)`", "To know it, and not to hold it", "`get()` that gives `null`"],
            "show": ["neil", "pier", "crew", "ring", "guest"],
            "set": {"ring": {"gone": True}},
            "beats": [
                {"say": "Neil has a steel rope. In the code, that is a usual reference, and the collector never cuts it.",
                 "mark": ["neil"], "move": [["pn", "req", 600]]},
                {"say": "A rubber rope is a soft reference: it holds until the marina needs the place.",
                 "mark": ["pier"]},
                {"say": "A thread of wool is a weak reference. You know the boat, but the next crew takes it.",
                 "mark": ["guest"], "move": [["pg", "kill", 3800]], "notes": [["left", "weak: null after one GC", "danger"]]},
                {"say": "And the last one is only a bell. It never shows you the boat, and it rings when the boat is gone.",
                 "mark": ["pier"], "move": [["pg", "msg", 3200, "back"]], "notes": [["right", "phantom: a message on a queue", "plain"]]},
                {"say": "Rubber sounds good for the boats of the guests. So Maggie buys a lot of it.", "mark": ["guest"]},
            ],
        },
        {   # chapter 3, part 3: soft references. The first fix that fails
            "part": 2,
            "title": "Rubber ropes keep the marina full, and then they all break",
            "chips": ["A cache with a maximum size", "Soft: cleared when memory ends", "Everything goes at one moment"],
            "callout": ["warn", "Careful", "A `SoftReference` is no cache. Use one with a maximum size."],
            "show": ["neil", "pier", "crew", "ring", "guest"],
            "beats": [
                {"say": "Now the old boats of all the guests stay. The marina is full, and the crew finds nothing to take.",
                 "mark": ["guest", "ring"], "move": [["cp", "req", 2400]]},
                {"say": "Then a ferry needs one place. All the rubber ropes break in the same minute, and every guest boat is gone.",
                 "mark": ["ring", "guest"], "set": {"ring": {"gone": True}, "guest": {"gone": True}}, "move": [["pg", "kill", 1900]], "notes": [["left", "one photo of 40 MB, and the cache is empty", "danger"]]},
                {"say": "In the code, that is a cache of soft references. It keeps the heap full, and it is empty when you need it most.",
                 "mark": ["pier"]},
                {"say": "So Maggie writes a list with a fixed number of places. The oldest guest leaves first.",
                 "mark": ["pier"], "set": {"guest": {"gone": False}}, "notes": [["right", "a maximum size: you choose it", "mint"]]},
                {"say": "But who reads the names on the boats?", "mark": ["guest"]},
            ],
        },
        {   # chapter 4, part 4: WeakHashMap. The turn
            "part": 3,
            "title": "The name card must leave with its boat",
            "chips": ["`WeakHashMap<Photo, Preview>`", "Data on an object of others", "A value that holds its own key"],
            "show": ["neil", "pier", "crew", "ring", "guest"],
            "set": {"ring": {"gone": True}, "guest": {"card": True}},
            "beats": [
                {"say": "For each guest boat, Maggie has a name card. She ties it with wool, so it does not hold the boat.",
                 "mark": ["guest"]},
                {"say": "In the code, this is a `WeakHashMap`. When the boat is gone, its card goes too.",
                 "voice": "In the code, this is a weak hash map. When the boat is gone, its card goes too.",
                 "mark": ["pier"], "notes": [["right", "previews left: 0", "mint"]]},
                {"say": "But one card has a steel rope to its boat. The pier holds the card, and the card holds the boat.",
                 "mark": ["guest"], "move": [["pg", "req", 2400]], "notes": [["left", "thumbnails left: 1", "danger"]]},
                {"say": "The boat stays for ever, and nobody knows why.",
                 "mark": ["crew"], "move": [["cp", "req", 300], ["pg", "req", 1700]]},
                {"say": "So ask for each rope: must I hold this boat, or do I only want to know it?",
                 "mark": ["pier"]},
            ],
        },
        {   # chapter 5, part 5: close() and Cleaner, and the return
            "part": 4,
            "title": "The boat is gone, and its lamp still burns",
            "chips": ["`close()`, and a `Cleaner`", "The safety net comes late", "An action that holds the object"],
            "show": ["neil", "pier", "crew", "ring", "guest"],
            "set": {"ring": {"gone": True}, "guest": {"gone": True, "lamp": "on"}},
            "beats": [
                {"say": "At the empty place, the lamp still burns. The crew does not see lamps.",
                 "mark": ["guest"]},
                {"say": "In the code, the lamp is native memory. So the owner must switch it off before he leaves: that is `close`.",
                 "voice": "In the code, the lamp is native memory. So the owner must switch it off before he leaves: that is close.",
                 "mark": ["guest"], "set": {"guest": {"lamp": "off"}}, "notes": [["right", "close(): now, and one time", "mint"]]},
                {"say": "A night guard looks for lamps that people forget. That is a `Cleaner`, and it is only the net.",
                 "voice": "A night guard looks for lamps that people forget. That is a cleaner, and it is only the net.",
                 "mark": ["pier"]},
                {"say": "And his note must not be tied to the boat, or that boat never leaves.",
                 "mark": ["pier"], "notes": [["left", "the lambda holds this: 20 GCs, no free", "danger"]]},
                {"say": "The storm passes, and Neil's boat is there. In your program, which rope holds an object that nobody needs?",
                 "mark": ["neil"], "move": [["pn", "req", 600]]},
            ],
        },
    ],
}
