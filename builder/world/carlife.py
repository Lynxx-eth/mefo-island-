from zone import *; from props import car
z=Zone('tmp',lambda X,Y:X*0,20,0,0,9,-1,1); a=set(D.objects); car((0,0,0),0,'#6a2be0'); obs=[o for o in D.objects if o not in a]; bpy.context.view_layer.update()
wh=[o for o in obs if o.type=='EMPTY' and o.name.startswith('w')]; W={w:[o for o in obs if o.parent==w] for w in wh}; body=[o for o in obs if o.type!='EMPTY' and o.parent not in wh]
O=[z.take('body',body,7000,False,256)]; O[0].name='body'
for i,(w,l) in enumerate(W.items()):
    c=w.matrix_world.translation.copy(); o=z.take('wheel%d'%i,l,900,False,256); o.data.transform(Matrix.Translation(-c)); o.location=c; o.name='wheel%d'%i; O.append(o); print('wheel',i,list(c))
sel(*O); bpy.ops.export_scene.gltf(filepath='/home/claude/mefo/game/out/life/car.glb',use_selection=True,export_yup=True,export_image_format='NONE'); print([m.name for m in O[0].data.materials])
