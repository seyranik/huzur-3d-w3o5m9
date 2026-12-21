# Site montajında Parça 1, 2, 4, 5, 6, 7 yenilenir; ray, sepet, kapak ve hareket korunur.
# Kullanım: python3 montaj_parca_degistir.py ESKI.glb YENI.glb
import sys,os,importlib,math
import bpy,bmesh; from mathutils import Vector,Matrix
SRC,OUT=sys.argv[1:3]
D={'KapakPlakasi':('01_Kapak_Plakasi','plaka','build'),'Braket':('02_Kapak_Braketi','parca2','build'),'Sac':('04_Sac_Kelepce','parca4','build'),'M4':('05_Vida_M4x12','parca4','vida_m4x12'),'Somun':('06_Somun_M4','parca4','somun_m4'),'SiseBolmesi':('07_Sise_Bolmesi','parca7','build')}
for v in D.values(): sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'Parcalar',v[0]))
bpy.ops.wm.read_factory_settings(use_empty=True)
P={}
for k,(d,m,f) in D.items():
    o=getattr(importlib.import_module(m),f)(mat=None); bpy.context.view_layer.update(); me=o.data; me.transform(o.matrix_basis); me.use_fake_user=True; P[k]=me
    if k=='SiseBolmesi':   # montajda: bacaklar tele (±42.5) göre 1.2 mm içe esner
        for v in me.vertices:
            t=min(1,max(0,v.co.y*1000/23.5)); s=1 if v.co.x>0 else -1; v.co.x-=s*.0012*(1-t)*min(1,abs(v.co.x)/.02)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=SRC); sc=bpy.context.scene; sc.render.fps=24; sc.frame_start=0; sc.frame_end=48; sc.frame_set(0); bpy.context.view_layer.update()
print('hareketli',sum(bool(o.animation_data) for o in sc.objects)); n=0
for o in sc.objects:
    if o.type!='MESH' or o.name.startswith('Ray'): continue
    for k in D:
        if k in o.name:
            old=o.data; me=P[k]
            if not me.materials: me.materials.append(old.materials[0]); me.name=old.name.split('.')[0]+'_yeni'
            o.data=me; n+=1
    if o.name.startswith('M5_'):   # genişleyen havşaya 1.15 mm daha derin oturur
        if o.animation_data: print('M5 hareketli!')
        M=o.matrix_world.copy(); M.translation.y-=.00115; o.matrix_world=M
print('degisen',n)
for o in sc.objects:
    ad=o.animation_data
    if not ad: continue
    for t in ad.nla_tracks: t.mute=False
    if ad.action:
        a=ad.action; 
        for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
        tr=ad.nla_tracks.new(); tr.name='Ac'; tr.strips.new('Ac',0,a); ad.action=None
for m in list(bpy.data.meshes):
    m.use_fake_user=False
    if m.users==0: bpy.data.meshes.remove(m)
sc.frame_set(0)
bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_apply=True,export_yup=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=True)
print('TAMAM',os.path.getsize(SRC),os.path.getsize(OUT))
