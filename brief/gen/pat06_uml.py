"""UML class diagrams of lesson pat-06 (brief/gen/flat.py), for the lesson page (brief/gen/pat06.py), the "In the code"
beats of its lesson diagram (brief/gen/pat06_stage.py) and the UML steps of its story (brief/gen/pat06_story.py).
wide: the wide drawing (700 wide; a larger w or h centres it, for the 800 x 470 story picture); else the phone drawing."""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml


def shift(svg, hid, dx):
    """Move the link with data-hi=hid sideways by dx, so that it does not lie on a second link between the same boxes."""
    i = svg.index(f'data-hi="{hid}"')
    j = svg.index("</g>", i)
    part = re.sub(r'(\b(?:x|x1|x2)=")([-\d.]+)"', lambda m: f'{m.group(1)}{float(m.group(2)) + dx:.1f}"', svg[i:j])
    part = re.sub(r'([ML])([-\d.]+),', lambda m: f'{m.group(1)}{float(m.group(2)) + dx:.1f},', part)
    return svg[:i] + part + svg[j:]


def _place(classes, w0, h0, w, h):
    """Centre a drawing of w0 x h0 in a picture of w x h."""
    dx, dy = (w - w0) / 2, (h - h0) / 2
    return [dict(c, x=c["x"] + dx, y=c["y"] + dy) for c in classes]


def composite(wide, w=None, h=None, mark=("box",)):
    if wide:
        w0, h0 = 700, 330
        cl = [{"id": "client", "name": "CompositeDemo", "st": "client", "x": 112, "y": 70, "methods": ["price(g): long", "describe(g): String"]},
              {"id": "goods", "name": "Goods", "st": "sealed interface", "x": 400, "y": 70, "methods": ["permits Item, Box"]},
              {"id": "item", "name": "Item", "st": "record, leaf", "x": 250, "y": 255, "fields": ["name: String", "cents: long"]},
              {"id": "box", "name": "Box", "st": "record, composite", "x": 550, "y": 255, "fields": ["contents: List<Goods>"],
               "methods": ["Box { List.copyOf }"]}]
        dx = 40
    else:
        w0, h0 = 340, 410
        cl = [{"id": "client", "name": "CompositeDemo", "st": "client", "x": 170, "y": 50, "methods": ["price(g): long"]},
              {"id": "goods", "name": "Goods", "st": "sealed interface", "x": 170, "y": 180, "methods": ["permits Item, Box"]},
              {"id": "item", "name": "Item", "st": "leaf", "x": 85, "y": 340, "fields": ["cents: long"]},
              {"id": "box", "name": "Box", "st": "composite", "x": 255, "y": 340, "fields": ["contents: List"],
               "methods": ["Box { copyOf }"]}]
        dx = 22
    ln = [{"id": "use", "from": "client", "to": "goods", "kind": "uses"},
          {"id": "ii", "from": "item", "to": "goods", "kind": "implements"},
          {"id": "ib", "from": "box", "to": "goods", "kind": "implements"},
          {"id": "cont", "from": "box", "to": "goods", "kind": "has", "label": "contents" if wide else None}]
    svg = uml(_place(cl, w0, h0, w or w0, h or h0), ln,
              label="UML class diagram of Composite: Item and Box implement the sealed interface Goods. A Box has a list of "
                    "Goods. CompositeDemo uses only Goods.", w=w or w0, h=h or h0, mark=mark)
    return shift(svg, "cont", dx)   # the link "has" goes next to the link "implements" of the same box


def bridge(wide, w=None, h=None, mark=("br",)):
    if wide:
        w0, h0 = 700, 320
        at = {"notice": (172, 70), "channel": (530, 70), "onway": (85, 255), "sold": (260, 255), "sms": (450, 255), "email": (610, 255)}
        notice, deliver = ["channel(): Channel", "send(to): String"], ["deliver(...)"]
        f1, f2 = ["channel: Channel", "orderNo, courier"], ["channel: Channel", "item, days"]
    else:
        w0, h0 = 340, 490
        at = {"onway": (85, 48), "sold": (255, 48), "notice": (170, 168), "channel": (170, 320), "sms": (85, 440), "email": (255, 440)}
        notice, deliver = ["send(to): String"], ["deliver()"]
        f1 = f2 = ["channel: Channel"]
    cl = [{"id": "notice", "name": "Notice", "st": "sealed interface", "methods": notice},
          {"id": "channel", "name": "Channel", "st": "interface", "methods": ["deliver(to, body)" if not wide else "deliver(to, body): String"]},
          {"id": "onway", "name": "OnItsWay", "st": "record", "fields": f1},
          {"id": "sold", "name": "SoldOut", "st": "record", "fields": f2},
          {"id": "sms", "name": "Sms", "st": "record", "methods": deliver},
          {"id": "email", "name": "Email", "st": "record", "methods": deliver}]
    cl = _place([dict(c, x=at[c["id"]][0], y=at[c["id"]][1]) for c in cl], w0, h0, w or w0, h or h0)
    return uml(cl, [{"id": "i1", "from": "onway", "to": "notice", "kind": "implements"},
                    {"id": "i2", "from": "sold", "to": "notice", "kind": "implements"},
                    {"id": "i3", "from": "sms", "to": "channel", "kind": "implements"},
                    {"id": "i4", "from": "email", "to": "channel", "kind": "implements"},
                    {"id": "br", "from": "notice", "to": "channel", "kind": "has", "label": "the bridge"}],
               label="UML class diagram of Bridge: OnItsWay and SoldOut implement Notice. Sms and Email implement Channel. "
                     "Each Notice has a field with a Channel.", w=w or w0, h=h or h0, mark=mark)


def flyweight(wide, w=None, h=None, mark=("prod",)):
    if wide:
        w0, h0 = 700, 330
        cl = [{"id": "client", "name": "Order lines", "st": "client", "x": 350, "y": 60, "fields": ["quantity: int"],
               "methods": ["Product.of(\"T-1001\")"]},
              {"id": "pool", "name": "Product.of", "st": "factory", "x": 165, "y": 245, "fields": ["POOL: Map<String, Product>"],
               "methods": ["computeIfAbsent(code, ...)"]},
              {"id": "prod", "name": "Product", "st": "flyweight", "x": 545, "y": 245, "fields": ["code: String {final}"],
               "methods": ["- Product(code)"]}]
        ln = [{"id": "ask", "from": "client", "to": "pool", "kind": "uses", "label": "of(code)"},
              {"id": "keep", "from": "pool", "to": "prod", "kind": "has", "label": "one per code"},
              {"id": "share", "from": "client", "to": "prod", "kind": "depends", "label": "shares"}]
    else:
        w0, h0 = 340, 425
        cl = [{"id": "client", "name": "Order lines", "st": "client", "x": 170, "y": 55, "fields": ["quantity: int"]},
              {"id": "pool", "name": "Product.of", "st": "factory", "x": 170, "y": 200, "fields": ["POOL: Map"],
               "methods": ["computeIfAbsent()"]},
              {"id": "prod", "name": "Product", "st": "flyweight", "x": 170, "y": 360, "fields": ["code: String"],
               "methods": ["- Product(code)"]}]
        ln = [{"id": "ask", "from": "client", "to": "pool", "kind": "uses", "label": "of(code)"},
              {"id": "keep", "from": "pool", "to": "prod", "kind": "has", "label": "one per code"}]
    return uml(_place(cl, w0, h0, w or w0, h or h0), ln,
               label="UML class diagram of Flyweight: the order lines ask Product.of for a code. The factory keeps one "
                     "Product for each code in a pool, and many order lines share it.", w=w or w0, h=h or h0, mark=mark)
