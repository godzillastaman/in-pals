"""Cyberkemono。ネコの頭、共通の体、ソケットごとの装備を別々の GLB に書き出す。動物の名前を付けると、その頭だけを書き出す。

blender -b --python-exit-code 1 -P scripts/blender/cyber_cat.py -- <出力先> [cyber_animals.py にある名前]
Blender の Z が上、-Y が正面、+X がキャラの左。寸法は三面図(1 m = 467 px、足裏 y=972)から取った。
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(ARGS[0])
HERE = os.path.dirname(os.path.abspath(__file__))
RIG = json.load(open(os.path.join(HERE, "../../docs/cyberkemono/rig_manifest.json"), encoding="utf-8"))
V = Vector
conv = lambda p: V((p[0], -p[2], p[1]))  # glTF -> Blender
SOCKET = {s["name"]: conv(s["position"]) for s in RIG["sockets"]}
NECK = SOCKET["socket_head"]


# ---------- 材質 ----------

def srgb(h):
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)) + (1.0,)


PAINT = {  # 名前, 色, 粗さ, 発光, 金属, 不透明度
    "skin": ("mat_skin", "#f3f2f1", 0.58, 0, 0, 1),
    "belly": ("mat_primary", "#e0dfde", 0.66, 0, 0, 1),
    "nose": ("mat_nose", "#1c1b1c", 0.36, 0, 0, 1),
    "accent": ("mat_accent", "#d8d5d0", 0.50, 0, 0, 1),
    "shell": ("mat_outfit_primary", "#dfe2e6", 0.34, 0, 0.0, 1),
    "dark": ("mat_outfit_accent", "#4c5058", 0.50, 0, 0.08, 1),
    "ash": ("mat_outfit_ash", "#74777c", 0.46, 0, 0.12, 1),
    "slate": ("mat_outfit_slate", "#7b838f", 0.38, 0, 0.35, 1),
    "steel": ("mat_outfit_steel", "#b3b9c1", 0.30, 0, 0.55, 1),
    "screen": ("mat_visor_screen", "#0b1220", 0.24, 0, 0.0, 1),
    "glow": ("mat_emissive", "#58d3e2", 0.35, 0.80, 0, 1),
    "edge": ("mat_emissive_edge", "#8ff1f8", 0.30, 0.55, 0, 1),
    "tube": ("mat_emissive_tube", "#4fb9c9", 0.22, 0.28, 0, 1),
    "amber": ("mat_emissive_amber", "#ffb84a", 0.4, 0.9, 0, 1),
    "holo": ("mat_emissive_holo", "#7feaf5", 0.4, 0.35, 0, 0.26),
}


def mat(key):
    name, color, rough, glow, metal, alpha = PAINT[key]
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = srgb(color)
    b["Roughness"].default_value = rough
    b["Metallic"].default_value = metal
    b["Alpha"].default_value = alpha
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    if glow:
        b["Emission Color"].default_value = srgb(color)
        b["Emission Strength"].default_value = glow
    return m


# ---------- 形の道具 ----------

def obj(name, bm, key, smooth=35, recalc=True, weighted=False):
    """weighted は、広い面の向きを優先する。面取りした板が、平らな面と細い光に見える。"""
    me = bpy.data.meshes.new(name)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(key))
    for p in me.polygons:
        p.use_smooth = True
    if smooth:
        me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if weighted:
        m = o.modifiers.new("w", "WEIGHTED_NORMAL")
        m.keep_sharp, m.weight = True, 100
        apply(o)
    return o


def apply(o):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me


def hull(bm, balls, seg=32):
    """楕円体をいくつか包む、なめらかな閉じた形。"""
    pts = []
    for c, r in balls:
        r = (r,) * 3 if isinstance(r, (int, float)) else r
        for i in range(seg // 2 + 1):
            t = math.pi * i / (seg // 2)
            for j in range(seg):
                a = 2 * math.pi * j / seg
                pts.append(bm.verts.new((c[0] + r[0] * math.sin(t) * math.cos(a), c[1] + r[1] * math.sin(t) * math.sin(a), c[2] + r[2] * math.cos(t))))
                if i in (0, seg // 2):
                    break
    out = bmesh.ops.convex_hull(bm, input=pts)
    junk = {e for e in out["geom_interior"] + out["geom_unused"] if isinstance(e, bmesh.types.BMVert) and e.is_valid}
    bmesh.ops.delete(bm, geom=list(junk), context="VERTS")


def loft(bm, sections, seg=36, sub=6):
    """楕円の断面を高さ順につなぐ。断面は (中心, 横の軸, 縦の軸)。"""
    rows = []
    flat = [V((*c, *u, *w)) for c, u, w in sections]
    for q in curve(flat, sub):
        c, u, w = V(q[:3]), V(q[3:6]), V(q[6:9])
        rows.append([bm.verts.new(c + u * math.cos(2 * math.pi * i / seg) + w * math.sin(2 * math.pi * i / seg)) for i in range(seg)])
    for a, b in zip(rows, rows[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])


def melt(name, build, key, tris, voxel=0.007, smooth=8, press=None, blend=None, more=45, keep=None, trim=None):
    """重ねた形を 1 枚の面にする。blend は、つなぎ目だけを余分にならす重み。press は、そのあと点を押し引きする関数。keep は、三角形を細かく残す所。trim は、ほかの形に隠れるので捨てる所。"""
    bm = bmesh.new()
    build(bm)
    o = obj(name, bm, key, 0)
    m = o.modifiers.new("a", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("d", "SMOOTH")
    s.factor, s.iterations = 0.5, smooth
    apply(o)
    if blend:
        g = o.vertex_groups.new(name="blend")
        for v in o.data.vertices:
            w = blend(v.co)
            if w > .01:
                g.add([v.index], w, "REPLACE")
        s = o.modifiers.new("d", "SMOOTH")
        s.factor, s.iterations, s.vertex_group = 0.5, more, "blend"
        apply(o)
        o.vertex_groups.clear()
    if press:
        for v in o.data.vertices:
            press(v.co)
    if trim:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        gone = {v for v in bm.verts if trim(v.co)}
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v in gone for v in f.verts)], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    now = sum(len(p.vertices) - 2 for p in o.data.polygons)
    d = o.modifiers.new("e", "DECIMATE")
    d.ratio = min(1, tris / now)
    if keep:
        g = o.vertex_groups.new(name="thin")
        for v in o.data.vertices:
            g.add([v.index], 1 - keep(v.co), "REPLACE")
        d.vertex_group, d.vertex_group_factor = "thin", 1
    apply(o)
    o.vertex_groups.clear()
    o.data.materials.clear()
    o.data.materials.append(mat(key))
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def tree_of(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])


def frame(z, x=None):
    """z 向きの板を立てるための行列。x は板の横の向き。"""
    z = V(z).normalized()
    x = V(x) if x else (V((0, 0, 1)) if abs(z.z) < 0.9 else V((0, 1, 0))).cross(z)
    x = (x - z * x.dot(z)).normalized()
    return Matrix((x, z.cross(x), z)).transposed()


def slab(name, poly, depth, key, at, z, x=None, bevel=0.006, top=1.0, seg=1):
    """多角形に厚みを付けて角を丸めた板。top で上面だけ縮める。"""
    bm = bmesh.new()
    lo = [bm.verts.new((u, v, 0)) for u, v in poly]
    hi = [bm.verts.new((u * top, v * top, depth)) for u, v in poly]
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    n = len(poly)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, profile=0.6, affect="EDGES", clamp_overlap=True)
    m = frame(z, x)
    for v in bm.verts:
        v.co = m @ v.co + V(at)
    return obj(name, bm, key, 62 if bevel else 30, weighted=bool(bevel))


def lathe(name, profile, key, at, axis, seg=28, caps=True):
    """(半径, 高さ) を回した形。"""
    bm = bmesh.new()
    m, rings = frame(axis), []
    for r, h in profile:
        rings.append([bm.verts.new(m @ V((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), h)) + V(at)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    if caps:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    return obj(name, bm, key)


def curve(points, n=6, closed=False):
    p = [V(q) for q in points]
    p = [p[-1]] + p + p[:2] if closed else [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out if closed else out + [p[-2]]


def sweep(name, path, profile, key, ups=None, closed=False):
    """断面 (横, 外向き) を線に沿わせる。ups は点ごとの外向き。"""
    bm = bmesh.new()
    rings, n = [], len(path)
    for i, p in enumerate(path):
        a = path[(i - 1) % n] if closed or i else p
        b = path[(i + 1) % n] if closed or i < n - 1 else p
        t = (b - a).normalized()
        up = ups[i] if ups else V((0, 0, 1)) if abs(t.z) < 0.95 else V((0, 1, 0))
        up = (up - t * up.dot(t)).normalized()
        side = t.cross(up)
        rings.append([bm.verts.new(p + side * u + up * w) for u, w in profile])
    m = len(profile)
    for i in range(n if closed else n - 1):
        a, b = rings[i], rings[(i + 1) % n]
        for j in range(m):
            bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
    if not closed:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    return obj(name, bm, key)


circle = lambda r, n=8: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
band = lambda w, h: [(-w, 0), (-w, h * .7), (-w * .8, h), (w * .8, h), (w, h * .7), (w, 0)]
rect = lambda w, h: [(-w, -h), (w, -h), (w, h), (-w, h)]
octo = lambda w, h, c: [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]


# ---------- 素体 ----------

# 装備なしの三面図で測った頭の輪郭(px)。(高さ y, 横の半幅, 正面への出, 後ろへの出)。口元の出は含めない
SKULL = [(250, 0, 0, 0), (252.5, 34, -28, 34), (258, 62, -48, 60), (268, 88, -73, 84), (283, 114, -99, 111), (300, 135, -119, 132), (320, 153, -136, 148), (340, 167, -147, 159), (360, 178, -156, 167),
         (380, 185, -162, 173), (400, 189, -165, 178), (420, 192.5, -166, 180), (440, 195.5, -166, 179.5), (460, 197, -165, 177), (480, 196, -162, 172), (500, 191.5, -158, 165), (520, 182, -156, 154),
         (540, 167, -154, 138), (560, 145, -145, 115), (576, 119, -130, 90), (587, 88, -107, 62), (593, 48, -64, 32), (595, 0, 0, 0)]
PX = 1 / 467
high = lambda y: (997 - y) * PX  # 高さの px を m に直す


def table(rows, n=8):
    """測った点の間を、なめらかにつないだ表。"""
    size = len(rows[0])
    pad = [V((*r, *([0] * (4 - size)))) for r in rows]
    return [tuple(q)[:size] for q in curve(pad, n)]


def look(rows, y):
    y = max(rows[0][0], min(rows[-1][0], y))
    i = next((i for i in range(1, len(rows)) if rows[i][0] >= y), len(rows) - 1)
    a, b = rows[i - 1], rows[i]
    t = (y - a[0]) / max(b[0] - a[0], 1e-9)
    return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]


SKULL_T = table(SKULL)
ROUND = 2.25  # 上から見た断面の丸み。2 で楕円、大きいほど四角い


def skull_in(p):
    """頭の内側なら 1 より小さい。"""
    y = 997 - p[2] / PX
    if not SKULL[0][0] < y < SKULL[-1][0]:
        return 9
    w, f, b = (max(abs(v), 1e-3) * PX for v in look(SKULL_T, y))
    return (abs(p[0]) / w) ** ROUND + (abs(p[1] - (b - f) / 2) / ((b + f) / 2)) ** ROUND


def skull_at(d):
    """頭の中心から d の向きへ進んで、表面に着く点。"""
    d, lo, hi = V(d).normalized(), 0, .6
    for _ in range(24):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if skull_in(V((0, 0, 1.234)) + d * t) < 1 else (lo, t)
    return V((0, 0, 1.234)) + d * lo


step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))
def mix(a, b, t):
    return a + (b - a) * t


MUZZLE = table([(425, 0), (445, 2), (462, 8), (480, 18), (498, 23), (518, 22), (538, 18), (558, 12), (578, 5), (597, 0)])  # 口元全体の出(px)


def relief(x, z, flat=0):
    """顔の起伏。正面への出(m)。球を足さず、1 枚の面を押し引きする。flat=1 は、口の段差が無い面。"""
    ax = abs(x)
    d = look(MUZZLE, 997 - z / PX)[0] * PX * math.exp(-(ax / .118) ** 2)
    d -= .021 * math.exp(-((ax - .172) / .078) ** 2 - ((z - 1.190) / .072) ** 2)  # 目のくぼみ。プリントの目と同じ高さ
    # ω の線。上のふくらみが、線の下へ向けて落ちる
    t = (ax - .057) / .057
    line = .984 + (.026 if t < 0 else .036) * t * t
    puff = max(0, 1 - (ax / .124) ** 2) ** .7
    d += .0155 * mix(puff * step(-.009, .016, z - line), .7 * math.exp(-(ax / .080) ** 2) * step(.920, 1.050, z), flat) * (1 - step(1.030, 1.095, z))
    d -= (1 - flat) * .0050 * math.exp(-(x / .0085) ** 2) * step(1.000, 1.012, z) * (1 - step(1.046, 1.062, z))  # 鼻の下の溝
    # 鼻。角の丸い逆三角形。下の縁ははっきり、上は額へなじませる
    c = V((0, 1.083))
    q = [(V((ax, z)) - c).dot(V(n)) - r for n, r in (((0, 1), .0155), ((.60, -.80), .0215), ((.985, .17), .0400))]
    e = math.log(sum(math.exp(v / .0055) for v in q)) * .0055  # 角を丸める
    d += .0140 * (1 - step(-.010, .0045 + .005 * step(1.085, 1.105, z), e))
    return d


# 耳の縁(px)。正面から見た、外側の線と開口の線。同じ番号どうしが向かい合う
EAR_OUT = [(172, 200), (194, 220), (202, 262), (202, 305), (196, 345), (178, 380), (146, 358), (112, 306), (80, 268), (98, 239), (130, 212), (154, 202)]
EAR_IN = [(176, 219), (185, 236), (188, 268), (187, 305), (182, 334), (170, 352), (146, 332), (120, 300), (102, 280), (116, 258), (142, 234), (162, 219)]
EAR_N = V((.52, -.854, .02)).normalized()  # 開口の向き
EAR_Y = -.069  # 開口の面の前後の位置
EAR_BACK, EAR_DEEP, EAR_SINK = (.245, .115, 1.3), (.125, .030), .010  # 外側と内側の膨らみ(後ろ、下、反り)、内側の端を頭へ沈める量
TUFTS, FLAP, FACE_Y, EAR_UNIT, NOSE, NOSE_3D, MOUTH_H, MOUTH_W = [], [], 0, True, None, None, 1, 1
# 2 組目の 8 体で足した項目。意味は cyber_animals.py に書いた
BALLS, PITS, MASK, PAINT_AT, HOOD, ACCENT, CREST, RIBS, LOCKS, TIERS = [], [], [], None, None, [], [], 0, None, []
SNOUT, SHEET, TURN, TUCK, SHIFT, PRINT_NOSE, MOUTH_DROP, TRIS = [], [], None, False, (0, 0), True, 0, 15000
EAR_EDGE = .35  # 耳の中の色の境目。0 で開口の線、1 で耳の外の輪郭
spot = lambda x, s, y: V((x, s, 972 - y)) * PX  # 見本の px(顔の中心から、前後、上から)を m に直す
size3 = lambda r: V((r,) * 3 if isinstance(r, (int, float)) else r) * PX
both = lambda x: (1, -1) if x else (1,)  # 真ん中の物は 1 つ、ほかは左右に 1 つずつ
KIND, _, GEAR_SET = (ARGS[1] if len(ARGS) > 1 else "cat").partition(":")
if GEAR_SET:  # gear:<組の名前>。体の形は、肩ひもを沿わせるために使う
    KIND = "cat"
if KIND != "cat":  # 三面図の px は、足裏の高さが 25 px 違う
    sys.path.insert(0, HERE)
    from cyber_animals import ANIMALS
    shape = ANIMALS[KIND]
    for name in ("SKULL", "FRONT", "FLAP"):
        shape[name] = [(r[0] + 25, *r[1:]) for r in shape.get(name, [])]
    for name in ("EAR_OUT", "EAR_IN"):
        shape[name] = [(x, y + 25) for x, y in shape.get(name, [])]
    globals().update(shape)
    SKULL_T, FRONT_T = table(SKULL), table(FRONT)
    EAR_N = V(EAR_N).normalized()
    if HOOD:
        SHELL_T, CUT = table([(r[0] + 25, *r[1:]) for r in HOOD["SHELL"]]), HOOD["CUT"]
    if MASK:
        half = [(q.x, q.y) for q in curve([V((x, y, 0)) for x, y in MASK], 3)]
        MASK = half + [(-x, y) for x, y in half[-2:0:-1]]

    def relief(x, z, flat=0):
        """ネコ以外の顔の起伏。横顔の線から頭の丸みを引いた分を、口元の出にする。"""
        ax, y = abs(x), 997 - z / PX
        base = -look(SKULL_T, y)[1]
        far = look(FRONT_T, y)[0] if FRONT[0][0] < y < FRONT[-1][0] else base
        d = max(0, far - base) * PX * math.exp(-(ax / MUZZLE_W[0]) ** MUZZLE_W[1])
        d -= .021 * math.exp(-((ax - .172) / .078) ** 2 - ((z - 1.190 - FACE_Y) / .072) ** 2)
        for px, py, r, deep in PITS:
            d -= deep * PX * math.exp(-(((ax / PX - px) ** 2 + (972 - z / PX - py) ** 2) / r ** 2))
        if not NOSE:
            return d
        h, sx, sy, out = NOSE
        c, p = V((0, 0)), V((ax / sx, (z - (972 - h) * PX) / sy))
        q = [(p - c).dot(V(n)) - r for n, r in (((0, 1), .0215), ((.60, -.80), .0195), ((.985, .17), .0400))]
        e = math.log(sum(math.exp(v / .010) for v in q)) * .010  # 角を丸める
        return d + out * (1 - step(-.012, .010, e))


def ear(bm, s):
    """花びら形の殻。外側と内側の膨らみを、丸い縁でつなぐ。"""
    def rim(pts, lift=0):
        out = []
        for x, y in pts:
            x, z = x * PX, high(y)
            y = EAR_Y + (EAR_N.x * (x - .225) + EAR_N.z * (z - 1.53)) / -EAR_N.y
            y += EAR_SINK * (1 - step(.17, .27, x))  # 内側の端は、頭へ沈めてつなぐ
            out.append(V((x, y, z)) + EAR_N * lift)
        return curve(out, 5, True)

    def bowl(loop, deep, low, steps, bend=1):  # bend を上げると、縁の近くは薄く、付け根へ向けて反る
        c = sum(loop, V()) / len(loop)
        q = -EAR_N * deep + V((0, 0, -low))
        for k in range(1, steps + 1):
            a = math.pi / 2 * k / steps
            yield [c + (p - c) * math.cos(a) + q * math.sin(a) ** bend for p in loop] if k < steps else [c + q]

    outer, inner = rim(EAR_OUT), rim(EAR_IN)
    mid = [(a + b) / 2 + EAR_N * .003 for a, b in zip(outer, inner)]
    rows = list(bowl(outer, EAR_BACK[0], EAR_BACK[1], 9, EAR_BACK[2]))[::-1] + [outer, mid, inner] + list(bowl(inner, *EAR_DEEP, 9))
    made = [[bm.verts.new((p.x * s, p.y, p.z)) for p in r] for r in rows]
    n = len(outer)
    for a, b in zip(made, made[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = [a[0], b[j], b[i]] if len(a) == 1 else [a[i], a[j], b[0]] if len(b) == 1 else [a[i], a[j], b[j], b[i]]
            bm.faces.new(f if s > 0 else f[::-1])


def inside(poly, x, y):
    """多角形の縁までの距離(px)。内側が正。"""
    far, within = 1e9, False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
        far = min(far, (x - ax - dx * t) ** 2 + (y - ay - dy * t) ** 2)
        if (ay > y) != (by > y) and x < dx * (y - ay) / dy + ax:
            within = not within
    return math.sqrt(far) * (1 if within else -1)


def skull_front(p):
    """p と同じ横と高さの所の、頭の丸みの前の面(m)。"""
    w, f, b = (max(abs(v), 1e-3) * PX for v in look(SKULL_T, 997 - p[2] / PX))
    return (b - f) / 2 - (b + f) / 2 * max(0, 1 - (abs(p[0]) / w) ** ROUND) ** (1 / ROUND)


FLAP_ROUND = 2.8  # 垂れた耳の断面の丸み。2 で楕円、大きいほど縁が太い


def flap_turn(a, b, x0, x1, t):
    """正面から見た幅が x0 から x1 になる、耳の開き。後ろへ 1 進むと外へ出る量。"""
    n = FLAP_ROUND / (FLAP_ROUND - 1)
    return max(0, ((x1 - x0) / 2) ** n - t ** n) ** (1 / n) / ((b - a) / 2)


def skull_wall(k, y):
    """高さ y、前後 k の所の、頭の面の x(px)。"""
    w, f, b = (abs(q) for q in look(SKULL_T, y))
    return w * max(0, 1 - (abs(k - (b - f) / 2) / ((b + f) / 2)) ** ROUND) ** (1 / ROUND)


def flap(bm, s):
    """垂れた耳。前後に長い楕円の輪を、上から下へ積む。後ろの縁ほど外へ開く。
    付け根より下は、頭の面から 6 px 離す。つながると、ヘッドセットを付けたときに膜のように伸びる。"""
    blunt = lambda v: math.copysign(abs(v) ** (2 / FLAP_ROUND), v)
    rows = []
    for y, a, b, x0, x1, t in table(FLAP, 3):
        ring, turn = [], flap_turn(a, b, x0, x1, t)
        for i in range(28):
            u = 2 * math.pi * i / 28
            k = (b - a) / 2 * blunt(math.cos(u))
            x = max((x0 + x1) / 2 + turn * k + t * blunt(math.sin(u)), skull_wall((a + b) / 2 + k, y) + mix(-40, 6, step(328, 352, y)))
            ring.append(bm.verts.new((s * x * PX, ((a + b) / 2 + k) * PX, high(y))))
        rows.append(ring)
    for a, b in zip(rows, rows[1:]):
        for i in range(28):
            bm.faces.new((a[i], b[i], b[(i + 1) % 28], a[(i + 1) % 28]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])


def fold(bm, s):
    """前へ折れた耳。点の格子をなめらかな曲面にして、縁の丸い厚みを付ける。"""
    lines = [curve([spot(*p) for p in row], 5) for row in SHEET]
    grid = [list(r) for r in zip(*(curve(line, 5) for line in zip(*lines)))]  # 縦の線ごとに、付け根から先へ
    n, m = len(grid), len(grid[0])
    up = [[(grid[min(i + 1, n - 1)][j] - grid[max(i - 1, 0)][j]).cross(grid[i][min(j + 1, m - 1)] - grid[i][max(j - 1, 0)]).normalized() for j in range(m)] for i in range(n)]
    thick = lambda i, j: 12 * PX * max(.12, (1 - abs(2 * i / (n - 1) - 1) ** 7) * (1 - (j / (m - 1)) ** 9)) ** .5
    sides = [[[bm.verts.new((lambda p: (p.x * s, p.y, p.z))(grid[i][j] + up[i][j] * k * thick(i, j))) for j in range(m)] for i in range(n)] for k in (1, -1)]
    a, b = sides
    for i in range(n - 1):
        for j in range(m - 1):
            bm.faces.new((a[i][j], a[i + 1][j], a[i + 1][j + 1], a[i][j + 1]))
            bm.faces.new((b[i][j], b[i][j + 1], b[i + 1][j + 1], b[i + 1][j]))
    edge = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m)] + [(i, m - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]
    for (i, j), (k, l) in zip(edge, edge[1:] + edge[:1]):
        bm.faces.new((a[i][j], b[i][j], b[k][l], a[k][l]))


def tube(bm, points, seg=16, ribs=0):
    """(x, s, y, 半径) の点を通る、太さの変わる管。先は丸く閉じる。"""
    path = curve([V((*spot(*p[:3]), p[3] * PX)) for p in points], 24 if ribs else 6)
    n = len(path)
    at, up, rows = [V(p[:3]) for p in path], V((0, 0, 1)), []
    for i in range(n):
        t = (at[min(i + 1, n - 1)] - at[max(i - 1, 0)]).normalized()
        up = (up - t * up.dot(t)).normalized()  # 前の輪の向きを引き継ぐ。ねじれない
        r = path[i][3]
        if ribs:
            k = i / (n - 1) * ribs
            r *= 1 - .10 * math.exp(-((k - round(k)) / .055) ** 2) * (0 < round(k) < ribs)
        rows.append((at[i], t, up.copy(), r))
    c, t, u, r = rows[-1]
    rows += [(c + t * r * math.sin(a), t, u, max(r * math.cos(a), 1e-5)) for a in (.4, .8, 1.2, 1.5)]
    rings = [[bm.verts.new(c + (u * math.cos(2 * math.pi * i / seg) + t.cross(u) * math.sin(2 * math.pi * i / seg)) * r) for i in range(seg)] for c, t, u, r in rows]
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def horns():
    """角、とげ、ひれ。"""
    def build(bm):
        for list_, sides in ((ACCENT, (1, -1)), (CREST, (1,))):
            for points in list_:
                for s in sides:
                    p = [(q[0] * s, *q[1:]) for q in points]
                    if len(p) == 2 and not isinstance(p[0][3], (int, float)):
                        hull(bm, [(spot(*q[:3]), size3(q[3])) for q in p], 24)
                    else:
                        tube(bm, p, ribs=RIBS)
    if not RIBS:
        return melt("horns", build, "accent", 14900 - TRIS - (430 if NOSE_3D else 0), .0042, 7, trim=lambda co: skull_in(co) < .90)
    bm = bmesh.new()
    build(bm)
    o = obj("horns", bm, "accent", 0)
    d = o.modifiers.new("e", "DECIMATE")
    d.ratio = 2800 / sum(len(p.vertices) - 2 for p in o.data.polygons)
    apply(o)
    return o


def shell_at(angle, y):
    """毛の丸みの、向き angle(真後ろが 180 度)、高さ y の点(px)。"""
    w, f, b = (abs(v) for v in look(SHELL_T, y + 25))
    c, d = math.sin(angle), -math.cos(angle)
    r = ((abs(c) / max(w, 1e-3)) ** ROUND + (abs(d) / max((b + f) / 2, 1e-3)) ** ROUND) ** (-1 / ROUND)
    return c * r, (b - f) / 2 + d * r


def hood():
    """頭にかぶさる毛。顔の側は、頭の中へ沈めて見えなくする。"""
    def build(bm):
        rows, seg = [], 240
        for y, w, f, b in SHELL_T[1:-1]:
            row = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                x, k = shell_at(a, y - 25)
                p = V((x, k, 0))
                hide = step(-3, 3, inside(CUT, k, y - 25))
                if hide:
                    sw, sf, sb = (abs(v) for v in look(SKULL_T, y))
                    c, d = math.sin(a), -math.cos(a)
                    r = .92 * ((abs(c) / max(sw, 1e-3)) ** ROUND + (abs(d) / max((sb + sf) / 2, 1e-3)) ** ROUND) ** (-1 / ROUND)
                    p = p.lerp(V((c * r, (sb - sf) / 2 + d * r, 0)), hide)
                row.append(bm.verts.new(spot(p.x, p.y, y - 25)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for i in range(seg):
                bm.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1][::-1])
        for x, k, y, r in HOOD["BALLS"]:
            for s in both(x):
                hull(bm, [(spot(x * s, k, y), size3(r))])
    return melt("hood", build, HOOD["KEY"], HOOD["TRIS"], .0045, HOOD.get("SOFT", 5), trim=lambda co: skull_in(co) < .97)


def locks():
    """毛の束。先の尖った、稜線のある房を重ねる。"""
    bm, middle = bmesh.new(), V((0, 8, 0))
    section = [(-1, 0), (-.62, .72), (-.22, .70), (.10, 1), (.60, .74), (1, 0), (0, -1)]

    def tuft(points, wide, thick, root, fine=3, deep=.5):
        path = curve([V(p) for p in points], fine)
        n, rings = len(path), []
        for i, p in enumerate(path):
            t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
            up = V((p.x, p.y - middle.y, (p.z - 400) * .8))
            up = (up - t * up.dot(t)).normalized()
            k = i / (n - 1)
            grow = root + (1 - root) * math.sin(math.pi / 2 * k / .35) if k < .35 else max(.04, 1 - ((k - .35) / .65) ** 1.7)
            across = t.cross(up)
            rings.append([bm.verts.new(spot(*(p + across * u * wide * grow + up * (h if h > 0 else -deep * (h < 0)) * thick * grow ** .8))) for u, h in section])
        for a, b in zip(rings, rings[1:]):
            for i in range(len(section)):
                j = (i + 1) % len(section)
                bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])

    for points, wide, thick in LOCKS["CENTER"]:
        tuft(points, wide, thick, .15, 3, 1.3)
    for points, wide, thick in LOCKS["MIRROR"]:
        for s in (1, -1):
            tuft([(x * s, k, y) for x, k, y in points], wide, thick, .5)
    for y0, y1, lift, wide, start, gap in TIERS:
        for i in range(9):
            deg = start + gap * i
            if deg > 181:
                break
            for s in both(0 if deg > 179 else 1):
                points = []
                for j in range(5):
                    k = j / 4
                    y = mix(y0, y1, k)
                    x, d = shell_at(math.radians(deg), min(y, 500))
                    out = V((x, d - middle.y, 0)).normalized() * (-22 + 26 * step(0, .35, k) + lift * k ** 2.2)
                    points.append(((x + out.x) * s, d + out.y, y))
                tuft(points, wide, 17, .8, 2)
    return obj("locks", bm, "accent", 58)


def snout():
    """平たい楕円の鼻。穴を 2 つくぼませる。"""
    line = [(q.x, q.y) for q in curve([V((x, y, 0)) for x, y in SNOUT], 4)]
    line = line + [(-x, y) for x, y in line[-2:0:-1]]
    cy = (SNOUT[0][1] + SNOUT[-1][1]) / 2
    bm, rows = bmesh.new(), []
    # (輪郭に対する倍率, 前の面からの奥行 px)
    steps = [(i / 26, 0) for i in range(24)] + [(.93, .8), (.97, 2.8), (.995, 6), (1.0, 11), (.99, 22), (.98, 60)]
    for r, back in steps:
        ring = []
        for x, y in line if r else [(0, cy)]:
            x, y = x * r, cy + (y - cy) * r
            pit = 9 * math.exp(-(((abs(x) - 28) / 9) ** 2 + ((y - 469) / 16) ** 2) ** 2)
            ring.append(bm.verts.new(spot(x, mix(-201, -193, step(425, 520, y)) + back + pit, y)))
        rows.append(ring)
    n = len(line)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[0], b[i], b[j]) if len(a) == 1 else (a[i], b[i], b[j], a[j]))
    o = obj("nose", bm, "nose", 0)
    d = o.modifiers.new("e", "DECIMATE")
    d.ratio = 1500 / sum(len(p.vertices) - 2 for p in o.data.polygons)
    apply(o)
    return o


def paint(o):
    """口元か顔の面を、腹と同じ材質に分ける。境目の線で面を切るので、縁がぎざつかない。"""
    if PAINT_AT == "mask":
        field = lambda p: -inside(MASK, p.x / PX, 972 - p.z / PX) / 10 if p.y < -.05 else 1
    else:
        balls = [(spot(x * s, k, y), size3(r)) for x, k, y, r in BALLS for s in both(x)]
        field = lambda p: min(sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)) for c, r in balls) - 1.06 if p.y < -.05 else 1
    if "mat_primary" not in o.data.materials:
        o.data.materials.append(mat("belly"))
    slot = o.data.materials.find("mat_primary")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    value = {v: field(v.co) for v in bm.verts}
    cross = []
    for e in bm.edges:
        p, q = (value[v] for v in e.verts)
        if p * q < 0 and .02 < p / (p - q) < .98:
            cross.append((e, e.verts[0], p / (p - q)))
    cut = [bmesh.utils.edge_split(e, v, t)[1] for e, v, t in cross]
    bmesh.ops.connect_verts(bm, verts=cut)
    for f in bm.faces:
        if field(f.calc_center_median()) < 0:
            f.material_index = slot
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()


def nose(head):
    """立体の鼻。頭の面から盛り上がる、角の丸い逆三角形。縁は頭の中へ沈める。"""
    half, out = NOSE_3D
    line = curve([V((x, y, 0)) for x, y in half + [(-x, y) for x, y in half[-2:0:-1]]], 3, True)
    tree, mid = tree_of(head), V((0, sum(y for _, y in half) / len(half), 0))
    bm, rows = bmesh.new(), []
    for i in range(7):
        r = math.sin(math.pi / 2 * i / 6)
        ring = []
        for q in line if i else [mid]:
            q = mid + (q - mid) * r
            x, z = q.x * PX, (972 - q.y) * PX
            y = tree.ray_cast(V((x, -1, z)), V((0, 1, 0)))[0].y
            ring.append(bm.verts.new((x, y - (out + 4) * PX * (1 - r ** 2.6) ** (1 / 2.2) + 4 * PX, z)))
        rows.append(ring)
    n = len(line)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[0], b[i], b[j]) if len(a) == 1 else (a[i], b[i], b[j], a[j]))
    return obj("nose", bm, "nose", 0)


def dodge(co, kind):
    """耳当てをよける。turn は、横へ出た耳とひれを、付け根から後ろへずらして回す。tuck は、毛を耳当ての下へ寄せる。"""
    x, y, z = co
    w, f, b = (abs(q) for q in look(SHELL_T if HOOD else SKULL_T, max(300, min(505, 997 - z / PX))))
    wall = lambda k: w * max(0, 1 - (abs(k - (b - f) / 2) / ((b + f) / 2)) ** ROUND) ** (1 / ROUND) * PX
    side = math.copysign(1, x)
    over = abs(x) - wall(y / PX)
    if kind == "tuck":
        near = 1 - step(.140, .185, math.hypot(y - .048, z - 1.193))
        return V((x - side * max(0, over - 2 * PX) * near * (abs(x) > .25), y, z))
    k = 1 if kind == "spin" else step(0, .03, over) * step(-.15, -.08, y)  # spin は、ひれのように、別の形をそのまま動かす
    k *= abs(x) > .20
    a, back = math.radians(TURN[0]) * k, TURN[1] * k
    u, v = abs(x) - wall(30), y - 30 * PX
    return V((side * (wall(30 + back) + u * math.cos(a) - v * math.sin(a)), (30 + back) * PX + u * math.sin(a) + v * math.cos(a), z)) if k else V(co)


def headset_fit(o):
    """ヘッドセットを付けたときの変形。頬の毛は耳当ての下へ寄せ、垂れた耳は耳当ての外側へかぶせる。"""
    o.shape_key_add(name="Basis")
    key = o.shape_key_add(name="headset_fit")
    rows = table(FLAP, 3) if FLAP else None
    for v, k in zip(o.data.vertices, key.data):
        x, y, z = v.co
        if TURN or TUCK:
            for g in v.groups:
                k.co = dodge(v.co, o.vertex_groups[g.group].name)
            continue
        out = step(1.01, 1.05, skull_in(v.co))
        row = 997 - z / PX
        if out <= 0 or abs(x) < .28:
            continue
        side = math.copysign(1, x)
        if rows:
            a, b, x0, x1, thick = look(rows, row)
            gap = 233 + thick - ((x0 + x1) / 2 + flap_turn(a, b, x0, x1, thick) * (y / PX - (a + b) / 2))  # 耳当ての外の面は 227 px
            k.co.x += side * max(0, gap) * PX * step(328, 392, row) * out
        elif z < 1.24:
            z -= 15 * PX * out * step(455, 485, row) * (1 - step(505, 540, row))
            near = 1 - step(.143, .162, math.hypot(y - .048, z - 1.193))  # 耳当ての半径は 0.1285 m
            wall = skull_wall(y / PX, 997 - z / PX) * PX
            k.co = V((side * mix(abs(x), min(abs(x), wall), near), y, z))


def ear_inner(o):
    """耳の内側を、腹と同じ材質(mat_primary)に分ける。縁の上の線に沿って面を切り、境目をまっすぐにする。
    線を耳の中の壁に置くと、壁が線とほぼ平行なので、境目がぎざつく。"""
    o.data.materials.append(mat("belly"))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for s in (-1, 1):
        n = V((EAR_N.x * s, EAR_N.y, EAR_N.z))
        a = V((-n.y * s, n.x * s, 0)).normalized()
        b = n.cross(a)
        loop = []
        for q in curve([V((mix(x, u, EAR_EDGE) * PX, 0, high(mix(y, v, EAR_EDGE)))) for (x, y), (u, v) in zip(EAR_IN, EAR_OUT)], 2, True):
            q = V((q.x * s, EAR_Y + (EAR_N.x * (q.x - .225) + EAR_N.z * (q.z - 1.53)) / -EAR_N.y, q.z))
            loop.append(q)
        c = sum(loop, V()) / len(loop)
        flat = [V(((q - c).dot(a), (q - c).dot(b))) for q in loop]
        see = lambda f: f.normal.dot(n) > .02 and -.150 < (f.calc_center_median() - c).dot(n) < .012
        near = lambda f: V(((f.calc_center_median() - c).dot(a), (f.calc_center_median() - c).dot(b)))
        for u, v in zip(flat, flat[1:] + flat[:1]):  # 線の近くの面だけを切る
            m, r = (u + v) / 2, (v - u).length / 2 + .006
            faces = [f for f in bm.faces if see(f) and (near(f) - m).length < r]
            d = v - u
            geom = list({e for f in faces for e in f.edges}) + faces + list({w for f in faces for w in f.verts})
            if faces:
                bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=c + a * u.x + b * u.y, plane_no=(a * d.y - b * d.x).normalized())
        def opening(f):
            p, inside = near(f), False
            for u, v in zip(flat, flat[1:] + flat[:1]):
                if (u.y > p.y) != (v.y > p.y) and p.x < (v.x - u.x) * (p.y - u.y) / (v.y - u.y) + u.x:
                    inside = not inside
            return inside

        # 頭の丸みとの境目も、線の上で切る
        cross = []
        for e in {e for f in bm.faces if f.normal.dot(n) > 0 and (f.calc_center_median() - c).dot(n) < .08 and opening(f) for e in f.edges}:
            p, q = (skull_in(v.co) - 1.03 for v in e.verts)
            if p * q < 0 and .02 < p / (p - q) < .98:
                cross.append((e, e.verts[0], p / (p - q)))
        cut = [bmesh.utils.edge_split(e, v, t)[1] for e, v, t in cross]
        bmesh.ops.connect_verts(bm, verts=cut)
        bm.normal_update()
        within = lambda f: f.normal.dot(n) > -.1 and opening(f) and skull_in(f.calc_center_median()) > 1.03  # 耳の裏と、頭の丸みは、体の色のまま

        todo = [f for f in bm.faces if see(f) and within(f)]
        for f in todo:
            f.material_index = 1
        while todo:  # 影になる壁は、つながりをたどって塗る。縁の線で止まるので、耳の裏へは回らない
            for f in {g for e in todo.pop().edges for g in e.link_faces if g.material_index == 0 and within(g)}:
                f.material_index = 1
                todo.append(f)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()


def head():
    def solid(bm):
        rows, seg = [], 72
        for y, w, f, b in SKULL_T[1:-1]:
            w, f, b = (max(abs(v), .4) * PX for v in (w, f, b))
            row = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                c, d = math.cos(a), math.sin(a)
                row.append(bm.verts.new((math.copysign(abs(c) ** (2 / ROUND), c) * w, (b - f) / 2 + math.copysign(abs(d) ** (2 / ROUND), d) * (b + f) / 2, high(y))))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for i in range(seg):
                bm.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1][::-1])
        for x, k, y, r in BALLS:
            for s in both(x):
                hull(bm, [(spot(x * s, k, y), size3(r))])
        for s in (-1, 1):
            if FLAP or SHEET or EAR_OUT:
                (flap if FLAP else fold if SHEET else ear)(bm, s)
            for (tx, ts, ty), (x, k, y), wide, tall in TUFTS:  # 頬の毛。付け根の楕円から、先端の小さな玉まで
                hull(bm, [((s * x * PX, k * PX, high(y + 25)), (24 * PX, wide * PX, tall * PX)), ((s * tx * PX, ts * PX, high(ty + 25)), (4 * PX,) * 3)])

    def face(co):
        if co.y < -.05:
            d = relief(co.x, co.z)
            if BALLS and d > 0:  # 玉がすでに出ている分は、足さない
                d = max(0, d - max(0, skull_front(co) - co.y))
            if MASK:
                d -= 5 * PX * step(0, 5, inside(MASK, co.x / PX, 972 - co.z / PX))
            co.y -= d * step(-.05, -.22, co.y)

    def seam(co):  # 耳の付け根
        if BALLS and co.y < -.2:  # 口元の玉のつなぎ目
            return .3 * (1 - step(1.1, 1.5, min(sum(((abs(co[i]) if i == 0 else co[i]) / PX - c[i]) ** 2 / (r[i] ** 2) for i in range(3)) for c, r in lumps)))
        if abs(co.x) < .08 or co.z < root or co.y > .27 or co.y < -.21:
            return 0
        return 1 - step(1.02, 1.17, skull_in(co))

    def covered(co):  # 毛の下になる頭の面
        return skull_in(co) < 1.02 and inside(CUT, co.y / PX, 972 - co.z / PX) < -14

    lumps = [((x, k, 972 - y), r) for x, k, y, r in BALLS]
    root = 1.44 if FLAP else 1.32 if KIND in ("cat", "fox", "rabbit") else high(max(y for _, y in EAR_OUT) + 25) if EAR_OUT else 1.32
    return melt("mesh_head", solid, "skin", TRIS, 0.0042, 9, face, seam, trim=covered if HOOD else None, keep=lambda co: .97 * step(-.26, -.31, co.y) * (1 - step(.10, .14, abs(co.x))) * step(.955, .975, co.z) * (1 - step(1.10, 1.13, co.z)))


# 胴の断面。(高さ, 横の半径, 中心 y, 前後の半径)
TRUNK = [(.888, .120, .010, .095), (.866, .176, .008, .126), (.80, .198, .000, .160), (.71, .230, -.004, .197), (.60, .264, -.005, .224),
         (.50, .287, -.003, .243), (.41, .293, .000, .240), (.33, .279, .002, .222), (.27, .200, .005, .150), (.236, .100, .010, .080)]
# 脚の断面。(高さ, 中心 x, 横の半径, 中心 y, 前後の半径)
LEG = [(.48, .125, .070, .000, .090), (.42, .138, .126, .000, .168), (.32, .147, .128, .008, .172), (.24, .148, .120, .014, .148), (.15, .150, .105, .024, .124), (.06, .152, .104, .018, .124), (.004, .152, .097, .015, .114)]


def body():
    def solid(bm):
        loft(bm, [((0, y, z), (rx, 0, 0), (0, ry, 0)) for z, rx, y, ry in TRUNK], 48)
        for s in (-1, 1):
            hull(bm, [((s * .16, 0, .772), (.07, .085, .088)), ((s * .34, 0, .777), (.07, .084, .084)), ((s * .50, 0, .778), (.05, .074, .073))])
            hull(bm, [((s * .50, 0, .778), (.05, .074, .070)), ((s * .60, 0, .782), (.06, .075, .056))])
            for y in (-.052, 0, .052):  # 指
                hull(bm, [((s * .60, y, .782), (.05, .03, .045)), ((s * (.676 if y == 0 else .664), y, .776), (.030, .029, .036))])
            hull(bm, [((s * .53, -.045, .745), .036), ((s * .585, -.072, .722), .032)])  # 親指
            loft(bm, [((s * x, y, z), (rx, 0, 0), (0, ry, 0)) for z, x, rx, y, ry in LEG])
            for dx in (-.062, 0, .062):  # 足の指
                hull(bm, [((s * .152 + dx, -.04, .052), (.038, .06, .054)), ((s * .152 + dx, -.108 - (.010 if dx == 0 else 0), .050), (.036, .032, .048))])

    o = melt("mesh_body", solid, "skin", 13200, 0.006, 22, None, lambda co: step(.13, .24, co.z) * (1 - step(.40, .52, co.z)), 110)
    for v in o.data.vertices:  # 足裏を平らにする
        v.co.z = max(v.co.z, 0.004) - 0.004
    # 腹の色分け。表面に沿う薄い 1 枚
    tree, bm, rings = tree_of(o), bmesh.new(), []
    for k in range(9):
        t = max(k / 8, .02)
        ring = []
        for i in range(48):
            a = 2 * math.pi * i / 48
            z = .545 + .228 * t * math.sin(a)
            x = .190 * t * math.cos(a) * (1 - .10 * math.sin(a))
            p, n, *_ = tree.ray_cast(V((x, -2, z)), V((0, 1, 0)))
            ring.append(bm.verts.new(p + n * (.006 if k < 8 else .003)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(48):
            bm.faces.new((a[i], b[i], b[(i + 1) % 48], a[(i + 1) % 48]))
    bm.faces.new(rings[0])
    return o, obj("mesh_belly", bm, "belly", 0)


def weigh(o):
    """近い骨ほど重くする。腕と脚は、軸に沿った位置で混ぜる。"""
    B = {b["name"]: conv(b["position"]) for b in RIG["bones"]}
    g = {n: o.vertex_groups.new(name=n) for n in B}
    for v in o.data.vertices:
        p, w = v.co, {}
        side = "left" if p.x > 0 else "right"
        x = abs(p.x)
        arm = step(.13, .23, x) * step(.60, .70, p.z)
        leg = (1 - step(.24, .42, p.z)) * step(-.02, .06, x)
        if arm:
            lo, ha = step(.27, .365, x), step(.46, .54, x)
            w[side + "UpperArm"], w[side + "LowerArm"], w[side + "Hand"] = arm * (1 - lo), arm * lo * (1 - ha), arm * lo * ha
        rest = 1 - arm
        if leg:
            lo, ft = 1 - step(.16, .25, p.z), 1 - step(.07, .13, p.z)
            toe = 1 - step(-.10, -.04, p.y)
            w[side + "UpperLeg"], w[side + "LowerLeg"] = rest * leg * (1 - lo), rest * leg * lo * (1 - ft)
            w[side + "Foot"], w[side + "Toes"] = rest * leg * lo * ft * (1 - toe), rest * leg * lo * ft * toe
        rest *= 1 - leg
        sp, ch = step(.33, .48, p.z), step(.55, .72, p.z)
        w["hips"], w["spine"], w["chest"] = rest * (1 - sp), rest * sp * (1 - ch), rest * sp * ch
        for n, k in w.items():
            if k > .004:
                g[n].add([v.index], k, "REPLACE")


def armature():
    a = bpy.data.objects.new("rig", bpy.data.armatures.new("rig"))
    bpy.context.collection.objects.link(a)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.mode_set(mode="EDIT")
    for b in RIG["bones"]:  # すべて上向きにすると、glTF での回転が 0 になる
        e = a.data.edit_bones.new(b["name"])
        e.head = conv(b["position"])
        e.tail, e.roll = e.head + V((0, 0, .06)), 0
        if b["parent"]:
            e.parent = a.data.edit_bones[b["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    return a


def socket(name, arm=None, at=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.empty_display_size = .03
    if arm:
        e.parent, e.parent_type = arm, "BONE"
        e.parent_bone = next(s["parent"] for s in RIG["sockets"] if s["name"] == name)
        bpy.context.view_layer.update()
    e.matrix_world = Matrix.Translation(at or SOCKET[name])
    return e


# ---------- 見本の画素から座標へ ----------
# 三面図を拡大した画像の画素を、そのまま輪郭に使う。左右対称の部品は +X 側だけ作って写す

S = lambda x, y: ((x - 615) / 1401, (2451 - y) / 1401)  # 横顔(3 倍)。(Y, Z)
F = lambda x, y: ((x - 600) / 1167.5, (2042.5 - y) / 1167.5)  # 正面(2.5 倍)。(X, Z)
R = lambda x, y: ((495 - x) / 1401, (1296 - y) / 1401)  # 背中(3 倍)。(X, Z)
W = lambda x, y: ((x - 1500) / 1868, (1868 - y) / 1868)  # 手首(4 倍)。(X, Z)


def center(p):
    return sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p)


def side(name, px, depth, key, x, yaw=0.0, lean=0.0, conv=S, **k):
    """横から見た輪郭を、外向き(+X)に厚くする。yaw で正面側へ向ける。"""
    p = [conv(*q) for q in px]
    cy, cz = center(p)
    c, s = math.cos(yaw), math.sin(yaw)
    return slab(name, [((a - cy) / c, b - cz) for a, b in p], depth, key, (x, cy, cz), (c, -s, -lean), (s, c, 0), **k)


def front(name, px, depth, key, y, conv=F, tilt=0.0, **k):
    p = [conv(*q) for q in px]
    cx, cz = center(p)
    return slab(name, [(a - cx, b - cz) for a, b in p], depth, key, (cx, y, cz), (0, -1, tilt), (1, 0, 0), **k)


def rear(name, px, depth, key, y, tilt=0.0, turn=0.0, **k):
    p = [R(*q) for q in px]
    cx, cz = center(p)
    return slab(name, [(cx - a, b - cz) for a, b in p], depth, key, (cx, y, cz), (turn, 1, tilt), (-1, turn, 0), **k)


def mirror(objs):
    out = []
    for o in objs:
        me = o.data.copy()
        me.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        me.flip_normals()
        n = bpy.data.objects.new(o.name, me)
        bpy.context.collection.objects.link(n)
        out.append(n)
    return out


def bolt(at, axis, r=.0065, key="steel"):
    return lathe("bolt", [(r, 0), (r, .0025), (r * .7, .0045)], key, at, axis, 8)


# ---------- バイザー ----------

A, B, Z0 = .418, .412, 1.215


def arc(x):
    """正面から見た x を、曲面に沿った長さ(m)に直す。輪郭はこの長さで補間する。側面でも線がまっすぐ出る。"""
    return math.copysign(math.asin(min(1, abs(x) / A)) * .415, x)


def dome(u, z, lift=0.0):
    """バイザーの曲面。(曲面に沿った長さ, 高さ) の位置と、外向き。"""
    k = 1 - 3.0 * (z - Z0) ** 2
    s, c = math.sin(u / .415), math.cos(u / .415)
    n = V((s / A, -c / B, 1.1 * (z - Z0) / A)).normalized()
    return V((A * k * s, -B * k * c, z)) + n * lift, n


def soften(poly, d=.012):
    """角だけを短く丸める。辺はまっすぐのまま。"""
    out, n = [], len(poly)
    for i in range(n):
        a, b, c = V(poly[i - 1]), V(poly[i]), V(poly[(i + 1) % n])
        u, w = a - b, c - b
        p, q = b + u.normalized() * min(d, u.length * .4), b + w.normalized() * min(d, w.length * .4)
        out += [p, (p + q + b * 2) / 4, q]
    return out


def dense(loop, step=.028, count=None):
    out = []
    for i, a in enumerate(loop):
        b = loop[(i + 1) % len(loop)]
        c = count[i] if count else max(1, round((b - a).length / step))
        out += [a.lerp(b, k / c) for k in range(c)]
    return out


def _edge(line, x, pick):
    hits = []
    for a, b in zip(line, line[1:] + line[:1]):
        if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]:
            hits.append(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
    return pick(hits)


def patch(name, poly, key, lo, hi, cols=8, rows=1, uv=False):
    """曲面に沿う板。lo から hi までの厚みを持つ。"""
    if not uv:
        poly = [(arc(x), z) for x, z in poly]
    x0, x1 = min(p[0] for p in poly) + 1e-4, max(p[0] for p in poly) - 1e-4
    xs = sorted({round(x0 + (x1 - x0) * i / cols, 5) for i in range(cols + 1)} | {round(min(x1, max(x0, p[0])), 5) for p in poly})
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap") if uv else None
    grid, flat = [], {}
    for x in xs:
        a, b = _edge(poly, x, min), _edge(poly, x, max)
        col = []
        for j in range(rows + 1):
            z = a + (b - a) * j / rows
            v = bm.verts.new(dome(x, z, hi)[0])
            flat[v] = (x, z)
            col.append(v)
        grid.append(col)
    for a, b in zip(grid, grid[1:]):
        for j in range(rows):
            f = bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
            if uv:
                for l in f.loops:
                    l[layer].uv = (flat[l.vert][0] / .92 + .5, (flat[l.vert][1] - 1.0325) / .35)
    if lo is not None:
        loop = [c[0] for c in grid] + grid[-1][1:] + [c[-1] for c in grid[-2::-1]] + grid[0][-2:0:-1]
        low = [bm.verts.new(dome(*flat[v], lo)[0]) for v in loop]
        for i in range(len(loop)):
            j = (i + 1) % len(loop)
            bm.faces.new((low[i], low[j], loop[j], loop[i]))
    return obj(name, bm, key, 40, recalc=False)


def stroke(name, pts, key, w=.0028, lift=.010, h=.0025):
    d, pts = [], [(arc(x), z) for x, z in pts]
    for a, b in zip(pts, pts[1:]):
        c = max(1, int(math.dist(a, b) / .035))
        d += [(a[0] + (b[0] - a[0]) * k / c, a[1] + (b[1] - a[1]) * k / c) for k in range(c)]
    q = [dome(x, z, lift) for x, z in d + [pts[-1]]]
    return sweep(name, [p for p, _ in q], [(-w, 0), (w, 0), (w, h), (-w, h)], key, [n for _, n in q])


whole = lambda h: h + [(-x, z) for x, z in h[-2:0:-1]]  # 右半分の輪郭を、左へも写す


def rim(name, outer, inner, key, section, step=.030):
    """バイザーの枠。outer と inner は、同じ数の点で書いた右半分。section は (外 0 から内 1, 曲面からの高さ)。"""
    a, b = soften(whole(outer)), soften(whole(inner))
    count = [max(1, round((a[(i + 1) % len(a)] - a[i]).length / step)) for i in range(len(a))]
    a, b = dense(a, count=count), dense(b, count=count)
    bm, rings = bmesh.new(), []
    for t, lift in section:
        rings.append([bm.verts.new(dome(*p.lerp(q, t), lift)[0]) for p, q in zip(a, b)])
    n = len(a)
    for r0, r1 in zip(rings, rings[1:] + rings[:1]):
        for i in range(n):
            bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
    return obj(name, bm, key, 24, weighted=True)


def visor():
    outer = [(0, 1.386), (.1055, 1.386), (.233, 1.378), (.518, 1.337), (.546, 1.306), (.528, 1.166), (.489, 1.114), (.277, 1.042), (.200, 1.045), (.060, 1.118), (0, 1.123)]
    inner = [(0, 1.343), (.1005, 1.343), (.212, 1.340), (.455, 1.318), (.470, 1.296), (.466, 1.188), (.436, 1.143), (.281, 1.078), (.205, 1.082), (.066, 1.143), (0, 1.148)]
    full = whole
    # 枠の断面。外の壁、面取り、稜線、内側への落ち込み
    made = [rim("visor_frame", outer, inner, "slate", ((.04, -.022), (0, .011), (.10, .022), (.55, .025), (.90, .015), (1.0, .003))),
            patch("visor_screen", [tuple(p) for p in soften(full([(x * 1.012, z + (.004 if z > 1.2 else -.004)) for x, z in inner]))], "screen", None, .004, 26, 8, True)]
    # 眉間の板。暗い台、白い板、暗い差し込みの 3 段
    sym = lambda h: h + [(-x, z) for x, z in h[::-1]]
    made += [patch("brow_base", sym([(.143, 1.350), (.118, 1.318), (.060, 1.274)]), "slate", .003, .012, 10),
             patch("brow_shell", sym([(.143, 1.391), (.143, 1.381), (.119, 1.351), (.096, 1.327)]), "shell", .008, .029, 10),
             patch("brow_core", sym([(.097, 1.387), (.095, 1.383), (.074, 1.354)]), "dark", .026, .032, 8)]
    half = [patch("trim_top", [(.150, 1.386), (.2227, 1.379), (.226, 1.352), (.137, 1.354)], "glow", .018, .0285, 3),
            stroke("trim_low", [(.383, 1.150), (.366, 1.112), (.312, 1.082), (.309, 1.094)], "glow", .0042, .0225, .003),
            stroke("brow_led", [(.082, 1.361), (.068, 1.361)], "glow", .003, .032, .0015),
            stroke("line_a", [(.163, 1.334), (.124, 1.294), (.073, 1.294), (.0557, 1.274)], "glow", .0028, .0125),
            stroke("tick_a", [(.201, 1.332), (.1756, 1.303)], "amber"), stroke("tick_b", [(.1816, 1.332), (.156, 1.303)], "amber"),
            stroke("line_b", [(.300, 1.312), (.357, 1.299), (.363, 1.276)], "amber"), stroke("tick_c", [(.350, 1.290), (.338, 1.292)], "amber"),
            stroke("line_c", [(.356, 1.172), (.327, 1.152), (.314, 1.126), (.278, 1.110)], "amber"),
            stroke("tick_d", [(.2627, 1.118), (.250, 1.095)], "amber"),
            # こめかみの金具。白い六角、暗い差し込み、細い光
            side("bracket", [(350, 692), (430, 645), (560, 648), (560, 822), (432, 822), (350, 772)], .026, "shell", .406, .30, bevel=.006, top=.93),
            side("bracket_in", [(416, 700), (446, 684), (540, 684), (540, 782), (446, 782), (416, 752)], .009, "slate", .4305, .30, bevel=.004, top=.90),
            side("bracket_slot", [(454, 708), (462, 708), (462, 756), (454, 756)], .002, "dark", .4405, .30, bevel=0),
            side("bracket_led", [(369, 703), (384, 703), (384, 760), (369, 760)], .003, "glow", .4175, .30, bevel=0)]
    made += half + mirror(half)
    made.append(stroke("nose_line", [(-.0685, 1.158), (-.0445, 1.178), (.0445, 1.178), (.0685, 1.158)], "amber", .0026))
    return made


# ---------- ヘッドセット ----------

def headset():
    C, X = V((.394, .048, 1.193)), V((1, 0, 0))

    def arc(name, r, x, a0, a1, w, key, n=11):
        p = [C + V((x, r * math.cos(t), r * math.sin(t))) for t in (math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1))]
        return sweep(name, p, rect(w, .003), key, [X] * len(p))

    def on_skull(y, z, lift):
        w, f, b = (abs(v) * PX for v in look(SKULL_T, 997 - z / PX))
        x = w * max(0, 1 - (abs(y - (b - f) / 2) / ((b + f) / 2)) ** ROUND) ** (1 / ROUND)
        p, e = V((x, y, z)), .004
        n = V([skull_in(p + d) - skull_in(p - d) for d in (V((e, 0, 0)), V((0, e, 0)), V((0, 0, e)))]).normalized()
        return p + n * lift, n

    half = [
        lathe("cushion", [(.112, 0), (.1285, .008), (.1285, .034), (.121, .044), (.106, .046)], "dark", C, X, 24),
        lathe("ring", [(.1045, .042), (.1045, .062), (.099, .073), (.084, .076), (.079, .068)], "shell", C, X, 24),
        lathe("dial", [(.0775, .064), (.0775, .078), (.072, .083), (.052, .083), (.049, .080)], "dark", C, X, 20),
        arc("cup_led_a", .1095, .0455, 108, 200, .0036, "glow"), arc("cup_led_b", .1095, .0455, 212, 318, .0036, "glow"), arc("cup_led_c", .1095, .0455, -28, -4, .0036, "glow", 4),
        # 中心から右上へのびる白いつまみ
        side("pointer", [(650, 790), (662, 762), (728, 678), (790, 722), (712, 812), (684, 822), (660, 812)], .013, "shell", C.x + .080, bevel=.004, top=.95),
        side("pointer_slot", [(728, 706), (748, 684), (764, 696), (744, 738), (726, 730)], .0025, "steel", C.x + .0925, bevel=0),
        side("pointer_led", [(668, 784), (682, 776), (694, 788), (680, 802)], .003, "glow", C.x + .0925, bevel=0),
        side("notch", [(724, 622), (752, 612), (802, 650), (788, 676)], .058, "dark", C.x + .022, bevel=.003),
        side("notch_low", [(728, 834), (742, 826), (756, 838), (742, 852)], .004, "dark", C.x + .083, bevel=.001),
        # つり下げの留め具
        side("yoke", [(592, 566), (686, 554), (700, 612), (596, 626)], .034, "slate", C.x + .008, 0, .25, bevel=.005, top=.95),
        side("yoke_in", [(618, 572), (668, 566), (658, 588), (630, 592)], .003, "dark", C.x + .044, 0, .25, bevel=0),
        # アンテナ。暗い刃と、後ろの光る刃
        side("ant_base", [(750, 592), (764, 548), (868, 396), (896, 394), (836, 546), (854, 592), (806, 634), (764, 622)], .024, "slate", .452, 0, -.12, bevel=.004, top=.96),
        side("ant_glow", [(836, 548), (884, 384), (920, 334), (955, 350), (948, 384), (856, 580)], .014, "glow", .457, 0, -.12, bevel=.004, top=.94),
        bolt((.476, *S(793, 584)), X, .010), bolt((.480, *S(793, 584)), X, .005, "dark"),
    ]
    tube = [(.446, *S(862, 618)), (.447, *S(896, 650)), (.446, *S(900, 690)), (.440, *S(876, 726)), (.434, *S(846, 736))]
    half += [sweep("cable", curve(tube, 4), circle(.0082, 7), "tube", [X] * 17),
             lathe("cable_cap", [(.012, -.008), (.013, .010), (.010, .014)], "steel", tube[0], V(tube[1]) - V(tube[0]), 10),
             lathe("cable_cap", [(.012, -.010), (.013, .010), (.010, .014)], "steel", tube[-1], V(tube[-2]) - V(tube[-1]), 10)]
    # ここから下は耳の箱。耳の形が違う頭では隠せるように、別の節(ear_unit)にする
    cup, half = half, []
    # 頭の帯。留め具から耳の前の台まで
    line = [on_skull(y, z, .001) for y, z in (S(645, 560), S(634, 520), S(626, 480), S(616, 440))]
    half.append(sweep("strap", [p for p, _ in line], band(.030, .014), "ash", [n for _, n in line]))
    # 台と、耳の中へ入る箱
    p, n = on_skull(-.022, 1.480, -.004)
    down = V((.70, .10, -.72))
    half.append(slab("ear_plate", [(-.094, -.020), (-.080, -.050), (-.050, -.056), (.050, -.040), (.082, -.034), (.086, .036), (-.030, .044), (-.094, .036)], .021, "ash", p, n, down, bevel=.005, top=.94))
    m = frame(n, down)
    for u, v in ((-.076, -.030), (.066, -.022)):
        half.append(bolt(p + m @ V((u, v, .020)), n, .0065))
    # 箱。窓は正面でなく、外へ約 22 度向く。横から見ると、上面、窓、側面の 3 面が見える
    hood = [(866, 262), (885, 236), (950, 201), (1012, 236), (1026, 262), (1004, 346), (975, 352)]
    hn, hx = V((.376, -.927, 0)), V((.927, .376, 0))

    def hooded(name, px, depth, key, lift, **k):
        q = [V((x, (-25 + 26 * (u - 866) / 160) * PX, z)) for u, (x, z) in ((u, F(u, v)) for u, v in px)]
        c = sum(q, V()) / len(q)
        return slab(name, [((v - c).dot(hx), v.z - c.z) for v in q], depth, key, c + hn * lift, hn, hx, **k)

    cx, cz = sum(x for x, _ in hood) / 7, sum(y for _, y in hood) / 7
    inset = lambda k: [(cx + (x - cx) * k, cz + (y - cz) * k) for x, y in hood]
    half.append(hooded("hood", hood, .044, "ash", -.044, bevel=.006, top=.93))
    half.append(hooded("hood_rim", inset(.80), .002, "steel", -.0005, bevel=0))
    half.append(hooded("hood_in", inset(.72), .002, "dark", .0005, bevel=0))
    for k in range(3):
        x, y = 944 - k * 12, 236 + k * 16
        half.append(hooded("hood_led", [(x - 4, y - 3), (x, y - 7), (x + 48 - k * 6, y + 33 - k * 2), (x + 44 - k * 6, y + 38 - k * 2)], .002, "glow", .0020, bevel=0))
    unit, made = half + mirror(half), cup + mirror(cup)
    # 頭頂の帯。耳の間だけに出す
    top = []
    for i in range(10):
        a = math.radians(90 + (i / 9 - .5) * 47)
        q = skull_at(V((math.cos(a), .03, math.sin(a))))
        top.append((q, V((q.x * .9, 0, q.z - 1.20)).normalized()))
    made.append(sweep("top_band", [q + u * .001 for q, u in top], [(-.028, 0), (-.028, .015), (-.022, .022), (.022, .022), (.028, .015), (.028, 0)], "slate", [u for _, u in top]))
    # マイクは左だけ
    arm = [(.414, *S(536, 926)), (.408, *S(508, 962)), (.385, *S(456, 1004)), (.352, *S(396, 1028))]
    a, d = V((.356, *S(402, 1028))), V((-.058, -.062, .002))
    made += [side("mic_mount", [(520, 906), (556, 884), (600, 936), (560, 966)], .030, "dark", C.x + .004, bevel=.004),
             lathe("mic_joint", [(.016, -.014), (.019, -.010), (.019, .014), (.014, .020)], "slate", arm[0], V(arm[1]) - V(arm[0]), 12),
             sweep("mic_arm", curve(arm, 4), circle(.0105, 6), "dark"),
             lathe("mic", [(.012, 0), (.0195, .005), (.0205, .010), (.0205, .058), (.015, .066)], "slate", a, d, 14),
             lathe("mic_led", [(.0208, .015), (.0215, .016), (.0215, .0185), (.0208, .0195)], "amber", a, d, 14)]
    return made, unit


# ---------- バックパック ----------

Q = lambda u, v: ((675 - u) / 2335, (2160 - v) / 2335)  # 背中(5 倍)。(X, Z)
T = lambda x, y: ((x - 1005) * PX, (972 - y) * PX)  # 横の元画像。(Y, Z)


class Lean:
    """横から見た斜めの面。元画像の 2 点を通る。高さから奥行きを出す。"""

    def __init__(self, a, b):
        (y0, z0), (y1, z1) = T(*a), T(*b)
        self.k = (y1 - y0) / (z1 - z0)
        self.c = y0 - self.k * z0

    def __call__(self, z):
        return self.c + self.k * z


def wedge(name, near, far, lo, hi, key, bevel=.006, conv=Q):
    """体側と外側で、輪郭も傾きも違う箱。near と far は同じ数の点。"""
    bm = bmesh.new()
    lower = [bm.verts.new((x, lo(z), z)) for x, z in (conv(*q) for q in near)]
    upper = [bm.verts.new((x, hi(z), z)) for x, z in (conv(*q) for q in far)]
    bm.faces.new(lower)
    bm.faces.new(upper[::-1])
    n = len(near)
    for i in range(n):
        bm.faces.new((lower[i], upper[i], upper[(i + 1) % n], lower[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, profile=.6, affect="EDGES", clamp_overlap=True)
    return obj(name, bm, key, 50, weighted=True)


def straps(trunk):
    """肩ひもと留め具。どの組のバックパックも同じ。"""
    made = []
    for s in (-1, 1):  # 体の表面に沿わせる
        pts = []
        for i in range(36):
            t = 2 * math.pi * i / 36
            if math.sin(t) > .15:  # 肩の上
                goal = V((s * .135, 0, .76))
                far = goal + V((0, math.cos(t), math.sin(t)))
            else:  # 脇の下。横の見本の輪に合わせ、真横から体へ当てる
                goal = V((0, .026 + .158 * math.cos(t), .732 + .144 * math.sin(t)))
                far = goal + V((s * .6, 0, 0))
            hit = trunk.ray_cast(far, (goal - far).normalized())[0]
            pts.append(hit or trunk.find_nearest(goal + V((s * .10, 0, 0)))[0])
        for _ in range(3):  # ならしては体の表面へ戻す
            for _ in range(3):
                pts = [(pts[i - 1] + pts[i] * 2 + pts[(i + 1) % 36]) / 4 for i in range(36)]
            pts = [trunk.find_nearest(p)[0] for p in pts]
        ups = [trunk.find_nearest(p)[1] for p in pts]
        for _ in range(6):
            pts = [(pts[i - 1] + pts[i] * 4 + pts[(i + 1) % 36]) / 6 for i in range(36)]
            ups = [(ups[i - 1] + ups[i] * 2 + ups[(i + 1) % 36]).normalized() for i in range(36)]
        made.append(sweep("strap", [p + u * .003 for p, u in zip(pts, ups)], [(-.024, 0), (-.023, .013), (-.016, .010), (.016, .010), (.023, .013), (.024, 0)], "dark", ups, True))
        # 留め具。横の見本の位置に、いちばん近い点へ付ける
        for x, y, w, h, key in ((956, 657, .030, .012, "ash"), (1080, 684, .030, .014, "ash"), (948, 609, .022, .018, "ash")):
            at = V(T(x, y))
            i = min((i for i in range(36)), key=lambda i: (V((pts[i].y, pts[i].z)) - at).length + (9 if abs(pts[i].x) < .05 else 0))
            side_ = (pts[(i + 1) % 36] - pts[i - 1]).cross(ups[i])
            made.append(slab("clip", octo(w, h, .004), .010, key, pts[i] + ups[i] * .010, ups[i], side_, bevel=.003))
            if y == 609:
                made.append(slab("clip_led", rect(.008, .006), .002, "tube", pts[i] + ups[i] * .0195, ups[i], side_, bevel=0))
    return made


def backpack(trunk):
    inner, back = Lean((1090, 585), (1107, 710)), Lean((1135, 590), (1157, 665))  # 羽の体側と外側
    ridge = Lean((1155, 597), (1176, 662))  # 中央の板の外側

    def on(face, name, px, depth, key, lift=0.0, conv=Q, **k):
        """傾いた面に貼る板。"""
        p = [conv(*q) for q in px]
        cx, cz = center(p)
        n = V((0, 1, -face.k)).normalized()
        return slab(name, [(cx - a, (b - cz) * math.hypot(1, face.k)) for a, b in p], depth, key, V((cx, face(cz), cz)) + n * lift, n, (-1, 0, 0), **k)

    near = [(492, 190), (335, 215), (298, 250), (258, 580), (213, 700), (240, 815), (330, 845), (508, 845)]
    far = [(492, 235), (384, 262), (366, 300), (328, 600), (292, 632), (300, 655), (470, 728), (508, 742)]
    half = [
        wedge("wing", near, far, inner, back, "shell", .006),
        wedge("harness", [(486, 212), (335, 236), (292, 290), (262, 600), (236, 700), (262, 838), (330, 858), (500, 858)], [(486, 212), (335, 236), (292, 290), (262, 600), (236, 700), (262, 838), (330, 858), (500, 858)],
              Lean((1074, 580), (1094, 712)), Lean((1093, 585), (1110, 710)), "dark", .004),
        on(back, "vent", [(414, 322), (492, 296), (496, 522), (404, 468)], .005, "slate", -.001, bevel=.002),
        on(back, "vent_in", [(432, 334), (490, 314), (492, 502), (424, 458)], .002, "dark", .0035, bevel=0),
    ]
    for k in range(3):
        half.append(on(back, "vent_bar", [(438, 352 + k * 44), (446, 340 + k * 44), (490, 372 + k * 44), (490, 394 + k * 44)], .003, "steel", .0050, bevel=0))
    for k in range(2):
        half.append(on(back, "slot", [(350, 560 + k * 34), (358, 552 + k * 34), (440, 592 + k * 34), (434, 602 + k * 34)], .0015, "slate", .0002, bevel=0))
    half.append(slab("tag", rect(.0145, .0070), .0015, "slate", (.112, .2335, .8262), (0, .35, .94), (1, 0, 0), bevel=0))
    # 下の面。噴射口が出る、暗いくぼみ
    low = [V((Q(*q)[0], f(Q(*q)[1]), Q(*q)[1])) for q, f in ((near[5], inner), (near[7], inner), (far[7], back), (far[5], back))]
    m = sum(low, V()) / 4
    n = (low[1] - low[0]).cross(low[3] - low[0]).normalized()
    n = -n if n.z > 0 else n
    ax = (low[1] - low[0]).normalized()
    half.append(slab("jet_bay", [((q - m).dot(ax) * .82, (q - m).dot(n.cross(ax)) * .78) for q in low], .003, "dark", m, n, ax, bevel=0))
    # 横の面。丸い溝と、光る管
    corner = lambda q, face: V((Q(*q)[0], face(Q(*q)[1]), Q(*q)[1]))
    a, b, c, d = corner(near[2], inner), corner(near[3], inner), corner(far[2], back), corner(far[3], back)
    o, n = (a + b + c + d) / 4, ((c + d) - (a + b)).cross((b + d) - (a + c)).normalized()
    n = n if n.x > 0 else -n
    along = V((0, 1, 0)) - n * n.y
    along.normalize()

    def flank(x, y, lift=0.0):
        """横の元画像の点を、羽の横の面へ写す。"""
        q = V((0, *T(x, y)))
        q.x = o.x - (n.y * (q.y - o.y) + n.z * (q.z - o.z)) / n.x
        return q + n * lift

    def capsule(name, rad, depth, key, lift, bevel=0):
        e0, e1 = V((1113, 621)), V((1123, 657))
        axis = (e1 - e0).normalized()
        px = []
        for e, base in ((e1, 0), (e0, math.pi)):
            for i in range(7):
                t = base + math.pi * (i / 6 - .5)
                px.append(e + axis * rad * math.cos(t) + V((-axis.y, axis.x)) * rad * math.sin(t))
        pts = [flank(*q) for q in px]
        m, up = sum(pts, V()) / len(pts), n.cross(along)
        return slab(name, [((q - m).dot(along), (q - m).dot(up)) for q in pts], depth, key, m + n * lift, n, along, bevel=bevel)

    half += [capsule("groove", 17, .0055, "slate", -.001, .003), capsule("groove_in", 11.5, .002, "dark", .0035)]
    path = [flank(1114, 624, -.004), flank(1114.5, 627, .022), flank(1118, 639, .034), flank(1121.5, 651, .022), flank(1122, 654, -.004)]
    half += [sweep("pipe", curve(path, 3), circle(.0095, 7), "tube", [V((0, 1, 0))] * 13)]
    for e in ((1114, 624), (1122, 654)):
        half.append(lathe("pipe_cap", [(.0175, .003), (.0175, .010), (.0140, .015), (.0105, .015)], "slate", flank(*e), n, 12))
    # 噴射口。首、筋の入った筒、太い口金、奥の光
    a, d = V((.138, *T(1133, 685))), V((.24, .43, -.87)).normalized()
    half += [lathe("jet_neck", [(.047, -.022), (.047, .002), (.040, .004)], "dark", a, d, 16),
             lathe("jet", [(.037, .000), (.040, .006), (.040, .034), (.048, .038), (.050, .043), (.050, .072), (.047, .076), (.041, .076), (.036, .050)], "steel", a, d, 18),
             lathe("jet_led", [(.0365, .056), (.020, .048)], "glow", a, d, 16)]
    f = frame(d)
    for k in range(12):
        w = f @ V((math.cos(k * math.pi / 6), math.sin(k * math.pi / 6), 0))
        half.append(slab("jet_rib", rect(.0026, .011), .0022, "dark", a + d * .021 + w * .0390, w, d.cross(w), bevel=0))
    made = half + mirror(half)
    core = [(383, 122), (402, 106), (588, 106), (607, 122), (598, 300), (560, 338), (578, 424), (548, 432), (530, 388), (460, 388), (442, 432), (412, 424), (430, 338), (392, 300)]
    peak = [(418, 176), (430, 164), (560, 164), (572, 176), (564, 300), (544, 338), (556, 408), (544, 416), (526, 384), (464, 384), (446, 416), (434, 408), (446, 338), (426, 300)]
    made += [
        wedge("core_base", [(398, 150), (592, 150), (604, 440), (560, 542), (430, 542), (386, 440)], [(410, 190), (580, 190), (590, 432), (552, 534), (438, 534), (400, 432)], Lean((1090, 580), (1112, 712)), Lean((1141, 600), (1166, 682)), "dark", .006, R),
        wedge("core", core, peak, Lean((1105, 575), (1140, 690)), ridge, "shell", .005, R),
slab("cap", [T(*q) for q in [(1097, 580), (1103, 566), (1110, 566), (1142, 580), (1147, 592), (1120, 594)]], .104, "ash", (-.052, 0, 0), (1, 0, 0), (0, 1, 0), bevel=.006),
        on(Lean((1141, 600), (1166, 682)), "core_led", [(640, 662), (712, 662), (706, 686), (646, 686)], .004, "glow", 0, bevel=0),
        on(Lean((1141, 600), (1166, 682)), "grill", [(604, 784), (752, 784), (748, 880), (610, 880)], .010, "slate", -.004, bevel=.002),
    ]
    for k in range(4):
        made.append(on(Lean((1141, 600), (1166, 682)), "grill_bar", [(618, 798 + k * 20), (738, 798 + k * 20), (738, 808 + k * 20), (618, 808 + k * 20)], .002, "dark", .0055, bevel=0))
    lines = [on(ridge, "core_slit", [(608, 552), (624, 552), (624, 602), (608, 602)], .0025, "glow", 0, bevel=0),
             on(ridge, "panel_line", [(566, 302), (622, 328), (622, 398), (574, 414), (574, 409), (617, 394), (617, 331), (566, 307)], .001, "slate", 0, bevel=0)]
    made += lines + mirror(lines)
    return made + straps(trunk)


# ---------- 尻尾 ----------

TAIL = [V((0, .232, .415)), V((0, .290, .415)), V((-.026, .381, .293)), V((-.086, .460, .193)), V((-.203, .589, .161)), V((-.320, .690, .178))]


def tail():
    """節ごとに分けて返す。0 は付け根、1〜4 は関節から先。"""
    p, Y = TAIL, V((0, 1, 0))
    parts = [[lathe("root", [(.060, -.03), (.074, -.016), (.075, .004), (.069, .013), (.060, .015), (.055, .006)], "slate", p[0], Y, 28),
              lathe("root_in", [(.056, -.01), (.056, .004), (.040, .002)], "dark", p[0], Y, 24),
              lathe("root_core", [(.030, 0), (.028, .040)], "steel", p[0], Y, 14)]]
    for i in range(1, 5):
        a, b = p[i], p[i + 1]
        d, L = (b - a).normalized(), (b - a).length
        hinge = d.cross(V((0, 0, 1))).normalized()
        up = hinge.cross(d)
        r = .0345 - .0018 * i
        g = [lathe("drum", [(r * .82, -.034), (r, -.030), (r, .030), (r * .82, .034)], "slate", a, hinge, 18)]
        for q in (hinge, -hinge):
            g.append(lathe("cap", [(r * .66, .032), (r * .66, .037), (r * .52, .037), (r * .50, .0345), (r * .32, .0345), (r * .30, .038)], "steel", a, q, 14))
        g.append(lathe("core", [(.021, 0), (.021, L * .98 if i < 4 else .09)], "dark", a, d, 10))
        lo, hi = r * .72, L - r * .92
        if i < 4:
            for k in (1, -1):  # 上下 2 枚の白い殻。間に光がのぞく
                shell = [(-.034, .0075), (.034, .0075), (.036, .017), (.024, .035), (-.024, .035), (-.036, .017)]
                g.append(slab("shell", [(u, v * k) for u, v in shell], hi - lo, "shell", a + d * lo, d, hinge, bevel=.0045))
            for q in (hinge, -hinge):
                g.append(slab("led", rect((hi - lo) * .24, .0042), .004, "glow", a + d * (lo + hi) / 2 + q * .0215, q, d, bevel=0))
        else:
            g += [lathe("tip", [(.028, .018), (.037, .028), (.0405, .044), (.0405, .104), (.036, .114), (.034, .118), (.031, .114)], "slate", a, d, 20),
                  lathe("tip_ring", [(.0412, .096), (.0418, .098), (.0418, .102), (.0412, .104)], "steel", a, d, 20),
                  lathe("tip_led", [(.0305, .113), (.026, .122), (.012, .126)], "glow", a, d, 16)]
            for q in (up, hinge, -hinge):
                g.append(slab("tip_bar", rect(.018, .0042), .004, "glow", a + d * .068 + q * .0395, q, d, bevel=0))
        parts.append(g)
    return parts


# ---------- 手首 ----------

def cuff(s):
    """手首にまたがる鞍形の板。向こう側も同じ形。"""
    zc = .778

    def saddle(name, r, t, grow, key):
        rows = [(8, .439, .510), (26, .432, .520), (40, .412, .534), (47, .385, .578), (66, .372, .583), (90, .370, .583)]
        rows += [(180 - a, x0, x1) for a, x0, x1 in rows[-2::-1]]
        bm, up, lo = bmesh.new(), [], []
        for k, (a, x0, x1) in enumerate(rows):
            a = math.radians(a + (-6 if k == 0 else 6 if k == len(rows) - 1 else 0) * (grow > 0))
            x0, x1 = x0 - grow, x1 + grow
            for out, rr, e in ((up, r + t, .004), (lo, r, 0)):
                out.append([bm.verts.new((s * (x0 + e + (x1 - x0 - 2 * e) * j / 3), -rr * math.cos(a), zc + rr * math.sin(a))) for j in range(4)])
        for g in (up, lo):
            for p, q in zip(g, g[1:]):
                for j in range(3):
                    bm.faces.new((p[j], p[j + 1], q[j + 1], q[j]))
        ring = lambda g: g[0] + [x[-1] for x in g[1:]] + g[-1][-2::-1] + [x[0] for x in g[-2:0:-1]]
        p, q = ring(up), ring(lo)
        for i in range(len(p)):
            bm.faces.new((p[i], p[(i + 1) % len(p)], q[(i + 1) % len(p)], q[i]))
        return obj(name, bm, key, 40)

    loop, ups = [], []
    for i in range(28):
        t = 2 * math.pi * i / 28
        u = V((0, math.cos(t), math.sin(t)))
        loop.append(V((s * .474, u.y * .0765, zc + u.z * .0755)))
        ups.append(u)
    made = [sweep("band", loop, [(-.033, 0), (-.033, .009), (-.026, .0105), (.026, .0105), (.033, .009), (.033, 0)], "dark", ups, True),
            saddle("saddle_under", .078, .013, .008, "dark"), saddle("saddle", .090, .012, 0, "shell")]
    for q in (-1, 1):  # 留め金と、板の切れ込み
        for x, y, w, h in ((.474, .772, .036, .004), (.474, .744, .036, .004), (.440, .758, .004, .018), (.508, .758, .004, .018)):
            made.append(slab("buckle", rect(w, h), .007, "steel", (s * x, q * .0855, y), (0, q, 0), (-q, 0, 0), bevel=.0015))
        for x, k in ((.460, 1), (.489, -1)):
            made.append(slab("groove", [(-.0015 + k * .005, -.009), (.0015 + k * .005, -.009), (.0015 - k * .003, .009), (-.0015 - k * .003, .009)], .002, "slate", (s * x, q * .0955, .815), (0, q, .40), (s, 0, 0), bevel=0))
    return made


def holo():
    c, U = V((.503, 0, .864)), V((0, 0, 1))
    ring = lambda r, h=.088: [c + V((r * math.cos(t), r * math.sin(t), h)) for t in (2 * math.pi * i / 32 for i in range(32))]
    up = [U] * 32
    return cuff(1) + [
        lathe("emitter", [(.069, -.012), (.067, .006), (.055, .026), (.049, .029), (.045, .024)], "slate", c, U, 26),
        lathe("emitter_led", [(.0455, .023), (.036, .0265)], "glow", c, U, 24),
        lathe("holo_cone", [(.042, .030), (.095, .086)], "holo", c, U, 32, False),
        lathe("holo_disc", [(.095, .0868), (.004, .0868)], "holo", c, U, 32, False),
        sweep("holo_ring", ring(.097), rect(.0020, .0010), "glow", up, True),
        sweep("holo_mid", ring(.052), rect(.0010, .0008), "glow", up, True),
        sweep("holo_core", ring(.020), rect(.0045, .0008), "glow", up, True),
        slab("emitter_slot", rect(.013, .006), .005, "glow", (.503, -.0640, .872), (0, -1, .35), (1, 0, 0), bevel=.001),
        slab("plate_led", rect(.010, .0035), .003, "glow", (.405, -.050, .868), (0, -.55, 1), (1, 0, 0), bevel=0)]


def blade():
    w = dict(conv=W)
    return cuff(-1) + [
        front("block", [(500, 205), (560, 196), (632, 196), (672, 246), (664, 262), (500, 262)], .056, "slate", .022, bevel=.004, **w),
        front("barrel", [(328, 164), (505, 144), (520, 194), (350, 208)], .050, "slate", .018, bevel=.005, top=.92, **w),
        front("casing", [(500, 146), (520, 138), (684, 129), (770, 214), (764, 224), (690, 240), (632, 192), (506, 190)], .068, "dark", .028, bevel=.006, top=.93, **w),
        front("casing_led", [(668, 166), (686, 160), (718, 198), (712, 208), (700, 208)], .003, "glow", -.0405, bevel=0, **w),
        front("mark", [(568, 230), (612, 228), (612, 246), (568, 248)], .002, "dark", -.034, bevel=0, **w),
        front("blade", [(45, 202), (330, 184), (500, 204), (500, 250), (182, 275), (128, 262)], .012, "edge", .001, bevel=.004, **w),
        front("blade_core", [(122, 204), (330, 196), (496, 210), (496, 236), (188, 246)], .016, "glow", .003, bevel=.002, **w)]


# ---------- 書き出し ----------

def join(objs, name):
    """1 つの部品にまとめる。材質は 1 種類につき 1 つになる。"""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    return o


def shade(o, reach=.22, samples=72):
    """くぼみの陰を、頂点の色として焼き込む。"""
    me, tree = o.data, tree_of(o)
    golden, dirs, value = math.pi * (3 - math.sqrt(5)), [], []
    for i in range(samples):
        z = 1 - 2 * (i + .5) / samples
        r = math.sqrt(1 - z * z)
        dirs.append(V((r * math.cos(golden * i), r * math.sin(golden * i), z)))
    for v in me.vertices:
        hit = total = 0
        for d in dirs:
            w = d.dot(v.normal)
            if w > 0:
                total += w
                h = tree.ray_cast(v.co + v.normal * .006, d, reach)
                hit += w * (1 - h[3] / reach) if h[0] else 0
        value.append(1 - .62 * hit / max(total, 1e-6))
    near = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        near[a].append(b)
        near[b].append(a)
    for _ in range(3):
        value = [(x + sum(value[j] for j in near[i])) / (len(near[i]) + 1) for i, x in enumerate(value)]
    col = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    for i, x in enumerate(value):
        col.data[i].color = (x, x, x, 1)


def export(name, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False, export_extras=True, export_influence_nb=4)


def shift(o, by):
    o.data.transform(Matrix.Translation(-by), shape_keys=True)


def export_gear(gear, no_hand=(), swivel={}):
    """部品ごとに 1 つの GLB にする。原点は、付けるソケット。部品の一覧が組なら、2 つ目は耳の箱、3 つ目は頭の上に浮く物で、別の節になる。"""
    for name, (parts, at) in gear.items():
        units = []
        if isinstance(parts, tuple):
            parts, *more = parts
            for tag, unit in zip(("ear_unit", "float_unit"), more):
                if unit:
                    units.append(join(unit, tag))
                    shift(units[-1], SOCKET[at])
        o = join(parts, name)
        shift(o, SOCKET[at])
        for unit in units:
            unit.parent = o
        if name.startswith("visor"):
            o["occludesFaceDecal"] = True
        if name in no_hand:
            o["replacesHand"] = True
        if name in swivel:
            o["swivel"] = swivel[name]
        export(name, [o] + units)


def export_tail(name, links, joints, floor=None, way={}):
    """関節を原点にした節を、親子でつなぐ。joints は関節 4 つと先端。floor は、節の中心を床から上に保つ高さ。"""
    chain, base = [], SOCKET["socket_tail"]
    for i, g in enumerate(links):
        o = join(g, f"tail_{i:02d}" if i else name)
        at = joints[i - 1] if i else base
        shift(o, at)
        if i:
            o.parent = chain[-1]
            o.location = at - (joints[i - 2] if i > 1 else base)
        chain.append(o)
    if floor:  # 標準の尻尾と長さが違うので、動かす側へ渡す
        tip = joints[4] - joints[3]
        chain[-1]["tip"] = [tip.x, tip.z, -tip.y]
        chain[-1]["floor"] = floor
        for key, value in way.items():
            chain[-1][key] = value
    export(name, chain)


bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs(OUT, exist_ok=True)
if GEAR_SET:
    sys.path.insert(0, HERE)
    import cyber_gear
    cyber_gear.use(globals())
    made, tail_name, (links, joints), floor = cyber_gear.SETS[GEAR_SET](tree_of(body()[0]))
    export_gear(made, cyber_gear.REPLACES_HAND, cyber_gear.SWIVEL)
    export_tail(tail_name, links, joints, floor, cyber_gear.TAIL_WAY.get(tail_name, {}))
    print("EXPORTED")
    sys.stdout.flush()
    os._exit(0)
skull = head()
if EAR_OUT and not FLAP:
    ear_inner(skull)
if KIND != "cat":
    if PAINT_AT:
        paint(skull)
    tip = [nose(skull)] if NOSE_3D else [snout()] if SNOUT else []
    more = ([hood()] if HOOD else []) + ([horns()] if ACCENT else []) + ([locks()] if LOCKS else [])
    for o in [skull] + more:  # ヘッドセットのよけ方を、形ごとに決めておく
        way = "tuck" if TUCK and o.name in ("hood", "locks") else "turn" if TURN and o.name == "mesh_head" else "spin" if TURN and TURN[2] and o.name == "horns" else None
        if way:
            o.vertex_groups.new(name=way).add([v.index for v in o.data.vertices if way == "tuck" or not TURN[2] or v.co.z < high(TURN[2] + 25)], 1, "REPLACE")
    if more:
        skull = join([skull] + more, "mesh_head")
    if FLAP or TUFTS or TURN or TUCK:
        headset_fit(skull)
        skull.vertex_groups.clear()
    if not EAR_UNIT:
        skull["hidesEarUnit"] = True
    if not PRINT_NOSE:
        skull["hidesPrintNose"] = True
    if PAINT_AT:
        skull["paintedFace"] = PAINT_AT  # プリントの線の色を、塗った面に合わせる
    parts = [skull] + tip
    for o in parts:
        shade(o)
        shift(o, NECK)
    ahead = {"socket_face_eyes": V((0, -SHIFT[0], SHIFT[1])) * PX}  # 口元の出た頭では、バイザーを少し前と上へ
    export(f"head_cyber_{KIND}_01", parts + [socket(n, None, SOCKET[n] - NECK + ahead.get(n, V())) for n in RIG["modularSlots"]["head"]["sockets"]])
    with open(f"{OUT}/head_cyber_{KIND}_01.json", "w") as f:  # プリントの板の作り方
        json.dump({"shift": FACE_Y - SHIFT[1] * PX, "squash": MOUTH_H, "drop": MOUTH_DROP, "wide": MOUTH_W}, f)
    print("EXPORTED")
    sys.stdout.flush()
    os._exit(0)
# 口の段差を平らにする変形。プリントの口が「ω」でない表情で使う
skull.shape_key_add(name="Basis")
flat = skull.shape_key_add(name="mouth_flat")
for v, k in zip(skull.data.vertices, flat.data):
    x, y, z = v.co
    if y < -.05 and abs(x) < .13 and .90 < z < 1.12:
        k.co.y -= (relief(x, z, 1) - relief(x, z)) * step(-.05, -.22, y)
trunk, belly = body()
trunk_tree = tree_of(trunk)
gear = {
    "visor_cyber_01": (visor(), "socket_face_eyes"),
    "headset_cyber_01": (headset(), "socket_head_top"),
    "backpack_jet_01": (backpack(trunk_tree), "socket_back"),
    "wrist_holo_01": (holo(), "socket_hand_L"),
    "wrist_blade_01": (blade(), "socket_hand_R"),
}
links = tail()
shade(skull)
shade(trunk)
shift(skull, NECK)
marks = [socket(n, None, SOCKET[n] - NECK) for n in RIG["modularSlots"]["head"]["sockets"]]
export("head_cyber_cat_01", [skull] + marks)
for m in marks:
    bpy.data.objects.remove(m)
arm = armature()
for o in (trunk, belly):
    weigh(o)
    o.parent = arm
    o.modifiers.new("armature", "ARMATURE").object = arm
marks = [socket(n, arm) for n in RIG["modularSlots"]["body"]["sockets"]]
export("body_cyber_cat_01", [arm, trunk, belly] + marks)
export_gear(gear)
export_tail("tail_mech_01", links, TAIL[1:])
print("EXPORTED")
