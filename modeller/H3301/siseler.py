"""Kutudaki eski görseldeki şişelerin markasız modelleri.
1) Kare kesitli 1 L zeytinyağı şişesi (altın kapak, sade etiket)
2) Dökme ağızlı (paslanmaz) yağ şişesi
3) Koyu renkli soya / sirke şişesi, mantar tıpa
4) Küçük yuvarlak yağ şişesi, mantar tıpa
"""
import bpy, bmesh, math


def _lathe(name, prof, col, mat, n=4.0, ax=1.0, ay=1.0, seg=72, cap_top=True):
    """Döndürme gövdesi; n>2 ise süperelips kesit (kare köşeli şişe)."""
    bm = bmesh.new()
    rings = []
    for r, h in prof:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            c, s = math.cos(a), math.sin(a)
            if n != 2.0:
                c = math.copysign(abs(c) ** (2 / n), c)
                s = math.copysign(abs(s) ** (2 / n), s)
            ring.append(bm.verts.new((r * c * ax, r * s * ay, h)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    if cap_top:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    o.data.materials.append(mat)
    return o


def _m(name, color, rough=0.3, metal=0.0, trans=0.0, ior=1.45, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Transmission Weight"].default_value = trans
    p.inputs["IOR"].default_value = ior
    p.inputs["Coat Weight"].default_value = coat
    return m


def _cork():
    m = bpy.data.materials.new("Mantar"); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.85
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; nz.inputs["Detail"].default_value = 4
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (0.33, 0.20, 0.10, 1)
    rp.color_ramp.elements[1].color = (0.70, 0.52, 0.32, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m


def build_all(col, spots):
    """spots: dict isim -> (x, y, z) taban merkezi (metre)."""
    glass = _m("Cam", (0.97, 0.99, 0.97), rough=0.02, trans=1.0, ior=1.5)
    glass_dark = _m("CamKoyu", (0.30, 0.18, 0.10), rough=0.03, trans=1.0, ior=1.5)
    oil = _m("Yag", (0.86, 0.62, 0.06), rough=0.02, trans=1.0, ior=1.47)
    oil_green = _m("YagYesil", (0.72, 0.66, 0.10), rough=0.02, trans=1.0, ior=1.47)
    soy = _m("Soya", (0.05, 0.02, 0.01), rough=0.05, trans=0.6, ior=1.4)
    gold = _m("AltinKapak", (0.80, 0.60, 0.25), rough=0.25, metal=1.0)
    steel = _m("Paslanmaz", (0.85, 0.86, 0.88), rough=0.18, metal=1.0)
    black = _m("SiyahPlastik", (0.02, 0.02, 0.02), rough=0.35)
    label = _m("EtiketKrem", (0.93, 0.89, 0.78), rough=0.6)
    label_band = _m("EtiketBant", (0.12, 0.30, 0.12), rough=0.55)
    cork = _cork()
    out = []

    def place(objs, loc):
        for o in objs:
            o.location = (o.location[0] + loc[0], o.location[1] + loc[1], o.location[2] + loc[2])
            out.append(o)

    # 1) kare zeytinyağı şişesi: 62 x 62 x 300 mm
    if "kare" in spots:
        r = 0.031; n = 5.0
        body = [(0.0, 0.0), (r * 0.94, 0.0), (r, 0.004), (r, 0.205), (r * 0.92, 0.222), (r * 0.62, 0.238),
                (0.0145, 0.252), (0.0125, 0.262), (0.0125, 0.272)]
        o1 = _lathe("KareSise", body, col, glass, n=n)
        o2 = _lathe("KareYag", [(0.0, 0.003), (r * 0.95, 0.003), (r * 0.95, 0.20), (r * 0.8, 0.215), (0.0, 0.215)], col, oil_green, n=n)
        o3 = _lathe("KareKapak", [(0.0, 0.262), (0.0155, 0.262), (0.0155, 0.300), (0.0145, 0.302), (0.0, 0.302)], col, gold)
        o4 = _lathe("KareEtiket", [(r * 1.004, 0.060), (r * 1.004, 0.165)], col, label, n=n, cap_top=False)
        o5 = _lathe("KareEtiketBant", [(r * 1.007, 0.150), (r * 1.007, 0.158)], col, label_band, n=n, cap_top=False)
        place([o1, o2, o3, o4, o5], spots["kare"])

    # 2) dökme ağızlı yağ şişesi: Ø 56 x 270 mm + ağız
    if "dokme" in spots:
        r = 0.028
        o1 = _lathe("DokmeSise", [(0.0, 0.0), (r * 0.9, 0.0), (r, 0.006), (r, 0.17), (r * 0.82, 0.20), (0.012, 0.236),
                                  (0.012, 0.250)], col, glass)
        o2 = _lathe("DokmeYag", [(0.0, 0.004), (r * 0.94, 0.004), (r * 0.94, 0.15), (0.0, 0.15)], col, oil)
        o3 = _lathe("DokmeTipa", [(0.0, 0.244), (0.0125, 0.244), (0.0135, 0.262), (0.0, 0.262)], col, black)
        o4 = _lathe("DokmeAgiz", [(0.0, 0.262), (0.0045, 0.262), (0.0035, 0.300), (0.0, 0.300)], col, steel)
        o4.rotation_euler = (math.radians(14), 0, 0)
        o5 = _lathe("DokmeKapakcik", [(0.0, 0.296), (0.0052, 0.296), (0.0052, 0.306), (0.0, 0.306)], col, steel)
        o5.rotation_euler = (math.radians(14), 0, 0)
        place([o1, o2, o3, o4, o5], spots["dokme"])

    # 3) koyu soya / sirke şişesi: Ø 46 x 165 mm, mantar tıpa
    if "koyu" in spots:
        r = 0.023
        o1 = _lathe("KoyuSise", [(0.0, 0.0), (r * 0.9, 0.0), (r, 0.005), (r, 0.115), (r * 0.7, 0.135), (0.011, 0.145),
                                 (0.011, 0.158)], col, glass_dark)
        o2 = _lathe("KoyuSivi", [(0.0, 0.004), (r * 0.93, 0.004), (r * 0.93, 0.12), (0.0, 0.12)], col, soy)
        o3 = _lathe("KoyuMantar", [(0.0, 0.150), (0.0105, 0.150), (0.0125, 0.172), (0.0, 0.172)], col, cork)
        place([o1, o2, o3], spots["koyu"])

    # 4) küçük yuvarlak yağ şişesi: Ø 52 x 150 mm, geniş mantar tıpa
    if "mantar" in spots:
        r = 0.026
        o1 = _lathe("MantarSise", [(0.0, 0.0), (r * 0.88, 0.0), (r, 0.008), (r, 0.10), (r * 0.8, 0.118), (0.014, 0.126),
                                   (0.014, 0.140)], col, glass)
        o2 = _lathe("MantarYag", [(0.0, 0.004), (r * 0.94, 0.004), (r * 0.94, 0.098), (0.0, 0.098)], col, oil)
        o3 = _lathe("MantarTipa", [(0.0, 0.132), (0.0135, 0.132), (0.0155, 0.158), (0.0150, 0.160), (0.0, 0.160)], col, cork)
        place([o1, o2, o3], spots["mantar"])
    return out
