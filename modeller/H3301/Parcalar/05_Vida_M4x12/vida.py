# M5x10 YHB – yıldız (Phillips) havşa başlı makine vidası
# Ölçü: toplam boy 10.1 mm (kumpas), M5, hatve 0.8, baş Ø9.2, 90° havşa
import bpy, bmesh, math
from mathutils import Vector
MM = 0.001


def _lathe(name, prof, seg=48):
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((0, 0, z))] if r < 1e-9 else
                     [bm.verts.new((r*math.cos(2*math.pi*i/seg), r*math.sin(2*math.pi*i/seg), z)) for i in range(seg)])
    for A, B in zip(rings, rings[1:]):
        if len(A) == 1 and len(B) == 1: continue
        if len(A) == 1:
            for i in range(seg): bm.faces.new((A[0], B[i], B[(i+1) % seg]))
        elif len(B) == 1:
            for i in range(seg): bm.faces.new((A[i], A[(i+1) % seg], B[0]))
        else:
            for i in range(seg): bm.faces.new((A[i], A[(i+1) % seg], B[(i+1) % seg], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def _box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def _apply(o):
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)


def helix_ridge(name, r_in, r_out, z0, z1, pitch, seg=32, flank=0.38):
    """Üçgen diş profili, Screw modifier ile helis (dış diş: r_in kök, r_out tepe)."""
    bm = bmesh.new()
    h = pitch * flank
    a = bm.verts.new((r_in, 0, -h)); b = bm.verts.new((r_out, 0, -h*0.12)); c = bm.verts.new((r_out, 0, h*0.12)); d = bm.verts.new((r_in, 0, h))
    bm.edges.new((a, b)); bm.edges.new((b, c)); bm.edges.new((c, d))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    turns = max(1, int((z1 - z0) / pitch))
    sm = o.modifiers.new("scr", "SCREW"); sm.axis = "Z"; sm.screw_offset = pitch; sm.iterations = turns
    sm.steps = seg; sm.render_steps = seg; sm.angle = 2*math.pi; sm.use_normal_calculate = True
    o.location.z = z0 + pitch*0.5
    _apply(o); return o


def m5_yhb(name="M5x10_YHB", L=10.1*MM, mat=None):
    """Baş üst yüzü z=0, gövde −Z yönünde."""
    dk, k = 9.2*MM, 2.5*MM
    head = _lathe(name, [(0, 0), (dk/2, 0), (dk/2, -0.25*MM), (2.5*MM, -k), (0, -k)], 64)
    # yıldız yuva: iki çapraz yarık + koni
    cuts = [_box("y1", -2.4*MM, 2.4*MM, -0.5*MM, 0.5*MM, -1.9*MM, 0.5*MM),
            _box("y2", -0.5*MM, 0.5*MM, -2.4*MM, 2.4*MM, -1.9*MM, 0.5*MM),
            _lathe("yk", [(0, -2.1*MM), (1.7*MM, 0.5*MM), (0, 0.5*MM)], 32)]
    for c in cuts:
        m = head.modifiers.new("b", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c; m.solver = "EXACT"
        _apply(head); bpy.data.objects.remove(c, do_unlink=True)
    core = _lathe(name + "_govde", [(0, -k + 0.1*MM), (2.06*MM, -k + 0.1*MM), (2.06*MM, -L + 0.35*MM), (1.75*MM, -L), (0, -L)], 48)
    thr = helix_ridge(name + "_dis", 2.0*MM, 2.47*MM, -L + 0.45*MM, -k - 0.2*MM, 0.8*MM)
    objs = [head, core, thr]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = head; bpy.ops.object.join()
    for f in head.data.polygons: f.use_smooth = True
    try: head.data.set_sharp_from_angle(angle=math.radians(40))
    except Exception: pass
    if mat:
        head.data.materials.clear(); head.data.materials.append(mat)
    return head
