"""UML class diagrams of lesson pat-11 (brief/gen/flat.py), for the lesson page (brief/gen/pat11.py), the "In the code"
beats of its lesson diagram (brief/gen/pat11_stage.py) and the UML steps of its story (brief/gen/pat11_story.py).
wide: the wide drawing (700 wide; the story gives w=800, h=470, and the boxes spread out); else the phone drawing.
Only two plans of the lesson have classes and roles: Producer-Consumer (ProducerConsumerDemo) and Circuit Breaker
(BreakerStatesDemo). Balking, Bulkhead and the probe race are one guard or one permit in a method, with no roles of
classes, so they keep their sequence diagrams and figures."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml


def _fit(at, w, h, w0, h0):
    """The centres of a w0 x h0 drawing, spread over w x h (the story picture is larger than the page picture)."""
    return {k: (w / 2 + (x - w0 / 2) * w / w0, h / 2 + (y - h0 / 2) * h / h0) for k, (x, y) in at.items()}


def _place(cl, at):
    for c in cl:
        c["x"], c["y"] = at[c["id"]]
    return cl


def producer_consumer(wide, w=None, h=None, mark=("q",)):
    w0, h0 = (700, 390) if wide else (340, 380)
    w, h = w or w0, h or h0
    if wide:
        at = _fit({"prod": (95, 85), "q": (350, 85), "cons": (605, 85), "card": (350, 235), "slip": (215, 330), "closed": (485, 330)}, w, h, w0, h0)
        cl = [{"id": "prod", "name": "counter", "st": "producer", "role": "client", "methods": ["put(new Slip(i))"]},
              {"id": "q", "name": "BlockingQueue<Card>", "st": "interface", "fields": ["capacity 16"],
               "methods": ["put(card): waits if full", "take(): waits if empty"]},
              {"id": "cons", "name": "packer", "st": "consumer", "role": "client", "methods": ["take()"]},
              {"id": "card", "name": "Card", "st": "sealed interface"},
              {"id": "slip", "name": "Slip", "st": "record", "fields": ["orderNo"]},
              {"id": "closed", "name": "Closed", "st": "record"}]
        ln = [{"id": "u1", "from": "prod", "to": "q", "kind": "uses", "label": "put"},
              {"id": "u2", "from": "cons", "to": "q", "kind": "uses", "label": "take"},
              {"id": "h", "from": "q", "to": "card", "kind": "holds"},
              {"id": "i1", "from": "slip", "to": "card", "kind": "implements"},
              {"id": "i2", "from": "closed", "to": "card", "kind": "implements"}]
    else:
        at = {"prod": (85, 50), "cons": (255, 50), "q": (170, 195), "card": (85, 345), "closed": (255, 345)}
        cl = [{"id": "prod", "name": "counter", "st": "producer", "role": "client", "methods": ["put(slip)"]},
              {"id": "cons", "name": "packer", "st": "consumer", "role": "client", "methods": ["take()"]},
              {"id": "q", "name": "BlockingQueue<Card>", "st": "interface", "fields": ["capacity 16"], "methods": ["put(card)", "take()"]},
              {"id": "card", "name": "Card", "st": "sealed interface"},
              {"id": "closed", "name": "Closed", "st": "record"}]
        ln = [{"id": "u1", "from": "prod", "to": "q", "kind": "uses"},
              {"id": "u2", "from": "cons", "to": "q", "kind": "uses"},
              {"id": "h", "from": "q", "to": "card", "kind": "holds"},
              {"id": "i2", "from": "closed", "to": "card", "kind": "implements"}]
    return uml(_place(cl, at), ln, label="UML class diagram of Producer-Consumer: the counter puts and the packer takes cards through a BlockingQueue with room for 16. A Card is a Slip or Closed.",
               w=w, h=h, mark=mark)


def breaker(wide, w=None, h=None, mark=("st",)):
    w0, h0 = (700, 370) if wide else (340, 330)
    w, h = w or w0, h or h0
    if wide:
        at = _fit({"br": (125, 105), "clk": (125, 300), "st": (480, 80), "c": (330, 270), "o": (480, 270), "h": (620, 270)}, w, h, w0, h0)
        cl = [{"id": "br", "name": "Breaker", "fields": ["- state: State", "- limit = 3", "- clock: Clock"],
               "methods": ["call(op): T", "afterFailure(s)"]},
              {"id": "clk", "name": "Clock", "st": "abstract", "methods": ["instant()"]},
              {"id": "st", "name": "State", "st": "sealed interface"},
              {"id": "c", "name": "Closed", "st": "record", "fields": ["failures"]},
              {"id": "o", "name": "Open", "st": "record", "fields": ["until"]},
              {"id": "h", "name": "HalfOpen", "st": "record"}]
        ln = [{"id": "has", "from": "br", "to": "st", "kind": "has", "label": "one at a time"},
              {"id": "hc", "from": "br", "to": "clk", "kind": "has"},
              {"id": "ic", "from": "c", "to": "st", "kind": "implements"},
              {"id": "io", "from": "o", "to": "st", "kind": "implements"},
              {"id": "ih", "from": "h", "to": "st", "kind": "implements"}]
    else:
        at = {"br": (85, 80), "st": (255, 80), "c": (85, 255), "o": (255, 255)}
        cl = [{"id": "br", "name": "Breaker", "fields": ["- state", "- clock"], "methods": ["call(op)"]},
              {"id": "st", "name": "State", "st": "sealed interface"},
              {"id": "c", "name": "Closed", "st": "record", "fields": ["failures"]},
              {"id": "o", "name": "Open", "st": "record", "fields": ["until"]}]
        ln = [{"id": "has", "from": "br", "to": "st", "kind": "has"},
              {"id": "ic", "from": "c", "to": "st", "kind": "implements"},
              {"id": "io", "from": "o", "to": "st", "kind": "implements"}]
    return uml(_place(cl, at), ln, label="UML class diagram of Circuit Breaker: the Breaker has one State at a time, Closed, Open or HalfOpen, and a Clock that a test can move.",
               w=w, h=h, mark=mark)
