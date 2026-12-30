#!/bin/bash
# shrink every model and wrap it for the page
cd /home/claude/mefo/game; mkdir -p web/d web/t tmp/c
p(){ node ../gp/cli.js -i out/$1.glb -o tmp/c/$1.glb -cc -kn -km -kv "${@:2}" >/dev/null || echo FAIL $1; }
p land -vp 14 -vtf -vn 8; p fort -vp 15 -vtf; p bridge -vp 15 -vc 8; p ruin -vp 14 -vt 13; p rocks -vp 14; p solid -vp 15 -noq; p hall -vp 14 -vtf; p hall_solid -noq; [ -f out/throne.glb ] && p throne -vp 15 -vtf && p throne_solid -noq
python3 - <<'P'
import base64,json,os,glob,shutil
G='/home/claude/mefo/game/'
for f in glob.glob(G+'tmp/c/*.glb'): n=os.path.basename(f)[:-4]; json.dump({'glb':base64.b64encode(open(f,'rb').read()).decode()},open(G+f'web/d/{n}.json','w')); print(n,round(os.path.getsize(f)/1e6,2),'MB')
for n in('height','place'): shutil.copy(G+f'out/{n}.json',G+f'web/d/{n}.json')
for n in('grass.jpg','rock.jpg','rock_n.jpg','sand.jpg','path.jpg','stone.jpg','stone_n.jpg','roof.jpg','roof_n.jpg','wood.jpg','wood_n.jpg','noise.jpg','water.jpg','leaf.png','pine.png','palm.png'): shutil.copy(G+'tex/'+n,G+'web/t/'+n)
for n in glob.glob(G+'tex/br_*.jpg'): shutil.copy(n,G+'web/t/')
for n in('land_lm.jpg','fort_lm.jpg','throne_lm.jpg'): shutil.copy(G+'out/'+n,G+'web/t/'+n)
T=sum(os.path.getsize(G+'web/d/'+n+'.json') for n in('height','place','land','fort','bridge','ruin','rocks','solid')); H=os.path.getsize(G+'web/hero.json'); s=open(G+'src_main.js').read() if os.path.exists(G+'src_main.js') else None
print('first load',round((T+H)/1e6,1),'MB + textures',round(sum(os.path.getsize(f) for f in glob.glob(G+'web/t/*'))/1e6,1)); open(G+'tmp/total','w').write(str(int(T+4.2e6+18*60000)))
P
sed -i "s/const NEED = [0-9A-Z]*/const NEED = $(cat tmp/total)/" web/main.js
