import numpy as np, trimesh, sys, os
HERE=os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'cage_v3.py')).read().split("if __name__")[0])
ring=trimesh.boolean.difference([cyl(CAGE_RO,CAGE_T), cyl(CAGE_RI,CAGE_T+2,-1)],engine=E)
base=pocket_solid(20)
base.apply_transform(trimesh.transformations.rotation_matrix(-np.radians(20),[0,0,1]))
cuts=[]
for i in range(36):
    c=base.copy(); c.apply_transform(trimesh.transformations.rotation_matrix(2*np.pi*i/36,[0,0,1])); cuts.append(c)
cage=trimesh.boolean.difference([ring]+cuts,engine=E); cage.fix_normals()
print('cage',cage.is_watertight, len(cage.split(only_watertight=False)), cage.bounds.round(3).tolist(), round(cage.volume/1000,3))
os.makedirs(os.path.join(HERE, '..', 'stl'), exist_ok=True)
cage.export(os.path.join(HERE, '..', 'stl', 'bearing_cage_36_captured_pockets_217mm.stl'))
