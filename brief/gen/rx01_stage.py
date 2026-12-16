"""The stage of lesson rx-01: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/rx01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your apple orchard, on the day when the new picking machine comes.
  The people      Wayne, who drives the machine, and Polly, who packs the apples by hand.
  The stake       the van drives to the market tonight, and the apples at the bottom of the heap get brown.
  The search      who decides how many apples come, the fast one or the slow one?
  The first fix   a bigger shed for the heap. It also gets full, only later.
  The turn        Polly writes a card: two apples, and then wait for my next card.
  The return      the van leaves full, and no apple is brown. In your code, which queue has no limit?

What each object is in code: Wayne's machine is the publisher, Polly is the subscriber, the card is `request(n)`, the heap is a queue with no
limit, the crate is the buffer of `SubmissionPublisher`, a helper at the telephone is a thread that blocks.
Each number in the text below is a number of the lesson text.

How code is said: `request(n)` is "request", `submit` and `offer` are words, `cancel` is a word.

The machine, the heap (or the crate) and Polly stand on one line. The van is at the upper right. A tree (later the shops) is at the lower left.
"""

# "req" is an apple, "msg" is a card of Polly, "kill" is an apple that is lost, "ping" is a telephone call

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric apple orchard. A machine with a driver picks apples at the left, and a woman packs them at a table at the right. "
           "A heap of apples grows between them, and a van waits behind.",
    "legend": [["an apple", "req"], ["a card of Polly", "msg"], ["a lost apple", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "wayne": {"kind": "AppleMachine", "at": [-13, 0], "phone": [-8, 0], "name": "Wayne"},
        "heap": {"kind": "AppleHeap", "at": [0, 0], "phone": [0, 0], "name": "Heap", "opts": {"size": 1}},
        "phone": {"kind": "Telephone", "at": [0, 0], "phone": [0, 0], "name": "Telephone"},
        "polly": {"kind": "ApplePacker", "at": [13, 0], "phone": [8, 0], "name": "Polly", "opts": {"skin": "light", "hair": "#c98b45", "bun": True, "shirt": "blue"}},
        "van": {"kind": "Van", "at": [0, 13], "phone": [-1, 8], "name": "To the market", "tag": "over"},
        "tree": {"kind": "AppleTree", "at": [0, -13], "phone": [0, -8], "name": "Your orchard"},
        "shops": {"kind": "Crowd", "at": [0, -13], "phone": [0, -9], "name": "Shops", "opts": {"people": 5, "face": "right"}},
    },
    "links": {
        "wh": ["wayne", "heap"], "hp": ["heap", "polly"], "wp": ["wayne", "polly"],
        "st": ["shops", "phone"], "pt": ["phone", "polly"],
    },
    "steps": [
        {   # chapter 1, part 1: plain push. The first fix that fails
            "part": 0,
            "title": "Wayne picks fast, Polly packs slowly, and the heap grows",
            "chips": ["`packer.execute { }`", "A queue with no limit", "Work that hides in the memory"],
            "show": ["wayne", "heap", "polly", "van", "tree"],
            "beats": [
                {"say": "Your apple orchard has a new machine, and tonight the van takes the apples to the market.",
                 "mark": ["wayne"], "set": {"wayne": {"apples": 3}}, "move": [["wh", "req", 2600], ["wh", "req", 3400]]},
                {"say": "Wayne drives it, and Polly packs by hand. He is fast, and the heap grows to the roof.",
                 "mark": ["heap"], "set": {"heap": {"size": 3}, "polly": {"apples": 2}}, "move": [["wh", "req", 400], ["wh", "req", 1000], ["wh", "req", 1600], ["hp", "slow", 2400]]},
                {"say": "You rent a bigger shed, and it also gets full, only later. The lowest apples are brown.",
                 "mark": ["heap"], "set": {"heap": {"size": 4}}, "notes": [["left", "plain push: 99,054 wait in memory", "danger"]]},
                {"say": "In the code, the heap is a queue in memory. So Polly writes a card: two apples, and then wait.",
                 "mark": ["polly"], "set": {"polly": {"card": "2"}}},
                {"say": "That is backpressure, and now Wayne is as slow as she is. Is that a loss?",
                 "mark": ["wayne"], "set": {"heap": {"size": 1}}, "notes": [["right", "with demand: 257 wait at most", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the contract
            "part": 1,
            "title": "Three apples are ready, and Wayne sends two",
            "chips": ["`subscription.request(2)`", "Ready is not permission", "More items than she asked for"],
            "callout": ["next", "Rule", "A publisher sends an item only after the subscriber asks for it."],
            "show": ["wayne", "polly", "van", "tree"],
            "set": {"wayne": {"apples": 3}, "polly": {"card": "", "apples": 0}},
            "beats": [
                {"say": "It is not: she packs the same number, and no apple is brown. So the card is a contract now.",
                 "mark": ["polly"]},
                {"say": "Wayne has three apples ready, and he sends none. She did not ask yet.",
                 "mark": ["wayne"], "notes": [["left", "3 are ready, and none moves", "plain"]]},
                {"say": "She asks for two, and two come. The third one is ready, and it waits for a new card.",
                 "mark": ["polly"], "set": {"polly": {"card": "2", "apples": 2}, "wayne": {"apples": 1}}, "move": [["wp", "msg", 200, "back"], ["wp", "req", 1400], ["wp", "req", 2100]]},
                {"say": "In the code, Wayne is the publisher, and Polly is the subscriber. Each card is a `request`.",
                 "voice": "In the code, Wayne is the publisher, and Polly is the subscriber. Each card is a request.",
                 "mark": ["wayne", "polly"]},
                {"say": "She asks for two more, gets one, and he says: complete. What if no card comes?",
                 "mark": ["wayne"], "set": {"polly": {"apples": 3}, "wayne": {"apples": 0}}, "move": [["wp", "msg", 300, "back"], ["wp", "req", 1600]], "notes": [["right", "onNext(3), and then onComplete", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: request(0) and four rules
            "part": 2,
            "title": "The card says zero, and the machine stands still",
            "chips": ["`request(0)`", "Demand never times out", "A stall with no error"],
            "show": ["wayne", "polly", "van", "tree"],
            "set": {"wayne": {"apples": 3}, "polly": {"card": "0", "apples": 0}},
            "beats": [
                {"say": "Then Wayne waits, with no end. One morning, Polly writes a zero on her card.",
                 "mark": ["polly"], "move": [["wp", "msg", 3300, "back"]]},
                {"say": "A strict machine rings a bell for that mistake. This one says nothing, and the line stands still.",
                 "mark": ["wayne"], "notes": [["left", "request(0): no signal at all", "danger"]]},
                {"say": "In the code, look for this first. A stream that stops with no error often has a subscriber that requested nothing.",
                 "mark": ["polly"]},
                {"say": "Polly has rules too. To stop Wayne, she does not throw an apple at him: she calls `cancel`.",
                 "voice": "Polly has rules too. To stop Wayne, she does not throw an apple at him: she calls cancel.",
                 "mark": ["polly"], "move": [["wp", "msg", 4300, "back"]]},
                {"say": "And a card with no limit brings back the old heap. But what if Wayne cannot wait?",
                 "mark": ["wayne"], "notes": [["right", "Long.MAX_VALUE: backpressure is off", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: submit and offer
            "part": 3,
            "title": "The crate has two places, and eight apples fall",
            "chips": ["`submit(...)` and `offer(...)`", "Wait, or lose the item", "A drop that nobody sees"],
            "show": ["wayne", "heap", "polly", "van", "tree"],
            "set": {"wayne": {"apples": 3}, "heap": {"crate": True, "apples": 2, "sign": "2", "name": "Crate"}, "polly": {"apples": 1}},
            "beats": [
                {"say": "You put a crate between the two, with a fixed number of places. When it is full, Wayne has two ways.",
                 "mark": ["heap"]},
                {"say": "With `submit`, he stands still until a place is free. With `offer`, he goes on, and the apple falls.",
                 "voice": "With submit, he stands still until a place is free. With offer, he goes on, and the apple falls.",
                 "mark": ["wayne"], "set": {"heap": {"lost": 2}}, "move": [["wh", "ping", 600], ["wh", "kill", 4600]]},
                {"say": "He offers ten apples to a crate with two places, and eight are lost. Each one was good.",
                 "mark": ["heap"], "set": {"heap": {"lost": 3}}, "move": [["wh", "kill", 700], ["wh", "kill", 1500], ["wh", "kill", 2300]], "notes": [["left", "offer: dropped 8 of 10", "danger"]]},
                {"say": "So use `submit` when he can wait, and `offer` only when he must not.",
                 "voice": "So use submit when he can wait, and offer only when he must not.",
                 "mark": ["wayne"], "notes": [["right", "submit: the producer waits", "mint"]]},
                {"say": "A crate has a limit, and a heap has none. But does all this make Polly faster?",
                 "mark": ["polly"]},
            ],
        },
        {   # chapter 5, part 5: non-blocking is not faster, and the return
            "part": 4,
            "title": "One call is not faster, and few helpers hold many calls",
            "chips": ["`Mono.delay(...)`", "No thread waits for a call", "A block on an event loop"],
            "show": ["wayne", "phone", "polly", "van", "shops"], "links": {"wp": "hide"},
            "set": {"wayne": {"apples": 0}, "polly": {"apples": 4}},
            "beats": [
                {"say": "It does not: each box takes her the same time. The gain is in the office, at the telephone.",
                 "mark": ["phone"]},
                {"say": "At noon, 1,000 shops call, and each one waits for a price. A helper for each call is too much.",
                 "voice": "At noon, a thousand shops call, and each one waits for a price. A helper for each call is too much.",
                 "mark": ["shops"], "set": {"phone": {"state": "ring"}}, "move": [["st", "ping", 500], ["st", "ping", 1300], ["st", "ping", 2100]], "notes": [["left", "200 threads that block: 656 ms", "danger"]]},
                {"say": "In the code, no thread waits: a callback brings the answer.",
                 "mark": ["phone"], "set": {"phone": {"state": "down"}}, "notes": [["right", "no thread blocks: 173 ms", "mint"]]},
                {"say": "Virtual threads do the same for a plain question. Reactive code is for a stream, such as your apples.",
                 "mark": ["wayne"], "set": {"wayne": {"apples": 3}}},
                {"say": "The van leaves full, and no apple is brown. In your code, which queue has no limit?",
                 "mark": ["van"]},
            ],
        },
    ],
}
