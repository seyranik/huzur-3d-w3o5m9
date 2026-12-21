# Parça 7 – Gri plastik köprü / tel ara tutucu (iki ucunda tele tıklanan C klips)
# Plan: X boy (klips dıştan dışa 95), Y köprü yönü; Z kalınlık. Kollar y=0, köprü y=+H.
import bpy, bmesh, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/usr/local/lib/python3.13/site-packages")
from shapely.geometry import LineString, Point, Polygon, MultiPolygon
from shapely.ops import unary_union
from plaka import box, cyl, lathe, diff, MM, DUZ

L_TOP = 95.0          # klips dış → klips dış (kumpas)
B_KOP = 56.5          # köprü bacakları dıştan dışa (kumpas)
D_KL = 10.0           # klips dış çapı (kumpas)
D_KL_IC = 6.2         # klips iç (Ø6 tel)
A_KL = 4.6            # klips ağız açıklığı (foto)
H_KL = 17.0           # klips boyu (Z) (yan foto)
B_SR = 9.0            # şerit eni (kumpas)
H_SR = 9.0            # şerit yüksekliği Z (yan foto ~8.5-9)
T_ET = 3.0            # gövde/ağ et kalınlığı (kumpas)
T_KB = 3.0            # + kesitin dik kaburgası (et 3 mm)
H_KOP = 23.5 if "D1" in DUZ else 19.0          # köprü yüksekliği (kol ekseni → köprü üst şerit ekseni) (foto)
R_BUK = 6.0           # şerit dönüş yarıçapı (eksen)
R_TAB, TAB_TAS = (12.9, 2.5) if "D2" in DUZ else (8.0, 2.5)   # köprü ortasındaki yarım ay çıkıntı
ZC = H_SR/2


def fillet2d(pts, r, n=14):
    out = [pts[0]]
    for i in range(1, len(pts)-1):
        A, P, B = Vector(pts[i-1]), Vector(pts[i]), Vector(pts[i+1])
        d1 = (P-A).normalized(); d2 = (B-P).normalized()
        th = math.acos(max(-1, min(1, d1.dot(d2))))
        t = r*math.tan(th/2); p1 = P - d1*t; p2 = P + d2*t
        nrm = Vector((-d1.y, d1.x)) if d1.x*d2.y - d1.y*d2.x > 0 else Vector((d1.y, -d1.x))
        C = p1 + nrm*r
        a1 = math.atan2((p1-C).y, (p1-C).x); a2 = math.atan2((p2-C).y, (p2-C).x); da = a2 - a1
        while da > math.pi: da -= 2*math.pi
        while da < -math.pi: da += 2*math.pi
        for k in range(n+1):
            a = a1 + da*k/n; out.append((C.x + r*math.cos(a), C.y + r*math.sin(a)))
    out.append(pts[-1]); return out


def extrude(name, geom, z0, z1):
    polys = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    bm = bmesh.new()
    for pg in polys:
        pg = pg.simplify(0.01)
        co = list(pg.exterior.coords)[:-1]
        vs = [bm.verts.new((x*MM, y*MM, z0*MM)) for x, y in co]
        f = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z = z1*MM
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


R_IC = 1.0            # + kesit iç köşe radiusu
R_DIS = 0.6           # + kesit kol uçlarının radiusu


def arti_profil(n=8):
    """Köşeleri yuvarlatılmış + kesit (mm): plaka B_SR x T_ET, dik kaburga T_KB x H_SR."""
    a, t, h, k = B_SR/2, T_ET/2, H_SR/2, T_KB/2
    P = [(a, -t), (a, t), (k, t), (k, h), (-k, h), (-k, t), (-a, t), (-a, -t), (-k, -t), (-k, -h), (k, -h), (k, -t)]
    R = [R_DIS, R_DIS, R_IC, R_DIS, R_DIS, R_IC, R_DIS, R_DIS, R_IC, R_DIS, R_DIS, R_IC]
    out = []
    N = len(P)
    for i in range(N):
        A, Pp, B = Vector(P[i-1]), Vector(P[i]), Vector(P[(i+1) % N]); r = R[i]
        d1 = (Pp-A).normalized(); d2 = (B-Pp).normalized()
        cr = d1.x*d2.y - d1.y*d2.x
        th = math.acos(max(-1, min(1, d1.dot(d2)))); t_ = r*math.tan(th/2)
        p1 = Pp - d1*t_; p2 = Pp + d2*t_
        nrm = Vector((-d1.y, d1.x)) if cr > 0 else Vector((d1.y, -d1.x))
        C = p1 + nrm*r
        a1 = math.atan2((p1-C).y, (p1-C).x); a2 = math.atan2((p2-C).y, (p2-C).x); da = a2 - a1
        while da > math.pi: da -= 2*math.pi
        while da < -math.pi: da += 2*math.pi
        for j in range(n+1):
            an = a1 + da*j/n; out.append((C.x + r*math.cos(an), C.y + r*math.sin(an)))
    return out


def sweep(name, path):
    prof = arti_profil()
    pc = bpy.data.curves.new(name + "_pr", "CURVE"); pc.dimensions = "2D"
    sp = pc.splines.new("POLY"); sp.points.add(len(prof)-1)
    for i, (x, y) in enumerate(prof): sp.points[i].co = (x*MM, y*MM, 0, 1)
    sp.use_cyclic_u = True
    po = bpy.data.objects.new(name + "_pr", pc); bpy.context.collection.objects.link(po)
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.twist_mode = "Z_UP"
    sp = cu.splines.new("POLY"); sp.points.add(len(path)-1)
    for i, (x, y) in enumerate(path): sp.points[i].co = (x*MM, y*MM, ZC*MM, 1)
    cu.bevel_mode = "OBJECT"; cu.bevel_object = po; cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o); bpy.data.objects.remove(po)
    m = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(m)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return m


def build(mat=None):
    xk = L_TOP/2 - D_KL/2
    if "D3" in DUZ: xk = L_TOP/2 - 3.8      # 95 mm klips UÇLARINDAN ölçülür (IMG_6847)
    xb = B_KOP/2 - B_SR/2
    path = fillet2d([(-xk - 0.4, 0), (-xb, 0), (-xb, H_KOP), (xb, H_KOP), (xb, 0), (xk + 0.4, 0)], R_BUK, 18)
    p = sweep("Parca7_Kopru", path)
    # yarım ay çıkıntı (plaka düzleminde, plaka kalınlığında)
    from shapely.geometry import box as sbox
    tab = Point(0, H_KOP + B_SR/2 + TAB_TAS - R_TAB).buffer(R_TAB, 64).intersection(sbox(-50, H_KOP + B_SR/2 - 1.0, 50, 60))
    parts = [extrude("tab", tab, ZC - T_ET/2, ZC + T_ET/2)]
    for s in (-1, 1):
        k = cyl(f"kl{s}", D_KL/2*MM, (ZC - H_KL/2)*MM, (ZC + H_KL/2)*MM, s*xk*MM, 0, 64)
        x0, x1 = sorted((s*(xk + 1.0), s*(xk + D_KL)))
        diff(k, [extrude(f"ag{s}", Polygon([(x0, -A_KL/2), (x1, -A_KL/2), (x1, A_KL/2), (x0, A_KL/2)]), ZC - H_KL, ZC + H_KL)])
        if "D3" in DUZ:   # ağız uçları yuvarlak C kesit
            bpy.data.objects.remove(k, do_unlink=True)
            hal = Point(s*xk, 0).buffer(D_KL/2, 64).difference(Point(s*xk, 0).buffer(D_KL_IC/2 - 0.12, 64)).difference(Polygon([(x0, -A_KL/2), (x1, -A_KL/2), (x1, A_KL/2), (x0, A_KL/2)]))
            hal = hal.buffer(-0.7, 24).buffer(0.7, 24).union(Point(s*(xk - 1.5), 0).buffer(3.3, 48).intersection(hal))
            k = extrude(f"kl{s}", hal, ZC - H_KL/2, ZC + H_KL/2)
        parts.append(k)
    diff(p, parts, union=True)
    diff(p, [cyl(f"kj{s}", D_KL_IC/2*MM, (ZC - H_KL)*MM, (ZC + H_KL)*MM, s*xk*MM, 0, 72) for s in (-1, 1)])
    bv = p.modifiers.new("bv", "BEVEL"); bv.width = 0.4*MM; bv.segments = 2; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(60)
    bpy.context.view_layer.objects.active = p; bpy.ops.object.modifier_apply(modifier="bv")
    for f in p.data.polygons: f.use_smooth = True
    try: p.data.set_sharp_from_angle(angle=math.radians(50))
    except Exception: pass
    p.data.materials.clear()
    if mat: p.data.materials.append(mat)
    return p


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    m = bpy.data.materials.new("Plastik_Gri"); m.use_nodes = True
    pb = m.node_tree.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.50, 0.53, 0.56, 1); pb.inputs["Roughness"].default_value = 0.42
    p = build(m)
    _zs = [(p.matrix_world @ v.co).z for v in p.data.vertices]; ZMIN, ZMAX = min(_zs), max(_zs)
    p.location.z = -ZMIN
    yuz = os.environ.get("YUZ", "on")
    if yuz == "arka":
        p.rotation_euler = (math.pi, 0, 0); p.location.z = ZMAX - 2*ZMIN if False else ZMAX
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
