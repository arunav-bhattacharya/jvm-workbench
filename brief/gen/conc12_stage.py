"""The stage of lesson conc-12: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc12.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your toy workshop, on the last evening before the holiday.
  The people      Diana, who leads the workshop, and Frank, one of the three workers at the belt.
  The stake       each toy must be ready, and each worker wants to be home for the holiday.
  The search      an empty belt is not the end of the work. So how does a worker know that the work is over?
  The first fix   one card with the word CLOSED on the belt. Frank takes it and goes home, and two workers wait all night.
  The turn        one card for each worker, after the last order. The same care helps at lunch and at the plan board.
  The return      the last evening again: all the toys are ready, and each worker is at home. How does your loop end?

What each object is in code: the belt is a `BlockingQueue` with room for 4, the clerks are producers, the workers are consumers,
Diana is `main`, a CLOSED card is a poison pill, the lunch table is the table of the philosophers, a chopstick is a lock, and the
plan board is data behind a read-write lock. Each number in the text below is a number of the lesson text.

How code is said: `BlockingQueue` is "blocking queue", `take()` is "take", `Semaphore` is "semaphore", a poison pill is "poison
pill", ms is "milliseconds".

The belt, the table or the board is in the middle. The belt runs from the clerks to Frank, and the two other workers and Diana
are a mirror pair on the other line.
"""

# "req" is an order, "poison" is a CLOSED card, "kill" is a stop, "ping" is a look at the board, "write" is a write on it

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric toy workshop. A belt with boxes runs from two clerks at the left to a worker at the right. The leader of "
           "the workshop and two more workers stand at the other two corners.",
    "legend": [["an order", "req"], ["a CLOSED card", "poison"], ["a look", "ping"], ["a stop", "kill"]],
    "view": {"wide": [-350, -206, 700, 412], "phone": [-170, -214, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -184], "phone": [0, -196]},
        "right": {"wide": [196, -184], "phone": [0, -165]},
        "low": {"wide": [0, 182], "phone": [0, 210]},
    },
    "things": {
        "belt": {"kind": "Conveyor", "at": [0, 0], "phone": [0, 0], "name": "Belt", "opts": {"cells": 6, "items": ["orange", "blue"]}},
        "clerks": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Two clerks", "opts": {"people": 2, "from": 4, "face": "right"}},
        "frank": {"kind": "Person", "at": [0, 13], "phone": [-2, 10], "name": "Frank", "opts": {"face": "left", "shirt": "orange", "skin": "light", "hair": "#a5632f"}},
        "pair": {"kind": "Crowd", "at": [13, 0], "phone": [8, 0], "name": "Two workers", "opts": {"people": 2, "from": 2, "face": "left"}},
        "diana": {"kind": "Person", "at": [-13, 0], "phone": [-10, 2], "name": "Diana", "opts": {"face": "right", "shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True}},
        "bell": {"kind": "Bell", "at": [-13, 0], "phone": [-10, 2], "name": "Bell of Diana"},
        "table": {"kind": "RoundTable", "at": [0, 0], "phone": [0, 0], "name": "Lunch table"},
        "plan": {"kind": "WallBoard", "at": [0, 0], "phone": [0, 0], "name": "Plan board", "opts": {"rows": ["dolls", "trains"]}},
        "crew": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Readers", "opts": {"people": 4, "face": "right"}},
        "boss": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Diana", "opts": {"face": "left", "shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True}},
    },
    "links": {
        "cb": ["clerks", "belt"],
        "bf": ["belt", "frank"],
        "bp": ["belt", "pair"],
        "db": ["diana", "belt", {"variant": "dashed"}],
        "lb": ["bell", "belt", {"variant": "dashed"}],
        "rp": ["crew", "plan"],
        "dp": ["boss", "plan"],
    },
    "steps": [
        {   # chapter 1, part 1: the first fix (one card) fails, and one card for each worker is the turn
            "part": 0,
            "title": "One CLOSED card sends Frank home, and two workers wait",
            "chips": ["`rail.put(PILL)` for each cook", "One pill stops one consumer", "`take()` on an empty queue"],
            "show": ["belt", "clerks", "frank", "pair", "diana"],
            "beats": [
                {"say": "It is the last evening before the holiday in your toy workshop. Two clerks put orders on a belt, and three workers take them.",
                 "mark": ["belt"], "move": [["cb", "req", 2400], ["bf", "req", 4200], ["cb", "req", 3600], ["bp", "req", 5400]],
                 "notes": [["left", "the belt is a BlockingQueue", "sand"]]},
                {"say": "Now the belt is empty. The workers do not know if the work is over.",
                 "mark": ["frank", "pair"], "set": {"belt": {"items": []}}},
                {"say": "So Diana puts a card with the word CLOSED on the belt. Frank takes it, and he goes home.",
                 "voice": "So Diana puts a card with the word closed on the belt. Frank takes it, and he goes home.",
                 "mark": ["diana"], "move": [["db", "poison", 400], ["bf", "poison", 1900]]},
                {"say": "But he took the only card. The two others wait at an empty belt all night.",
                 "mark": ["pair"], "dim": ["frank"],
                 "notes": [["low", "1 pill: 2 cooks still wait in take()", "danger"]]},
                {"say": "So each worker needs a card. In the code, that card is a poison pill.",
                 "mark": ["diana"], "dim": [], "move": [["db", "poison", 300], ["db", "poison", 1000], ["db", "poison", 1700], ["bf", "poison", 1900], ["bp", "poison", 2600], ["bp", "poison", 3300]],
                 "notes": [["low", "3 pills: 2,000 orders, 0 cooks wait", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: cards that come too early
            "part": 1,
            "title": "The cards come too early, and no toy is made",
            "chips": ["`waiter.join()`, then pills", "The pill is behind each order", "Pills while producers work"],
            "callout": ["next", "Rule", "Join each producer first. Then put one pill for each consumer."],
            "show": ["belt", "clerks", "frank", "pair", "diana"],
            "set": {"belt": {"items": []}},
            "beats": [
                {"say": "The next year, Diana wants to be fast. She puts her three cards on the belt before the first order.",
                 "mark": ["diana"], "move": [["db", "poison", 2400], ["db", "poison", 3000], ["db", "poison", 3600]]},
                {"say": "Each worker takes a card, and all three go home. No toy is made.",
                 "mark": ["frank", "pair"], "move": [["bf", "poison", 300], ["bp", "poison", 600], ["bp", "poison", 1100]],
                 "notes": [["low", "early pills: 0 of 2,000 orders", "danger"]]},
                {"say": "The belt has room for four orders. Now it is full, and the two clerks also wait without end.",
                 "mark": ["clerks"], "dim": ["frank", "pair"], "set": {"belt": {"items": ["orange", "blue", "green"]}}, "move": [["cb", "kill", 3300, "back"]]},
                {"say": "So first, Diana waits until both clerks are done. Then each card lies behind the last order.",
                 "mark": ["diana"], "dim": [], "set": {"belt": {"items": ["orange"]}}, "move": [["cb", "req", 1200], ["db", "poison", 3600]],
                 "notes": [["low", "the producers end, and then the pills", "mint"]]},
                {"say": "Frank asks a good question: is a bell not faster than all these cards?",
                 "mark": ["belt"]},
            ],
        },
        {   # chapter 3, part 3: the interrupt and the poll loop
            "part": 2,
            "title": "A bell stops the workers at once, and 53 toys are missing",
            "chips": ["`cook.interrupt()`", "The wait ends at once", "The orders that stay behind"],
            "show": ["belt", "clerks", "frank", "pair", "bell"],
            "set": {"belt": {"items": ["orange", "blue", "green"]}},
            "beats": [
                {"say": "Diana rings a bell, and all the workers go home at once. The bell is an interrupt.",
                 "mark": ["bell"], "set": {"bell": {"ringing": True}}, "move": [["lb", "kill", 500]]},
                {"say": "But the belt was not empty. Of 200 orders, 53 are lost, and no customer gets a message.",
                 "voice": "But the belt was not empty. Of two hundred orders, fifty-three are lost, and no customer gets a message.",
                 "mark": ["belt"], "dim": ["frank", "pair"],
                 "notes": [["low", "interrupt: 53 of 200 orders lost", "danger"]]},
                {"say": "Her second idea: each worker waits one second for an order, and then looks at a sign.",
                 "mark": ["frank", "pair"], "dim": [], "set": {"bell": {"ringing": False}}, "move": [["bf", "ping", 1800, "back"], ["bp", "ping", 2000, "back"]]},
                {"say": "All toys are made, but the end comes a second late. With the cards, it takes 50 ms.",
                 "voice": "All toys are made, but the end comes a second late. With the cards, it takes fifty milliseconds.",
                 "mark": ["belt"], "set": {"belt": {"items": []}}, "move": [["bf", "req", 300], ["bp", "req", 700]],
                 "notes": [["low", "poll: 1,058 ms or more. Pills: 50 ms", "mint"]]},
                {"say": "So the cards stay, and the bell is for a fire. The evening is safe, but lunch is not.",
                 "mark": ["bell"]},
            ],
        },
        {   # chapter 4, part 4: the philosophers at lunch
            "part": 3,
            "title": "Five people hold one chopstick each, and nobody eats",
            "chips": ["`left.lock(); right.lock();`", "Each one holds one, wants one", "A circle of five threads"],
            "show": ["table"],
            "beats": [
                {"say": "At noon, five people eat noodles at a round table. One chopstick lies between each two neighbours.",
                 "mark": ["table"],
                 "notes": [["left", "a chopstick is a lock", "sand"]]},
                {"say": "To eat, you need two: the left one and the right one. Each of them takes the left one first.",
                 "mark": ["table"], "set": {"table": {"hold": [0, None, None, None, None]}}},
                {"say": "On most days, this works. Today, all five take the left one at the same time.",
                 "mark": ["table"], "set": {"table": {"hold": [0, 1, 2, 3, 4]}}},
                {"say": "Now no chopstick is on the table. Each person waits for a neighbour, and the circle has no end.",
                 "mark": ["table"],
                 "notes": [["low", "0 of 1,000 meals, 5 deadlocked", "danger"]]},
                {"say": "That is a deadlock of five threads. The noodles get cold, so who must change what?",
                 "mark": ["table"],
                 "notes": [["right", "findDeadlockedThreads(): 5", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: an order for the locks, or one seat less
            "part": 4,
            "title": "The lower number first, and one person always eats",
            "chips": ["`lower.lock(); higher.lock();`", "The circle has a gap", "Locks with no number"],
            "show": ["table"],
            "set": {"table": {"numbers": True}},
            "beats": [
                {"say": "Frank gives each chopstick a number, from zero to four. The new rule: take the lower number first.",
                 "mark": ["table"]},
                {"say": "Four people still take the left one first. But the last person sits between four and zero, so she starts with zero.",
                 "mark": ["table"], "set": {"table": {"hold": [0, 1, 2, 3, None]}}},
                {"say": "A neighbour has zero, so she waits with an empty hand. Number four stays free, and one person eats.",
                 "mark": ["table"], "set": {"table": {"hold": [0, 1, 2, 3, 3], "eat": [3]}},
                 "notes": [["low", "lower first: 1,000 of 1,000 meals", "mint"]]},
                {"say": "Or Diana lets only four people sit down. Then one of them always gets two chopsticks: that is a semaphore.",
                 "mark": ["table"], "set": {"table": {"seats": 4, "numbers": False, "hold": [0, 0, 2, 2, None], "eat": [0, 2]}},
                 "notes": [["right", "new Semaphore(4)", "mint"]]},
                {"say": "Both ways, all of them eat. But now Diana waits.",
                 "mark": ["table"]},
            ],
        },
        {   # chapter 6, part 6: readers and one writer, and the return
            "part": 5,
            "title": "The readers always come first, and Diana cannot write",
            "chips": ["`new ReentrantReadWriteLock()`", "A new reader waits behind her", "A lock where readers go first"],
            "callout": ["warn", "Rule", "Do not let new readers pass a writer that waits."],
            "show": ["plan", "crew", "boss"],
            "beats": [
                {"say": "The plan of the day is on a board, and the workers read it together. To write a change, Diana needs it alone.",
                 "mark": ["plan"], "move": [["rp", "ping", 1200, "back"], ["dp", "write", 4800]]},
                {"say": "The old rule: readers go first. One leaves and the next one comes, so Diana waits until all of them stop.",
                 "mark": ["boss"], "move": [["rp", "ping", 600, "back"], ["rp", "ping", 1600, "back"], ["rp", "ping", 2600, "back"], ["dp", "kill", 3800, "back"]],
                 "notes": [["low", "readers first: she waits 1,376 ms", "danger"]]},
                {"say": "The new rule: a new reader stands behind Diana. Now she waits 3 ms at most.",
                 "voice": "The new rule: a new reader stands behind Diana. Now she waits three milliseconds at most.",
                 "mark": ["boss", "plan"], "set": {"plan": {"rows": ["dolls", "trains", "!bears"]}}, "move": [["dp", "write", 3000]],
                 "notes": [["low", "lock of the JDK: 0 to 3 ms", "mint"]]},
                {"say": "On the last evening, the toys are ready, and each worker takes a card and goes home.",
                 "mark": ["belt"], "remove": ["plan", "crew", "boss"], "add": ["belt", "clerks", "frank", "pair", "diana"], "set": {"belt": {"items": []}}, "move": [["bf", "poison", 1800], ["bp", "poison", 2200], ["bp", "poison", 2800]],
                 "notes": [["low", "one pill for each consumer", "mint"]]},
                {"say": "In your code, how does each loop round a take call end?",
                 "mark": ["frank"]},
            ],
        },
    ],
}
