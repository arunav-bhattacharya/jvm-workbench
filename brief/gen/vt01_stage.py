"""The stage of lesson vt-01: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/vt01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your taxi company on a rainy Monday, with 200 taxis.
  The people      June, who answers the telephone, and Arthur, a passenger who must go to the doctor. You own the company.
  The stake       Arthur stands in the rain and no taxi is free, and almost all taxis stand still in front of a door.
  The search      which taxis drive at this moment? Almost none: each one waits for its passenger.
  The first fix   more taxis: the garage is full, and one slow doctor eats the new ones. Then a paper note for the next driver: the taxis
                  are free, and nobody knows who ordered the trip.
  The turn        a ride card for each passenger: the card keeps the full trip, and each free taxi can take the card.
  The return      the next rainy Monday: Arthur gets a taxi at once, and the doctor is as slow as before. Which threads in your code only
                  wait?

What each object is in code: a taxi is a platform thread, a trip is a request, the doctor is a slow service, the paper note is a callback,
and the ride card is a virtual thread.
Each number in the text below is a number of the lesson text.

How code is said: `thenCompose` is "then compose", `WallDemo` is not said.

The taxis are in the middle. June is at the upper left, Arthur is at the lower left, and the doctor is at the upper right.
"""

# "ping" is a telephone call, "req" is a trip, "write" is a note or a card, "kill" is a trip that goes wrong

JUNE = {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right", "sign": "Calls"}
ARTHUR = {"shirt": "yellow", "skin": "light", "hair": "#c9ced8", "glasses": True, "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric street with three yellow taxis in the middle. A clerk with a telephone and a passenger stand on the left, "
           "and the house of a doctor stands on the right.",
    "legend": [["a telephone call", "ping"], ["a trip", "req"], ["a note or a card", "write"], ["a trip that goes wrong", "kill"]],
    "view": {"wide": [-350, -206, 700, 418], "phone": [-170, -220, 340, 430]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 190], "phone": [0, 194]},
    },
    "things": {
        "june": {"kind": "ServiceDesk", "at": [-13, 0], "phone": [-8, 0], "name": "June", "opts": JUNE},
        "row": {"kind": "TaxiRow", "at": [0, 0], "phone": [0, 0], "name": "200 taxis", "opts": {"wait": True}},
        "taxi": {"kind": "Taxi", "at": [0, 0], "phone": [0, 0], "name": "Taxi"},
        "arthur": {"kind": "Person", "at": [0, -13], "phone": [1, -9], "name": "Arthur", "opts": ARTHUR},
        "doctor": {"kind": "DoctorHouse", "at": [0, 13], "phone": [0, 8], "name": "Doctor", "tag": "over"},
        "queue": {"kind": "Crowd", "at": [13, 0], "phone": [9, -1], "name": "In the rain", "opts": {"people": 4, "from": 4, "face": "left"}},
        "note": {"kind": "Docs", "at": [13, 0], "phone": [9, -1], "name": "Paper note"},
        "card": {"kind": "RideCard", "at": [13, 0], "phone": [9, -1], "name": "Ride card", "opts": {"name": "Arthur"}},
    },
    "links": {
        "jr": ["june", "row"], "jt": ["june", "taxi"],
        "ar": ["arthur", "row"], "at": ["arthur", "taxi"],
        "rd": ["row", "doctor"], "td": ["taxi", "doctor"],
        "qr": ["queue", "row", {"variant": "dashed"}],
        "nt": ["note", "taxi", {"variant": "dashed"}],
        "ct": ["card", "taxi", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the wall
            "part": 0,
            "title": "No taxi is free, and almost all taxis stand still",
            "chips": ["A pool of 200 threads", "Each request holds one thread", "The queue grows each second"],
            "show": ["june", "row", "arthur", "doctor"],
            "beats": [
                {"say": "It is a rainy Monday, and your 200 taxis are all busy. Arthur stands at his door, and he must go to the doctor.",
                 "voice": "It is a rainy Monday, and your two hundred taxis are all busy. Arthur stands at his door, and he must go to the doctor.",
                 "mark": ["arthur"]},
                {"say": "He calls June again and again. She has no taxi for him.",
                 "mark": ["june"], "move": [["jr", "ping", 400], ["jr", "ping", 1600]]},
                {"say": "So you drive through the town, and you look. Almost each taxi stands in front of a house, with its engine off.",
                 "mark": ["row"], "move": [["rd", "req", 800]],
                 "notes": [["low", "200 threads / 0.2 s = 1,000 in one second", "danger"]]},
                {"say": "Each driver waits for his own passenger, to take him home. In the code, a taxi is a thread, and a trip is a request.",
                 "mark": ["row", "doctor"]},
                {"say": "How many taxis do you need?", "mark": ["row"]},
            ],
        },
        {   # chapter 2, part 2: Little's law
            "part": 1,
            "title": "One slow doctor eats your taxis",
            "chips": ["`L = λ × W`", "Trips inside = rate × time", "A slow service, fewer requests"],
            "callout": ["next", "Rule", "The threads that you need: the arrival rate multiplied by the latency."],
            "show": ["june", "row", "doctor", "queue"],
            "beats": [
                {"say": "June has an easy rule. Count the trips that start in an hour, and multiply by the time of one trip.",
                 "mark": ["june"], "move": [["jr", "req", 2200]]},
                {"say": "The result is the number of taxis on the road. In the code, this is Little's law.",
                 "mark": ["row"],
                 "notes": [["left", "1,500 a second × 0.2 s = 300 threads", "sand"]]},
                {"say": "Then the doctor gets slow. Each visit takes longer, so each taxi waits longer in front of the door.",
                 "mark": ["doctor"], "move": [["rd", "req", 2400]]},
                {"say": "You have the same taxis and the same drivers, and they make far fewer trips. More people stand in the rain.",
                 "mark": ["queue"], "set": {"queue": {"people": 8}}, "move": [["qr", "ping", 3000]],
                 "notes": [["right", "a slow service: 156 a second", "danger"]]},
                {"say": "So you do what each owner does: you buy more taxis.", "mark": ["row"]},
            ],
        },
        {   # chapter 3, part 3: the cost of a platform thread. The first fix that fails
            "part": 2,
            "title": "Each new taxi needs a place, and the garage is full",
            "chips": ["`new Thread(...).start()`", "One thread of the system each", "unable to create native thread"],
            "show": ["june", "row", "arthur", "doctor"],
            "set": {"row": {"name": "Garage"}},
            "beats": [
                {"say": "The new taxis help, for some days. But each one needs a driver and a place in the garage.",
                 "mark": ["row"]},
                {"say": "And it needs all of this when it only waits. Then the garage is full, and the next taxi stays outside.",
                 "mark": ["row"],
                 "notes": [["left", "one JVM: 8,162 threads, and no more", "danger"]]},
                {"say": "In the code, a platform thread is one thread of the operating system, with its own stack.",
                 "mark": ["row"],
                 "notes": [["right", "4,000 threads: about 206 MB", "danger"]]},
                {"say": "Arthur is still in the rain. You bought more taxis to stand still, and that costs much.",
                 "mark": ["arthur"], "move": [["ar", "ping", 400]]},
                {"say": "Can a taxi drive away from the door?", "mark": ["doctor"]},
            ],
        },
        {   # chapter 4, part 4: async code. The second fix, with its price
            "part": 3,
            "title": "The paper note frees the taxi, and Arthur is lost",
            "chips": ["`.thenCompose(...)`", "The thread leaves at each wait", "The trace loses the caller"],
            "show": ["june", "taxi", "arthur", "doctor", "note"],
            "beats": [
                {"say": "It can. The driver leaves Arthur at the door, with a paper note for the next driver.",
                 "mark": ["note"], "move": [["td", "req", 900], ["nt", "write", 2800]]},
                {"say": "Now a few taxis do the work of many. You are proud, until Arthur stands at a wrong door.",
                 "mark": ["taxi"], "move": [["td", "kill", 3200]]},
                {"say": "The driver shows you his note. It says where this part starts, and not who ordered the trip.",
                 "mark": ["note"],
                 "notes": [["low", "async trace: no handleAsync and no main", "danger"]]},
                {"say": "In the code, this is an async chain. No thread waits, and the stack trace loses the caller.",
                 "mark": ["note"]},
                {"say": "Can a trip stay in one piece, with no taxi that waits?", "mark": ["june"]},
            ],
        },
        {   # chapter 5, part 5: virtual threads. The turn
            "part": 4,
            "title": "Arthur's card waits at the door, and the taxi drives on",
            "chips": ["`newVirtualThreadPerTask...()`", "Same blocking code, cheap thread", "A pool of cheap threads"],
            "show": ["june", "taxi", "arthur", "doctor", "card"],
            "beats": [
                {"say": "June has the idea. Each passenger gets a ride card, with the full trip on it.",
                 "mark": ["card"], "move": [["ct", "write", 1700]]},
                {"say": "At the doctor's door, Arthur keeps the card, and the taxi drives away. When he comes out, the next free taxi reads the card.",
                 "mark": ["taxi"], "set": {"card": {"done": 2}}, "move": [["td", "req", 600], ["ct", "write", 5200]]},
                {"say": "The trip stays in one piece, and a card costs almost nothing. So you print one for each passenger.",
                 "mark": ["card"], "set": {"card": {"n": 3}},
                 "notes": [["left", "pool of 100: 2,159 ms", "danger"], ["right", "virtual threads: 122 ms", "mint"]]},
                {"say": "In the code, the card is a virtual thread. Your blocking code stays as it is.",
                 "mark": ["card"]},
                {"say": "Is the trip now faster?", "mark": ["arthur"]},
            ],
        },
        {   # chapter 6, part 6: what does not change, and the return
            "part": 5,
            "title": "Arthur gets a taxi at once, and the doctor is not faster",
            "chips": ["One request: 111 and 110 ms", "More requests, the same speed", "The queue moves to the database"],
            "show": ["june", "taxi", "arthur", "doctor", "card"],
            "set": {"card": {"n": 3}},
            "beats": [
                {"say": "The next Monday, it rains again. Arthur calls, and a taxi is there at once.",
                 "mark": ["arthur"], "move": [["jt", "ping", 1700], ["at", "req", 3200]]},
                {"say": "But the streets are as long as before, and the doctor is as slow as before. One trip takes the same time.",
                 "mark": ["doctor"], "move": [["td", "req", 600]],
                 "notes": [["left", "1 request: 111 to 113 ms on the pool", "plain"], ["right", "on a virtual thread: 109 to 110 ms", "plain"]]},
                {"say": "And now all your passengers come to the doctor together. His waiting room has few chairs, so he needs a limit of his own.",
                 "mark": ["doctor"],
                 "notes": [["low", "the database accepts 20 connections", "danger"]]},
                {"say": "In the code, virtual threads give scale, and no speed.",
                 "mark": ["card"]},
                {"say": "Look at your own pools: which threads only wait?", "mark": ["taxi"]},
            ],
        },
    ],
}
