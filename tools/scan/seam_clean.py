# seam_clean: clean wood/fabric seam of a carved piece (fabric slot(s) + 'frame').
# The scan's fabric edge is ragged and lies ON the carved wood (teeth of fabric over the frame). Here:
#   1) fabric vertices within BAND of the wood that lie on or in front of its surface (the teeth) are moved PUSH
#      behind the wood surface: hidden by the carving, nothing cut, so no gap opens
#   2) fabric beside the wood edge is eased half of PUSH inward, so the seam reads as a crevice
# usage: python3 seam_clean.py <in-prefix> <out-prefix> [fabric-slots comma] [--tol 0.003] [--band 0.012] [--push 0.004]
import sys, json, argparse, numpy as np
from scipy.spatial import cKDTree
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('slots', nargs='?', default='fabric,panel')
ap.add_argument('--tol', type=float, default=0.003); ap.add_argument('--band', type=float, default=0.012); ap.add_argument('--push', type=float, default=0.004)
A = ap.parse_args(); FS = A.slots.split(',')
m = json.load(open(A.src + '.json')); b = open(A.src + '.bin', 'rb').read(); o = 0; parts = []
for s in m['slots']:
    d = {}
    for k, dt, n in (('pos', np.float32, s['nv'] * 3), ('nor', np.float32, s['nv'] * 3), ('uv', np.float32, s['nv'] * 2), ('shade', np.uint8, s['nv']), ('idx', np.uint32, s['ni'])):
        d[k] = np.frombuffer(b, dt, n, o).copy(); o += d[k].nbytes
    d['pos'] = d['pos'].reshape(-1, 3); d['nor'] = d['nor'].reshape(-1, 3); d['uv'] = d['uv'].reshape(-1, 2); d['idx'] = d['idx'].reshape(-1, 3)
    parts.append([s, d])
W = next(d for s, d in parts if s['slot'] == 'frame')
WN = W['nor'] / np.maximum(np.linalg.norm(W['nor'], axis=1, keepdims=True), 1e-9)
tw = cKDTree(W['pos'])
out = []
for s, d in parts:
    if s['slot'] not in FS: out.append((s, d)); continue
    P, I = d['pos'].astype(np.float64), d['idx']
    N = d['nor'].astype(np.float64); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    # 1) fabric lying on / in front of the wood (the ragged teeth): moved just behind the wood surface along the wood
    #    normal. Nothing is cut, so no gap can open; the carving covers them.
    dv, jv = tw.query(P); sd = np.einsum('ij,ij->i', P - W['pos'][jv], WN[jv])
    teeth = (dv < A.band) & (sd > -A.push)
    P[teeth] -= WN[jv[teeth]] * (sd[teeth] + A.push)[:, None]
    # 2) fabric right beside the wood (behind its edge) eased a little inward: always a dark crevice, never a lip
    dv, jv = tw.query(P); k = np.clip(1 - dv / A.band, 0, 1); k = k * k * (3 - 2 * k) * ~teeth
    P = P - N * (0.5 * A.push * k)[:, None]
    sh = d['shade'].astype(np.float64) * (1 - 0.25 * np.maximum(k, teeth))
    used = np.arange(len(P)); inv = I.ravel()
    print(s['slot'], 'fabric teeth moved behind the wood', int(teeth.sum()))
    nd = dict(pos=P.astype(np.float32), nor=d['nor'], uv=d['uv'], shade=np.clip(sh, 0, 255).astype(np.uint8), idx=I.astype(np.uint32))
    out.append((dict(s, nv=len(P), ni=nd['idx'].size), nd))
with open(A.dst + '.bin', 'wb') as f:
    for s, d in out:
        for k in ('pos', 'nor', 'uv', 'shade', 'idx'): f.write(np.ascontiguousarray(d[k]).tobytes())
json.dump(dict(m, slots=[s for s, _ in out]), open(A.dst + '.json', 'w'))
