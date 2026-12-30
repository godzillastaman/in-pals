"""素体 pal_01 と、その表面から切り出す服や帽子を作る。

blender --background --python scripts/blender/pal.py -- <出力先フォルダー>
座標は Blender の Z が上、-Y が正面。
"""

import math
import random
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

OUT = sys.argv[sys.argv.index("--") + 1]
HEAD_C, HEAD_R, HEAD_E = Vector((0, 0, 1.22)), (0.48, 0.41, 0.39), 2.6
TOP = (0, 0, HEAD_C.z + HEAD_R[2])
FACE_Z = 1.19

# (名前, 親, 始点, 終点)。+X がキャラの左
BONES = [
    ("hips", None, (0, 0, 0.47), (0, 0, 0.56)),
    ("spine", "hips", (0, 0, 0.56), (0, 0, 0.66)),
    ("chest", "spine", (0, 0, 0.66), (0, 0, 0.79)),
    ("neck", "chest", (0, 0, 0.79), (0, 0, 0.87)),
    ("head", "neck", (0, 0, 0.87), (0, 0, 1.61)),
]
for side, x in (("left", 1), ("right", -1)):
    BONES += [
        (f"{side}UpperArm", "chest", (x * 0.165, 0, 0.73), (x * 0.29, 0, 0.6)),
        (f"{side}LowerArm", f"{side}UpperArm", (x * 0.29, 0, 0.6), (x * 0.385, -0.01, 0.48)),
        (f"{side}Hand", f"{side}LowerArm", (x * 0.385, -0.01, 0.48), (x * 0.45, -0.015, 0.4)),
        (f"{side}UpperLeg", "hips", (x * 0.1, 0, 0.46), (x * 0.115, 0, 0.29)),
        (f"{side}LowerLeg", f"{side}UpperLeg", (x * 0.115, 0, 0.29), (x * 0.125, 0, 0.13)),
        (f"{side}Foot", f"{side}LowerLeg", (x * 0.125, 0, 0.13), (x * 0.13, -0.11, 0.05)),
    ]


def srgb(h):
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(h[i : i + 2], 16) / 255) for i in (1, 3, 5)) + (1.0,)


def mat(name, color, rough=0.8, glow=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = srgb(color)
    bsdf.inputs["Roughness"].default_value = rough
    if glow:
        bsdf.inputs["Emission Color"].default_value = srgb(color)
        bsdf.inputs["Emission Strength"].default_value = glow
    return m


skin = lambda: mat("mat_skin", "#ffb59a", 0.65)
primary = lambda: mat("mat_primary", "#4f6df5", 0.95)
accent = lambda: mat("mat_accent", "#ffc233", 0.25)


def link(name, data, parent=None, pos=(0, 0, 0)):
    """pos はワールド座標。"""
    o = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(o)
    origin = Vector((0, 0, 0))
    p = parent
    while p:
        origin += p.location
        p = p.parent
    o.parent = parent
    o.location = Vector(pos) - origin
    return o


def from_bm(name, bm, material, parent=None, pos=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if material:
        me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    return link(name, me, parent, pos)


def apply_modifiers(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me


def add_ball(bm, center, radii, seg=40):
    part = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    for v in part["verts"]:
        v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2])) + Vector(center)


def add_hull(bm, balls):
    """いくつかの楕円体を包む、1 つの滑らかな閉じた形を足す。"""
    tmp = bmesh.new()
    for center, radii in balls:
        add_ball(tmp, center, radii, 48)
    out = bmesh.ops.convex_hull(tmp, input=tmp.verts[:])
    unused = {e for e in out["geom_interior"] + out["geom_unused"] if isinstance(e, bmesh.types.BMVert) and e.is_valid}
    bmesh.ops.delete(tmp, geom=list(unused), context="VERTS")
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    tmp.verts.index_update()
    verts = [bm.verts.new(v.co) for v in tmp.verts]
    for f in tmp.faces:
        bm.faces.new([verts[v.index] for v in f.verts])
    tmp.free()


def body_mesh():
    """重ねた形を 1 枚の面に溶かし合わせて、継ぎ目のない素体にする。"""
    bm = bmesh.new()
    # 頭は、球と箱の中間の形
    part = bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=72, radius=1)
    for v in part["verts"]:
        n = v.co.normalized()
        k = sum(abs(c) ** HEAD_E for c in n) ** (-1 / HEAD_E)
        v.co = Vector((n.x * k * HEAD_R[0], n.y * k * HEAD_R[1], n.z * k * HEAD_R[2])) + HEAD_C
    # 胴はくびれのない卵形。首は短く、股は分ける
    add_hull(bm, [((0, 0, 0.69), (0.18, 0.145, 0.14)), ((0, 0, 0.52), (0.19, 0.15, 0.12))])
    add_hull(bm, [((0, 0, 0.76), (0.1,) * 3), ((0, 0, 0.9), (0.1,) * 3)])
    for s in (-1, 1):
        # 腕と脚は、関節で曲げられるように上下に分けて作る
        add_hull(bm, [((s * 0.165, 0, 0.725), (0.087,) * 3), ((s * 0.29, 0, 0.6), (0.082,) * 3)])
        add_hull(bm, [((s * 0.29, 0, 0.6), (0.082,) * 3), ((s * 0.385, -0.01, 0.48), (0.08,) * 3)])
        add_hull(bm, [((s * 0.42, -0.013, 0.435), (0.1, 0.095, 0.102))])
        add_hull(bm, [((s * 0.1, 0, 0.45), (0.11,) * 3), ((s * 0.115, 0, 0.29), (0.102,) * 3)])
        add_hull(bm, [((s * 0.115, 0, 0.29), (0.102,) * 3), ((s * 0.125, 0, 0.14), (0.1,) * 3)])
        add_hull(bm, [((s * 0.127, -0.01, 0.095), (0.108, 0.115, 0.093)), ((s * 0.134, -0.095, 0.074), (0.11, 0.11, 0.072))])
    o = from_bm("body", bm, None)
    r = o.modifiers.new("remesh", "REMESH")
    r.mode, r.voxel_size = "VOXEL", 0.008
    s = o.modifiers.new("smooth", "SMOOTH")
    s.factor, s.iterations = 0.65, 40
    apply_modifiers(o)
    d = o.modifiers.new("decimate", "DECIMATE")
    d.ratio = min(1, 36000 / (len(o.data.polygons) * 2))
    apply_modifiers(o)
    o.data.materials.clear()
    o.data.materials.append(skin())
    for p in o.data.polygons:
        p.use_smooth = True
    weigh(o)
    return o


def weigh(o):
    """頂点ごとに、近い骨ほど重くなるウェイトを付ける。頭は頭の骨だけに固定する。"""
    segs = [(n, Vector(a), Vector(b)) for n, _, a, b in BONES if n != "head"]
    groups = {n: o.vertex_groups.new(name=n) for n, *_ in BONES}
    for v in o.data.vertices:
        co = v.co
        if co.z > 0.89:
            groups["head"].add([v.index], 1, "REPLACE")
            continue
        near = []
        for n, a, b in segs:
            # 左右の手足が、反対側の面を引っぱらないようにする
            if (n.startswith("left") and co.x < 0) or (n.startswith("right") and co.x > 0):
                continue
            t = max(0, min(1, (co - a).dot(b - a) / (b - a).length_squared))
            near.append(((co - a.lerp(b, t)).length + 0.012, n))
        near.sort()
        w = [(d ** -6, n) for d, n in near[:3]]
        total = sum(x for x, _ in w)
        for x, n in w:
            if x / total > 0.01:
                groups[n].add([v.index], x / total, "REPLACE")


def armature(root):
    arm = link("Humanoid", bpy.data.armatures.new("Humanoid"), root)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, parent, a, b in BONES:
        e = arm.data.edit_bones.new(name)
        e.head, e.tail = a, b
        if parent:
            e.parent = arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def skin_to(o, arm):
    o.parent = arm
    o.modifiers.new("armature", "ARMATURE").object = arm


def copy_weights(o, body, offset=Vector((0, 0, 0))):
    """部品の各頂点に、いちばん近い素体の頂点のウェイトを写す。後から作る部品も同じ方法で付く。"""
    kd = KDTree(len(body.data.vertices))
    for v in body.data.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    names = [g.name for g in body.vertex_groups]
    o.vertex_groups.clear()
    groups = [o.vertex_groups.new(name=n) for n in names]
    for v in o.data.vertices:
        _, i, _ = kd.find(o.matrix_basis @ v.co + offset)
        for g in body.data.vertices[i].groups:
            groups[g.group].add([v.index], g.weight, "REPLACE")


def to_bone(o, arm, bone):
    """変形しないものは、骨に直接付ける。"""
    bpy.context.view_layer.update()
    world = o.matrix_world.copy()
    o.parent, o.parent_type, o.parent_bone = arm, "BONE", bone
    bpy.context.view_layer.update()
    o.matrix_world = world


def bake_shade(o, samples=160):
    """くぼみと足元の陰を、頂点の色として焼き込む。実行時の負荷はない。"""
    me = o.data
    tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])
    golden = math.pi * (3 - math.sqrt(5))
    dirs = []
    for i in range(samples):
        z = 1 - 2 * (i + 0.5) / samples
        r = math.sqrt(1 - z * z)
        dirs.append(Vector((r * math.cos(golden * i), r * math.sin(golden * i), z)))
    values = []
    for v in me.vertices:
        hit = total = 0
        for d in dirs:
            w = d.dot(v.normal)
            if w <= 0:
                continue
            total += w
            h = tree.ray_cast(v.co + v.normal * 0.006, d, 0.3)
            if h[0]:
                hit += w * (1 - h[3] / 0.3)
        values.append(1 - 0.45 * hit / max(total, 1e-6))
    near = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        near[a].append(b)
        near[b].append(a)
    for _ in range(6):
        values = [(x + sum(values[j] for j in near[i])) / (len(near[i]) + 1) for i, x in enumerate(values)]
    col = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(me.vertices):
        a = max(0.5, values[i] * min(1, 0.76 + v.co.z / 1.0))
        col.data[i].color = (a, a, a, 1)


def garment(body, name, planes, offset, thickness, material, parent, origin=(0, 0, 0)):
    """素体の表面を平面で切り取り、少し膨らませて服や帽子にする。縁はまっすぐになる。"""
    bm = bmesh.new()
    bm.from_mesh(body.data)
    for co, normal in planes:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector(co), plane_no=Vector(normal).normalized(), clear_outer=True)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * offset
    for v in bm.verts:
        v.co -= Vector(origin)
    for f in bm.faces:
        f.material_index = 0
    o = from_bm(name, bm, None, parent)
    o.data.materials.clear()
    o.data.materials.append(material)
    for a in list(o.data.color_attributes):
        o.data.color_attributes.remove(a)
    s = o.modifiers.new("solidify", "SOLIDIFY")
    s.thickness, s.offset, s.use_even_offset = thickness, 1, False
    apply_modifiers(o)
    return o


def rim(o, name, z, radius, material, parent, reach, origin=(0, 0, 0)):
    """切り口に沿う縁取り。服の面に向けて水平に線を投げて、位置を決める。"""
    tree = BVHTree.FromPolygons([v.co + o.location for v in o.data.vertices], [p.vertices for p in o.data.polygons])
    pts = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        d = Vector((math.cos(a), math.sin(a), 0))
        h = tree.ray_cast(Vector((0, 0, z)) + d * 1.5, -d)
        # 腕に当たった点は、胴の半径で打ち切る
        dist = min(Vector((h[0].x, h[0].y)).length, reach) if h[0] else reach
        pts.append(Vector((d.x * dist, d.y * dist, z)) - Vector(origin))
    return tube(name, pts, [radius] * len(pts), material, parent, origin, closed=True)


def tube(name, points, radii, material, parent, origin=(0, 0, 0), closed=False, res=6):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", 1, res // 2, True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    sp.use_cyclic_u = closed
    cu.resolution_u = 2 if closed else 10
    for bp, co, r in zip(sp.bezier_points, points, radii):
        bp.co, bp.radius = co, r
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    tmp = link(name + "_curve", cu)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    return link(name, me, parent, origin)


def ball(name, radii, material, pos, parent, seg=32):
    bm = bmesh.new()
    add_ball(bm, (0, 0, 0), radii, seg)
    return from_bm(name, bm, material, parent, pos)


def face_y(tree, x, z):
    return tree.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))[0].y


def build_body():
    root = link("Armature", None)
    body = body_mesh()
    bake_shade(body)
    arm = armature(root)
    skin_to(body, arm)
    tree = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons])

    # 顔のパネル。角の丸い四角を、素体の表面に沿わせる
    bm = bmesh.new()
    seg, rows, e = 80, 12, 3.2
    rings = []
    for k in range(rows + 1):
        t = max(k / rows, 0.02)
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            c, s = math.cos(a), math.sin(a)
            x = math.copysign(abs(c) ** (2 / e), c) * 0.31 * t
            z = FACE_Z + math.copysign(abs(s) ** (2 / e), s) * 0.19 * t
            lift = 0.014 + 0.012 * (1 - t**6)
            ring.append(bm.verts.new((x, face_y(tree, x, z) - lift, z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], b[i], b[j], a[j]))
    bm.faces.new(rings[0])
    screen = mat("mat_fixed", "#171a30", 0.12)
    from_bm("face_panel", bm, screen, root)
    rim_pts = [v for v in _outline(tree, 0.313, 0.193, e)]
    tube("face_rim", rim_pts, [0.012] * len(rim_pts), mat("mat_rim", "#ffffff", 0.3), root, closed=True)

    # 目は、開いた目と笑った目を両方入れて、実行時に切り替える
    lamp = mat("mat_eye", "#9ffcf0", 0.3, 1.6)
    open_eyes = link("eyes_open", None, root)
    happy = link("eyes_happy", None, root)
    for side, tag in ((-1, "L"), (1, "R")):
        x = side * 0.115
        y = face_y(tree, x, FACE_Z) - 0.032
        holder = link(f"eye_{tag}", None, open_eyes, (x, y, FACE_Z))
        ball(f"eye_mesh_{tag}", (0.038, 0.014, 0.064), lamp, (x, y, FACE_Z), holder)
        pts = [(x + dx, face_y(tree, x + dx, FACE_Z + dz) - 0.033, FACE_Z + dz) for dx, dz in ((-0.053, -0.02), (0, 0.033), (0.053, -0.02))]
        tube(f"eye_happy_{tag}", pts, [0.016, 0.021, 0.016], lamp, happy)
        cheek_z = FACE_Z - 0.105
        ball(f"cheek_{tag}", (0.035, 0.007, 0.019), mat("mat_blush", "#ff7d8f", 0.6, 0.5),
             (side * 0.21, face_y(tree, side * 0.21, cheek_z) - 0.027, cheek_z), root, 20)

    # 耳の位置の丸い飾り
    for side, tag in ((-1, "L"), (1, "R")):
        hit = tree.ray_cast(Vector((side * 3, 0, FACE_Z)), Vector((-side, 0, 0)))[0]
        ball(f"pod_{tag}", (0.06, 0.12, 0.12), accent(), (hit.x, 0, FACE_Z), root)
        ball(f"pod_core_{tag}", (0.025, 0.057, 0.057), mat("mat_rim", "#ffffff", 0.3), (hit.x + side * 0.05, 0, FACE_Z), root, 20)

    link("socket_head_top", None, root, TOP)
    link("socket_face_eyes", None, root, (0, face_y(tree, 0, FACE_Z) - 0.05, FACE_Z))
    link("socket_back", None, root, (0, 0.16, 0.69))
    for o in list(root.children):
        if o is arm:
            continue
        to_bone(o, arm, "chest" if o.name == "socket_back" else "head")
    return body


def _outline(tree, w, h, e, n=64):
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** (2 / e), c) * w
        z = FACE_Z + math.copysign(abs(s) ** (2 / e), s) * h
        yield Vector((x, face_y(tree, x, z) - 0.014, z))


# 服の切り口。首、裾、左右の手首の順
TORSO = [((0, 0, 0.81), (0, 0, 1)), ((0, 0, 0.47), (0, 0, -1)),
         ((0.37, 0, 0.5), (0.63, 0, -0.78)), ((-0.37, 0, 0.5), (-0.63, 0, -0.78))]


def hoodie(body):
    root = link("hoodie_01", None)
    g = garment(body, "cloth", TORSO, 0.018, 0.014, primary(), root)
    rim(g, "collar", 0.802, 0.018, accent(), root, 0.15)
    rim(g, "hem", 0.478, 0.022, primary(), root, 0.26)
    tree = BVHTree.FromPolygons([v.co for v in g.data.vertices], [p.vertices for p in g.data.polygons])
    white = mat("mat_rim", "#ffffff", 0.3)
    for s in (-1, 1):
        pts = [(s * x, face_y(tree, s * x, z) - 0.012, z) for x, z in ((0.04, 0.76), (0.05, 0.69), (0.052, 0.62))]
        tube(f"string_{s}", pts, [0.012] * 3, white, root)
        ball(f"tip_{s}", (0.022, 0.022, 0.034), accent(), (pts[-1][0], pts[-1][1], 0.6), root, 16)


def stripes(body):
    root = link("tee_01", None)
    g = garment(body, "cloth", [((0, 0, 0.8), (0, 0, 1)), ((0, 0, 0.49), (0, 0, -1)),
                                ((0.29, 0, 0.6), (0.69, 0, -0.72)), ((-0.29, 0, 0.6), (-0.69, 0, -0.72))], 0.018, 0.012, primary(), root)
    bm = bmesh.new()
    bm.from_mesh(g.data)
    for z in (0.54, 0.6, 0.66, 0.72):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    g.data.materials.append(mat("mat_rim", "#ffffff", 0.3))
    for f in bm.faces:
        z = f.calc_center_median().z
        f.material_index = 1 if (0.54 < z < 0.6 or 0.66 < z < 0.72) else 0
    bm.to_mesh(g.data)
    bm.free()
    rim(g, "collar", 0.792, 0.015, mat("mat_rim", "#ffffff", 0.3), root, 0.14)


def spark():
    """頭のてっぺんの、はねた毛。pals の目印。"""
    root = link("spark_01", None)
    pts = [(0, 0, -0.03), (-0.035, 0, 0.09), (0.05, 0, 0.16), (0.11, 0, 0.27)]
    tube("spark", pts, [0.075, 0.055, 0.045, 0.004], accent(), root, res=12)


def beanie(body):
    root = link("beanie_01", None)
    cut = [((0, 0, 1.43), (0, -0.2, -1))]
    g = garment(body, "knit", cut, 0.028, 0.026, primary(), root, TOP)
    for v in g.data.vertices:
        above = v.co.z + TOP[2] - (1.43 - 0.2 * v.co.y)
        if above > 0:
            v.co.z += above * 0.55
    # 閉じた素体の表面で位置を求めて、服の厚みの分だけ外へ出す
    tree = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices for p in body.data.polygons])
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        d = Vector((math.cos(a), math.sin(a), 0))
        z = 1.43
        for _ in range(5):
            h, n, _, _ = tree.ray_cast(Vector((0, 0, z)) + d * 1.5, -d)
            z = 1.43 - 0.2 * h.y
        pts.append(h + n * 0.045 + Vector((0, 0, 0.016)) - Vector(TOP))
    tube("band", pts, [0.032] * len(pts), accent(), root, closed=True)
    ball("pompom", (0.11, 0.11, 0.1), accent(), (0, 0, 0.22), root)


def glasses():
    root = link("glasses_round_01", None)
    frame = accent()
    for s in (-1, 1):
        pts = [(s * 0.115 + 0.08 * math.cos(a), -0.012 + 0.02 * abs(math.cos(a)) * (1 if math.cos(a) * s > 0 else 0), 0.08 * math.sin(a))
               for a in (2 * math.pi * i / 24 for i in range(24))]
        tube(f"lens_{s}", pts, [0.015] * 24, frame, root, closed=True)
    tube("bridge", [(-0.045, -0.012, 0.015), (0, -0.022, 0.035), (0.045, -0.012, 0.015)], [0.012] * 3, frame, root)


def export(name):
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", export_apply=True, export_yup=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)


fresh()
build_body()
export("pal_01")
for name, build in (("hoodie_01", hoodie), ("tee_01", stripes)):
    fresh()
    body = body_mesh()
    build(body)
    root = bpy.data.objects[name]
    arm = armature(root)
    for o in [c for c in root.children if c is not arm]:
        copy_weights(o, body, o.location)
        skin_to(o, arm)
    bpy.data.objects.remove(body)
    export(name)
fresh()
body = body_mesh()
beanie(body)
bpy.data.objects.remove(body)
export("beanie_01")
for name, build in (("spark_01", spark), ("glasses_round_01", glasses)):
    fresh()
    build()
    export(name)
fresh()
build_body()
arm = bpy.data.objects["Humanoid"]
body = bpy.data.objects["body"]
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.9), plane_no=(0, 0, -1), clear_outer=True)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
bm.to_mesh(body.data)
bm.free()
body.modifiers.clear()
body.vertex_groups.clear()
for o in [c for c in arm.children]:
    bpy.context.view_layer.update()
    world = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = world
bpy.context.view_layer.update()
for o in list(bpy.context.scene.objects):
    if o.type == "ARMATURE" or o.name in ("Armature", "socket_back"):
        bpy.data.objects.remove(o)
# 首の付け根(頭の骨の位置)を原点にする
for o in bpy.context.scene.objects:
    if not o.parent:
        o.location.z -= 0.87
export("head_pal_01")
exec(open(__file__.replace("pal.py", "animals.py"), encoding="utf-8").read())
print("DONE")
