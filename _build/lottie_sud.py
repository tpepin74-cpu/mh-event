"""Génère les animations Lottie « Sud » (olivier, lavande) au trait fin.
Usage : python3 _build/lottie_sud.py  (depuis la racine du dépôt)
Phase 1 (0→INTRO) : le dessin se trace. Phase 2 (INTRO→END) : balancement en boucle.
"""
import json, math, os

FR, INTRO, END = 30, 96, 336
CYPRES = [0.231, 0.290, 0.196, 1]
FEUILLE = [0.553, 0.604, 0.459, 1]   # vert olive doux (lavis)
LAV = [0.514, 0.431, 0.635, 1]       # lavande poudrée
LAV_FILL = [0.690, 0.627, 0.788, 1]
OLIVE = [0.333, 0.369, 0.239, 1]

def S(v): return {"a": 0, "k": v}
def ease(): return {"i": {"x": [0.42], "y": [1]}, "o": {"x": [0.58], "y": [0]}}
def KF(pairs):
    out = []
    for n, (t, v) in enumerate(pairs):
        k = {"t": t, "s": v if isinstance(v, list) else [v]}
        if n < len(pairs) - 1: k.update(ease())
        out.append(k)
    return {"a": 1, "k": out}

def tr(p=(0, 0), r=0, s=100, o=100):
    return {"ty": "tr", "p": S(list(p)), "a": S([0, 0]), "s": s if isinstance(s, dict) else S([s, s]),
            "r": r if isinstance(r, dict) else S(r), "o": o if isinstance(o, dict) else S(o),
            "sk": S(0), "sa": S(0)}

def path(v, i, o, closed=False):
    return {"ty": "sh", "ks": S({"v": v, "i": i, "o": o, "c": closed})}

def stroke(c, w): return {"ty": "st", "c": S(c), "o": S(100), "w": S(w), "lc": 2, "lj": 2, "ml": 4}
def fill(c, op): return {"ty": "fl", "c": S(c), "o": S(op), "r": 1}
def trim(t0, t1): return {"ty": "tm", "s": S(0), "e": KF([(t0, 0), (t1, 100)]), "o": S(0), "m": 1}

def curve(p0, c1, c2, p1):
    """Courbe cubique (points absolus) -> chemin Lottie."""
    return path([list(p0), list(p1)], [[0, 0], [c2[0] - p1[0], c2[1] - p1[1]]], [[c1[0] - p0[0], c1[1] - p0[1]], [0, 0]])

def lens(h, w, point=0.55):
    """Feuille / bouton en amande, base en (0,0), pointe vers le haut (y négatif)."""
    a = h * point * 0.35
    return path([[0, 0], [0, -h]], [[-w, -a], [w, a]], [[w, -a], [-w, a]], True)

def group(items, name=""):
    return {"ty": "gr", "nm": name, "it": items}

def layer(ind, shapes, anchor, sway, name):
    """sway = (amplitude, phase 0/1) : balancement autour de l'ancre."""
    a, ph = sway
    lo, hi = (-a, a) if ph == 0 else (a, -a)
    mid = (INTRO + END) // 2
    rot = KF([(0, lo), (INTRO, lo), (mid, hi), (END, lo)])
    return {"ddd": 0, "ind": ind, "ty": 4, "nm": name, "sr": 1, "ip": 0, "op": END, "st": 0, "bm": 0,
            "ks": {"o": S(100), "r": rot, "p": S([anchor[0], anchor[1], 0]), "a": S([anchor[0], anchor[1], 0]), "s": S([100, 100, 100])},
            "ao": 0, "shapes": shapes}

def pop(t, dur=18):
    """Apparition douce : opacité + échelle."""
    return KF([(0, 0), (t, 0), (t + dur, 100)]), {"a": 1, "k": [
        {"t": 0, "s": [55, 55], **ease()}, {"t": t, "s": [55, 55], **ease()}, {"t": t + dur, "s": [100, 100]}]}

def bez_point(p0, c1, c2, p1, t):
    u = 1 - t
    return [u**3*p0[i] + 3*u*u*t*c1[i] + 3*u*t*t*c2[i] + t**3*p1[i] for i in (0, 1)]

def bez_angle(p0, c1, c2, p1, t):
    u = 1 - t
    d = [3*u*u*(c1[i]-p0[i]) + 6*u*t*(c2[i]-c1[i]) + 3*t*t*(p1[i]-c2[i]) for i in (0, 1)]
    return math.degrees(math.atan2(d[1], d[0]))

def anim(name, w, h, layers):
    return {"v": "5.7.4", "fr": FR, "ip": 0, "op": END, "w": w, "h": h, "nm": name, "ddd": 0, "assets": [], "layers": layers,
            "markers": [{"tm": INTRO, "cm": "loop", "dr": END - INTRO}]}

# ---------- Lavande : bouquet de 3 tiges en éventail ----------
def lavande():
    W, H = 420, 620
    base = (150, 600)
    stems = [  # (sommet, courbure, amplitude, phase, délai)
        ((95, 70), (-30, 0), 1.6, 0, 0),
        ((230, 40), (10, 0), 2.2, 1, 10),
        ((360, 120), (40, 0), 1.9, 0, 20),
    ]
    layers = []
    for n, (top, bend, amp, ph, d) in enumerate(stems):
        p0, p1 = base, top
        c1 = (p0[0] + bend[0] * 0.3, p0[1] - 200)
        c2 = (p1[0] - bend[0] - (p1[0] - p0[0]) * 0.25, p1[1] + 180)
        items = [group([curve(p0, c1, c2, p1), trim(d, d + 54), stroke(CYPRES, 1.5), tr()], "tige")]
        # boutons : de 55 % à 100 % de la tige, par paires alternées
        k = 0
        steps = 13
        for j in range(steps):
            t = 0.52 + 0.48 * j / (steps - 1)
            pt = bez_point(p0, c1, c2, p1, t)
            ang = bez_angle(p0, c1, c2, p1, t) + 90  # rotation : axe de la tige
            size = 15 - 6 * (j / (steps - 1))
            for side in ((-1, 1) if j < steps - 1 else (0,)):
                spread = 34 * side
                o_kf, s_kf = pop(d + 26 + j * 3, 16)
                bud = group([lens(size, size * 0.30, 0.75), fill(LAV_FILL, 60), stroke(LAV, 1.2),
                             tr(pt, ang + spread, s_kf, o_kf)], f"bouton{k}")
                items.append(bud); k += 1
        # deux feuilles fines à la base
        for side, tt in ((-1, 0.16), (1, 0.27)):
            pt = bez_point(p0, c1, c2, p1, tt)
            ang = bez_angle(p0, c1, c2, p1, tt) + 90 + 26 * side
            o_kf, s_kf = pop(d + 20, 20)
            items.append(group([lens(78, 3.5, 0.9), stroke(CYPRES, 1.1), tr(pt, ang, s_kf, o_kf)], "feuille"))
        layers.append(layer(n + 1, items, base, (amp, ph), f"tige{n+1}"))
    return anim("lavande", W, H, layers)

# ---------- Olivier : rameau avec feuilles alternées et trois olives ----------
def olivier():
    W, H = 560, 420
    p0, c1, c2, p1 = (545, 405), (420, 390), (260, 150), (55, 95)
    layers = []
    items = [group([curve(p0, c1, c2, p1), trim(0, 60), stroke(CYPRES, 1.5), tr()], "rameau")]
    leaves = 14
    for j in range(leaves):
        t = 0.08 + 0.9 * j / (leaves - 1)
        pt = bez_point(p0, c1, c2, p1, t)
        side = -1 if j % 2 else 1
        ang = bez_angle(p0, c1, c2, p1, t) + 90 + side * (50 - 12 * t)
        L = 64 + 30 * math.sin(math.pi * t)
        o_kf, s_kf = pop(int(60 * t) + 6, 22)
        leaf = [lens(L, L * 0.12, 0.85), fill(FEUILLE, 22), stroke(CYPRES, 1.25),
                tr(pt, ang, s_kf, o_kf)]
        vein = group([path([[0, -2], [0, -L * 0.86]], [[0, 0], [1.5, 6]], [[1.5, -6], [0, 0]]), stroke(CYPRES, 0.7)], "nervure")
        leaf.insert(3, vein)
        items.append(group(leaf, f"feuille{j}"))
    for j, t in enumerate((0.34, 0.58, 0.8)):
        pt = bez_point(p0, c1, c2, p1, t)
        o_kf, s_kf = pop(int(60 * t) + 22, 20)
        stem_ang = bez_angle(p0, c1, c2, p1, t) - 180 + (18 if j % 2 else -14)
        ol = group([
            path([[0, 0], [0, 18]], [[0, 0], [0, 0]], [[0, 0], [0, 0]]), stroke(CYPRES, 1.0),
            group([{"ty": "el", "p": S([0, 30]), "s": S([16, 21])}, fill(OLIVE, 70), stroke(CYPRES, 1.2), tr()], "fruit"),
            tr(pt, stem_ang, s_kf, o_kf)], f"olive{j}")
        items.append(ol)
    layers.append(layer(1, items, p0, (2.4, 0), "rameau"))
    return anim("olivier", W, H, layers)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "assets", "lottie")
    os.makedirs(out, exist_ok=True)
    for name, fn in (("lavande", lavande), ("olivier", olivier)):
        with open(os.path.join(out, f"{name}.json"), "w") as f:
            json.dump(fn(), f, separators=(",", ":"))
        print(name, os.path.getsize(os.path.join(out, f"{name}.json")), "octets")
