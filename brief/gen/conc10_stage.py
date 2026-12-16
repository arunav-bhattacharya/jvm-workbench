"""The stage of lesson conc-10: one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc10.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your museum, on the day when it opens.
  The people      David, who opens the door, and Emily, who works at the slowest ticket desk.
  The stake       a school class waits outside, and it must not see an empty room.
  The search      what must David wait for: a time, a number of people, or a free place?
  The first fix   an alarm clock. It rings when two of the three rooms are not ready.
  The turn        the door gets a number, and each helper lowers it. The door waits for events, and not for a time.
  The return      the next morning, each room is full when the class comes in. Where does your code wait with no limit?

What each object is in code: the door with the number is a `CountDownLatch`, then a `CyclicBarrier`, then a `Phaser`; each helper
and each desk is a thread; the balcony is a service with a limit; the board with the tokens is a `Semaphore`, and a token is a
permit. Each number in the text below is a number of the lesson text.

How code is said: `CountDownLatch` is "countdown latch", `await` is "await", `CyclicBarrier` is "cyclic barrier", `Semaphore` is
"semaphore", `Phaser` is "phaser", `finally` is "finally", ms is "milliseconds".

The door is in the middle. The people and the desks are mirror pairs round it.
"""

# "req" is a person who arrives, "ping" is a look at the number, "msg" is a token, "kill" is a person who goes

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric door of a museum with a number over it. A door keeper with an alarm clock and three helpers stand round it, "
           "and a school class waits.",
    "legend": [["arrives", "req"], ["a look", "ping"], ["a token", "msg"], ["goes away", "kill"]],
    "view": {"wide": [-350, -214, 700, 428], "phone": [-170, -214, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -192], "phone": [0, -196]},
        "right": {"wide": [196, -192], "phone": [0, -165]},
        "low": {"wide": [0, 190], "phone": [0, 216]},
    },
    "things": {
        "gate": {"kind": "CountGate", "at": [0, 0], "phone": [0, 0], "name": "Museum door", "opts": {"count": ""}},
        "david": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "David", "opts": {"face": "right", "shirt": "blue", "skin": "deep", "hair": "#1f1a17"}},
        "team": {"kind": "Crowd", "at": [12, 0], "phone": [7, 0], "name": "Three helpers", "opts": {"people": 3, "face": "left"}},
        "clock": {"kind": "AlarmClock", "at": [-13, 0], "phone": [-10, 2], "name": "Clock"},
        "kids": {"kind": "Crowd", "at": [0, 12], "phone": [-2, 9], "name": "School class", "opts": {"people": 4, "from": 3, "face": "left"}},
        "d0": {"kind": "ServiceDesk", "at": [0, -13], "phone": [0, -8], "name": "Desk 0", "opts": {"sign": "Tickets", "shirt": "green", "skin": "light", "hair": "#a5632f"}},
        "d1": {"kind": "ServiceDesk", "at": [-13, 0], "phone": [-10, 2], "name": "Desk 1", "opts": {"sign": "Tickets", "shirt": "orange", "skin": "mid", "hair": "#3b2a20"}},
        "emily": {"kind": "ServiceDesk", "at": [13, 0], "phone": [8, 0], "name": "Desk 2: Emily", "opts": {"sign": "Tickets", "shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True}},
        "total": {"kind": "BidBoard", "at": [0, 13], "phone": [-3, 11], "name": "Total", "opts": {"value": ""}},
        "balc": {"kind": "Balcony", "at": [0, 0], "phone": [0, 0], "name": "Balcony", "opts": {"people": 0, "limit": "5"}},
        "rack": {"kind": "TokenRack", "at": [0, -13], "phone": [0, -8], "name": "Tokens", "opts": {"tokens": 5}},
        "vis": {"kind": "Crowd", "at": [13, 0], "phone": [8, 0], "name": "Visitors", "opts": {"people": 8, "face": "left"}},
        "h0": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Helper 0", "opts": {"face": "right", "shirt": "green", "skin": "light", "hair": "#a5632f"}},
        "h1": {"kind": "Person", "at": [-13, 0], "phone": [-10, 2], "name": "Helper 1", "opts": {"face": "right", "shirt": "orange", "skin": "mid", "hair": "#3b2a20", "bun": True}},
        "h2": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Helper 2", "opts": {"face": "left", "shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True}},
    },
    "links": {
        "lk": ["clock", "gate", {"variant": "dashed"}],
        "ld": ["david", "gate"],
        "lt": ["team", "gate"],
        "c0": ["d0", "gate"],
        "c1": ["d1", "gate"],
        "c2": ["emily", "gate"],
        "ct": ["gate", "total", {"variant": "dashed"}],
        "vr": ["rack", "balc", {"variant": "dashed"}],
        "vb": ["vis", "balc"],
        "p0": ["h0", "gate"],
        "p1": ["h1", "gate"],
        "p2": ["h2", "gate"],
    },
    "steps": [
        {   # chapter 1, part 1: a guess about a time, and then three events
            "part": 0,
            "title": "The clock opens the door too early, and the number does not",
            "chips": ["`loaded.await()`", "The gate opens at zero", "A sleep is a guess"],
            "show": ["gate", "david", "team", "clock", "kids"],
            "beats": [
                {"say": "Your museum opens today, and a school class waits. Three helpers fill the last three rooms.",
                 "mark": ["team", "kids"]},
                {"say": "David sets a clock, and he opens the door when it rings. But two rooms are still empty.",
                 "mark": ["david", "clock"], "set": {"clock": {"ringing": True}, "gate": {"open": True}}, "move": [["lk", "ping", 300], ["ld", "req", 1400]],
                 "notes": [["low", "open at 270 ms, last room at 420 ms", "danger"]]},
                {"say": "A clock is a guess. So the door gets a number, and the number is three.",
                 "mark": ["gate"], "set": {"gate": {"open": False, "count": "3"}, "clock": {"ringing": False}}},
                {"say": "Each helper lowers the number by one when a room is ready. At zero, the door opens.",
                 "mark": ["team"], "set": {"gate": {"open": True, "count": "0"}}, "move": [["lt", "req", 0], ["lt", "req", 900], ["lt", "req", 1800]],
                 "notes": [["low", "open at 421 ms", "mint"]]},
                {"say": "That is a countdown latch: David waits for three events, and not for a time. But one day, one event does not come.",
                 "mark": ["gate"]},
            ],
        },
        {   # chapter 2, part 2: one event that does not come
            "part": 1,
            "title": "Helper 2 runs out of her room, and the number stays at one",
            "chips": ["`countDown()` in `finally`", "A latch opens one time", "`await()` with no time limit"],
            "show": ["gate", "david", "h1", "h2", "total"],
            "set": {"gate": {"count": "3"}, "total": {"name": "Failures"}},
            "beats": [
                {"say": "The next morning, a lamp falls in the room of helper 2. She runs out, and forgets the number.",
                 "voice": "The next morning, a lamp falls in the room of helper two. She runs out, and forgets the number.",
                 "mark": ["h2"], "set": {"gate": {"count": "1"}}, "move": [["p1", "req", 300]]},
                {"say": "The number stays at one. David waits, and gives up after two seconds, because his wait has a limit.",
                 "mark": ["david"], "move": [["ld", "ping", 500, "back"], ["ld", "kill", 3600, "back"]],
                 "notes": [["low", "await(2, SECONDS): false", "danger"]]},
                {"say": "With no limit, he waits without end.",
                 "mark": ["gate"]},
                {"say": "So a new rule: each helper lowers the number on the way out, also when a lamp falls. That is `finally`.",
                 "voice": "So a new rule: each helper lowers the number on the way out, also when a lamp falls. That is finally.",
                 "mark": ["h2"], "set": {"gate": {"count": "0", "open": True}}, "move": [["p2", "req", 600]],
                 "notes": [["low", "open after 419 to 426 ms", "mint"]]},
                {"say": "But an open door does not say that each room is good. So the failures go on a list, and David reads it.",
                 "mark": ["total"], "set": {"total": {"value": "lamp"}}},
            ],
        },
        {   # chapter 3, part 3: one meeting for each day
            "part": 2,
            "title": "The door stays open, and the total of day three is wrong",
            "chips": ["`new CyclicBarrier(3, action)`", "The door closes after each round", "A latch for more than one round"],
            "show": ["gate", "d0", "d1", "emily", "total"],
            "set": {"gate": {"count": "0", "open": True}},
            "beats": [
                {"say": "In the evening, three desks count their money, day by day. Emily has the slowest desk.",
                 "mark": ["emily"]},
                {"say": "They meet at the same door. But it opened on day one, and it stays open.",
                 "mark": ["gate"], "move": [["c0", "req", 1500]]},
                {"say": "So on day three, desk zero adds its new number to old ones. The total is 8,000, and not 18,000.",
                 "voice": "So on day three, desk zero adds its new number to old ones. The total is eight thousand, and not eighteen thousand.",
                 "mark": ["total"], "set": {"total": {"value": "8,000", "bad": True}}, "move": [["ct", "req", 2600]],
                 "notes": [["low", "day 3 with a latch: 8,000", "danger"]]},
                {"say": "They need a door that closes again after each day: a cyclic barrier. The last desk to arrive adds the numbers.",
                 "mark": ["gate"], "set": {"gate": {"count": "3", "open": False}, "total": {"value": "18,000", "bad": False}}, "move": [["c0", "req", 600], ["c1", "req", 1400], ["c2", "req", 2800], ["ct", "back", 4200]],
                 "notes": [["low", "day 3 with a barrier: 18,000", "mint"]]},
                {"say": "Now each day waits for all three desks. And what if one does not come?",
                 "mark": ["gate"]},
            ],
        },
        {   # chapter 4, part 4: a party that does not come
            "part": 3,
            "title": "Emily goes home, and the two other desks wait for her",
            "chips": ["`await(300, MILLISECONDS)`", "One timeout breaks the round", "A wait with no time limit"],
            "callout": ["next", "Rule", "Give each wait on a latch or a barrier a time limit."],
            "show": ["gate", "d0", "d1", "emily", "total"],
            "set": {"gate": {"count": "3"}},
            "beats": [
                {"say": "On day four, Emily does not feel well, and she goes home before the count.",
                 "mark": ["emily"], "set": {"emily": {"clerk": False}}},
                {"say": "The two other desks arrive, and the number shows one. It does not say who is missing.",
                 "mark": ["gate"], "set": {"gate": {"count": "1"}}, "move": [["c0", "req", 0], ["c1", "req", 600]]},
                {"say": "Desk zero waits 300 ms, and then it leaves with a timeout. That breaks the meeting, so desk one also gets an exception.",
                 "voice": "Desk zero waits three hundred milliseconds, and then it leaves with a timeout. That breaks the meeting, so desk one also gets an exception.",
                 "mark": ["d0", "d1"], "move": [["c0", "kill", 2200, "back"], ["c1", "kill", 4200, "back"]],
                 "notes": [["left", "TimeoutException", "danger"], ["right", "BrokenBarrierException", "danger"]]},
                {"say": "The door stays broken until somebody resets it. But both desks know at once that the count failed.",
                 "mark": ["gate"], "set": {"gate": {"count": "!"}},
                 "notes": [["low", "barrier.reset()", "plain"]]},
                {"say": "So much for people who must all come. At the balcony, David has the opposite problem.",
                 "mark": ["gate"]},
            ],
        },
        {   # chapter 5, part 5: five tokens for the balcony
            "part": 4,
            "title": "Five tokens keep the balcony safe, and each visitor waits longer",
            "chips": ["`permits.acquire()`", "Five calls at one time", "A wait with no time limit"],
            "show": ["balc", "rack", "vis"],
            "beats": [
                {"say": "The old balcony has the best view, and it carries five people. Now twenty visitors come at once.",
                 "mark": ["balc", "vis"]},
                {"say": "So David hangs five tokens on a board. No token, no balcony.",
                 "mark": ["rack"],
                 "notes": [["left", "a token is a permit", "sand"]]},
                {"say": "A visitor takes a token, goes up, and hangs the token back at the end. That is a semaphore.",
                 "mark": ["rack", "balc"], "set": {"rack": {"tokens": 0}, "balc": {"people": 5}}, "move": [["vr", "msg", 200], ["vb", "req", 800], ["vr", "msg", 2600, "back"]],
                 "notes": [["left", "acquire(), and then release()", "mint"]]},
                {"say": "All twenty visits took 528 ms, and not 142 ms. The balcony held.",
                 "voice": "All twenty visits took about half a second. That is slower, and the balcony held.",
                 "mark": ["balc"], "set": {"vis": {"people": 5}},
                 "notes": [["low", "5 at one time: 528 ms", "mint"]]},
                {"say": "But David counts tokens, and he does not count people. One day, that is a problem.",
                 "mark": ["rack"]},
            ],
        },
        {   # chapter 6, part 6: a permit has no owner
            "part": 5,
            "title": "Three visitors hang back tokens that they did not take",
            "chips": ["`acquire()` before the `try`", "A permit has no owner", "`release()` with no `acquire()`"],
            "callout": ["warn", "Rule", "Release only a permit that your thread took."],
            "show": ["balc", "rack", "vis"],
            "set": {"rack": {"tokens": 0}, "balc": {"people": 5}, "vis": {"people": 3}},
            "beats": [
                {"say": "Five visitors are on the balcony, and the board is empty. Three more wait.",
                 "mark": ["vis"]},
                {"say": "Their bus leaves, so they must go. The sign says: leave a token here when you go.",
                 "mark": ["vis"], "move": [["vb", "kill", 400, "back"]]},
                {"say": "So each of them hangs a token on the board, and they took none. The board asks no question.",
                 "mark": ["rack"], "set": {"rack": {"tokens": 3}},
                 "notes": [["left", "3 release() with no acquire()", "danger"]]},
                {"say": "The five others come down, and now the board has eight tokens. Eight people go up, and the balcony cracks.",
                 "mark": ["balc"], "set": {"rack": {"tokens": 0}, "balc": {"people": 8, "crack": True}}, "move": [["vr", "msg", 1200, "back"], ["vr", "msg", 2800]],
                 "notes": [["low", "a limit of 5, and 8 at one time", "danger"]]},
                {"say": "So only a person who took a token gives one back: acquire stands before the try. Next, the yearly count.",
                 "mark": ["rack"], "set": {"rack": {"tokens": 5}, "balc": {"people": 0, "crack": False}},
                 "notes": [["low", "acquire() before the try: 5", "mint"]]},
            ],
        },
        {   # chapter 7, part 7: a group that changes, and the return
            "part": 6,
            "title": "Helper 2 signs out, and the door waits for two",
            "chips": ["`phaser.arriveAndDeregister()`", "The group can change", "A fixed number of parties"],
            "show": ["gate", "h0", "h1", "h2", "total"],
            "set": {"gate": {"count": "3"}, "total": {"name": "Round", "value": "count"}},
            "beats": [
                {"say": "One time each year, three helpers count all the objects, check the lists, and write a report. They meet after each round.",
                 "mark": ["total"]},
                {"say": "Helper 2 goes home after the count. A door that always wants three people never opens again.",
                 "voice": "Helper two goes home after the count. A door that always wants three people does not open again.",
                 "mark": ["h2"], "move": [["p2", "kill", 800, "back"]]},
                {"say": "So at this door, a helper can sign out. Now the number starts at two, and the two others go on.",
                 "mark": ["gate"], "set": {"gate": {"count": "2"}, "total": {"value": "check"}}, "move": [["p0", "req", 2400], ["p1", "req", 2600]],
                 "notes": [["low", "Phaser: 3 parties, then 2", "mint"]]},
                {"say": "That is a phaser. The next morning, the school class comes in, and each room is full.",
                 "mark": ["gate"], "remove": ["h1", "h2", "h0", "total"], "add": ["david", "clock", "kids", "team"], "set": {"gate": {"count": "0", "open": True}},
                 "notes": [["low", "the door waits for three events", "mint"]]},
                {"say": "In your code, which await has no time limit?",
                 "mark": ["gate"]},
            ],
        },
    ],
}
