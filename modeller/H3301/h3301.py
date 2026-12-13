"""H3301 Frenli Raylı Ahşap Tabanlı Şişelik ve Deterjanlık — 105x470x470 mm, C=150.
Kullanım:  python3 h3301.py [önizleme|son] [çıkış_klasörü]
Ölçüler metre. Sepet yerel ekseni: x genişlik (merkez 0), y derinlik (0 = ön), z yükseklik (0 = taban).
"""
import bpy, math, sys, os
from mathutils import Vector, Matrix

MODE = sys.argv[1] if len(sys.argv) > 1 else "onizleme"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.abspath("render")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- ölçüler
W, D, H = 0.105, 0.470, 0.470          # ürün G x D x Y
T6, T4 = 0.006, 0.004                  # tel çapları
WX = 0.04395                           # tel eksen yarı genişliği: 105 mm = ray 9,6 + sac 1,5 + sepet teli dıştan dışa 93,9
Y0, Y1 = T6 / 2, D - T6 / 2            # ön / arka tel ekseni
BOARD_T = 0.016                        # ahşap taban kalınlığı
PULL = float(os.environ.get("PULL", "0.30"))   # çekme miktarı

# dolap (C = 150 modül)
CAB_W, SIDE_T, CAB_D = 0.150, 0.018, 0.560
PLINTH, CAB_H, TOP_T = 0.100, 0.720, 0.040
INNER_L = -0.0535                      # iç sol duvar x
INNER_R = INNER_L + (CAB_W - 2 * SIDE_T)   # iç sağ duvar x (ray buraya)
BASE_Z = PLINTH + SIDE_T + 0.022       # sepet tabanı dünya z
BASKET_Y = 0.012 - PULL                # sepet ön yüzü dünya y (dolap önü y=0, içerisi +y)


# ---------------------------------------------------------------- malzemeler
def mat(name, color, metal=0.0, rough=0.5, spec=0.5, coat=0.0, alpha=1.0, trans=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Transmission Weight"].default_value = trans
    p.inputs["IOR"].default_value = ior
    p.inputs["Alpha"].default_value = alpha
    return m


M_CHROME = mat("Krom", (0.92, 0.92, 0.93), metal=1.0, rough=0.07)
M_RAIL = mat("RayCelik", (0.74, 0.76, 0.79), metal=1.0, rough=0.28)
M_RAIL_IN = mat("RayIc", (0.62, 0.64, 0.67), metal=1.0, rough=0.35)
M_PLASTIC = mat("PlastikGri", (0.32, 0.33, 0.35), rough=0.45)
M_CAB = mat("DolapAntrasit", (0.055, 0.058, 0.065), rough=0.55, coat=0.0)
M_CAB_IN = mat("DolapIc", (0.16, 0.16, 0.17), rough=0.55)
M_HANDLE = mat("Kulp", (0.03, 0.03, 0.035), metal=0.8, rough=0.3)
M_WALL = mat("Duvar", (0.86, 0.86, 0.85), rough=0.9)
M_OVEN_GLASS = mat("FirinCam", (0.01, 0.01, 0.012), rough=0.05, spec=0.8, coat=1.0)
M_OVEN_STEEL = mat("FirinInox", (0.7, 0.71, 0.72), metal=1.0, rough=0.25)


def wood_mat(name="AcikMese", axis="Y"):
    """Meşe dokusu: lif yönü axis (X/Y/Z) boyunca; halkalar, gözenek ve hafif kabartma."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.5
    p.inputs["Coat Weight"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    sc = {"X": (1.2, 40, 40), "Y": (40, 1.2, 40), "Z": (40, 40, 1.2)}[axis]
    mp.inputs["Scale"].default_value = sc
    # lifler: lif yönünde çok uzatılmış gürültü (doğal, düzensiz damar)
    wave = nt.nodes.new("ShaderNodeTexNoise")
    wave.inputs["Scale"].default_value = 0.9
    wave.inputs["Detail"].default_value = 14
    wave.inputs["Roughness"].default_value = 0.62
    wave.inputs["Distortion"].default_value = 1.4
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.5
    noise.inputs["Detail"].default_value = 6
    pores = nt.nodes.new("ShaderNodeTexNoise")
    pores.inputs["Scale"].default_value = 60
    pores.inputs["Detail"].default_value = 2
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "FLOAT"
    mix.inputs[0].default_value = 0.28
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"
    ramp.color_ramp.elements[0].position = 0.38
    ramp.color_ramp.elements[0].color = (0.40, 0.22, 0.08, 1)
    ramp.color_ramp.elements[1].position = 0.64
    ramp.color_ramp.elements[1].color = (0.70, 0.46, 0.21, 1)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.0005
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], pores.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix.inputs[2])
    nt.links.new(noise.outputs["Fac"], mix.inputs[3])
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(pores.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def matte_paint(name, color):
    """Mat lake kapak: hafif pürüz ve renk dalgalanması."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Specular IOR Level"].default_value = 0.45
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 40; n.inputs["Detail"].default_value = 6
    r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs["To Min"].default_value = 0.42; r.inputs["To Max"].default_value = 0.55
    nt.links.new(n.outputs["Fac"], r.inputs["Value"])
    nt.links.new(r.outputs["Result"], p.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.02
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 900
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def marble_mat(name, base=(0.93, 0.93, 0.92), vein=(0.55, 0.55, 0.56), scale=1.2, rough=0.12):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = 0.3
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 12
    n.inputs["Distortion"].default_value = 3.5
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = scale * 1.4
    wave.inputs["Distortion"].default_value = 14
    wave.inputs["Detail"].default_value = 6
    nt.links.new(n.outputs["Color"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*vein, 1)
    ramp.color_ramp.elements[1].position = 0.32
    ramp.color_ramp.elements[1].color = (*base, 1)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m


def plank_floor():
    """Gri meşe laminat: 1200 x 190 mm paneller, panel başına ton farkı, halka dokusu."""
    m = wood_mat("GriMeseZemin", "X")
    nt = m.node_tree
    ramp = [n for n in nt.nodes if n.type == "VALTORGB"][0]
    ramp.color_ramp.elements[0].color = (0.30, 0.30, 0.30, 1)
    ramp.color_ramp.elements[1].color = (0.66, 0.66, 0.65, 1)
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.38
    tc = [n for n in nt.nodes if n.type == "TEX_COORD"][0]
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.0012
    br.inputs["Brick Width"].default_value = 1.2
    br.inputs["Row Height"].default_value = 0.19
    br.offset = 0.37
    br.inputs["Color1"].default_value = (0.86, 0.86, 0.86, 1)
    br.inputs["Color2"].default_value = (1.0, 1.0, 1.0, 1)
    br.inputs["Mortar"].default_value = (0.35, 0.35, 0.35, 1)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.0
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[6])
    nt.links.new(br.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m


M_WOOD = wood_mat()
M_CAB_IN = M_WOOD
M_FLOOR = plank_floor()
M_WOOD_V = wood_mat("MeseDikey", "Z")
M_WOOD_H = wood_mat("MeseYatay", "Y")
M_CAB = matte_paint("DolapAntrasitMat", (0.030, 0.032, 0.037))
M_COUNTER = marble_mat("Tezgah", base=(0.88, 0.87, 0.85), vein=(0.6, 0.58, 0.56), scale=2.2, rough=0.2)


# ---------------------------------------------------------------- yardımcılar
COL = bpy.data.collections.new("H3301")
scene.collection.children.link(COL)
SCN = bpy.data.collections.new("Sahne")
scene.collection.children.link(SCN)


def link(obj, col):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    col.objects.link(obj)


def box(name, x0, x1, y0, y1, z0, z1, m, col=SCN, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object
    o.name = name
    o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3
    o.data.materials.append(m)
    link(o, col)
    return o


def wire(name, pts, dia, m=M_CHROME, closed=False, col=COL):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = dia / 2
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu)
    o.data.materials.append(m)
    col.objects.link(o)
    return o


def arc(cx, cy, r, a0, a1, n=6):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def rrect(z, hx, y0, y1, r):
    """xy düzleminde köşeleri yuvarlatılmış dikdörtgen tel."""
    pts = []
    pts += arc(hx - r, y0 + r, r, -math.pi / 2, 0)
    pts += arc(hx - r, y1 - r, r, 0, math.pi / 2)
    pts += arc(-hx + r, y1 - r, r, math.pi / 2, math.pi)
    pts += arc(-hx + r, y0 + r, r, math.pi, 3 * math.pi / 2)
    return [(x, y, z) for x, y in pts]


def u_wire(y, z0, z1, hx, r=0.014):
    """ön/arka dik U tel: iki dikme, üstte yuvarlak dönüş (xz düzlemi)."""
    pts = [(-hx, y, z0)]
    pts += [(x, y, z) for x, z in [(px, pz) for px, pz in arc(-hx + r, z1 - r, r, math.pi, math.pi / 2)]]
    pts += [(x, y, z) for x, z in [(px, pz) for px, pz in arc(hx - r, z1 - r, r, math.pi / 2, 0)]]
    pts.append((hx, y, z0))
    return pts


# ---------------------------------------------------------------- ürün (yerel koordinat, sonra taşınır)
# Gerçek ürün: tamamen tel. Her sepet: tabanda boyuna 4 mm teller + enine 6 mm taşıyıcılar,
# yanlarda 4 mm ara tel ve 6 mm üst çerçeve; arkada ve önde iki sepeti birleştiren 6 mm U tel.
parts = []
R_CORNER = 0.014
FLOOR_WIRES = 5


U_W = 0.024          # U demirinin yarı genişliği (48 mm eksen arası, ortada)
# Halkalar U demirlerine kaynaklı: halkanın köşe kavsi U bacağının hizasında U'ya teğet (6+6 mm tel, 0,5 mm kaynak payı)
_RP = 0.020
_kavis = _RP - math.sqrt(max(_RP ** 2 - (U_W - (WX - _RP)) ** 2, 0.0))   # U bacağı hizasında halkanın kavis sapması
LY0 = (Y0 + 0.003) + (T6 - 0.0005) - _kavis
LY1 = (Y1 - 0.003) - (T6 - 0.0005) + _kavis


def basket(tag, zf, z4, z6):
    """Gerçek ürüne göre: her seviyede önü ve arkası yuvarlak kapalı halka (6/4/6 mm),
    tabanda 5 düz tel, ray tarafında klips teli. Halkalar önde ve arkada U demirlerine kaynaklı."""
    Rp = 0.020
    parts.append(wire(f"{tag}_AltCerceve", rrect(zf, WX, LY0, LY1, Rp), T6, closed=True))
    parts.append(wire(f"{tag}_AraTel", rrect(z4, WX, LY0, LY1, Rp), T4, closed=True))
    parts.append(wire(f"{tag}_UstCerceve", rrect(z6, WX, LY0, LY1, Rp), T6, closed=True))
    for i in range(FLOOR_WIRES):
        x = -WX + 0.016 + (2 * WX - 0.032) * i / (FLOOR_WIRES - 1)
        parts.append(wire(f"{tag}_Taban{i}", [(x, LY0 - 0.002, zf + T6 / 2 + T4 / 2 - 0.001), (x, LY1 + 0.002, zf + T6 / 2 + T4 / 2 - 0.001)], T4))


Z_LO = dict(zf=0.004, z4=0.056, z6=0.124)
Z_UP = dict(zf=0.330, z4=0.382, z6=0.448)
basket("Alt", **Z_LO)
basket("Ust", **Z_UP)
# ön ve arka U demirleri (6 mm): ortada, 60 mm genişlikte, halkaların dışında; iki sepeti taşır
for nm, yy in (("U_Arka", Y1 - 0.003), ("U_On", Y0 + 0.003)):
    parts.append(wire(nm, u_wire(yy, Z_LO["zf"] - 0.004, H - T6 / 2, U_W, r=0.012), T6))

# kapak bağlantı plakaları (delikli, gri plastik)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parcalar as PRC
M_VIDA = mat("Vida", (0.85, 0.86, 0.88), metal=1.0, rough=0.25)
for i, zc in enumerate((0.390, 0.070)):
    parts.extend(PRC.door_plate(f"KapakPlakasi{i}", zc, Y0 + 0.003, U_W, COL, M_PLASTIC, M_VIDA))

# ---------------------------------------------------------------- raylar (teknik çizimden, ray.py)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ray as RAY
M_RAIL_DET = mat("RayGalvaniz", (0.80, 0.82, 0.85), metal=1.0, rough=0.2)
RM = dict(ray=M_RAIL_DET, krom=M_CHROME,
          plastik_siyah=mat("PlastikSiyah", (0.02, 0.02, 0.022), rough=0.4),
          plastik_mavi=mat("PlastikMavi", (0.05, 0.18, 0.75), rough=0.35),
          plastik_gri=mat("PlastikGri2", (0.45, 0.46, 0.48), rough=0.45),
          vida=M_VIDA, sac=mat("SacGalvaniz", (0.78, 0.80, 0.83), metal=1.0, rough=0.3))
RAILCOL = bpy.data.collections.new("Raylar")
scene.collection.children.link(RAILCOL)


def rail_set(tag, zc, half_span):
    """Ray + montaj şemasındaki bağlantı: 3 no plastik klips (alt çerçeve ile ara teli tutar),
    4 no sac ara parça, M4x10 RYSB vida (başı ray tarafında) ve M4 somun (sepet içinde)."""
    xr = INNER_R
    RAY.build_rail(tag, xr, zc, 0.010, PULL, RAILCOL, RM)
    y_in_front = 0.010 + 0.004 - PULL
    for u in (30.8, 410.8):                        # frensiz uç kızağın arka ve ön boyuna ovalleri (arka uçtan mm, 13 Ara 2026)
        yc = y_in_front + 0.4435 - u / 1000
        PRC.rail_clip(f"{tag}_Baglanti{int(u)}", xr, yc, zc, half_span, RAILCOL, RM)


# ürünü dünyaya yerleştir
bx = INNER_R - 0.0141 - WX          # ray tarafındaki tel ekseni duvardan 14,1 mm (ray 9,6 + sac 1,5 + tel yarıçapı 3)
for o in parts:
    o.location = Vector(o.location) + Vector((bx, BASKET_Y, BASE_Z))
rail_set("UstRay", BASE_Z + (Z_UP["zf"] + Z_UP["z4"]) / 2, (Z_UP["z4"] - Z_UP["zf"]) / 2)
rail_set("AltRay", BASE_Z + (Z_LO["zf"] + Z_LO["z4"]) / 2, (Z_LO["z4"] - Z_LO["zf"]) / 2)


# ---------------------------------------------------------------- dolaplar
FLOOR_Z = 0.0
box("Zemin", -4, 4, -4, 1.2, -0.02, 0.0, M_FLOOR)
box("Duvar", -4, 4, CAB_D + 0.04, CAB_D + 0.06, 0, 2.8, M_WALL)
TOP_Z = PLINTH + CAB_H


def carcass(name, x0, x1, hollow=False):
    box(f"{name}_Baza", x0 + 0.002, x1 - 0.002, 0.05, CAB_D, 0, PLINTH, M_CAB, bevel=0.001)
    if hollow:
        box(f"{name}_SolYan", x0, x0 + SIDE_T, 0, CAB_D, PLINTH, TOP_Z, M_WOOD_V, bevel=0.0008)
        box(f"{name}_SagYan", x1 - SIDE_T, x1, 0, CAB_D, PLINTH, TOP_Z, M_WOOD_V, bevel=0.0008)
        box(f"{name}_Alt", x0, x1, 0, CAB_D, PLINTH, PLINTH + SIDE_T, M_WOOD_H, bevel=0.0008)
        box(f"{name}_Arka", x0, x1, CAB_D - 0.008, CAB_D, PLINTH, TOP_Z, M_WOOD_V)
        box(f"{name}_UstKusak", x0, x1, 0, 0.1, TOP_Z - SIDE_T, TOP_Z, M_WOOD_H, bevel=0.0008)
    else:
        box(f"{name}_Govde", x0, x1, 0.02, CAB_D, PLINTH, TOP_Z, M_WOOD_V, bevel=0.0008)


def door(name, x0, x1, y_back, z0, z1, handle_side="top"):
    d = box(name, x0 + 0.0015, x1 - 0.0015, y_back - 0.018, y_back, z0, z1, M_CAB, bevel=0.0012)
    # yatay çubuk kulp, kapağın üst kısmında
    hw = min(0.128, (x1 - x0) - 0.03)
    xc = (x0 + x1) / 2
    zc = z1 - 0.045
    box(name + "_Kulp", xc - hw / 2, xc + hw / 2, y_back - 0.018 - 0.026, y_back - 0.018 - 0.014, zc - 0.006, zc + 0.006, M_HANDLE, bevel=0.002)
    for sx in (-1, 1):
        box(name + f"_KulpAyak{sx}", xc + sx * (hw / 2 - 0.008) - 0.004, xc + sx * (hw / 2 - 0.008) + 0.004,
            y_back - 0.018 - 0.016, y_back - 0.018, zc - 0.005, zc + 0.005, M_HANDLE)
    return d


# şişelik modülü (iç kısmı görünür)
X0, X1 = INNER_L - SIDE_T, INNER_R + SIDE_T
carcass("Sise", X0, X1, hollow=True)
door("SiseKapak", X0, X1, BASKET_Y - 0.012, PLINTH + 0.004, TOP_Z - 0.003)

# sağında iki kapaklı 600'lük dolap, onun yanında bir tane daha
carcass("Dolap600", X1, X1 + 0.6)
door("Kapak600a", X1, X1 + 0.3, 0.0, PLINTH + 0.004, TOP_Z - 0.003)
door("Kapak600b", X1 + 0.3, X1 + 0.6, 0.0, PLINTH + 0.004, TOP_Z - 0.003)
carcass("Dolap600_2", X1 + 0.6, X1 + 1.2)
door("Kapak600c", X1 + 0.6, X1 + 0.9, 0.0, PLINTH + 0.004, TOP_Z - 0.003)
door("Kapak600d", X1 + 0.9, X1 + 1.2, 0.0, PLINTH + 0.004, TOP_Z - 0.003)

# solunda ankastre fırın modülü
OX0, OX1 = X0 - 0.6, X0
carcass("Firin", OX0, OX1)
box("FirinCerceve", OX0 + 0.004, OX1 - 0.004, -0.022, 0.0, PLINTH + 0.13, TOP_Z - 0.03, M_HANDLE, bevel=0.002)
box("FirinCam", OX0 + 0.03, OX1 - 0.03, -0.024, -0.020, PLINTH + 0.16, TOP_Z - 0.16, M_OVEN_GLASS, bevel=0.003)
box("FirinPanel", OX0 + 0.004, OX1 - 0.004, -0.024, -0.018, TOP_Z - 0.12, TOP_Z - 0.03, M_OVEN_STEEL, bevel=0.002)
box("FirinKulp", OX0 + 0.06, OX1 - 0.06, -0.06, -0.045, TOP_Z - 0.145, TOP_Z - 0.132, M_OVEN_STEEL, bevel=0.004)
for k in (0.16, 0.44):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.017, depth=0.02, location=(OX0 + k, -0.03, TOP_Z - 0.075), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.data.materials.append(M_HANDLE); link(o, SCN)
box("FirinAltCekmece", OX0 + 0.0015, OX1 - 0.0015, -0.018, 0.0, PLINTH + 0.004, PLINTH + 0.125, M_CAB, bevel=0.0012)
carcass("Dolap600_sol", OX0 - 0.6, OX0)
door("Kapak600e", OX0 - 0.6, OX0 - 0.3, 0.0, PLINTH + 0.004, TOP_Z - 0.003)
door("Kapak600f", OX0 - 0.3, OX0, 0.0, PLINTH + 0.004, TOP_Z - 0.003)

# tezgah
box("Tezgah", OX0 - 0.6, X1 + 1.2, -0.03, CAB_D + 0.04, TOP_Z, TOP_Z + TOP_T, M_COUNTER, bevel=0.003)


# ---------------------------------------------------------------- logosuz şişe / deterjan
import bmesh


def lathe(name, prof, x, y, z, m, flat=1.0, seg=64):
    """prof: [(r, h), ...] alttan üste; döndürülerek gövde oluşturulur."""
    bm = bmesh.new()
    rings = []
    for r, h in prof:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * i / seg) * flat, r * math.sin(2 * math.pi * i / seg), h)) for i in range(seg)]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); SCN.objects.link(o)
    o.location = (x, y, z)
    o.data.materials.append(m)
    return o


def P(*pts):
    return list(pts)


def oil_bottle(name, x, y, z):
    glass = mat(name + "_cam", (0.55, 0.62, 0.25), rough=0.02, trans=1.0, ior=1.5)
    lathe(name, P((0.0, 0.0), (0.029, 0.0), (0.031, 0.004), (0.031, 0.19), (0.028, 0.205), (0.016, 0.235),
                  (0.0125, 0.25), (0.0125, 0.275), (0.014, 0.277), (0.014, 0.28)), x, y, z, glass)
    # içerik (yağ)
    lathe(name + "_yag", P((0.0, 0.004), (0.029, 0.004), (0.029, 0.17), (0.0, 0.17)), x, y, z,
          mat(name + "_yag", (0.75, 0.55, 0.05), rough=0.05, trans=0.95, ior=1.47))
    lathe(name + "_kapak", P((0.0, 0.272), (0.0145, 0.272), (0.0145, 0.30), (0.0, 0.30)), x, y, z,
          mat(name + "_k", (0.05, 0.05, 0.05), rough=0.3))
    lathe(name + "_etiket", P((0.0315, 0.07), (0.0315, 0.14)), x, y, z, mat(name + "_e", (0.93, 0.9, 0.82), rough=0.6))


def jug(name, x, y, z, h, r, flat, body, cap, label=(0.95, 0.95, 0.93), band=None, trans=0.0):
    m = mat(name + "_m", body, rough=0.12 if trans else 0.18, trans=trans, ior=1.45, coat=0.4)
    lathe(name, P((0.0, 0.0), (r * 0.92, 0.0), (r, 0.01), (r, h * 0.72), (r * 0.9, h * 0.8), (r * 0.42, h * 0.88),
                  (r * 0.36, h * 0.9), (r * 0.36, h * 0.93)), x, y, z, m, flat=flat)
    lathe(name + "_kapak", P((0.0, h * 0.92), (r * 0.42, h * 0.92), (r * 0.42, h * 0.97), (r * 0.3, h), (0.0, h)), x, y, z,
          mat(name + "_k", cap, rough=0.35))
    lathe(name + "_etiket", P((r * 1.006, h * 0.18), (r * 1.006, h * 0.6)), x, y, z, mat(name + "_e", label, rough=0.55), flat=flat)
    if band:
        lathe(name + "_bant", P((r * 1.01, h * 0.42), (r * 1.01, h * 0.5)), x, y, z, mat(name + "_b", band, rough=0.55), flat=flat)


def carton(name, x0, x1, y0, y1, z0, z1, color, band):
    box(name, x0, x1, y0, y1, z0, z1, mat(name + "_m", color, rough=0.6), bevel=0.003)
    box(name + "_bant", x0 - 0.0005, x1 + 0.0005, y0 + 0.02, y1 - 0.02, z0 + (z1 - z0) * 0.5, z0 + (z1 - z0) * 0.68, mat(name + "_b", band, rough=0.6))


cx = bx
floor_low = BASE_Z + T6 + BOARD_T
floor_up = BASE_Z + 0.300 + T6 / 2 + BOARD_T
yb = BASKET_Y
SHOT = os.environ.get("SHOT", "mutfak")
ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def import_item(fname, target_h, loc, rotz=0.0, tex={}):
    """Hazır şişe modelini içe al, yüksekliğe ölçekle, tabanı loc'a oturt; logolu dokuları nötrle değiştir."""
    before = set(bpy.data.objects)
    imgs_before = set(bpy.data.images)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ASSET, fname))
    new_imgs = {im.name: im for im in bpy.data.images if im not in imgs_before}
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    root = bpy.data.objects.new(fname + "_kok", None); SCN.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
        for c in o.users_collection: c.objects.unlink(o)
        SCN.objects.link(o)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    s = target_h / (mx.z - mn.z)
    ctr = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    root.scale = (s, s, s)
    root.rotation_euler = (0, 0, rotz)
    root.location = Vector(loc) - (Matrix.Rotation(rotz, 3, "Z") @ (ctr * s))
    for o in meshes:
        for slot in o.material_slots:
            m = slot.material
            if not m or not m.use_nodes: continue
            for nd in m.node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image and nd.image.name in new_imgs:
                    base = nd.image.name.split(".")[0]
                    if base in tex:
                        nd.image = bpy.data.images.load(os.path.join(ASSET, tex[base]))
    for img in list(bpy.data.images):
        pass
    return root, (mx - mn) * s


if os.environ.get("ITEMS", "1" if SHOT == "mutfak" else "0") == "1":
    cx = bx
    yb = BASKET_Y
    floor_low = BASE_Z + Z_LO["zf"] + T6
    floor_up = BASE_Z + Z_UP["zf"] + T6
    # üst sepet: su şişesi + temizlik şişesi
    import_item("fiji_water_bottle.glb", 0.235, (cx, yb + 0.12, floor_up), math.radians(90),
                {"Image_0": "n_fiji_0.png", "Image_1": "n_fiji_1.png", "Image_2": "n_fiji_2.png"})
    import_item("ace.glb", 0.250, (cx, yb + 0.33, floor_up), math.radians(90), {"Image_0": "n_ace_0.png"})
    # alt sepet: iki deterjan şişesi
    import_item("bottle_of_detergent.glb", 0.229, (cx, yb + 0.11, floor_low), math.radians(90), {"Image_0": "n_det_0.png"})
    import_item("perwoll_detergent_3d_model.glb", 0.250, (cx, yb + 0.33, floor_low), math.radians(90), {"Image_0": "n_per_0.png"})

if os.environ.get("ITEMS") == "2":
    import siseler
    cx = bx; yb = BASKET_Y
    fl = BASE_Z + Z_LO["zf"] + T6; fu = BASE_Z + Z_UP["zf"] + T6
    siseler.build_all(SCN, {
        "kare": (cx, yb + 0.13, fu),
        "dokme": (cx, yb + 0.07, fl),
        "koyu": (cx, yb + 0.17, fl),
        "mantar": (cx, yb + 0.26, fl),
    })

# ---------------------------------------------------------------- ışık, kamera, render
world = bpy.data.worlds.new("Dunya"); scene.world = world
world.use_nodes = True
_env = world.node_tree.nodes.new("ShaderNodeTexEnvironment")
_env.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "lebombo_4k.exr"))
_map = world.node_tree.nodes.new("ShaderNodeMapping"); _tc = world.node_tree.nodes.new("ShaderNodeTexCoord")
_map.inputs["Rotation"].default_value = (0, 0, math.radians(float(os.environ.get("HDRI_ROT", "200"))))
world.node_tree.links.new(_tc.outputs["Generated"], _map.inputs["Vector"])
world.node_tree.links.new(_map.outputs["Vector"], _env.inputs["Vector"])
world.node_tree.links.new(_env.outputs["Color"], world.node_tree.nodes["Background"].inputs["Color"])
world.node_tree.nodes["Background"].inputs["Strength"].default_value = float(os.environ.get("HDRI_S", "0.9"))


def area(name, loc, target, size, power, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = power; l.color = color
    o = bpy.data.objects.new(name, l); scene.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


area("Pencere", (-2.0, -1.6, 2.2), (0, 0.2, 0.6), 2.5, 110, (1.0, 0.98, 0.95))
area("Dolgu", (1.8, -2.0, 1.4), (0, 0.2, 0.5), 2.0, 25, (0.95, 0.97, 1.0))
area("Tavan", (0, -0.2, 2.6), (0, 0.1, 0.5), 1.5, 50)
gun = bpy.data.lights.new("Gunes", "SUN"); gun.energy = 2.2; gun.angle = math.radians(6); gun.color = (1.0, 0.95, 0.88)
go = bpy.data.objects.new("Gunes", gun); scene.collection.objects.link(go)
go.rotation_euler = (math.radians(52), 0, math.radians(-38))


# ---------------------------------------------------------------- ray tarafı stüdyo çekimi
if SHOT == "ray":
    for o in list(SCN.objects):
        if o.name.startswith("SiseKapak"):
            SCN.objects.unlink(o); COL.objects.link(o)
    SCN.hide_render = True
    bpy.context.view_layer.layer_collection.children["Sahne"].exclude = True
    # sonsuz fon (kıvrık zemin-duvar)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(-0.3, 0.0, PLINTH + 0.004))
    fon = bpy.context.object; fon.name = "Fon"
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=40)
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in fon.data.vertices:
        y = v.co.y
        if y > 0.6:
            v.co.z = (y - 0.6) ** 2 * 1.2 if y < 1.4 else (y - 0.6) * 2.4 - 0.768
    fon.rotation_euler = (0, 0, math.radians(float(os.environ.get("FON_ROT", "90"))))
    fon.modifiers.new("s", "SUBSURF").levels = 2
    for p in fon.data.polygons: p.use_smooth = True
    fon.data.materials.append(mat("FonGri", (0.42, 0.42, 0.43), rough=0.6))
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    for nm in ("Pencere", "Dolgu", "Tavan", "Gunes"):
        bpy.data.objects[nm].hide_render = True
    area("SoftboxSag", (1.4, -0.6, 1.2), (0.05, -0.1, 0.35), 1.4, 60)
    area("SoftboxUst", (0.2, -0.2, 1.8), (0.05, -0.1, 0.35), 1.2, 20)
    area("Arka", (-0.8, 1.2, 1.4), (0.05, 0.0, 0.35), 1.5, 25)

cam = bpy.data.cameras.new("Kamera"); cam.lens = float(os.environ.get("LENS", "38"))
co = bpy.data.objects.new("Kamera", cam); scene.collection.objects.link(co); scene.camera = co
CAM = Vector(tuple(float(v) for v in os.environ.get("CAM", "-0.95,-1.55,1.08").split(",")))
TGT = Vector(tuple(float(v) for v in os.environ.get("TGT", "0.02,-0.16,0.50").split(",")))
co.location = CAM
co.rotation_euler = (TGT - CAM).to_track_quat("-Z", "Y").to_euler()
cam.dof.use_dof = True
cam.dof.focus_distance = (TGT - CAM).length
cam.dof.aperture_fstop = float(os.environ.get("FSTOP", "5.6"))

r = scene.render
r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
if MODE == "son":
    r.resolution_x, r.resolution_y = 2400, 3000
    scene.cycles.samples = int(os.environ.get("S", "256"))
else:
    r.resolution_x, r.resolution_y = int(os.environ.get("RX", "480")), int(os.environ.get("RY", "600"))
    scene.cycles.samples = int(os.environ.get("S", "24"))
scene.cycles.max_bounces = 8
r.resolution_percentage = 100
r.image_settings.file_format = "PNG"
r.filepath = os.path.join(OUT, os.environ.get("NAME", f"H3301_{MODE}.png"))

try:
    bpy.ops.file.pack_all()
except Exception as e:
    print("paketleme", e)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "H3301_sahne.blend"))
if os.environ.get("NORENDER") != "1":
    bpy.ops.render.render(write_still=True)
print("BITTI", r.filepath)
