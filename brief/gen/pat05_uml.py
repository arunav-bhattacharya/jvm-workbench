"""UML class diagrams of lesson pat-05 (brief/gen/flat.py), for the lesson page (brief/gen/pat05.py), the "In the code"
beats of its lesson diagram (brief/gen/pat05_stage.py) and the UML steps of its story (brief/gen/pat05_story.py).
wide: the wide drawing (700 wide; a larger w or h centres it, for the 800 x 470 story picture); else the phone drawing."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml


def _place(classes, w0, h0, w, h):
    """Centre a drawing of w0 x h0 in a picture of w x h."""
    dx, dy = (w - w0) / 2, (h - h0) / 2
    return [dict(c, x=c["x"] + dx, y=c["y"] + dy) for c in classes]


def decorator(wide, w=None, h=None, mark=("heavy",)):
    if wide:
        w0, h0 = 700, 345
        at = {"fee": (350, 65), "perkm": (90, 255), "start": (263, 255), "heavy": (437, 255), "cap": (610, 255)}
        rows = lambda f: {"fields": ["inner: Fee", f], "methods": ["cents(km, g)"]}
        fee = ["cents(km, grams): long"]
    else:
        w0, h0 = 340, 400
        at = {"perkm": (85, 70), "start": (255, 70), "fee": (170, 200), "heavy": (85, 330), "cap": (255, 330)}
        rows = lambda f: {"fields": ["inner: Fee"], "methods": ["cents(km, g)"]}
        fee = ["cents(km, g): long"]
    cl = [{"id": "fee", "name": "Fee", "st": "interface", "methods": fee},
          {"id": "perkm", "name": "PerKm", "st": "the center", "fields": ["perKm: long"], "methods": ["cents(km, g)"]},
          {"id": "start", "name": "Start", "st": "decorator", **rows("start: long")},
          {"id": "heavy", "name": "Heavy", "st": "decorator", **rows("extra: long")},
          {"id": "cap", "name": "Cap", "st": "decorator", **rows("max: long")}]
    cl = _place([dict(c, x=at[c["id"]][0], y=at[c["id"]][1]) for c in cl], w0, h0, w or w0, h or h0)
    ln = [{"id": f"i{i}", "from": c, "to": "fee", "kind": "implements"} for i, c in enumerate(("perkm", "start", "heavy", "cap"))]
    return uml(cl, ln, label="UML class diagram of Decorator: PerKm, Start, Heavy and Cap implement the interface Fee. "
                             "Each decorator also has a Fee in its field inner.", w=w or w0, h=h or h0, mark=mark)


def proxy(wide, w=None, h=None, mark=("proxy",)):
    if wide:
        w0, h0 = 700, 440
        cl = [{"id": "caller", "name": "Shop code", "st": "caller", "x": 100, "y": 65, "methods": ["line.book(...)"]},
              {"id": "iface", "name": "CourierLine", "st": "interface", "x": 350, "y": 65, "methods": ["book(address, grams)"]},
              {"id": "factory", "name": "Proxy", "st": "JDK", "x": 100, "y": 235, "methods": ["newProxyInstance()"]},
              {"id": "proxy", "name": "$Proxy", "st": "made by the JVM", "x": 350, "y": 235, "methods": ["book(): invoke"]},
              {"id": "target", "name": "busy", "st": "the target", "x": 588, "y": 235, "methods": ["book(): busy, busy, ok"]},
              {"id": "handler", "name": "InvocationHandler", "st": "interface", "x": 350, "y": 385,
               "methods": ["invoke(proxy, method, args)"]}]
        ln = [{"id": "use", "from": "caller", "to": "iface", "kind": "uses"},
              {"id": "ip", "from": "proxy", "to": "iface", "kind": "implements"},
              {"id": "it", "from": "target", "to": "iface", "kind": "implements"},
              {"id": "make", "from": "factory", "to": "proxy", "kind": "depends", "label": "makes"},
              {"id": "hh", "from": "proxy", "to": "handler", "kind": "has", "label": "each call"},
              {"id": "inv", "from": "handler", "to": "target", "kind": "uses", "label": "method.invoke"}]
    else:
        w0, h0 = 340, 455
        cl = [{"id": "caller", "name": "Shop code", "st": "caller", "x": 170, "y": 50, "methods": ["line.book()"]},
              {"id": "iface", "name": "CourierLine", "st": "interface", "x": 170, "y": 165, "methods": ["book(addr, g)"]},
              {"id": "proxy", "name": "$Proxy", "st": "by the JVM", "x": 85, "y": 285, "methods": ["book(): invoke"]},
              {"id": "target", "name": "busy", "st": "the target", "x": 255, "y": 285, "methods": ["book()"]},
              {"id": "handler", "name": "InvocationHandler", "st": "interface", "x": 170, "y": 405,
               "methods": ["invoke(p, m, args)"]}]
        ln = [{"id": "use", "from": "caller", "to": "iface", "kind": "uses"},
              {"id": "ip", "from": "proxy", "to": "iface", "kind": "implements"},
              {"id": "it", "from": "target", "to": "iface", "kind": "implements"},
              {"id": "hh", "from": "proxy", "to": "handler", "kind": "has"},
              {"id": "inv", "from": "handler", "to": "target", "kind": "uses"}]
    return uml(_place(cl, w0, h0, w or w0, h or h0), ln,
               label="UML class diagram of a dynamic proxy: the shop code uses CourierLine. A proxy class from the JVM and "
                     "the target implement it. The proxy sends each call to an InvocationHandler, which calls the target.",
               w=w or w0, h=h or h0, mark=mark)
