import numpy as np, trimesh, json
from trimesh.creation import cylinder, box
from shapely.geometry import Polygon
E='manifold'
SEG=360
def cyl(r,h,z0=0.0,seg=SEG):
    c=cylinder(radius=r,height=h,sections=seg); c.apply_translation([0,0,z0+h/2]); return c
def rev(prof,seg=SEG):
    m=trimesh.creation.revolve(np.array(prof,float),sections=seg); m.merge_vertices(); return m
def U(ms): return trimesh.boolean.union(ms,engine=E)
def D(ms): return trimesh.boolean.difference(ms,engine=E)

TOP_D=264.6
PITCH=95.0
N=36
RL=4.112; RS=3.614
SLOPE=(RL-RS)/(14.05-0.55)
def roll_r(r): return (RL+RS)/2 + SLOPE*(r-PITCH)
AXIS_Z=8.0
def race_b(r): return AXIS_Z-roll_r(r)
def race_t(r): return AXIS_Z+roll_r(r)
CAGE_RI, CAGE_RO, CAGE_T = 81.0, 108.5, 5.2
CAGE_Z0=AXIS_Z-CAGE_T/2
RC=0.40
BOT_RO=116.0
BASE_IN=3.0
WALL_TOP=8.3
INNER_WALL=(75.0, CAGE_RI-RC)
OUTER_WALL=(CAGE_RO+RC, BOT_RO)
HUB_TOP=17.8
SHAFT_R=7.5
BARB_R=8.6
TOP_UNDER=15.6
TOP_T=4.2
TOP_Z=TOP_UNDER+TOP_T
SKIRT_RI=111.6
SKIRT_Z0=8.7
CHAN_IN=76.0

ri0,ri1=INNER_WALL; ro0,ro1=OUTER_WALL
prof=[(0,0),(ro1-0.6,0),(ro1,0.6),
      (ro1,WALL_TOP-0.5),(ro1-0.5,WALL_TOP),(ro0+0.4,WALL_TOP),(ro0,WALL_TOP-0.4),
      (ro0,race_b(ro0)),
      (ro0-1.0, race_b(ro0-1.0)),
      (ri1+1.0, race_b(ri1+1.0)),
      (ri1, race_b(ri1)),
      (ri1, WALL_TOP-0.4),(ri1-0.4,WALL_TOP),(ri0+0.5,WALL_TOP),(ri0,WALL_TOP-0.5),
      (ri0,BASE_IN),(0,BASE_IN)]
bottom=rev(prof)
hub_prof=[(0,2.5),(SHAFT_R,2.5),(SHAFT_R,16.4),(BARB_R,16.9),(BARB_R,17.1),(BARB_R-0.7,HUB_TOP),(0,HUB_TOP)]
hub=rev(hub_prof,seg=192)
bottom=U([bottom,hub])
for ang in [0,90]:
    s=box(extents=[40,1.6,HUB_TOP-6.0+1]); s.apply_translation([0,0,6.0+(HUB_TOP-6.0+1)/2])
    s.apply_transform(trimesh.transformations.rotation_matrix(np.radians(ang),[0,0,1]))
    bottom=D([bottom,s])

R=TOP_D/2
tp=[(0,TOP_Z),(R-0.8,TOP_Z),(R,TOP_Z-0.8),
    (R,SKIRT_Z0+0.6),(R-0.6,SKIRT_Z0),
    (SKIRT_RI+0.6,SKIRT_Z0),(SKIRT_RI,SKIRT_Z0+0.6),
    (SKIRT_RI,TOP_UNDER),(CAGE_RO+RC,TOP_UNDER),
    (CAGE_RO+RC, race_t(CAGE_RO+RC)),
    (CAGE_RO+RC-1.0, race_t(CAGE_RO+RC-1.0)),
    (CHAN_IN+1.0, race_t(CHAN_IN+1.0)),
    (CHAN_IN, race_t(CHAN_IN)),
    (CHAN_IN, TOP_UNDER),(10.6,TOP_UNDER),
    (10.6,15.2),(10.2,15.6),(7.9,15.6),(7.9,16.0),(9.1,16.0),(9.1,18.4),(0,18.4)]
top=rev(tp)

cage=D([cyl(CAGE_RO,CAGE_T,CAGE_Z0), cyl(CAGE_RI,CAGE_T+2,CAGE_Z0-1)])

def barrel(u):
    rr=roll_r(PITCH+u)
    hw=rr+0.35
    hl=rr-0.40
    top=CAGE_T/2; bot=-CAGE_T/2
    k=hw-hl
    return [(-hl-0.3,bot-0.01),(-hl,bot+0.3),(-hw,bot+0.3+k),(-hw,top-0.3-k),(-hl,top-0.3),(-hl-0.3,top+0.01),
            (hl+0.3,top+0.01),(hl,top-0.3),(hw,top-0.3-k),(hw,bot+0.3+k),(hl,bot+0.3),(hl+0.3,bot-0.01)]
U0=-7.44-0.9; U1=7.44+0.9
pts=[]
for u in (U0,U1):
    for v,w in barrel(u): pts.append([PITCH+u,v,w+AXIS_Z])
hull=trimesh.convex.convex_hull(np.array(pts))
cuts=[]
for i in range(N):
    c=hull.copy(); c.apply_transform(trimesh.transformations.rotation_matrix(2*np.pi*i/N,[0,0,1])); cuts.append(c)
cage=D([cage]+cuts)

# roller: tapered roller, oriented standing large end down
import pickle
