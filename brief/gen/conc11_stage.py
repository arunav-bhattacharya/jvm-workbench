"""The stage of lesson conc-11: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc11.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your ski hire shop at the foot of a mountain, on a morning with much snow.
  The people      Martin, who serves at the counter, and Susan, who changes the prices and prepares the skis.
  The stake       a customer gets a wrong price, and she tells the people behind her in the line.
  The search      each number on the board was correct when Susan wrote it. So where does the wrong price come from?
  The first fix   careful writes, one number after the other. Martin still reads an old price and a new price.
  The turn        share only what does not change: a new board in one move. And what changes, do not share.
  The return      the next morning with snow, each customer gets the correct price. Where does your code set and not remove?

What each object is in code: the price board is a map, Susan is the refresher thread, Martin is a reader thread, a paper with a
list is a record, the pad is a `StringBuilder`, the tray is a `BlockingQueue`, the desk is a pool thread, and the name card on it is
the value of a `ThreadLocal`. Each number in the text below is a number of the lesson text.

How code is said: `volatile` is "volatile", `final` is "final", `List.copyOf` is "list copy of", `StringBuilder` is "string
builder", `ThreadLocal` is "thread local", `remove()` is "remove", ms is "milliseconds".

The thing that people share is in the middle. Martin is at the left and Susan is at the right, as a mirror pair.
"""

# "ping" is a read, "write" is a write, "req" is work that goes on, "poison" is a wrong value

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric ski hire shop. A board with prices stands in the middle. A person at the left reads it, and a person at "
           "the right writes on it.",
    "legend": [["a read", "ping"], ["a write", "write"], ["work", "req"], ["a wrong value", "poison"]],
    "view": {"wide": [-350, -196, 700, 400], "phone": [-170, -208, 340, 432]},
    "slots": {
        "left": {"wide": [-196, -172], "phone": [0, -190]},
        "right": {"wide": [196, -172], "phone": [0, -159]},
        "low": {"wide": [0, 178], "phone": [0, 206]},
    },
    "things": {
        "board": {"kind": "WallBoard", "at": [0, 0], "phone": [0, 0], "name": "Price board", "opts": {"rows": ["skis 1", "boots 1"]}},
        "martin": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Martin", "opts": {"face": "right", "shirt": "blue", "skin": "light", "hair": "#3b2a20", "glasses": True}},
        "susan": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Susan", "opts": {"face": "left", "shirt": "orange", "skin": "mid", "hair": "#1f1a17", "bun": True}},
        "fee": {"kind": "BidBoard", "at": [0, 0], "phone": [0, 0], "name": "Fee card", "opts": {"value": "300"}},
        "offer": {"kind": "WallBoard", "at": [0, 0], "phone": [0, 0], "name": "Offer", "opts": {"rows": ["1 to 9", "10 up"]}},
        "pm": {"kind": "Receipt", "at": [-13, 0], "phone": [-10, 2], "name": "Pad of Martin"},
        "ps": {"kind": "Receipt", "at": [0, 13], "phone": [-2, 10], "name": "Pad of Susan"},
        "pad": {"kind": "Receipt", "at": [0, 0], "phone": [0, 0], "name": "One receipt pad"},
        "tray": {"kind": "LetterTray", "at": [0, 0], "phone": [0, 0], "name": "Orders", "opts": {"letters": 1}},
        "desk": {"kind": "MailDesk", "at": [0, 0], "phone": [0, 0], "name": "Counter"},
        "cust": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Customer", "opts": {"face": "left", "shirt": "green", "skin": "deep", "hair": "#1f1a17"}},
    },
    "links": {
        "mb": ["martin", "board"],
        "sb": ["susan", "board"],
        "mf": ["martin", "fee"],
        "cf": ["cust", "fee"],
        "mo": ["martin", "offer"],
        "co": ["cust", "offer"],
        "mp": ["martin", "pad"],
        "sp": ["susan", "pad"],
        "mt": ["martin", "tray"],
        "st": ["tray", "susan"],
        "md": ["martin", "desk"],
        "sd": ["susan", "desk"],
        "cd": ["cust", "desk"],
    },
    "steps": [
        {   # chapter 1, part 1: the first fix (careful writes) fails, and one new board is the turn
            "part": 0,
            "title": "Susan changes the prices one by one, and Martin reads a mix",
            "chips": ["`prices = Map.copyOf(fresh)`", "One write shows a new map", "Four `put` calls, one by one"],
            "show": ["board", "martin", "susan"],
            "beats": [
                {"say": "Much snow fell, and many people want skis. Susan writes new prices, and Martin reads them.",
                 "mark": ["martin", "susan"],
                 "notes": [["left", "the board is a shared map", "sand"]]},
                {"say": "Susan changes one number after the other, with care. But Martin reads in the middle of it.",
                 "mark": ["susan"], "set": {"board": {"rows": ["!skis 2", "boots 1"], "torn": True}}, "move": [["sb", "write", 400], ["mb", "ping", 3600, "back"]]},
                {"say": "So he tells a customer one old price and one new price. One read in seven was such a mix.",
                 "voice": "So he tells a customer one old price and one new price. One read in seven was such a mix.",
                 "mark": ["board"],
                 "notes": [["low", "716,563 reads saw two versions", "danger"]]},
                {"say": "So Susan makes a new board in the back room, and then she changes the boards in one move.",
                 "mark": ["susan", "board"], "set": {"board": {"rows": ["!skis 2", "!boots 2"], "torn": False}}, "move": [["sb", "write", 2600], ["mb", "ping", 4000, "back"]],
                 "notes": [["low", "an immutable map: 0 mixed reads", "mint"]]},
                {"say": "Martin sees the old board or the new one. But the fee is on a small card.",
                 "mark": ["martin"]},
            ],
        },
        {   # chapter 2, part 2: final fixes the reference, not the object
            "part": 1,
            "title": "The fee card is glued to the counter, and its number still grows",
            "chips": ["`record Money(long cents)`", "`final` fixes the reference", "An object with a setter"],
            "show": ["fee", "martin", "cust"],
            "beats": [
                {"say": "The card shows the delivery fee: 300 cents. You glued it to the counter: that is the word `final`.",
                 "voice": "The card shows the delivery fee: three hundred cents. You glued it to the counter: that is the word final.",
                 "mark": ["fee"]},
                {"say": "Martin has no paper, so he adds each order on that card. After three orders, it shows 3,300.",
                 "voice": "Martin has no paper, so he adds each order on that card. After three orders, it shows three thousand three hundred.",
                 "mark": ["martin"], "set": {"fee": {"value": "3,300", "bad": True}}, "move": [["mf", "write", 700], ["mf", "write", 1900], ["mf", "write", 3100]]},
                {"say": "The third customer pays too much. The glue holds the card in its place, and not the number on it.",
                 "mark": ["cust"], "move": [["cf", "poison", 500, "back"]],
                 "notes": [["low", "static final, and 3,300 cents", "danger"]]},
                {"say": "So the new card is printed, and no pencil can change it. For each total, Martin takes a new paper.",
                 "mark": ["fee"], "set": {"fee": {"value": "300", "bad": False}}, "move": [["mf", "ping", 2600, "back"], ["cf", "req", 4000, "back"]],
                 "notes": [["low", "each total: 1,300, and the fee: 300", "mint"]]},
                {"say": "But what if it contains a different paper?",
                 "mark": ["martin"]},
            ],
        },
        {   # chapter 3, part 3: a record with a list is shallow
            "part": 2,
            "title": "The teacher writes on her paper, and your offer changes",
            "chips": ["`tiers = List.copyOf(tiers)`", "The record keeps its own copy", "A shallow record"],
            "callout": ["warn", "Rule", "Copy each list when it comes in. Final does not protect what is in it."],
            "show": ["offer", "martin", "cust"],
            "set": {"cust": {"name": "Teacher"}},
            "beats": [
                {"say": "A teacher wants skis for her class, and Martin makes an offer: a folder. In the code, it is a record.",
                 "mark": ["offer"], "move": [["mo", "write", 1500]]},
                {"say": "The price list in it is a paper of the teacher, with two lines.",
                 "mark": ["cust"], "move": [["co", "ping", 800, "back"]],
                 "notes": [["left", "the record has her list, not a copy", "plain"]]},
                {"say": "Later, she adds a line: ten or more, for one cent. Now your offer says the same.",
                 "mark": ["offer"], "set": {"offer": {"rows": ["1 to 9", "10 up", "!0.01"], "torn": True}}, "move": [["co", "poison", 500]],
                 "notes": [["low", "the quote now has 3 tiers", "danger"]]},
                {"say": "So Martin puts a copy of her paper in the folder. She can write on her own paper, and your offer stays.",
                 "mark": ["martin"], "set": {"offer": {"rows": ["1 to 9", "10 up"], "torn": False}}, "move": [["mo", "write", 1500]],
                 "notes": [["low", "List.copyOf: 2 tiers", "mint"]]},
                {"say": "So paper that does not change is safe. But a receipt pad changes all day.",
                 "mark": ["offer"]},
            ],
        },
        {   # chapter 4, part 4: confinement
            "part": 3,
            "title": "Two people write on one pad, and the lines are mixed",
            "chips": ["`new StringBuilder()`", "One thread owns the object", "A builder in a shared field"],
            "show": ["pad", "martin", "susan"],
            "beats": [
                {"say": "The line is long, so Susan also serves now. Both write their receipts on one pad, at the same time.",
                 "mark": ["pad"], "move": [["mp", "write", 1800], ["sp", "write", 2100]]},
                {"say": "Martin writes skis, and Susan writes boots in the middle of his line. The receipt is wrong, and no error comes.",
                 "mark": ["martin", "susan"], "move": [["mp", "write", 300], ["sp", "write", 1200], ["mp", "poison", 3600, "back"]],
                 "notes": [["low", "39,317 to 49,937 wrong lines", "danger"]]},
                {"say": "With a lock, one of them always waits. So each of them gets a pad of their own.",
                 "mark": ["pm", "ps"], "remove": ["pad"], "add": ["pm", "ps", "desk"],
                 "notes": [["low", "a local builder: 0 wrong lines", "mint"]]},
                {"say": "Nobody else can reach that pad, so nobody waits. That is confinement: one thread owns the object.",
                 "mark": ["pm", "ps"]},
                {"say": "But one paper must leave its owner: the order for the workshop.",
                 "mark": ["desk"]},
            ],
        },
        {   # chapter 5, part 5: the hand-over
            "part": 4,
            "title": "Martin uses the paper again, and Susan still reads it",
            "chips": ["`rail.put(ticket)`", "The object has a new owner", "The same list for each order"],
            "show": ["tray", "martin", "susan"],
            "beats": [
                {"say": "Martin puts an order in the tray. Susan takes it out, and she prepares the skis.",
                 "mark": ["tray"], "set": {"tray": {"letters": 2}}, "move": [["mt", "req", 300], ["st", "req", 2200]]},
                {"say": "To save paper, Martin cleans the last order, and writes the next one on the same sheet.",
                 "mark": ["martin"]},
                {"say": "But Susan still reads that sheet. In a test, more than 1,131 of 5,000 orders were damaged.",
                 "voice": "But Susan still reads that sheet. In a test, more than one thousand of five thousand orders were damaged.",
                 "mark": ["susan"], "move": [["mt", "poison", 300], ["st", "poison", 1400]],
                 "notes": [["low", "damaged: 1,131 to 2,578 of 5,000", "danger"]]},
                {"say": "The tray was safe, and the paper was not. After the tray, the paper belongs to Susan.",
                 "mark": ["tray"]},
                {"say": "So Martin takes a new sheet for each order, and no order is damaged. But he also has a name card.",
                 "mark": ["martin"], "move": [["mt", "req", 400], ["st", "req", 1700]],
                 "notes": [["low", "a new list each time: 0 damaged", "mint"]]},
            ],
        },
        {   # chapter 6, part 6: the note that stays
            "part": 5,
            "title": "Alice goes home, and the next customer gets her name",
            "chips": ["`USER.set(name)`", "The value stays on the thread", "The next task reads it"],
            "show": ["desk", "martin", "cust"],
            "beats": [
                {"say": "Martin writes the name of each customer on a card. It stands on his counter, and each helper reads it.",
                 "mark": ["desk"], "set": {"desk": {"note": "alice"}, "cust": {"name": "Alice"}}, "move": [["md", "write", 900]],
                 "notes": [["left", "the card is a ThreadLocal value", "sand"]]},
                {"say": "Martin is a thread of a pool: he serves one customer after the other. Alice pays, and she goes home.",
                 "mark": ["cust"], "move": [["cd", "req", 3600, "back"]]},
                {"say": "The next customer gives no name, and the card still says Alice. So Alice pays for the skis of a stranger.",
                 "mark": ["desk"], "set": {"cust": {"name": "No name", "shirt": "purple", "skin": "light", "hair": "#a5632f"}}, "move": [["cd", "req", 500], ["md", "poison", 2500, "back"]],
                 "notes": [["low", "no user in the request, ran as alice", "danger"]]},
                {"say": "With many counters, this is rare. The stranger must come to a counter with an old card.",
                 "mark": ["martin"]},
                {"say": "So a short test finds nothing, and Alice gets the bill.",
                 "mark": ["cust"]},
            ],
        },
        {   # chapter 7, part 7: remove in finally, and the return
            "part": 6,
            "title": "Each customer ends with an empty counter",
            "chips": ["`finally { USER.remove(); }`", "The thread goes back empty", "A `set` with no `remove`"],
            "callout": ["next", "Rule", "Put a remove in a finally block after each set."],
            "show": ["desk", "martin", "cust"],
            "set": {"desk": {"note": "bob"}, "cust": {"name": "Bob"}},
            "beats": [
                {"say": "So Martin gets one more rule. After each customer, he throws the card away, also when something breaks.",
                 "mark": ["martin"], "set": {"desk": {"note": None}}, "move": [["md", "write", 2500]]},
                {"say": "In the code, that is a remove call in finally. A customer with no name now has no card.",
                 "mark": ["desk"], "set": {"cust": {"name": "No name", "shirt": "purple", "skin": "light", "hair": "#a5632f"}}, "move": [["cd", "req", 3200]],
                 "notes": [["low", "no user in the request, ran as null", "mint"]]},
                {"say": "Java 25 also has a card that goes away after the call, on its own: a scoped value.",
                 "voice": "Java twenty-five also has a card that goes away after the call, on its own: a scoped value.",
                 "mark": ["desk"],
                 "notes": [["left", "ScopedValue, JDK 25", "plain"]]},
                {"say": "The next morning, the snow is deep again. Each customer gets the correct price and the correct name.",
                 "mark": ["board"], "remove": ["desk", "cust"], "add": ["board", "susan"], "set": {"board": {"rows": ["skis 2", "boots 2"]}}, "move": [["mb", "ping", 1500, "back"]]},
                {"say": "In your code, where does a thread local have a set and no remove?",
                 "mark": ["martin"]},
            ],
        },
    ],
}
