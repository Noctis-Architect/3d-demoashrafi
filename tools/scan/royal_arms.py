# royal_arms: the inner arm panels of the Rose three-seater. Along the carved arm rail the scan's fabric edge is torn
# into ragged flaps (and the pillows covered part of it). Each inner panel is a smooth sheet x = f(y, z), so it is
# rebuilt as one clean height field fitted to its own clean scan points:
#   - the scan triangles of the inner panel (facing the seat, |x| > XIN) and its ragged strip along the wood are removed
#   - f is interpolated from the clean panel points and smoothed (the fabric's shape, not its tears)
#   - the sheet reaches under the wooden rail and posts; where it would stand in front of the wood it bends
#     smoothly 4 mm behind it (tucked into the frame), so the carving hides its edge
#   - below, it runs down behind the seat cushions (hidden), so no slit opens at the seat
# usage: python3 royal_arms.py <in-prefix> <out-prefix>      (fabric + frame (+panel) slots, metric, front +z)
import sys, json, numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter, binary_closing, binary_fill_holes, maximum_filter
src, dst = sys.argv[1], sys.argv[2]
XIN, STEP = 0.90, 0.004
m = json.load(open(src + '.json')); b = open(src + '.bin', 'rb').read(); o = 0; parts = []
for s in m['slots']:
    d = {}
    for k, dt, n in (('pos', np.float32, s['nv'] * 3), ('nor', np.float32, s['nv'] * 3), ('uv', np.float32, s['nv'] * 2), ('shade', np.uint8, s['nv']), ('idx', np.uint32, s['ni'])):
        d[k] = np.frombuffer(b, dt, n, o).copy(); o += d[k].nbytes
    d['pos'] = d['pos'].reshape(-1, 3).astype(np.float64); d['nor'] = d['nor'].reshape(-1, 3).astype(np.float64)
    d['uv'] = d['uv'].reshape(-1, 2); d['idx'] = d['idx'].reshape(-1, 3).astype(np.int64)
    parts.append([s, d])
F = next(d for s, d in parts if s['slot'] == 'fabric'); W = next(d for s, d in parts if s['slot'] == 'frame')
P, N, I = F['pos'], F['nor'] / np.maximum(np.linalg.norm(F['nor'], axis=1, keepdims=True), 1e-9), F['idx']
seat_y = np.percentile(P[(np.abs(P[:, 0]) < 0.4) & (np.abs(P[:, 2]) < 0.2) & (P[:, 1] < 0.6), 1], 99)
new_P, new_N, new_I, new_SH, new_UV = [], [], [], [], []
drop = np.zeros(len(I), bool)
for sd in (-1, 1):
    # inner panel = fabric facing the seat at this end, above the seat rail
    inner = (sd * P[:, 0] > XIN) & (-sd * N[:, 0] > 0.55) & (P[:, 1] > seat_y - 0.10) & (P[:, 2] > -0.30) & (P[:, 2] < 0.45)
    c = P[I].mean(1); fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    fn *= np.sign(np.einsum('ij,ij->i', fn, N[I].mean(1)) + 1e-12)[:, None]
    tri = (sd * c[:, 0] > XIN) & (-sd * fn[:, 0] > 0.3) & (c[:, 1] > seat_y - 0.10) & (c[:, 2] > -0.30) & (c[:, 2] < 0.45)
    # plus the scan's leftover strip right along the wood (any direction except the outer face of the arm)
    tw0 = cKDTree(W['pos']); strip = (sd * c[:, 0] > XIN) & (sd * c[:, 0] < 1.15) & (sd * fn[:, 0] < 0.6) & (tw0.query(c)[0] < 0.03) & (c[:, 1] > seat_y - 0.05) & (c[:, 2] > -0.30) & (c[:, 2] < 0.45)
    drop |= tri | strip
    # clean points: the panel minus a band next to the wood (that is where the tears are)
    tw = cKDTree(W['pos']); dwood = tw.query(P)[0]
    clean = inner & (dwood > 0.02)
    ys = np.arange(seat_y - 0.10, P[inner, 1].max() + 0.06, STEP); zs = np.arange(-0.30, 0.45, STEP)
    Y, Z = np.meshgrid(ys, zs, indexing='ij')
    X = griddata(P[clean][:, [1, 2]], P[clean, 0], (Y, Z), method='linear')
    Xn = griddata(P[clean][:, [1, 2]], P[clean, 0], (Y, Z), method='nearest')
    have = np.isfinite(X); X = np.where(have, X, Xn)
    X = gaussian_filter(X, 3)                                   # the panel's shape, not the scan's tears
    # wood seen from inside at each cell: its inner face (smallest |x|) over the panel zone
    Wp = W['pos'][(sd * W['pos'][:, 0] > XIN - 0.05)]
    tyz = cKDTree(Wp[:, [1, 2]]); nb = tyz.query_ball_point(np.c_[Y.ravel(), Z.ravel()], 0.006)
    winner = np.array([sd * Wp[l, 0].min() if l else np.inf for l in nb]).reshape(Y.shape)   # |x| of the wood's inner face
    wood = np.isfinite(winner)
    # panel outline: where the clean panel is, plus where wood covers it (closed so no pin-holes), plus behind the seat
    fab = cKDTree(P[inner][:, [1, 2]]).query(np.c_[Y.ravel(), Z.ravel()])[0].reshape(Y.shape) < 0.012
    # panel = everything inside the wooden frame of this arm: per column up to the rail, per row between the posts
    # (so its edge always ends under the wood, never as a ragged line in the open)
    base = binary_fill_holes(binary_closing(fab, iterations=3)); frameish = wood | base
    # top: 1.5 cm above the rail's lower edge (inside the rail, never above it); front: 1.5 cm into the front post
    ymid = np.median(Y[base]) if base.any() else seat_y + 0.15; zmid = np.median(Z[base]) if base.any() else 0
    ytop = np.array([(Y[wood[:, j] & (Y[:, j] > ymid), j].min() + 0.015) if (wood[:, j] & (Y[:, j] > ymid)).any()
                     else (Y[base[:, j], j].max() if base[:, j].any() else -1) for j in range(Y.shape[1])])
    zlo = np.array([Z[i, frameish[i]].min() if frameish[i].any() else 9 for i in range(Y.shape[0])])
    zhi = np.array([(Z[i, wood[i] & (Z[i] > zmid + 0.15)].min() + 0.015) if (wood[i] & (Z[i] > zmid + 0.15)).any()
                    else (Z[i, frameish[i]].max() if frameish[i].any() else -9) for i in range(Y.shape[0])])
    keep = (Y <= ytop[None, :]) & (Z >= zlo[:, None]) & (Z <= zhi[:, None]) & binary_fill_holes(binary_closing(frameish, iterations=6))
    keep &= ~(wood & (winner < sd * X - 0.06))                  # wood far in front (seat rail, post faces): not this panel
    # never in front of the wood: where wood covers the cell, sit 4 mm outside its inner face
    # where it would stand in front of the wood it is bent smoothly behind it (fabric tucked into the frame's rebate);
    # a smooth offset field, not a per-cell clamp, so no steps appear
    Xs = sd * X; off = np.where(wood, np.maximum(0, winner + 0.004 - Xs), 0)
    off = gaussian_filter(maximum_filter(off, 7), 2.5); Xs = Xs + np.where(wood, np.maximum(off, winner + 0.004 - Xs), off)
    X = sd * gaussian_filter(Xs, 1.0)
    # grid mesh
    idg = -np.ones(Y.shape, np.int64); n0 = sum(len(p) for p in new_P)
    idg[keep] = np.arange(keep.sum()) + n0
    V = np.c_[X[keep], Y[keep], Z[keep]]
    q = idg[:-1, :-1], idg[1:, :-1], idg[:-1, 1:], idg[1:, 1:]
    ok = (q[0] >= 0) & (q[1] >= 0) & (q[2] >= 0) & (q[3] >= 0)
    T = np.r_[np.c_[q[0][ok], q[1][ok], q[3][ok]], np.c_[q[0][ok], q[3][ok], q[2][ok]]]
    # normals of the sheet, facing the seat
    gy, gz = np.gradient(X, STEP, STEP)
    nrm = np.stack([np.ones_like(X), -gy, -gz], -1)[keep] * -sd; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    # winding: face normal along nrm
    a, b_, c_ = V[T[:, 0] - n0], V[T[:, 1] - n0], V[T[:, 2] - n0]
    fnn = np.cross(b_ - a, c_ - a)
    flip = np.einsum('ij,ij->i', fnn, nrm[T[:, 0] - n0]) < 0
    T[flip] = T[flip][:, [0, 2, 1]]
    _, j = cKDTree(P).query(V)
    sh = np.full(len(V), float(np.median(F['shade'][inner])))
    new_P.append(V); new_N.append(nrm); new_I.append(T); new_SH.append(sh); new_UV.append(F['uv'][j])
    print('side', sd, 'scan tris dropped', int(tri.sum()), 'sheet tris', len(T), 'wood cells', int((wood & keep).sum()))
I2 = I[~drop]; used, inv = np.unique(I2.ravel(), return_inverse=True); nk = len(used)
FP = np.r_[P[used], *new_P]; FN = np.r_[F['nor'][used], *new_N]; FUV = np.r_[F['uv'][used], *new_UV]
FSH = np.r_[F['shade'][used].astype(np.float64), *new_SH]; FI = np.r_[inv.reshape(-1, 3), *[t + nk for t in new_I]]
out = []
for s, d in parts:
    if s['slot'] == 'fabric':
        d = dict(pos=FP, nor=FN, uv=FUV, shade=FSH, idx=FI); s = dict(s, nv=len(FP), ni=FI.size)
    out.append((s, d))
with open(dst + '.bin', 'wb') as f:
    for s, d in out:
        for k, dt in (('pos', np.float32), ('nor', np.float32), ('uv', np.float32), ('shade', np.uint8), ('idx', np.uint32)):
            f.write(np.ascontiguousarray(np.clip(d[k], 0, 255) if k == 'shade' else d[k]).astype(dt).tobytes())
json.dump(dict(m, slots=[s for s, _ in out]), open(dst + '.json', 'w'))
print('done')
