import numpy as np, trimesh, sys
from shapely.geometry import Point, LineString
from shapely.ops import polygonize, unary_union
def pockets(m,z):
    s=m.section([0,0,1],[0,0,z])
    return [q for q in polygonize(unary_union([LineString(p[:,:2]) for p in s.discrete])) if q.area<400]
def width(pk,x,ang):
    d=np.array([np.cos(ang),np.sin(ang)]); t=np.array([-np.sin(ang),np.cos(ang)])
    return pk.intersection(LineString([d*x - t*12, d*x + t*12])).length
m=trimesh.load(sys.argv[1])
for z in [0.02,0.1,0.3,1.6,2.6,3.2,4.6,4.8,5.0,5.18]:
    ps=pockets(m,z); row=[]
    for i in range(len(ps)+0):
        pass
    angs=[2*np.pi*i/36 for i in range(36)] if len(ps)>3 else [0, np.radians(10), np.radians(20)]
    for a in angs:
        c=Point(95*np.cos(a),95*np.sin(a))
        pk=[q for q in ps if q.contains(c)]
        row.append(round(width(pk[0],95,a),3) if pk else None)
    print('z',z,'pockets',len(ps),'width@95',sorted(set(row)))
