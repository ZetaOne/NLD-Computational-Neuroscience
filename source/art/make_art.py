"""make_art.py -- the cover motifs and stage backdrops of the books, computed from each book's model.

    .venv/bin/python art/make_art.py

Writes art/out/<slug>.json (cover line art: normalised SVG paths) and site/art/<slug>-stage.jpg
(a painterly phase portrait for the book's stage).
"""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image, ImageFilter, ImageEnhance

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
STAGE = HERE.parent / "site" / "art"
OUT.mkdir(exist_ok=True)
STAGE.mkdir(parents=True, exist_ok=True)


def rk4(f, x, dt, n, every=1):
    """Fixed-step RK4 for an array of states x (shape (2, ...)); returns samples every `every` steps."""
    out = [x.copy()]
    for k in range(n):
        k1 = f(x); k2 = f(x + .5 * dt * k1); k3 = f(x + .5 * dt * k2); k4 = f(x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if (k + 1) % every == 0:
            out.append(x.copy())
    return np.array(out)


def period(f, x0, dt, settle, n):
    """Settle onto the cycle, then return (T, one period of samples) from upward crossings of mean(x)."""
    x = rk4(f, np.array(x0, float), dt, settle)[-1]
    tr = rk4(f, x, dt, n)
    v = tr[:, 0]; m = v.mean()
    up = np.where((v[:-1] < m) & (v[1:] >= m))[0]
    i0, i1 = up[1], up[2]
    return (i1 - i0) * dt, tr[i0:i1 + 1]


def paths_from_contour(cs_paths, keep=None, minlen=4):
    out = []
    for p in cs_paths:
        if keep is not None:
            ok = keep(p)
            # split where keep is False
            cur = []
            for pt, k in zip(p, ok):
                if k:
                    cur.append(pt)
                elif len(cur) >= minlen:
                    out.append(np.array(cur)); cur = []
                else:
                    cur = []
            if len(cur) >= minlen:
                out.append(np.array(cur))
        elif len(p) >= minlen:
            out.append(p)
    return out


def smooth(p, k=7):
    if len(p) <= k: return p
    w = np.ones(k) / k
    q = np.c_[np.convolve(p[:, 0], w, "valid"), np.convolve(p[:, 1], w, "valid")]
    return np.r_[p[:1], q, p[-1:]]


def contour_paths(X, Y, Z, level):
    fig = plt.figure()
    cs = plt.contour(X, Y, Z, [level])
    segs = [s for s in cs.allsegs[0] if len(s)]
    plt.close(fig)
    return segs


def to_svg(paths, box, w=1000, h=1000, step=1):
    """Paths in model coordinates -> SVG path strings in a w x h viewBox (y up)."""
    (x0, x1), (y0, y1) = box
    res = []
    for p in paths:
        p = p[::step] if len(p) > 3 * step else p
        X = (p[:, 0] - x0) / (x1 - x0) * w
        Y = (1 - (p[:, 1] - y0) / (y1 - y0)) * h
        d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in zip(X, Y))
        res.append(d)
    return res


def painterly(rgb, seed):
    """Make a smooth rendered field look like a dark, brushed painting."""
    rng = np.random.default_rng(seed)
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    a = np.asarray(im).astype(float) / 255
    h, w = a.shape[:2]
    # brush texture: anisotropic noise smeared along random strokes
    n = rng.normal(0, 1, (h // 4, w // 4))
    n = np.asarray(Image.fromarray(((n - n.min()) / np.ptp(n) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
                   .filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255 - .5
    a = np.clip(a * (1 + .14 * n[..., None]), 0, 1)
    im = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))
    im = ImageEnhance.Color(im).enhance(.85)
    # vignette
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    v = np.clip(1.15 - .45 * r ** 2, .45, 1)
    a = np.asarray(im).astype(float) / 255 * v[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def overlay(bg, box, layers, path):
    W, H = bg.size
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.imshow(np.asarray(bg), extent=(*box[0], *box[1]), aspect="auto", origin="upper")
    for curves, kw in layers:
        for p in curves:
            ax.plot(p[:, 0], p[:, 1], solid_capstyle="round", **kw)
    ax.set_xlim(*box[0]); ax.set_ylim(*box[1])
    fig.savefig(path, dpi=100, pil_kwargs={"quality": 84, "optimize": True, "progressive": True})
    plt.close(fig)


def equalise(Z):
    r = Z.ravel().argsort().argsort().reshape(Z.shape)
    return r / r.max()


# =============================================================================
# Isochrons: Where Phase Lives -- FitzHugh-Nagumo, asymptotic phase on a grid
def isochrons():
    a, b, eps, I = .7, .8, .08, .5
    f = lambda x: np.array([x[0] - x[0] ** 3 / 3 - x[1] + I, eps * (x[0] + a - b * x[1])])
    dt = .05
    T, cyc = period(f, [1., 1.], dt, 4000, 4000)
    box = ((-2.6, 2.6), (-1.0, 2.4))
    nx, ny = 520, 340
    xs, ys = np.linspace(*box[0], nx), np.linspace(*box[1], ny)
    X, Y = np.meshgrid(xs, ys)
    K = 10                                   # periods to converge
    nT = int(round(K * T / dt))
    x = np.array([X.ravel(), Y.ravel()])
    for _ in range(nT):
        k1 = f(x); k2 = f(x + .5 * dt * k1); k3 = f(x + .5 * dt * k2); k4 = f(x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    # phase of the end point: nearest point of the reference cycle (scaled so v and w count alike)
    sc = np.array([1., 2.])[:, None]
    C = cyc.T * sc
    d = ((x * sc)[:, :, None] - C[:, None, :]) ** 2
    j = d.sum(0).argmin(1)
    th = ((j * dt - nT * dt) / T) % 1.0
    TH = th.reshape(ny, nx)
    # the unstable focus (phaseless point): mark the slowly converging region
    dist = np.sqrt(d.sum(0).min(1)).reshape(ny, nx)
    # isochron curves
    iso = []
    good = dist < .05
    # rotate the circle so the largest gap in phase sits at the cut, then take quantiles
    ths = np.sort(TH[good]); gaps = np.diff(np.r_[ths, ths[0] + 1]); cut = ths[gaps.argmax()] + gaps.max() / 2
    rel = (TH[good] - cut) % 1
    levels = (np.quantile(rel, (np.arange(28) + .5) / 28) + cut) % 1
    for c in levels:
        s = np.sin(2 * np.pi * (TH - c)); co = np.cos(2 * np.pi * (TH - c))
        segs = contour_paths(X, Y, s, 0)
        def keep(p):
            ii = np.clip(((p[:, 0] - box[0][0]) / (box[0][1] - box[0][0]) * (nx - 1)).round().astype(int), 0, nx - 1)
            jj = np.clip(((p[:, 1] - box[1][0]) / (box[1][1] - box[1][0]) * (ny - 1)).round().astype(int), 0, ny - 1)
            return (co[jj, ii] > .3) & (dist[jj, ii] < .05)
        iso += [smooth(q) for q in paths_from_contour(segs, keep, minlen=8)]
    motif = {"box": box, "cycle": to_svg([cyc], box)[0] + " Z", "lines": to_svg(iso, box, step=2)}
    json.dump(motif, open(OUT / "isochrons.json", "w"))
    # stage backdrop: phase in a cyclic palette, painted
    cmap = LinearSegmentedColormap.from_list("dusk", ["#1b2433", "#3d4f6b", "#8a7a9c", "#d8b08a", "#e8d5b0",
                                                     "#8fa59a", "#3b5a5c", "#1b2433"])
    W, H = 1920, 1200
    rel_all = (TH - cut) % 1
    EQ = np.interp(rel_all, np.sort(rel), np.linspace(0, 1, rel.size))
    rgb = cmap(np.asarray(Image.fromarray((EQ * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC))[::-1] / 255)[..., :3]
    bg = painterly(rgb, 1)
    overlay(bg, box, [(iso, dict(color="#f6ead0", lw=1.1, alpha=.55)), ([cyc], dict(color="#fff6e2", lw=3, alpha=.9))],
            STAGE / "isochrons-stage.jpg")
    print(f"isochrons: T = {T:.2f}, {len(iso)} isochron pieces")


# =============================================================================
# Wilson-Cowan: Populations of Neurons -- the 1972 Fig. 11 oscillator
def wilson_cowan():
    c1, c2, c3, c4, ae, the, ai, thi, P, Q = 16, 12, 15, 3, 1.3, 4, 2, 3.7, 1.25, 0
    S = lambda x, a, th: 1 / (1 + np.exp(-a * (x - th))) - 1 / (1 + np.exp(a * th))
    ke, ki = 1 - 1 / (1 + np.exp(ae * the)), 1 - 1 / (1 + np.exp(ai * thi))
    f = lambda x: np.array([-x[0] + (ke - x[0]) * S(c1 * x[0] - c2 * x[1] + P, ae, the),
                            -x[1] + (ki - x[1]) * S(c3 * x[0] - c4 * x[1] + Q, ai, thi)])
    dt = .02
    T, cyc = period(f, [.1, .05], dt, 6000, 3000)
    box = ((-.04, .5), (-.03, .44))
    xs, ys = np.linspace(*box[0], 420), np.linspace(*box[1], 380)
    X, Y = np.meshgrid(xs, ys)
    U, V = f(np.array([X, Y]))
    ncl_e = contour_paths(X, Y, U, 0); ncl_i = contour_paths(X, Y, V, 0)
    # trajectories winding onto the cycle, from inside and outside
    starts = [(.18, .12), (.2, .16), (.02, .02), (.45, .05), (.05, .4), (.45, .4), (.3, .02), (.0, .2)]
    trajs = []
    for s in starts:
        tr = rk4(f, np.array(s, float), dt, 2500)
        trajs.append(tr[:, :])
    motif = {"box": box, "cycle": to_svg([cyc], box)[0] + " Z", "lines": to_svg(trajs, box, step=3),
             "nullclines": to_svg(ncl_e + ncl_i, box, step=2)}
    json.dump(motif, open(OUT / "wilson-cowan.json", "w"))
    # stage backdrop: streamlines over speed, painted
    W, H = 1920, 1200
    cmap = LinearSegmentedColormap.from_list("ember", ["#141a14", "#2e3a27", "#5d5a35", "#a8743f", "#e2a65c", "#f1d9a6"])
    EQ = equalise(np.log10(np.hypot(U, V) + 1e-6))
    rgb = cmap(np.asarray(Image.fromarray((EQ * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC))[::-1] / 255)[..., :3]
    bg = painterly(rgb, 2)
    # brush strokes: short flow lines from a jittered grid of starts
    rng = np.random.default_rng(7)
    g = np.array(np.meshgrid(np.linspace(*box[0], 34), np.linspace(*box[1], 26))).reshape(2, -1)
    g = g + rng.normal(0, .004, g.shape)
    tr = rk4(f, g, .01, 60, every=2)            # (steps, 2, n)
    lines = [tr[:, :, k] for k in range(tr.shape[2])]
    overlay(bg, box, [(lines, dict(color="#f6e7c4", lw=.8, alpha=.45)), (ncl_e + ncl_i, dict(color="#cfdcb4", lw=1.6, alpha=.6)),
                      ([cyc], dict(color="#fff2d6", lw=3.2, alpha=.92))], STAGE / "wilson-cowan-stage.jpg")
    print(f"wilson-cowan: T = {T:.2f}")


# =============================================================================
# Statistical-Mechanics-of-Neurons -- Landau free energies through the critical point; 2D Ising at T_c
def statmech():
    # cover: f(m) = r/2 m^2 + m^4/4 for r from above to below the critical point, stacked like a ridge plot
    m = np.linspace(-1.6, 1.6, 400)
    rs = np.linspace(1.2, -1.6, 15)
    curves = []
    for k, rr in enumerate(rs):
        f = rr / 2 * m ** 2 + m ** 4 / 4
        keep = f <= 1.1                      # end each curve where it leaves the frame (no flat clipping)
        curves.append(np.c_[m[keep], f[keep] * 1.15 + k * .4])
    box = ((-1.75, 1.75), (-1.0, 7.4))
    # the order parameter: minima of f, m* = +-sqrt(-r) below T_c
    motif = {"box": box, "cycle": "", "lines": to_svg(curves, box, step=2)}
    json.dump(motif, open(OUT / "statmech.json", "w"))
    # stage: a 2D Ising lattice at the critical temperature (checkerboard Metropolis)
    rng = np.random.default_rng(3)
    ny, nx = 300, 480
    sp = rng.choice([-1, 1], (ny, nx)).astype(np.int8)
    beta = 1 / 2.269185
    yy, xx = np.mgrid[0:ny, 0:nx]
    masks = [((yy + xx) % 2 == c) for c in (0, 1)]
    for sweep in range(2500):
        for mk in masks:
            nb = np.roll(sp, 1, 0) + np.roll(sp, -1, 0) + np.roll(sp, 1, 1) + np.roll(sp, -1, 1)
            dE = 2 * sp * nb
            flip = mk & (rng.random((ny, nx)) < np.exp(-beta * np.clip(dE, 0, None)))
            sp[flip] *= -1
    W, H = 1920, 1200
    field = np.asarray(Image.fromarray(((sp + 1) * 127.5).astype(np.uint8)).resize((W, H), Image.BICUBIC)
                       .filter(ImageFilter.GaussianBlur(14))).astype(float) / 255
    cmap = LinearSegmentedColormap.from_list("slate", ["#121119", "#25233a", "#4a3d5c", "#865f66", "#c08d6e", "#e6c79c"])
    bg = painterly(cmap(.12 + .62 * field)[..., :3], 3)
    gx, gy = np.linspace(*((0, 1)), W), np.linspace(0, 1, H)
    walls = contour_paths(*np.meshgrid(gx, gy), field[::-1], .5)
    overlay(bg, ((0, 1), (0, 1)), [([smooth(w, 9) for w in walls if len(w) > 60], dict(color="#f3dfbd", lw=1, alpha=.55))],
            STAGE / "statmech-stage.jpg")
    print(f"statmech: |m| = {abs(sp.mean()):.3f}")


if __name__ == "__main__":
    import sys
    if "statmech" in sys.argv[1:]:
        statmech(); raise SystemExit
    wilson_cowan()
    isochrons()
    statmech()
