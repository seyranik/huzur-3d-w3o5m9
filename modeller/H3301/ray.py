"""Minnes 46SC x 450 mm frenli teleskopik ray — teknik çizimlerden birebir.
Dış: 448 x 45.70 x 9.56 mm (sac 1.2)   İç: 443.5 x 24.26 x 8.3 mm
Eksen: ray boyu dünya y, gövde (web) yz düzleminde, derinlik x.
"""
import bpy, bmesh, math
from mathutils import Vector

MM = 0.001


def _poly_prism(name, pts_xz, y0, y1, mat, col):
    """xz düzlemindeki kapalı profil, y0..y1 boyunca uzatılır."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts_xz]
    b = [bm.verts.new((x, y1, z)) for x, z in pts_xz]
    n = len(pts_xz)
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o.data.materials.append(mat)
    return o


def _c_profile(xw, depth, h, t, lip, open_dir):
    """C profil kesiti (x,z). xw: gövde dış yüzü x; open_dir -1 => flanşlar -x yönüne açılır.
    Flanş uçlarında bilye yatağı için içe kıvrık dudak (lip)."""
    d = open_dir
    hz = h / 2
    x0 = xw
    x1 = xw + d * depth
    pts = [
        (x0, -hz), (x1, -hz), (x1, -hz + lip), (x1 - d * t, -hz + lip), (x1 - d * t, -hz + t),
        (x0 + d * t, -hz + t), (x0 + d * t, hz - t), (x1 - d * t, hz - t), (x1 - d * t, hz - lip),
        (x1, hz - lip), (x1, hz), (x0, hz),
    ]
    # yüzey normali tutarlılığı için saat yönü
    return pts if d < 0 else list(reversed(pts))


def _capsule(y, z, length, width, vertical=False, seg=10):
    """yz düzleminde oval delik (length uzunluk, width genişlik)."""
    r = width / 2
    L = max(length - width, 0) / 2
    pts = []
    for i in range(seg + 1):
        a = -math.pi / 2 + math.pi * i / seg
        pts.append((L + r * math.cos(a), r * math.sin(a)))
    for i in range(seg + 1):
        a = math.pi / 2 + math.pi * i / seg
        pts.append((-L + r * math.cos(a), r * math.sin(a)))
    if vertical:
        pts = [(b, a) for a, b in pts]
    return [(y + a, z + b) for a, b in pts]


def _circle(y, z, d, seg=20):
    return [(y + d / 2 * math.cos(2 * math.pi * i / seg), z + d / 2 * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def _cutter(name, shapes_yz, x0, x1, col):
    """yz düzlemindeki delik şekillerinden, x0..x1 boyunca kesici gövde."""
    bm = bmesh.new()
    for pts in shapes_yz:
        a = [bm.verts.new((x0, y, z)) for y, z in pts]
        b = [bm.verts.new((x1, y, z)) for y, z in pts]
        n = len(pts)
        bm.faces.new(a)
        bm.faces.new(list(reversed(b)))
        for i in range(n):
            bm.faces.new((a[(i + 1) % n], a[i], b[i], b[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o.hide_render = True; o.hide_viewport = True
    return o


def _cut(obj, cutter):
    m = obj.modifiers.new("Delikler", "BOOLEAN")
    m.operation = "DIFFERENCE"; m.solver = "EXACT"; m.object = cutter
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.selected_objects: o.select_set(False)
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def _bevel(obj, w=0.00025):
    b = obj.modifiers.new("Pah", "BEVEL"); b.width = w; b.segments = 2; b.limit_method = "ANGLE"
    obj.modifiers.new("Yumusat", "WEIGHTED_NORMAL")
    for p in obj.data.polygons: p.use_smooth = True


def _small_box(name, c, s, mat, col, bevel=0.0006):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    o = bpy.context.object; o.name = name; o.scale = s
    bpy.ops.object.transform_apply(scale=True)
    for cc in o.users_collection: cc.objects.unlink(o)
    col.objects.link(o)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    o.data.materials.append(mat)
    return o


def _screw(name, loc, axis_x_sign, head_d, mat, col):
    """yassı başlı yıldız vida başı, ray gövdesine dik (x ekseninde)."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=head_d / 2, location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (0.35, 1, 1)
    for cc in o.users_collection: cc.objects.unlink(o)
    col.objects.link(o)
    o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    # yıldız oyuğu
    for ang in (0, math.pi / 2):
        _small_box(name + f"_yildiz{ang:.1f}", (loc[0] + axis_x_sign * head_d * 0.17, loc[1], loc[2]),
                   (head_d * 0.08, head_d * 0.55 * abs(math.cos(ang)) + 0.0006, head_d * 0.55 * abs(math.sin(ang)) + 0.0006),
                   bpy.data.materials.get("RayKoyu") or mat, col, bevel=0)
    return o


def build_rail(tag, xr, zc, y_front, pull, col, M):
    """xr: dolap iç yan duvarı (dış rayın arka yüzü). zc: ray ekseni yüksekliği.
    y_front: dış rayın ön ucu. pull: çekilme miktarı (m). M: malzeme sözlüğü."""
    out = []
    t = 1.2 * MM
    # ---------------- DIŞ RAY (sabit) 448 x 45.70 x 9.56
    L_out = 448.0 * MM
    prof = _c_profile(xr, 9.56 * MM, 45.70 * MM, t, 3.2 * MM, -1)
    outer = _poly_prism(f"{tag}_DisRay", [(x, z + zc) for x, z in prof], y_front, y_front + L_out, M["ray"], col)
    # delikler (çizimde ölçüler ön uçtan, mm)
    def Y(u): return y_front + u * MM
    shapes = []
    shapes += [_circle(Y(25.40), zc, 4.2 * MM), _circle(Y(35.00), zc, 6.2 * MM), _capsule(Y(50.80), zc, 9 * MM, 4.4 * MM),
               _circle(Y(89.40), zc, 4.2 * MM), _circle(Y(99.00), zc, 6.2 * MM), _capsule(Y(114.80), zc, 9 * MM, 4.4 * MM),
               _circle(Y(227.00), zc, 6.2 * MM), _capsule(Y(239.70), zc, 9 * MM, 4.4 * MM),
               _circle(Y(7.0), zc, 3.0 * MM)]
    # U şeklinde kesilmiş dil yarıkları (ince U kanal) — 3 grup
    for ua, ub in ((20.0, 58.0), (84.0, 122.0), (222.0, 247.0)):
        w = 0.9 * MM
        top, bot = zc + 7.6 * MM, zc - 7.6 * MM
        shapes.append([(Y(ua), top), (Y(ub), top), (Y(ub), bot), (Y(ua), bot), (Y(ua), bot + w),
                       (Y(ub) - w, bot + w), (Y(ub) - w, top - w), (Y(ua), top - w)])
    # arka uç: iki oval ve iki U dilli yuvarlak delik, kare pencereler
    for s in (-1, 1):
        shapes.append(_capsule(Y(437.90), zc + s * 11.75 * MM, 3.6 * MM, 5.0 * MM, vertical=True))
        shapes.append(_circle(Y(404.80), zc + s * 7.25 * MM, 4.5 * MM))
        shapes.append([(Y(426.0), zc + s * 9.5 * MM - 2 * MM), (Y(430.0), zc + s * 9.5 * MM - 2 * MM),
                       (Y(430.0), zc + s * 9.5 * MM + 2 * MM), (Y(426.0), zc + s * 9.5 * MM + 2 * MM)])
    # orta kısımdaki iki dikdörtgen pencere (fren yatağı)
    for u in (300.0, 365.0):
        shapes.append([(Y(u - 6), zc - 6 * MM), (Y(u + 6), zc - 6 * MM), (Y(u + 6), zc + 6 * MM), (Y(u - 6), zc + 6 * MM)])
    _cut(outer, _cutter(f"{tag}_DisKesici", shapes, xr + 0.5 * MM, xr - 2.0 * MM, col))
    _bevel(outer); out.append(outer)
    # U dillerin içe basılmış yüzeyi (hafif kabartma)
    for ua, ub in ((20.0, 58.0), (84.0, 122.0), (222.0, 247.0)):
        _small_box(f"{tag}_Dil{ua}", (xr - 1.55 * MM, Y((ua + ub) / 2 + 1), zc), (0.6 * MM, (ub - ua - 3) * MM, 14 * MM), M["ray"], col, bevel=0.0002)

    # ---------------- ORTA KIZAK (yarı çekilir) — 444 x 37 mm
    L_mid = 444.0 * MM
    mp = _c_profile(xr - 1.6 * MM, 7.4 * MM, 36.0 * MM, t, 2.8 * MM, -1)
    ym = y_front + 2 * MM - pull * 0.5
    mid = _poly_prism(f"{tag}_OrtaKizak", [(x, z + zc) for x, z in mp], ym, ym + L_mid, M["ray"], col)
    ms = [_capsule(ym + 40 * MM, zc, 10 * MM, 5 * MM), _capsule(ym + 404 * MM, zc, 10 * MM, 5 * MM),
          _circle(ym + 222 * MM, zc, 6 * MM)]
    _cut(mid, _cutter(f"{tag}_OrtaKesici", ms, xr, xr - 4 * MM, col))
    _bevel(mid); out.append(mid)

    # bilye kafesleri: orta ile dış arasında (alt-üst), iç ile orta arasında
    def ball_cage(nm, y0, length, x, z_off, n):
        cage = _small_box(nm, (x, y0 + length / 2, zc), (2.0 * MM, length, 2 * z_off + 3 * MM), M["plastik_siyah"], col, bevel=0.0003)
        for i in range(n):
            for s in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1.75 * MM,
                                                     location=(x, y0 + (i + 0.5) * length / n, zc + s * z_off))
                b = bpy.context.object; b.name = f"{nm}_bilye{i}{s}"
                for cc in b.users_collection: cc.objects.unlink(b)
                col.objects.link(b); b.data.materials.append(M["krom"])
                for p in b.data.polygons: p.use_smooth = True
        return cage
    ball_cage(f"{tag}_BilyeDis", max(ym, y_front) + 0.03, 0.15, xr - 6.6 * MM, 19.6 * MM, 9)

    # ---------------- İÇ KIZAK (sepete bağlı) 443.5 x 24.26 x 8.3
    L_in = 443.5 * MM
    y_in_front = y_front + 4 * MM - pull
    # iç kızak C profili flanşları +x yönüne (duvara) açılır, gövdesi sepete bakar
    ip = _c_profile(xr - 9.6 * MM, 6.75 * MM, 24.26 * MM, t, 2.4 * MM, +1)
    inner = _poly_prism(f"{tag}_IcKizak", [(x, z + zc) for x, z in ip], y_in_front, y_in_front + L_in, M["ray"], col)

    # çizimde x=0 arka uç; dünyada arka uç y = y_in_front + L_in
    def YI(x): return y_in_front + L_in - x * MM
    # delikler: FRENSİZ uç kızak, kumpaslı fotoğraflardan (Ray_Frensiz/NOTLAR.md, 13 Ara 2026); x arka uçtan
    def grup(u_boy, u_en, u_yuv):   # boyuna oval (sepet klips vidası buradan geçer) + enine oval + yuvarlak
        return [_capsule(YI(u_boy), zc, 9.5 * MM, 4.5 * MM), _capsule(YI(u_en), zc, 9.5 * MM, 4.5 * MM, vertical=True),
                _circle(YI(u_yuv), zc, 4.6 * MM)]
    sh = grup(410.8, 394.9, 379.0) + grup(251.4, 235.95, 220.0) + grup(30.8, 46.5, 62.2)   # ön / orta / arka grup
    sh.append(_circle(YI(125.4), zc, 4.6 * MM))                                         # mandal arkasındaki tekil delik
    # arka uçtaki dil (13 x 10 mm çentik)
    sh.append([(YI(-0.5), zc - 6.5 * MM), (YI(6.0), zc - 6.5 * MM), (YI(6.0), zc - 5.0 * MM), (YI(-0.5), zc - 5.0 * MM)])
    sh.append([(YI(-0.5), zc + 5.0 * MM), (YI(6.0), zc + 5.0 * MM), (YI(6.0), zc + 6.5 * MM), (YI(-0.5), zc + 6.5 * MM)])
    _cut(inner, _cutter(f"{tag}_IcKesici", sh, xr - 9.0 * MM, xr - 11.5 * MM, col))
    _bevel(inner); out.append(inner)
    # iç kızak bilye kafesi
    ball_cage(f"{tag}_BilyeIc", ym + 0.05, 0.10, xr - 8.0 * MM, 10.4 * MM, 6)

    # ---------------- ayırma kolu (mavi/siyah) arka uçta, fren ünitesi
    _small_box(f"{tag}_AyirmaKolu", (xr - 10.6 * MM, YI(84.0), zc - 1.0 * MM), (1.6 * MM, 15 * MM, 9 * MM), M["plastik_siyah"], col)
    _small_box(f"{tag}_AyirmaMavi", (xr - 11.6 * MM, YI(78.0), zc - 1.0 * MM), (1.2 * MM, 6 * MM, 6 * MM), M["plastik_mavi"], col)
    _small_box(f"{tag}_FrenUnitesi", (xr - 4.5 * MM, y_front + 0.405, zc), (5.5 * MM, 0.060, 14 * MM), M["plastik_gri"], col, bevel=0.001)
    _small_box(f"{tag}_FrenPiston", (xr - 4.5 * MM, y_front + 0.367, zc), (2.2 * MM, 0.020, 3.0 * MM), M["krom"], col)
    # ön tampon
    _small_box(f"{tag}_OnTampon", (xr - 4.8 * MM, y_front + 0.004, zc), (6 * MM, 0.008, 30 * MM), M["plastik_siyah"], col)
    # dolaba bağlantı vidaları (dış ray, ön grup ve arka)
    for u in (35.0, 99.0, 227.0):
        _screw(f"{tag}_DolapVida{u}", (xr - 1.2 * MM, Y(u), zc), -1, 7.5 * MM, M["vida"], col)
    for s in (-1, 1):
        _screw(f"{tag}_ArkaVida{s}", (xr - 1.2 * MM, Y(404.8), zc + s * 7.25 * MM), -1, 7.0 * MM, M["vida"], col)
    return out
