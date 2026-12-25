import numpy as np, trimesh, os
HERE=os.path.dirname(os.path.abspath(__file__))
S=os.path.join(HERE, '..', 'stl') + '/'
ROLLER=S+'tapered_roller_print_large-end-down.stl'  # roller mesh, not stored in this repo
bottom=trimesh.load(S+'bottom_plate_232mm_snap_hub_265.stl')
top=trimesh.load(S+'top_plate_264.6mm_flat_snap_socket_print_show-face-down.stl'); top.apply_transform(np.diag([1,1,-1,1])); top.apply_translation([0,0,19.8])
cage=trimesh.load(S+'bearing_cage_36_captured_pockets_217mm.stl'); cage.apply_translation([0,0,5.4])
for m in (bottom,top,cage): m.fix_normals()
print('assembled bounds', bottom.bounds.round(2).tolist(), top.bounds.round(2).tolist(), cage.bounds.round(2).tolist())
def mkroll(i):
    roll=trimesh.load(ROLLER); cc=(roll.bounds[0]+roll.bounds[1])/2; roll.apply_translation([-cc[0],-cc[1],0])
    roll.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[0,1,0])); roll.apply_translation([95+7.44,0,8.0])
    roll.apply_transform(trimesh.transformations.rotation_matrix(2*np.pi*i/36,[0,0,1])); roll.fix_normals(); return roll
def inter(a,b):
    i=trimesh.boolean.intersection([a,b],engine='manifold'); return 0.0 if i.is_empty else abs(i.volume)
pairs={'bottom-top':(bottom,top),'bottom-cage':(bottom,cage),'top-cage':(top,cage)}
for k,(a,b) in pairs.items(): print(k, round(inter(a,b),5))
tot={'cage':0,'bottom':0,'top':0}; worst=1e9
for i in range(36):
    r=mkroll(i)
    for nm,m in [('cage',cage),('bottom',bottom),('top',top)]:
        tot[nm]+=inter(r,m)
    pts=np.vstack([r.sample(40000), r.vertices]); sd=trimesh.proximity.signed_distance(cage,pts)
    worst=min(worst,-sd.max())
print('36 rollers overlap totals', {k:round(v,5) for k,v in tot.items()}, 'min roller-cage clearance', round(worst,4))
