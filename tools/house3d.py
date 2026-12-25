# Нужен пакет bpy (pip install bpy). Потом: python tools/house3d_compose.py <папка с final_*.png> assets/img/dom
# 3D-разрез дома для первого экрана prochistka-astana.kz. Координаты — пиксели схемы 960x690 (плоскость разреза y=0).
# Запуск: python scene.py clean|dirty|stoyak ширина сэмплы файл.png
import bpy, bmesh, math, sys, random, numpy as np
MODE, W, SPP, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
DIRTY = MODE in ("dirty", "stoyak"); LOW = MODE == "dirty"   # stoyak: пробка ниже, стоит вода только на верхнем этаже
rnd = random.Random(7)
S = lambda x, y, d=0.0: (x / 100, d, -y / 100)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection

# ---------- материалы ----------
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92 for v in c) + (1,)
def mat(name, color, rough=.5, metal=0, trans=0, ior=1.45, emit=0, coat=0, bump=None, vary=None, sss=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = ior; b.inputs["Coat Weight"].default_value = coat
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.03, .02, .01)
    if emit: b.inputs["Emission Color"].default_value = lin(color); b.inputs["Emission Strength"].default_value = emit
    tc = nt.nodes.new("ShaderNodeTexCoord")
    def noise(sc_, det=6, ro=.6):
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc_; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = ro
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); return n
    if vary:   # второй цвет, масштаб
        n = noise(vary[1]); r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .7
        r.color_ramp.elements[0].color = lin(vary[0]); r.color_ramp.elements[1].color = lin(color)
        nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    if bump:   # масштаб, сила
        n = noise(bump[0], 10, .65); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump[1]; bp.inputs["Distance"].default_value = .03
        nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m
def tiles(name, c1, c2, grout, w, h, rough=.18, offset=0, mortar=.012, axis="xz", bump=.25):
    m = mat(name, c1, rough); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); cb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs[axis[0].upper()], cb.inputs[0]); nt.links.new(sp.outputs[axis[1].upper()], cb.inputs[1])
    t = nt.nodes.new("ShaderNodeTexBrick"); t.offset = offset; t.inputs["Scale"].default_value = 1; t.inputs["Brick Width"].default_value = w; t.inputs["Row Height"].default_value = h
    t.inputs["Mortar Size"].default_value = mortar * .5; t.inputs["Mortar Smooth"].default_value = .2; t.inputs["Bias"].default_value = 0
    t.inputs["Color1"].default_value = lin(c1); t.inputs["Color2"].default_value = lin(c2); t.inputs["Mortar"].default_value = lin(grout)
    nt.links.new(cb.outputs[0], t.inputs["Vector"]); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; nt.links.new(t.outputs["Fac"], inv.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
    nt.links.new(inv.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m
def wood(name, c1, c2, scale=(1, 14, 14)):
    m = mat(name, c1, .42); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 8; r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .65; r.color_ramp.elements[0].color = lin(c1); r.color_ramp.elements[1].color = lin(c2)
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return m
M = dict(
    brick=tiles("brick", "#a4583c", "#8b4630", "#b9b0a4", .19, .075, .85, .5, .016, bump=.7), concrete=mat("concrete", "#a9a8a3", .9, bump=(30, .5), vary=("#8a8984", 5)),
    concrete_d=mat("concrete_d", "#77776f", .95, bump=(18, .6), vary=("#5c5d57", 3)), plaster=mat("plaster", "#e9e3d6", .8, bump=(40, .12)), plaster_g=mat("plaster_g", "#dfe6df", .8),
    tile_w=tiles("tile_w", "#f1f4f1", "#e6ece8", "#c4ccc7", .2, .2, .12), tile_g=tiles("tile_g", "#2c7566", "#256657", "#123d35", .16, .08, .16, .5, .01),
    tile_floor=tiles("tile_floor", "#c9cec9", "#b9c1bc", "#8d9691", .3, .3, .2, axis="xy"), splash=tiles("splash", "#f4f1e8", "#ece8dc", "#cfcabd", .15, .075, .14, .5, .01),
    parquet=wood("parquet", "#8a5a34", "#b98351"), oak=wood("oak", "#a87443", "#cfa06a"), door=wood("door", "#5a3520", "#7c4b2c", (14, 14, 1)), cabinet=mat("cabinet", "#e8ebe6", .35), counter=mat("counter", "#3b3f3d", .22, coat=.4, vary=("#2c302e", 9)),
    ceramic=mat("ceramic", "#f7f8f6", .08, coat=.6), cut=mat("cut", "#dfe3df", .5), chrome=mat("chrome", "#e6ebee", .09, 1), steel=mat("steel", "#c3c9cb", .24, 1), black=mat("black", "#1d1f1e", .35),
    pvc=mat("pvc", "#b4bcbf", .32, coat=.25), pvc_o=mat("pvc_o", "#d0692c", .34, coat=.25), conc_pipe=mat("conc_pipe", "#9a9b94", .85, bump=(24, .4), vary=("#7f817a", 6)), rubber=mat("rubber", "#26292a", .6),
    soil=mat("soil", "#6b4b33", .96, bump=(9, 1), vary=("#3d2a1d", 3.2)), stone=mat("stone", "#8d8579", .8, bump=(20, .4), vary=("#6d665c", 8)), asphalt=mat("asphalt", "#4a4d4e", .55, bump=(60, .7), vary=("#3a3d3e", 7)),
    grass=mat("grass", "#5f8f35", .6, vary=("#3c6a24", 2.5)), stucco=mat("stucco", "#efe5cf", .85, bump=(55, .25)), roof=tiles("roof", "#39443f", "#323c38", "#1c2321", .16, .13, .38, 0, .012, axis="yz"),
    frame=mat("frame", "#f5f5f2", .4), window=mat("window", "#ffd58a", .2, emit=2.6), bulb=mat("bulb", "#ffe2ae", .3, emit=16), leaf=mat("leaf", "#3f8a47", .5), leafd=mat("leafd", "#b87a2b", .6), terracotta=mat("terracotta", "#b7643c", .7),
    awn=mat("awn", "#e0a51f", .8), awn2=mat("awn2", "#f3f1e6", .8), towel=mat("towel", "#ffd029", .95, bump=(90, .5)), iron=mat("iron", "#3c4244", .5, .85, bump=(35, .3)), plate=mat("plate", "#f4f2ea", .15), copper=mat("copper", "#b9683d", .22, 1),
    water=mat("water", "#7fd9ea", .05, trans=.45, ior=1.33, emit=.12), dirt=mat("dirt", "#7d6638", .1, trans=.05, ior=1.33, coat=.5, vary=("#514225", 7)),
    fat=mat("fat", "#c9b070", .42, bump=(16, .9), vary=("#8a6d38", 11), sss=.2), hair=mat("hair", "#4b3b2c", .5, bump=(40, 1), vary=("#a79b86", 9)), wipes=mat("wipes", "#d8d3c4", .8, bump=(14, 1), vary=("#a0937a", 6)), sludge=mat("sludge", "#5a4a30", .5, bump=(18, .9), vary=("#2f2719", 8)))

# ---------- геометрия ----------
def obj(name, verts, faces, m, smooth=False, bevel=0, seg=2):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if m: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(40))
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"
    return o
def box(x0, y0, x1, y1, d0, d1, m, bevel=0, seg=2):
    a, b = S(min(x0, x1), max(y0, y1), d0), S(max(x0, x1), min(y0, y1), d1)
    v = [(a[0], a[1], a[2]), (b[0], a[1], a[2]), (b[0], b[1], a[2]), (a[0], b[1], a[2]), (a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], b[1], b[2]), (a[0], b[1], b[2])]
    return obj("box", v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, False, bevel, seg)
def loft(levels, m, seg=56, smooth=True):
    """levels: (y пикс, cx пикс, a, b, глубина центра, показатель суперэллипса)"""
    v, f = [], []
    for (y, cx, a, b, d, n) in levels:
        for i in range(seg):
            t = 2 * math.pi * i / seg; c, s = math.cos(t), math.sin(t)
            v.append((cx / 100 + a / 100 * math.copysign(abs(c) ** (2 / n), c), d + b * math.copysign(abs(s) ** (2 / n), s), -y / 100))
    L = len(levels)
    for k in range(L - 1):
        for i in range(seg): j = (i + 1) % seg; f.append((k*seg+i, k*seg+j, (k+1)*seg+j, (k+1)*seg+i))
    f.append(tuple(range(seg))[::-1]); f.append(tuple((L-1)*seg + i for i in range(seg)))
    return obj("loft", v, f, m, smooth)
def curve(pts, r=16, step=10):
    """ломаная со скруглёнными углами → список точек"""
    P = [np.array(p, float) for p in pts]; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i-1], P[i], P[i+1]; u = (a - b) / np.linalg.norm(a - b); w = (c - b) / np.linalg.norm(c - b)
        q = min(r, np.linalg.norm(a - b) * .5, np.linalg.norm(c - b) * .5); A, C = b + u * q, b + w * q
        for t in np.linspace(0, 1, step): out.append((1-t)**2 * A + 2*(1-t)*t * b + t*t * C)
    out.append(P[-1]); return out
def sweep(pts, r, m, half=True, fy=1.0, d=0.0, seg=20, smooth=True, flat=0.0):
    """труба вдоль точек плоскости разреза; half — только задняя половина (передняя срезана)"""
    v, f = [], []; n = len(pts); r = r / 100; K = seg + 1 if half else seg
    for i, p in enumerate(pts):
        t = np.array(pts[min(i+1, n-1)]) - np.array(pts[max(i-1, 0)]); t = t / np.linalg.norm(t); nx, nz = -t[1], t[0]
        for k in range(K):
            a = (math.pi if half else 2 * math.pi) * k / seg; c, s = math.cos(a) * r, math.sin(a) * r * fy + d + flat
            v.append((p[0] / 100 + nx * c, s, -(p[1] / 100 + nz * c)))
    for i in range(n - 1):
        for k in range(K if not half else K): j = (k + 1) % K; f.append((i*K+k, i*K+j, (i+1)*K+j, (i+1)*K+k))
    f.append(tuple(range(K))[::-1]); f.append(tuple((n-1)*K + k for k in range(K)))
    return obj("sweep", v, f, m, smooth)
def boolean(o, others, op, solver="MANIFOLD"):
    for t in others:
        b = o.modifiers.new("x", "BOOLEAN"); b.operation = op; b.object = t; b.solver = solver
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    for t in others: bpy.data.objects.remove(t)
    return o
def cutfront(o, at=0.0): return boolean(o, [box(-100, -100, 1100, 800, -9, at, M["cut"])], "DIFFERENCE")
def tube(pts3, r, m, seg=12):
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r / 100; cu.bevel_resolution = 5; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts3) - 1)
    for p, q in zip(sp.points, pts3): p.co = (*S(*q), 1)
    sp.use_smooth = True; o = bpy.data.objects.new("t", cu); col.objects.link(o); cu.materials.append(m); return o
def ball(x, y, d, r, m, sx=1, sy=1, sz=1, disp=0, seed=0, sub=4):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); me = bpy.data.meshes.new("ball")
    from mathutils import noise, Vector
    for v in bm.verts:
        k = 1 + disp * (noise.fractal(v.co * 1.7 + Vector((seed * 3.1, seed, 0)), 1, 2, 4)); v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz)) * (r / 100) * k
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("ball", me); col.objects.link(o); o.location = S(x, y, d); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
def light(x, y, d, size, power, color, rot=(0, 0, 0), sy=None):
    l = bpy.data.lights.new("a", "AREA"); l.energy = power; l.color = lin(color)[:3]; l.size = size; l.shape = "RECTANGLE"; l.size_y = sy or size
    o = bpy.data.objects.new("a", l); col.objects.link(o); o.location = S(x, y, d); o.rotation_euler = rot; o.visible_camera = False; return o

D = 2.3   # глубина комнат
FR = .15  # передний край плит и грунта (трубы лежат перед ним)
# ---------- многоэтажка ----------
wall = lambda *a: box(*a, FR, D + .15, M["brick"], .006)
wall(56, 93, 74, 263); wall(492, 93, 510, 263); wall(56, 289, 74, 451); wall(492, 289, 510, 451)
box(56, 477, 74, 587, FR, D, M["concrete_d"], .01); box(492, 477, 510, 587, FR, D, M["concrete_d"], .01)
for y0, y1 in ((78, 94), (262, 290), (450, 478)): box(55.6, y0, 510.4, y1, FR - .012, D + .16, M["concrete"], .008)
box(55.6, 586, 510.4, 602, FR - .012, D + .01, M["concrete_d"], .01)
box(48, 68, 518, 79, FR - .03, D + .2, M["roof"], .01); box(48, 58, 60, 70, FR - .03, D + .2, M["concrete"], .01); box(506, 58, 518, 70, FR - .03, D + .2, M["concrete"], .01)
box(284, 94, 296, 262, .2, D, M["plaster_g"]); box(284, 290, 296, 450, .2, D, M["plaster"])
# отделка: ванная, туалет, кухня, кафе, подвал
box(74, 94, 284, 262, D, D + .1, M["tile_w"]); box(296, 94, 492, 262, D, D + .1, M["tile_g"])
box(74, 290, 284, 450, D, D + .1, M["plaster"]); box(74, 330, 284, 384, D - .02, D, M["splash"]); box(296, 290, 492, 450, D, D + .1, M["tile_g"])
box(74, 478, 492, 586, D - .05, D, M["concrete_d"])
box(74, 259.5, 492, 262, .15, D, M["tile_floor"]); box(74, 447.5, 284, 450, .15, D, M["parquet"]); box(296, 447.5, 492, 450, .15, D, M["tile_floor"])
for x0, x1, y in ((74, 77, 0), (281, 284, 0), (296, 299, 0), (489, 492, 0)):
    box(x0, 94, x1, 262, .2, D, M["tile_w"] if x0 < 290 else M["plaster_g"]); box(x0, 290, x1, 450, .2, D, M["plaster"])

# ---------- сантехника ----------
def bath():
    o = loft([(204, 160, 74, .5, 0, 5), (209, 160, 74, .5, 0, 5), (212, 160, 70, .46, 0, 5), (236, 162, 62, .4, 0, 4), (250, 164, 52, .33, 0, 3.5)], M["ceramic"])
    i = loft([(202, 160, 67, .43, 0, 5), (214, 161, 65, .41, 0, 4.6), (232, 163, 58, .36, 0, 4), (243, 165, 46, .28, 0, 3.4)], M["ceramic"]); dr = box(210, 238, 220, 254, -.05, .05, M["cut"])
    cutfront(boolean(o, [i], "DIFFERENCE"))
    lev = 209 if DIRTY else 238
    k = 0 if lev < 220 else 1
    w = loft([(lev, 160.6 if DIRTY else 164.4, 65.6 if DIRTY else 52, .415 if DIRTY else .32, 0, 4.8 if DIRTY else 3.7), (232 if DIRTY else 240, 163 if DIRTY else 164.7, 57.6 if DIRTY else 49, .355 if DIRTY else .3, 0, 4), (242.6, 165, 45.6, .277, 0, 3.4)], M["dirt"] if DIRTY else M["water"]); cutfront(w, .004)
    for x in (112, 208): box(x, 248, x + 8, 260, .06, .3, M["chrome"], .01)
bath()
tube([(100, 258, 1.0), (100, 112, 1.0)], 1.6, M["chrome"]); tube([(p[0], p[1], 1.0) for p in curve([(100, 114), (100, 104), (134, 104), (134, 112)], 9)], 1.6, M["chrome"]); loft([(112, 134, 4, .04, 1.0, 2), (117, 134, 13, .13, 1.0, 2), (120, 134, 13, .13, 1.0, 2)], M["chrome"])
box(96, 184, 122, 190, .94, 1.06, M["chrome"], .02); tube([(118, 187, .95), (128, 190, .8), (128, 194, .8)], 1.7, M["chrome"])
tube([(196, 150, D - .12), (262, 150, D - .12)], 1.2, M["chrome"]); box(206, 148, 238, 200, D - .16, D - .1, M["towel"], .02)
box(222, 112, 262, 140, D - .02, D, M["frame"], .006); box(225, 115, 259, 137, D - .03, D - .015, M["chrome"])
def toilet():
    tr = curve([(400, 232), (400, 250), (366, 250), (366, 222), (340, 222), (340, 292)], 12)
    cav = lambda k: boolean(loft([(204, 400, 40 * k, .26 * k, 0, 2.3), (213, 400, 39 * k, .25 * k, 0, 2.3), (226, 403, 26 * k, .16 * k, 0, 2.2), (240, 401, 10 * k, .075 * k, 0, 2)], M["cut"] if k == 1 else None), [sweep(tr, 7 * k, M["cut"] if k == 1 else None, half=False)], "UNION")
    o = loft([(207, 394, 51, .33, 0, 2.3), (213, 394, 51, .33, 0, 2.3), (224, 386, 54, .28, 0, 2.6), (240, 372, 46, .22, 0, 3), (262, 368, 44, .24, 0, 3.4)], M["ceramic"])
    boolean(o, [cav(1)], "DIFFERENCE"); cutfront(o, .012)
    w = cav(.985); w.data.materials.clear(); w.data.materials.append(M["dirt"] if DIRTY else M["water"])
    for p in w.data.polygons: p.material_index = 0
    boolean(w, [box(300, -50, 500, 208.5 if DIRTY else 228.6, -2, 2, M["cut"]), box(300, 252, 500, 330, -2, 2, M["cut"])] + ([] if DIRTY else [box(300, 100, 353.5, 330, -2, 2, M["cut"])]), "DIFFERENCE"); cutfront(w, .014)
    for p in w.data.polygons: p.material_index = 0
    box(302, 148, 338, 212, .04, .62, M["ceramic"], .05, 4); box(300, 142, 341, 149, .01, .65, M["ceramic"], .02, 3); box(332, 204, 350, 222, .06, .5, M["ceramic"], .03); box(315, 139, 325, 143, .28, .38, M["chrome"], .01)
    box(346, 202, 446, 206, .02, .34, M["ceramic"], .015, 3)
toilet()
tube([(p[0], p[1], D - .1) for p in ((432, 172), (460, 172))], 1.1, M["chrome"]); tube([(435, 174, D - .14), (457, 174, D - .14)], 8, M["plate"])
box(312, 126, 392, 131, D - .3, D, M["oak"], .006); ball(330, 114, D - .16, 9, M["terracotta"], sz=1.1); 
for k in range(26): a = rnd.uniform(0, 6.28); h = rnd.uniform(10, 30); tube([(330, 108, D - .16), (330 + math.cos(a) * h * .3, 104 - h * .3, D - .16 + math.sin(a) * h * .003), (330 + math.cos(a) * h * .8, 106 - h * .25 , D - .16 + math.sin(a) * h * .006)], .9, M["leaf"])
for k, c in enumerate(("towel", "plate", "leaf")): loft([(125, 360 + k * 11, 4, .04, D - .16, 2), (108 + k * 3, 360 + k * 11, 4, .04, D - .16, 2), (105 + k * 3, 360 + k * 11, 2, .02, D - .16, 2)], M[c])

# кухня: шкаф без дверцы, мойка в разрезе, сифон
def sinkcut(x0, x1, y0, y1, dx):
    cx, a = (x0 + x1) / 2, (x1 - x0) / 2
    o = loft([(y0, cx, a, .34, 0, 7), (y1, cx, a - 2, .32, 0, 6)], M["steel"]); i = loft([(y0 - 2, cx, a - 2, .32, 0, 7), (y1 - 2, cx, a - 5, .28, 0, 5)], M["steel"]); cutfront(boolean(o, [i], "DIFFERENCE"))
    if LOW: cutfront(loft([(y0 + 4, cx, a - 2.5, .31, 0, 7), (y1 - 2.3, cx, a - 5.3, .275, 0, 5)], M["dirt"]), .004)
def counter(x0, x1, y, h, sx0, sx1, m, depth):
    o = box(x0, y, x1, y + h, 0, depth, m); boolean(o, [box(sx0 + 1, y - 5, sx1 - 1, y + h + 5, -.5, .33, m)], "DIFFERENCE"); o.modifiers.new("b", "BEVEL").width = .008
counter(80, 262, 374, 7, 130, 206, M["counter"], 1.05); sinkcut(130, 206, 374, 402, 160)
box(82, 381, 87, 446, .02, 1.0, M["cabinet"], .004); box(253, 381, 258, 446, .02, 1.0, M["cabinet"], .004); box(87, 381, 253, 446, .96, 1.0, M["cabinet"]); box(82, 441, 258, 446, .16, 1.0, M["cabinet"], .004)
tube([(p[0], p[1], .5) for p in curve([(168, 374), (168, 338), (192, 338), (192, 350)], 12)][:], 2, M["chrome"]); loft([(374, 168, 5, .05, .5, 2), (366, 168, 3.4, .034, .5, 2)], M["chrome"]); tube([(170, 366, .47), (180, 361, .4)], 1.2, M["chrome"])
for x, h, m_ in ((104, 26, "towel"), (118, 20, "plate"), (130, 30, "leaf")): loft([(441, x, 5, .05, .45, 3), (441 - h * .7, x, 5, .05, .45, 3), (441 - h * .85, x, 2, .02, .45, 2), (441 - h, x, 2.4, .024, .45, 2)], M[m_])
for k in range(3): box(82 + k * 60, 296, 140 + k * 60, 330, D - .55, D, M["cabinet"], .008); box(108 + k * 60, 324, 116 + k * 60, 326, D - .58, D - .54, M["chrome"], .003)
loft([(373, 226, 13, .13, .6, 2), (354, 226, 14, .14, .6, 2), (352, 226, 14, .14, .6, 2)], M["copper"]); ball(226, 350, .6, 3, M["black"]); box(208, 356, 214, 359, .55, .65, M["black"], .005); box(238, 356, 246, 359, .55, .65, M["black"], .005)
box(92, 371, 124, 374, .4, .8, M["oak"], .006); ball(102, 366, .6, 5, M["terracotta"]); ball(112, 366, .55, 5, M["towel"]); ball(107, 366, .72, 5, M["leaf"])
# кафе
counter(326, 484, 374, 6, 372, 436, M["steel"], .95); sinkcut(372, 436, 374, 402, 404)
for x in (330, 480): tube([(x, 380, .08), (x, 447, .08)], 2.2, M["steel"]); tube([(x, 380, .85), (x, 447, .85)], 2.2, M["steel"])
box(328, 430, 392, 433, .1, .88, M["steel"], .004); box(418, 430, 482, 433, .1, .88, M["steel"], .004)
for k in range(3): loft([(429, 440 + k * 16, 7, .07, .5, 2), (416, 440 + k * 16, 7, .07, .5, 2)], M["steel"])
tube([(p[0], p[1], .45) for p in curve([(404, 374), (404, 330), (424, 330), (424, 344)], 10)], 2, M["chrome"]); loft([(374, 404, 5, .05, .45, 2), (364, 404, 3.4, .034, .45, 2)], M["chrome"])
for y in (326, 346): box(306, y, 392, y + 3, D - .4, D, M["oak"], .005)
for k in range(6): loft([(325, 314 + k * 13, 3.5, .035, D - .2, 2), (316, 314 + k * 13, 5, .05, D - .2, 2)], M["plate"])
for k in range(4): 
    for j in range(5): loft([(345 - j * 1.8, 320 + k * 20, 8, .08, D - .2, 2), (344 - j * 1.8, 320 + k * 20, 9, .09, D - .2, 2)], M["plate"])
box(444, 368, 480, 374, .2, .85, M["black"], .01); loft([(367, 462, 13, .13, .5, 2), (352, 462, 13.5, .135, .5, 2)], M["steel"]); box(438, 356, 449, 358.5, .47, .53, M["black"], .004)
for x in (350, 446): tube([(x, 290, 1.0), (x, 304, 1.0)], .5, M["black"]); loft([(304, x, 3, .03, 1.0, 2), (314, x, 13, .13, 1.0, 2)], M["towel"]); ball(x, 314, 1.0, 4.5, M["bulb"])
# маркиза
for k in range(6): 
    d0 = .1 + k * .33; o = box(510, 300, 511, 301, 0, 1, M["awn"]); 
    v = [S(510, 300, d0), S(510, 300, d0 + .33), S(556, 326, d0 + .33), S(556, 326, d0), S(510, 302, d0), S(510, 302, d0 + .33), S(556, 336, d0 + .33), S(556, 336, d0)]
    bpy.data.objects.remove(o); obj("aw", v, [(0, 1, 2, 3), (4, 5, 6, 7), (3, 2, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5)], M["awn"] if k % 2 else M["awn2"])
box(302, 100, 318, 104, 1, 1.3, M["frame"]) if False else None
# подвал: жироуловитель
def trap():
    o = box(368, 500, 440, 532, 0, .5, M["steel"]); cutfront(boolean(o, [box(371, 503, 437, 529, -.2, .47, M["steel"])], "DIFFERENCE"), -.0)
    box(371.2, 512 if not LOW else 503.4, 436.8, 528.8, .004, .465, M["dirt"] if LOW else M["water"]); box(371.2, 509 if not LOW else 503.2, 436.8, 512.6 if not LOW else 518, .002, .468, M["fat"])
    box(364, 497, 444, 501, 0, .54, M["steel"], .006)
trap()
box(92, 540, 130, 586, 1.0, 1.5, M["oak"], .01); box(134, 556, 166, 586, 1.1, 1.5, M["cabinet"], .01); loft([(586, 210, 15, .15, 1.2, 2), (556, 210, 17, .17, 1.2, 2)], M["towel"])

# ---------- трубы (задняя половина, передняя срезана) ----------
IN = {"stoyak": curve([(290, 40), (290, 552), (512, 552)], 22), "bath": curve([(215, 240), (215, 276), (292, 276)], 14), "toilet": curve([(340, 250), (340, 276), (288, 276)], 13),
      "sink": curve([(160, 401), (160, 431), (198, 431), (198, 410), (234, 410), (234, 464), (292, 464)], 17), "cafe1": [(404, 401), (404, 503)], "cafe2": curve([(424, 526), (424, 554)], 8)}
OUTP = {"lezhak": curve([(508, 552), (560, 552), (560, 617.5)], 22), "storm": [(634, 470), (634, 617.5)], "house": curve([(800, 446), (800, 524), (730, 524), (730, 617.5)], 20)}
R0, R1, RS0, RS1 = 12.5, 9.6, 10, 7.4
sockets = [((290, 300), (290, 312)), ((290, 128), (290, 140)), ((290, 478), (290, 490)), ((320, 552), (334, 552)), ((470, 552), (484, 552)), ((262, 276), (274, 276)), ((306, 276), (316, 276)), ((266, 464), (276, 464)), ((404, 470), (404, 480)), ((290, 356), (290, 366))]
osock = [((524, 552), (536, 552)), ((560, 588), (560, 600)), ((634, 540), (634, 552)), ((800, 470), (800, 482)), ((770, 524), (782, 524)), ((730, 580), (730, 592))]
inner_all = lambda ext: [sweep([tuple(p) for p in v], RS1 if k == "sink" else R1, M["cut"], half=False) for k, v in {**IN, **OUTP}.items()] + [sweep([(-60, 640), (1020, 640)], 21, M["cut"], half=False, fy=.6)] + [sweep([(x, 600), (x, 632)], R1, M["cut"], half=False) for x in (560, 634, 730)]
def pipes(paths, socks, m, r):
    ks = list(paths); o = sweep(paths[ks[0]], r, m, half=False)
    boolean(o, [sweep(paths[k], RS0 if k == "sink" else r, m, half=False) for k in ks[1:]] + [sweep([a, b], r + 2.6, m, half=False) for a, b in socks], "UNION")
    boolean(o, inner_all(0), "DIFFERENCE"); cutfront(o)
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(35)); return o
pipes(IN, sockets, M["pvc"], R0); pipes(OUTP, osock, M["pvc_o"], R0)
mp = sweep([(-60, 640), (1020, 640)], 26, M["conc_pipe"], half=False, fy=.6); boolean(mp, inner_all(0), "DIFFERENCE"); cutfront(mp)
for x in (110, 330, 470, 850): j = sweep([(x, 640), (x + 12, 640)], 29, M["conc_pipe"], half=False, fy=.62); boolean(j, inner_all(0), "DIFFERENCE"); cutfront(j, -.008)
# колпак вытяжки
loft([(36, 290, 17, .17, .02, 2), (33, 290, 17, .17, .02, 2), (24, 290, 4, .04, .02, 2)], M["steel"])
# стоячая и текущая вода
def poolh(x0, x1, y, r, lev, m, fy=1.0):   # горизонтальный участок, вода от низа до уровня lev (доля диаметра)
    r /= 100; h = -r + 2 * r * lev; a0 = math.asin(max(-1, min(1, h / r))); pts = [(math.cos(a) * r * fy, math.sin(a) * r) for a in np.linspace(-math.pi / 2, a0, 14)]
    prof = [(0.004, -r)] + pts[1:] + [(0.004, h)]; v = [(x / 100, d, -y / 100 + z) for x in (x0, x1) for d, z in prof]; n = len(prof)
    obj("pool", v, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m)
poolh(-60, 1020, 640, 20.8, .42, M["water"], .6)
Q = R1 - .25
if MODE == "stoyak":
    f = lambda pts, rr=14: sweep(curve(pts, rr) if len(pts) > 2 else pts, Q, M["dirt"], flat=.004)
    f([(215, 240), (215, 276), (282, 276)]); f([(340, 250), (340, 276), (298, 276)], 13); f([(290, 120), (290, 356)])
    for k in range(5): ball(290, 366 + (k - 2) * 9.9, .02, 9.4, M["sludge"], sy=.95, disp=.32, seed=25 + k)
    poolh(244, 282, 464, RS1 - .2, .45, M["water"]); poolh(310, 540, 552, Q, .42, M["water"]); sweep(curve([(160, 401), (160, 431), (198, 431), (198, 410), (234, 410), (234, 464)], 17)[3:19], RS1 - .2, M["water"], flat=.004)
elif not DIRTY:
    poolh(226, 282, 276, Q, .4, M["water"]); poolh(298, 330, 276, Q, .4, M["water"]); poolh(244, 282, 464, RS1 - .2, .45, M["water"]); poolh(310, 540, 552, Q, .42, M["water"]); poolh(748, 782, 524, Q, .4, M["water"])
    sweep(curve([(160, 401), (160, 431), (198, 431), (198, 410), (234, 410), (234, 464)], 17)[3:19], RS1 - .2, M["water"], flat=.004)
else:
    f = lambda pts, rr=14: sweep(curve(pts, rr) if len(pts) > 2 else pts, Q, M["dirt"], flat=.004)
    f([(215, 240), (215, 276), (250, 276)]); f([(340, 250), (340, 276), (314, 276)], 13); sweep(curve([(160, 401), (160, 431), (198, 431), (198, 410), (234, 410), (234, 464), (246, 464)], 17), RS1 - .2, M["dirt"], flat=.004); f([(404, 401), (404, 468)])
    f([(290, 120), (290, 356)]); f([(634, 470), (634, 548)]); f([(800, 446), (800, 524), (764, 524)], 20); poolh(310, 540, 552, Q, .3, M["dirt"])
    def clog(x, y, m, rot, seed, L=20):
        for k in range(5): o = ball(x + (rot == 0) * (k - 2) * L * .38, y + (rot == 1) * (k - 2) * L * .38, .02, 9.4, m, sy=.95, disp=.32, seed=seed + k); 
    clog(254, 276, M["hair"], 0, 1, 16); clog(312, 276, M["wipes"], 0, 7, 15); clog(252, 464, M["fat"], 0, 13); clog(404, 474, M["fat"], 1, 19); clog(290, 366, M["sludge"], 1, 25, 26); clog(634, 560, M["sludge"], 1, 31, 26); clog(758, 524, M["sludge"], 0, 37, 24)
    for k in range(26):
        x, y = (634 + rnd.uniform(-8, 8), rnd.uniform(546, 574)); a = rnd.uniform(0, 6.28); r = rnd.uniform(3, 5); o = ball(x, y, -.005, r, M["leafd"], sx=1, sy=.12, sz=.5, sub=2); o.rotation_euler = (rnd.uniform(-.5, .5), a, 0)

# ---------- двор и грунт ----------
def ground(x0, x1, y0, y1, holes=()):
    nx, nz = int((x1 - x0) / 3), int((y1 - y0) / 3); from mathutils import noise, Vector; v, f = [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / nz; e = noise.fractal(Vector((x * .035, y * .035, 1)), 1, 2, 5); v.append(S(x, y, FR + .03 + .035 * e))
    for j in range(nz):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    return obj("soil", v, f, M["soil"], True)
ground(510, 1040, 458, 760); ground(-80, 510, 600, 760); ground(-80, 57, 458, 602)
taken = [(545, 575), (618, 650), (714, 746)]
for k in range(230):
    x, y = rnd.uniform(-40, 1000), rnd.uniform(470, 700)
    if (56 < x < 512 and y < 606) or any(a < x < b and y < 640 for a, b in taken) or 608 < y < 672: continue
    r = rnd.choice([2, 2, 3, 3, 4, 6, 9]); ball(x, y, FR + .03, r, M["stone"], sx=rnd.uniform(.9, 1.5), sy=.5, sz=rnd.uniform(.6, 1), disp=.4, seed=k, sub=2)
box(510, 450, 700, 459, FR - .02, 6, M["asphalt"], .01); box(700, 446, 706, 462, FR - .03, 6, M["concrete"], .01); box(706, 451, 1040, 459, FR, 6, M["soil"]); box(-80, 450, 56, 459, FR, 6, M["soil"])
def grass(x0, x1, n):
    v, f = [], []
    for k in range(n):
        x, d = rnd.uniform(x0, x1), FR + (rnd.random() ** 1.6) * 5; 
        if 712 < x < 748 and d < .5: continue
        if 790 < x < 872 and d < 1.0 and x > 838: continue
        h, a, w = rnd.uniform(5, 11), rnd.uniform(-3, 3), rnd.uniform(.35, .7); b = len(v); v += [S(x - w, 452, d), S(x + w, 452, d), S(x + a * .5 + w * .6, 452 - h * .6, d), S(x + a, 452 - h, d + rnd.uniform(-.03, .03)), S(x + a * .5 - w * .6, 452 - h * .6, d)]; f += [(b, b + 1, b + 2, b + 4), (b + 4, b + 2, b + 3)]
    obj("grass", v, f, M["grass"])
grass(706, 1030, 15000); grass(-70, 55, 6000)
# колодцы: бетонные кольца в разрезе
for x in (560, 730):
    for y0, y1 in ((458, 508), (510, 560), (562, 612)):
        o = loft([(y0, x, 27, .27 * .55, 0, 2), (y1, x, 27, .27 * .55, 0, 2)], M["conc_pipe"]); boolean(o, [loft([(y0 - 3, x, 22, .22 * .55, 0, 2), (y1 + 3, x, 22, .22 * .55, 0, 2)], M["conc_pipe"]), sweep([(x - 40, 552 if x == 560 else 524), (x + (0 if x == 560 else 40), 552 if x == 560 else 524)], R0 + 1, M["cut"], half=False)], "DIFFERENCE"); cutfront(o, .0)
    loft([(456, x, 26, .26, .28, 2), (447, x, 26, .26, .28, 2)], M["concrete"]); loft([(447.5, x, 21, .21, .28, 2), (444.5, x, 21, .21, .28, 2)], M["iron"])
# дождеприёмник
o = box(608, 450, 660, 476, 0, .5, M["concrete"]); boolean(o, [box(614, 440, 654, 470, -.2, .44, M["cut"]), sweep([(634, 460), (634, 500)], R1, M["cut"], half=False)], "DIFFERENCE")
for k in range(9): box(615 + k * 4.6, 449, 617 + k * 4.6, 454, .02, .45, M["iron"], .003)
box(612, 449, 656, 451.5, .0, .03, M["iron"], .003); box(612, 449, 656, 451.5, .44, .47, M["iron"], .003)
if DIRTY:
    box(614.3, 453, 653.7, 469.8, .004, .435, M["dirt"]); loft([(449.4, 634, 62, .95, .9, 2), (448.2, 634, 60, .9, .9, 2)], M["dirt"])
    for k in range(40): x, d = 634 + rnd.gauss(0, 24), rnd.uniform(.05, 1.3); o = ball(x, 447.5, d, rnd.uniform(2.5, 4.5), M["leafd"], sy=.7, sz=.12, sub=2); o.rotation_euler = (0, 0, rnd.uniform(0, 6))
    loft([(449.5, 762, 52, .5, .55, 2), (447.4, 762, 48, .45, .55, 2)], M["dirt"]); loft([(476, 730, 21.6, .118, 0, 2), (511, 730, 21.6, .118, 0, 2)], M["dirt"]) and None
else: box(614.3, 465, 653.7, 469.8, .004, .435, M["water"])

# ---------- частный дом ----------
F, B = .75, 2.9
box(716, 440, 904, 456, F - .05, B, M["concrete"], .01); 
v = [S(720, 442, F), S(900, 442, F), S(900, 350, F), S(810, 262, F), S(720, 350, F)] + [S(720, 442, B), S(900, 442, B), S(900, 350, B), S(810, 262, B), S(720, 350, B)]
obj("h", v, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (4, 3, 8, 9), (3, 2, 7, 8), (0, 4, 9, 5)], M["stucco"])
for s in (-1, 1):
    n = 8; a, b = (810, 252), (810 + s * 106, 356); v = [S(*a, F - .22), S(*b, F - .22), S(*b, B + .2), S(*a, B + .2), S(a[0], a[1] - n, F - .22), S(b[0], b[1] - n, F - .22), S(b[0], b[1] - n, B + .2), S(a[0], a[1] - n, B + .2)]
    obj("r", v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], M["roof"], bevel=.006)
box(858, 254, 878, 320, 1.4, 1.62, M["brick"], .004); box(855, 250, 881, 255, 1.36, 1.66, M["concrete"], .006)
def win(x0, y0, x1, y1): box(x0 - 4, y0 - 4, x1 + 4, y1 + 4, F - .04, F + .02, M["frame"], .006); box(x0, y0, x1, y1, F - .05, F, M["window"]); mx = (x0 + x1) / 2; box(mx - 1.2, y0, mx + 1.2, y1, F - .07, F - .03, M["frame"]); box(x0, (y0 + y1) / 2 - 1.2, x1, (y0 + y1) / 2 + 1.2, F - .07, F - .03, M["frame"]); box(x0 - 7, y1 + 3, x1 + 7, y1 + 6, F - .12, F, M["frame"], .005)
win(738, 372, 782, 408); win(800, 300, 820, 322)
box(836, 372, 878, 442, F - .04, F + .02, M["frame"], .006); box(840, 376, 874, 442, F - .06, F, M["door"], .006); box(848, 382, 866, 400, F - .07, F - .05, M["window"]); ball(869, 412, F - .09, 2, M["chrome"]); box(832, 442, 882, 450, F - .4, F, M["concrete"], .01); box(834, 366, 880, 369, F - .35, F, M["roof"], .006)
tube([(906, 356, F - .03), (906, 444, F - .03)], 2.2, M["steel"]); ball(824, 384, F - .1, 3.2, M["bulb"]); 
# куст и дерево
for x, d, r in ((938, 1.3, 20), (924, 1.0, 13), (708, 2.1, 15)):
    for k in range(int(r * 30)): u = rnd.uniform(0, 6.28); q = rnd.uniform(-1, 1); R_ = r * (1 + rnd.uniform(-.25, .12)); o = None
    v, f = [], []
    for k in range(int(r * 90)):
        u, q = rnd.uniform(0, 6.28), rnd.uniform(-.6, 1); R_ = r / 100 * rnd.uniform(.7, 1.05); c = (x / 100 + math.cos(u) * math.sqrt(1 - q*q) * R_, d + math.sin(u) * math.sqrt(1 - q*q) * R_, -(450 - r * .6) / 100 + q * R_); w = .022; e = [np.array([rnd.uniform(-1, 1) for _ in range(3)]) * w for _ in range(2)]; b = len(v)
        v += [tuple(np.array(c) - e[0]), tuple(np.array(c) + e[1]), tuple(np.array(c) + e[0]), tuple(np.array(c) - e[1])]; f.append((b, b+1, b+2, b+3))
    obj("bush", v, f, M["leaf"])

# ---------- свет и камера ----------
warm, cool = "#ffdcae", "#dff0ff"
for x, y, p, w_ in ((178, 97, 13, 1.5), (394, 97, 12, 1.4), (178, 293, 13, 1.5), (394, 293, 10, 1.4), (283, 480, 9, 3.4)): light(x, y, 1.1, w_, p * 1.15, warm, (0, 0, 0), 1.2)
light(480, -160, -8, 9, 620, "#eaf4ff", (math.radians(62), 0, 0), 5); light(-260, 120, -6, 4, 170, "#fff0d8", (math.radians(75), 0, math.radians(-48))); light(1150, -120, 1.5, 4, 260, "#bfe6ff", (math.radians(20), math.radians(52), 0))
light(480, 760, -6, 9, 150, "#ffe9cf", (math.radians(100), 0, 0), 2)
light(840, 330, -.6, .3, 3, "#ffcf8a", (math.radians(60), 0, 0))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = lin("#9fd0c2"); bg.inputs[1].default_value = .35
DC, OZ, OX = 17.0, 2.1, .0
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); col.objects.link(co); sc.camera = co
cam.sensor_width = 36; cam.sensor_fit = "HORIZONTAL"; cam.lens = DC * 36 / 9.6; co.location = (4.8 + OX, -DC, -3.45 + OZ); co.rotation_euler = (math.pi / 2, 0, 0); cam.shift_x = -OX / 9.6; cam.shift_y = -OZ / 9.6
r = sc.render; r.engine = "CYCLES"; r.resolution_x = W; r.resolution_y = round(W * 690 / 960); r.film_transparent = True; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.filepath = OUT
c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 8; c.transmission_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.seed = 3; c.pixel_filter_type = "BLACKMAN_HARRIS"; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35
if MODE == "stoyak": r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 74 / 960, 492 / 960, 1 - 394 / 690, 1 - 94 / 690
bpy.ops.render.render(write_still=True); print("ok", OUT)
