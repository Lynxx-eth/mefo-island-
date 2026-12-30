from cy import *
def castle(S=1,roof='#4a2c96',banner='#5b2cc4',glow=6):
    st=stonemat('#efe0c6',.22); st2=stonemat('#c9b799',.3); 
    n=N('roof'); P=n.a('TexCoord').outputs['Object']; w=n.a('TexBrick',{'Vector':n.a('Mapping',{0:n.a('TexCoord').outputs['UV'],3:(1,1,1)}).outputs[0],'Scale':1.,'Mortar Size':.03,'Color1':C(roof),'Color2':(*[k*.55 for k in hexc(roof)],1),'Mortar':(.01,.01,.02,1),'Brick Width':.35,'Row Height':.3}); q=n.noise(.8,P,detail=6); c=n.mix(.5,w.outputs[0],n.ramp(q,[(.3,(.5,.5,.5)),(.7,(1.3,1.3,1.3))]),'MULTIPLY'); n.surf(n.a('BsdfPrincipled',{'Base Color':c,'Roughness':.5,'Normal':n.bump(w.outputs[1],-.6,.06)}).outputs[0]); rf=n.m
    gd=pbr('gold','#f0b43a',.25,1); gl=pbr('win','#2a1a08',.4,0,'#ffb050',glow); wd=pbr('wood','#4a2f1a',.7); fl=pbr('flag',banner,.8); fl2=pbr('flag2','#ffd9b0',.7)
    G={}
    def add(m,V,F,UV=None): 
        g=G.setdefault(m,([],[],[])); k=len(g[0]); g[0].extend(V); g[1].extend([tuple(i+k for i in f) for f in F]); g[2].extend(UV or [(0,0)]*len(V))
    def cyl(m,x,y,z,r0,r1,h,k=36,cap=True):
        V=[];F=[];U=[]
        for a in range(k+1): t=a/k*6.28318; V+=[(x+math.cos(t)*r0,y+math.sin(t)*r0,z),(x+math.cos(t)*r1,y+math.sin(t)*r1,z+h)]; U+=[(a/k*r0*6.28,0),(a/k*r0*6.28,math.hypot(h,r0-r1))]
        F=[(2*a,2*a+2,2*a+3,2*a+1) for a in range(k)]; 
        if cap: F.append(tuple(2*a+1 for a in range(k))); F.append(tuple(2*a for a in range(k))[::-1])
        add(m,V,F,U)
    def box(m,x,y,z,w,d,h,a=0):
        c,s=math.cos(a),math.sin(a); V=[(x+c*i*w/2-s*j*d/2,y+s*i*w/2+c*j*d/2,z+k*h) for k in(0,1) for j in(-1,1) for i in(-1,1)]; add(m,V,[(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6),(4,5,7,6),(0,2,3,1)])
    def window(x,y,z,a,w=.7,h=1.7,lit=True):
        c,s=math.cos(a),math.sin(a); V=[];U=[];pt=[(-w/2,0),(w/2,0),(w/2,h*.62)]+[(w/2*math.cos(t),h*.62+h*.38*math.sin(t)) for t in(.5,1.05,1.571,2.09,2.64)]+[(-w/2,h*.62)]
        V=[(x-s*u+c*.07,y+c*u+s*.07,z+v) for u,v in pt]; add(gl if lit else wd,V,[tuple(range(len(V)))]); 
        for u,v,ww,hh in((-w/2-.1,-.12,.2,h*.8),(w/2+.1,-.12,.2,h*.8),(0,-.3,w+.6,.25)): box(st2,x-s*u+c*.06,y+c*u+s*.06,z+v,.32,ww,hh,a)
    r=random.Random(4)
    def tower(x,y,z,R,h,cone=2.6,wins=3,flag=False):
        cyl(st,x,y,z,R*1.12,R,h); cyl(st2,x,y,z,R*1.22,R*1.16,h*.05+.4); cyl(st2,x,y,z+h*.55,R*1.1,R*1.1,.35)
        for i in range(16): a=i/16*6.283; box(st2,x+math.cos(a)*R*1.14,y+math.sin(a)*R*1.14,z+h-.55,.5,.28,.7,a)
        cyl(st,x,y,z+h,R*1.24,R*1.24,R*.35+.3); k=max(8,int(R*6)); 
        for i in range(k): a=i/k*6.283; box(st,x+math.cos(a)*R*1.16,y+math.sin(a)*R*1.16,z+h+R*.35+.3,.38,R*1.24*6.283/k*.55,.75,a)
        if cone:
            cyl(st,x,y,z+h+R*.35,R*.92,R*.92,1.7); cyl(rf,x,y,z+h+R*.35+1.7,R*1.18,.02,R*cone,40); cyl(gd,x,y,z+h+R*.35+1.7+R*cone-.25,.1,.03,1.3,8)
            for i in range(6): a=i/6*6.283+.3; window(x+math.cos(a)*R*.92,y+math.sin(a)*R*.92,z+h+R*.35+.45,a,.4,.9)
            if flag: T=z+h+R*.35+1.7+R*cone+1; V=[(x+u*.28,y+.18*math.sin(u*.9),T-v*.9+.12*math.sin(u*.8)) for u in range(9) for v in(0,1)]; add(fl,V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(8)])
        for k in range(wins):
            for i in range(4): a=i/4*6.283+k*.55+x; zz=z+h*(.22+.62*k/max(wins,1)); q=R*(1.12-.12*(zz-z)/h); window(x+math.cos(a)*q,y+math.sin(a)*q,zz,a,.55,1.5,r.random()<.75)
    def wall(x0,y0,x1,y1,z,h,t=1.3):
        L=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0); box(st,(x0+x1)/2,(y0+y1)/2,z,L,t,h,a); box(st2,(x0+x1)/2,(y0+y1)/2,z+h-.5,L,t+.6,.5,a); k=int(L/1.3)
        for i in range(k): q=(i+.5)/k; box(st,x0+(x1-x0)*q,y0+(y1-y0)*q,z+h,.75,t+.55,.85,a)
        for i in range(int(L/5)): q=(i+.5)/int(L/5); box(st2,x0+(x1-x0)*q,y0+(y1-y0)*q,z,1.0,t+1.1,h*.75,a)
    def bannerf(x,y,z,s,a=-math.pi/2):
        c,sn=math.cos(a),math.sin(a); q=lambda u,v,o:(x-sn*u*s+c*o,y+c*u*s+sn*o,z+v*s); add(fl,[q(*k,.12) for k in((-.7,0),(.7,0),(.7,-2.6),(0,-3.3),(-.7,-2.6))],[(0,1,2,3,4)])
        M=[(-.42,-.4),(-.42,.1),(-.36,.32),(-.24,.4),(-.1,.32),(0,.2),(.1,.32),(.24,.4),(.36,.32),(.42,.1),(.42,-.4),(.16,-.4),(.16,-.06),(0,-.2),(-.16,-.06),(-.16,-.4)]; g=[q(-u*1.1,v*1.1-1.3,.16) for u,v in M]; add(fl2,g,[(0,1,2,14),(2,3,4,14),(4,5,13,14),(5,6,12,13),(6,7,8,12),(8,9,12),(9,10,11,12),(0,14,15)])
    W=17
    for x,y in((-W,-W),(W,-W),(W,W),(-W,W)): tower(x,y,-3,2.7,13,2.2,3,True)
    wall(-W,-W,-4,-W,-3,9.5); wall(4,-W,W,-W,-3,9.5); wall(W,-W,W,W,-3,9.5); wall(-W,W,W,W,-3,9.5); wall(-W,-W,-W,W,-3,9.5)
    tower(-4.2,-W-.3,-3,2.1,12.5,2.3,2); tower(4.2,-W-.3,-3,2.1,12.5,2.3,2); box(st,0,-W,5.2,6.5,2.6,4.6); box(st2,0,-W-.1,9.4,6.7,3.1,.5)
    for i in range(5): box(st,-2.6+i*1.3,-W-1.2,9.8,.75,.4,.8)
    # gate arch with raised iron gate
    A=[(-2.6,-.2),(2.6,-.2),(2.6,3.2)]+[(2.6*math.cos(t),3.2+2.1*math.sin(t)) for t in(.4,.8,1.2,1.571,1.94,2.34,2.74)]+[(-2.6,3.2)]; add(pbr('dark','#0c0906',.9),[(u,-W-1.36,v) for u,v in A],[tuple(range(len(A)))]); add(pbr('gatelight','#3a220c',.8,0,'#ff9a3c',.7),[(u*.72,-W-1.4,v*.8) for u,v in A],[tuple(range(len(A)))])
    for i in range(-4,5): box(gd if 0 else wd,i*.55,-W-1.5,3.6,.1,.1,1.6)
    # keep
    box(st,0,3,-3,17,14,17); box(st2,0,3,13.6,17.8,14.8,.6)
    for i in range(10):
        for y in(-4.1,10.1): box(st,-8+i*1.78,y,14.2,1,.5,.95)
    for i in range(8):
        for x in(-8.6,8.6): box(st,x,-3.4+i*1.83,14.2,.5,1,.95)
    V=[(-7.4,-3,14.2),(7.4,-3,14.2),(7.4,9,14.2),(-7.4,9,14.2),(-3.2,3,20.5),(3.2,3,20.5)]; add(rf,V,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],[(0,0),(15,0),(15,8),(0,8),(4,8),(11,8)])
    for x in(-5.6,-2.8,2.8,5.6): 
        for z in(3.6,9.2): window(x,-4.02,z,-math.pi/2,1.1,3.0)
    window(0,-4.02,8.6,-math.pi/2,2.4,4.6)
    for x,y,h,R,f in((-8.4,-4,22,2.5,1),(8.4,-4,25,2.6,1),(8.4,10,21,2.4,0),(-8.4,10,28,2.8,1)): tower(x,y,-3,R,h,2.7,5,f)
    tower(0,4,14,4.0,18,2.8,4,True); tower(3.9,1.6,24,1.4,9.5,3,1,True); tower(-3.7,6,22,1.5,8,3,1)
    bannerf(-4.2,-W-2.75,8.6,1.05); bannerf(4.2,-W-2.75,8.6,1.05); bannerf(0,-4.15,8.1,.001); bannerf(-8.4,-6.75,14,1.5); bannerf(8.4,-6.85,16,1.5); bannerf(0,-.35,29,1.6)
    e=link(D.objects.new('castle',None))
    for m,(V,F,U) in G.items(): o=mesh('castle_'+m.name,V,F,m,smooth=False,uv=U); o.parent=e
    for o in e.children:
        if 'stone' in o.name: b=o.modifiers.new('b','BEVEL'); b.width=.05; b.limit_method='ANGLE'
    e.scale=(S,)*3; return e
