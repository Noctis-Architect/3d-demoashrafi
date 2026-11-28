# royal_fix: royal sofa after smooth_fabric (s2/royal_sm) -> s2/royal_fx (fabric + frame, no scanned pillows)
#  1) the scanned pillows and bolsters go (they become movable pillows in code). The fabric they touched (4 cm around
#     them: fringe scraps, dents, holes) is cut out and rebuilt: the seat, the back and the inner arm panels are smooth
#     height fields, so the gap (and the scan's own holes at the ends) is filled from the clean scan around it
#     (linear interpolation of each surface). A screened-Poisson patch of the ends (clean + filled points) is kept
#     only where the scan was cut or missing, 1.5 mm behind the scan where they overlap. The rest of the scan, the
#     wood and the carving are not touched.
#  2) the outer back panel: the scan has a fold line across it (y ~0.42-0.48). It is replaced by a smooth fit of the
#     panel (quadratic in x, cubic in y), blended back to the scan within 2.5 cm of the wood frame.
# needs pymeshlab (~/.venvs/scan/bin/python)
import json, numpy as np, pymeshlab as ml
from scipy.spatial import cKDTree
from scipy.interpolate import griddata
S = '/tmp/scan-work/s2/'
m = json.load(open(S + 'royal_sm.json')); b = open(S + 'royal_sm.bin', 'rb').read(); o = 0; D = {}
for s in m['slots']:
    d = {}
    for k, dt, n in (('pos', np.float32, s['nv'] * 3), ('nor', np.float32, s['nv'] * 3), ('uv', np.float32, s['nv'] * 2), ('shade', np.uint8, s['nv']), ('idx', np.uint32, s['ni'])):
        d[k] = np.frombuffer(b, dt, n, o).copy(); o += d[k].nbytes
    D[s['slot']] = dict(meta=s, P=d['pos'].reshape(-1, 3).astype(np.float64), N=d['nor'].reshape(-1, 3).astype(np.float64),
                        UV=d['uv'].reshape(-1, 2).astype(np.float64), SH=d['shade'].astype(np.float64), I=d['idx'].reshape(-1, 3).astype(np.int64))
F, W, PL = D['fabric'], D['frame'], D['pillows']
P, N, I = F['P'].copy(), F['N'], F['I']
N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
tw = cKDTree(W['P'])

# ---------- 1) cut the pillow zone ----------
tpl = cKDTree(PL['P'])
dv = tpl.query(P)[0]
cut_v = (dv < 0.055) | ((dv < 0.12) & (P[:, 1] > 0.44) & (P[:, 1] < 0.56) & (P[:, 2] > -0.235) & (np.abs(P[:, 0]) > 0.4) & (np.abs(P[:, 0]) < 1.08))   # fringe flakes on the seat top and in the seat/back crease
c = P[I].mean(1)
cut_f = cut_v[I].any(1)
print('fabric faces cut around the pillows', cut_f.sum())
keepI = I[~cut_f]
kept_v = np.zeros(len(P), bool); kept_v[np.unique(keepI)] = True
# clean surface samples per class (kept vertices only)
x, y, z = P.T
seat = kept_v & (N[:, 1] > 0.75) & (y > 0.40) & (y < 0.52) & (z > -0.26)
back = kept_v & (N[:, 2] > 0.55) & (y > 0.46) & (z < -0.12)
synth = []   # (points, normals)
def fill(sel, u, v, w, nrm, box, step=0.005):
    U, V = np.meshgrid(np.arange(box[0], box[1], step), np.arange(box[2], box[3], step)); U = U.ravel(); V = V.ravel()
    have = cKDTree(np.c_[u[sel], v[sel]]).query(np.c_[U, V])[0] < 0.008
    Wv = griddata(np.c_[u[sel], v[sel]], w[sel], (U, V), method='linear')
    ok = ~have & np.isfinite(Wv)   # every gap inside the surface: under the pillows and the scan's own holes
    return U[ok], V[ok], Wv[ok]
for side in (-1, 1):
    xr = (0.35, 1.16) if side > 0 else (-1.16, -0.35)
    # seat: y(x,z)
    U, V, Wv = fill(seat & (side * x > 0.3), x, z, y, None, (xr[0], xr[1], -0.26, 0.46))
    synth.append((np.c_[U, Wv, V], np.tile([0, 1, 0], (len(U), 1))))
    # back: z(x,y)
    U, V, Wv = fill(back & (side * x > 0.3), x, y, z, None, (xr[0], xr[1], 0.46, 0.98))
    synth.append((np.c_[U, V, Wv], np.tile([0, 0.3, 0.95], (len(U), 1))))
    # inner arm panel: x(y,z), facing the seat
    arm = kept_v & (side * x > 0.95) & (-side * N[:, 0] > 0.6) & (y > 0.44)
    U, V, Wv = fill(arm, y, z, x, None, (0.44, 0.80, -0.25, 0.42))
    synth.append((np.c_[Wv, U, V], np.tile([-side, 0, 0], (len(U), 1))))
SP = np.vstack([a for a, _ in synth]); SN = np.vstack([n_ for _, n_ in synth]).astype(np.float64)
print('filled surface samples', len(SP))
# ---------- 2) outer back panel: smooth fit ----------
bo = (N[:, 2] < -0.6) & (z < -0.3) & (y > 0.27)
X, Y = x[bo], y[bo]
A_ = lambda X, Y: np.c_[np.ones_like(X), X, X * X, Y, Y * Y, Y ** 3, X * Y, X * X * Y]
coef = np.linalg.lstsq(A_(X, Y), z[bo], rcond=None)[0]
zf = A_(x, y) @ coef
wd = np.clip((tw.query(P)[0] - 0.006) / 0.025, 0, 1); wd = wd * wd * (3 - 2 * wd)
P2 = P.copy(); P2[bo, 2] = z[bo] + (zf[bo] - z[bo]) * wd[bo]
N2 = N.copy(); N2[bo] = N[bo] * (1 - wd[bo, None]) + np.array([0, 0, -1.0]) * wd[bo, None]
print('back panel residual mm: before %.2f' % (np.abs(z[bo] - zf[bo]).mean() * 1000))


# ---------- patch: Poisson of the ends, only where the scan was cut or never scanned ----------
# (a full rebuild destroys the thin outer arm panels and an overlay everywhere pokes through the wrinkles)
endv = kept_v & (np.abs(x) > 0.3)
pts = np.r_[P2[endv], SP]; nrm = np.r_[N2[endv], SN]
ms = ml.MeshSet(); ms.add_mesh(ml.Mesh(vertex_matrix=pts, v_normals_matrix=nrm))
ms.generate_surface_reconstruction_screened_poisson(depth=11, preclean=True, pointweight=6, samplespernode=1.5)
V = ms.current_mesh().vertex_matrix(); Fc = ms.current_mesh().face_matrix(); cc = V[Fc].mean(1)
hole = np.r_[P[cut_v], SP]
dh = cKDTree(hole).query(cc)[0]; dp = cKDTree(pts).query(cc)[0]
sel = (((dh < 0.016) & (dp < 0.008)) | ((cKDTree(P[cut_v]).query(cc)[0] < 0.01) & (dp < 0.025))) & (np.abs(cc[:, 0]) > 0.3)   # 2nd: seat/back corners
ms2 = ml.MeshSet(); ms2.add_mesh(ml.Mesh(vertex_matrix=V, face_matrix=Fc[sel])); ms2.meshing_remove_unreferenced_vertices()
ms2.meshing_remove_connected_component_by_face_number(mincomponentsize=300)
ms2.meshing_decimation_quadric_edge_collapse(targetfacenum=90000, preservenormal=True, qualitythr=0.5)
V = ms2.current_mesh().vertex_matrix(); Fc = ms2.current_mesh().face_matrix().astype(np.int64)
fn = np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]]); VN = np.zeros_like(V)
for k in range(3): np.add.at(VN, Fc[:, k], fn)
VN /= np.maximum(np.linalg.norm(VN, axis=1, keepdims=True), 1e-12)
# orient each connected piece of the patch like the surface it replaces (scan + filled sample normals)
from scipy.sparse.csgraph import connected_components
import scipy.sparse as sp
nv = len(V); Ad = sp.coo_matrix((np.ones(len(Fc) * 3), (np.r_[Fc[:, 0], Fc[:, 1], Fc[:, 2]], np.r_[Fc[:, 1], Fc[:, 2], Fc[:, 0]])), shape=(nv, nv))
_, comp = connected_components(Ad, directed=False)
_, jn = cKDTree(pts).query(V); agree = np.einsum('ij,ij->i', VN, nrm[jn])
for cp in np.unique(comp):
    mv = comp == cp
    if agree[mv].mean() < 0:
        mf = mv[Fc[:, 0]]; Fc[mf] = Fc[mf][:, [0, 2, 1]]; VN[mv] = -VN[mv]
_, j = cKDTree(P).query(V)
V = V - VN * 0.0006            # just behind the kept scan where they overlap
# shade: the scan around the removed pillows still carries their baked shadow, so the rebuilt patch looked pale next to
# it. Near the pillows (fading out over 15 cm) both get the shade of the clean middle of the sofa (same height band).
ref_sh = float(np.median(F['SH'][(np.abs(F['P'][:, 0]) < 0.35) & (F['P'][:, 1] > 0.44)]))
wsh = np.clip(1 - (dv - 0.03) / 0.15, 0, 1); wsh = wsh * wsh * (3 - 2 * wsh)
SHn = F['SH'] * (1 - wsh) + ref_sh * wsh
shp = np.full(len(V), ref_sh)
print('patch tris', len(Fc))

# ---------- write ----------
used, inv = np.unique(keepI.ravel(), return_inverse=True)
FP = np.r_[P2[used], V]; FN = np.r_[N2[used], VN]; FUV = np.r_[F['UV'][used], F['UV'][j]]; FSH = np.r_[SHn[used], shp]
FI = np.r_[inv.reshape(-1, 3), Fc + len(used)]
# small holes left in the seat/back crease (the pillow fringe lay there): closed with fan patches (only small loops,
# so the open seams along the wood stay open)
_, wv = np.unique(np.round(FP, 5), axis=0, return_inverse=True); wv = wv.ravel()
T = wv[FI]; E = np.sort(np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1); ue, ce = np.unique(E, axis=0, return_counts=True); Bd = ue[ce == 1]
rep = np.zeros(wv.max() + 1, np.int64); rep[wv] = np.arange(len(wv))          # one real vertex per welded position
from scipy.sparse.csgraph import connected_components
import scipy.sparse as sp
nw = wv.max() + 1; ncomp, lab = connected_components(sp.coo_matrix((np.ones(len(Bd)), (Bd[:, 0], Bd[:, 1])), shape=(nw, nw)), directed=False)
el = lab[Bd[:, 0]]; add, nadd = [], 0
for cc_ in np.unique(el):
    e = Bd[el == cc_]; vs = np.unique(e); Q = FP[rep[vs]]
    crease = (np.abs(Q[:, 0]).mean() > 0.35) & (0.36 < Q[:, 1].mean() < 0.50) & (-0.30 < Q[:, 2].mean() < -0.15)
    if not (np.abs(Q[:, 0]).mean() > 0.35 and 0.36 < Q[:, 1].mean() < 0.62): continue
    if (len(e) > 120 or np.ptp(Q, 0).max() > 0.08) and not (crease and len(e) < 600 and np.ptp(Q[:, 1:], 0).max() < 0.12): continue
    cidx = len(FP); FP = np.r_[FP, Q.mean(0)[None]]; FN = np.r_[FN, FN[rep[vs]].mean(0)[None]]
    FUV = np.r_[FUV, FUV[rep[vs[:1]]]]; FSH = np.r_[FSH, [FSH[rep[vs]].mean()]]
    tri_ = np.array([[rep[a_], rep[b_], cidx] for a_, b_ in e]); nav = FN[rep[vs]].mean(0)
    fnc = np.cross(FP[tri_[:, 1]] - FP[tri_[:, 0]], FP[tri_[:, 2]] - FP[tri_[:, 0]])
    flip = np.einsum('ij,j->i', fnc, nav) < 0; tri_[flip] = tri_[flip][:, [1, 0, 2]]   # each fan triangle faces like the fabric around
    add += tri_.tolist()
    nadd += 1
if add:
    FI = np.r_[FI, np.array(add)]
print('small holes closed', nadd)
out = [('fabric', FP, FN, FUV, FSH, FI), ('frame', W['P'], W['N'], W['UV'], W['SH'], W['I'])]
with open(S + 'royal_fx.bin', 'wb') as f:
    for _, a, b_, c_, d_, e in out:
        for arr in (a.astype(np.float32), b_.astype(np.float32), c_.astype(np.float32), np.clip(d_, 0, 255).astype(np.uint8), e.astype(np.uint32).ravel()):
            f.write(arr.tobytes())
json.dump(dict(m, slots=[dict(D[nm]['meta'], nv=len(a), ni=e.size) for nm, a, b_, c_, d_, e in out]), open(S + 'royal_fx.json', 'w'))
print('done')
