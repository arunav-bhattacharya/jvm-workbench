"""The stage of lesson mem-05: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/mem-05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your supermarket, which moves its shelves while it is open.
  The people      Abby, who needs milk for her baby, Bill, the manager, and the crew that moves the shelves.
  The stake       the last bus goes soon. If the shop makes Abby wait, the baby has no milk tonight.
  The search      how can a crew move the shelves, and Abby does not stop?
  The first fix   Bill saves money, and fills each free corner with goods. The crew has no room to work, and the customers stand.
  The turn        give the crew free room, and choose a crew by the thing that your shop cannot lose.
  The return      Abby is on the bus with the milk. Which crew works in your shop, and did you choose it?

What each object is in code: Abby is a thread, her note is a reference, the sticker is its color, the milk shelf is an object, the crew is the
garbage collector, the closed door is a pause, free room is the headroom of the heap.
Each number in the text below is a number of the lesson text.

How code is said: ZGC is said letter by letter, "zee gee see" in small letters in the voice; Epsilon, Serial and Shenandoah are words.

The door, Abby and the milk shelf stand on one line. The crew is at the upper right. Bill is at the lower left.
"""

# "req" is a walk of Abby, "back" is milk or an answer, "heavy" is a box, "kill" is a walk that stops, "msg" is an order

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric supermarket. A customer with a cart and a note stands between the shop door and a shelf with milk. "
           "Two people move another shelf at the back, and the manager stands at the front.",
    "legend": [["Abby walks", "req"], ["the milk, or a new address", "back"], ["a box with goods", "heavy"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "door": {"kind": "ShopDoor", "at": [-13, 0], "phone": [-8, 0], "name": "Shop door", "tag": "over"},
        "abby": {"kind": "Shopper", "at": [0, 0], "phone": [0, 0], "name": "Abby", "opts": {"shirt": "pink", "skin": "light", "hair": "#6b3a1f", "bun": True, "sticker": "good"}},
        "milk": {"kind": "ShopShelf", "at": [13, 0], "phone": [8, 0], "name": "Milk shelf"},
        "crew": {"kind": "ShelfCrew", "at": [0, 13], "phone": [0, 8], "name": "Shelf crew", "tag": "over"},
        "bill": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Bill, the manager", "opts": {"shirt": "purple", "skin": "deep", "hair": "#b9b4ad", "glasses": True, "face": "right"}},
    },
    "links": {
        "da": ["door", "abby"], "am": ["abby", "milk"], "ac": ["abby", "crew"], "ba": ["bill", "abby"],
    },
    "steps": [
        {   # chapter 1, part 1: colored pointers and load barriers
            "part": 0,
            "title": "The milk shelf moves while Abby walks to it",
            "chips": ["`-XX:+UseZGC`", "Your thread repairs the address", "A large cache, and long pauses"],
            "show": ["door", "abby", "milk", "crew", "bill"],
            "beats": [
                {"say": "Abby needs milk for her baby, and the last bus goes soon. But this shop moves its shelves all day.",
                 "mark": ["abby"]},
                {"say": "Other shops close the door while they move. Here, the crew works, and Abby walks.",
                 "mark": ["crew"], "notes": [["left", "G1, 200 MB alive: 79 ms closed", "plain"]]},
                {"say": "Her note has a red sticker: the address is old. So she asks the crew, and writes down the new one.",
                 "mark": ["abby"], "set": {"abby": {"sticker": "old"}, "milk": {"sign": True}}, "move": [["ac", "req", 1800], ["ac", "back", 4200, "back"]]},
                {"say": "In the code, Abby is a thread, and her note is a reference. The look at the sticker is the load barrier of ZGC.",
                 "voice": "In the code, Abby is a thread, and her note is a reference. The look at the sticker is the load barrier of zee gee see.",
                 "mark": ["abby"], "set": {"abby": {"sticker": "good"}}, "notes": [["right", "ZGC, 200 MB alive: 0.091 ms", "mint"]]},
                {"say": "But Bill, the manager, does not believe it.", "mark": ["bill"]},
            ],
        },
        {   # chapter 2, part 2: the log
            "part": 1,
            "title": "Bill reads the wrong line in the book of the crew",
            "chips": ["Only the lines with `Pause`", "Most of the work is concurrent", "The last line is not a stop"],
            "show": ["door", "abby", "milk", "crew", "bill"],
            "set": {"milk": {"sign": True}},
            "beats": [
                {"say": "Bill opens the book of the crew, and he reads the last line. He calls: the shop was closed for all that time!",
                 "mark": ["bill"], "notes": [["left", "the full collection: 7 ms", "danger"]]},
                {"say": "Abby laughs, because she walked through the shop in that time, and nobody stopped her.",
                 "mark": ["abby"], "move": [["am", "req", 500]]},
                {"say": "The crew closes the door only for a blink, to go from one step of the work to the next.",
                 "mark": ["door"], "set": {"door": {"closed": True}}, "notes": [["right", "three Pause lines: 0.012 ms", "mint"]]},
                {"say": "In the code, the closed door is a pause. The other lines say concurrent: your threads run.",
                 "mark": ["door"], "set": {"door": {"closed": False}}},
                {"say": "Bill is happy, and he looks at the free corners. All that room costs money!", "mark": ["bill"]},
            ],
        },
        {   # chapter 3, part 3: headroom and stalls. The first fix that fails
            "part": 2,
            "title": "Bill fills each free corner, and the customers stand",
            "chips": ["`-Xmx2g`, and not `-Xmx256m`", "New goods come during the move", "`Allocation Stall` in the log"],
            "callout": ["warn", "Careful", "The correct number of stalls is zero. If you see one, give more heap."],
            "show": ["door", "abby", "milk", "crew", "bill"],
            "beats": [
                {"say": "So Bill fills each corner with goods. It looks clever, for one hour.",
                 "mark": ["bill"], "move": [["ba", "heavy", 600]]},
                {"say": "New goods come while the crew still moves the old shelves. Now they have no place, and Abby must stand and wait.",
                 "mark": ["abby"], "set": {"abby": {"sad": True}}, "move": [["da", "heavy", 400], ["am", "kill", 3600]], "notes": [["left", "-Xmx256m: 434 stalls, up to 67 ms", "danger"]]},
                {"say": "In the code, this is an allocation stall. The door is open, but the thread stops.",
                 "mark": ["door"]},
                {"say": "Bill takes his boxes away. The crew has room, and Abby walks.",
                 "mark": ["crew"], "set": {"abby": {"sad": False}}, "move": [["am", "req", 2600]], "notes": [["right", "-Xmx2g: 0 stalls", "mint"]]},
                {"say": "The stickers also cost a little: each note is larger. Is this the best crew?", "mark": ["abby"]},
            ],
        },
        {   # chapter 4, part 4: five collectors with one load
            "part": 3,
            "title": "Five crews work for one day in the same shop",
            "chips": ["One flag, and your own load", "Less waiting, less work done", "A list from the internet"],
            "show": ["door", "abby", "milk", "crew", "bill"],
            "beats": [
                {"say": "Bill has a friend with a list of the best crews. But that list is from another shop.",
                 "mark": ["bill"]},
                {"say": "So he tries five crews here, with the same customers and the same goods.",
                 "mark": ["crew"], "set": {"crew": {"shirt": "green"}}, "move": [["da", "req", 800], ["am", "req", 2000]]},
                {"say": "Three of them close the door again and again. With the crew that we know, the door is almost always open.",
                 "mark": ["door"], "set": {"door": {"closed": True}}, "notes": [["right", "G1: 138.1 ms closed, ZGC: 0.5 ms", "mint"]]},
                {"say": "But the same crew also serves the fewest customers. In the code, that is throughput: the work done in one second.",
                 "mark": ["crew"], "set": {"door": {"closed": False}, "crew": {"shirt": "orange"}}, "notes": [["left", "ZGC: 3% to 7% fewer rounds than G1", "danger"]]},
                {"say": "So no crew wins everything. How does Bill choose?", "mark": ["bill"]},
            ],
        },
        {   # chapter 5, part 5: choose a collector and its flags. The turn
            "part": 4,
            "title": "Ask what your shop cannot lose, and then choose",
            "chips": ["Name your collector in a flag", "A pause, a slow job, or memory", "One processor, and no flag"],
            "show": ["door", "abby", "milk", "crew", "bill"],
            "beats": [
                {"say": "Bill asks one question: what can I not lose? For Abby, it is the bus, so the door must stay open.",
                 "mark": ["bill", "abby"]},
                {"say": "A shop that works at night, with no customer, can close its door. Nobody waits there.",
                 "mark": ["door"], "set": {"door": {"closed": True}}},
                {"say": "For his small shop in the village, he never named a crew. So one slow worker came, and no one told him.",
                 "mark": ["bill"], "set": {"door": {"closed": False}}, "notes": [["left", "JDK 25, one processor: Serial", "danger"]]},
                {"say": "In the code, the JVM chooses when you do not. So write the flag.",
                 "mark": ["crew"], "notes": [["right", "-XX:+UseZGC", "mint"]]},
                {"say": "One question is open: how many goods come in at all?", "mark": ["milk"]},
            ],
        },
        {   # chapter 6, part 6: Epsilon, and the return
            "part": 5,
            "title": "One night with no crew, and Abby is on the bus",
            "chips": ["`-XX:+UseEpsilonGC`", "A heap that is a budget", "Never use it for a service"],
            "show": ["door", "abby", "milk", "crew", "bill"],
            "set": {"crew": {"load": False}},
            "beats": [
                {"say": "For a test, Bill sends the crew home. Nobody takes a box away, so he sees each box that came in.",
                 "mark": ["crew"], "move": [["da", "heavy", 1800], ["da", "heavy", 2800], ["da", "heavy", 3800]]},
                {"say": "In the code, this is the Epsilon collector. It never frees memory, so the heap is a budget.",
                 "mark": ["bill"]},
                {"say": "One simple sum with a map was very expensive, and nobody saw it before.",
                 "mark": ["milk"], "notes": [["left", "the map: 290 MB, the long[]: 1.4 MB", "danger"]]},
                {"say": "But do this only in a test. A shop with no crew is full at noon.",
                 "mark": ["door"], "set": {"crew": {"load": True}}},
                {"say": "Abby is on the bus, with the milk. Which crew works in your program, and did you choose it?",
                 "mark": ["abby"], "set": {"abby": {"milk": True}}, "move": [["am", "back", 300, "back"]]},
            ],
        },
    ],
}
