"""The stage of lesson co-09: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/co09.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       a flower shop, in the night before Mother's Day.
  The people      Dora, who cuts the flowers, and Walter, who ties them. Later, he has a team. You have the shop.
  The stake       the van must leave at sunrise with all the flowers, and mothers in the hospital wait for them.
  The search      all the flowers are ready, and the van does not leave. What does it wait for?
  The first fix   the first person who is done hangs up the card "end". The others still have flowers in their hands, and they cannot
                  put them on the table.
  The turn        one person waits for the full team, and only then hangs up the card.
  The return      sunrise: the van leaves with all the flowers. Which channel in your code does nobody close?

What each object is in code: the shelf is a `Channel` and its places are the capacity, Dora is the sender, Walter and the team are
receivers, the card "end" is `close()`, the two farms are two calls in a `select`, and the meter at the cold room is a listener API.
Each number in the text below is a number of the lesson text.

How code is said: `send` is "send", `close()` is "close", `joinAll()` is "join all", `select` is "select", `callbackFlow` is
"callback flow", `awaitClose` is "await close", `conflate()` is "conflate", `collectLatest` is "collect latest", ms is
"milliseconds".

The shelf is in the middle. The flowers go from the upper left to the lower right.
"""

# "req" is a bunch of flowers, "msg" is a call or a reading, "ping" is a wait, "kill" is a cancel or a failure

DORA = {"shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True, "face": "right"}
WALTER = {"shirt": "blue", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left"}
MINT = {"top": "#d3ebc6", "side": "#93c07c"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric flower shop at night. Dora stands behind a counter at the upper left. A shelf stands in the middle, "
           "and Walter stands behind a counter at the lower right.",
    "legend": [["flowers", "req"], ["a call or a reading", "msg"], ["a wait", "ping"], ["a cancel or a failure", "kill"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {
        "left": {"wide": [-196, -170], "phone": [0, -178]},
        "right": {"wide": [196, -170], "phone": [0, -147]},
        "low": {"wide": [0, 190], "phone": [0, 176]},
    },
    "things": {
        "dora": {"kind": "ServiceDesk", "at": [-13, 0], "phone": [-8, 0], "name": "Dora", "opts": dict(DORA, sign="Cut")},
        "shelf": {"kind": "FlowerShelf", "at": [0, 0], "phone": [0, 0], "name": "Shelf", "opts": {"places": 1}},
        "walter": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "name": "Walter", "opts": dict(WALTER, sign="Tie")},
        "team": {"kind": "Crowd", "at": [13, 0], "phone": [9, 0], "name": "Team", "opts": {"people": 4, "face": "left"}},
        "team2": {"kind": "Crowd", "at": [-13, 0], "phone": [-8, 0], "name": "Team", "opts": {"people": 4, "face": "right"}},
        "table": {"kind": "FlowerShelf", "at": [0, 0], "phone": [0, 0], "name": "Table", "opts": {"places": 3, "mat": MINT}},
        "van": {"kind": "Van", "at": [13, 0], "phone": [8, 0], "name": "Van"},
        "closer": {"kind": "Person", "at": [0, -13], "phone": [0, -10], "name": "Walter", "opts": dict(WALTER, face="right")},
        "buyer": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Walter", "opts": dict(WALTER, sign="Roses?")},
        "hill": {"kind": "House", "at": [0, -13], "phone": [0, -8], "name": "Hill farm"},
        "river": {"kind": "House", "at": [13, 0], "phone": [8, 0], "name": "River farm"},
        "timer": {"kind": "AlarmClock", "at": [0, 13], "phone": [0, 8], "name": "Limit 500 ms", "tag": "over"},
        "meter": {"kind": "Gauge", "at": [-13, 0], "phone": [-8, 0], "name": "Cold room", "tag": "over", "opts": {"value": .5}},
        "tape": {"kind": "LetterTray", "at": [0, 0], "phone": [0, 0], "name": "Channel inside", "opts": {"letters": 2}},
        "reader": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Walter", "opts": WALTER},
    },
    "links": {
        "ds": ["dora", "shelf"], "sw": ["shelf", "walter"], "st": ["shelf", "team"],
        "tt": ["team2", "table"], "tv": ["table", "van"], "ct": ["closer", "table", {"variant": "dashed"}],
        "bh": ["buyer", "hill"], "br": ["buyer", "river"], "bt": ["timer", "buyer", {"variant": "dashed"}],
        "mt": ["meter", "tape"], "tr": ["tape", "reader"],
    },
    "steps": [
        {   # chapter 1, part 1: a channel and its capacity
            "part": 0,
            "title": "The shelf between Dora and Walter sets the pace of the work",
            "chips": ["`Channel(capacity = 2)`", "The sender waits at a full shelf", "`UNLIMITED` has no limit"],
            "show": ["dora", "shelf", "walter"],
            "beats": [
                {"say": "It is the night before Mother's Day. At sunrise, a van must leave your flower shop for the mothers in the hospital.",
                 "mark": ["shelf"]},
                {"say": "Dora cuts the flowers, and Walter ties them. He is slow, so Dora waits with flowers in her hand.",
                 "mark": ["dora"], "move": [["ds", "req", 800], ["ds", "ping", 3200]],
                 "notes": [["low", "RENDEZVOUS: one send each 100 ms", "plain"]]},
                {"say": "So you give the shelf two places. Now Dora waits only when the shelf is full.",
                 "mark": ["shelf"], "set": {"shelf": {"places": 2, "full": 2}}, "move": [["ds", "req", 1800], ["ds", "req", 2500], ["sw", "req", 3400]],
                 "notes": [["low", "capacity 2: 0, 0, 0, 110, 220 ms", "mint"]]},
                {"say": "In the code, the shelf is a channel, and each bunch goes to exactly one person.",
                 "mark": ["shelf"]},
                {"say": "That wait is good: no flowers pile up. Then Dora cuts the last bunch, and goes home.", "mark": ["dora"], "set": {"dora": {"clerk": False}}},
            ],
        },
        {   # chapter 2, part 2: close
            "part": 1,
            "title": "Walter waits at an empty shelf, and nobody tells him why",
            "chips": ["`hatch.close()`", "The loop ends: closed and empty", "Empty can mean later, or never"],
            "show": ["dora", "shelf", "walter"],
            "set": {"shelf": {"places": 2, "full": 0}, "dora": {"clerk": False}},
            "beats": [
                {"say": "Walter ties the last bunch, and he looks at the shelf again. It is empty, so he waits.",
                 "mark": ["walter"], "move": [["sw", "ping", 1800]],
                 "notes": [["right", "he still waited after 1010 ms", "danger"]]},
                {"say": "An empty shelf can mean two things: later, or never. He cannot know which one it is.",
                 "mark": ["shelf"]},
                {"say": "You find him there by accident. No alarm told you.", "mark": ["walter"]},
                {"say": "So Dora gets a card with one word: end. She puts it there after her last bunch.",
                 "mark": ["shelf"], "set": {"shelf": {"closed": True}, "dora": {"clerk": True}}, "move": [["ds", "msg", 2400]],
                 "notes": [["right", "close(): the loop ended after 325 ms", "mint"]]},
                {"say": "In the code, that is `close()`, and flowers on the shelf are not lost. But sunrise is near, and two hands are too few.",
                 "voice": "In the code, that is close, and flowers on the shelf are not lost. But sunrise is near, and two hands are too few.",
                 "mark": ["walter"]},
            ],
        },
        {   # chapter 3, part 3: fan-out
            "part": 2,
            "title": "Four people at one shelf tie four bunches at a time",
            "chips": ["`repeat(4) { launch { ... } }`", "The team size is the limit", "`async` for each of 5,000 orders"],
            "show": ["dora", "shelf", "team"],
            "set": {"shelf": {"places": 2, "full": 2}},
            "beats": [
                {"say": "You phone your friends, and now four people stand at one shelf. Each one takes the next bunch when the hands are free.",
                 "mark": ["team"], "move": [["st", "req", 2600], ["st", "req", 3300], ["st", "req", 4000], ["st", "req", 4700]]},
                {"say": "Nobody gives out the work, and no bunch goes to two people.",
                 "mark": ["shelf"],
                 "notes": [["right", "4 helpers: 20 items in 576 ms", "mint"]]},
                {"say": "Why not one friend for each bunch? That is faster, if you have twenty chairs and twenty pairs of scissors.",
                 "mark": ["team"],
                 "notes": [["low", "async for each item: 20 at a time", "plain"]]},
                {"say": "But with 5,000 orders, a street full of people stands in your shop. So the size of the team is the limit.",
                 "voice": "But with five thousand orders, a street full of people stands in your shop. So the size of the team is the limit.",
                 "mark": ["team"],
                 "notes": [["low", "a team of 4: at most 4 at a time", "mint"]]},
                {"say": "And all that they tie goes to one table.", "mark": ["team"]},
            ],
        },
        {   # chapter 4, part 4: fan-in and the closer, the first fix that fails
            "part": 3,
            "title": "One friend hangs up the card too early, and flowers fall",
            "chips": ["`team.joinAll(); done.close()`", "One closer, after the last one", "No helper can close the table"],
            "callout": ["warn", "Rule", "Close the channel of the results after the last sender ends."],
            "show": ["team2", "table", "van"],
            "set": {"table": {"full": 3}},
            "beats": [
                {"say": "The van stands at the table, and takes each bunch. All the flowers are in it, but it does not leave.",
                 "mark": ["van"], "set": {"van": {"load": True}}, "move": [["tt", "req", 600], ["tv", "req", 1500], ["tv", "ping", 4600]],
                 "notes": [["low", "no close: it still waited after 1001 ms", "danger"]]},
                {"say": "You know why: no card. So the first friend who is done hangs it up.",
                 "mark": ["table"], "set": {"table": {"closed": True, "full": 1}, "van": {"load": False}}},
                {"say": "That is too early. The others come with flowers in their hands, the table is closed, and the flowers fall on the floor.",
                 "mark": ["team2"], "move": [["tt", "kill", 1800], ["tt", "kill", 2600]],
                 "notes": [["low", "ClosedSendChannelException", "danger"]]},
                {"say": "So Walter ties nothing now. He waits until the last friend is done, and only then he hangs up the card.",
                 "mark": ["closer"], "add": ["closer"], "set": {"table": {"closed": True, "full": 0}, "van": {"load": True}}, "move": [["ct", "msg", 4200]],
                 "notes": [["low", "joinAll: 6 bunches, the loop ended", "mint"]]},
                {"say": "Good. But for the last bunches, there are no roses.", "mark": ["closer"]},
            ],
        },
        {   # chapter 5, part 5: select
            "part": 4,
            "title": "Walter phones two farms, and takes the first answer",
            "chips": ["`select { call.onAwait { it } }`", "The first ready clause runs", "The call that lost still runs"],
            "show": ["buyer", "hill", "river", "timer"],
            "beats": [
                {"say": "Walter phones two farms at the same time. He does not need the best answer, only the first one.",
                 "mark": ["buyer"], "move": [["bh", "msg", 600], ["br", "msg", 700]]},
                {"say": "The river farm answers first: yes, we have roses. In the code, that is `select`, and the other farm is not asked again.",
                 "voice": "The river farm answers first: yes, we have roses. In the code, that is select, and the other farm is not asked again.",
                 "mark": ["river"], "move": [["br", "msg", 400, "back"]],
                 "notes": [["right", "the first answer: 123 ms", "mint"]]},
                {"say": "But at the hill farm, a man still looks for roses in the dark. So Walter must also tell him to stop.",
                 "mark": ["hill"], "set": {"hill": {"smoke": True}}, "move": [["bh", "kill", 3400]],
                 "notes": [["low", "cancel the other call: your work", "sand"]]},
                {"say": "And if no farm answers before the clock rings, he takes the flowers from the garden.",
                 "mark": ["timer"], "set": {"timer": {"ringing": True}, "hill": {"smoke": False}},
                 "notes": [["left", "onTimeout(500)", "plain"]]},
                {"say": "The roses come. Now they must stay cold until sunrise.", "mark": ["river"]},
            ],
        },
        {   # chapter 6, part 6: callbackFlow
            "part": 5,
            "title": "The meter calls Walter, and nobody told it to stop",
            "chips": ["`callbackFlow { ... }`", "`awaitClose` takes it off the list", "The listener stays in the source"],
            "show": ["meter", "tape", "reader"],
            "beats": [
                {"say": "The cold room has an old meter. You give it your number, and it calls you with each new value.",
                 "mark": ["meter"], "move": [["mt", "msg", 1800], ["mt", "msg", 2800], ["mt", "msg", 3800]]},
                {"say": "But Walter wants the values one after the other, when he is ready.",
                 "mark": ["reader"]},
                {"say": "So the meter speaks on a tape, and Walter listens to the tape. That is `callbackFlow`.",
                 "voice": "So the meter speaks on a tape, and Walter listens to the tape. That is callback flow.",
                 "mark": ["tape"], "move": [["mt", "msg", 800], ["tr", "msg", 2600]],
                 "notes": [["left", "trySend, on the thread of the meter", "plain"]]},
                {"say": "Then Walter has all that he needs, and he goes away. But his number is still on the list of the meter.",
                 "mark": ["meter"], "move": [["mt", "kill", 3400]],
                 "notes": [["low", "no awaitClose: listeners left: 1", "danger"]]},
                {"say": "So the last line takes the number off the list: `awaitClose`. One slow job is left.",
                 "voice": "So the last line takes the number off the list: await close. One slow job is left.",
                 "mark": ["reader"],
                 "notes": [["low", "with awaitClose: listeners left: 0", "mint"]]},
            ],
        },
        {   # chapter 7, part 7: buffer, conflate, collectLatest, and the return
            "part": 6,
            "title": "Walter paints each value on a card, and he is too slow",
            "chips": ["`conflate()`", "Which values can you lose?", "`collectLatest` stops old work"],
            "show": ["meter", "tape", "reader"],
            "set": {"tape": {"name": "Values", "letters": 1}},
            "beats": [
                {"say": "Walter paints each value on a card for the van. The next value comes before his paint is dry.",
                 "mark": ["reader"], "move": [["mt", "msg", 600], ["tr", "msg", 1400], ["mt", "msg", 3200]],
                 "notes": [["left", "plain: 1 2 3 in 1255 ms", "plain"]]},
                {"say": "You can keep all the values in a tray, or you can keep only the newest. For a temperature, that is sufficient.",
                 "mark": ["tape"], "set": {"tape": {"letters": 1}},
                 "notes": [["left", "buffer(): 1 2 3 in 1033 ms", "plain"], ["low", "conflate(): 1 3 in 725 ms", "mint"]]},
                {"say": "Or he throws a half-painted card away, and starts again. But never do that with the order of a customer.",
                 "mark": ["reader"], "move": [["tr", "kill", 1000]],
                 "notes": [["low", "collectLatest: only 3 is done", "sand"]]},
                {"say": "Then the sun comes up. The last friend is done, Walter hangs up the card, and the van leaves full.",
                 "mark": ["van"], "remove": ["meter", "tape", "reader"], "add": ["team2", "table", "van", "closer"], "set": {"table": {"closed": True, "full": 0}, "van": {"load": True}}, "move": [["ct", "msg", 2400]],
                 "notes": [["left", "joinAll, and then close", "mint"], ["low", "6 bunches at the table", "mint"]]},
                {"say": "Which channel in your code does nobody close?", "mark": ["table"]},
            ],
        },
    ],
}
