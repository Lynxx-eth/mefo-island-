import json,struct,glob,base64,os
for f in sorted(glob.glob('/home/claude/mefo/game/out/life/*.glb')):
    b=open(f,'rb').read(); L=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+L]); n=os.path.basename(f)[:-4]; print(n,round(len(b)/1e6,2),'tris',sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']),[a.get('name') for a in j.get('animations',[])]); json.dump({'glb':base64.b64encode(b).decode()},open(f'/home/claude/mefo/game/web/d/life/{n}.json','w'))
