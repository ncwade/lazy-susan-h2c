import numpy as np, trimesh, sys, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = os.path.dirname(os.path.abspath(__file__))
STL = os.path.join(HERE, '..', 'stl')
RENDER = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'renders', 'lazy_susan_264mm_overview.png')

bottom = trimesh.load(os.path.join(STL, 'bottom_plate_232mm_snap_hub_265.stl'))
top = trimesh.load(os.path.join(STL, 'top_plate_264.6mm_flat_snap_socket_print_show-face-down.stl'))
top.apply_transform(np.diag([1, 1, -1, 1])); top.apply_translation([0, 0, 19.8])
cage = trimesh.load(os.path.join(STL, 'bearing_cage_36_captured_pockets_217mm.stl')); cage.apply_translation([0, 0, 5.4])
ROLLER = os.path.join(STL, 'tapered_roller_print_large-end-down.stl')  # roller mesh, not stored in this repo
rollers = []
for i in range(36):
    r = trimesh.load(ROLLER); cc = (r.bounds[0] + r.bounds[1]) / 2; r.apply_translation([-cc[0], -cc[1], 0])
    r.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [0, 1, 0])); r.apply_translation([95 + 7.44, 0, 8.0])
    r.apply_transform(trimesh.transformations.rotation_matrix(2 * np.pi * i / 36, [0, 0, 1]))
    rollers.append(r)
for m in [bottom, top, cage] + rollers:
    m.fix_normals()

COL = {'bottom': '#4f81bd', 'cage': '#6aa84f', 'rollers': '#e69138', 'top': '#cc4125'}
LIGHT = np.array([0.3, -0.5, 0.8]); LIGHT /= np.linalg.norm(LIGHT)

def add(ax, mesh, color, alpha=1.0):
    n = mesh.face_normals
    shade = 0.55 + 0.45 * np.clip(n @ LIGHT, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(color))
    fc = np.clip(shade[:, None] * base[None, :], 0, 1)
    pc = Poly3DCollection(mesh.triangles, facecolors=fc, edgecolors='none', alpha=alpha)
    ax.add_collection3d(pc)

def setup(ax, lim=150, zlim=(-5, 60), title=''):
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(zlim)
    ax.set_box_aspect((2 * lim, 2 * lim, zlim[1] - zlim[0]))
    ax.set_axis_off(); ax.view_init(elev=28, azim=-55); ax.set_anchor('C')
    ax.set_title(title, fontsize=13)

def dz(m, z):
    m = m.copy(); m.apply_translation([0, 0, z]); return m

fig = plt.figure(figsize=(16, 13), dpi=110)
fig.suptitle('264.6 mm flat lazy susan for the Bambu Lab H2C right nozzle', fontsize=17)

# parts overview
ax = fig.add_subplot(2, 2, 1, projection='3d')
b = bottom.copy(); b.apply_translation([-150, 150, 0])
t = top.copy(); t.apply_translation([150, 150, 0])
c = cage.copy(); c.apply_translation([-150, -150, 0])
add(ax, b, COL['bottom']); add(ax, t, COL['top']); add(ax, c, COL['cage'])
for i, r in enumerate(rollers):
    rr = r.copy(); rr.apply_translation([150 - 95 - 7.44, -150, 0]); add(ax, rr, COL['rollers'])
ax.set_xlim(-285, 285); ax.set_ylim(-285, 285); ax.set_zlim(-60, 80)
ax.set_box_aspect((570, 570, 140)); ax.set_anchor('C'); ax.set_axis_off(); ax.view_init(elev=40, azim=-60)
ax.set_title('Parts: bottom plate (top left), top plate (top right),\nbearing cage (bottom left), 36 rollers (bottom right)', fontsize=12)

ax = fig.add_subplot(2, 2, 2, projection='3d')
add(ax, bottom, COL['bottom']); add(ax, cage, COL['cage'])
for r in rollers: add(ax, r, COL['rollers'])
add(ax, top, COL['top'], alpha=0.35)
setup(ax, 140, (-2, 24), 'Assembled (top plate shown translucent)')

ax = fig.add_subplot(2, 2, 3, projection='3d')
add(ax, bottom, COL['bottom'])
add(ax, dz(cage, 30), COL['cage'])
for r in rollers: add(ax, dz(r, 30), COL['rollers'])
add(ax, dz(top, 62), COL['top'])
setup(ax, 140, (-2, 86), "Exploded assembly")

ax = fig.add_subplot(2, 2, 4, projection='3d')
add(ax, bottom, COL['bottom']); add(ax, cage, COL['cage'])
for r in rollers: add(ax, r, COL['rollers'])
setup(ax, 125, (-2, 20), 'Bottom plate, bearing cage and rollers (top plate removed)')

from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=COL['bottom'], label='Bottom plate, 232 mm, snap hub'),
                    Patch(color=COL['cage'], label='Bearing cage, 217 mm, 36 captured pockets'),
                    Patch(color=COL['rollers'], label='36 tapered rollers'),
                    Patch(color=COL['top'], label='Top plate, 264.6 mm, snap socket')],
           loc='lower center', ncol=4, fontsize=12, frameon=False)
fig.subplots_adjust(left=0.0, right=1.0, top=0.93, bottom=0.05, wspace=0.0, hspace=0.05)
fig.savefig(RENDER)
print('wrote', RENDER)
