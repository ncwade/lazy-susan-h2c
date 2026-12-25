import trimesh, numpy as np
from trimesh.creation import cylinder
def cyl(r,h,z0,seg=360):
    c=cylinder(radius=r,height=h,sections=seg); c.apply_translation([0,0,z0+h/2]); return c
def rev(p,seg=360):
    m=trimesh.creation.revolve(np.array(p,float),sections=seg); m.merge_vertices(); return m
S=trimesh.load('../stl/top_plate_264.6mm_flat_snap_socket_print_show-face-down.stl')
# ramp cutter in print coords: void between r 7.9..9.1 from z 2.6 up the 45deg ramp
# profile of added void: (7.9,2.6)->(9.1,2.6)->(9.1,3.8)->(7.9,2.6)  [triangle]
cut=rev([(0,2.6),(9.1,2.6),(7.9,3.8),(0,3.8)])
# only remove material outside r 7.9: the revolve includes r<7.9 which is the bore (already void) -> fine
T2=trimesh.boolean.difference([S,cut],engine='manifold')
T2.fix_normals()
T2.export('top_plate_v2_print.stl')
print(T2.is_watertight, len(T2.split()), T2.bounds.round(3).tolist(), round(T2.volume/1000,3), round(S.volume/1000,3))
s=T2.section([0,1,0],[0,0,0])
for p in s.discrete: print(np.round(p[np.abs(p[:,0])<20],3).tolist())
