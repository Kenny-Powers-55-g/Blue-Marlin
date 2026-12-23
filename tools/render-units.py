# Draws the unit pictures used on the site. Needs: pip install bpy (Blender)
# Usage: python render-units.py 30x14 30 14 72 1200 OUTPUT_FOLDER   (name, length, width, quality, pixels wide)
# Names ending in -boat or -rv draw the versions for the boat storage and RV storage pages
# 1 Blender unit = 1 foot. x: door(0) -> back wall(L); y: near side(0, cut away) -> far wall(W)
import bpy,sys,math,bmesh
from mathutils import Vector
from math import sin,cos,pi,radians
name,L,W=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);SPP=int(sys.argv[4]);RX=int(sys.argv[5]);RY=RX*2//3
DW=12.0;DH=12.0 if L==30 else 14.0      # door width and height
H=DH+2.4
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;col=sc.collection
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
M={}
def mat(n,h,rough=.5,metal=0,emit=0,coat=0):
    if n in M:return M[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=lin(h);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if coat:b.inputs['Coat Weight'].default_value=coat
    if emit:b.inputs['Emission Color'].default_value=lin(h);b.inputs['Emission Strength'].default_value=emit
    M[n]=m;return m
WHITE=mat('white','#f4f6f8',.3,coat=.4);BLUE=mat('blue','#1d5fa6',.35,coat=.4);NAVY=mat('navy','#123a69',.35,coat=.4);GRAY=mat('gray','#9aa5b1',.45)
GLASS=mat('glass','#1b2733',.08,coat=1);RUB=mat('rub','#1c1f23',.8);RIM=mat('rim','#c9cfd6',.3,.8);STEEL=mat('steel','#aab3bd',.35,.8);DARK=mat('dark','#2b323a',.5)
CONC=mat('conc','#a9abaa',.85);WALL=mat('wall','#bcc6cd',.6);TRIM=mat('trim','#b9b2a0',.6);DOOR=mat('door','#24619f',.5);LED=mat('led','#fffaf0',.5,emit=5);LAMP=mat('lamp','#fff6e0',.2,coat=1);RED=mat('red','#b3261e',.3,coat=1);PERS=mat('pers','#5d6d83',.7);SEAT=mat('seat','#e6e9ec',.6)
def obj(n,vs,fs,m,smooth=False,bev=0,seg=3):
    me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.validate()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    ms=m if isinstance(m,list) else [m]
    for k in ms:me.materials.append(k)
    o=bpy.data.objects.new(n,me);col.objects.link(o)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=radians(28);b.harden_normals=False
    if smooth or bev:
        for p in me.polygons:p.use_smooth=True
        a=[(e.index) for e in me.edges]
        me.set_sharp_from_angle(angle=radians(35))
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=0):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    return obj('box',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,bev=bev)
def prof(pts,y0,y1,m,bev=0,taper=None):
    n=len(pts);v=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]
    if taper:
        z0,z1,t=taper
        v=[(x,y+(t if i<n else -t)*max(0,(z-z0)/(z1-z0)),z) for i,(x,y,z) in enumerate(v)]
    return obj('prof',v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,bev=bev)
def tube(a,b,r,m,n=20,r2=None,bev=0):
    a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);r2=r if r2 is None else r2
    v=[tuple(a+(u*cos(2*pi*i/n)+w*sin(2*pi*i/n))*r) for i in range(n)]+[tuple(b+(u*cos(2*pi*i/n)+w*sin(2*pi*i/n))*r2) for i in range(n)]
    return obj('tube',v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,smooth=not bev,bev=bev)
def ball(c,r,m,s=(1,1,1)):
    me=bpy.data.meshes.new('ball');bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=16,radius=r);bm.to_mesh(me);bm.free();me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new('ball',me);o.location=c;o.scale=s;col.objects.link(o);return o
def wheel(x,y,r,w,out):   # out=-1 faces camera side
    tube((x,y-w/2,r),(x,y+w/2,r),r,RUB,40,bev=.09)
    f=y+out*w/2
    tube((x,f-out*.02,r),(x,f+out*.03,r),r*.62,RIM,32)
    tube((x,f+out*.02,r),(x,f+out*.05,r),r*.5,DARK,32)
    for i in range(6):
        a=i*pi/3;tube((x,f+out*.07,r),(x+cos(a)*r*.52,f+out*.07,r+sin(a)*r*.52),r*.085,RIM,8)
    tube((x,f,r),(x,f+out*.12,r),r*.16,RIM,16)
def arc(cx,cz,r,a0,a1,n=16):return[(cx+r*cos(radians(a0+(a1-a0)*i/n)),cz+r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def rrect(x0,x1,z0,z1,r):
    return arc(x1-r,z1-r,r,0,90,6)+arc(x0+r,z1-r,r,90,180,6)+arc(x0+r,z0+r,r,180,270,6)+arc(x1-r,z0+r,r,270,360,6)
def both(pts,yn,yf,t,m):   # same decal on near and far sides
    prof(pts,yn-t,yn+.02,m);prof(pts,yf-.02,yf+t,m)

# ---------- vehicles: front/bow points to the door (-x) ----------
def boat(x,yc,ln,beam,motors=1,jack=True):
    """trailered centre console; x = tip of trailer tongue. returns overall end x"""
    tg=4.2; bx=x+tg           # bow x
    zb=2.2; N=36; vs=[];K=9
    dep=ln*.135+.6
    for i in range(N+1):
        t=i/N                                  # 0 bow, 1 stern
        b=beam/2*(1-(1-min(t/.62,1))**2.1)**.75 if t<.62 else beam/2*(1-.05*((t-.62)/.38)**2)
        b=max(b,.05)
        keel=zb+dep*.62*(1-min(t/.42,1))**2.3
        sheer=zb+dep+dep*.32*(1-t)**1.6
        ch=keel+(sheer-keel)*(.34+.16*(1-t)); cb=b*(.86-.32*(1-t)**2)
        xx=bx+ln*t
        rk=(1-t)**6*ln*.07                     # raked stem
        inn=max(b-.42,.02); fl=max(sheer-dep*.5,ch+.15)
        mid=(ch+sheer)/2
        vs+=[(xx,yc,keel+0)]
        vs[-1]=(xx+rk,yc,keel)
        vs+=[(xx+rk*.6,yc-cb,ch),(xx+rk*.25,yc-(cb+(b-cb)*.65),mid),(xx,yc-b,sheer),(xx,yc-inn,sheer+.03),(xx+.0,yc-inn*.93,fl),(xx,yc+inn*.93,fl),(xx,yc+inn,sheer+.03),(xx,yc+b,sheer),(xx+rk*.25,yc+(cb+(b-cb)*.65),mid),(xx+rk*.6,yc+cb,ch)]
    P=11;fs=[]
    for i in range(N):
        for k in range(P):fs.append((i*P+k,i*P+(k+1)%P,(i+1)*P+(k+1)%P,(i+1)*P+k))
    fs+=[tuple(range(P)),tuple(range(N*P+P-1,N*P-1,-1))]
    o=obj('hull',vs,fs,[WHITE,BLUE,SEAT],smooth=True)
    for f in o.data.polygons:
        if f.index<N*P:
            k=f.index%P
            f.material_index=1 if k in(1,2,8,9) else 2 if k==5 else 0
    # rub rail
    for s in(3,8):
        for i in range(0,N):
            a=Vector(vs[i*P+s]);b2=Vector(vs[(i+1)*P+s]);tube(a,b2,.075,STEEL,8)
    # transom wall
    st=bx+ln;sz=zb+dep
    box(st-.45,st,yc-beam*.45,yc+beam*.45,zb+dep*.5,sz,WHITE,.08)
    fl=zb+dep*.52
    # console, windshield, T-top, seats
    cx=bx+ln*.5
    prof([(cx-1.3,fl),(cx+1.1,fl),(cx+1.1,fl+3.1),(cx+.3,fl+3.6),(cx-.7,fl+3.0),(cx-1.3,fl+1.6)],yc-1.35,yc+1.35,WHITE,.12)
    prof([(cx-.75,fl+3.0),(cx+.15,fl+3.55),(cx+.45,fl+4.9),(cx+.3,fl+4.9)],yc-1.25,yc+1.25,GLASS,.05)
    prof([(cx-2.7,fl),(cx-1.35,fl),(cx-1.35,fl+1.5),(cx-2.7,fl+1.5)],yc-1.1,yc+1.1,SEAT,.15)
    box(cx+2.1,cx+3.5,yc-1.6,yc+1.6,fl,fl+2.4,WHITE,.12);box(cx+2.05,cx+3.5,yc-1.65,yc+1.65,fl+2.4,fl+2.75,NAVY,.12);box(cx+3.3,cx+3.55,yc-1.6,yc+1.6,fl+2.7,fl+4.0,NAVY,.1)
    tz=fl+6.9
    for sy in(-1,1):
        tube((cx-1.0,yc+sy*1.5,fl),(cx-.6,yc+sy*1.7,tz),.08,STEEL,10);tube((cx+1.4,yc+sy*1.5,fl),(cx+1.6,yc+sy*1.7,tz),.08,STEEL,10)
        tube((cx-.75,yc+sy*1.65,fl+4.6),(cx+1.55,yc+sy*1.65,fl+4.6),.06,STEEL,8)
    box(cx-2.3,cx+3.1,yc-2.5,yc+2.5,tz,tz+.22,NAVY,.1)
    # bow rail
    for s in(3,8):
        pr=None
        for i in range(2,15,3):
            a=Vector(vs[i*P+s]);u=a+Vector((0,(.2 if s==3 else -.2),.85));tube(a,u,.045,STEEL,8)
            if pr is not None:tube(pr,u,.05,STEEL,8)
            pr=u
    # outboards
    for k in range(motors):
        y=yc+(k-(motors-1)/2)*2.4
        prof([(st-.1,sz-.2),(st+.35,sz+1.9),(st+1.0,sz+2.3),(st+2.1,sz+2.0),(st+2.3,sz+.8),(st+1.9,sz-.1),(st+.5,sz-.3)],y-.75,y+.75,DARK,.28)
        prof([(st+.5,sz-.2),(st+1.6,sz-.1),(st+1.35,zb+.0),(st+.7,zb+.0)],y-.24,y+.24,DARK,.1)
        prof([(st+.3,zb+.05),(st+2.1,zb+.05),(st+2.1,zb-.15),(st+1.1,zb-.75),(st+.8,zb-.2),(st+.3,zb-.2)],y-.2,y+.2,DARK,.06)
        both(rrect(st+.7,st+1.8,sz+.9,sz+1.3,.12),y-.75,y+.75,.02,BLUE)
    # trailer
    yo=beam*.40;zr=1.55
    for s in(-1,1):
        box(bx+ln*.25,st-.2,yc+s*yo-.14,yc+s*yo+.14,zr-.22,zr+.22,STEEL,.03)
        tube((bx+ln*.25,yc+s*yo,zr),(x+1.2,yc+s*.15,zr),.2,STEEL,8)
        box(bx+ln*.42,st-.3,yc+s*beam*.27-.12,yc+s*beam*.27+.12,zb+.3,zb+.62,RUB,.04)
        wx=bx+ln*.70;wy=yc+s*(beam/2-.12)
        e=1.32 if ln>32 else 0                 # third axle on big boats
        for d in((-2.64,0,2.64) if e else(-1.32,1.32)):wheel(wx+d,wy,1.12,.72,s)
        prof([(wx-2.75-e,1.5),(wx-2.35-e,2.45),(wx+2.35+e,2.45),(wx+2.75+e,1.5),(wx+2.6+e,1.5),(wx+2.25+e,2.35),(wx-2.25-e,2.35),(wx-2.6-e,1.5)],wy-.48,wy+.48,STEEL)
        box(st-.3,st-.1,yc+s*yo-.35,yc+s*yo+.35,zr-.18,zr+.18,RED,.03)
    for q in(.42,.6,.85,.98):box(bx+ln*q-.12,bx+ln*q+.12,yc-yo,yc+yo,zr-.35,zr-.1,STEEL)
    box(x,x+1.5,yc-.14,yc+.14,zr-.2,zr+.15,STEEL,.03);box(x-.1,x+.45,yc-.24,yc+.24,zr-.12,zr+.3,DARK,.08)
    if jack:tube((x+1.7,yc-.4,0.05),(x+1.7,yc-.4,2.9),.12,STEEL,12);wheel(x+1.7,yc-.4,.3,.22,-1)
    else:tube((x+1.7,yc-.4,1.1),(x+1.7,yc-.4,3.3),.12,STEEL,12)
    tube((bx-.5,yc,zr),(bx-.2,yc,zb+dep*.85),.13,STEEL,10);ball((bx-.02,yc,zb+dep*.85),.22,RUB)
    return st+2.3
def rvside(x0,x1,yn,yf,wins,m=GLASS):
    for a,b,z0,z1 in wins:
        both(rrect(x0+a-.1,x0+b+.1,z0-.1,z1+.1,.28),yn,yf,.03,GRAY);both(rrect(x0+a,x0+b,z0,z1,.22),yn,yf,.05,m)
def ac(x,yc,z):prof([(x-1.4,z-.05),(x-1.2,z+.75),(x+.9,z+.85),(x+1.5,z-.05)],yc-1.1,yc+1.1,WHITE,.18)
def swoosh(x,ln,yn,yf,zc):
    n=26
    def band(a0,a1,off,th,m):
        up=[];dn=[]
        for i in range(n+1):
            t=a0+(a1-a0)*i/n;z=zc+off+1.5*(t**2.2)*1.35;h=th*(sin(pi*min(max((t-a0)/(a1-a0),0),1))**.6)
            up.append((x+ln*t,z+h/2));dn.append((x+ln*t,z-h/2))
        both(up[:-1]+[up[-1]]+dn[::-1][1:-1],yn,yf,.02,m)
    band(.03,.97,0,.85,BLUE);band(.10,.99,-.75,.38,GRAY);band(.2,.95,.72,.2,NAVY)
def motorhome(x,yc,ln):
    w=8.4;yn,yf=yc-w/2,yc+w/2;T=11.6;r=1.62
    f,rr=x+ln*.17,x+ln*.70
    low=1.35
    body=[(x+.15,low+.2),(x+.02,3.2),(x+.12,5.0),(x+.9,T-.9),(x+1.7,T-.1),(x+3,T)]+[(x+ln-.6,T),(x+ln-.05,T-.6),(x+ln,low+.3),(x+ln-.3,low)]
    def ar(c):return arc(c,r+.05,r+.28,0,180,14)
    cut=[(px,max(pz,low)) for px,pz in ar(rr)+ar(f)]
    prof(body+cut+[(x+.5,low)],yn,yf,WHITE,.22)
    box(x+.6,x+ln-.6,yn+.9,yf-.9,low+.05,3.4,RUB)
    # windshield follows the nose
    prof([(x-.02,5.05),(x+.72,T-1.5),(x+.95,T-1.5),(x+.35,5.05)],yn+.45,yf-.45,GLASS,.12)
    box(x-.06,x+.3,yn+1.2,yf-1.2,2.3,2.9,DARK,.1);box(x-.12,x+.4,yn+.25,yf-.25,1.25,1.8,GRAY,.15)
    for s in(-1,1):
        box(x-.07,x+.5,yc+s*3.35-.55,yc+s*3.35+.55,2.95,3.55,LAMP,.14)
        tube((x+.9,yc+s*4.1,8.3),(x-.2,yc+s*4.95,7.6),.09,DARK,8);box(x-.35,x+.05,yc+s*4.95-.3,yc+s*4.95+.3,6.1,7.6,DARK,.12)
        wheel(f,yc+s*3.85,r,.85,s);wheel(rr,yc+s*3.85,r,.85,s)
        box(x+ln-.05,x+ln+.06,yc+s*3.6-.3,yc+s*3.6+.3,3,4.2,RED,.03)
    rvside(x,x+ln,yn,yf,[(1.7,4.3,5.6,8.3),(9.2,12.6,6.7,9.2),(14.4,18.6,6.7,9.2)]+([(21,23.4,7.2,9.2)] if ln>33 else [])+[(ln-9,ln-5.2,6.7,9.2)])
    swoosh(x+.8,ln-1.2,yn,yf,3.75)
    both(rrect(x+5.6,x+7.9,2.3,9.4,.18),yn,yf,.03,GRAY);both(rrect(x+5.68,x+7.82,2.38,9.32,.16),yn,yf,.045,WHITE);both(rrect(x+6.1,x+7.4,6.6,8.6,.16),yn,yf,.06,GLASS)
    for a in(9.8,13.4,17):
        if x+a+3.2<rr-2:both(rrect(x+a,x+a+3.2,1.55,2.75,.08),yn,yf,.025,GRAY)
    tube((x+9,yn-.22,T-.75),(x+ln-7,yn-.22,T-.75),.22,GRAY,14)
    ac(x+ln*.33,yc,T);ac(x+ln*.72,yc,T);box(x+ln*.52,x+ln*.52+1.3,yc-.7,yc+.7,T-.05,T+.3,GRAY,.1)
    return x+ln
def trailer(x,yc,ln,jack=True):
    """travel trailer, x = coupler tip"""
    w=8.0;yn,yf=yc-w/2,yc+w/2;T=10.6;b=x+3.8;bl=ln-3.8;e=b+bl;wx=b+bl*(.60 if bl>21 else .68);low=1.75;r=1.13
    pts=[(b+.9,low),(b+.1,3.2),(b,5.2),(b+.35,8.2),(b+1.3,T-.35),(b+2.6,T),(e-.8,T),(e-.05,T-.8),(e,low+.3),(e-.3,low)]
    ar=[(wx+3.0,low),(wx+2.6,2.75),(wx-2.6,2.75),(wx-3.0,low)]
    prof(pts+ar,yn,yf,WHITE,.25)
    box(b+1,e-.5,yn+.8,yf-.8,1.45,3,RUB)
    for s in(-1,1):
        for d in(-1.3,1.3):wheel(wx+d,yc+s*(w/2-.36),r,.68,s)
        tube((b+1.4,yc+s*2.4,1.6),(x+.6,yc+s*.12,1.6),.17,DARK,8)
        box(e-.04,e+.06,yc+s*3.3-.3,yc+s*3.3+.3,3,4,RED,.03)
    box(x-.1,x+1,yc-.2,yc+.2,1.45,1.95,DARK,.06)
    for s in(-1,1):tube((x+2.3,yc+s*.55,1.8),(x+2.3,yc+s*.55,3.3),.5,WHITE,24,bev=.14)
    if jack:tube((x+1.3,yc,.05),(x+1.3,yc,3.3),.11,STEEL,12);box(x+1.05,x+1.55,yc-.25,yc+.25,0,.1,STEEL)
    prof([(b+.02,5.5),(b+.38,8.0),(b+.6,8.0),(b+.3,5.5)],yn+1.1,yf-1.1,GLASS,.1)
    rvside(b,e,yn,yf,[(2.4,5.0,6.1,8.4)]+([(10.6,14.6,6.1,8.4)] if bl>21 else [])+[(bl-5.4,bl-2.4,6.1,8.4)])
    swoosh(b+.4,bl-.7,yn,yf,3.5)
    both(rrect(b+6.6,b+8.9,2.3,8.9,.18),yn,yf,.03,GRAY);both(rrect(b+6.68,b+8.82,2.38,8.82,.16),yn,yf,.045,WHITE);both(rrect(b+7.1,b+8.4,6.2,8.1,.16),yn,yf,.06,GLASS)
    tube((b+6,yn-.2,T-.7),(e-3,yn-.2,T-.7),.2,GRAY,14)
    ac(b+bl*.5,yc,T)
    return e
def pickup(x,yc):
    ln=19.6;w=6.7;yn,yf=yc-w/2,yc+w/2;r=1.35;f=x+3.4;rr=x+15.3;lo=1.45;P=NAVY
    belt=4.35
    pts=[(x+.12,lo),(x,2.5),(x+.12,3.85),(x+.7,4.15),(x+5.2,belt+.1),(x+ln-.1,belt+.1),(x+ln,lo+.3)]
    ar=[p for c in(rr,f) for p in arc(c,r,r+.28,4,176,16)]
    body=prof(pts+[(x+ln-.1,lo)]+ar,yn,yf,P,.14)
    bed=box(x+13.1,x+ln-.3,yn+.42,yf-.42,2.65,6,P);bed.hide_render=True;bed.display_type='WIRE'
    m=body.modifiers.new('c','BOOLEAN');m.object=bed;m.operation='DIFFERENCE';m.solver='EXACT'
    box(x+13.12,x+ln-.32,yn+.44,yf-.44,2.55,2.72,RUB)
    prof([(x+4.9,belt),(x+7.2,6.35),(x+12.2,6.4),(x+12.9,belt)],yn+.12,yf-.12,P,.12,taper=(belt,6.4,.55))
    prof([(x+5.05,belt+.12),(x+7.05,6.15),(x+7.4,6.15),(x+5.6,belt+.12)],yn+.35,yf-.35,GLASS,.04,taper=(belt,6.4,.55))
    for s,a,b in((-1,yn+.09,yn+.3),(1,yf-.3,yf-.09)):
        for q in([(x+6.0,belt+.15),(x+7.45,6.0),(x+9.35,6.05),(x+9.35,belt+.15)],[(x+9.7,belt+.15),(x+9.7,6.05),(x+11.95,6.05),(x+12.4,belt+.15)]):
            v=[(px,(a if s<0 else b)-s*.55*(pz-belt)/2.05,pz) for px,pz in q];v+=[(px,py-s*.1,pz) for px,py,pz in v]
            obj('win',v,[(0,1,2,3),(7,6,5,4),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],GLASS)
        wheel(f,yc+s*(w/2-.38),r,.8,s);wheel(rr,yc+s*(w/2-.38),r,.8,s)
        box(x-.03,x+.5,yc+s*2.75-.42,yc+s*2.75+.42,3.0,3.6,LAMP,.1);box(x+ln-.1,x+ln+.05,yc+s*3.1-.2,yc+s*3.1+.2,2.9,4.1,RED,.04)
        box(x+5.9,x+6.3,yc+s*3.7-.35,yc+s*3.7+.35,4.6,5.3,DARK,.12)
        for dx in(8.4,11.2):box(x+dx,x+dx+.6,yc+s*w/2-.05,yc+s*w/2+.05,3.75,3.9,STEEL,.03)
    box(x-.05,x+.3,yc-2.2,yc+2.2,2.55,3.6,DARK,.1);box(x-.25,x+.5,yn+.1,yf-.1,1.5,2.2,STEEL,.15);box(x+ln-.2,x+ln+.35,yn+.2,yf-.2,1.6,2.1,STEEL,.12)
    box(x+3,x+ln-2,yn+.9,yf-.9,1.2,2.4,RUB);box(x+ln,x+ln+.9,yc-.15,yc+.15,1.5,1.75,DARK)
    return x+ln+.55
def person(x,y):  # 5 ft 10 in
    for s in(-1,1):
        tube((x,y+s*.3,.15),(x,y+s*.27,2.9),.2,PERS,16,r2=.27);ball((x-.15,y+s*.3,.14),.2,PERS,(1.8,1,.7))
        tube((x,y+s*.72,4.55),(x-.05,y+s*.9,2.75),.17,PERS,14,r2=.12);ball((x,y+s*.68,4.6),.21,PERS);ball((x-.05,y+s*.9,2.65),.15,PERS)
    prof([(x-.34,2.7),(x+.34,2.7),(x+.4,4.75),(x-.4,4.75)],y-.62,y+.62,PERS,.26)
    tube((x,y,4.6),(x,y,5.1),.17,PERS,14);ball((x,y,5.42),.36,PERS,(1.05,.88,1.15))

# ---------- the unit ----------
BOTH=name.startswith('60x15')                          # doors at both ends
XE=L+7 if BOTH else L+.6
box(-7,XE,-.6,W+.6,-.6,0,CONC,.05)
for gx in range(10,int(L),10):box(gx-.03,gx+.03,0,W,0,.012,DARK)
box(-.02,.5,0,W,0,.02,DARK)
def ribs(ax,p,a,b):
    n=round((b-a)/1.0)
    for i in range(n):
        c=a+(i+.5)*(b-a)/n
        if ax=='y':box(c-.12,c+.12,p-.09,p,0,H,WALL,.04)
        else:box(p-.09,p,c-.12,c+.12,0,H,WALL,.04)
box(.36,L+.5,W+.02,W+.5,0,H-.01,WALL);ribs('y',W,.5,L)

if not BOTH:box(L,L+.49,.02,W+.01,0,H-.012,WALL);ribs('x',L,0,W)
box(.46,L-.12,W-.1,W+.6,H,H+.3,TRIM,.05);box(L-.1,L+.6,-.1,W+.6,H,H+.3,TRIM,.05)
box(0,L+.5,-.35,0,0,.45,TRIM,.05)            # cut line of the near wall
nd=2 if W>20 else 1;bay=W/nd;J=(bay-DW)/2
for d in range(nd):                          # door frame(s), door rolled up
    y0=d*bay
    box(-.35,.35,y0+(-.1 if d==0 else .003),y0+J,.004,H-.01,WALL,.05);box(-.35,.35,y0+bay-J,y0+bay+(.1 if d==nd-1 else -.003),.004,H-.01,WALL,.05)
    box(-.3,.3,y0+J-.1,y0+bay-J+.1,DH,H-.02,WALL,.05);tube((.95,y0+J,DH+.6),(.95,y0+bay-J,DH+.6),.62,DOOR,28)
    box(.25,.4,y0+J,y0+bay-J,DH-.7,DH+.3,DOOR)
    for y in(y0+.45,y0+bay-.45):tube((-1.1,y,0),(-1.1,y,3.4),.32,BLUE,20,bev=.08)
box(-.45,.44,-.15,W+.6,H,H+.3,TRIM,.05)
if BOTH:
    J=(W-DW)/2
    box(L-.1,L+.55,-.1,J,.004,H-.01,WALL,.05);box(L-.1,L+.55,W-J,W+.1,.004,H-.01,WALL,.05);box(L-.05,L+.5,J-.1,W-J+.1,DH,H-.02,WALL,.05)
    tube((L-.75,J,DH+.6),(L-.75,W-J,DH+.6),.62,DOOR,28);box(L-.2,L-.06,J,W-J,DH-.7,DH+.3,DOOR);box(L-.3,L+.22,0,W,0,.02,DARK)
    for y in(.45,W-.45):tube((L+1.3,y,0),(L+1.3,y,3.4),.32,BLUE,20,bev=.08)
n=max(2,round(L/14))
for i in range(n):                           # lights and outlets on the far wall
    c=L*(i+.5)/n;box(c-2,c+2,W-.4,W-.08,H-1.6,H-1.25,LED,.05)
    box(c+3-.2,c+3+.2,W-.17,W-.08,3.6,4.25,WHITE,.03);box(c+3-.1,c+3+.1,W-.19,W-.1,3.75,4.1,DARK)

yc=W/2
if name=='30x14':end=boat(2.2,yc+.2,20,8.0,1);person(3.2,2.4)
if name=='40x15':end=boat(1.8,yc+.2,28,9.0,2);person(3.2,2.4)
if name=='50x15':end=motorhome(6,yc+.3,36);person(3.2,2.4)
if name=='60x15':e=pickup(2.6,yc+.2);end=trailer(e,yc+.2,30,False);person(-4.2,4.6)
if name=='50x30':end=motorhome(6,22.6,38);end=max(end,boat(5,8.2,24,8.5,2));person(3.2,2.4)
if name=='50x15-boat':end=boat(2.4,yc+.2,34,9.6,3);person(3.2,2.4)
if name=='60x15-boat':e=pickup(2.6,yc+.2);end=boat(e,yc+.2,28,9.0,2,False);person(-4.2,4.6)
if name=='50x30-boat':end=boat(4,22.6,34,9.6,3);end=max(end,boat(5,8.2,24,8.5,2));person(3.2,2.4)
if name=='30x14-rv':end=trailer(3.2,yc+.2,22);person(3.2,2.4)
if name=='40x15-rv':end=motorhome(5,yc+.3,30);person(3.2,2.4)
if name=='50x30-rv':end=motorhome(6,22.6,38);end=max(end,trailer(6,8.2,30));person(3.2,2.4)
print(name,'contents end at',round(end,1),'of',L);assert end<L-1

# ---------- light, camera ----------
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.92,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
def light(t,loc,rot,e,**k):
    d=bpy.data.lights.new(t,t);d.energy=e
    for a,b in k.items():setattr(d,a,b)
    o=bpy.data.objects.new(t,d);o.location=loc;o.rotation_euler=rot;col.objects.link(o)
light('SUN',(0,0,50),(radians(42),radians(-22),0),2.9,angle=radians(9),color=(1,.97,.92))
G=mat('g','#ffffff',1);G.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0;g=box(-300,300,-300,300,-.72,-.62,G);g.is_shadow_catcher=True
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);col.objects.link(cam);sc.camera=cam
cd.lens=70;cd.clip_end=2000
d=Vector((-.62,-1,.60)).normalized()
cen=Vector((L/2-2,W/2,H*.4));cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=RX;sc.render.resolution_y=RY
from bpy_extras.object_utils import world_to_camera_view as wc
P=[Vector((x,y,z)) for x in(-7,XE) for y in(-.6,W+.6) for z in(-.6,)]+[Vector((x,y,H+.3)) for x,y in((-.4,0),(-.4,W+.6),(L+.6,W+.6),(L+.6,0))]
dist=150
for _ in range(40):                          # fit the unit to the frame
    cam.location=cen+d*dist;bpy.context.view_layer.update()
    q=[wc(sc,cam,p) for p in P];x0,x1=min(a.x for a in q),max(a.x for a in q);y0,y1=min(a.y for a in q),max(a.y for a in q)
    cd.shift_x+=(x0+x1)/2-.5;cd.shift_y+=((y0+y1)/2-.5)*RY/RX
    dist*=max(x1-x0,y1-y0)/.94
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.render.film_transparent=True
sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.exposure=.05
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
import os;sc.render.filepath=os.path.abspath(sys.argv[6])+'/'+name+'.png';bpy.ops.render.render(write_still=True)
