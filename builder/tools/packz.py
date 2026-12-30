import sys,os,json,base64,subprocess,shutil
G='/home/claude/mefo/game/'; n=sys.argv[1]; o=G+f'out/{n}/'; w=f'/home/claude/mefo-island-/web/kit/d/{n}/'; t=f'/home/claude/mefo-island-/web/kit/t/{n}/'; os.makedirs(w,exist_ok=True); os.makedirs(t,exist_ok=True); os.makedirs(G+'tmp/c',exist_ok=True); T=0
for f in json.load(open(o+'files.json')):
    a=['-noq'] if f=='solid' else ['-vp','15','-vtf']+(['-tl','1024','-tw','-tq','8'] if 0 else []); c=G+f'tmp/c/{n}_{f}.glb'; subprocess.run(['node',G+'../gp/cli.js','-i',o+f+'.glb','-o',c,'-cc','-kn','-km','-kv']+a,check=True,stdout=subprocess.DEVNULL); json.dump({'glb':base64.b64encode(open(c,'rb').read()).decode()},open(w+f+'.json','w')); T+=os.path.getsize(w+f+'.json'); print(f,round(os.path.getsize(c)/1e6,2),end='  ')
for f in('height.json','place.json'): shutil.copy(o+f,w+f); T+=os.path.getsize(w+f)
shutil.copy(o+'land_lm.jpg',t+'land_lm.jpg'); T+=os.path.getsize(t+'land_lm.jpg'); print('| total MB',round(T/1e6,1))
