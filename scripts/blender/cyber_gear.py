"""標準のほかの装備の組。形の道具は cyber_cat.py のものを使う。寸法は assets/source/gear/<組>.webp の px(1 m = 467 px、足裏 y=972)をそのまま書く。

blender -b --python-exit-code 1 -P scripts/blender/cyber_cat.py -- <出力先> gear:<組の名前>
組ごとに 6 点。名前とソケットは demo/cyber/gear-sets.js と同じにする。左手は +X 側で、正面の絵では右に見える。
"""
import math

import bmesh


def use(tools):
    """cyber_cat.py の道具と定数を、このファイルから使えるようにする。"""
    own = set(globals())  # 同じ名前は、このファイルのものを使う
    globals().update({k: v for k, v in tools.items() if k not in own})


# ---------- 見本の px から座標へ ----------

P = lambda x, y: ((x - 405) * PX, (972 - y) * PX)  # 正面。(X, Z)
B = lambda x, y: ((1595 - x) * PX, (972 - y) * PX)  # 背中。(X, Z)
at_side = lambda x, y, X=0.0: V((X, (x - 1005) * PX, (972 - y) * PX))  # 横。X は別に決める


def plate(name, px, key, lo, hi, cols=8, rows=1, uv=False):
    """顔の前の曲面に沿う板。"""
    q = [P(*p) for p in px]
    return patch(name, [(arc(x), z) for x, z in q] if uv else q, key, lo, hi, cols, rows, uv)


def line(name, px, key, w=.0028, lift=.012, h=.0025):
    return stroke(name, [P(*p) for p in px], key, w, lift, h)


def spot(x, y, lift=0.0):
    """正面の px の位置の、曲面の点と外向き。"""
    X, Z = P(x, y)
    return dome(arc(X), Z, lift)


def flat(px):
    """左半分の px を右へも写し、左右対称の輪郭にする。真ん中(x=405)から右回りに書く。"""
    return px + [(810 - x, y) for x, y in px[::-1] if x != 405]


def card(name, px, depth, key, y=0.0, conv=None, **k):
    """正面から見た輪郭を、前後に厚みを付けて立てる。y は厚みの中心。"""
    return front(name, px, depth, key, y + depth / 2, conv or P, **k)


def rod(name, a, b, r, key, seg=16, cap=.004, r2=None):
    """a から b への棒。角を cap だけ落とす。r2 は先の太さ。"""
    a, b = V(a), V(b)
    L, e = (b - a).length, r if r2 is None else r2
    return lathe(name, [(r - cap, 0), (r, cap), (e, L - cap), (e - cap, L)], key, a, b - a, seg)


def pipe(name, points, r, key, seg=8, n=4):
    return sweep(name, curve(points, n), circle(r, seg), key)


def hoop(name, c, axis, r, w, h, key, seg=32, a0=0, a1=360):
    """輪。w は径の向き、h は軸の向きの厚みの半分。a0 から a1 度までなら、弧。"""
    m, c, whole = frame(axis), V(c), a1 - a0 >= 360
    n = seg if whole else max(2, round(seg * (a1 - a0) / 360))
    p = [c + m @ V((r * math.cos(t), r * math.sin(t), 0)) for t in (math.radians(a0 + (a1 - a0) * i / n) for i in range(n if whole else n + 1))]
    return sweep(name, p, rect(w, h), key, [V(axis).normalized()] * len(p), whole)


def disc(name, c, axis, r0, r1, key, seg=32):
    """薄い円盤。r0 が 0 より大きければ、穴が空く。"""
    return lathe(name, [(r1, 0), (max(r0, .002), 0)], key, c, axis, seg, False)


def tube_ring(name, x0, x1, inner, outer, key, z=.778, seg=28, bevel=.006):
    """手首を通す筒。"""
    a, b = min(x0, x1), max(x0, x1)
    L = b - a
    return lathe(name, [(inner, 0), (outer - bevel, 0), (outer, bevel), (outer, L - bevel), (outer - bevel, L), (inner, L), (inner, 0)], key, (a, 0, z), (1, 0, 0), seg, False)


def ears(c, rings, key_led=None):
    """耳当ての、軸を合わせた輪。rings は (名前, 断面, 材質, 分割)。"""
    return [lathe(name, profile, key, c, (1, 0, 0), seg) for name, profile, key, seg in rings]


def link(a, b, hinge, lo, hi, w, inner, outer, key_a, key_b, bevel=.004):
    """尻尾の節 1 つ分の、上下 2 枚の殻。lo と hi は、関節から空ける長さ。"""
    d, L = (b - a).normalized(), (b - a).length
    up = V(hinge).cross(d)
    out = []
    for k, key in ((1, key_a), (-1, key_b)):
        shell = [(-w, inner), (w, inner), (w, outer - .010), (w - .010, outer), (-w + .010, outer), (-w, outer - .010)]
        out.append(slab("shell", [(u, v * k) for u, v in shell], L - lo - hi, key, a + d * lo, d, hinge, bevel=bevel))
    return out, d, up


def plane(a, d, up):
    """d と up で決まる面の上の点。(d に沿う長さ, up に沿う高さ)"""
    return lambda u, v: a + d * u + up * v


def blade_card(name, poly, a, d, up, depth, key, bevel=.003, lift=0.0):
    """d と up の面に立てた板。poly は (d に沿う長さ, up に沿う高さ)。"""
    n = V(d).cross(up).normalized()
    c = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
    m = a + V(d) * c[0] + V(up) * c[1] + n * (lift - depth / 2)
    return slab(name, [(u - c[0], v - c[1]) for u, v in poly], depth, key, m, n, d, bevel=bevel)


# ---------- セラフィム ----------

def seraph_visor():
    base = [(214, 365), (232, 343), (300, 347), (360, 353), (378, 380), (432, 380), (448, 364), (545, 350), (571, 378), (572, 440), (541, 473), (492, 484), (430, 451), (405, 447), (380, 451), (322, 483), (290, 478), (214, 452)]
    made = [plate("base", base, "dark", -.012, .008, 26, 3),
            plate("visor_screen", [(366, 372), (378, 382), (432, 382), (449, 366), (545, 352), (569, 379), (570, 439), (540, 471), (492, 482), (430, 449), (405, 445), (384, 449), (366, 458)], "screen", None, .011, 20, 6, True),
            # 左目の側の、白い枠
            plate("brow", [(362, 353), (448, 353), (432, 379), (378, 379)], "shell", .008, .026, 6),
            plate("rim_top", [(448, 364), (464, 332), (552, 318), (590, 350), (598, 368), (598, 400), (572, 400), (571, 378), (545, 350)], "shell", .004, .028, 9, 2),
            plate("rim_low", [(571, 402), (598, 402), (598, 440), (584, 462), (552, 483), (540, 472), (571, 440)], "shell", .004, .028, 6, 2),
            line("rim_led", [(589, 351), (584, 369)], "glow", .006, .0285), line("slot", [(543, 325), (540, 333)], "slate", .003, .0285, .0015),
            line("slot", [(383, 360), (388, 368)], "slate", .003, .0265, .0015), line("slot", [(427, 360), (422, 368)], "slate", .003, .0265, .0015),
            side("arm", [(950, 388), (982, 380), (990, 424), (954, 418)], .030, "slate", .392, .12, conv=lambda x, y: at_side(x, y)[1:], bevel=.004, top=.95),
            side("arm_low", [(938, 467), (945, 446), (985, 432), (985, 448)], .020, "dark", .388, .10, conv=lambda x, y: at_side(x, y)[1:], bevel=.004)]
    # 右目の側。台、大きなレンズ、小さなカメラ、管
    made += [plate("deck", [(222, 372), (258, 369), (330, 369), (352, 382), (368, 410), (362, 446), (338, 468), (292, 470), (250, 455), (222, 446)], "slate", .006, .026, 10, 2),
             plate("tab", [(295, 365), (301, 330), (306, 314), (334, 314), (336, 330), (328, 366)], "slate", .004, .034, 4, 2),
             plate("tab_led", [(311, 320), (324, 320), (323, 325), (310, 325)], "glow", .032, .0365, 2), plate("tab_in", [(308, 328), (325, 328), (321, 341), (305, 341)], "dark", .032, .0355, 2),
             line("hinge", [(368, 417), (381, 417)], "ash", .014, .008, .016)]
    c, n = spot(317, 417, .012)
    axis = (V((0, -1, 0)) * 1.6 + n).normalized()
    made += [lathe("scope", [(.104, -.02), (.104, .018), (.098, .026), (.090, .028), (.090, .046), (.083, .054), (.070, .054), (.064, .040)], "ash", c, axis, 32),
             lathe("scope_ring", [(.0915, .034), (.0935, .036), (.0935, .040), (.0915, .042)], "steel", c, axis, 32),
             disc("scope_glass", c + axis * .041, axis, 0, .0645, "dark", 28), hoop("scope_led", c + axis * .0425, axis, .055, .0035, .001, "tube", 28),
             hoop("scope_mid", c + axis * .0425, axis, .037, .0022, .001, "tube", 24),
             lathe("iris", [(.026, 0), (.024, .005), (.012, .008)], "glow", c + axis * .041, axis, 20), lathe("iris_core", [(.011, .008), (.008, .010)], "edge", c + axis * .041, axis, 12)]
    m = frame(axis)
    made += [lathe("glint", [(.007, 0), (.006, .002)], "edge", c + axis * .042 + m @ V((x, y, 0)), axis, 10) for x, y in ((.024, .026), (-.026, -.024))]
    c, n = spot(232, 394, .010)
    made += [slab("camera", octo(.052, .046, .016), .040, "slate", c, n, V((0, 0, 1)).cross(n), bevel=.005, top=.92),
             lathe("camera_ring", [(.033, .036), (.033, .054), (.027, .058), (.023, .050)], "steel", c, n, 20), lathe("camera_eye", [(.0225, .050), (.014, .056), (.004, .058)], "dark", c, n, 16)]
    for x, y, key, r in ((260, 425, "glow", .010), (224, 438, "steel", .008), (230, 357, "steel", .008), (273, 381, "steel", .008)):
        p, n = spot(x, y, .008 if y == 357 else .026)
        made.append(lathe("dot", [(r, 0), (r, .003), (r * .7, .005)], key, p, n, 10))
    p, n = spot(268, 466, .0)
    d = (V((-.45, -.55, -.72))).normalized()
    made += [lathe("valve", [(.050, -.03), (.050, .016), (.044, .022), (.036, .022), (.036, .050), (.030, .055), (.020, .055)], "slate", p, d, 20)]
    hose = [p + d * .045, V((-.348, -.285, 1.010)), V((-.386, -.215, .990)), V((-.418, -.130, 1.004)), V((-.430, -.060, 1.045)), V((-.428, -.020, 1.090))]
    made.append(pipe("hose", hose, .0165, "ash", 8, 3))
    path = curve(hose, 3)
    made += [hoop("hose_ring", q, path[i + 1] - path[i], .0165, .0022, .0022, "dark", 10) for i, q in enumerate(path[:-1]) if i % 2]
    return made


def seraph_headset():
    C, X = V((.394, .048, 1.193)), V((1, 0, 0))
    yz = lambda x, y: at_side(x, y)[1:]
    half = ears(C, [("cushion", [(.112, 0), (.133, .008), (.133, .034), (.126, .044), (.106, .046)], "dark", 26), ("ring", [(.110, .042), (.110, .060), (.103, .072), (.084, .076), (.080, .066)], "shell", 28),
                    ("dial", [(.0805, .060), (.0805, .068), (.070, .068), (.068, .074), (.010, .076)], "slate", 24)])
    half += [hoop("dial_led", C + X * .0705, X, .0755, .0035, .0022, "glow", 28)]
    m = V((0, math.cos(math.radians(45)), math.sin(math.radians(45))))
    half += [slab("bar", rect(.062, .013), .003, "dark", C + X * .0745, X, m, bevel=0), slab("bar_led", octo(.052, .0085, .004), .005, "glow", C + X * .0755, X, m, bevel=0)]
    # 羽の形のひれ。上ほど外へ開く
    lean = dict(conv=yz, lean=.30)
    half += [side("fin_shell", [(1039, 362), (1048, 331), (1145, 246), (1149, 267), (1097, 323), (1096, 343), (1054, 372)], .030, "shell", .468, bevel=.004, top=.96, **lean),
             side("fin_dark", [(1097, 322), (1148, 268), (1147, 244), (1183, 212), (1187, 245), (1121, 333), (1118, 350), (1078, 380), (1066, 368), (1096, 343)], .022, "dark", .488, bevel=.004, top=.96, **lean),
             side("fin2_shell", [(1081, 388), (1094, 376), (1162, 344), (1160, 361), (1120, 386), (1117, 407), (1100, 420), (1087, 419)], .024, "shell", .455, bevel=.004, top=.95, **lean),
             side("fin2_dark", [(1120, 386), (1160, 361), (1162, 344), (1186, 334), (1180, 357), (1117, 407)], .016, "dark", .466, bevel=.003, top=.95, **lean),
             side("clamp", [(1053, 370), (1069, 352), (1082, 360), (1066, 380)], .052, "slate", .428, conv=yz, bevel=.004), side("clamp", [(1078, 394), (1094, 388), (1098, 399), (1083, 407)], .046, "slate", .426, conv=yz, bevel=.004)]
    made = half + mirror(half)
    # 頭の上の輪。耳や角の高い頭では、表示する側がこの節(float_unit)を上へずらす
    c, n = V((0, .046, 1.790)), V((0, .218, .976)).normalized()
    halo = [disc("halo_band", c, n, .218, .300, "holo", 48), hoop("halo_a", c, n, .303, .0060, .0022, "edge", 48), hoop("halo_b", c, n, .213, .0060, .0022, "edge", 40), hoop("halo_c", c, n, .190, .0050, .0018, "tube", 40, 200, 340),
            hoop("halo_c", c, n, .190, .0050, .0018, "tube", 40, 20, 160)]
    halo += [hoop("halo_out", c, n, .365, .0036, .0020, "edge", 48, a, b) for a, b in ((-38, 28), (62, 172), (196, 236))]
    halo += [hoop("halo_block", c, n, .336, .0150, .0014, "glow", 48, a, b) for a, b in ((-14, 14), (48, 66), (84, 128), (166, 194), (222, 246), (262, 300))]
    halo += [hoop("halo_mark", c, n, .258, .0110, .0016, "glow", 48, a, a + w) for a, w in ((20, 8), (32, 5), (40, 14), (110, 6), (120, 6), (130, 16), (205, 14), (224, 5), (300, 16), (322, 6), (333, 4))]
    halo += [hoop("halo_tick", c, n, .284, .0140, .0020, "edge", 48, a - 1.4, a + 1.4) for a in (0, 90, 180, 270)]
    return made, None, halo


def seraph_backpack(trunk):
    lo, mid = .185, .250
    half = []
    for k in (1, -1):  # 上と下で同じ形。640 が真ん中
        f = lambda x, y: (x, 640 + (y - 640) * k)
        half.append(rear2("block", [f(*q) for q in ((1543, 564), (1571, 602), (1553, 632), (1507, 619), (1503, 606), (1518, 590))], .072, "shell", lo + .012, tilt=.18 * k, bevel=.010, top=.90))
        half.append(lathe("block_bolt", [(.0125, 0), (.0125, .004), (.009, .007)], "dark", V((*B(1549, 640 - 32 * k),)).to_3d().xzy + V((0, lo + .083, 0)), (0, 1, .18 * k), 12))
        a, b = V((.150, .255, .835 if k > 0 else .590)), V((.312, .400, .930 if k > 0 else .498))
        d, L = (b - a).normalized(), (b - a).length
        half += [lathe("collar", [(.044, -.055), (.060, -.022), (.060, .010), (.055, .014), (.055, .020), (.060, .024), (.060, .046), (.040, .050)], "dark", a, d, 18),
                 lathe("fluid", [(.040, .046), (.040, L * .66)], "glow", a, d, 14), lathe("glass", [(.047, .046), (.047, L - .034)], "holo", a, d, 16, False),
                 lathe("cap", [(.046, L - .036), (.060, L - .032), (.060, L + .006), (.052, L + .014)], "slate", a, d, 18)]
    half += [pipe("hose", [V((.150, .235, .710)), V((.205, .235, .706)), V((.240, .200, .680)), V((.262, .130, .640))], .019, "ash", 8, 3),
             lathe("hose_cap", [(.026, 0), (.026, .024), (.021, .028)], "steel", V((.160, .235, .711)), (1, 0, 0), 14),
             rear2("arrow", [(1568, 640), (1580, 625), (1580, 655)], .004, "glow", .331, bevel=0)]
    made = half + mirror(half)
    made += [rear2("base", [(1548, 568), (1642, 568), (1668, 600), (1674, 640), (1668, 680), (1642, 716), (1548, 716), (1522, 680), (1516, 640), (1522, 600)], .060, "dark", lo - .012, bevel=.006),
             rear2("core", [(1552, 640), (1572, 604), (1618, 604), (1638, 640), (1618, 676), (1572, 676)], .095, "slate", mid - .035, bevel=.006, top=.92),
             rear2("core_in", [(1560, 640), (1577, 612), (1613, 612), (1630, 640), (1613, 668), (1577, 668)], .004, "dark", .3285 - .019, bevel=0)]
    return made + straps(trunk)


def rear2(name, px, depth, key, y, tilt=0.0, **k):
    """背中の絵の輪郭を、y から後ろへ厚くする。"""
    p = [B(*q) for q in px]
    cx, cz = center(p)
    return slab(name, [(cx - a, b - cz) for a, b in p], depth, key, (cx, y, cz), (0, 1, tilt), (-1, 0, 0), **k)


def seraph_tail():
    px = [(1125, 786), (1161, 793), (1201, 795), (1234, 777), (1252, 745), (1253, 707), (1242, 670), (1226, 636), (1221, 599), (1230, 563), (1242, 545)]
    p, hinge = [at_side(*q) for q in px], V((1, 0, 0))
    cut = [1, 4, 6, 8]  # 曲がる関節
    parts = [root_ring(p[0], .066)]
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]
        if i in cut:
            parts.append([])
        g = parts[-1]
        if i:
            g.append(rod("joint", a - hinge * .038, a + hinge * .038, .021, "slate", 12))
            g += [lathe("joint_led", [(.010, 0), (.010, .002)], "glow", a + hinge * .038 * k, hinge * k, 10) for k in (1, -1)]
        if i == len(p) - 2:
            break
        shells, d, up = link(a, b, hinge, .016 if i else .004, .016, .040, .014, .044, "shell", "dark")
        g += shells + [rod("core", a, b, .019, "dark", 8, .001)]
        L = (b - a).length
        g += [slab("led", rect(L * .20, .0055), .004, "glow", a + d * L * .5 + hinge * .0185 * k, hinge * k, d, bevel=0) for k in (1, -1)]
    a, b = p[-1], at_side(1318, 449)
    d, g = (b - a).normalized(), parts[-1]
    up = hinge.cross(d)
    g += [lathe("neck", [(.024, -.020), (.030, 0), (.046, .008), (.046, .034), (.038, .040)], "dark", a, d, 8),
          lathe("crystal", [(.036, .036), (.040, .044), (.040, .120), (.012, .166)], "holo", a, d, 6), lathe("fluid", [(.030, .036), (.030, .092), (.018, .108)], "glow", a, d, 6),
          lathe("needle", [(.0060, .150), (.0060, .218), (.0012, (b - a).length)], "steel", a, d, 8)]
    for k in range(3):
        t = 2 * math.pi * k / 3 + math.pi / 2
        u = up * math.cos(t) + hinge * math.sin(t)
        g.append(blade_card("claw", [(.010, .040), (.034, .050), (.090, .046), (.098, .042), (.060, .038), (.020, .036)], a, d, u, .016, "dark", .002))
    return parts, [p[i] for i in cut] + [b]


def root_ring(c, r, key="dark"):
    """尻尾の付け根の輪。"""
    return [lathe("root", [(r * .80, -.03), (r, -.016), (r, .004), (r * .92, .013), (r * .80, .015), (r * .72, .006)], key, V(c) + V((0, -.004, 0)), (0, 1, 0), 24), rod("root_core", V(c) - V((0, .03, 0)), V(c) + V((0, .02, 0)), r * .55, "slate", 14)]


def seraph_aegis():
    c, X = V((.442, 0, .779)), V((1, 0, 0))
    made = [tube_ring("cuff", .378, .505, .082, .108, "dark"), tube_ring("cuff_rim", .366, .384, .080, .100, "slate"), tube_ring("cuff_rim", .499, .512, .080, .098, "slate"),
            hoop("cuff_led", (.392, 0, .779), X, .1085, .0012, .0030, "glow", 32), hoop("cuff_led", (.492, 0, .779), X, .1085, .0012, .0030, "glow", 32)]
    # 手首を囲む、六角の盾。正面の 1 枚を大きくする
    for k in range(6):
        t = math.radians(60 * k)
        n = V((0, -math.cos(t), math.sin(t)))
        w, r = (.077 if k == 0 else .066), (.150 if k == 0 else .162)
        x = X if k == 0 else X
        up = n.cross(x)
        q = [c + n * r + (x * math.cos(math.radians(60 * i)) * w + up * math.sin(math.radians(60 * i)) * w) for i in range(6)]
        made.append(sweep("shield_edge", q, rect(.0032 if k else .0045, .0022), "edge", [n] * 6, True))
        made.append(slab("shield", [((v - c - n * r).dot(x) * .94, (v - c - n * r).dot(up) * .94) for v in q], .0012, "holo", c + n * r, n, x, bevel=0))
    for k in (0, 90, 180, 270):
        n = V((0, math.cos(math.radians(k)), math.sin(math.radians(k))))
        made += [slab("emitter", octo(.030, .022, .006), .020, "slate", c + n * .104, n, X, bevel=.003, top=.85), slab("emitter_led", octo(.018, .010, .003), .003, "glow", c + n * .1235, n, X, bevel=0)]
    return made


def seraph_prong():
    zc = 608
    made = [tube_ring("cuff", -.532, -.486, .080, .102, "slate"), tube_ring("cuff", -.482, -.372, .080, .108, "dark"), tube_ring("groove", -.488, -.480, .080, .098, "dark")]
    for k in (1, -1):
        f = lambda *q: [(x, zc + (y - zc) * k) for x, y in q]
        made += [card("mount", f((138, 548), (156, 541), (206, 536), (210, 545), (208, 562), (160, 570), (142, 573), (138, 569)), .062, "slate", bevel=.005),
                 card("prong", f((60, 566), (68, 557), (140, 548), (140, 567), (92, 570), (82, 577), (56, 577)), .030, "dark", bevel=.003),
                 card("prong_edge", f((50, 578), (64, 557), (71, 557), (58, 578)), .024, "glow", bevel=.002), card("prong_low", f((80, 578), (91, 570), (140, 566), (140, 571), (94, 575), (86, 578)), .016, "glow", bevel=0),
                 rod("cell", (*P(162, 0)[:1], 0, (972 - (zc + (544 - zc) * k)) * PX), (*P(198, 0)[:1], 0, (972 - (zc + (541 - zc) * k)) * PX), .030, "tube", 14),
                 rod("cell_cap", (*P(157, 0)[:1], 0, (972 - (zc + (544 - zc) * k)) * PX), (*P(168, 0)[:1], 0, (972 - (zc + (543 - zc) * k)) * PX), .034, "dark", 14),
                 rod("cell_cap", (*P(193, 0)[:1], 0, (972 - (zc + (541 - zc) * k)) * PX), (*P(208, 0)[:1], 0, (972 - (zc + (540 - zc) * k)) * PX), .034, "dark", 14)]
    z, y = (972 - 607) * PX, -.112
    X = lambda x: P(x, 0)[0]
    made += [rod("cell", (X(174), y, z), (X(206), y, z), .026, "glow", 16), rod("cell_cap", (X(163), y, z), (X(178), y, z), .030, "slate", 16, .007), rod("cell_cap", (X(202), y, z), (X(216), y, z), .030, "slate", 16, .007),
             pipe("hose", [V((X(214), y, z)), V((X(232), y + .004, z + .020)), V((X(245), y + .030, z + .070)), V((X(236), y + .075, z + .118)), V((X(206), y + .105, (972 - 545) * PX))], .0135, "ash", 8, 4)]
    return made


# ---------- 重機 ----------

def siege_visor():
    outer = [(405, 331), (447, 331), (470, 331), (560, 331), (591, 362), (592, 440), (574, 470), (506, 493), (486, 480), (428, 452), (405, 452)]
    inner = [(405, 392), (447, 392), (467, 372), (546, 372), (557, 386), (557, 437), (546, 446), (490, 461), (478, 455), (428, 431), (405, 431)]
    made = [rim("cage", [(arc(x), z) for x, z in (P(*q) for q in outer)], [(arc(x), z) for x, z in (P(*q) for q in inner)], "shell", ((.04, -.020), (0, .016), (.10, .032), (.55, .036), (.88, .024), (1, .002)), .040),
            plate("visor_screen", [(810 - x, y) for x, y in inner[:0:-1]] + inner, "screen", None, .004, 26, 8, True)]
    # 額の太い管
    path = [spot(x, y, h)[0] for x, y, h in ((517, 347, .020), (519, 330, .050), (508, 319, .062), (476, 319, .064), (462, 329, .060), (449, 345, .054), (430, 350, .050), (405, 350, .050))]
    path += [V((-q.x, q.y, q.z)) for q in path[-2::-1]]
    made.append(sweep("roll_bar", curve(path, 3), circle(.0145, 9), "dark"))
    half = []
    for x, y in ((517, 346),):
        p, n = spot(x, y, .030)
        half.append(lathe("flange", [(.026, 0), (.026, .010), (.019, .016)], "slate", p, n, 16))
    p, n = spot(435, 357, .026)
    half += [rod("post", p, spot(435, 350, .052)[0], .009, "slate", 8), line("slot", [(444, 371), (438, 380)], "dark", .0042, .0365, .001), line("slot", [(546, 459), (553, 469)], "dark", .0042, .0350, .001),
             line("seam", [(454, 333), (461, 366)], "ash", .0016, .0360, .001)]
    for x, y in ((543, 341), (583, 420)):
        p, n = spot(x, y, .034)
        half.append(bolt(p, n, .0075))
    yz = lambda x, y: at_side(x, y)[1:]
    half += [side("arm", [(908, 386), (936, 378), (975, 378), (975, 433), (936, 433), (910, 420)], .036, "dark", .386, .20, conv=yz, bevel=.005, top=.94),
             side("arm_led", [(919, 394), (927, 394), (927, 415), (919, 415)], .004, "glow", .4235, .20, conv=yz, bevel=0)]
    return made + half + mirror(half)


def siege_headset():
    C, X = V((.394, .022, 1.193)), V((1, 0, 0))
    m = V((0, math.cos(math.radians(42)), math.sin(math.radians(42))))
    half = ears(C, [("cushion", [(.112, 0), (.142, .008), (.142, .040), (.134, .050), (.118, .052)], "dark", 28), ("cup", [(.126, .046), (.126, .066), (.117, .080), (.105, .084), (.104, .094), (.097, .102), (.010, .102)], "shell", 30)])
    half += [slab("slot", octo(.066, .013, .012), .0016, "slate", C + X * .1015, X, m, bevel=0)] + [bolt(C + X * .1015 + V((0, y, z)), X, .0075) for y, z in ((-.050, .052), (.050, -.052))]
    half += [slab("lug", octo(.018, .013, .004), .030, "dark", C + V((.052, .130 * k, 0)), X, (0, 1, 0), bevel=.003) for k in (1, -1)]
    # 頭の帯。耳当てから、耳の前を通って頭の上へ
    line_ = [V((*q,)) for q in ((.462, .010, 1.330), (.440, -.012, 1.390), (.398, -.040, 1.446), (.340, -.062, 1.510), (.268, -.086, 1.566), (.185, -.102, 1.605), (.092, -.110, 1.626), (0, -.112, 1.632))]
    whole = curve(line_ + [V((-q.x, q.y, q.z)) for q in line_[-2::-1]], 3)
    ups = [V((q.x, 0, q.z - 1.18)).normalized() for q in whole]
    n = len(whole)
    made = [sweep("band", whole[5:n - 5], [(-.040, 0), (-.040, .020), (-.034, .026), (.034, .026), (.040, .020), (.040, 0)], "shell", ups[5:n - 5]),
            sweep("band_pad", [q - u * .022 for q, u in zip(whole, ups)][6:n - 6], [(-.034, 0), (-.030, .024), (.030, .024), (.034, 0), (.024, -.006), (-.024, -.006)], "dark", ups[6:n - 6])]
    half += [sweep("strut", whole[:7], octo(.026, .010, .004), "dark", ups[:7])]
    p, u = whole[6], ups[6]
    t = (whole[7] - whole[5]).normalized()
    half += [slab("clamp", octo(.050, .036, .006), .050, "shell", p - u * .018, u, t, bevel=.006, top=.95), slab("clamp_low", octo(.024, .040, .004), .040, "dark", whole[1] - ups[1] * .016, ups[1], whole[2] - whole[0], bevel=.004)]
    side_ = t.cross(u)
    half += [slab("clamp_pin", octo(.012, .004, .002), .003, "ash", p + u * .031 + side_ * .018 * k, u, t, bevel=0) for k in (1, -1)]
    bridge = [i for i, q in enumerate(whole) if abs(q.x) < .200]
    made.append(sweep("bridge", [whole[i] for i in bridge], [(-.052, -.020), (-.052, .034), (-.042, .044), (.042, .044), (.052, .034), (.052, -.020)], "shell", [ups[i] for i in bridge]))
    made.append(sweep("bridge_in", [whole[i] for i in bridge[4:-4]], [(.050, -.012), (.050, .018), (.0545, .018), (.0545, -.012)], "dark", [ups[i] for i in bridge[4:-4]]))
    # 回る警告灯
    base, d = V((.124, -.108, 1.652)), V((.13, 0, 1)).normalized()
    f = frame(d)
    half += [lathe("lamp_base", [(.050, -.012), (.056, -.006), (.056, .012), (.049, .020), (.030, .020)], "ash", base, d, 20), lathe("lamp", [(.040, .018), (.039, .056), (.031, .076), (.014, .084)], "glow", base, d, 18)]
    for k in (0, 90):
        x = f @ V((math.cos(math.radians(k)), math.sin(math.radians(k)), 0))
        q = [base + x * r + d * h for r, h in ((.044, .016), (.043, .058), (.034, .080), (0, .089), (-.034, .080), (-.043, .058), (-.044, .016))]
        half.append(sweep("lamp_cage", q, rect(.0055, .0045), "ash", [(v - base - d * .03).normalized() for v in q]))
    return made + half + mirror(half), None, None


def siege_backpack(trunk):
    lo, hi = Lean((1083, 560), (1100, 715)), Lean((1158, 560), (1196, 690))
    spine = [(1562, 552), (1628, 552), (1641, 590), (1634, 650), (1643, 726), (1547, 726), (1556, 650), (1549, 590)]
    made = [wedge("harness", [(1520, 566), (1670, 566), (1692, 640), (1690, 700), (1500, 700), (1498, 640)], [(1540, 572), (1650, 572), (1680, 640), (1676, 694), (1514, 694), (1510, 640)], lo, lambda z: lo(z) + .085, "dark", .006, B),
            wedge("spine", spine, [(595 + 1000 + (x - 1595) * .86, 640 + (y - 640) * .97) for x, y in spine], lo, hi, "shell", .010, B)]

    def on(name, px, depth, key, lift, **k):
        p = [B(*q) for q in px]
        cx, cz = center(p)
        n = V((0, 1, -hi.k)).normalized()
        return slab(name, [(cx - a, (b - cz) * math.hypot(1, hi.k)) for a, b in p], depth, key, V((cx, hi(cz), cz)) + n * lift, n, (-1, 0, 0), **k)

    made += [on("cap", [(1575, 553), (1615, 553), (1617, 577), (1573, 577)], .012, "slate", -.002, bevel=.004), on("grill", [(1573, 666), (1617, 666), (1630, 724), (1560, 724)], .014, "dark", -.003, bevel=.005),
             on("grill_in", [(1578, 672), (1612, 672), (1622, 718), (1568, 718)], .001, "slate", .0115, bevel=0)]
    for k in range(5):
        w = 15 + k * 1.8
        made.append(on("grill_bar", [(1595 - w, 675 + k * 9), (1595 + w, 675 + k * 9), (1595 + w + .8, 679.5 + k * 9), (1595 - w - .8, 679.5 + k * 9)], .005, "steel", .012, bevel=0))
    half = [on("slot", [(1575, 596), (1578, 594), (1585, 603), (1582, 605)], .001, "slate", .0004, bevel=0), on("slot", [(1575, 636), (1578, 634), (1585, 625), (1582, 623)][::-1], .001, "slate", .0004, bevel=0)]
    n = V((0, 1, -hi.k)).normalized()
    for x, y in ((1574, 650), (1580, 571)):
        X, Z = B(x, y)
        half.append(bolt(V((X, hi(Z), Z)) + n * (.0095 if y == 571 else 0), n, .0065))
    # V 字の筒。胴、光る輪、排気の管
    a, b, c = V((.076, .250, .716)), V((.206, .336, .872)), V((.292, .402, .962))
    d, L = (b - a).normalized(), (b - a).length
    half += [lathe("drum", [(.070, -.012), (.094, 0), (.094, .012)], "ash", a, d, 24), lathe("drum_body", [(.094, .010), (.102, .018), (.102, L - .022), (.090, L), (.074, L + .002), (.068, L - .010)], "shell", a, d, 28),
             lathe("drum_led", [(.066, L - .012), (.066, L + .004), (.050, L + .010)], "glow", a, d, 24)]
    e, M = (c - b).normalized(), (c - b).length
    half += [lathe("stack", [(.049, -.02), (.049, M - .006), (.046, M), (.037, M), (.035, M - .040), (.004, M - .042)], "dark", b, e, 22)]
    f = frame(d)
    q = f @ V((0, 1, 0))
    half.append(slab("latch", octo(.040, .012, .004), .012, "dark", a + d * L * .56 + V((-.30, .95, -.10)).normalized() * .098, (-.30, .95, -.10), d, bevel=.003))
    a, b = V((.118, .235, .622)), V((.178, .335, .545))
    d, L = (b - a).normalized(), (b - a).length
    half += [lathe("vent", [(.074, -.02), (.076, .040), (.068, .054), (.058, .054)], "shell", a, d, 24), lathe("vent_pipe", [(.058, .046), (.060, L - .006), (.056, L), (.046, L), (.044, L - .040), (.004, L - .042)], "dark", a, d, 24)]
    return made + half + mirror(half) + straps(trunk)


def siege_tail():
    p = [V((0, .250, .400)), V((0, .310, .396)), V((-.079, .413, .214)), V((-.236, .574, .156)), V((-.318, .642, .152)), V((-.482, .778, .152))]
    parts = [[lathe("root", [(.052, -.03), (.082, -.014), (.082, .006), (.074, .014), (.056, .014)], "shell", p[0] - V((0, .006, 0)), (0, 1, 0), 26), lathe("root_in", [(.054, -.01), (.054, .016)], "dark", p[0], (0, 1, 0), 20),
              rod("root_core", p[0], p[1], .030, "slate", 12)]]
    for i in range(1, 5):
        a, b = p[i], p[i + 1]
        d, L = (b - a).normalized(), (b - a).length
        hinge = d.cross(V((0, 0, 1))).normalized()
        up = hinge.cross(d)
        r = (.040, .038, .034, .030)[i - 1]
        g = [rod("drum", a - hinge * .036, a + hinge * .036, r, "dark", 18)]
        for q in (hinge, -hinge):
            g.append(lathe("cap", [(r * .72, .034), (r * .72, .040), (r * .54, .042), (r * .50, .038), (r * .34, .038), (r * .30, .043)], "steel", a, q, 14))
        if i < 4:
            g.append(rod("core", a, b, .021, "slate", 10, .001))
        if i < 3:
            s, e = r * .86, L - r * .92  # 白い胴。両端を、関節をよける形に切る
            for q in (hinge, -hinge):
                g.append(blade_card("shell", [(s, .034), (s, .018), (s + .018, .010), (s + .018, -.010), (s, -.018), (s, -.034), (e, -.034), (e, -.018), (e - .016, -.010), (e - .016, .010), (e, .018), (e, .034)], a + q * .026, d, up, .018, "shell", .003))
            g.append(blade_card("body", [(s + .016, .030), (s + .016, -.030), (e - .016, -.030), (e - .016, .030)], a, d, up, .040, "ash", .003))
            for k in (1, -1):
                u, v = a + d * (s + .016) + up * .046 * k, a + d * (e - .018) + up * .046 * k
                g += [rod("piston", u, v, .0105, "dark", 10), rod("piston_cap", u - d * .006, u + d * .010, .0120, "steel", 10), rod("piston_cap", v - d * .010, v + d * .006, .0120, "steel", 10)]
        elif i == 3:
            g.append(blade_card("wrist", [(.018, .026), (.018, -.026), (L, -.040), (L + .030, -.026), (L + .030, .026), (L, .040)], a, d, up, .056, "shell", .004))
        else:  # 光る歯の、はさみ
            for k in (1, -1):
                jaw = [(-.010, .026), (.004, .078), (.030, .098), (.166, .072), (.212, .014), (.186, .014), (.160, .046), (.052, .058), (.034, .022), (.012, .010)]
                teeth = [(.050, .060), (.162, .048), (.186, .016), (.166, .014), (.150, .030), (.138, .024), (.122, .036), (.106, .026), (.090, .040), (.076, .032), (.056, .044)]
                g += [blade_card("jaw", [(u, v * k) for u, v in jaw], a, d, up, .046, "ash", .004), blade_card("teeth", [(u, v * k) for u, v in teeth], a, d, up, .030, "glow", 0)]
                g += [rod("jaw_pin", a + d * .022 + up * .076 * k - hinge * .028, a + d * .022 + up * .076 * k + hinge * .028, .011, "steel", 10),
                      pipe("jaw_hose", [a - d * .050 + up * .030 * k, a - d * .056 + up * .062 * k, a - d * .036 + up * .082 * k, a + d * .006 + up * .080 * k], .0075, "steel", 7, 3)]
        parts.append(g)
    return parts, p[1:5] + [V((p[4] + (p[5] - p[4])))]


def siege_saw():
    c = V((*P(694, 603),)).to_3d().xzy  # 刃の中心
    Y = V((0, 1, 0))
    made = [tube_ring("cuff", .378, .464, .080, .114, "dark"), tube_ring("cuff_shell", .460, .490, .070, .106, "shell")]
    teeth = []
    for k in range(20):
        for r, t in ((.120, 1), (.158, -3), (.157, 4), (.136, 10), (.120, 14)):
            a = math.radians(k * 18 + t)
            teeth.append((r * math.cos(a), r * math.sin(a)))
    made += [slab("saw", teeth, .009, "ash", c - Y * .0045, Y, (1, 0, 0), bevel=0), lathe("saw_face", [(.050, -.0085), (.112, -.0085), (.116, -.004), (.116, .004), (.112, .0085), (.050, .0085)], "tube", c, Y, 40, False)]
    for k in (1, -1):
        made += [hoop("saw_led", c + Y * .0085 * k, Y, .103, .0070, .0022, "glow", 40), lathe("hub", [(.050, .006), (.050, .016), (.040, .022), (.010, .022)], "ash", c, Y * k, 22),
                 card("fork", [(618, 574), (700, 580), (714, 588), (721, 603), (714, 619), (700, 627), (660, 640), (618, 652)], .018, "shell", .046 * k, bevel=.004),
                 lathe("axle", [(.026, 0), (.026, .010), (.021, .014)], "slate", c + Y * .055 * k, Y * k, 18), slab("axle_slot", rect(.018, .0035), .001, "dark", c + Y * .0688 * k, Y * k, (1, 0, 1), bevel=0),
                 card("fork_slot", [(634, 594), (668, 596), (668, 611), (634, 613)], .002, "dark", .0552 * k, bevel=0), rod("piston", (*P(636, 0)[:1], .058 * k, .790), (*P(660, 0)[:1], .058 * k, .790), .0085, "steel", 10),
                 card("box", [(590, 588), (633, 588), (633, 629), (590, 629)], .034, "shell", .106 * k, bevel=.006, top=.95)]
    # 上の覆い
    arc_ = [(math.cos(math.radians(t)), math.sin(math.radians(t))) for t in range(82, 183, 10)]
    ring_ = [(x * .176, z * .176) for x, z in arc_] + [(x * .132, z * .132) for x, z in arc_[::-1]]
    made += [slab("guard", ring_, .070, "shell", c + Y * .035, (0, -1, 0), (1, 0, 0), bevel=.005), card("guard_lip", [(702, 521), (709, 512), (716, 514), (708, 552), (698, 551)], .084, "shell", bevel=.004),
             card("mount", [(582, 556), (591, 541), (618, 540), (625, 532), (636, 541), (626, 560), (618, 570), (584, 570)], .070, "dark", bevel=.004)]
    return made


def siege_crusher():
    made = [card("wrist", [(219, 560), (236, 566), (243, 654), (212, 656), (206, 600)], .200, "dark", bevel=.020), tube_ring("cuff", -.395, -.352, .078, .100, "slate"),
            card("body", [(136, 578), (150, 566), (217, 555), (222, 584), (211, 626), (166, 638), (146, 614), (137, 604)], .172, "shell", bevel=.010, top=.94),
            card("body_low", [(170, 643), (207, 632), (224, 640), (230, 667), (224, 676), (180, 678), (171, 672)], .150, "shell", bevel=.010, top=.94),
            card("core", [(118, 610), (200, 610), (206, 664), (140, 672), (116, 650)], .120, "dark", bevel=.010),
            card("jaw", [(36, 646), (50, 610), (64, 602), (92, 603), (134, 596), (136, 616), (112, 634), (90, 628), (88, 643), (76, 636), (71, 652), (62, 648), (50, 672), (43, 668)], .084, "dark", bevel=.006),
            card("jaw_low", [(122, 662), (146, 664), (152, 690), (142, 716), (114, 730), (82, 727), (58, 704), (72, 703), (82, 710), (86, 697), (98, 705), (106, 688), (118, 692)], .084, "dark", bevel=.006),
            card("lever", [(91, 574), (101, 572), (106, 602), (82, 604)], .046, "slate", bevel=.004)]
    spin = lambda name, x, y, r, half_, key: rod(name, (P(x, 0)[0], -half_, P(0, y)[1]), (P(x, 0)[0], half_, P(0, y)[1]), r, key, 20, .005)
    made += [spin("pivot", 138, 637, .046, .100, "shell"), spin("pivot_in", 138, 637, .026, .106, "slate"), spin("pin", 118, 611, .032, .054, "slate"), spin("pin_in", 118, 611, .017, .060, "steel"),
             spin("pin", 141, 672, .032, .054, "slate"), spin("pin_in", 141, 672, .017, .060, "steel"), spin("pin", 97, 580, .012, .030, "steel"), spin("pin", 64, 612, .009, .046, "steel"), spin("pin", 212, 680, .016, .040, "shell")]
    X = lambda x, y, h=0.0: V((P(x, 0)[0], h, P(0, y)[1]))
    made += [rod("rod", X(97, 580), X(136, 566), .0095, "steel", 10), rod("cell", X(140, 564), X(190, 547), .030, "glow", 18), rod("cell_cap", X(130, 567), X(152, 560), .036, "ash", 18, .006), rod("cell_cap", X(182, 550), X(200, 544), .036, "ash", 18, .006),
             rod("cell_end", X(198, 544), X(208, 541), .024, "slate", 14), pipe("hose", [X(206, 542), X(222, 543), X(232, 556), X(233, 576)], .0115, "ash", 8, 4),
             rod("piston", X(206, 682), X(166, 698), .021, "dark", 14), rod("rod", X(168, 697), X(138, 710), .010, "steel", 10)]
    for k in (1, -1):
        made += [slab("vent", octo(.0055, .026, .003), .001, "slate", X(x, y, .0862 * -k), (0, -k, 0), (k, 0, .26), bevel=0) for x, y in ((174, 612), (189, 608))]
        made += [bolt(X(x, y, -.0855 * k), (0, -k, 0), .0075) for x, y in ((147, 600), (211, 583))]
        made.append(slab("pivot_slot", rect(.020, .0038), .001, "dark", X(138, 637, -.1062 * k), (0, -k, 0), (.4 * k, 0, .9), bevel=0))
    return made


# ---------- 鬼 ----------

FRONT = [(230, .235), (250, .262), (285, .320), (310, .347), (340, .376), (380, .404), (420, .414), (450, .402), (480, .418), (510, .418), (540, .402), (585, .368), (620, .350)]  # 横の絵の、面の中心線。(y の px, 首から前への長さ)
WIDTH = [(230, .392), (300, .412), (450, .412), (525, .352), (590, .305), (620, .29)]  # 面の横幅の半分


def _at(table, y):
    for (a, p), (b, q) in zip(table, table[1:]):
        if y <= b:
            return p + (q - p) * max(0, (y - a) / (b - a))
    return table[-1][1]


def mask(x, y, lift=0.0):
    """鬼の面の曲面。正面の px の位置の点と外向き。"""
    def f(x, y):
        w = _at(WIDTH, y)
        s = max(-.985, min(.985, (x - 405) * PX / w))
        return V((s * w, -_at(FRONT, y) * math.sqrt(1 - s * s), (972 - y) * PX))
    p = f(x, y)
    n = (f(x + 3, y) - f(x - 3, y)).cross(f(x, y - 3) - f(x, y + 3)).normalized()
    return p + n * lift, n


def skin(name, px, key, hi, lo=-.012, cols=5, rows=1):
    """鬼の面に沿う板。hi は高さか、(x, y) から高さを返す式。patch と同じく、x について 1 区間の形だけ。"""
    poly = [(x, -y) for x, y in px]
    x0, x1 = min(p[0] for p in poly) + .05, max(p[0] for p in poly) - .05
    xs = sorted({round(x0 + (x1 - x0) * i / cols, 2) for i in range(cols + 1)} | {round(min(x1, max(x0, p[0])), 2) for p in poly})
    rise = hi if callable(hi) else lambda x, y: hi
    bm, grid, flat_ = bmesh.new(), [], {}
    for x in xs:
        a, b = _edge(poly, x, min), _edge(poly, x, max)
        col = []
        for j in range(rows + 1):
            y = -(a + (b - a) * j / rows)
            v = bm.verts.new(mask(x, y, rise(x, y))[0])
            flat_[v] = (x, y)
            col.append(v)
        grid.append(col)
    for a, b in zip(grid, grid[1:]):
        for j in range(rows):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    loop = [c[0] for c in grid] + grid[-1][1:] + [c[-1] for c in grid[-2::-1]] + grid[0][-2:0:-1]
    low = [bm.verts.new(mask(*flat_[v], lo)[0]) for v in loop]
    for i in range(len(loop)):
        j = (i + 1) % len(loop)
        bm.faces.new((low[i], low[j], loop[j], loop[i]))
    return obj(name, bm, key, 32, recalc=False)


def loft(name, path, radii, key, seg=8, flat_=1.0, up=(0, -1, 0)):
    """太さの変わる棒。角、牙に使う。flat_ は横幅に対する厚み。"""
    path = [V(p) for p in path]
    bm, rings = bmesh.new(), []
    for i, (p, r) in enumerate(zip(path, radii)):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        a = t.cross(V(up)).normalized()
        b = a.cross(t)
        rings.append([bm.verts.new(p + a * r * math.cos(2 * math.pi * (k + .5) / seg) + b * r * flat_ * math.sin(2 * math.pi * (k + .5) / seg)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    return obj(name, bm, key, 40)


def streak(name, px, key, w, lift, h=.003):
    """鬼の面に沿う細い線。"""
    q = [mask(x, y, lift) for x, y in px]
    return sweep(name, [p for p, _ in q], rect(h, w), key, [n for _, n in q])


def on_mask(name, x, y, lift, w, h, d, key, turn=0.0, **k):
    p, n = mask(x, y, lift)
    side_ = V((0, 0, 1)).cross(n).normalized()
    up = n.cross(side_)
    return slab(name, rect(w / 2, h / 2), d, key, p, n, side_ * math.cos(turn) + up * math.sin(turn), **k)


def oni_visor():
    ridge = lambda x, y: .020 + .012 * max(0, 1 - (x - 405) / 45)
    half = [skin("base", [(405, 385), (462, 380), (540, 372), (572, 392), (588, 412), (582, 440), (563, 462), (556, 520), (520, 548), (478, 572), (440, 588), (405, 590)], "dark", .002, -.022, 10, 5),
            skin("mouth", [(405, 500), (440, 496), (478, 488), (480, 545), (405, 548)], "dark", .016, cols=4),  # 動物の口元を隠す
            skin("forehead", [(405, 281), (432, 283), (452, 287), (447, 328), (437, 345), (430, 360), (405, 378)], "dark", ridge, cols=4, rows=2),
            skin("brow", [(405, 376), (430, 359), (437, 344), (450, 334), (453, 288), (464, 267), (472, 266), (480, 276), (476, 306), (488, 338), (492, 350), (487, 363), (465, 379), (459, 401), (452, 414), (405, 433)], "shell", lambda x, y: .034 + .016 * max(0, 1 - (x - 405) / 40), cols=7, rows=2),
            skin("temple", [(484, 334), (500, 322), (542, 302), (576, 352), (571, 393), (556, 402), (546, 396), (538, 379), (527, 378), (461, 401), (466, 377), (487, 362)], "dark", lambda x, y: .026 + .016 * max(0, 1 - abs(y - 362) / 40), cols=7, rows=3),
            skin("strip", [(466, 377), (488, 363), (487, 370), (467, 385)], "glow", .044, .02, 2),
            skin("eye", [(405, 430), (452, 411), (533, 379), (513, 415), (456, 433), (433, 452), (421, 441), (405, 446)], "glow", .010, -.004, 9),
            skin("lid", [(532, 380), (545, 386), (552, 402), (531, 431), (508, 443), (460, 443), (444, 446), (456, 433), (513, 415)], "dark", .024, cols=7),
            skin("cheek", [(572, 394), (590, 412), (581, 441), (531, 485), (519, 482), (506, 444), (529, 432), (550, 403)], "shell", lambda x, y: .030 + .012 * max(0, 1 - abs(y - 447) / 34), cols=6, rows=2),
            skin("muzzle", [(405, 455), (431, 450), (456, 444), (506, 443), (526, 464), (520, 483), (506, 485), (497, 476), (478, 474), (464, 492), (455, 499), (435, 506), (405, 507)], "dark", lambda x, y: .052 - .022 * max(0, (x - 440) / 80), cols=8, rows=2),
            skin("jaw_side", [(478, 541), (488, 512), (504, 492), (533, 486), (562, 466), (556, 522), (540, 534), (506, 550)], "dark", .018, cols=5), streak("jaw_led", [(521, 487), (513, 504), (500, 513)], "glow", .0055, .020),
            skin("jaw", [(405, 541), (432, 541), (450, 556), (470, 554), (480, 541), (506, 548), (482, 570), (455, 580), (433, 595), (405, 595)], "dark", lambda x, y: .046 - .020 * max(0, (x - 430) / 70), -.012, 6, 2),
            skin("chin", [(405, 557), (425, 557), (437, 580), (431, 591), (405, 591)], "slate", .058, .03, 3)]
    half += [on_mask("notch", 569, 357, .029, .007, .022, .003, "slate", -.35, bevel=0), on_mask("notch", 572, 412, .034, .024, .016, .002, "ash", .5, bevel=0), on_mask("notch", 443, 341, .021, .020, .009, .004, "dark", .5, bevel=0)]
    # 牙と歯
    tooth = lambda name, pts, r, lift, seg=8: loft(name, [mask(x, y, lift)[0] for x, y in pts], r, "shell", seg)
    half += [tooth("fang", [(478, 484), (489, 499), (500, 517), (514, 533)], (.030, .026, .016, .002), .046, 9), tooth("canine", [(451, 498), (449, 512), (441, 531)], (.019, .015, .002), .030), tooth("canine", [(465, 552), (466, 534), (461, 513)], (.021, .016, .002), .028),
             tooth("point", [(434, 504), (433, 512), (430, 520)], (.014, .012, .003), .030, 6), tooth("point", [(430, 545), (430, 538), (427, 530)], (.014, .012, .003), .028, 6)]
    half += [on_mask("tooth", x, y, .014, .023, .026, .026, "shell", bevel=.004) for x, y in ((411.5, 511), (422.5, 511), (411.5, 538), (422.5, 538))]
    # 角
    q = [at_side(890, 336), at_side(873, 288), at_side(859, 232), at_side(861, 168), at_side(876, 134)]
    X = [(x - 405) * PX for x in (509, 517, 531, 546, 547)]
    path = [V((x, p.y, p.z)) for x, p in zip(X, q)]
    half += [loft("horn", path, (.056, .047, .034, .024, .003), "dark", 6, 1.05), loft("horn_seat", [path[0] - (path[1] - path[0]) * .20, path[0] + (path[1] - path[0]) * .02, path[0] + (path[1] - path[0]) * .22], (.066, .076, .068), "slate", 6),
             loft("horn_led", [path[0] + (path[1] - path[0]) * .5 + V((-.050, .030, 0)), path[1] + V((-.040, .026, .01)), path[2] + V((-.024, .024, 0)), path[2] + (path[3] - path[2]) * .45 + V((-.012, .018, 0))], (.024, .026, .020, .004), "glow", 6)]
    d = (path[1] - path[0]).normalized()
    n = (V((-.12, -1, 0)) - d * V((-.12, -1, 0)).dot(d)).normalized()
    half.append(slab("horn_mark", rect(.007, .022), .008, "glow", path[0] + d * .042 + n * .048, n, d.cross(n), bevel=0))
    nose = [card("nose", [(390, 440), (420, 440), (433, 458), (440, 469), (436, 478), (405, 492), (374, 478), (370, 469), (377, 458)], .068, "slate", -.440, bevel=.008, top=.80),
            card("nose_ridge", [(391, 443), (405, 449), (419, 443), (417, 474), (405, 480), (393, 474)], .012, "ash", -.476, bevel=.003, top=.85)]
    return half + mirror(half) + nose


def oni_headset():
    C, X = V((.394, .0385, 1.201)), V((1, 0, 0))
    m = V((0, math.cos(math.radians(45)), math.sin(math.radians(45))))
    yz = lambda x, y: at_side(x, y)[1:]
    half = ears(C, [("cushion", [(.112, 0), (.131, .008), (.131, .048), (.122, .060), (.100, .062)], "dark", 28), ("ring", [(.106, .056), (.106, .076), (.098, .088), (.080, .092), (.074, .082)], "shell", 30), ("dial", [(.0745, .070), (.0745, .084), (.070, .088), (.010, .088)], "dark", 26)])
    half += [slab("bar", rect(.066, .016), .003, "slate", C + X * .0865, X, m, bevel=0), slab("bar_led", rect(.040, .0065), .005, "glow", C + X * .088, X, m, bevel=0)]
    lean = dict(conv=yz, lean=.20)
    half += [side("blade_shell", [(1036, 350), (1085, 305), (1088, 328), (1063, 358), (1049, 367), (1037, 364)], .034, "shell", .447, bevel=.004, top=.95, **lean),
             side("blade_dark", [(1085, 306), (1156, 236), (1157, 259), (1098, 337), (1100, 358), (1078, 393), (1064, 383), (1070, 367), (1062, 357), (1087, 330)], .026, "dark", .452, bevel=.004, top=.96, **lean),
             side("blade_edge", [(1155, 237), (1176, 219), (1173, 254), (1101, 351), (1097, 337), (1156, 259)], .010, "glow", .484, bevel=.002, **lean),
             side("jaw_clamp", [(973, 442), (982, 451), (1003, 468), (980, 483), (950, 494), (938, 484), (945, 464)], .026, "shell", .392, .24, conv=yz, bevel=.005, top=.94), side("jaw_pad", [(972, 450), (990, 462), (984, 471), (970, 459)], .010, "dark", .416, .24, conv=yz, bevel=.002)]
    half += [slab("lug", octo(.018, .012, .004), .034, "slate", C + V((.026, -.112, .066)), X, (0, 1, .9), bevel=.003)]
    return half + mirror(half), None, None


def fold(name, px, depth, key, y0, k=.66, lift=0.0, **more):
    """背中の絵(右半分)の羽。外へ行くほど後ろへ開く。y0 は背骨(x=1595)での前後の位置。"""
    p = [((x - 1595) * PX, (972 - y) * PX) for x, y in px]
    cx, cz = center(p)
    s = math.hypot(1, k)
    n = V((-k, 1, 0)) / s
    return slab(name, [(-(a - cx) * s, b - cz) for a, b in p], depth, key, V((cx, y0 + cx * k, cz)) + n * (lift - depth / 2), n, V((-1, -k, 0)) / s, **more)


def oni_backpack(trunk):
    half = [rear2("wing_box", [(1625, 566), (1652, 572), (1662, 612), (1678, 622), (1674, 646), (1656, 682), (1640, 689), (1618, 680)], .098, "dark", .180, bevel=.008, top=.88),
            rear2("box_led", [(1648, 640), (1655, 640), (1643, 669), (1636, 669)], .004, "glow", .2765, bevel=0), rear2("strap_plate", [(1640, 560), (1678, 556), (1684, 580), (1650, 590)], .030, "slate", .160, bevel=.004)]
    y0 = .190
    wings = [("dark", .024, 0, [(1637, 588), (1648, 575), (1675, 560), (1732, 537), (1738, 522), (1841, 464), (1838, 486), (1746, 553), (1733, 572), (1695, 592), (1668, 614), (1650, 610)]), ("shell", .034, .002, [(1674, 561), (1683, 543), (1730, 521), (1738, 524), (1730, 541), (1690, 565)]),
             ("glow", .009, 0, [(1694, 591), (1732, 571), (1745, 552), (1836, 486), (1840, 465), (1866, 451), (1851, 490), (1761, 560), (1746, 582), (1716, 603), (1693, 599)]),
             ("dark", .024, 0, [(1648, 655), (1668, 644), (1690, 657), (1700, 674), (1741, 689), (1826, 748), (1805, 753), (1720, 706), (1700, 706), (1675, 689), (1655, 673)]), ("shell", .034, .002, [(1689, 657), (1700, 653), (1746, 686), (1734, 693), (1696, 675)]),
             ("glow", .009, 0, [(1674, 687), (1700, 704), (1720, 704), (1806, 751), (1827, 747), (1847, 763), (1812, 768), (1722, 718), (1700, 719), (1682, 706)])]
    half += [fold("wing", px, depth, key, y0, .66, lift, bevel=0 if key == "glow" else .004) for key, depth, lift, px in wings]
    half += [fold("hinge", octo_px(1653, 594, 12, 10), .046, "slate", y0, bevel=.004), fold("hinge", octo_px(1662, 660, 11, 9), .046, "slate", y0, bevel=.004),
             fold("mark", [(1814, 482), (1817, 481), (1812, 497), (1809, 498)], .002, "slate", y0, lift=.0125, bevel=0), fold("mark", [(1788, 738), (1803, 734), (1804, 737), (1789, 741)], .002, "slate", y0, lift=.0125, bevel=0)]
    made = half + mirror(half)
    made += [rear2("spine", [(1572, 563), (1618, 563), (1631, 590), (1634, 640), (1624, 656), (1626, 682), (1617, 703), (1573, 703), (1564, 682), (1566, 656), (1556, 640), (1559, 590)], .132, "dark", .180, bevel=.010, top=.86),
             rear2("plate_top", [(1576, 568), (1614, 568), (1621, 582), (1615, 589), (1575, 589), (1569, 582)], .014, "slate", .306, bevel=.004, top=.94), rear2("plate", [(1572, 598), (1618, 598), (1623, 630), (1615, 650), (1575, 650), (1567, 630)], .014, "slate", .306, bevel=.004, top=.94),
             rear2("grill", [(1577, 660), (1613, 660), (1618, 698), (1572, 698)], .008, "ash", .306, bevel=.003)]
    made += [rear2("grill_bar", [(1580 - k, 667 + 6 * k), (1610 + k, 667 + 6 * k), (1610 + k, 670 + 6 * k), (1580 - k, 670 + 6 * k)], .002, "dark", .3142, bevel=0) for k in range(5)]
    made += [rear2("eye", [(1595 + s * 10, 603), (1595 + s * 13, 603), (1595 + s * 7, 612), (1595 + s * 4, 612)], .001, "dark", .3202, bevel=0) for s in (1, -1)]
    return made + straps(trunk)


octo_px = lambda x, y, w, h: [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]


def bent(points):
    """横の絵の (x, y) と、背中の絵の x を合わせた、尻尾の通る点。"""
    return [V(((1595 - b) * PX, (x - 1005) * PX, (972 - y) * PX)) for x, y, b in points]


def rise(d):
    """尻尾の進む向き d に直角で、上を向く向き。"""
    return (V((0, 0, 1)) - d * d.z).normalized()


def oni_tail():
    p = bent([(1124, 774, 1595), (1156, 806, 1596), (1176, 840, 1600), (1193, 868, 1608), (1216, 892, 1628), (1245, 907, 1660), (1275, 908, 1698), (1303, 893, 1737), (1324, 870, 1769)])
    cut, parts = [1, 3, 5, 7], [root_ring(p[0], .080)]
    for i in range(8):
        a, b = p[i], p[i + 1]
        d, L = (b - a).normalized(), (b - a).length
        if i in cut:
            parts.append([])
        g = parts[-1]
        up = rise(d)
        g += [rod("core", a - d * .010, b, .026, "ash", 10, .001), rod("ring", a + d * L * .22, a + d * L * .86, .041 - .001 * i, "dark", 10, .005, .036 - .001 * i),
              blade_card("fin", [(L * .30, .034), (L * .52, .064), (L * 1.02, .068), (L * .86, .054), (L * .80, .034)], a, d, up, .020, "slate", .003)]
        n = d.cross(up)
        g += [slab("slot", rect(L * .18, .006), .004, "slate", a + d * L * .56 + n * k * .0375, n * k, d, bevel=0) for k in (1, -1)]
    c, d = p[8], (p[8] - p[7]).normalized()
    h = V((d.x, d.y, 0)).normalized()
    up, g = V((0, 0, 1)), parts[-1]
    on = lambda q: [(u * PX * 1.12, v * PX) for u, v in q]
    n = h.cross(up)
    g += [blade_card("scythe", on([(-7, 106), (10, 92), (26, 72), (38, 46), (43, 16), (41, -10), (31, -38), (27, -22), (18, -10), (6, 14), (4, 36), (4, 68)]), c, h, up, .012, "glow", .002),
          blade_card("mount", on([(-20, 14), (-12, 26), (2, 14), (17, 50), (25, 24), (21, -8), (10, -20), (-9, -10)]), c, h, up, .044, "dark", .005), rod("pivot", c - n * .030, c + n * .030, .018, "steel", 14)]
    return parts, [p[i] for i in cut] + [c]


def oni_shuriken():
    c, X = V((.474, 0, .779)), V((1, 0, 0))
    N = V((1, -.24, 0)).normalized()  # 刃の輪は、正面からも形が見えるように少し傾ける
    made = [tube_ring("cuff", .420, .508, .078, .104, "dark"), hoop("cuff_led", (.436, 0, .779), X, .1045, .0012, .0040, "glow", 28), hoop("ring", c, N, .132, .0065, .0040, "edge", 40), hoop("ring_in", c, N, .120, .0040, .0030, "glow", 36)]
    pt = lambda r, t: (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
    for k in range(8):
        t, big = 45 * k, 1.0 if k % 2 == 0 else .88
        made.append(slab("blade", [pt(.134, t), pt(.160, t + 4), pt(.184 * big, t + 2), pt(.216 * big, t - 10), pt(.200 * big, t + 9), pt(.170, t + 20), pt(.152, t + 26), pt(.156, t + 34), pt(.134, t + 38)], .006, "glow", c - N * .003, N, (.24, 1, 0), bevel=0))
    made += [slab("clip", octo(.030, .022, .006), .010, "slate", c + V((-.018, -.101, 0)), (0, -1, 0), X, bevel=.003)]
    return made


def oni_katar():
    made = [tube_ring("cuff", -.518, -.430, .078, .098, "dark"), tube_ring("cuff_shell", -.434, -.386, .080, .104, "shell"), tube_ring("cuff_rim", -.520, -.504, .078, .101, "slate"),
            card("plate", [(180, 564), (204, 553), (245, 555), (240, 570), (226, 594), (190, 594), (174, 585)], .150, "shell", bevel=.008, top=.92),
            card("plate_low", [(188, 586), (226, 584), (222, 600), (196, 600)], .206, "shell", bevel=.006),
            card("guard", [(132, 566), (150, 555), (196, 545), (207, 556), (184, 564), (185, 574), (174, 588), (146, 590), (137, 578)], .164, "dark", bevel=.008, top=.92),
            card("guard_top", [(170, 552), (196, 545), (236, 548), (238, 557), (200, 558)], .090, "slate", bevel=.004), card("mark", [(163, 552), (172, 550), (174, 556), (166, 558)], .168, "glow", bevel=0)]
    for y in (-.046, .046):
        made += [card("blade", [(146, 562), (62, 571), (24, 589), (20, 593), (60, 588), (146, 582)], .016, "glow", y, bevel=.003), card("blade_ridge", [(146, 570), (66, 577), (40, 586), (68, 582), (146, 575)], .021, "edge", y, bevel=0)]
    return made


# ---------- 80 年代 ----------

def retro_visor():
    outer = [(405, 326), (470, 326), (550, 329), (580, 344), (592, 390), (587, 455), (562, 474), (468, 477), (430, 453), (405, 452)]
    inner = [(405, 348), (470, 350), (538, 354), (549, 363), (552, 395), (549, 444), (538, 452), (468, 456), (432, 435), (405, 433)]
    on = lambda q: [(arc(x), z) for x, z in (P(*p) for p in q)]
    made = [rim("case", on(outer), on(inner), "shell", ((.04, -.030), (0, .022), (.10, .036), (.52, .038), (.62, .034), (.74, .036), (1, .004)), .050),
            plate("visor_screen", [(810 - x, y) for x, y in inner[:0:-1]] + inner, "screen", None, .006, 26, 8, True)]
    # 差し込んだカートリッジ
    Y = -.3315
    made += [card("cartridge", [(323, 263), (326, 260), (334, 260), (334, 263), (340, 263), (340, 260), (471, 260), (471, 263), (478, 263), (478, 260), (484, 260), (487, 263), (487, 345), (323, 345)], .074, "shell", Y, bevel=.003),
             card("label", [(390, 262), (462, 262), (462, 312), (460, 315), (392, 315), (390, 312)], .006, "shell", Y - .039, bevel=.002), card("label_in", [(394, 266), (458, 266), (458, 311), (394, 311)], .001, "steel", Y - .0425, bevel=0), card("well", [(350, 262), (381, 262), (381, 330), (350, 330)], .002, "ash", Y - .0375, bevel=0)]
    made += [card("rib", [(351, 264 + 7 * k), (380, 264 + 7 * k), (380, 268.5 + 7 * k), (351, 268.5 + 7 * k)], .006, "shell", Y - .038, bevel=0) for k in range(9)]
    made += [card("notch", [(x, 274 + 7 * k), (x + 8, 274 + 7 * k), (x + 8, 276.5 + 7 * k), (x, 276.5 + 7 * k)], .078, "ash", Y, bevel=0) for k in range(4) for x in (322.4, 479.6)]
    for x, key in ((517, "steel"), (537, "glow")):
        p, n = spot(x, 330, .006)
        made.append(slab("button", rect(.015, .010), .018, key, p, (0, 0, 1), (1, 0, 0), bevel=.003))
    yz = lambda x, y: at_side(x, y)[1:]
    half = [side("arm", [(882, 380), (893, 370), (985, 370), (985, 440), (893, 440), (882, 428)], .034, "shell", .404, .14, conv=yz, bevel=.006, top=.95)]
    half += [side("arm_slot", octo_px(x, 405, 1.8, 17), .002, "dark", .4395 + (930 - x) * -.0003, .14, conv=yz, bevel=0) for x in (902, 911, 920)]
    for x, y in ((575, 360), (575, 447)):
        p, n = spot(x, y, .035)
        half.append(bolt(p, n, .0085))
    return made + half + mirror(half)


def retro_headset():
    C, X = V((.386, .006, 1.190)), V((1, 0, 0))
    half = ears(C, [("cushion", [(.112, -.010), (.158, -.004), (.170, .014), (.170, .040), (.158, .056), (.130, .060)], "dark", 30), ("cup", [(.148, .050), (.148, .082), (.136, .106), (.116, .112), (.112, .106)], "shell", 32), ("dial", [(.100, .100), (.100, .120), (.094, .126), (.010, .126)], "dark", 28)])
    half.append(lathe("dial_led", [(.113, .100), (.113, .116), (.108, .119), (.100, .118)], "glow", C, X, 32, False))
    for col, count in enumerate((4, 7, 3, 6)):  # 棒グラフ。下の 3 段は、もう 1 つの光の色
        for row in range(count):
            half.append(slab("eq", rect(.0135, .0045), .0025, "amber" if row < 3 else "glow", C + V((.1255, (979 + 17 * col - 1005) * PX, -.044 + .0150 * row)), X, (0, 1, 0), bevel=0))
    line_ = [V(q) for q in ((.452, -.014, 1.350), (.440, -.024, 1.392), (.400, -.044, 1.458), (.340, -.064, 1.524), (.264, -.086, 1.580), (.180, -.101, 1.614), (.092, -.109, 1.634), (0, -.111, 1.640))]
    whole = curve(line_ + [V((-q.x, q.y, q.z)) for q in line_[-2::-1]], 3)
    ups = [V((q.x, 0, q.z - 1.18)).normalized() for q in whole]
    n = len(whole)
    made = [sweep("band", whole[5:n - 5], [(-.058, -.004), (-.062, .010), (-.050, .030), (0, .036), (.050, .030), (.062, .010), (.058, -.004)], "dark", ups[5:n - 5]),
            sweep("band_pad", [q - u * .010 for q, u in zip(whole, ups)][8:n - 8], [(-.050, .006), (.050, .006), (.050, -.020), (.034, -.034), (-.034, -.034), (-.050, -.020)], "slate", ups[8:n - 8])]
    t = (whole[6] - whole[3]).normalized()
    half += [slab("clamp", octo(.034, .060, .008), .058, "shell", whole[5] - ups[5] * .020, ups[5], t, bevel=.007, top=.95), sweep("strut", whole[:5], rect(.036, .010), "steel", ups[:5]),
             slab("yoke", octo(.046, .046, .010), .048, "shell", (.418, -.008, 1.338), (1, 0, .10), (0, 1, .15), bevel=.006, top=.92), slab("arm", octo(.034, .040, .006), .040, "shell", C + V((.066, -.012, .146)), (1, 0, .10), (0, 1, .10), bevel=.004)]
    a, b = V((.452, .103, 1.335)), V((.522, .152, 1.622))
    d, L = (b - a).normalized(), (b - a).length
    half += [rod("antenna_base", a - d * .030, a + d * .044, .019, "shell", 12, .004, .021), rod("antenna", a, a + d * L * .50, .0115, "steel", 10, .002), rod("antenna_thin", a + d * L * .48, b, .0065, "steel", 8, .001), rod("antenna_tip", b - d * .036, b + d * .014, .0125, "steel", 10, .005)]
    return made + half + mirror(half), None, None


def retro_backpack(trunk):
    Y = .378
    face = lambda name, px, depth, key, lift=0.0, **k: rear2(name, px, depth, key, Y + lift, **k)
    box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    at = lambda x, y, lift=0.0: V((B(x, y)[0], Y + lift, B(x, y)[1]))
    D = V((0, 1, 0))
    made = [rear2("case", [(1464, 586), (1472, 578), (1718, 578), (1726, 586), (1726, 700), (1700, 706), (1672, 728), (1652, 753), (1538, 753), (1518, 728), (1490, 706), (1464, 700)], .182, "shell", Y - .182, bevel=.010, top=.985),
            rear2("base", box(1490, 590, 1700, 700), .050, "dark", .165, bevel=0), face("seam", box(1466, 616.6, 1724, 618), .001, "ash", bevel=0), face("window", box(1515, 588, 1651, 611), .003, "dark", bevel=0), face("meter", box(1521, 592, 1550, 607), .002, "glow", .0035, bevel=0),
            face("scale", box(1562, 598.8, 1644, 600.6), .002, "amber", .0035, bevel=0), face("needle", box(1608, 591, 1610.5, 609), .003, "glow", .0040, bevel=0), face("key", box(1477, 589, 1492, 597), .006, "steel", bevel=0), face("key", box(1493, 589, 1505, 597), .006, "glow", bevel=0), face("key", box(1477, 601, 1505, 609), .006, "steel", bevel=0),
            face("deck", box(1551, 628, 1641, 697), .008, "shell", bevel=.003), face("tape", box(1560, 639, 1631, 675), .002, "dark", .008, bevel=0), face("tape_mark", [(1590, 650), (1602, 650), (1600, 661), (1602, 670), (1590, 670), (1592, 661)], .002, "glow", .010, bevel=0),
            face("tab", [(1575, 683), (1613, 683), (1620, 695), (1568, 695)], .003, "steel", .008, bevel=0), face("keys", box(1556, 704, 1634, 724), .002, "dark", bevel=0), face("foot", box(1560, 737, 1626, 752), .002, "ash", bevel=0)]
    made += [face("play", box(1558 + 15.1 * k, 706, 1571.5 + 15.1 * k, 722), .009, "steel" if k else "glow", .001, bevel=0) for k in range(5)]
    made += [hoop("reel", at(x, 661, .0105), D, .0165, .0055, .0012, key, 12) for x, key in ((1573, "glow"), (1618, "amber"))]
    made += [lathe("knob", [(r, 0), (r, .016), (r - .003, .019)], "steel", at(x, y), D, 10) for x, y, r in ((1670, 600, .020), (1703, 600, .026), (1535, 710, .013), (1657, 710, .013))]
    made += [face("tick", box(x, y, x + 1.6, y + 7), .001, "dark", .0192, bevel=0) for x, y in ((1669, 591), (1703, 588))]
    for x in (1508, 1684):
        made += [lathe("speaker", [(.074, 0), (.074, .006), (.068, .010), (.062, .008), (.060, .002)], "steel", at(x, 661), D, 20, False), lathe("cone", [(.061, .003), (.054, .007), (.048, .003), (.022, .0015), (.021, .006), (.012, .011)], "dark", at(x, 661), D, 16)]
    for x in (1475, 1715):
        made += [bolt(at(x, y), D, .0065) for y in (628, 692)]
    # 取っ手
    y = .290
    made += [slab("handle", rect(.022, .040), .072, "steel", (B(x, 0)[0], y, B(0, 584)[1]), (0, 0, 1), (1, 0, 0), bevel=.004) for x in (1523, 1668)]
    made += [rod("grip", (B(1535, 0)[0], y, B(0, 549)[1]), (B(1656, 0)[0], y, B(0, 549)[1]), .023, "dark", 10, .005), rod("grip_bar", (B(1519, 0)[0], y, B(0, 549)[1]), (B(1672, 0)[0], y, B(0, 549)[1]), .013, "steel", 8)]
    made += [slab("top_key", rect(.011, .009), .012, "steel", (B(x, 0)[0], .250, B(0, 579)[1]), (0, 0, 1), (1, 0, 0), bevel=0) for x in (1547, 1566, 1585)]
    # 横の板と、下のラッパ
    half = [slab("side_plate", octo(.045, .060, .008), .008, "shell", (.279, .285, .656), (1, 0, 0), (0, 1, 0), bevel=.003)] + [bolt(V((.287, .285 + a, .656 + b)), (1, 0, 0), .006) for a in (.030, -.030) for b in (.044, -.044)]
    half += [slab("side_slot", rect(.036, .003), .001, "dark", (.2795, .290, .815 - .013 * k), (1, 0, 0), (0, 1, 0), bevel=0) for k in range(4)]
    a, d = V((.186, .284, .560)), V((.34, .62, -.70)).normalized()
    half += [lathe("horn", [(.052, -.02), (.060, .012), (.082, .066), (.086, .110), (.083, .116), (.071, .116), (.064, .066)], "ash", a, d, 20, False), lathe("horn_in", [(.065, .070), (.010, .054)], "dark", a, d, 16), hoop("horn_seam", a + d * .066, d, .0830, .0014, .0018, "dark", 20)]
    return made + half + mirror(half) + straps(trunk)


def retro_tail():
    p = bent([(1124, 793, 1596), (1152, 816, 1600), (1170, 845, 1607), (1190, 873, 1622), (1213, 893, 1648), (1240, 902, 1682), (1268, 896, 1722), (1290, 880, 1757), (1381, 787, 1866)])
    cut, parts = [1, 3, 5, 7], [root_ring(p[0], .066, "shell")]
    for i in range(7):
        a, b = p[i], p[i + 1]
        d, L = (b - a).normalized(), (b - a).length
        if i in cut:
            parts.append([])
        parts[-1] += [rod("core", a - d * .008, b + d * .004, .031, "steel", 12, .001), lathe("ring", [(.034, L * .08), (.040, L * .20), (.041, L * .50), (.040, L * .80), (.034, L * .92)], "dark", a, d, 18)]
    a, b = p[7], p[8]
    d, L = (b - a).normalized(), (b - a).length
    lap = lambda name, key, prof, seg=22: lathe(name, prof, key, a, d, seg)
    parts.append([rod("core", a - d * .010, a + d * .03, .031, "dark", 14, .001), lap("collar", "shell", [(.040, .010), (.050, .016), (.050, .034), (.046, .038)]), lap("led_a", "amber", [(.047, .036), (.047, .052)]), lap("collar", "shell", [(.046, .050), (.050, .054), (.050, .066), (.046, .070)]), lap("led_b", "glow", [(.047, .068), (.047, .084)]),
                  lap("body", "shell", [(.046, .082), (.052, .088), (.052, .164), (.046, .172), (.030, .174)]), lap("nut", "steel", [(.034, .170), (.036, .176), (.036, .188), (.020, .192)], 16), lap("plug", "steel", [(.0185, .188), (.0185, L - .060), (.012, L - .054), (.012, L - .046), (.021, L - .034), (.012, L - .008), (.003, L)], 16),
                  lap("plug_ring", "dark", [(.0192, .232), (.0192, .240)], 16), lap("plug_ring", "dark", [(.0192, L - .084), (.0192, L - .076)], 16)])
    return parts, [p[i] for i in cut] + [b]


def retro_turntable():
    X, n = V((1, 0, 0)), V((0, -.76, .65)).normalized()
    c, up = V((.434, 0, .779)) + n * .098, V((0, .65, .76)).normalized()
    at = lambda u, v, h=0.0: c + X * u + up * v + n * (.040 + h)
    made = [tube_ring("cuff", .366, .512, .080, .102, "dark"), hoop("cuff_led", (.384, 0, .779), X, .1025, .0012, .0040, "amber", 30), hoop("cuff_led", (.494, 0, .779), X, .1025, .0012, .0040, "amber", 30), slab("clip", octo(.040, .030, .006), .014, "slate", V((.439, .100, .800)), (0, 1, .2), X, bevel=.003),
            slab("deck", octo(.098, .086, .010), .040, "shell", c, n, X, bevel=.007), lathe("platter_led", [(.074, 0), (.074, .006), (.066, .008)], "amber", at(-.014, .004), n, 30), lathe("record", [(.069, .004), (.069, .012), (.066, .013), (.004, .013)], "dark", at(-.014, .004), n, 28),
            lathe("label", [(.024, .012), (.024, .0145)], "amber", at(-.014, .004), n, 18), lathe("pin", [(.004, .014), (.004, .020)], "steel", at(-.014, .004), n, 8)]
    made += [hoop("groove", at(-.014, .004, .0132), n, r, .0008, .0006, "slate", 24) for r in (.036, .050)]
    made += [lathe("arm_base", [(.019, 0), (.019, .014), (.014, .018)], "steel", at(.074, .056), n, 14), pipe("arm", [at(.076, .070, .026), at(.066, .030, .026), at(.050, -.006, .024), at(.026, -.022, .020)], .0040, "steel", 7, 3), rod("arm_weight", at(.077, .062, .026), at(.084, .092, .026), .0110, "ash", 10, .003), slab("arm_head", rect(.014, .007), .010, "ash", at(.020, -.026, .014), n, X * .85 + up * .5, bevel=.002)]
    made += [lathe("button", [(.010, 0), (.010, .005), (.007, .007)], key, at(u, v), n, 12) for u, v, key in ((-.082, .070, "glow"), (-.082, -.066, "amber"))]
    made += [slab("key", rect(.009, .005), .004, key, at(u, v), n, X, bevel=0) for u, v, key in ((.052, -.072, "glow"), (.080, .010, "amber"))] + [slab("fader", rect(.003, .026), .001, "dark", at(.081, -.040), n, X, bevel=0), slab("fader_key", rect(.009, .005), .007, "steel", at(.081, -.030), n, X, bevel=.001)]
    return made


def retro_blaster():
    X, z = V((-1, 0, 0)), 607
    px = lambda x: (x - 405) * PX
    Zc = (972 - z) * PX
    made = [card("body", [(158, 566), (166, 558), (233, 558), (241, 566), (241, 653), (233, 661), (166, 661), (158, 653)], .212, "shell", bevel=.012), rod("collar", (px(162), 0, Zc), (px(147), 0, Zc), .110, "dark", 26, .006), rod("hub", (px(148), 0, Zc), (px(90), 0, Zc), .036, "dark", 14),
            card("grip", [(156, 568), (161, 549), (222, 553), (224, 568)], .110, "shell", bevel=.006), card("key_a", [(168, 552), (171, 541), (188, 543), (188, 553)], .046, "amber", bevel=.003), card("key_b", [(196, 554), (198, 546), (216, 548), (216, 556)], .046, "glow", bevel=.003)]
    for k in range(6):
        t = math.radians(60 * k)
        c = V((0, -.066 * math.cos(t), Zc + .066 * math.sin(t)))
        at = lambda x: V((px(x), c.y, c.z))
        made += [rod("barrel", at(148), at(98), .0315, "dark", 14, .002), rod("barrel_led", at(99), at(91), .0305, "glow", 14, .001), lathe("muzzle", [(.0315, 0), (.0315, .024), (.028, .029), (.020, .029), (.018, .012), (.004, .010)], "slate", at(91.5), X, 14)]
        out = V((0, -math.cos(t), math.sin(t)))
        made.append(slab("barrel_slot", octo(.028, .0065, .005), .004, "glow" if k in (0, 3) else "slate", at(125) + out * .0295, out, X, bevel=0))
    for k in (1, -1):
        y = -.106 * k
        at = lambda x, q: V((px(x), y, (972 - q) * PX))
        D = V((0, -k, 0))
        made += [slab("mark_seat", octo(.026, .036, .006), .003, "dark", at(170, 607), D, (k, 0, 0), bevel=0), slab("mark", rect(.013, .013), .006, "glow", at(170, 607), D, (k, 0, 0), bevel=0), slab("vent", octo(.042, .033, .006), .004, "dark", at(220, 607), D, (k, 0, 0), bevel=0)]
        made += [slab("vent_slot", rect(.0028, .018), .002, "slate", at(208 + 8 * i, 607) + D * .004, D, (k, 0, 0), bevel=0) for i in range(4)] + [bolt(at(x, q), D, .0065) for x, q in ((168, 584), (228, 584), (168, 632), (228, 632))]
        made.append(slab("cover", octo(.046, .018, .006), .004, "shell", at(200, 649), D, (k, 0, 0), bevel=.001))
    return made


SETS = {
    "seraph": lambda trunk: ({
        "visor_seraph_hud_01": (seraph_visor(), "socket_face_eyes"), "headset_seraph_halo_01": (seraph_headset(), "socket_head_top"), "backpack_seraph_quad_01": (seraph_backpack(trunk), "socket_back"),
        "wrist_seraph_aegis_01": (seraph_aegis(), "socket_hand_L"), "wrist_seraph_prong_01": (seraph_prong(), "socket_hand_R")}, "tail_seraph_stinger_01", seraph_tail(), .085),
    "siege": lambda trunk: ({
        "visor_siege_cage_01": (siege_visor(), "socket_face_eyes"), "headset_siege_beacon_01": (siege_headset(), "socket_head_top"), "backpack_siege_turbine_01": (siege_backpack(trunk), "socket_back"),
        "wrist_siege_saw_01": (siege_saw(), "socket_hand_L"), "wrist_siege_crusher_01": (siege_crusher(), "socket_hand_R")}, "tail_siege_pincer_01", siege_tail(), .100),
    "oni": lambda trunk: ({
        "visor_oni_fang_01": (oni_visor(), "socket_face_eyes"), "headset_oni_blade_01": (oni_headset(), "socket_head_top"), "backpack_oni_xwing_01": (oni_backpack(trunk), "socket_back"),
        "wrist_oni_shuriken_01": (oni_shuriken(), "socket_hand_L"), "wrist_oni_katar_01": (oni_katar(), "socket_hand_R")}, "tail_oni_scythe_01", oni_tail(), .100),
    "retro": lambda trunk: ({
        "visor_retro_cartridge_01": (retro_visor(), "socket_face_eyes"), "headset_retro_eq_01": (retro_headset(), "socket_head_top"), "backpack_retro_boombox_01": (retro_backpack(trunk), "socket_back"),
        "wrist_retro_turntable_01": (retro_turntable(), "socket_hand_L"), "wrist_retro_blaster_01": (retro_blaster(), "socket_hand_R")}, "tail_retro_jack_01", retro_tail(), .070),
}
# 腕を真横から動かしたときに、腕のまわりに回す角度、外へ傾ける角度、手の甲の側へ起こす角度(度)。止まった形は見本のまま
SWIVEL = {"wrist_siege_crusher_01": [105, 25],  # 下あごが腹に当たらない向きに
          "wrist_oni_shuriken_01": [22, 15, -13],  # 刃の輪の、体に近い側を逃がす
          "wrist_retro_blaster_01": [12, 4]}  # 箱の後ろの角を、曲げた腕から逃がす
TAIL_WAY = {"tail_seraph_stinger_01": {"lift": -1.0, "bend": .02}}  # 上へ巻いた尻尾を、頭の側へ曲げない。意味は tail-motion.js
REPLACES_HAND = {"wrist_siege_saw_01", "wrist_siege_crusher_01", "wrist_retro_blaster_01"}  # 手の代わりに付く装備
