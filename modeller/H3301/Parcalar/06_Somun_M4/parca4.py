# Parça 4 – Sac kelepçe (1.5 mm galvaniz sac) + Parça 5 M4x12 yıldız mantar başlı vida + Parça 6 M4 flanşlı tırtıllı somun
# Sac: X boy 45 (açınım değil, uçtan uca), Y en 18.8, sac 1.5. Z=0 orta düz bölümün plastiğe bakan yüzü; plastik +Z tarafında.
import bpy, bmesh, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plaka import box, cyl, lathe, diff, MM, DUZ
from vida import helix_ridge, _apply

L, W, TS = 45.0*MM, 18.8*MM, 1.5*MM       # kumpas
D_DEL = 4.5*MM                            # kumpas
BEL = 0.8*MM                              # bel: ortada her yandan 0.8 mm içeri kavis (üstten foto)
X_BEL = 6.3*MM
R_KOSE = 1.4*MM                           # uç köşe yuvarlatması
# profil: (u mm merkezden, z mm plastiğe doğru, büküm yarıçapı mm) — yandan fotoğraftan ölçüldü (36.4 px/mm)
# orta düz → dik rampa → yuvarlak tepe (plastiğe değer) → uzun hafif iniş → uçta ~40° yukarı dil
PROF = [(0.0, 0.0, 0), (9.3, 0.0, 1.5), (12.0, 1.0, 3.5), (18.9, 0.0, 1.2), (21.9, 2.3, 0)]
if "S1" in DUZ:   # IMG_6843: uç dilleri daha uçta ve daha dik, bükümler keskin
    PROF = [(0.0, 0.0, 0), (9.5, 0.0, 1.5), (12.1, 1.0, 1.75), (19.7, -0.05, 0.6), (21.9, 2.35, 0)]
ZMAX = 4.0*MM


def fillet(pts, rs, n=10):
    out = [pts[0]]
    for i in range(1, len(pts)-1):
        r = rs[i]
        A, P, B = Vector(pts[i-1]), Vector(pts[i]), Vector(pts[i+1])
        d1 = (P-A).normalized(); d2 = (B-P).normalized()
        th = math.acos(max(-1, min(1, d1.dot(d2))))
        if th < 1e-4: out.append(tuple(P)); continue
        t = r*math.tan(th/2); t = min(t, (P-A).length*0.45, (B-P).length*0.45); rr = t/math.tan(th/2)
        p1 = P - d1*t; p2 = P + d2*t
        nrm = Vector((-d1.y, d1.x)) if d1.x*d2.y - d1.y*d2.x > 0 else Vector((d1.y, -d1.x))
        C = p1 + nrm*rr
        a1 = math.atan2((p1-C).y, (p1-C).x); a2 = math.atan2((p2-C).y, (p2-C).x)
        da = a2 - a1
        while da > math.pi: da -= 2*math.pi
        while da < -math.pi: da += 2*math.pi
        for k in range(n+1):
            a = a1 + da*k/n; out.append((C.x + rr*math.cos(a), C.y + rr*math.sin(a)))
    out.append(pts[-1]); return out


U_UC = 0.0
def yh(x):
    y = W/2
    if "S2" in DUZ:   # bel: köşeli başlayan daire yayı, kiriş 11, derinlik 0.9 (IMG_6838/6839)
        c, h = 5.5*MM, 0.9*MM; R = (c*c + h*h)/(2*h)
        if abs(x) < c: y -= math.sqrt(R*R - x*x) - (R - h)
    elif abs(x) < X_BEL: y -= BEL*math.cos(math.pi*x/(2*X_BEL))**2
    d = abs(x) - (U_UC - R_KOSE)
    if d > 0: y -= R_KOSE - math.sqrt(max(0.0, R_KOSE**2 - min(d, R_KOSE)**2))
    return y


def _serit(pl, flip):
    bm = bmesh.new()
    A = [bm.verts.new((u, -yh(u), z)) for u, z in pl]; B = [bm.verts.new((u, yh(u), z)) for u, z in pl]
    for i in range(len(pl)-1):
        bm.faces.new((A[i], B[i], B[i+1], A[i+1]) if flip else (A[i], A[i+1], B[i+1], B[i]))
    me = bpy.data.meshes.new("Parca4_Sac"); bm.to_mesh(me); bm.free()
    p = bpy.data.objects.new("Parca4_Sac", me); bpy.context.collection.objects.link(p)
    so = p.modifiers.new("so", "SOLIDIFY"); so.thickness = TS; so.offset = -1; so.use_even_offset = True
    _apply(p); return p


def build(mat=None):
    global U_UC
    half = [(u*MM, z*MM) for u, z, r in PROF]; hr = [r*MM for u, z, r in PROF]
    full = [(-u, z) for u, z in reversed(half[1:])] + half
    rs = list(reversed(hr[1:])) + hr
    pl = fillet(full, rs)
    U_UC = half[-1][0]
    # orta düz bölümü bel kavisi için sık böl
    dense = []
    for i in range(len(pl)-1):
        (u0, z0), (u1, z1) = pl[i], pl[i+1]
        n = max(1, int(math.hypot(u1-u0, z1-z0) / (0.3*MM)))
        for k in range(n): dense.append((u0 + (u1-u0)*k/n, z0 + (z1-z0)*k/n))
    dense.append(pl[-1])
    p = _serit(dense, False)
    if min(v.co.z for v in p.data.vertices) > -0.5*MM:
        bpy.data.objects.remove(p, do_unlink=True); p = _serit(dense, True)
    # uçtan uca boyu tam 45 mm'ye oturt
    xs = [v.co.x for v in p.data.vertices]; sx = L / (max(xs) - min(xs))
    for v in p.data.vertices: v.co.x *= sx
    diff(p, [cyl("delik", D_DEL/2, -8*MM, 8*MM, 0, 0, 48)])
    for f in p.data.polygons: f.use_smooth = True
    try: p.data.set_sharp_from_angle(angle=math.radians(20))
    except Exception: pass
    p.data.materials.clear()
    if mat: p.data.materials.append(mat)
    return p


def vida_m4x12(mat=None, name="Parca5_Vida_M4x12"):
    """Yıldız mantar başlı M4x12. Başın altı z=0, gövde −Z (12 mm), baş +Z."""
    Lv, dk, k = 12.0*MM, 8.2*MM, 2.4*MM
    prof = [(0, 0), (dk/2, 0), (dk/2, 0.45*MM), (3.6*MM, 1.4*MM), (2.6*MM, 2.1*MM), (1.2*MM, k), (0, k)]
    if "V1" in DUZ:   # IMG_6838: kenarı yuvarlak ince etek, üstü basık kubbe
        dk = 8.7*MM; e = 0.5*MM; k = 2.2*MM; r0 = dk/2 - 0.35*MM; Rk = (r0**2 + (k-2*e)**2)/(2*(k-2*e))
        prof = [(0, 0), (dk/2 - e, 0)] + [(dk/2 - e + e*math.sin(math.pi*j/8), e - e*math.cos(math.pi*j/8)) for j in range(1, 8)]
        prof += [(r0*math.cos(math.pi/2*j/14), k - Rk + math.sqrt(Rk**2 - (r0*math.cos(math.pi/2*j/14))**2)) for j in range(0, 14)] + [(0, k)]
    head = lathe(name, prof, 64)
    cuts = [box("y1", -2.2*MM, 2.2*MM, -0.45*MM, 0.45*MM, 0.8*MM, 3*MM), box("y2", -0.45*MM, 0.45*MM, -2.2*MM, 2.2*MM, 0.8*MM, 3*MM),
            lathe("yk", [(0, 0.6*MM), (1.6*MM, k + 0.2*MM), (0, k + 0.2*MM)], 32)]
    diff(head, cuts)
    core = lathe(name + "_g", [(0, 0.1*MM), (1.68*MM, 0.1*MM), (1.68*MM, -Lv + 0.3*MM), (1.4*MM, -Lv), (0, -Lv)], 48)
    thr = helix_ridge(name + "_d", 1.62*MM, 1.98*MM, -Lv + 0.4*MM, -0.5*MM, 0.7*MM)
    bpy.ops.object.select_all(action="DESELECT")
    for o in (head, core, thr): o.select_set(True)
    bpy.context.view_layer.objects.active = head; bpy.ops.object.join()
    for f in head.data.polygons: f.use_smooth = True
    try: head.data.set_sharp_from_angle(angle=math.radians(40))
    except Exception: pass
    head.data.materials.clear()
    if mat: head.data.materials.append(mat)
    return head


def somun_m4(mat=None, name="Parca6_Somun_M4"):
    """M4 flanşlı tırtıllı somun: flanş Ø9.6 (plastikteki Ø10 havşaya), altıgen 7 mm, toplam 4.5 mm (kumpas). Flanş altı z=0."""
    AF, H, DF, TF = 7.0*MM, 4.5*MM, 9.6*MM, 1.2*MM
    hx = lathe(name, [(0, TF - 0.05*MM), (AF/math.sqrt(3), TF - 0.05*MM), (AF/math.sqrt(3), H), (0, H)], 6)
    hx.rotation_euler = (0, 0, math.radians(30)); _apply(hx)
    bpy.context.view_layer.objects.active = hx; hx.select_set(True)
    bpy.ops.object.transform_apply(rotation=True); hx.select_set(False)
    ch = lathe("pah", [(0, -1*MM), (5*MM, -1*MM), (5*MM, H - 1.2*MM), (AF/2*0.97, H), (0, H + 0.01*MM)], 64)
    bo = hx.modifiers.new("in", "BOOLEAN"); bo.operation = "INTERSECT"; bo.object = ch; bo.solver = "EXACT"; _apply(hx)
    bpy.data.objects.remove(ch, do_unlink=True)
    fl = lathe(name + "_f", [(0, 0), (DF/2, 0), (DF/2, 0.35*MM), (AF/2*0.95, TF + 0.2*MM), (0, TF + 0.2*MM)], 64)
    if "N1" in DUZ:   # IMG_6838: flanşın üstü pürüzsüz koni
        bpy.data.objects.remove(fl, do_unlink=True)
        fl = lathe(name + "_f", [(0, 0), (DF/2 - 0.1*MM, 0), (DF/2, 0.1*MM), (DF/2, 0.45*MM), (DF/2 - 0.12*MM, 0.62*MM), (AF/2*1.1, TF + 0.25*MM), (0, TF + 0.25*MM)], 64)
    diff(hx, [fl], union=True)
    # flanş üstünde radyal tırtıllar
    tr = []
    for i in range(36):
        a = 2*math.pi*i/36; b = box(f"t{i}", AF/2*1.02, DF/2 + 0.5*MM, -0.18*MM, 0.18*MM, 0.25*MM, TF + 0.5*MM)
        b.rotation_euler = (0, 0, a); tr.append(b)
    if "N1" in DUZ:
        for t in tr: bpy.data.objects.remove(t, do_unlink=True)
    else: diff(hx, tr)
    diff(hx, [cyl("del", 1.98*MM, -1*MM, H + 1*MM, 0, 0, 48), lathe("hv", [(0, -0.1*MM), (2.5*MM, -0.1*MM), (1.9*MM, 0.5*MM), (0, 0.5*MM)], 48),
              lathe("hv2", [(0, H + 0.1*MM), (2.5*MM, H + 0.1*MM), (1.9*MM, H - 0.5*MM), (0, H - 0.5*MM)], 48)])
    thr = helix_ridge(name + "_d", 1.98*MM, 1.65*MM, 0.4*MM, H - 0.5*MM, 0.7*MM)
    bpy.ops.object.select_all(action="DESELECT")
    for o in (hx, thr): o.select_set(True)
    bpy.context.view_layer.objects.active = hx; bpy.ops.object.join()
    for f in hx.data.polygons: f.use_smooth = True
    try: hx.data.set_sharp_from_angle(angle=math.radians(35))
    except Exception: pass
    hx.data.materials.clear()
    if mat: hx.data.materials.append(mat)
    return hx


OBJ_FN = {"vida": vida_m4x12, "somun": somun_m4}


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    m = bpy.data.materials.new("Zamak"); m.use_nodes = True
    nt = m.node_tree; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.80, 0.83, 0.88, 1); pb.inputs["Metallic"].default_value = 1.0
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900.0
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = 0.14; mr.inputs[4].default_value = 0.40
    nt.links.new(nz.outputs["Fac"], mr.inputs[0]); nt.links.new(mr.outputs[0], pb.inputs["Roughness"])
    p = OBJ_FN[os.environ['OBJ']](m) if os.environ.get('OBJ') in ('vida', 'somun') else build(m)
    if False: pass
    elif os.environ.get('OBJ') == 'hepsi':
        for k, f in OBJ_FN.items(): f(m)
    _zs = [(p.matrix_world @ v.co).z for v in p.data.vertices]; ZMIN, ZMAX = min(_zs), max(_zs)
    p.location.z = -ZMIN
    yuz = os.environ.get("YUZ", "on")
    if yuz == "arka":
        p.rotation_euler = (math.pi, 0, 0); p.location.z = ZMAX
    fl = box("zemin", -0.2, 0.2, -0.2, 0.2, -0.002, -0.0001)
    fm = bpy.data.materials.new("Kumas"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.03, 0.04, 1)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    fl.data.materials.append(fm)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    env = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "lebombo_4k.exr"))
    w.node_tree.links.new(env.outputs["Color"], w.node_tree.nodes["Background"].inputs["Color"])
    for nm, loc, en, sz in (("A", (-0.10, 0.12, 0.30), 4.0, 0.12), ("B", (0.14, -0.10, 0.26), 2.0, 0.20), ("C", (0.02, 0.30, 0.10), 1.0, 0.15)):
        ld = bpy.data.lights.new(nm, "AREA"); ld.energy = en; ld.size = sz
        lo = bpy.data.objects.new(nm, ld); lo.location = loc; sc.collection.objects.link(lo)
        lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    c = [float(v) for v in os.environ.get("CAM", "0.05,-0.12,0.16").split(",")]
    t = [float(v) for v in os.environ.get("TGT", "0,0,0.002").split(",")]
    cam.location = c; cam.rotation_euler = (Vector(t) - Vector(c)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = float(os.environ.get("LENS", "70")); cd.clip_start = 0.005
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("S", "48")); sc.cycles.use_denoising = True
    sc.render.resolution_x = int(os.environ.get("RX", "900")); sc.render.resolution_y = int(os.environ.get("RY", "700"))
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = float(os.environ.get("EXP", "-2.5"))
    sc.render.filepath = sys.argv[-1]
    bb = [p.matrix_world @ Vector(v) for v in p.bound_box]
    print("BBOX mm", [round((max(v[i] for v in bb) - min(v[i] for v in bb)) * 1000, 2) for i in range(3)])
    bpy.ops.render.render(write_still=True)
