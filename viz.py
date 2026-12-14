"""Visualisasi bergaya materi kuliah: node AON (ES/EF/LS/LF), Gantt ES-EF dan LS-LF."""
import io
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle, Wedge

BG = "#404040"
C_ES, C_EF, C_LS, C_LF, C_MID = "#5BBDE4", "#C98A00", "#BFBFBF", "#4CD4B0", "#FFD97D"
RED, BAR, BAR_CRIT = "#E01B1B", "#5DBCE4", "#E8554E"


def _fmt(x):
    x = round(float(x), 2)
    return str(int(x)) if x == int(x) else f"{x:g}"


def fig_png(fig, dpi=150):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor=fig.get_facecolor())
    return buf.getvalue()


# ---------------------------------------------------------------- jaringan AON
def _layout(res):
    """Tata letak berlapis dengan jarak antarsimpul yang cukup untuk label dan slack."""
    preds = res["preds"]
    layer = {}
    for i in res["order"]:
        layer[i] = max((layer[p] for p in preds[i]), default=0) + 1
    nl = max(layer.values())
    succ = {i: [] for i in layer}
    for i in layer:
        for p in preds[i]:
            succ[p].append(i)
    cols = {l: sorted(i for i in layer if layer[i] == l) for l in range(1, nl + 1)}
    y = {}

    def assign(l):
        n = len(cols[l])
        # Jarak 2.35 unit memberi ruang bagi lingkaran berlabel ES/EF/LS/LF dan label Slack.
        for k, i in enumerate(cols[l]):
            y[i] = ((n - 1) / 2 - k) * 2.35

    for l in cols:
        assign(l)
    # Beberapa lintasan barycenter mengurangi garis yang saling bersilangan.
    for _ in range(8):
        for l in range(2, nl + 1):
            cols[l].sort(key=lambda i: (np.mean([y[p] for p in preds[i]]), i))
            assign(l)
        for l in range(nl - 1, 0, -1):
            cols[l].sort(key=lambda i: (np.mean([y[s] for s in succ[i]]) if succ[i] else 0, i))
            assign(l)
    return layer, y, nl


def _smooth(pts, n=16):
    """Catmull-Rom spline melalui titik-titik jalur panah."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for k in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[k - 1], P[k], P[k + 1], P[k + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return out


def _node(ax, cx, cy, r, es, ef, ls, lf, name, dur, crit, fs, mode="full"):
    # Empat kuadran tetap dipertahankan seperti diagram materi; pada mode forward, bagian bawah dikosongkan.
    c_ls = "#555B63" if mode == "forward" else C_LS
    c_lf = "#555B63" if mode == "forward" else C_LF
    for t1, t2, c in [(90, 180, C_ES), (0, 90, C_EF), (180, 270, c_ls), (270, 360, c_lf)]:
        ax.add_patch(Wedge((cx, cy), r, t1, t2, fc=c, ec="white", lw=1.15, zorder=3))
    strip = Rectangle((cx - 0.19 * r, cy - r), 0.38 * r, 2 * r,
                      fc=C_MID, ec="white", lw=0.8, zorder=4)
    ax.add_patch(strip)
    strip.set_clip_path(Circle((cx, cy), r, transform=ax.transData))
    # Pita tengah tipis memisahkan identitas aktivitas dari nilai ES/EF/LS/LF.
    band = Rectangle((cx - 0.74 * r, cy - 0.22 * r), 1.48 * r, 0.44 * r,
                     fc="#FFF4D6", ec="none", alpha=0.98, zorder=5)
    band.set_clip_path(Circle((cx, cy), r, transform=ax.transData))
    ax.add_patch(band)
    ax.add_patch(Circle((cx, cy), r, fill=False, ec=RED if (crit and mode == "full") else "white",
                        lw=3.4 if (crit and mode == "full") else 1.7, zorder=7))
    kw = dict(ha="center", va="center", fontweight="bold", zorder=8,
              bbox=dict(facecolor="none", edgecolor="none", pad=0))
    lbl_fs = max(fs - 2.1, 4.8)
    # Nilai ditempatkan di empat area sudut lengkap dengan label ES, EF, LS, LF.
    ax.text(cx - 0.44*r, cy + 0.69*r, "ES", color="#123044", fontsize=lbl_fs, alpha=0.85, **kw)
    ax.text(cx - 0.44*r, cy + 0.42*r, es, color="#123044", fontsize=fs, **kw)
    ax.text(cx + 0.44*r, cy + 0.69*r, "EF", color="#49320A", fontsize=lbl_fs, alpha=0.85, **kw)
    ax.text(cx + 0.44*r, cy + 0.42*r, ef, color="#49320A", fontsize=fs, **kw)
    if mode == "full":
        ax.text(cx - 0.44*r, cy - 0.40*r, "LS", color="#263238", fontsize=lbl_fs, alpha=0.85, **kw)
        ax.text(cx - 0.44*r, cy - 0.66*r, ls, color="#263238", fontsize=fs, **kw)
        ax.text(cx + 0.44*r, cy - 0.40*r, "LF", color="#075B49", fontsize=lbl_fs, alpha=0.85, **kw)
        ax.text(cx + 0.44*r, cy - 0.66*r, lf, color="#075B49", fontsize=fs, **kw)
    else:
        ax.text(cx - 0.44*r, cy - 0.52*r, "LS\n—", color="#D1D5DB", fontsize=lbl_fs, linespacing=0.95, **kw)
        ax.text(cx + 0.44*r, cy - 0.52*r, "LF\n—", color="#D1D5DB", fontsize=lbl_fs, linespacing=0.95, **kw)
    ax.text(cx, cy, f"{name}\n{dur}", color="#17212B",
            fontsize=max(fs - 0.7, 6), fontweight="bold", linespacing=0.88,
            ha="center", va="center", zorder=9)


def _bezier(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def network_fig(res, title="Jaringan AON", show_slack=True, mode="full"):
    layer, y, nl = _layout(res)
    DX, R = 3.10, 0.72
    pos = {k: (layer[k] * DX, y[k]) for k in layer}
    pos["Start"] = (0, 0)
    crit = res["crit"]
    real = list(res["order"])

    def straight_hits(p, i):
        a, b = np.array(pos[p], float), np.array(pos[i], float)
        ab = b - a
        den = max(float(np.dot(ab, ab)), 1e-9)
        for k in real:
            if k in (p, i) or not (layer[p] < layer[k] < layer[i]):
                continue
            c = np.array(pos[k], float)
            t = max(0, min(1, np.dot(c - a, ab) / den))
            if np.linalg.norm(a + t * ab - c) < R + 0.20:
                return True
        return False

    edges = []
    for i in res["order"]:
        if not res["preds"][i]:
            edges.append(("Start", i))
        for p in res["preds"][i]:
            edges.append((p, i))

    # Hubungan yang melompati kolom atau berpotensi menembus simpul dibuat melengkung.
    arcs = []
    for p, i in edges:
        span = 1 if p == "Start" else layer[i] - layer[p]
        if p != "Start" and span > 1 and straight_hits(p, i):
            side = 1 if (pos[p][1] + pos[i][1]) / 2 >= 0 else -1
            arcs.append((span, p, i, side))
    lane_of = {}
    for side in (1, -1):
        grp = sorted([a for a in arcs if a[3] == side], key=lambda a: (-a[0], a[1], a[2]))
        for k, a in enumerate(grp):
            lane_of[(a[1], a[2])] = k

    ys = [p[1] for p in pos.values()]
    top_nodes, bot_nodes = max(ys) + R + 0.60, min(ys) - R - 0.92
    n_top = sum(1 for a in arcs if a[3] == 1)
    n_bot = sum(1 for a in arcs if a[3] == -1)
    ymax = top_nodes + 0.72 * n_top + 0.75
    ymin = bot_nodes - 0.72 * n_bot - 0.95
    xmax = max(p[0] for p in pos.values()) + R + 0.85
    xmin = -R - 0.85

    fig_w = max(10.5, (xmax - xmin) * 0.92)
    fig_h = max(5.4, (ymax - ymin) * 0.78)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), facecolor=BG)
    ax.set_facecolor(BG)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")

    def arrow(a, b, tight):
        col, lw = ("#D5DCE5", 4.0) if tight else ("#FFFFFF", 1.8)
        ax.annotate("", xy=tuple(b), xytext=tuple(a), zorder=2,
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=lw,
                                    mutation_scale=17 if tight else 14,
                                    shrinkA=0, shrinkB=0,
                                    connectionstyle="arc3,rad=0"))

    for p, i in edges:
        tight = False if mode == "forward" else (
            (i in crit and abs(res["ES"][i]) < eng_eps) if p == "Start" else (
                p in crit and i in crit and abs(res["ES"][i] - res["EF"][p]) < eng_eps))
        col, lw = ("#D5DCE5", 4.0) if tight else ("#FFFFFF", 1.8)
        if (p, i) in lane_of:
            side = next(a[3] for a in arcs if a[1] == p and a[2] == i)
            lane_idx = lane_of[(p, i)]
            lane = top_nodes + 0.72 * lane_idx if side == 1 else bot_nodes - 0.72 * lane_idx
            x0, y0 = pos[p]
            x1, y1 = pos[i]
            # Mulai/akhiri busur bawah sedikit lebih ke samping agar tidak memotong teks Slack.
            P0 = np.array([x0 + (0.28 * R if side == -1 else 0), y0 + side * R * 0.88])
            P3 = np.array([x1 - (0.28 * R if side == -1 else 0), y1 + side * R * 0.88])
            pts = _bezier(P0, np.array([P0[0], lane]), np.array([P3[0], lane]), P3)
            ax.plot(pts[:-1, 0], pts[:-1, 1], color=col, lw=lw, zorder=2,
                    solid_capstyle="round")
            ax.annotate("", xy=tuple(pts[-1]), xytext=tuple(pts[-2]), zorder=2,
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=lw,
                                        mutation_scale=17 if tight else 14))
        else:
            a, b = np.array(pos[p], float), np.array(pos[i], float)
            d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
            arrow(a + d * R * 0.98, b - d * R * 1.02, tight)

    _node(ax, *pos["Start"], R, "0", "0", "0", "0", "Start", "0", False, 7.2, mode=mode)
    for i in res["order"]:
        cx, cy = pos[i]
        _node(ax, cx, cy, R, _fmt(res["ES"][i]), _fmt(res["EF"][i]),
              _fmt(res["LS"][i]), _fmt(res["LF"][i]), i, _fmt(res["dur"][i]),
              i in crit, 7.4, mode=mode)
        if show_slack and mode == "full":
            ax.text(cx, cy - R - 0.24, f"Slack = {_fmt(res['slack'][i])}",
                    color="#F4F6F8", ha="center", va="center", fontsize=7.2, zorder=8)

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_title(title, color="white", fontsize=15, fontweight="bold", pad=18)
    leg = ("Biru: ES (Mulai Awal)   •   Cokelat: EF (Selesai Awal)   •   Tengah: ID aktivitas & durasi   •   Bagian bawah (LS/LF) diisi pada tahap Backward Pass"
           if mode == "forward" else
           "Biru: ES   •   Cokelat: EF   •   Abu-abu: LS   •   Hijau: LF   •   Tengah: ID & durasi   •   Lingkaran merah dan panah tebal: jalur kritis")
    fig.text(0.5, 0.018, leg, color="#E8EDF2", fontsize=8.5, ha="center", va="bottom")
    fig.subplots_adjust(left=0.025, right=0.985, top=0.91, bottom=0.07)
    return fig


eng_eps = 1e-6


# ---------------------------------------------------------------- Gantt chart
def gantt_fig(res, mode="early", unit="hari", title=None):
    """mode 'early' = ES-EF; 'late' = LS-LF. Kolom waktu 1..N seperti pada materi."""
    ids = sorted(res["order"], key=lambda i: (res["ES"][i], i))
    n = len(ids)
    N = int(math.ceil(res["T"] - 1e-9)) + 1
    fig, ax = plt.subplots(figsize=(11.5, 0.42 * n + 1.8), facecolor="white")
    st = res["ES"] if mode == "early" else res["LS"]
    en = res["EF"] if mode == "early" else res["LF"]
    lw_grid = 1.4 if N <= 40 else 0.6
    for k in range(N + 1):
        ax.plot([k, k], [0, n + 1], color="black", lw=lw_grid, zorder=1)
    ax.plot([0, N], [n, n], color="black", lw=2, zorder=1)
    ax.plot([0, N], [0, 0], color="black", lw=2, zorder=1)
    step = 1 if N <= 32 else 2 if N <= 64 else 5
    for k in range(1, N + 1):
        if k % step == 0 or k == 1:
            ax.text(k - 0.5, n + 0.5, str(k), ha="center", va="center", fontsize=9)
    for j, i in enumerate(ids):
        yb = n - 1 - j
        crit = i in res["crit"]
        ax.add_patch(Rectangle((st[i], yb + 0.15), en[i] - st[i], 0.7, fc=BAR_CRIT if crit else BAR,
                               ec="black", lw=0.8, zorder=3))
        ax.text(-0.25, yb + 0.5, f"{i}  {res['names'][i]}", ha="right", va="center", fontsize=9)
    ax.set_xlim(0, N)
    ax.set_ylim(0, n + 1)
    ax.axis("off")
    ttl = title or ("Gantt Chart ES-EF (jadwal paling awal)" if mode == "early" else "Gantt Chart LS-LF (jadwal paling lambat)")
    ax.set_title(ttl, fontsize=12, pad=6, loc="left")
    ax.text(N, -0.45, f"Skala waktu: {unit}   |   Merah: aktivitas kritis   Biru: non-kritis", ha="right",
            va="center", fontsize=8, color="#444")
    fig.subplots_adjust(left=0.30, right=0.99, top=0.93, bottom=0.06)
    return fig
