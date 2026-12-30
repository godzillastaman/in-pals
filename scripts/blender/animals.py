# 動物の頭、顔、アクセサリー。pal.py の末尾から読み込む(mat、from_bm、ball、tube、bake_shade などは pal.py のもの)
# 座標は pal.py と同じで、首の付け根は z=0.87、-Y が正面。書き出す直前に、付ける位置を原点へ移す
from mathutils import noise
from mathutils.geometry import delaunay_2d_cdt

C = Vector((0, 0, 1.22))
R, E = (0.47, 0.40, 0.38), 2.3
EYE_X, EYE_Z = 0.19, 1.21
TOP_AT = Vector((0, 0, C.z + R[2]))
NECK = Vector((0, 0, 0.87))
MUZZLE_Z, MUZZLE = 1.065, (0.175, 0.09, 0.118)


# ---------- 形を作る道具 ----------

def surface_point(d):
    n = Vector(d).normalized()
    k = sum(abs(c) ** E for c in n) ** (-1 / E)
    return Vector((n.x * k * R[0], n.y * k * R[1], n.z * k * R[2])) + C


def blob(name, shapes, material, parent, smooth=12, tris=14000, superhead=False, voxel=0.008, shade=True):
    """重ねた形を 1 枚の面に溶かし合わせる。耳と頭の境目がなくなる。"""
    bm = bmesh.new()
    if superhead:
        part = bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=72, radius=1)
        for v in part["verts"]:
            v.co = surface_point(v.co)
    for balls in shapes:
        add_hull(bm, balls)
    o = from_bm(name, bm, None, parent)
    r = o.modifiers.new("remesh", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("smooth", "SMOOTH")
    s.factor, s.iterations = 0.65, smooth
    apply_modifiers(o)
    d = o.modifiers.new("decimate", "DECIMATE")
    d.ratio = min(1, tris / (len(o.data.polygons) * 2))
    apply_modifiers(o)
    o.data.materials.clear()
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    if shade:
        bake_shade(o, 96)
    return o


def surface(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])


# ---------- 曲面に沿う絵 ----------

def inside(p, poly):
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def decal(name, poly, material, trees, lift, parent, origin=(0, 0, 0), step=0.011):
    """正面から見た多角形(x, z)を、頭の曲面の少し手前に貼る。"""
    pts = [Vector(p) for p in poly]
    n = len(pts)
    xs, zs = [p.x for p in pts], [p.y for p in pts]
    x = min(xs) + step / 2
    while x < max(xs):
        z = min(zs) + step / 2
        while z < max(zs):
            if inside((x, z), [tuple(p) for p in poly]) and min((Vector((x, z)) - p).length for p in pts) > step * 0.45:
                pts.append(Vector((x, z)))
            z += step
        x += step
    verts, _, faces, *_ = delaunay_2d_cdt(pts, [], [list(range(n))], 1, 1e-7)
    bm = bmesh.new()
    made = []
    for v in verts:
        ys = [h[0].y for h in (t.ray_cast(Vector((v.x, -3, v.y)), Vector((0, 1, 0))) for t in trees) if h[0]]
        made.append(bm.verts.new(Vector((v.x, (min(ys) if ys else -0.3) - lift, v.y)) - Vector(origin)))
    for f in faces:
        ring = [made[i] for i in f]
        a, b, c = (ring[0].co, ring[1].co, ring[2].co)
        if (b - a).cross(c - a).y > 0:
            ring.reverse()
        bm.faces.new(ring)
    return from_bm(name, bm, material, parent, origin)


def spline(points, count=10):
    """点を通るなめらかな線(Catmull-Rom)。"""
    p = [Vector(points[0])] + [Vector(q) for q in points] + [Vector(points[-1])]
    out = []
    for i in range(1, len(p) - 2):
        for k in range(count):
            t = k / count
            a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


def stroke(points, widths):
    """太さが変わる線を、多角形にする。両端は丸める。"""
    line = spline(points)
    left, right = [], []
    for i, p in enumerate(line):
        t = i / (len(line) - 1) * (len(widths) - 1)
        j = min(int(t), len(widths) - 2)
        w = (widths[j] + (widths[j + 1] - widths[j]) * (t - j)) / 2
        d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        side = Vector((-d.y, d.x)) * w
        left.append(p + side)
        right.append(p - side)

    def cap(at, start, w):
        a0 = math.atan2(start.y, start.x)
        return [at + Vector((math.cos(a0 - math.pi * k / 5), math.sin(a0 - math.pi * k / 5))) * w / 2 for k in range(1, 5)]

    out = left + cap(line[-1], left[-1] - line[-1], widths[-1]) + right[::-1] + cap(line[0], right[0] - line[0], widths[0])
    return [tuple(q) for q in out]


def oval(cx, cz, rx, rz, n=40, start=0.0, end=2 * math.pi):
    return [(cx + rx * math.cos(start + (end - start) * i / n), cz + rz * math.sin(start + (end - start) * i / n)) for i in range(n if end - start >= 6.28 else n + 1)]


def clip(poly, window):
    """多角形を、凸の多角形(反時計回り)の内側だけにする。"""
    out = poly
    for a, b in zip(window, window[1:] + window[:1]):
        src, out = out, []
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for p, q in zip(src, src[1:] + src[:1]):
            sp, sq = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if sp * sq < 0:
                t = sp / (sp - sq)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


# ---------- 顔 ----------

def paints():
    return {
        "white": mat("mat_white", "#fdfbff", 0.6, 0.25),
        "ink": mat("mat_ink", "#241429", 0.35),
        "iris": mat("mat_iris", "#5a3350", 0.35),
        "glint": mat("mat_glint", "#ffffff", 0.5, 1.0),
        "shade": mat("mat_shade", "#b39ad8", 0.8),
        "mouth": mat("mat_mouth", "#5c2038", 0.7),
        "tongue": mat("mat_tongue", "#ff8f98", 0.7),
        "blush": mat("mat_blush", "#ff7d8f", 0.6),
    }


def reference_head():
    """絵を沿わせる先。書き出さない。"""
    head = blob("ref_head", [], skin(), None, superhead=True, shade=False)
    y = face_y(surface(head), 0, MUZZLE_Z) + 0.02
    muzzle = blob("ref_muzzle", [[((0, y, MUZZLE_Z), MUZZLE)]], primary(), None, smooth=4, tris=2500, shade=False)
    return head, muzzle


def face(name, kind):
    head, muzzle = reference_head()
    skull, snout = [surface(head)], [surface(head), surface(muzzle)]
    for o in (head, muzzle):
        bpy.data.objects.remove(o)
    p = paints()
    root = link(name, None)
    groups = {g: link(g, None, root) for g in ("eyes_open", "eyes_closed", "eyes_happy")}
    for side, tag in ((-1, "L"), (1, "R")):
        cx = side * EYE_X
        at = lambda pts: [(cx + side * u, EYE_Z + v) for u, v in pts]  # u は外向き
        # 左右を反転すると向きが逆になるので、反時計回りにそろえる
        ccw = lambda pts: pts if side > 0 else pts[::-1]
        shape = lambda pts: ccw(at(pts))
        line = lambda pts, w: stroke(at(pts), w)
        holder = link(f"eye_{tag}", None, groups["eyes_open"], (cx, face_y(skull[0], cx, EYE_Z), EYE_Z))
        opened = groups["eyes_open"]

        def put(label, poly, color, lift, parent=opened, origin=(0, 0, 0)):
            decal(f"{label}_{tag}", poly, p[color], skull, lift, parent, origin)

        def eyeball(white, iris, pupil, glints):
            put("sclera", white, "white", 0.005)
            origin = tuple(holder.location)
            for label, (u, v, rx, rz), color, lift in (("iris", iris, "iris", 0.009), ("pupil", pupil, "ink", 0.012)):
                put(label, clip(oval(cx + side * u, EYE_Z + v, rx, rz), white), color, lift, holder, origin)
            for i, (u, v, r) in enumerate(glints):
                put(f"glint{i}", oval(cx + side * u, EYE_Z + v, r, r, 16), "glint", 0.015, holder, origin)

        brow_z = 0.125
        if kind == "cute":
            white = shape(oval(0, 0, 0.078, 0.084))
            eyeball(white, (-0.004, -0.004, 0.064, 0.072), (-0.004, -0.004, 0.042, 0.05), [(0.018, 0.028, 0.022), (-0.022, -0.03, 0.01)])
            put("lash", line([(-0.08, 0.018), (-0.042, 0.074), (0.012, 0.09), (0.062, 0.062), (0.092, 0.012)], [0.008, 0.02, 0.026, 0.024, 0.01]), "ink", 0.019)
            put("flick1", line([(0.062, 0.064), (0.092, 0.082), (0.118, 0.084)], [0.016, 0.009, 0.002]), "ink", 0.019)
            put("flick2", line([(0.08, 0.035), (0.108, 0.043), (0.126, 0.036)], [0.014, 0.008, 0.002]), "ink", 0.019)
            decal(f"brow_{tag}", line([(-0.045, brow_z + 0.012), (0.005, brow_z + 0.03), (0.055, brow_z + 0.016)], [0.008, 0.016, 0.006]), p["ink"], skull, 0.006, root)
        elif kind == "cool":
            white = shape([(-0.088, -0.012), (-0.06, -0.03), (-0.02, -0.042), (0.03, -0.038), (0.07, -0.015), (0.095, 0.045), (0.05, 0.035), (-0.02, 0.012)])
            eyeball(white, (-0.008, -0.004, 0.038, 0.046), (-0.008, -0.004, 0.024, 0.03), [(0.006, 0.006, 0.011)])
            put("lash", line([(-0.095, -0.014), (-0.02, 0.016), (0.055, 0.042), (0.11, 0.058)], [0.008, 0.022, 0.028, 0.004]), "ink", 0.019)
            decal(f"brow_{tag}", line([(-0.075, 0.062), (0.0, 0.11), (0.095, 0.135)], [0.028, 0.022, 0.004]), p["ink"], skull, 0.006, root)
        elif kind == "lazy":
            white = shape([(-0.075, 0.004)] + oval(0, 0.004, 0.075, 0.056, 24, math.pi, 2 * math.pi) + [(0.075, 0.004)])
            eyeball(white, (-0.006, -0.016, 0.034, 0.038), (-0.006, -0.016, 0.022, 0.025), [(0.008, -0.01, 0.009)])
            put("lid", shape(oval(0, 0.006, 0.082, 0.056, 32, 0, math.pi)), "shade", 0.017)
            put("lidline", line([(-0.082, 0.004), (0, 0.01), (0.084, -0.002)], [0.01, 0.019, 0.01]), "ink", 0.02)
            decal(f"brow_{tag}", line([(-0.05, 0.128), (0.0, 0.118), (0.052, 0.092)], [0.022, 0.018, 0.008]), p["ink"], skull, 0.006, root)
        elif kind == "jock":
            white = shape(oval(0, 0, 0.072, 0.074))
            eyeball(white, (-0.01, -0.004, 0.038, 0.042), (-0.01, -0.004, 0.028, 0.031), [(0.004, 0.012, 0.012)])
            for half, a0 in (("up", 0), ("down", math.pi)):
                put(f"ring_{half}", stroke(at(oval(0, 0, 0.075, 0.077, 8, a0, a0 + math.pi)), [0.012, 0.016, 0.012]), "ink", 0.019)
            decal(f"brow_{tag}", line([(-0.07, 0.075), (0.02, 0.12), (0.095, 0.155)], [0.04, 0.042, 0.034]), p["ink"], skull, 0.006, root)
        else:  # mature
            white = shape([(-0.082, 0.0), (-0.055, -0.028), (-0.01, -0.044), (0.04, -0.034), (0.085, 0.012), (0.04, 0.014), (-0.03, 0.012)])
            eyeball(white, (-0.008, -0.012, 0.036, 0.04), (-0.008, -0.012, 0.024, 0.027), [(0.008, -0.004, 0.009)])
            put("lid", shape([(-0.084, 0.006), (0.088, 0.016), (0.06, 0.045), (0.015, 0.058), (-0.04, 0.048)]), "shade", 0.017)
            put("lash", line([(-0.09, -0.002), (-0.03, 0.016), (0.04, 0.018), (0.09, 0.016), (0.122, 0.038)], [0.008, 0.018, 0.022, 0.018, 0.002]), "ink", 0.02)
            put("flick", line([(0.078, 0.006), (0.102, 0.004), (0.116, 0.008)], [0.012, 0.007, 0.002]), "ink", 0.02)
            decal(f"brow_{tag}", line([(-0.07, 0.105), (0.01, 0.138), (0.095, 0.118)], [0.018, 0.014, 0.003]), p["ink"], skull, 0.006, root)

        decal(f"closed_{tag}", line([(-0.065, -0.004), (0, -0.028), (0.068, 0.002)], [0.01, 0.02, 0.01]), p["ink"], skull, 0.008, groups["eyes_closed"])
        decal(f"happy_{tag}", line([(-0.062, -0.024), (0, 0.028), (0.062, -0.024)], [0.012, 0.024, 0.012]), p["ink"], skull, 0.008, groups["eyes_happy"])
        if kind == "cute":
            decal(f"cheek_{tag}", oval(side * 0.305, 1.108, 0.05, 0.03), p["blush"], skull, 0.006, root)

    def draw(label, poly, color, lift=0.006):
        decal(label, poly, p[color], snout, lift, root, step=0.008)

    def seam(points, widths=(0.009, 0.013, 0.009)):
        draw(f"mouth{len(bpy.data.objects)}", stroke(points, list(widths)), "ink", 0.008)

    seam([(0, 1.102), (0, 1.064)], (0.008, 0.008))
    if kind == "cute":
        for s in (-1, 1):
            seam([(0, 1.064), (s * 0.028, 1.038), (s * 0.052, 1.045), (s * 0.066, 1.066)])
    elif kind == "cool":
        seam([(-0.062, 1.032), (-0.02, 1.024), (0.03, 1.032), (0.068, 1.062)], (0.006, 0.016, 0.009))
    elif kind == "lazy":
        draw("mouth_open", oval(0, 1.022, 0.033, 0.029), "mouth")
        draw("tongue", clip(oval(0, 1.0, 0.026, 0.022), oval(0, 1.022, 0.033, 0.029)), "tongue", 0.009)
    elif kind == "jock":
        opening = [(-0.078, 1.064), (-0.066, 1.025), (-0.036, 0.997), (0, 0.988), (0.036, 0.997), (0.066, 1.025), (0.078, 1.064), (0.036, 1.052), (0, 1.056), (-0.036, 1.052)]
        draw("mouth_open", opening, "mouth")
        draw("tongue", oval(0, 1.012, 0.042, 0.022), "tongue", 0.009)
        seam(opening[:7], (0.006, 0.011, 0.006))
        seam(opening[6:] + opening[:1], (0.006, 0.01, 0.006))
    else:
        seam([(-0.052, 1.05), (-0.02, 1.032), (0.022, 1.032), (0.055, 1.054)], (0.006, 0.014, 0.008))
    finish(root, NECK)


# ---------- 書き出し ----------

def finish(root, origin):
    """root の子を一番上に出して、origin を原点にする。"""
    bpy.context.view_layer.update()
    name = root.name
    for o in list(root.children):
        world = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = world
    bpy.data.objects.remove(root)
    bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if not o.parent:
            o.location -= origin
    export(name)


# ---------- 頭 ----------

def animal(name, ears, inner=(), loose=()):
    """顔の絵は別の部品。頭は、耳、口まわり、鼻まで。"""
    root = link(name, None)
    head = blob("head", ears, skin(), root, superhead=True)
    tree = surface(head)
    for i, shapes in enumerate(loose):
        blob(f"ear_{i}", shapes, skin(), root, tris=3000)
    for i, balls in enumerate(inner):
        placed = [((x, face_y(tree, x, z) + 0.012, z), radii) for (x, z), radii in balls]
        blob(f"inner_{i}", [placed], primary(), root, smooth=4, tris=900)
    my = face_y(tree, 0, MUZZLE_Z) + 0.02
    mz = blob("muzzle", [[((0, my, MUZZLE_Z), MUZZLE)]], primary(), root, smooth=4, tris=2500)
    ball("nose", (0.05, 0.03, 0.033), mat("mat_fixed", "#2a1f33", 0.14), (0, face_y(surface(mz), 0, 1.125) - 0.008, 1.125), root, 24)
    link("socket_head_top", None, root, TOP_AT)
    link("socket_face_eyes", None, root, (0, face_y(tree, 0, EYE_Z) - 0.06, EYE_Z))
    link("socket_face", None, root, NECK)
    finish(root, NECK)


def bear():
    ears = [[((s * 0.32, 0.0, 1.55), (0.145, 0.095, 0.145))] for s in (-1, 1)]
    animal("head_bear_01", ears, [[((s * 0.33, 1.575), (0.078, 0.035, 0.078))] for s in (-1, 1)])


def cat():
    ears = [[((s * 0.26, 0.0, 1.47), (0.16, 0.1, 0.11)), ((s * 0.37, 0.0, 1.78), (0.028,) * 3)] for s in (-1, 1)]
    animal("head_cat_01", ears, [[((s * 0.3, 1.56), (0.07, 0.03, 0.055)), ((s * 0.355, 1.69), (0.014,) * 3)] for s in (-1, 1)])


def dog():
    loose = []
    for s in (-1, 1):
        top = ((s * 0.3, 0.02, 1.53), (0.095, 0.08, 0.08))
        bend = ((s * 0.47, 0.01, 1.42), (0.09, 0.085, 0.1))
        tip = ((s * 0.495, -0.01, 1.08), (0.082, 0.07, 0.11))
        loose.append([[top, bend], [bend, tip]])
    animal("head_dog_01", [], loose=loose)


# ---------- アクセサリー ----------

def lock(name, path, root, material, out=0.012):
    """頭の表面を伝う毛の束。path は (中心からの方向, 太さ)。"""
    balls = []
    for d, r in path:
        p = surface_point(d)
        balls.append((p + (p - C).normalized() * out, (r, r * 0.62, r)))
    pairs = [[a, b] for a, b in zip(balls, balls[1:])]
    blob(name, pairs, material, root, smooth=5, tris=1100, voxel=0.006, shade=False)


def hair():
    return mat("mat_hair", "#c4abf2", 0.7)


def front(x, up, back=1.0):
    return (x, -back, up)


def bangs():
    root = link("bangs_01", None)
    m = hair()
    for i, path in enumerate((
        [(front(0.1, 1.9), 0.09), (front(-0.3, 1.1), 0.085), (front(-0.62, 0.62), 0.02)],
        [(front(0.16, 1.9), 0.095), (front(-0.08, 1.05), 0.09), (front(-0.34, 0.46), 0.018)],
        [(front(0.22, 1.9), 0.095), (front(0.14, 1.05), 0.088), (front(-0.04, 0.44), 0.018)],
        [(front(0.26, 1.9), 0.09), (front(0.38, 1.05), 0.08), (front(0.28, 0.5), 0.016)],
        [(front(0.3, 1.9), 0.08), (front(0.6, 1.05), 0.068), (front(0.62, 0.6), 0.014)],
    )):
        lock(f"lock_{i}", path, root, m)
    star = mat("mat_star", "#ffd23f", 0.3)
    at = surface_point(front(0.52, 0.85))
    n = (at - C).normalized()
    y = at.y - 0.085
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5 + 0.2
        r = 0.085 if i % 2 == 0 else 0.042
        pts.append((at.x + r * math.cos(a), at.z + r * math.sin(a)))
    plate("star", pts, star, root, y, 0.035)
    finish(root, TOP_AT)


def plate(name, outline, material, parent, y, depth):
    """正面向きの板。角は丸める。"""
    bm = bmesh.new()
    ring = [bm.verts.new((x, y, z)) for x, z in outline]
    f = bm.faces.new(ring)
    out = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in out["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y += depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(name, bm, material, parent)
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments = 0.01, 3
    apply_modifiers(o)
    return o


def ribbon():
    root = link("ribbon_01", None)
    m = hair()
    for i, path in enumerate((
        [(front(-0.32, 1.9), 0.09), (front(-0.72, 0.95), 0.085), (front(-1.25, 0.3, 0.85), 0.022)],
        [(front(-0.3, 1.9), 0.095), (front(-0.34, 1.0), 0.095), (front(-0.78, 0.5), 0.02)],
        [(front(-0.3, 1.8), 0.09), (front(0.16, 1.0), 0.1), (front(0.72, 0.56), 0.05)],
        [(front(-0.2, 2.0), 0.09), (front(0.45, 1.2), 0.095), (front(0.95, 0.66), 0.055), (front(1.15, 0.12, 0.85), 0.018)],
        [(front(0.0, 2.4), 0.09), (front(0.75, 1.45), 0.085), (front(1.25, 0.6, 0.8), 0.02)],
    )):
        lock(f"lock_{i}", path, root, m)
    red = mat("mat_ribbon", "#ff5a66", 0.4)
    at = surface_point(front(0.8, 0.72))
    c = at + Vector((0.0, -0.105, 0.0))
    for s in (-1, 1):
        blob(f"loop_{s}", [[(c, (0.022,) * 3), (c + Vector((s * 0.09, 0, 0.038)), (0.028, 0.026, 0.035)), (c + Vector((s * 0.09, 0, -0.032)), (0.028, 0.026, 0.03))]],
             red, root, smooth=3, tris=700, voxel=0.005, shade=False)
    ball("knot", (0.033, 0.032, 0.035), red, tuple(c + Vector((0, -0.012, 0))), root, 20)
    finish(root, TOP_AT)


def beanie():
    root = link("beanie_01", None)
    wool = mat("mat_wool", "#f7ab45", 0.95)

    def knit(name, rows, radius, z_of, ribs, depth):
        """縦のうねと、斜めの編み目を形で作る。"""
        seg = 168
        bm = bmesh.new()
        rings = []
        for k in range(rows + 1):
            t = k / rows
            ring = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                wave = abs(math.sin(a * ribs / 2))
                chevron = math.sin(t * 46 + abs(math.sin(a * ribs / 2)) * 3.0)
                r = radius(t) * (1 + depth * wave + 0.016 * chevron * (t < 0.97))
                ring.append(bm.verts.new((r * math.cos(a), r * 0.94 * math.sin(a), z_of(t))))
            rings.append(ring)
        for lower, upper in zip(rings, rings[1:]):
            for i in range(seg):
                j = (i + 1) % seg
                bm.faces.new((lower[i], lower[j], upper[j], upper[i]))
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        from_bm(name, bm, wool, root)

    base = TOP_AT.z - 0.05
    knit("dome", 30, lambda t: 0.205 * max(math.cos(t * math.pi / 2), 0.04) ** 0.62, lambda t: base + 0.06 + 0.19 * math.sin(t * math.pi / 2), 26, 0.05)
    knit("band", 10, lambda t: 0.215 + 0.022 * math.sin(t * math.pi), lambda t: base + 0.085 * t, 40, 0.06)
    finish(root, TOP_AT)


def headphones():
    root = link("headphones_01", None)
    cream = mat("mat_cream", "#f6efe2", 0.35)
    teal = mat("mat_teal", "#8fd6cc", 0.55)
    arc = [(-0.525, -0.08, 1.3), (-0.45, -0.11, 1.55), (-0.26, -0.13, 1.68), (0, -0.13, 1.71), (0.26, -0.13, 1.68), (0.45, -0.11, 1.55), (0.525, -0.08, 1.3)]
    tube("band", arc, [0.028] * len(arc), cream, root, res=8)
    pad = [(x * 0.95, y, z - 0.032) for x, y, z in arc[1:-1]]
    tube("band_pad", pad, [0.008, 0.022, 0.024, 0.022, 0.008], teal, root, res=8)
    for s in (-1, 1):
        ball(f"cup_{s}", (0.062, 0.115, 0.135), cream, (s * 0.54, -0.07, 1.23), root, 32)
        ball(f"cushion_{s}", (0.05, 0.125, 0.145), teal, (s * 0.495, -0.07, 1.23), root, 32)
    finish(root, TOP_AT)


def glasses():
    head, muzzle = reference_head()
    y_eye = face_y(surface(head), 0, EYE_Z) - 0.06
    for o in (head, muzzle):
        bpy.data.objects.remove(o)
    root = link("glasses_01", None)
    shell = mat("mat_shell", "#c9822f", 0.18)
    y = -0.488
    made = []
    for s in (-1, 1):
        pts = [(s * 0.198 + 0.112 * math.cos(a), y + 0.03 * max(0, s * math.cos(a)) ** 2, 1.205 + 0.108 * math.sin(a)) for a in (2 * math.pi * i / 40 for i in range(40))]
        made.append(tube(f"rim_{s}", pts, [0.021] * 40, shell, root, closed=True, res=10))
        arm = [(s * 0.308, y + 0.025, 1.225), (s * 0.43, -0.33, 1.235), (s * 0.485, -0.14, 1.235), (s * 0.48, 0.02, 1.21)]
        made.append(tube(f"arm_{s}", arm, [0.018, 0.016, 0.014, 0.012], shell, root))
    made.append(tube("bridge", [(-0.09, y, 1.24), (0, y - 0.02, 1.268), (0.09, y, 1.24)], [0.016] * 3, shell, root))
    # べっこう柄を、頂点の色で付ける
    bpy.context.view_layer.update()
    for o in made:
        col = o.data.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        for i, v in enumerate(o.data.vertices):
            n = noise.noise((o.matrix_world @ v.co) * 26)
            k = 0.16 if n > 0.08 else 1.0
            col.data[i].color = (k, k * 0.8, k * 0.8, 1) if k < 1 else (1, 1, 1, 1)
    finish(root, Vector((0, y_eye, EYE_Z)))


for build_part in (bear, cat, dog, bangs, ribbon, beanie, headphones, glasses):
    fresh()
    build_part()
for kind in ("cute", "cool", "lazy", "jock", "mature"):
    fresh()
    face(f"face_{kind}_01", kind)
