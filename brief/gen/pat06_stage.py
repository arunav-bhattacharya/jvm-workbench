"""The stage of lesson pat-06, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your picnic shop at the edge of a forest.
  The people      Gemma, who packs the hampers, and Joel, who wants a hamper for his wedding day.
  The stake       Joel bought a hamper, and later it has a bottle in it that costs 30.00 more.
  The search      what belongs to the hamper, and what belongs to the order?
  The first fix   one shared hamper for all, with the name on it. The last name stays, and Joel's name is gone.
  The turn        the hamper never changes, so all can share it, and the name goes on the order.
  The return      Joel gets his hamper with the correct price. Which shared object in your code has a name in it?

What each object is in code: the hamper is a composite and later a flyweight, the drawer with number tags is the cache of `Integer` and then a
pool, the helpers are threads, and the order form is the object of one customer.
Each number in the text below is a number of the lesson text.

How code is said: `==` is "equals equals", `equals` is "equals", `computeIfAbsent` is "compute if absent", 10.00 is "ten", 30.00 is "thirty".

The hamper is in the middle, between Gemma and Joel. The drawer is at the upper right, and the order form is at the lower left.
"""

import pathlib as _pl, sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from pat06_uml import composite, bridge, flyweight
# the "In the code" beat of a chapter shows the UML class diagram of its pattern in place of the shop (key "uml" of the
# beat: the parts that the voice names). The picture has no mark of its own: the beat marks it.
UML_C = {"svg": composite(True, mark=()), "phone": composite(False, mark=())}
UML_B = {"svg": bridge(True, mark=()), "phone": bridge(False, mark=())}
UML_F = {"svg": flyweight(True, mark=()), "phone": flyweight(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric picnic shop. An open hamper with bread, jam and a small box stands between a woman at a table and a customer.",
    "legend": [["a question", "req"], ["an answer", "back"], ["a wrong change", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "gem": {"kind": "GiftTable", "at": [-13, 0], "phone": [-9, 1], "name": "Gemma", "opts": {"empty": True, "shirt": "green", "skin": "light", "hair": "#a5632f", "bun": True}},
        "ham": {"kind": "Hamper", "at": [0, 0], "phone": [0, 0], "name": "Hamper"},
        "joel": {"kind": "Person", "at": [13, 0], "phone": [9, -1], "name": "Joel", "opts": {"shirt": "blue", "skin": "mid", "hair": "#2a211b", "face": "left"}},
        "post": {"kind": "PostBox", "at": [0, 13], "phone": [-1, 9], "name": "By letter", "tag": "over"},
        "tel": {"kind": "Telephone", "at": [0, -13], "phone": [1, -9], "name": "By telephone"},
        "tags": {"kind": "TagDrawer", "at": [0, 13], "phone": [-1, 9], "name": "Number tags", "tag": "over"},
        "help": {"kind": "PickerTeam", "at": [0, -13], "phone": [1, -9], "name": "Helpers", "opts": {"baskets": False}},
        "order": {"kind": "OrderPaper", "at": [0, -13], "phone": [1, -9], "name": "Joel's order", "opts": {"lines": 2}},
    },
    "links": {
        "gh": ["gem", "ham"],
        "hj": ["ham", "joel"],
        "hp": ["ham", "post"],
        "ht": ["ham", "tel"],
        "hd": ["ham", "tags"],
        "kh": ["help", "ham", {"variant": "dashed"}],
        "oh": ["order", "ham", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Joel asks for one price, and the hamper asks each thing in it",
            "chips": ["`case Box b -> ... sum()`", "A box asks its contents", "A tree with 100,000 levels"],
            "show": ["gem", "ham", "joel"],
            "uml": UML_C,
            "beats": [
                {"say": "Joel wants a picnic hamper for his wedding day. In it are bread, jam, and a small box with tea.",
                 "mark": ["joel"]},
                {"say": "He asks for the price. Gemma does not know it, so she asks the hamper.",
                 "mark": ["gem"], "move": [["hj", "req", 600, "back"], ["gh", "req", 2500]]},
                {"say": "The hamper asks each thing in it. The small box does the same, and the answers come back.",
                 "mark": ["ham"], "move": [["gh", "back", 2900, "back"], ["hj", "back", 4300]], "notes": [["left", "2.50 + 3.00 + (4.50) = 10.00", "mint"]]},
                {"say": "In the code, this is a composite. One item and one box have the same type, so one function prices the tree.",
                 "mark": ["ham"], "uml": ["ii", "ib", "client.price"]},
                {"say": "Joel pays 10.00, and the hamper waits for him. He will come on Saturday.",
                 "voice": "Joel pays ten, and the hamper waits for him. He will come on Saturday.",
                 "mark": ["joel"], "move": [["hj", "req", 900, "back"]]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "A bottle goes into a hamper that is already sold",
            "chips": ["`List.copyOf(contents)`", "Copy when you build the box", "The caller still has the list"],
            "show": ["gem", "ham", "joel"],
            "uml": UML_C,
            "beats": [
                {"say": "On Friday, a helper writes champagne on Gemma's list. The hamper is not closed, so a bottle goes in.",
                 "mark": ["gem"], "move": [["gh", "kill", 3800]]},
                {"say": "Now the sold hamper costs 30.00 more, and nobody touched the order.",
                 "voice": "Now the sold hamper costs thirty more, and nobody touched the order.",
                 "mark": ["ham"], "set": {"ham": {"champagne": True}}, "notes": [["left", "with no copy: 30.00 more", "danger"]]},
                {"say": "So Gemma copies the list when she packs, and then she puts tape on the lid.",
                 "mark": ["ham"], "set": {"ham": {"champagne": False, "closed": True}}, "move": [["gh", "req", 700]]},
                {"say": "In the code, the tape is a copy in the constructor. After that, no change can come in.",
                 "mark": ["ham"], "notes": [["right", "with the copy: no change", "mint"]], "uml": ["box.Box"]},
                {"say": "Joel must know that it is ready. Who tells him, and how?",
                 "mark": ["joel"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "Two messages, three ways to send them, and no row of copies",
            "chips": ["`SoldOut(Channel channel)`", "Two sides, one field between", "A class for each pair"],
            "show": ["gem", "ham", "joel", "post", "tel"],
            "set": {"ham": {"closed": True}},
            "uml": UML_B,
            "beats": [
                {"say": "Gemma has two messages: it is ready, and it is sold out. Each goes by telephone or by letter.",
                 "mark": ["gem"], "move": [["ht", "req", 3000], ["hp", "req", 4200]]},
                {"say": "With one helper for each pair, she needs four. A third way, such as a postcard, costs two more.",
                 "mark": ["post"], "notes": [["left", "third channel: 2 more classes", "danger"]]},
                {"say": "So she divides the work. One person finds the words, and one person brings them.",
                 "mark": ["tel"], "notes": [["right", "with a bridge: 1 more class", "mint"]]},
                {"say": "In the code, this is a bridge: two things change for different reasons, with an interface between them.",
                 "mark": ["gem"], "uml": ["br", "channel"]},
                {"say": "The letters go out, and each one needs a number.",
                 "mark": ["post"], "move": [["hp", "req", 500]]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "Tag 127 is always the same one, and tag 128 is new each time",
            "chips": ["`Integer.valueOf(127)`", "Small numbers are shared", "`==` on two objects"],
            "show": ["gem", "ham", "joel", "tags"],
            "set": {"ham": {"closed": True}, "tags": {"tags": ["127"]}},
            "beats": [
                {"say": "Gemma has a drawer with number tags. The small numbers are ready, and she uses the same tag again and again.",
                 "mark": ["tags"], "move": [["hd", "back", 3200, "back"]]},
                {"say": "For a large number, she writes a new tag each time. Two tags with 128 look equal, and they are two tags.",
                 "voice": "For a large number, she writes a new tag each time. Two tags with one hundred twenty-eight look equal, and they are two tags.",
                 "mark": ["tags"], "set": {"tags": {"tags": ["128", "128"]}}, "notes": [["left", "127 == 127: true", "mint"], ["right", "128 == 128: false", "danger"]]},
                {"say": "In the code, `==` asks: is it the same tag? The method `equals` asks: is it the same number?",
                 "voice": "In the code, equals equals asks: is it the same tag? The method equals asks: is it the same number?",
                 "mark": ["tags"]},
                {"say": "The shared tag is a flyweight: one object that never changes, with many users.",
                 "mark": ["ham"]},
                {"say": "On a busy day, two helpers open the drawer together.",
                 "mark": ["gem"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "Two helpers look into the drawer together, and write two tags",
            "chips": ["`pool.computeIfAbsent(...)`", "Look and put are one step", "A test that finds nothing"],
            "show": ["gem", "ham", "joel", "tags", "help"],
            "set": {"ham": {"closed": True}, "tags": {"tags": []}},
            "uml": UML_F,
            "beats": [
                {"say": "Both look for the tag of a new product, and the place is empty for both.",
                 "mark": ["help"], "set": {"tags": {"tags": [], "open": True}}, "move": [["kh", "req", 700], ["kh", "req", 1300]]},
                {"say": "So each one writes a tag, and the shop has two tags for one product.",
                 "mark": ["tags"], "set": {"tags": {"tags": ["p7", "p7"]}}, "move": [["hd", "kill", 700], ["hd", "kill", 1500]], "notes": [["left", "look, then put: 1,001 to 1,012", "danger"]]},
                {"say": "The new rule: the drawer lets one hand in. The second helper finds the tag of the first one.",
                 "mark": ["tags"], "set": {"tags": {"tags": ["p7"]}}, "notes": [["right", "one step: 1,000 of 1,000", "mint"]]},
                {"say": "In the code, the helpers are threads, and the rule is `computeIfAbsent`. A short test can miss this error.",
                 "voice": "In the code, the helpers are threads, and the rule is compute if absent. A short test can miss this error.",
                 "mark": ["help"], "uml": ["pool.computeIfAbsent"]},
                {"say": "It works so well that you want to share the hamper too.",
                 "mark": ["ham"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "One hamper for all orders, and the name goes on the order",
            "chips": ["`record Order(customer, box)`", "Shared: only what is equal", "A name in the shared object"],
            "callout": ["next", "Rule", "Share only an object that never changes."],
            "show": ["gem", "ham", "joel", "order"],
            "beats": [
                {"say": "One hamper stands in the window, and all orders point to it. Gemma writes the name of the customer on it.",
                 "mark": ["ham"], "set": {"ham": {"closed": True, "card": "Joel"}}},
                {"say": "Then the next customer comes, and she writes a new name. Joel's name is gone.",
                 "mark": ["ham"], "set": {"ham": {"card": "Ben"}}, "move": [["gh", "kill", 2600]], "notes": [["left", "name in the box: the last one wins", "danger"]]},
                {"say": "In the code, the shared object keeps only what is the same for all. The name belongs to the order.",
                 "mark": ["order"], "set": {"ham": {"card": ""}}, "notes": [["right", "name in the order: both correct", "mint"]]},
                {"say": "On Saturday, Joel gets his hamper. The price is correct, and no bottle is in it.",
                 "mark": ["joel"], "move": [["hj", "back", 1100]]},
                {"say": "In your code, which shared object has the name of one user in it?",
                 "mark": ["ham"]},
            ],
        },
    ],
}
