#!/usr/bin/env python3
"""Trace a letter outline from a Madan 1911 print crop into font coordinates.

v2 proof of concept: take a word crop, threshold it, break the thin
baseline joins with a small erosion, label connected components, pick a
component (a tooth bowl), trace its outer contour with marching squares,
simplify (Douglas-Peucker), and convert to smooth quadratic Béziers.

Only numpy + PIL (no cv2 / potrace available here).
"""
import math
import numpy as np
from PIL import Image


def load_binary(path, thresh=160):
    im = Image.open(path).convert("L")
    a = np.array(im)
    return (a < thresh).astype(np.uint8)


def erode(a, iters=1):
    """3x3 erosion (ink shrinks) — breaks thin joining strokes."""
    for _ in range(iters):
        p = np.pad(a, 1)
        a = (p[:-2, :-2] & p[:-2, 1:-1] & p[:-2, 2:] &
             p[1:-1, :-2] & p[1:-1, 1:-1] & p[1:-1, 2:] &
             p[2:, :-2] & p[2:, 1:-1] & p[2:, 2:])
    return a


def label_components(a):
    """4-connected component labelling (BFS). Returns (labels, n)."""
    h, w = a.shape
    labels = np.zeros((h, w), dtype=np.int32)
    n = 0
    for y in range(h):
        for x in range(w):
            if a[y, x] and labels[y, x] == 0:
                n += 1
                stack = [(y, x)]
                labels[y, x] = n
                while stack:
                    cy, cx = stack.pop()
                    for ny, nx in ((cy-1, cx), (cy+1, cx), (cy, cx-1), (cy, cx+1)):
                        if 0 <= ny < h and 0 <= nx < w and a[ny, nx] and labels[ny, nx] == 0:
                            labels[ny, nx] = n
                            stack.append((ny, nx))
    return labels, n


def component_boxes(labels, n):
    out = []
    for i in range(1, n+1):
        ys, xs = np.where(labels == i)
        if len(xs) == 0:
            continue
        out.append({"id": i, "x0": int(xs.min()), "x1": int(xs.max()),
                    "y0": int(ys.min()), "y1": int(ys.max()),
                    "area": int(len(xs))})
    return out


def marching_squares(a):
    """Trace the outer contour of the ink in binary image a (marching
    squares at the 0.5 level). Returns a list of (x, y) points (float,
    pixel coords, y down) forming a closed polygon (first point repeated
    at the end is removed)."""
    # pad with background so a component touching the image edge still
    # gets a closed contour
    a = np.pad(a, 1)
    h, w = a.shape
    # segments: dict from point -> list of neighbour points (undirected)
    from collections import defaultdict
    adj = defaultdict(list)

    def add_seg(p, q):
        adj[p].append(q)
        adj[q].append(p)

    for y in range(h - 1):
        for x in range(w - 1):
            tl = int(a[y, x])
            tr = int(a[y, x + 1])
            br = int(a[y + 1, x + 1])
            bl = int(a[y + 1, x])
            idx = tl | (tr << 1) | (br << 2) | (bl << 3)
            if idx == 0 or idx == 15:
                continue
            top = (x + 0.5, y)
            right = (x + 1, y + 0.5)
            bottom = (x + 0.5, y + 1)
            left = (x, y + 0.5)
            # segments per case (contour separates ink=1 from ink=0)
            if idx == 1:      # TL
                add_seg(top, left)
            elif idx == 2:    # TR
                add_seg(top, right)
            elif idx == 3:    # TL+TR
                add_seg(left, right)
            elif idx == 4:    # BR
                add_seg(right, bottom)
            elif idx == 5:    # TL+BR (saddle): pair top-left, right-bottom
                add_seg(top, left)
                add_seg(right, bottom)
            elif idx == 6:    # TR+BR
                add_seg(top, bottom)
            elif idx == 7:    # TL+TR+BR
                add_seg(left, bottom)
            elif idx == 8:    # BL
                add_seg(left, bottom)
            elif idx == 9:    # TL+BL
                add_seg(top, bottom)
            elif idx == 10:   # TR+BL (saddle): pair top-right, left-bottom
                add_seg(top, right)
                add_seg(left, bottom)
            elif idx == 11:   # TL+TR+BL
                add_seg(right, bottom)
            elif idx == 12:   # BR+BL
                add_seg(left, right)
            elif idx == 13:   # TL+BR+BL
                add_seg(top, right)
            elif idx == 14:   # TR+BR+BL
                add_seg(top, left)
    if not adj:
        return []
    # walk every closed loop in the segment graph (each walk is independent;
    # two loops may share a saddle point, so no global visited set).
    # Return the longest loop = the outer boundary.
    seen_loops = set()
    loops = []
    for start in list(adj):
        if len(adj[start]) != 2:
            continue
        pts = [start]
        seen = {start}
        prev, cur = None, start
        closed = False
        for _ in range(100000):
            nxts = [q for q in adj[cur] if q != prev]
            if not nxts:
                break
            nxt = nxts[0]
            if nxt == start and len(pts) > 4:
                closed = True
                break
            if nxt in seen:
                break
            seen.add(nxt)
            pts.append(nxt)
            prev, cur = cur, nxt
        if closed and len(pts) > 4:
            key = frozenset(pts)
            if key not in seen_loops:
                seen_loops.add(key)
                loops.append(pts)
    if not loops:
        return []
    loops.sort(key=len, reverse=True)
    return loops[0]


def _perp_dist(pt, a, b):
    ax, ay = a
    bx, by = b
    px, py = pt
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def douglas_peucker(pts, tol):
    if len(pts) < 3:
        return pts
    # iterative (stack-based) to avoid recursion limits
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        dmax, idx = 0.0, -1
        for i in range(a + 1, b):
            d = _perp_dist(pts[i], pts[a], pts[b])
            if d > dmax:
                dmax, idx = d, i
        if dmax > tol:
            keep[idx] = True
            stack.append((a, idx))
            stack.append((idx, b))
    return [p for p, k in zip(pts, keep) if k]


def polygon_to_quadratics(pts):
    """Smooth a closed polygon into quadratic Bézier segments: each vertex
    becomes a control point, on-curve points are the midpoints between
    consecutive vertices. Returns a list of segments:
    ('line', p0, p1) or ('curve', p0, ctrl, p1)."""
    n = len(pts)
    if n < 3:
        return []
    mids = [((pts[i][0] + pts[(i + 1) % n][0]) / 2.0,
             (pts[i][1] + pts[(i + 1) % n][1]) / 2.0) for i in range(n)]
    segs = []
    for i in range(n):
        p0 = mids[i - 1] if i > 0 else mids[-1]
        ctrl = pts[i]
        p1 = mids[i]
        segs.append(("curve", p0, ctrl, p1))
    return segs


def trace_component(a, comp_id, labels, tol=1.5):
    """Trace one component (by id) -> quadratic segments in pixel coords."""
    mask = (labels == comp_id).astype(np.uint8)
    pts = marching_squares(mask)
    if len(pts) < 8:
        return []
    pts = douglas_peucker(pts, tol)
    return polygon_to_quadratics(pts)


if __name__ == "__main__":
    import sys
    path = sys.argv[1]
    a = load_binary(path)
    print("ink px:", int(a.sum()), "shape:", a.shape)
    e = erode(a, 1)
    labels, n = label_components(e)
    print("components after erosion:", n)
    boxes = sorted(component_boxes(labels, n), key=lambda b: -b["area"])
    for b in boxes[:12]:
        print(f"  id {b['id']}: x {b['x0']}-{b['x1']} y {b['y0']}-{b['y1']} "
              f"w {b['x1']-b['x0']+1} h {b['y1']-b['y0']+1} area {b['area']}")
