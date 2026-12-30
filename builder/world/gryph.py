from zone import *
z=Zone('gry',lambda X,Y:X*0,20,0,0,9,-1,1); o=z.model('majestic_multi-colored_gryphon_beast',6,(0,0,0),0,ground=False,tris=13000,solid=False,tex=1024)
v=np.array([q.co for q in o.data.vertices]); print('dims',v.min(0),v.max(0))
for y in np.arange(-3,3.01,.5): s=v[abs(v[:,1]-y)<.25]; print(round(y,1),len(s),s.min(0).round(2) if len(s) else '',s.max(0).round(2) if len(s) else '')
s=v[(abs(v[:,1])<.15)]; 
for x in np.arange(-3,3.01,.4): q=s[abs(s[:,0]-x)<.2]; print('spine x',round(x,1),q[:,2].max().round(2) if len(q) else None)
sel(o); bpy.ops.export_scene.gltf(filepath='/home/claude/mefo/game/out/life/gryphon.glb',use_selection=True,export_yup=True,export_image_format='WEBP',export_image_quality=82)
