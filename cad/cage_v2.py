import numpy as np, trimesh, json
from trimesh.creation import cylinder
E='manifold'
def cyl(r,h,z0=0.0,seg=360):
    c=cylinder(radius=r,height=h,sections=seg); c.apply_translation([0,0,z0+h/2]); return c
PITCH=95.0; N=36
RL=4.112; RS=3.614
SLOPE=(RL-RS)/(14.05-0.55)
def roll_r(r): return (RL+RS)/2 + SLOPE*(r-PITCH)
CAGE_RI, CAGE_RO, CAGE_T = 81.0, 108.5, 5.2
# v2 lip parameters (per side, relative to roller radius at that station)
E_BOT=0.865; E_TOP=0.675; CLR=0.35; LEAD=0.35
ZB1=1.6; ZM0=1.6; ZM1=3.2; ZTL=4.9
GAP=0.15
ZS_LO=[0.2,0.4,0.6,0.8,1.0,1.2,1.4]
ZS_HI=[3.4,3.6,3.8,4.0,4.2,4.4,4.6,4.8]
def chord(z):
    d=abs(2.6-z); return np.sqrt(max(RP**2-d*d,0))*roll_r(PITCH+CUR_U)/RP
RP=3.859
def prof(u):
    global CUR_U
    CUR_U=u
    rr=roll_r(PITCH+u)
    hb=rr-E_BOT; hbi=rr-E_BOT
    hw=rr+CLR
    hti=rr-E_TOP; ht=hbi and rr-(E_TOP-LEAD)
    # (halfwidth, z) right side bottom->top
    right=[(hbi,0.0)]+[(chord(z)+GAP,z) for z in ZS_LO]+[(hw,ZB1),(hw,ZM1)]+[(chord(z)+GAP,z) for z in ZS_HI]+[(hti,ZTL),(ht,CAGE_T)]
    left=[(-w,z) for w,z in right][::-1]
    return left+right
U0=-7.44-0.9; U1=7.44+0.9
def pocket_solid():
    P0=prof(U0); P1=prof(U1); n=len(P0)
    V=[]; 
    for (w,z) in P0: V.append([PITCH+U0,w,z])
    for (w,z) in P1: V.append([PITCH+U1,w,z])
    F=[]
    for i in range(n):
        j=(i+1)%n
        F+= [[i,j,n+j],[i,n+j,n+i]]
    # caps
    from trimesh.creation import triangulate_polygon
    from shapely.geometry import Polygon
    for off,flip in [(0,True),(n,False)]:
        poly=Polygon([(V[off+i][1],V[off+i][2]) for i in range(n)])
        vv,ff=triangulate_polygon(poly)
        base=len(V)
        for (w,z) in vv: V.append([V[off][0],w,z])
        for f in ff:
            f=[base+k for k in f]
            F.append(f[::-1] if flip else f)
    m=trimesh.Trimesh(np.array(V),np.array(F),process=True); m.fix_normals()
    return m
if __name__=='__main__':
    ps=pocket_solid(); print('pocket', ps.is_watertight, ps.is_volume, ps.volume.round(2), ps.bounds.round(3).tolist())
    ring=trimesh.boolean.difference([cyl(CAGE_RO,CAGE_T), cyl(CAGE_RI,CAGE_T+2,-1)],engine=E)
    cuts=[]
    for i in range(N):
        c=ps.copy(); c.apply_transform(trimesh.transformations.rotation_matrix(2*np.pi*i/N,[0,0,1])); cuts.append(c)
    cage=trimesh.boolean.difference([ring]+cuts,engine=E); cage.fix_normals()
    print('cage', cage.is_watertight, len(cage.split()), cage.bounds.round(3).tolist(), round(cage.volume/1000,3))
    cage.export('cage_v2_print.stl')
