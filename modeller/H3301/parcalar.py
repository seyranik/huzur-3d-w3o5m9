"""H3301 montaj şemasındaki bağlantı parçaları ve vidalar.

Ray–sepet bağlantısı (duvardan sepete doğru, vida ekseninde):
  M4x10 RYSB vida başı (iç kızağın duvar tarafında)
  -> iç kızak gövdesi (oval delik)
  -> 4 no SAC PARÇA (rayın üstünde, ray ile teller arasında; kavisli uçları alt teli ve orta teli dıştan sarar)
  -> [alt tel ile orta tel arası boşluk]
  -> 3 no PLASTİK PARÇA (sepetin içinde; iki teli içeriden kavrar, göbeği sac parçaya dayanır)
  -> M4 SOMUN (sepetin içinde, plastik parçanın ortasında)

Kapak bağlantısı (6 no, 2 takım):
  delikli plaka (kapağa M5x10 YHB havşa başlı vidayla) +
  ayar braketi: ön U demirinin iki bacağına geçen burçlar, aralarında kol, uçlarda plakaya
  M5x10 RYSB vidayla bağlanan ayaklar.
"""
import bpy, math

MM = 0.001
WIRE_R = 3.0 * MM   # 6 mm tel


def _link(o, col):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    return o


def _box(name, x0, x1, y0, y1, z0, z1, mat, col, bevel=0.0005):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name
    o.scale = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=b.name)
    o.data.materials.append(mat)
    return _link(o, col)


def _cyl(name, axis, a0, a1, c1, c2, r, mat, col, verts=32):
    """axis 'x': c1=y,c2=z ; 'y': c1=x,c2=z ; 'z': c1=x,c2=y"""
    rot = {"x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0), "z": (0, 0, 0)}[axis]
    m = (a0 + a1) / 2
    loc = {"x": (m, c1, c2), "y": (c1, m, c2), "z": (c1, c2, m)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=abs(a1 - a0), vertices=verts, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = verts > 8
    return _link(o, col)


def _diff(obj, cutters):
    for c in cutters:
        m = obj.modifiers.new("d", "BOOLEAN"); m.operation = "DIFFERENCE"; m.solver = "EXACT"; m.object = c
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.data.objects.remove(c, do_unlink=True)
    return obj


def _join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def _arc_lip(name, axis_y0, axis_y1, xc, zc, r_in, r_out, a0, a1, mat, col, seg=12):
    """Teli saran kavisli dudak: xz düzleminde halka dilimi (a0..a1 radyan), y boyunca uzatılır."""
    import bmesh
    bm = bmesh.new()
    pts = []
    for i in range(seg + 1):
        a = a0 + (a1 - a0) * i / seg
        pts.append((xc + r_out * math.cos(a), zc + r_out * math.sin(a)))
    for i in range(seg, -1, -1):
        a = a0 + (a1 - a0) * i / seg
        pts.append((xc + r_in * math.cos(a), zc + r_in * math.sin(a)))
    A = [bm.verts.new((x, axis_y0, z)) for x, z in pts]
    B = [bm.verts.new((x, axis_y1, z)) for x, z in pts]
    n = len(pts)
    bm.faces.new(A); bm.faces.new(list(reversed(B)))
    for i in range(n):
        bm.faces.new((A[(i + 1) % n], A[i], B[i], B[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o.data.materials.append(mat)
    return o


def pan_screw(name, axis, sign, base, c1, c2, d, L, mat, col):
    """Yıldız yuvarlak silindir başlı (RYSB) vida. base: başın oturduğu yüzey, sign: başın baktığı yön."""
    idx = {"x": 0, "y": 1, "z": 2}[axis]; o = [i for i in range(3) if i != idx]
    hh = 0.6 * d
    # baş: 3 kademeli döndürme profili (tek gövde, boolean yok)
    import bmesh
    prof = [(0.0, 0.0), (d * 0.9, 0.0), (d * 0.9, hh * 0.45), (d * 0.78, hh * 0.75), (d * 0.5, hh * 0.95), (0.0, hh)]
    bm = bmesh.new(); seg = 32; rings = []
    for r, h in prof:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            v = [0, 0, 0]; v[idx] = base + sign * h; v[o[0]] = c1 + r * math.cos(a); v[o[1]] = c2 + r * math.sin(a)
            ring.append(bm.verts.new(v))
        rings.append(ring)
    for A, B in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.contextual_create(bm, geom=[v for v in bm.verts if abs(v.co[idx] - base) < 1e-7])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    head = bpy.data.objects.new(name + "_VidaBasi", me); col.objects.link(head); head.data.materials.append(mat)
    # yıldız oyuğu (koyu iki çubuk, başın üstüne gömülü)
    top = base + sign * hh
    marks = []
    for k in (0, 1):
        dims = [None, None, None]
        dims[idx] = (top - sign * 0.9 * MM, top + sign * 0.15 * MM)
        w = [(d * 0.42, 0.4 * MM), (0.4 * MM, d * 0.42)][k]
        dims[o[0]] = (c1 - w[0], c1 + w[0]); dims[o[1]] = (c2 - w[1], c2 + w[1])
        marks.append(_box(name + f"_y{k}", min(dims[0]), max(dims[0]), min(dims[1]), max(dims[1]), min(dims[2]), max(dims[2]),
                          bpy.data.materials.get("YildizOyuk") or _dark(), col, 0))
    return [head] + marks + [_cyl(name + "_Govde", axis, base, base - sign * L, c1, c2, d / 2 * 0.92, mat, col, 20)]


def _dark():
    m = bpy.data.materials.new("YildizOyuk"); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.05, 0.05, 0.055, 1); p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = 0.5
    return m


def csk_screw(name, axis, sign, base, c1, c2, d, L, mat, col):
    """Yıldız havşa başlı (YHB) vida: baş yüzeyi 'base' düzleminde, havşa içeri doğru."""
    idx = {"x": 0, "y": 1, "z": 2}[axis]
    bpy.ops.mesh.primitive_cone_add(radius1=d * 0.95, radius2=d * 0.5, depth=0.55 * d, vertices=32)
    h = bpy.context.object; h.name = name + "_VidaBasi"
    rot = {"x": (0, -math.pi / 2 * sign, 0), "y": (math.pi / 2 * sign, 0, 0), "z": (0 if sign > 0 else math.pi, 0, 0)}[axis]
    h.rotation_euler = rot
    loc = [0, 0, 0]; o = [i for i in range(3) if i != idx]
    loc[idx] = base - sign * 0.275 * d; loc[o[0]], loc[o[1]] = c1, c2
    h.location = loc
    bpy.ops.object.transform_apply(location=False, rotation=True)
    h.data.materials.append(mat); _link(h, col)
    out = [h, _cyl(name + "_Govde", axis, base, base - sign * L, c1, c2, d / 2 * 0.92, mat, col, 20)]
    return out


def _rounded_prism(name, x0, x1, z0, z1, r, y0, y1, mat, col, seg=6):
    """xz düzleminde köşeleri r yarıçapla yuvarlatılmış dikdörtgen, y0..y1 boyunca."""
    import bmesh
    pts = []
    for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, math.pi / 2), (x0 + r, z0 + r, math.pi), (x1 - r, z0 + r, 1.5 * math.pi)):
        for i in range(seg + 1):
            a = a0 + (math.pi / 2) * i / seg
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    bm = bmesh.new()
    A = [bm.verts.new((x, y0, z)) for x, z in pts]
    B = [bm.verts.new((x, y1, z)) for x, z in pts]
    n = len(pts)
    bm.faces.new(A); bm.faces.new(list(reversed(B)))
    for i in range(n):
        bm.faces.new((A[(i + 1) % n], A[i], B[i], B[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o.data.materials.append(mat)
    return o


def rail_clip(name, xr, yc, zc, half_span, col, RM):
    """Duvardan sepete: M4 vida başı (iç kızağın duvar tarafı) -> ray -> 4 no SAC PARÇA -> 1 mm boşluk
    -> 3 no PLASTİK PARÇA (kalın blok, alt teli ve orta teli içine alır, uçları radüslü, iki dikey oluklu)
    -> M4 SOMUN (plastiğin içine gömülü, altıgeni sepet tarafından görünür)."""
    gri, sac, vida = RM["plastik_gri"], RM["sac"], RM["vida"]
    out = []
    x_web = xr - 9.6 * MM            # iç kızağın sepete bakan yüzü
    x_s = x_web - 1.5 * MM           # sac parçanın sepet tarafı
    x_pf = x_s - 1.0 * MM            # plastiğin sac tarafı (1 mm boşluk)
    x_tel = x_s - WIRE_R             # tel ekseni
    x_p = x_tel - WIRE_R - 5.0 * MM  # plastiğin sepet içi yüzü
    hs = half_span
    # ---- 4 no SAC PARÇA (önceki sürüm): düz orta kısım + iki ucu teli dıştan saran radüslü kavis
    sp = _box(name + "_S4", x_s, x_web, yc - 8 * MM, yc + 8 * MM, zc - hs, zc + hs, sac, col, 0)
    _diff(sp, [_cyl(name + "_s4d", "x", x_s - 1 * MM, x_web + 1 * MM, yc, zc, 2.2 * MM, sac, col)])
    lips = []
    for s in (-1, 1):
        a0, a1 = (0.0, math.pi * 0.5) if s > 0 else (-math.pi * 0.5, 0.0)
        lips.append(_arc_lip(name + f"_S4u{s}", yc - 8 * MM, yc + 8 * MM, x_tel, zc + s * hs, WIRE_R + 0.05 * MM,
                             WIRE_R + 1.55 * MM, a0, a1, sac, col))
    out.append(_join([sp] + lips, name + "_SacParca4"))
    # ---- 3 no PLASTİK PARÇA: sepet içi gövde (uçlar radüslü) + ortası sac'a 1 mm kalana dek dolu
    x_b = x_tel - 1.0 * MM           # gövdenin sac tarafı: sac kavisinin ucuna 1 mm
    body = _rounded_prism(name + "_P3", x_p, x_b, zc - hs - 6.5 * MM, zc + hs + 6.5 * MM, 3.0 * MM,
                          yc - 11 * MM, yc + 11 * MM, gri, col)
    fill = _box(name + "_P3dolgu", x_b - 0.3 * MM, x_pf, yc - 11 * MM, yc + 11 * MM, zc - hs, zc + hs, gri, col, 0)
    fcut = [_cyl(name + f"_fk{s}", "y", yc - 13 * MM, yc + 13 * MM, x_tel, zc + s * hs, WIRE_R + 0.1 * MM, gri, col, 24) for s in (-1, 1)]
    for s in (-1, 1):   # sac kavisine 1 mm boşluk
        z0, z1 = (zc + hs - 1 * MM, zc + hs + 10 * MM) if s > 0 else (zc - hs - 10 * MM, zc - hs + 1 * MM)
        fcut.append(_box(name + f"_fb{s}", x_tel, x_pf + 1 * MM, yc - 13 * MM, yc + 13 * MM, z0, z1, gri, col, 0))
    fcut.append(_cyl(name + "_fvd", "x", x_b - 1 * MM, x_pf + 1 * MM, yc, zc, 2.2 * MM, gri, col, 24))
    _diff(fill, fcut)
    cut = [_cyl(name + f"_tk{s}", "y", yc - 13 * MM, yc + 13 * MM, x_tel, zc + s * hs, WIRE_R + 0.1 * MM, gri, col, 24) for s in (-1, 1)]
    cut.append(_cyl(name + "_vd", "x", x_p - 1 * MM, x_b + 1 * MM, yc, zc, 2.2 * MM, gri, col, 24))
    # somun yuvası (altıgen) + çevresinde yuvarlak havuz
    cut.append(_cyl(name + "_sy", "x", x_p - 1 * MM, x_p + 3.4 * MM, yc, zc, 4.15 * MM, gri, col, 6))
    cut.append(_cyl(name + "_hv", "x", x_p - 1 * MM, x_p + 1.0 * MM, yc, zc, 6.5 * MM, gri, col, 40))
    # iki dikey oluk (sepet tarafı)
    for s in (-1, 1):
        cut.append(_box(name + f"_ol{s}", x_p - 1 * MM, x_p + 1.0 * MM, yc + s * 7 * MM - 1.0 * MM, yc + s * 7 * MM + 1.0 * MM,
                        zc - hs - 2 * MM, zc + hs + 2 * MM, gri, col, 0))
    _diff(body, cut)
    body = _join([body, fill], name + "_PlastikParca3")
    bv = body.modifiers.new("b", "BEVEL"); bv.width = 0.5 * MM; bv.segments = 2; bv.limit_method = "ANGLE"
    for f in body.data.polygons: f.use_smooth = False
    out.append(body)
    # ---- M4x10 RYSB: baş iç kızağın duvar tarafında
    L = (x_web + 1.2 * MM) - (x_p + 0.3 * MM)
    out += pan_screw(name + "_M4", "x", +1, x_web + 1.2 * MM, yc, zc, 4 * MM, L, vida, col)
    # ---- M4 somun: yuvaya gömülü, yüzü plastikle aynı hizada
    nut = _cyl(name + "_Somun", "x", x_p + 1.0 * MM, x_p + 4.2 * MM, yc, zc, 4.04 * MM, vida, col, 6)
    _diff(nut, [_cyl(name + "_sd", "x", x_p, x_p + 5 * MM, yc, zc, 1.7 * MM, vida, col)])
    out.append(nut)
    return out


def door_plate(name, zc, y_u, U_W, col, mat, vida):
    """Sepet yerel koordinatı. y_u: ön U demiri ekseni, ±U_W bacaklar. Kapağın arka yüzü y = -12 mm."""
    out = []
    y0, y1 = -12 * MM, -6 * MM      # plaka: kapağa dayanır
    plate = _box(name + "_Plaka", -45 * MM, 45 * MM, y0, y1, zc - 20 * MM, zc + 20 * MM, mat, col, 1.2 * MM)
    cut = []
    for x in (-36, -12, 12, 36):
        for z in (-11, 11):
            cut.append(_cyl(name + f"_d{x}{z}", "y", y0 - 1 * MM, y1 + 1 * MM, x * MM, zc + z * MM, 2.6 * MM, mat, col, 24))
    for x in (-24, 0, 24):
        for z in (-11, 11):
            cut.append(_box(name + f"_r{x}{z}", (x - 2) * MM, (x + 2) * MM, y0 - 1 * MM, y1 + 1 * MM, zc + (z - 2.5) * MM, zc + (z + 2.5) * MM, mat, col, 0))
    for x in (-36, 36):
        cut.append(_cyl(name + f"_a{x}", "y", y0 - 1 * MM, y1 + 1 * MM, x * MM, zc, 2.6 * MM, mat, col, 24))
    for x in (-18, 18):
        c = _cyl(name + f"_o{x}", "y", y0 - 1 * MM, y1 + 1 * MM, x * MM, zc, 2.6 * MM, mat, col, 24); c.scale.x = 2.0
        bpy.context.view_layer.objects.active = c; bpy.ops.object.transform_apply(scale=True); cut.append(c)
    _diff(plate, cut)
    out.append(plate)
    # plaka -> kapak: M5x10 YHB havşa başlı (2 adet)
    for x, z in ((-12, 11), (12, -11)):
        out += csk_screw(name + f"_YHB{x}", "y", +1, y1, x * MM, zc + z * MM, 5 * MM, 10 * MM, vida, col)
    # ---- ayar braketi: U bacaklarına geçen burçlar + kol + plakaya vidalanan ayaklar
    br = []
    for s in (-1, 1):
        sl = _cyl(name + f"_Burc{s}", "z", zc - 8 * MM, zc + 8 * MM, s * U_W, y_u, 6.5 * MM, mat, col, 40)
        _diff(sl, [_cyl(name + f"_bd{s}", "z", zc - 9 * MM, zc + 9 * MM, s * U_W, y_u, WIRE_R + 0.1 * MM, mat, col, 32)])
        br.append(sl)
        # burçtan dışa ayak kolu ve plakaya dayanan ayak
        br.append(_box(name + f"_AyakKol{s}", s * (U_W + 5 * MM), s * (31 * MM), y_u - 3 * MM, y_u + 3 * MM,
                       zc - 4 * MM, zc + 4 * MM, mat, col, 0.6 * MM))
        foot = _box(name + f"_Ayak{s}", s * (30 * MM), s * (42 * MM), y1, y_u + 3 * MM, zc - 7 * MM, zc + 7 * MM, mat, col, 1.0 * MM)
        _diff(foot, [_cyl(name + f"_fd{s}", "y", y1 - 1 * MM, y_u + 4 * MM, s * 36 * MM, zc, 2.7 * MM, mat, col, 24)])
        br.append(foot)
    br.append(_box(name + "_Kol", -U_W + 5 * MM, U_W - 5 * MM, y_u - 3 * MM, y_u + 3 * MM, zc - 4 * MM, zc + 4 * MM, mat, col, 0.6 * MM))
    out.append(_join(br, name + "_Braket"))
    # braket -> plaka: M5x10 RYSB (2 adet), başlar sepet tarafında
    for s in (-1, 1):
        out += pan_screw(name + f"_RYSB{s}", "y", +1, y_u + 3 * MM, s * 36 * MM, zc, 5 * MM, 10 * MM + (y_u + 3 * MM - y1) / MM * MM, vida, col)
    return out
