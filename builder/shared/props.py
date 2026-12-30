from cy import *
def ship(loc,rot,S=1,sailcol='#e9dcc0',logo='#5b2cc4'):
    e=put('pirate_ship_rigged',35,drop=[f'Object_{i}' for i in(1019,1021,1022,1046,1048,1050,1052)]); sm=N('sail'); q=sm.noise(1.5,sm.a('TexCoord').outputs['Object'],detail=6); c=sm.mix(q,C('#b9a582'),C(sailcol)); d=sm.a('BsdfDiffuse',{0:c}).outputs[0]; sm.surf(sm.a('MixShader',{0:.4,1:d,2:sm.a('BsdfTranslucent',{0:c}).outputs[0]}).outputs[0]); L=pbr('sl',logo,.9); obs=[]; wd=pbr('yard','#3a2616',.8)
    def sail(y,z0,z1,w0,w1,b=1.7,logo_=False):
        V=[];F=[];n=16
        f=lambda u,v:(u*(w1+(w0-w1)*v),y-.35-b*(1-(2*u)**2*.55)*math.sin(math.pi*(.12+.80*(1-v)))-.0, z0+(z1-z0)*v+.35*(1-v)*(1-(2*u)**2)*1.2)
        for j in range(n+1):
            for i in range(n+1): V.append(f(i/n-.5,j/n))
        for j in range(n):
            for i in range(n): a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
        obs.append(mesh('sail',V,F,sm.m)); bpy.ops.mesh.primitive_cylinder_add(radius=.13,depth=w0*1.08,location=(0,y-.3,z1+.05),rotation=(0,math.pi/2,0)); o=bpy.context.object; o.data.materials.append(wd); obs.append(o)
        if logo_:
            M=[(-.42,-.4),(-.42,.1),(-.36,.32),(-.24,.4),(-.1,.32),(0,.2),(.1,.32),(.24,.4),(.36,.32),(.42,.1),(.42,-.4),(.16,-.4),(.16,-.06),(0,-.2),(-.16,-.06),(-.16,-.4)]; V=[]
            for u,v in M: p=f(u*.62,.5+v*.62); V.append((p[0],p[1]-.10,p[2]))
            F=[(0,1,2,14),(2,3,4,14),(4,5,13,14),(5,6,12,13),(6,7,8,12),(8,9,12),(9,10,11,12),(0,14,15)]; obs.append(mesh('lg',V,F,L)); V2=[(p[0],p[1]+.5,p[2]) for p in V]
    sail(-7.6,8.5,14.2,9.5,8.6); sail(-7.6,15,20.6,7.4,9.0); sail(2.4,9,15.2,11,10,2,True); sail(2.4,16,23.4,8.6,10.6,1.9,False); sail(11,10.5,14.8,7.8,7.4,1.3); sail(11,15.4,20.8,5.6,7.4,1.3)
    p=link(D.objects.new('ship',None)); e.parent=p
    for o in obs: o.parent=p
    p.location=loc; p.rotation_euler=(0,.03,rot); p.scale=(S,)*3; return p
def car(loc,rot,col='#6a2be0',S=1,steer=0,lights=True):
    """sleek MEFO racer, lofted; length 4.7 along +x"""
    paint=pbr('paint'+col,col,.22,.35,**{'Coat Weight':1.,'Coat Roughness':.03}); glass=pbr('glass','#05070a',.04,0,**{'Coat Weight':1.}); blk=pbr('blk','#0a0a0c',.5); rim=pbr('rim','#c9ccd4',.2,1); tyre=pbr('tyre','#0c0c0e',.85); hl=pbr('hl','#ffffff',.3,0,'#eaf4ff',30 if lights else 4); tl=pbr('tl','#ff1a10',.3,0,'#ff1a10',14); gold=pbr('goldc','#f0b43a',.25,1)
    X=np.linspace(-2.35,2.35,95)
    ip=lambda x,p:np.interp(x,[a for a,_ in p],[b for _,b in p])
    def sm(x,p): return np.mean([ip(x+d,p) for d in np.linspace(-.16,.16,9)],0)
    top=sm(X,[(-2.5,.86),(-2.2,.98),(-1.7,1.06),(-.9,1.30),(-.2,1.38),(.35,1.30),(1.15,.94),(1.8,.80),(2.2,.66),(2.5,.44)]); belt=sm(X,[(-2.5,.80),(-1.8,.96),(-.5,.93),(.8,.86),(1.6,.78),(2.2,.62),(2.5,.42)]); wid=sm(X,[(-2.5,.70),(-2.2,.90),(-1.5,.98),(-.4,.94),(.8,.93),(1.45,.97),(2.0,.88),(2.5,.52)]); bot=sm(X,[(-2.5,.42),(-2.1,.24),(0,.16),(2.0,.18),(2.5,.30)]); rw=sm(X,[(-2.5,.5),(-1.7,.60),(-.5,.60),(.4,.58),(1.2,.62),(2.5,.42)])
    V=[];F=[];M=[]; prof=[]
    n=0
    for i,x in enumerate(X):
        w,b,bl,t,r=wid[i],bot[i],belt[i],max(top[i],belt[i]+.02),rw[i]; dome=t-bl
        P=[(0,b),(w*.80,b),(w*.95,b+.06),(w*1.0,b+(bl-b)*.40),(w*.985,b+(bl-b)*.68),(w*.955,bl-.05),(w*.90,bl)]
        P+= [(w*.90+(r-w*.90)*k,bl+dome*(1-(1-k)**1.6)*.86) for k in(.25,.5,.75,.92)]+[(r*.86,bl+dome*.94),(r*.55,bl+dome*.99),(0,bl+dome)]
        n=len(P); V+=[(x,y,z) for y,z in P]+[(x,-y,z) for y,z in P]
    for i in range(len(X)-1):
        for s in(0,1):
            for j in range(n-1):
                a=i*2*n+s*n+j; f=(a,a+1,a+1+2*n,a+2*n); F.append(f if s else f[::-1]); x=(X[i]+X[i+1])/2; dome=top[i]-belt[i]; g=dome>.10 and ((6<=j<=10 and -1.75<x<1.12 and not(-.20<x<-.10)) or (j>=10 and (.30<x<1.10 or -1.75<x<-.95))); M.append(1 if g else (2 if j<=1 else 0))
    for i in(0,len(X)-1):
        for s in(0,1): F.append(tuple(i*2*n+s*n+j for j in range(n))); M.append(2 if 0 else 0)
    o=mesh('car',V,F); [o.data.materials.append(m) for m in(paint,glass,blk)]; o.data.polygons.foreach_set('material_index',M); obs=[o]
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); b=o.modifiers.new('s','SUBSURF'); b.levels=b.render_levels=1
    for wx in(-1.42,1.42):
        for sy in(-1,1):
            # arch
            V=[];F=[]
            for a in range(33): t=a/32*math.pi*1.12-.19; V+=[(wx+math.cos(t)*.415,sy*.90,.34+math.sin(t)*.415),(wx+math.cos(t)*.415,sy*1.005,.34+math.sin(t)*.415),(wx+math.cos(t)*.45,sy*1.012,.34+math.sin(t)*.45)]
            for a in range(32): F+=[(3*a,3*a+3,3*a+4,3*a+1),(3*a+1,3*a+4,3*a+5,3*a+2)]
            k=len(V); V.append((wx,sy*.995,.34)); F+=[(3*a+1,3*a+4,k) for a in range(32)]; obs.append(mesh('arch',V,F,blk))
            st=steer if wx>0 else 0; g=link(D.objects.new('w',None)); g.location=(wx,sy*.87,.34); g.rotation_euler=(0,0,st); obs.append(g)
            def pt(ob,m): ob.data.materials.append(m); ob.parent=g; ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
            bpy.ops.mesh.primitive_torus_add(major_radius=.265,minor_radius=.085,major_segments=48,rotation=(math.pi/2,0,0)); q=bpy.context.object; q.scale=(1,1,1.35); pt(q,tyre)
            bpy.ops.mesh.primitive_torus_add(major_radius=.235,minor_radius=.02,major_segments=48,rotation=(math.pi/2,0,0),location=(0,sy*.09,0)); pt(bpy.context.object,rim)
            for a in range(10): t=a/10*6.283; bpy.ops.mesh.primitive_cube_add(size=1,location=(math.cos(t)*.12,sy*.09,math.sin(t)*.12),rotation=(0,-t,0)); q=bpy.context.object; q.scale=(.23,.03,.035); pt(q,rim)
            bpy.ops.mesh.primitive_cylinder_add(radius=.05,depth=.06,location=(0,sy*.1,0),rotation=(math.pi/2,0,0)); pt(bpy.context.object,gold)
    def bar(x,y,z,sx,sy,sz,m,rz=0,ry=0): bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(0,ry,rz)); q=bpy.context.object; q.scale=(sx,sy,sz); q.data.materials.append(m); bv=q.modifiers.new('b','BEVEL'); bv.width=.01; obs.append(q)
    for sy in(-1,1): bar(2.10,sy*.60,.62,.05,.34,.045,hl,sy*-.50); bar(-2.33,sy*.42,.84,.05,.66,.045,tl,sy*.18); bar(.62,sy*1.02,.93,.16,.14,.10,paint,0); bar(-2.0,sy*.55,1.10,.06,.05,.22,blk)
    bar(-2.10,0,1.23,.34,1.7,.035,blk,0,.12); bar(2.24,0,.30,.12,1.2,.07,blk); bar(-2.24,0,.34,.14,1.3,.14,blk)
    p=link(D.objects.new('carp',None))
    for q in obs:
        if q.parent is None: q.parent=p
    p.location=loc; p.rotation_euler=(rot if hasattr(rot,'__len__') else (0,0,rot)); p.scale=(S,)*3; return p
def sit(a): 
    for s_ in'LR': turn(a,'thigh'+s_,'X',-82); turn(a,'shin'+s_,'X',80)
    turn(a,'armL','X',-28); turn(a,'armR','X',-28); turn(a,'foreL','X',-30); turn(a,'foreR','X',-30)
