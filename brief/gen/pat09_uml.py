"""UML class diagrams of lesson pat-09 (brief/gen/flat.py), for the lesson page (brief/gen/pat09.py), the "In the code"
beats of its lesson diagram (brief/gen/pat09_stage.py) and the UML steps of its story (brief/gen/pat09_story.py).
wide: the wide drawing (700 wide; the story gives w=800, h=470, and the boxes spread out); else the phone drawing."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml


def _fit(at, w, h, w0, h0):
    """The centres of a w0 x h0 drawing, spread over w x h (the story picture is larger than the page picture)."""
    return {k: (w / 2 + (x - w0 / 2) * w / w0, h / 2 + (y - h0 / 2) * h / h0) for k, (x, y) in at.items()}


def state(wide, w=None, h=None, mark=("st",)):
    w0, h0 = (700, 410) if wide else (340, 380)
    w, h = w or w0, h or h0
    if wide:
        at = _fit({"ev": (130, 88), "ctx": (540, 88), "st": (350, 215), "s1": (120, 330), "s2": (350, 330), "s3": (580, 330)}, w, h, w0, h0)
        ev = ["Pack(parcels)", "Ship(courier)", "Deliver(signedBy)", "Cancel(reason)"]
        cl = [{"id": "s1", "name": "Placed", "st": "record", "fields": ["orderNo"]},
              {"id": "s2", "name": "Packed", "st": "record", "fields": ["orderNo", "parcels"]},
              {"id": "s3", "name": "OutForDelivery", "st": "record", "fields": ["orderNo", "parcels", "courier"]}]
        tr = "transition(s, e): OrderState"
    else:
        at = {"ctx": (85, 85), "ev": (262, 85), "st": (170, 205), "s1": (82, 315), "s3": (252, 315)}
        ev = ["Pack", "Ship", "Deliver", "Cancel"]
        cl = [{"id": "s1", "name": "Placed", "st": "record", "fields": ["orderNo"]},
              {"id": "s3", "name": "OutForDelivery", "st": "record", "fields": ["courier"]}]
        tr = "transition(s, e)"
    cl = [{"id": "ctx", "name": "OrderLifeDemo", "st": "context", "methods": [tr]},
          {"id": "ev", "name": "OrderEvent", "st": "sealed interface", "fields": ev},
          {"id": "st", "name": "OrderState", "st": "sealed interface"}] + cl
    for c in cl:
        c["x"], c["y"] = at[c["id"]]
    ln = [{"id": "e", "from": "ctx", "to": "ev", "kind": "depends"},
          {"id": "s", "from": "ctx", "to": "st", "kind": "uses", "label": "next state" if wide else None}]
    ln += [{"id": f"i{c['id'][1]}", "from": c["id"], "to": "st", "kind": "implements"} for c in cl if c["id"][0] == "s" and c["id"] != "st"]
    return uml(cl, ln, label="UML class diagram of State: the function transition takes an OrderState and an OrderEvent and gives the next state. Each state is a record that implements the sealed interface OrderState.",
               w=w, h=h, mark=mark)


def chain(wide, w=None, h=None, mark=("h",)):
    w0, h0 = (700, 330) if wide else (340, 300)
    w, h = w or w0, h or h0
    if wide:
        at = _fit({"h": (200, 75), "c": (500, 75), "book": (90, 260), "asst": (266, 260), "mgr": (446, 260), "last": (618, 260)}, w, h, w0, h0)
        cl = [{"id": "h", "name": "Handler", "st": "interface", "methods": ["handle(c, next): Reply"]},
              {"id": "c", "name": "Chain", "st": "interface", "methods": ["passOn(c): Reply"]},
              {"id": "book", "name": "book", "st": "handler", "methods": ["next, then log"]},
              {"id": "asst", "name": "assistant", "st": "handler", "methods": ["<= 5.00 or next"]},
              {"id": "mgr", "name": "manager", "st": "handler", "methods": ["<= 50.00 or next"]},
              {"id": "last", "name": "head office", "st": "last stop", "methods": ["answers all"]}]
        ln = [{"id": "next", "from": "h", "to": "c", "kind": "uses", "label": "next"},
              {"id": "i1", "from": "book", "to": "h", "kind": "implements"},
              {"id": "i2", "from": "asst", "to": "h", "kind": "implements"},
              {"id": "i3", "from": "mgr", "to": "h", "kind": "implements"},
              {"id": "i4", "from": "last", "to": "c", "kind": "implements"}]
    else:
        at = {"h": (82, 60), "c": (262, 60), "book": (82, 220), "last": (262, 220)}
        cl = [{"id": "h", "name": "Handler", "st": "interface", "methods": ["handle(c, next)"]},
              {"id": "c", "name": "Chain", "st": "interface", "methods": ["passOn(c)"]},
              {"id": "book", "name": "book", "st": "handler", "methods": ["next, then log"]},
              {"id": "last", "name": "head office", "st": "last stop", "methods": ["answers all"]}]
        ln = [{"id": "next", "from": "h", "to": "c", "kind": "uses"},
              {"id": "i1", "from": "book", "to": "h", "kind": "implements"},
              {"id": "i4", "from": "last", "to": "c", "kind": "implements"}]
    for c in cl:
        c["x"], c["y"] = at[c["id"]]
    return uml(cl, ln, label="UML class diagram of Chain of Responsibility: each handler implements handle(c, next), and next is a Chain, the rest of the list. Head office is the last stop.",
               w=w, h=h, mark=mark)
