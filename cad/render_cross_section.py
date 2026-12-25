import numpy as np, trimesh, os
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Patch
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'design265.py')).read())
STL=os.path.join(HERE, '..', 'stl') + '/'
def sections(m, angles):
    out=[]
    for a in angles:
        n=[np.cos(a),np.sin(a),0]
        s=m.section(plane_origin=[0,0,0],plane_normal=n)
        segs=[]
        if s is not None:
            for p in s.discrete:
                rr=-p[:,0]*np.sin(a)+p[:,1]*np.cos(a)
                segs.append(np.c_[rr,p[:,2]])
        out.append(segs)
    return out
top=trimesh.load(STL+'top_plate_264.6mm_flat_snap_socket_print_show-face-down.stl'); top.apply_transform(np.diag([1,1,-1,1])); top.apply_translation([0,0,19.8])
cage=trimesh.load(STL+'bearing_cage_36_captured_pockets_217mm.stl'); cage.apply_translation([0,0,5.4])
bottom=trimesh.load(STL+'bottom_plate_232mm_snap_hub_265.stl')
for m in (bottom,top,cage): m.fix_normals()
roll=trimesh.load(STL+'tapered_roller_print_large-end-down.stl');  # roller mesh, not stored in this repo cc=(roll.bounds[0]+roll.bounds[1])/2; roll.apply_translation([-cc[0],-cc[1],0])
roll.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[0,1,0])); roll.apply_translation([PITCH+7.44,0,AXIS_Z])
def sec(m,a):
    out=[]
    for ss in sections(m,[a]):
        for s in ss: out.append(s)
    return out
C={'b':'#1f77b4','c':'#2ca02c','t':'#d62728','r':'#ff8c00'}
fig=plt.figure(figsize=(26,16))
ax=fig.add_axes([0.03,0.52,0.62,0.44])
for m,k in [(bottom,'b'),(cage,'c'),(top,'t')]:
    for s in sec(m,0.0): ax.plot(s[:,0],s[:,1],color=C[k],lw=1.3)
for s in sec(roll,0.0): ax.plot(s[:,0],s[:,1],color=C['r'],lw=1.5)
ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_xlim(-140,140); ax.set_ylim(-1,22)
ax.set_title('264.6 mm flat lazy susan v2 (45 deg socket ramp, tighter pocket lips) - assembled radial cross-section through a roller',fontsize=13)
ax.set_xlabel('r (mm)'); ax.set_ylabel('z (mm)')

ax2=fig.add_axes([0.68,0.52,0.30,0.44])
for m,k in [(bottom,'b'),(cage,'c'),(top,'t')]:
    for s in sec(m,np.radians(45)): ax2.plot(s[:,0],s[:,1],color=C[k],lw=1.3)
ax2.set_aspect('equal'); ax2.grid(alpha=.3); ax2.set_xlim(-20,20); ax2.set_ylim(0,21)
ax2.set_title('Center snap hub detail (section between slots, 45 deg)',fontsize=12)
labels=[
 ((7.5,10),(11,8),'hub shaft r 7.5'),
 ((8.6,17.0),(-19,19.5),'barb r 8.6 (4 fingers, 1.6 mm slots)'),
 ((7.9,15.8),(-19,13.5),'socket lip bore r 7.9\n(0.7 radial snap engagement)'),
 ((9.1,17.5),(11,16.8),'cavity r 9.1'),
 ((8.5,16.6),(-2,12.3),'v2: 45 deg ramp r 9.1 -> 7.9 (replaces flat step)'),
]
for xy,xt,t in labels:
    ax2.annotate(t,xy=xy,xytext=xt,arrowprops=dict(arrowstyle='->',lw=.8),fontsize=9)
ax2.text(-19,2,'v2 socket: v1 hub unchanged, clears the 45 deg ramp at rest.\nBarb catches the ramp at ~+0.20-0.25 mm lift (v1: +0.6).\nLip bore r 7.9 unchanged: 0.7 mm radial engagement.\nHub radial clearance to bore: 0.4. Top plate can spin.',fontsize=9,bbox=dict(fc='white',ec='gray'))
ax2.set_ylim(0,23)

ax3=fig.add_axes([0.03,0.05,0.36,0.40])
for m,k in [(bottom,'b'),(cage,'c'),(top,'t')]:
    for s in sec(m,0.0): ax3.plot(s[:,0],s[:,1],color=C[k],lw=1.3)
for s in sec(roll,0.0): ax3.plot(s[:,0],s[:,1],color=C['r'],lw=1.5)
ax3.set_aspect('equal'); ax3.grid(alpha=.3); ax3.set_xlim(70,136); ax3.set_ylim(0,21)
ax3.set_title('Bearing / cage capture detail',fontsize=12)
notes=[
 ((79,8.3),(70.5,17),'bottom inner wall\nr 75-80.6, top z 8.3'),
 ((111,8.3),(112,3.0),'bottom outer wall\nr 108.9-116'),
 ((95,3.9),(84,1.0),'conical bottom race'),
 ((95,12.1),(84,14.5),'conical top race'),
 ((113.8,12),(118,15.5),'top outer wall r 108.9\n& skirt r 111.6-116'),
 ((124,10),(118,6.5),'skirt clears bottom\nwall by 0.4 vertically'),
]
for xy,xt,t in notes:
    ax3.annotate(t,xy=xy,xytext=xt,arrowprops=dict(arrowstyle='->',lw=.8),fontsize=8.5)
ax3.text(71,18.6,'Cage r 81.0-108.5 captured between walls at r 80.6 / 108.9 (0.4 radial clearance).\nTop-plate channel walls overlap cage vertically: cage can lift <1.0 before hitting top.',fontsize=8.5,bbox=dict(fc='white',ec='gray'))

ax4=fig.add_axes([0.42,0.05,0.22,0.40])
s=cage.section(plane_origin=[PITCH,0,0],plane_normal=[1,0,0])
for p in s.discrete: ax4.plot(p[:,1],p[:,2],color=C['c'],lw=1.3)
for p in roll.section(plane_origin=[PITCH,0,0],plane_normal=[1,0,0]).discrete: ax4.plot(p[:,1],p[:,2],color=C['r'],lw=1.3)
ax4.set_aspect('equal'); ax4.grid(alpha=.3); ax4.set_xlim(-7,7); ax4.set_ylim(4.5,11.5)
ax4.set_title('Roller pocket cross-section\n(tangential, at pitch r 95)',fontsize=11)
ax4.set_xlabel('tangential (mm)')
ax4.set_ylim(1.8,12.2)
ax4.text(-6.8,4.1,'v2 lips at r 95 (roller dia 7.73): bottom lip opening 6.03 (0.85/side);\ntop lip opening 6.38 (0.68/side) at z 4.9, lead-in to 7.03;\nmid-height side clearance 0.35/side; seated roller zero collision',fontsize=7.5,va='top',bbox=dict(fc='white',ec='gray'))

ax5=fig.add_axes([0.67,0.05,0.32,0.40])
# exploded
parts=[('top plate (flat, 264.6)',top,38,'t'),('cage + rollers',cage,22,'c'),('bottom plate + snap hub',bottom,0,'b')]
for nm,m,dz,k in parts:
    mm=m.copy(); mm.apply_translation([0,0,dz])
    # simple projection: plot silhouette via vertices? use section at y=0 plus outline
    for s in sec(mm,0.0): ax5.plot(s[:,0],s[:,1],color=C[k],lw=1.0)
    ax5.text(0,mm.bounds[1][2]+1.0,nm,ha='center',fontsize=10,color=C[k])
for i in range(6):
    rr=roll.copy(); rr.apply_translation([0,0,22]); 
    pass
ax5.set_aspect('equal'); ax5.set_xlim(-140,140); ax5.set_ylim(-2,62); ax5.axis('off')
ax5.set_title('Exploded sections (top / cage / bottom)',fontsize=12)
plt.savefig(os.path.join(HERE, '..', 'renders', 'lazy_susan_264mm_cross_section.png'),dpi=90)
print('ok')
