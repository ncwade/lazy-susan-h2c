import numpy as np, trimesh, sys
from shapely.geometry import Polygon, Point, LineString
def pocket(m,z,ang):
    s=m.section([0,0,1],[0,0,z]); p=s.to_2D()[0] if hasattr(s,'to_2D') else None
    from shapely.geometry import Polygon as _P
    from shapely.ops import polygonize, unary_union
    lines=[LineString(q[:,:2]) for q in s.discrete]
    polys=list(polygonize(unary_union(lines)))
    # build polygons with holes: use even-odd via containment
    out=[q for q in polys if q.area<400]
    class _Y:
        def __init__(s,q): s.interiors=[q.exterior]
    class _X: pass
    p=_X(); p.polygons_full=[_Y(q) for q in out]
    c=Point(95*np.cos(ang),95*np.sin(ang))
    for poly in p.polygons_full:
        for ring in poly.interiors:
            rp=Polygon(ring)
            if rp.contains(c): return rp
def width(pk,x,ang):
    d=np.array([np.cos(ang),np.sin(ang)]); t=np.array([-np.sin(ang),np.cos(ang)])
    return pk.intersection(LineString([d*x - t*12, d*x + t*12])).length
m=trimesh.load(sys.argv[1])
zs=[0.02,0.15,0.3,0.45,0.6,0.8,1.0,1.3,1.6,2.6,3.2,3.5,3.8,4.1,4.4,4.6,4.75,4.9,5.05,5.18]
for ang in [0,10,20]:
    a=np.radians(ang)
    print('pocket at',ang)
    for z in zs:
        pk=pocket(m,z,a)
        print('  z',z,[round(width(pk,x,a),3) for x in (88.5,91,95,99,101.5)])
