"""The stage of lesson flow-05: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/flow-05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your car garage, on the first morning of the holidays.
  The people      Keith, who repairs the cars; Janet, who checks the air in the tyres; ten families who want to drive to the sea.
  The stake       ten cars stand in front of the door, and at this speed the families lose a day at the sea.
  The search      four lifts, and three of them are empty. Where does Keith work?
  The first fix   four lifts. The day is as long as before, because Keith repairs each car at the door.
  The turn        Keith gives out a key, and the repair is on the lift. The same question comes for each join: what waits for what?
  The return      the ten cars are at the sea, and one bad car stops only its own lift.
                  In your code, is the slow call in the lambda, or in the flow that it returns?

What each object is in code: the line of cars is the outer flow, Keith is the lambda of `flatMapMerge`, a lift is the lane of one inner flow,
the gauge and the target are two flows, the screen is `zip` or `combine`, Janet is a slow collector, the telephone is a second source of `merge`.
Each number in the text below is a number of the lesson text.

How code is said: `flatMapMerge` is "flat map merge", `flatMapConcat` is "flat map concat", `flatMapLatest` is "flat map latest",
`zip` is "zip", `combine` is "combine", `conflate()` is "conflate", `buffer(10)` is "a buffer of ten".

Keith is in the middle for the repairs. In the corner for the tyres, the screen is in the middle.
"""

# "req" is a car or a value on its way, "kill" is a car that goes out too early, "ping" is a wait

KEITH = {"shirt": "blue", "skin": "light", "hair": "#8a8f99", "face": "right"}
JANET = {"shirt": "pink", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right", "lines": 1}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric car garage. A line of cars waits on the left, a mechanic stands in the middle, and four car lifts stand on the right.",
    "legend": [["a car or a value", "req"], ["a wait", "ping"], ["it goes out too early", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 440]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 198], "phone": [0, 206]},
    },
    "things": {
        "queue": {"kind": "CarQueue", "at": [-13, 0], "phone": [-7, 0], "name": "Ten cars"},
        "keith": {"kind": "Person", "at": [-1, 0], "phone": [-1, 0], "name": "Keith", "opts": KEITH},
        "lifts": {"kind": "LiftRow", "at": [12, 0], "phone": [6, 0], "name": "Four lifts", "opts": {"cars": 0}},
        "janet": {"kind": "Typist", "at": [0, -13], "phone": [0, -8], "name": "Janet", "opts": JANET},
        "phone": {"kind": "Telephone", "at": [-1, 13], "phone": [-1, 9], "name": "Telephone", "tag": "over"},
        "air": {"kind": "Gauge", "at": [-13, 0], "phone": [-8, 0], "name": "Air in the tyre", "tag": "over"},
        "screen": {"kind": "OrderScreen", "at": [0, 0], "phone": [0, 0], "opts": {"ticket": "", "word": "..."}},
        "target": {"kind": "BidBoard", "at": [0, 13], "phone": [0, 8], "name": "Target", "tag": "over", "opts": {"value": ""}},
        "book": {"kind": "Ledger", "at": [13, 0], "phone": [8, 0], "name": "Janet's book", "opts": {"rows": 6}},
    },
    "links": {
        "qk": ["queue", "keith"], "kl": ["keith", "lifts"], "pk": ["phone", "keith"],
        "as": ["air", "screen"], "ts": ["target", "screen"], "sj": ["screen", "janet"],
    },
    "steps": [
        {   # chapter 1, part 1: the lambda runs for one value at a time. The first fix that fails
            "part": 0,
            "title": "You buy four lifts, and Keith still repairs one car at a time",
            "chips": ["`flatMapMerge(concurrency = 4)`", "The lambda runs before a lane", "Slow work in the lambda"],
            "callout": ["next", "Rule", "The lambda only builds the inner flow. Put the slow work in the inner flow."],
            "show": ["queue", "keith", "lifts"],
            "beats": [
                {"say": "It is the first day of the holidays. Ten families want to drive to the sea, and ten cars stand at your garage.",
                 "mark": ["queue"]},
                {"say": "You buy four lifts for Keith, but the day is as long as before.",
                 "mark": ["lifts"], "set": {"lifts": {"cars": 1}}, "notes": [["left", "10 cars: 1,000 ms", "danger"]]},
                {"say": "You find him at the door. He repairs each car there, and then he looks for a lift.",
                 "mark": ["keith"], "move": [["qk", "req", 600], ["kl", "req", 5000]]},
                {"say": "In the code, Keith is the lambda of `flatMapMerge`. It runs for one value at a time.",
                 "voice": "In the code, Keith is the lambda of flat map merge. It runs for one value at a time.",
                 "mark": ["keith"]},
                {"say": "Now he only gives out a key. The repair is on the lift, four cars together.",
                 "mark": ["lifts"], "set": {"lifts": {"cars": 4}}, "move": [["kl", "req", 400], ["kl", "req", 1300], ["kl", "req", 2200], ["kl", "req", 3100]],
                 "notes": [["right", "slow work in the inner flow: 300 ms", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: concat, merge, latest
            "part": 1,
            "title": "One car after the other, four lanes, or only the newest car",
            "chips": ["`flatMapConcat`, `flatMapLatest`", "Order, speed, or the newest", "Results in a new order"],
            "show": ["queue", "keith", "lifts"],
            "beats": [
                {"say": "Must each car go on a lift at once? Keith can work in three ways.",
                 "mark": ["keith"]},
                {"say": "With `flatMapConcat`, the next car waits at the door until this one is done. That is slow, and the order stays.",
                 "voice": "With flat map concat, the next car waits at the door until this one is done. That is slow, and the order stays.",
                 "mark": ["queue"], "set": {"lifts": {"cars": 1}}, "move": [["qk", "ping", 2000]],
                 "notes": [["left", "concat: the end at 800 ms", "plain"]]},
                {"say": "With `flatMapMerge`, each car has a lift. Quick repairs leave first, so the order changes.",
                 "voice": "With flat map merge, each car has a lift. Quick repairs leave first, so the order changes.",
                 "mark": ["lifts"], "set": {"lifts": {"cars": 4}}, "move": [["kl", "req", 1000], ["kl", "req", 2000]],
                 "notes": [["right", "merge: the end at 400 ms", "mint"]]},
                {"say": "With `flatMapLatest`, a new car pushes the old one out, half repaired. No family likes that.",
                 "voice": "With flat map latest, a new car pushes the old one out, half repaired. No family likes that.",
                 "mark": ["keith"], "set": {"lifts": {"cars": 1}}, "move": [["kl", "req", 1600], ["kl", "kill", 2800, "back"]]},
                {"say": "That way is for a search box. Keith takes the lifts, and the tyres now need air.", "mark": ["lifts"], "set": {"lifts": {"cars": 4}}},
            ],
        },
        {   # chapter 3, part 3: zip and combine
            "part": 2,
            "title": "Janet needs the newest air next to the newest target",
            "chips": ["`combine(readings, dial)`", "Pairs, or the newest values", "`zip` holds the faster flow"],
            "show": ["air", "screen", "target", "janet", "book"],
            "beats": [
                {"say": "The tyre pressure is the work of Janet. A gauge sends the pressure, and a board has the target.",
                 "mark": ["air", "target"], "set": {"target": {"value": "180"}}, "move": [["as", "req", 2200], ["ts", "req", 4300]]},
                {"say": "Her first screen makes pairs: the first with the first, the second with the second. In the code, that is `zip`.",
                 "voice": "Her first screen makes pairs: the first with the first, the second with the second. In the code, that is zip.",
                 "mark": ["screen"], "set": {"screen": {"word": "150 / 180"}}},
                {"say": "So the gauge must wait until the board changes. Janet sees two lines, and the tyre gets hard.",
                 "mark": ["air"], "set": {"air": {"value": 0.85}}, "move": [["as", "ping", 900, "back"]],
                 "notes": [["left", "zip: 2 lines, and the gauge waits", "danger"]]},
                {"say": "A new screen uses the newest value of each side, and now she sees six lines. In the code, that is the `combine` operator.",
                 "voice": "A new screen uses the newest value of each side, and now she sees six lines. In the code, that is the combine operator.",
                 "mark": ["screen"], "set": {"screen": {"word": "152 / 180"}}, "move": [["as", "req", 900], ["as", "req", 2400], ["ts", "req", 3600]],
                 "notes": [["right", "combine: 6 lines", "mint"]]},
                {"say": "But Janet is slow at the keyboard.", "mark": ["janet"]},
            ],
        },
        {   # chapter 4, part 4: a slow collector behind combine
            "part": 3,
            "title": "Janet types slowly, and the screen skips values",
            "chips": ["`combine(...).buffer(10)`", "Values are skipped in batches", "A slow source, and gaps"],
            "show": ["air", "screen", "target", "janet", "book"],
            "set": {"target": {"value": "180"}, "screen": {"word": "152 / 180"}},
            "beats": [
                {"say": "She types each line for her book, and during one line the gauge sends many values.",
                 "mark": ["janet"], "move": [["as", "req", 2600], ["as", "req", 3300], ["sj", "req", 4200]]},
                {"say": "The gauge sent 10 values, and the book has 6. She looks for value 2, and it is not there.",
                 "voice": "The gauge sent ten values, and the book has six. She looks for value two, and it is not there.",
                 "mark": ["book"], "notes": [["left", "she got 1, 3, 5, 7, 9 and 10", "danger"]]},
                {"say": "In the code, `combine` has only a small channel. So a slow collector skips values, and it also slows the gauge.",
                 "voice": "In the code, combine has only a small channel. So a slow collector skips values, and it also slows the gauge.",
                 "mark": ["screen"], "move": [["as", "ping", 5200, "back"]]},
                {"say": "For a screen, that is no loss. For a book, put a buffer after it, and all ten values come.",
                 "mark": ["book"], "notes": [["right", "with buffer(10): all 10", "mint"]], "move": [["sj", "req", 3800]]},
                {"say": "The book is complete. Then the telephone line breaks.", "mark": ["janet"]},
            ],
        },
        {   # chapter 5, part 5: merge and a failure, and the return
            "part": 4,
            "title": "One line fails, and the good door closes too",
            "chips": ["`merge(table, phone)`", "One scope for all the flows", "One failure stops each lane"],
            "show": ["queue", "keith", "lifts", "phone"],
            "set": {"lifts": {"cars": 4}},
            "beats": [
                {"say": "Cars come to you from the street and by telephone. In the code, that is `merge`: each one when it comes.",
                 "voice": "Cars come to you from the street and by telephone. In the code, that is merge: each one when it comes.",
                 "mark": ["queue", "phone"], "move": [["qk", "req", 400], ["pk", "req", 2300]]},
                {"say": "Now the line is down, and the street door closes too. The last family stands outside.",
                 "mark": ["queue"], "set": {"queue": {"cars": 1}}, "move": [["pk", "kill", 300], ["qk", "kill", 2600, "back"]],
                 "notes": [["left", "one failure cancels the other flow", "danger"]]},
                {"say": "The two share one scope, and a failure in it cancels them all.",
                 "mark": ["keith"]},
                {"say": "So you put a `catch` at each lift. A bad car stops one lift, and three go on.",
                 "voice": "So you put a catch at each lift. A bad car stops one lift, and three go on.",
                 "mark": ["lifts"], "set": {"lifts": {"bad": 4}}, "notes": [["right", "catch in the inner flow: one lane ends", "mint"]]},
                {"say": "At noon, ten families are at the sea. In your code, is the slow call in the lambda, or in its flow?",
                 "mark": ["keith"], "set": {"lifts": {"cars": 0, "bad": 0}, "queue": {"cars": 0}}},
            ],
        },
    ],
}
