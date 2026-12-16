"""The stage of lesson exec-07: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/exec-07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your summer camp, on the evening of the big dinner and on the morning after it.
  The people      George, who cooks and phones, and Lucy, who helps when something goes wrong.
  The stake       the children at table 4 are hungry, and there is no flour for the pancakes of the next morning.
  The search      where does a failure go, and who hears of it?
  The first fix   a time limit for each phone call. Lucy goes on in time, but George still holds the phone, and the phones are all busy.
  The turn        the limit is in the call, so the phone is free. And each call that fails becomes "no answer", so one closed shop
                  does not stop the breakfast.
  The return      table 4 has pancakes. Which time limit in your code does not stop the call?

What each object is in code: the fire is a `supplyAsync` task that can throw, the three helpers are `thenApply` steps, Lucy is a
handler, the camp book is a log, a phone with its caller is a pool thread, and a desk with the name of a shop is a service (its sign shows the price). Each number in the text below
is a number of the lesson text.

How code is said: `exceptionally` is "exceptionally", `handle` is "handle", `whenComplete` is "when complete",
`exceptionallyCompose` is "exceptionally compose", `CompletionException` is "completion exception", `orTimeout` is "or timeout",
`allOf` is "all of", `anyOf` is "any of", ms is "milliseconds".

The first three chapters have a line of three places: the fire, the middle and the end. The shops stand round the same middle later.
"""

# "req" is food or a question, "back" is an answer, "kill" is a failure, "ping" is a look or a log line

LUCY = {"shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True}
MILL = {"sign": "Mill", "shirt": "purple", "skin": "light", "hair": "#8a8f99"}
MARKET = {"sign": "Market", "shirt": "green", "skin": "deep", "hair": "#1f1a17"}
CORNER = {"sign": "Corner", "shirt": "yellow", "skin": "mid", "hair": "#3b2a20", "bun": True, "face": "right"}
SHUT = {"sign": "closed", "bad": True, "clerk": False}
GEORGE = {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric summer camp. A camp fire with a grill stands at the left in front. Three helpers pass the food on from the "
           "fire to the end of the line, where Lucy stands.",
    "legend": [["food or a question", "req"], ["an answer", "back"], ["a failure", "kill"], ["a look", "ping"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {
        "left": {"wide": [-196, -170], "phone": [0, -178]},
        "right": {"wide": [196, -170], "phone": [0, -147]},
        "low": {"wide": [0, 190], "phone": [0, 176]},
    },
    "things": {
        "fire": {"kind": "CampFire", "at": [0, -13], "phone": [0, -8], "name": "George's fire"},
        "row": {"kind": "Crowd", "at": [0, 0], "phone": [0, 0], "name": "Three helpers", "opts": {"people": 3, "face": "right"}},
        "lucyend": {"kind": "Person", "at": [0, 13], "phone": [0, 8], "name": "Lucy", "opts": dict(LUCY, face="left")},
        "lucy": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Lucy", "opts": dict(LUCY, face="left")},
        "rowend": {"kind": "Crowd", "at": [0, 13], "phone": [0, 8], "name": "Three helpers", "tag": "over", "opts": {"people": 3, "face": "right"}},
        "table": {"kind": "DinnerTable", "at": [13, 0], "phone": [8, 0], "name": "Table 4", "opts": {"plates": ["empty", "empty", "empty", "empty"]}},
        "book": {"kind": "Ledger", "at": [-13, 0], "phone": [-8, 0], "name": "Camp book", "tag": "over", "opts": {"rows": 3}},
        "fire2": {"kind": "CampFire", "at": [13, 0], "phone": [8, 0], "name": "Fire 2"},
        "timer": {"kind": "AlarmClock", "at": [-13, 0], "phone": [-8, 0], "name": "Timer", "tag": "over"},
        "env": {"kind": "LetterTray", "at": [0, 13], "phone": [0, 8], "name": "Envelope", "opts": {"letters": 1}},
        "george": {"kind": "Person", "at": [0, -13], "phone": [0, -10], "name": "George", "opts": GEORGE},
        "phone": {"kind": "Telephone", "at": [0, 0], "phone": [0, 0], "name": "Phone"},
        "mate": {"kind": "Person", "at": [13, 0], "phone": [10, 0], "name": "Helper 2", "opts": {"shirt": "green", "skin": "mid", "hair": "#2a211b", "face": "left"}},
        "lucyr": {"kind": "Person", "at": [13, 0], "phone": [10, 0], "name": "Lucy", "opts": dict(LUCY, face="left")},
        "millp": {"kind": "ServiceDesk", "at": [0, 13], "phone": [0, 8], "opts": MILL},
        "marketp": {"kind": "ServiceDesk", "at": [-13, 0], "phone": [-8, 0], "opts": MARKET},
        "corner": {"kind": "ServiceDesk", "at": [-13, 0], "phone": [-8, 0], "opts": CORNER},
        "market": {"kind": "ServiceDesk", "at": [0, 13], "phone": [0, 8], "opts": MARKET},
        "mill": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "opts": MILL},
        "cakes": {"kind": "DinnerTable", "at": [0, -13], "phone": [0, -8], "name": "Table 4", "opts": {"plates": ["empty", "empty", "empty", "empty"]}},
    },
    "links": {
        "f1": ["fire", "row"], "f2": ["row", "lucyend"],
        "g1": ["fire", "lucy"], "g2": ["lucy", "rowend"],
        "gb": ["lucy", "book", {"variant": "dashed"}],
        "g3": ["fire2", "lucy"],
        "ge": ["env", "lucy"], "gt": ["timer", "lucy"],
        "p1": ["george", "phone"], "p2": ["mate", "phone"],
        "pm": ["phone", "millp"], "pk": ["phone", "marketp"],
        "pt": ["timer", "phone", {"variant": "dashed"}],
        "pl": ["lucyr", "phone", {"variant": "dashed"}],
        "s1": ["lucy", "corner"], "s2": ["lucy", "market"], "s3": ["lucy", "mill"], "s4": ["lucy", "cakes"],
    },
    "steps": [
        {   # chapter 1, part 1: a failure goes down the line
            "part": 0,
            "title": "The steak burns, and three helpers have nothing to do",
            "chips": ["`exceptionally(ex -> value)`", "A failure skips each step", "A handler that comes too late"],
            "show": ["fire", "row", "lucyend", "table"],
            "beats": [
                {"say": "It is the big dinner of your camp. George cooks at the fire, and the children at table 4 are hungry.",
                 "voice": "It is the big dinner of your camp. George cooks at the fire, and the children at table four are hungry.",
                 "mark": ["fire", "table"]},
                {"say": "Three helpers pass the food on: sauce, plate, table. Each helper is a step in a pipeline.",
                 "mark": ["row"], "move": [["f1", "req", 600], ["f2", "req", 1900]]},
                {"say": "Then the steak burns. George sends a note down the line, and each helper only passes it on.",
                 "mark": ["fire"], "set": {"fire": {"meat": "burnt"}}, "move": [["f1", "kill", 1600], ["f2", "kill", 3200]],
                 "notes": [["low", "the steak burned: none of the 3 steps ran", "danger"]]},
                {"say": "At the end, Lucy reads the note. She can only give an apology.",
                 "mark": ["lucyend"],
                 "notes": [["right", "exceptionally: at the end", "plain"]]},
                {"say": "So Lucy moves next to the fire, with a spare steak. Now all three helpers work, and table 4 eats.",
                 "voice": "So Lucy moves next to the fire, with a spare steak. Now all three helpers work, and table four eats.",
                 "mark": ["lucy"], "remove": ["row", "lucyend"], "add": ["lucy", "rowend"], "set": {"table": {"plates": ["full", "full", "full", "full"]}}, "move": [["g1", "kill", 300], ["g2", "req", 2600]],
                 "notes": [["right", "exceptionally: after the fire", "mint"], ["low", "the spare steak: all 3 steps ran", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: four handlers
            "part": 1,
            "title": "Lucy can replace a burned steak, or only write it down",
            "chips": ["`handle`, `whenComplete`", "Replace a failure, or look at it", "A log line does not replace it"],
            "show": ["fire", "lucy", "rowend", "book"],
            "set": {"fire": {"meat": "burnt"}},
            "beats": [
                {"say": "From this place, Lucy can do four different things. In the code, she is a handler.",
                 "mark": ["lucy"]},
                {"say": "With `exceptionally`, she gives a spare steak, and only after a failure. With `handle`, she acts on each steak, good or burned.",
                 "voice": "With exceptionally, she gives a spare steak, and only after a failure. With handle, she acts on each steak, good or burned.",
                 "mark": ["lucy"], "move": [["g1", "kill", 300], ["g2", "req", 2000]],
                 "notes": [["right", "the next step gets \"spare steak\"", "mint"]]},
                {"say": "With `whenComplete`, she only writes a line in the camp book. The burned steak goes on.",
                 "voice": "With when complete, she only writes a line in the camp book. The burned steak goes on.",
                 "mark": ["book"], "set": {"book": {"rows": 4}}, "move": [["gb", "ping", 1400], ["g2", "kill", 3400]],
                 "notes": [["right", "the next step fails", "danger"]]},
                {"say": "And with `exceptionallyCompose`, she asks for a new steak from fire 2, and that takes time.",
                 "voice": "And with exceptionally compose, she asks for a new steak from fire two, and that takes time.",
                 "mark": ["fire2"], "add": ["fire2"], "move": [["g3", "req", 2600], ["g2", "req", 3900]],
                 "notes": [["right", "the next step gets \"steak from grill 2\"", "mint"]]},
                {"say": "Which one is correct? First, Lucy must read the note.", "mark": ["lucy"]},
            ],
        },
        {   # chapter 3, part 3: the envelope
            "part": 2,
            "title": "The note is in an envelope, and Lucy reads only the envelope",
            "chips": ["`ex.getCause()`", "Your exception is the cause", "`instanceof` one stage too late"],
            "show": ["fire", "lucy", "env", "timer"],
            "set": {"fire": {"meat": "burnt"}},
            "beats": [
                {"say": "Lucy has a rule: if a steak is only late, serve cheese. If it burned, call George.",
                 "mark": ["lucy"]},
                {"say": "The timer rings, and she gets the bare note: too late.",
                 "mark": ["timer"], "set": {"timer": {"ringing": True}}, "move": [["gt", "kill", 900]],
                 "notes": [["left", "directly: TimeoutException", "mint"]]},
                {"say": "But after one helper, the same note comes in an envelope. She reads only the envelope, and does not know it.",
                 "mark": ["env"], "set": {"timer": {"ringing": False}}, "move": [["ge", "kill", 2000]],
                 "notes": [["right", "one stage later: CompletionException", "danger"]]},
                {"say": "That is a `CompletionException`, and the real failure is its cause. So Lucy opens the envelope first.",
                 "voice": "That is a completion exception, and the real failure is its cause. So Lucy opens the envelope first.",
                 "mark": ["lucy"],
                 "notes": [["right", "take the cause, and then test its type", "mint"]]},
                {"say": "If she does not know a note, it goes on. The dinner is over, and there is no flour for pancakes.",
                 "mark": ["lucy"]},
            ],
        },
        {   # chapter 4, part 4: the first fix, a limit for the wait
            "part": 3,
            "title": "Lucy goes on after the time limit, and George holds the phone",
            "chips": ["`orTimeout(200, MILLISECONDS)`", "The wait ends, the call runs on", "`cancel(true)` stops no call"],
            "show": ["george", "phone", "millp", "timer", "lucyr"],
            "set": {"phone": {"state": "up"}},
            "beats": [
                {"say": "The children want pancakes in the morning. So George phones the mill, and the mill needs 600 ms for its answer.",
                 "voice": "The children want pancakes in the morning. So George phones the mill, and the mill is slow with its answer.",
                 "mark": ["george"], "move": [["p1", "req", 2400], ["pm", "req", 3500]],
                 "notes": [["right", "a call of 600 ms", "plain"]]},
                {"say": "Lucy cannot wait so long. She sets a timer to 200 ms: that is `orTimeout`.",
                 "voice": "Lucy cannot wait so long. She sets a timer to two hundred milliseconds: that is or timeout.",
                 "mark": ["timer"],
                 "notes": [["left", "orTimeout(200 ms)", "plain"]]},
                {"say": "The timer rings, and Lucy goes on. It looks correct.",
                 "mark": ["lucyr"], "set": {"timer": {"ringing": True}}, "move": [["pt", "kill", 300], ["pl", "kill", 1500, "back"]],
                 "notes": [["left", "the future failed at 211 ms", "mint"]]},
                {"say": "But George still holds the phone, until the mill answers at 611 ms. Nobody listens to him.",
                 "voice": "But George still holds the phone, until the mill answers at last. Nobody listens to him.",
                 "mark": ["george"], "move": [["pm", "back", 2200, "back"]],
                 "notes": [["low", "the call held its thread until 611 ms", "danger"]]},
                {"say": "And a cancel does not help: it does not know which person makes the call. Does one held phone matter?",
                 "mark": ["phone"]},
            ],
        },
        {   # chapter 5, part 5: the turn, a limit in the call
            "part": 4,
            "title": "Two slow calls hold the two phones, and nobody asks the market",
            "chips": ["`HttpRequest`: `.timeout(...)`", "The call ends, the thread is free", "Healthy calls fail in the queue"],
            "callout": ["next", "Rule", "Give the call its own time limit in the client, and make it shorter than the limit on the future."],
            "show": ["george", "mate", "phone", "millp", "marketp"],
            "set": {"phone": {"state": "up", "name": "Two phones"}},
            "beats": [
                {"say": "The camp has two phones, and that is a pool of two threads. The two helpers call the mill, and wait.",
                 "mark": ["george", "mate"], "move": [["p1", "req", 3400], ["p2", "req", 3700], ["pm", "req", 4600]]},
                {"say": "The market answers at once, but there is no free phone. Its call fails too, and nobody asked the market.",
                 "mark": ["marketp"],
                 "notes": [["left", "fast supplier: TimeoutException", "danger"], ["low", "two threads held until 1,512 ms", "danger"]]},
                {"say": "So the limit goes into the call. After 150 ms, George puts the phone down.",
                 "voice": "So the limit goes into the call. After a hundred fifty milliseconds, George puts the phone down.",
                 "mark": ["george"], "set": {"phone": {"state": "down"}}, "move": [["p1", "kill", 2600, "back"], ["p2", "kill", 2700, "back"]],
                 "notes": [["low", "a limit in the client: free at 154 ms", "mint"]]},
                {"say": "Now he phones the market, and he gets a price: 21.50.",
                 "voice": "Now he phones the market, and he gets a price.",
                 "mark": ["marketp"], "set": {"marketp": {"sign": "21.50"}}, "move": [["p1", "req", 0], ["pk", "req", 900], ["pk", "back", 2100, "back"]],
                 "notes": [["left", "fast: the call returned 21.50", "mint"]]},
                {"say": "One price is good. But is it the best price?", "mark": ["george"]},
            ],
        },
        {   # chapter 6, part 6: one failure decides
            "part": 5,
            "title": "The corner shop is closed, and Lucy gets no price at all",
            "chips": ["`allOf(corner, market, mill)`", "One failure fails the result", "`anyOf` takes the first failure"],
            "show": ["lucy", "corner", "market", "mill", "cakes"],
            "beats": [
                {"say": "So Lucy asks three shops at the same time: the corner shop, the market and the mill.",
                 "mark": ["lucy"], "move": [["s1", "req", 1000], ["s2", "req", 1200], ["s3", "req", 1400]]},
                {"say": "The corner shop is closed today, and that call fails. The two others give a price.",
                 "mark": ["corner"], "set": {"corner": SHUT, "market": {"sign": "21.50"}, "mill": {"sign": "19.80"}}, "move": [["s1", "kill", 600, "back"], ["s2", "back", 2800, "back"], ["s3", "back", 4000, "back"]],
                 "notes": [["right", "market: 21.50, mill: 19.80", "plain"]]},
                {"say": "With `allOf`, Lucy waits for all three. Then she gets only the failure, and two good prices are lost.",
                 "voice": "With all of, Lucy waits for all three. Then she gets only the failure, and two good prices are lost.",
                 "mark": ["lucy"],
                 "notes": [["low", "allOf: failed at 310 ms", "danger"]]},
                {"say": "With `anyOf`, she takes the first answer. And the first answer is: we are closed.",
                 "voice": "With any of, she takes the first answer. And the first answer is: we are closed.",
                 "mark": ["corner"], "move": [["s1", "kill", 2600, "back"]],
                 "notes": [["low", "anyOf: failed at 59 ms", "danger"]]},
                {"say": "One closed shop, and no pancakes for table 4.",
                 "voice": "One closed shop, and no pancakes for table four.",
                 "mark": ["cakes"]},
            ],
        },
        {   # chapter 7, part 7: each call cannot fail, and the return
            "part": 6,
            "title": "A closed shop becomes \"no answer\", and table 4 gets pancakes",
            "chips": ["`call.handle(...)`", "A failure becomes no answer", "One limit for all the calls"],
            "show": ["lucy", "corner", "market", "mill", "cakes"],
            "set": {"corner": SHUT},
            "beats": [
                {"say": "So each call gets its own handler. A closed shop is not a failure now: it is only \"no answer\".",
                 "voice": "So each call gets its own handler. A closed shop is not a failure now: it is only no answer.",
                 "mark": ["corner"], "move": [["s1", "back", 2600, "back"]],
                 "notes": [["left", "handle: an empty Optional", "mint"]]},
                {"say": "Lucy waits for all three, and takes the lowest price: 19.80, from the mill.",
                 "voice": "Lucy waits for all three, and takes the lowest price, from the mill.",
                 "mark": ["mill"], "set": {"mill": {"sign": "19.80"}, "market": {"sign": "21.50"}}, "move": [["s2", "back", 300, "back"], ["s3", "back", 2400, "back"]],
                 "notes": [["low", "safe: 19.80 at 315 ms", "mint"]]},
                {"say": "Is the mill too slow? A limit on each call drops only the mill, and the market gives 21.50.",
                 "voice": "Is the mill too slow? A limit on each call drops only the mill, and the market gives the price.",
                 "mark": ["market"], "set": {"mill": {"sign": "late", "bad": True}},
                 "notes": [["low", "a limit on each call: 21.50 at 217 ms", "mint"]]},
                {"say": "One limit for all the calls loses that price too.",
                 "mark": ["lucy"],
                 "notes": [["low", "one limit: TimeoutException at 208 ms", "danger"]]},
                {"say": "In the morning, table 4 has pancakes. In your code, which `orTimeout` ends only the wait, and not the call?",
                 "voice": "In the morning, table four has pancakes. In your code, which or timeout ends only the wait, and not the call?",
                 "mark": ["cakes"], "set": {"cakes": {"plates": ["full", "full", "full", "full"]}}, "move": [["s4", "req", 300]],
                 "notes": [["low", "a limit on each call: 21.50 at 217 ms", "mint"]]},
            ],
        },
    ],
}
