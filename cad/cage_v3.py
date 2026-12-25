import numpy as np, trimesh, json
from trimesh.creation import cylinder, triangulate_polygon
from shapely.geometry import Polygon
E='manifold'
def cyl(r,h,z0=0.0,seg=360):
    c=cylinder(radius=r,height=h,sections=seg); c.apply_translation([0,0,z0+h/2]); return c
PITCH=95.0
RL=4.112; RS=3.614
SLOPE=(RL-RS)/(14.05-0.55)
def roll_r(r): return (RL+RS)/2 + SLOPE*(r-PITCH)
CAGE_RI, CAGE_RO, CAGE_T = 81.0, 108.5, 5.2
RP=roll_r(PITCH)
CLR=0.35; GAP=0.15
# pocket specs: openings at pitch r=95 (mm)
SPEC={0:(7.55,6.55,1), 10:(7.30,6.45,2), 20:(7.05,6.35,3)}
LEAD={0:0.0, 10:0.30, 20:0.30}   # top face opening = top lip + 2*lead (per side lead)
ZB_LIP=0.1   # bottom lip band z 0..0.1
ZTL=4.8      # top lip height
ZM0, ZM1 = 1.6, 3.2
def chord(z,u):
    d=abs(2.6-z); return np.sqrt(max(RP**2-d*d,0))*roll_r(PITCH+u)/RP
def prof(u,ang):
    top_open, bot_open, _ = SPEC[ang]
    k=roll_r(PITCH+u)/RP
    hb=bot_open/2*k; ht=top_open/2*k; htf=ht+LEAD[ang]*k
    rr=roll_r(PITCH+u); hw=rr+CLR
    zs_lo=np.arange(0.2,1.6,0.1); zs_hi=np.arange(3.3,ZTL-0.01,0.1)
    right=[(hb,0.0),(hb,ZB_LIP)]
    for z in zs_lo: right.append((max(chord(z,u)+GAP, hb), z))
    right += [(hw,ZM0),(hw,ZM1)]
    for z in zs_hi: right.append((max(chord(z,u)+GAP, ht), z))
    right += [(ht,ZTL),(htf,CAGE_T)]
    # drop consecutive duplicates
    r2=[]
    for p in right:
        if not r2 or abs(p[0]-r2[-1][0])>1e-6 or abs(p[1]-r2[-1][1])>1e-6: r2.append(p)
    left=[(-w,z) for w,z in r2][::-1]
    return left+r2
U0=-7.44-0.9; U1=7.44+0.9
def pocket_solid(ang):
    P0=prof(U0,ang); P1=prof(U1,ang); n=len(P0)
    assert len(P1)==n
    V=[[PITCH+U0,w,z] for w,z in P0]+[[PITCH+U1,w,z] for w,z in P1]
    F=[]
    for i in range(n):
        j=(i+1)%n
        F+=[[i,j,n+j],[i,n+j,n+i]]
    for off,flip in [(0,True),(n,False)]:
        poly=Polygon([(V[off+i][1],V[off+i][2]) for i in range(n)])
        assert poly.is_valid, 'profile not simple'
        vv,ff=triangulate_polygon(poly)
        base=len(V)
        for (w,z) in vv: V.append([V[off][0],w,z])
        for f in ff:
            f=[base+q for q in f]; F.append(f[::-1] if flip else f)
    m=trimesh.Trimesh(np.array(V),np.array(F),process=True); m.fix_normals()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(ang),[0,0,1]))
    return m
def sector(a0,a1,R=200,n=60):
    a=np.radians(np.linspace(a0,a1,n)); pts=[(0,0)]+[(R*np.cos(t),R*np.sin(t)) for t in a]
    m=trimesh.creation.extrude_polygon(Polygon(pts),10); m.apply_translation([0,0,-2]); return m
if __name__=='__main__':
    ring=trimesh.boolean.difference([cyl(CAGE_RO,CAGE_T), cyl(CAGE_RI,CAGE_T+2,-1)],engine=E)
    cuts=[pocket_solid(a) for a in SPEC]
    for c in cuts: print('pocket', c.is_volume, c.bounds.round(2).tolist())
    cage=trimesh.boolean.difference([ring]+cuts,engine=E)
    # notches on outer rim: radial grooves, 1.2 mm wide tangential, 1.0 mm deep, from top down 1.2 mm
    notch_cuts=[]
    for ang,(t,b,cnt) in SPEC.items():
        for j in range(cnt):
            off=(j-(cnt-1)/2)*3.0  # degrees spacing
            a=np.radians(ang-5.0+off)  # place notches midway between pockets / offset: see below
    cage.fix_normals()
    arc=trimesh.boolean.intersection([cage,sector(-5,25)],engine=E); arc.fix_normals()
    print('arc', arc.is_watertight, len(arc.split()), arc.bounds.round(2).tolist(), round(arc.volume/1000,3))
    arc.export('stl/cage_arc_3_pockets_v3_nonotch.stl')
