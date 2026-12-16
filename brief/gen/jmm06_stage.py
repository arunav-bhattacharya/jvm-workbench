"""The stage of lesson jmm-06: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/jmm06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       a small island in winter, and the mail boat that is the only way to it.
  The people      Leah, who packs the parcels on the land, Meg, the doctor on the island, and Karl, the doctor on a second island.
  The stake       a child on the island is ill, and the medicine must be there when the note says that it is there.
  The search      each label of the boat company is one promise. Which promise does this parcel need?
  The first fix   the label "sure" on the note. It arrives, and it arrives before the medicine. A test in summer does not show it.
  The turn        the label "first": each earlier parcel arrives before this one, and Meg signs for it.
  The return      Leah compares the labels, and she takes the plain good one, the book. The note comes after the medicine, and the child
                  sleeps. Which VarHandle in your code has a measurement behind it?

What each object is in code: a parcel is one write, its label is the access mode, the boat is the memory system (compiler and processor),
Leah is the writer thread, Meg is the reader thread, "sure" is opaque, "first" is release, and "book" is volatile.
Each number in the text below is a number of the lesson text.

How code is said: `VarHandle` is "var handle", `volatile` is "volatile", `setRelease` is "set release".

The boat is in the middle. Leah is at the upper left, and Meg is at the lower right.
"""

# "write" is a parcel, "ping" is a look for a parcel, "kill" is a parcel that comes too late

LEAH = {"shirt": "pink", "skin": "light", "hair": "#a5632f", "bun": True, "face": "right", "sign": "Shop"}
MEG = {"shirt": "green", "skin": "deep", "hair": "#2a211b", "glasses": True, "face": "left"}
KARL = {"shirt": "yellow", "skin": "mid", "hair": "#8a8f99", "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric sea with a mail boat in the middle. A shop clerk with parcels stands on one side, and a doctor on an island "
           "stands on the other side. The parcels have labels.",
    "legend": [["a parcel", "write"], ["a look for a parcel", "ping"], ["a parcel that comes too late", "kill"]],
    "view": {"wide": [-350, -200, 700, 414], "phone": [-170, -214, 340, 424]},
    "slots": {
        "left": {"wide": [-196, -180], "phone": [0, -196]},
        "right": {"wide": [196, -180], "phone": [0, -165]},
        "low": {"wide": [0, 190], "phone": [0, 192]},
    },
    "things": {
        "leah": {"kind": "ServiceDesk", "at": [-13, 0], "phone": [-8, 0], "name": "Leah", "opts": LEAH},
        "karl": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Karl", "opts": KARL},
        "boat": {"kind": "Ship", "at": [0, 0], "phone": [0, 0], "name": "Mail boat"},
        "meg": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Meg", "opts": MEG},
        "med": {"kind": "Parcel", "at": [0, 13], "phone": [0, 8], "name": "Medicine", "tag": "over"},
        "note": {"kind": "Parcel", "at": [0, -13], "phone": [0, -8], "name": "Note"},
        "book": {"kind": "Ledger", "at": [0, 13], "phone": [0, 8], "name": "Central book", "tag": "over"},
        "board": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Season", "tag": "over", "opts": {"rows": ["summer", "0 late"]}},
    },
    "links": {
        "lb": ["leah", "boat"], "kb": ["karl", "boat", {"variant": "dashed"}],
        "bm": ["boat", "meg"],
        "mb": ["med", "boat"], "nb": ["note", "boat"],
        "bb": ["boat", "book", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the mode is on the access
            "part": 0,
            "title": "The captain reads the label, and not the box",
            "chips": ["`CLOSED.get(shop)`", "The call names the access mode", "A plain read of a volatile field"],
            "show": ["leah", "boat", "meg", "med"],
            "set": {"boat": {"load": False}},
            "beats": [
                {"say": "It is winter, and the mail boat is the only way to the island. A child is ill there.",
                 "mark": ["boat"]},
                {"say": "Leah packs medicine for Meg, the doctor. She writes the word urgent on the box itself.",
                 "mark": ["med"], "move": [["mb", "write", 900]]},
                {"say": "But the captain reads only the label on the string, and Leah forgot it. So the box lies in the harbor, and Meg waits.",
                 "mark": ["meg"], "move": [["bm", "ping", 3800, "back"]],
                 "notes": [["low", "still in its loop 3 s after the write? true", "danger"]]},
                {"say": "In the code, the box is a `volatile` field, and the label is the method of a `VarHandle`. The label wins.",
                 "voice": "In the code, the box is a volatile field, and the label is the method of a var handle. The label wins.",
                 "mark": ["med"]},
                {"say": "Which labels does the boat company have?", "mark": ["boat"]},
            ],
        },
        {   # chapter 2, part 2: four modes
            "part": 1,
            "title": "Four labels, and each one adds one promise",
            "chips": ["`setOpaque`, `setRelease`...", "Each mode adds one promise", "Two threads read 0"],
            "show": ["karl", "boat", "meg", "note", "book"],
            "set": {"note": {"name": "Letter"}, "boat": {"load": False}},
            "beats": [
                {"say": "No label promises nothing. Sure means that this parcel arrives.",
                 "mark": ["note"], "set": {"note": {"label": "sure", "tone": "sand"}}},
                {"say": "First means that each earlier parcel arrives before this one. Book means that the captain writes it into one central book, for all islands.",
                 "mark": ["book"], "set": {"note": {"label": "first", "tone": "mint"}}, "move": [["bb", "write", 4200]]},
                {"say": "Who needs a book? Meg and Karl are doctors on two islands.",
                 "mark": ["karl", "meg"]},
                {"say": "Each one sends a letter, and then asks for a letter from the other. With the label first, both can hear no.",
                 "mark": ["karl", "meg"], "move": [["nb", "write", 400], ["kb", "ping", 2300], ["bm", "ping", 2300, "back"]],
                 "notes": [["left", "release/acquire: both read 0 in 1 to 168", "danger"], ["right", "volatile: both read 0 in 0", "mint"]]},
                {"say": "In the code, the labels are plain, opaque, release and volatile. But Meg must also look at the sea.", "mark": ["meg"]},
            ],
        },
        {   # chapter 3, part 3: a loop needs opaque
            "part": 2,
            "title": "Meg says no boat, and she did not look",
            "chips": ["`ITEM.getOpaque(this)`", "Each read in the loop happens", "A plain loop stops at one value"],
            "show": ["leah", "boat", "meg", "med"],
            "beats": [
                {"say": "Meg stands at her window, and she looks for the boat again and again.",
                 "mark": ["meg"], "move": [["bm", "ping", 500, "back"], ["bm", "ping", 2000, "back"]]},
                {"say": "After many empty looks, she gets used to it. She says that there is no boat, and does not lift her head.",
                 "mark": ["meg"]},
                {"say": "The boat stands in front of her house, and the box stays on board.",
                 "mark": ["boat"], "set": {"boat": {"load": True}},
                 "notes": [["left", "plain: stuck after 52,816 handoffs", "danger"]]},
                {"say": "So a look needs a label too. With the label sure, she lifts her head each time, and she gets the box.",
                 "mark": ["med"], "set": {"med": {"label": "sure", "tone": "sand"}}, "move": [["bm", "ping", 1700, "back"], ["bm", "write", 3700]],
                 "notes": [["right", "opaque: 24,912,530 transfers in 3 s", "mint"]]},
                {"say": "In the code, this is a loop that reads a shared field. And if two parcels belong together?", "mark": ["meg"]},
            ],
        },
        {   # chapter 4, part 4: release and acquire. The fix that fails, and the turn
            "part": 3,
            "title": "The note is on the island, and the medicine is still at sea",
            "chips": ["`READY.setRelease(report, true)`", "The flag brings the data", "The flag comes before the data"],
            "callout": ["next", "Rule", "Release and acquire the same variable."],
            "show": ["leah", "boat", "meg", "med", "note"],
            "set": {"med": {}, "note": {"label": "sure", "tone": "sand"}},
            "beats": [
                {"say": "Leah sends the medicine, and then a note: the box is there, give it to the child now.",
                 "mark": ["note"], "move": [["mb", "write", 600], ["nb", "write", 2000]]},
                {"say": "She puts the label sure on the note. The note arrives, and the medicine does not.",
                 "mark": ["med"], "set": {"med": {"empty": True}}, "move": [["bm", "write", 2100], ["mb", "kill", 4000]],
                 "notes": [["left", "opaque: 646 to 2,420 times in a run", "danger"]]},
                {"say": "Meg opens an empty cupboard. Sure is a promise for one parcel, and it says nothing about the other one.",
                 "mark": ["meg"]},
                {"say": "So the note gets the label first, and Meg signs for it. Now each earlier parcel is there before the note.",
                 "mark": ["note"], "set": {"note": {"label": "first", "tone": "mint"}, "med": {"empty": False}}, "move": [["mb", "write", 400], ["nb", "write", 1500], ["bm", "write", 2900]],
                 "notes": [["right", "release/acquire: 0 times", "mint"]]},
                {"say": "In the code, the note is a flag. But was the bad label not tested?", "mark": ["note"]},
            ],
        },
        {   # chapter 5, part 5: a test on one computer
            "part": 4,
            "title": "In summer, the wrong label is correct each time",
            "chips": ["`-XX:TieredStopAtLevel=1`", "The same code, no fault", "Correct on x86, wrong on ARM"],
            "show": ["leah", "boat", "meg", "board", "note"],
            "set": {"note": {"label": "sure", "tone": "sand"}},
            "beats": [
                {"say": "Yes, Leah tested it, in summer. The sea was calm, and each note came after its box.",
                 "mark": ["board"], "move": [["nb", "write", 1600], ["bm", "write", 3000]],
                 "notes": [["left", "only C1: opaque 0 in 9 runs", "mint"]]},
                {"say": "Then came the winter, with ice and a second route. The same label failed on the first day.",
                 "mark": ["board"], "set": {"board": {"rows": ["winter", "late"]}}, "move": [["nb", "kill", 2600]],
                 "notes": [["right", "default setting: opaque 1,386", "danger"]]},
                {"say": "In the code, the season is the compiler and the processor. They decide if a missing promise shows.",
                 "mark": ["board"]},
                {"say": "So a clean test proves no label. Read what the label promises, and test with jcstress on two kinds of processor.",
                 "voice": "So a clean test proves no label. Read what the label promises, and test with the tool J C stress on two kinds of processor.",
                 "mark": ["note"]},
                {"say": "Leah is tired of clever labels. Which one is the cheapest?", "mark": ["leah"]},
            ],
        },
        {   # chapter 6, part 6: measure, and the return
            "part": 5,
            "title": "The weaker label was slower, so Leah takes the book",
            "chips": ["`setRelease`, `setVolatile`", "Weaker is not always faster", "A clever mode with no number"],
            "show": ["leah", "boat", "meg", "med", "note"],
            "set": {"med": {"label": "book", "tone": "violet"}, "note": {"label": "first", "tone": "mint"}},
            "beats": [
                {"say": "She takes the time of two labels, and expects that the weaker one is faster.",
                 "mark": ["med", "note"], "move": [["mb", "write", 600], ["nb", "write", 600]]},
                {"say": "It is not. On this boat, the label first took two times the time of the label book.",
                 "mark": ["note"],
                 "notes": [["left", "setVolatile: 30 ms", "mint"], ["right", "setRelease: 61 ms", "danger"]]},
                {"say": "In the code, start with a ready-made concurrent class, then `volatile`, then a lock. A `VarHandle` comes last, after a measurement.",
                 "voice": "In the code, start with a ready-made concurrent class, then volatile, then a lock. A var handle comes last, after a measurement.",
                 "mark": ["boat"]},
                {"say": "That evening, the box and the note go into the book. Meg reads the note, the box is there, and the child sleeps.",
                 "mark": ["meg"], "set": {"note": {"label": "book", "tone": "violet"}}, "move": [["mb", "write", 300], ["nb", "write", 1400], ["bm", "write", 2700]]},
                {"say": "Does a var handle in your code have a measurement behind it?", "mark": ["leah"]},
            ],
        },
    ],
}
