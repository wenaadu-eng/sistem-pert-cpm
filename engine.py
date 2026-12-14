"""Mesin perhitungan CPM, PERT, validasi, dan simulasi (tanpa dependensi UI)."""
import math
from collections import defaultdict, deque

EPS = 1e-6


class ValidationError(ValueError):
    pass


def _num(x):
    x = round(float(x), 6)
    return int(x) if x == int(x) else x


def successors(acts):
    succ = defaultdict(list)
    for a in acts:
        succ.setdefault(a["id"], [])
        for p in a["predecessors"]:
            succ[p].append(a["id"])
    return succ


def topo_order(acts):
    """Urutan topologis (Kahn). Melempar ValidationError jika ada siklus."""
    succ = successors(acts)
    indeg = {a["id"]: len(a["predecessors"]) for a in acts}
    q = deque(sorted(i for i, d in indeg.items() if d == 0))
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in sorted(succ[u]):
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    if len(order) != len(acts):
        sisa = sorted(i for i in indeg if i not in order)
        raise ValidationError("Terdapat hubungan siklus pada aktivitas: " + ", ".join(sisa))
    return order


def validate_activities(acts):
    """Mengembalikan daftar pesan error (kosong jika valid)."""
    errors, ids = [], [a["id"] for a in acts]
    if not acts:
        return ["Belum ada aktivitas."]
    for i in set(ids):
        if ids.count(i) > 1:
            errors.append(f"ID '{i}' duplikat.")
    for a in acts:
        i = a["id"]
        if not str(i).strip():
            errors.append("ID aktivitas tidak boleh kosong.")
        if a["duration"] < 0:
            errors.append(f"{i}: durasi CPM tidak boleh negatif.")
        if min(a["a"], a["m"], a["b"]) < 0:
            errors.append(f"{i}: estimasi a, m, b tidak boleh negatif.")
        if not (a["a"] <= a["m"] <= a["b"]):
            errors.append(f"{i}: harus berlaku a <= m <= b.")
        for p in a["predecessors"]:
            if p == i:
                errors.append(f"{i}: tidak boleh menjadi predecessor dirinya sendiri.")
            elif p not in ids:
                errors.append(f"{i}: predecessor '{p}' tidak ditemukan.")
    if not errors:
        try:
            topo_order(acts)
        except ValidationError as e:
            errors.append(str(e))
    return errors


def _core(acts, dur, min_start=None):
    order = topo_order(acts)
    by = {a["id"]: a for a in acts}
    succ = successors(acts)
    min_start = min_start or {}
    ES, EF, LS, LF = {}, {}, {}, {}
    for i in order:
        pred_ef = max((EF[p] for p in by[i]["predecessors"]), default=0)
        ES[i] = max(pred_ef, float(min_start.get(i, 0)))
        EF[i] = ES[i] + dur[i]
    T = max(EF.values())
    for i in reversed(order):
        LF[i] = min((LS[s] for s in succ[i]), default=T)
        LS[i] = LF[i] - dur[i]
    slack = {i: LS[i] - ES[i] for i in order}
    crit = {i for i in order if abs(slack[i]) < EPS}
    # semua jalur kritis (termasuk bila ada penundaan waktu mulai yang memutus ikatan ES == EF predecessor)
    starts = sorted(
        i for i in crit
        if not any(p in crit and abs(ES[i] - EF[p]) < EPS for p in by[i]["predecessors"])
    )
    paths = []

    def dfs(u, path):
        nxt = [v for v in sorted(succ[u]) if v in crit and abs(ES[v] - EF[u]) < EPS]
        if not succ[u]:
            paths.append(path)
        for v in nxt:
            dfs(v, path + [v])

    for s in starts:
        dfs(s, [s])
    return dict(order=order, ES=ES, EF=EF, LS=LS, LF=LF, slack=slack,
                T=T, crit=crit, paths=paths, dur=dur,
                names={a["id"]: a["name"] for a in acts},
                preds={a["id"]: a["predecessors"] for a in acts})


def cpm(acts, min_start=None):
    """CPM dengan durasi tetap (field 'duration') dan opsional batas waktu mulai minimum."""
    r = _core(acts, {a["id"]: a["duration"] for a in acts}, min_start=min_start)
    rows = []
    for i in r["order"]:
        rows.append({"ID": i, "Aktivitas": r["names"][i],
                     "Predecessor": ", ".join(r["preds"][i]) or "-",
                     "Durasi": _num(r["dur"][i]), "ES": _num(r["ES"][i]), "EF": _num(r["EF"][i]),
                     "LS": _num(r["LS"][i]), "LF": _num(r["LF"][i]),
                     "Slack": _num(r["slack"][i]),
                     "Kritis": "Ya" if i in r["crit"] else "Tidak"})
    r["rows"] = rows
    r["project_duration"] = _num(r["T"])
    r["path_info"] = [{"Jalur": " → ".join(p), "Durasi": _num(sum(r["dur"][x] for x in p))}
                      for p in r["paths"]]
    return r


def norm_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def pert(acts, target, min_start=None):
    """PERT: TE=(a+4m+b)/6, var=((b-a)/6)^2; jalur kritis berdasar TE."""
    te = {a["id"]: (a["a"] + 4 * a["m"] + a["b"]) / 6 for a in acts}
    var = {a["id"]: ((a["b"] - a["a"]) / 6) ** 2 for a in acts}
    r = _core(acts, te, min_start=min_start)
    # bila ada lebih dari satu jalur kritis, pakai yang varians totalnya terbesar (konservatif)
    path_vars = [(sum(var[x] for x in p), p) for p in r["paths"]]
    pvar, main_path = max(path_vars, key=lambda t: (t[0], t[1]))
    sd = math.sqrt(pvar)
    TEp = r["T"]
    if sd > 0:
        z = (target - TEp) / sd
        prob = norm_cdf(z)
    else:
        z = None
        prob = 1.0 if target >= TEp - EPS else 0.0
    by = {a["id"]: a for a in acts}
    rows = []
    for i in r["order"]:
        rows.append({"ID": i, "Aktivitas": r["names"][i], "a": by[i]["a"], "m": by[i]["m"],
                     "b": by[i]["b"], "TE": round(te[i], 4), "Varians": round(var[i], 4),
                     "Std Dev": round(math.sqrt(var[i]), 4),
                     "ES": round(r["ES"][i], 4), "EF": round(r["EF"][i], 4),
                     "LS": round(r["LS"][i], 4), "LF": round(r["LF"][i], 4),
                     "Slack": round(r["slack"][i], 4),
                     "Kritis PERT": "Ya" if i in r["crit"] else "Tidak"})
    return dict(rows=rows, te=te, var=var, core=r, TEp=TEp, project_var=pvar,
                project_sd=sd, z=z, prob=prob, target=target, main_path=main_path,
                paths=r["paths"],
                path_info=[{"Jalur": " → ".join(p), "TE Jalur": round(sum(te[x] for x in p), 4),
                            "Varians": round(sum(var[x] for x in p), 4)} for p in r["paths"]])


def apply_changes(acts, changes):
    """changes: {id: {'duration':..,'a':..,'m':..,'b':..}} -> salinan aktivitas baru."""
    new = []
    for a in acts:
        b = dict(a)
        b["predecessors"] = list(a["predecessors"])
        b.update(changes.get(a["id"], {}))
        new.append(b)
    return new


def compare(base, new):
    """Perbandingan dua hasil CPM (dict dari cpm())."""
    br = {r["ID"]: r for r in base["rows"]}
    nr = {r["ID"]: r for r in new["rows"]}
    detail = []
    for i in br:
        b, n = br[i], nr[i]
        detail.append({"ID": i, "Aktivitas": b["Aktivitas"],
                       "Durasi lama": b["Durasi"], "Durasi baru": n["Durasi"],
                       "ES lama": b["ES"], "ES baru": n["ES"],
                       "EF lama": b["EF"], "EF baru": n["EF"],
                       "Slack lama": b["Slack"], "Slack baru": n["Slack"],
                       "Δ Start": _num(n["ES"] - b["ES"]), "Δ Finish": _num(n["EF"] - b["EF"]),
                       "Δ Slack": _num(n["Slack"] - b["Slack"]),
                       "Status lama": "Kritis" if b["Kritis"] == "Ya" else "Non-kritis",
                       "Status baru": "Kritis" if n["Kritis"] == "Ya" else "Non-kritis"})
    bc, nc = base["crit"], new["crit"]
    summary = {
        "Durasi proyek": (base["project_duration"], new["project_duration"]),
        "Selisih durasi": _num(new["T"] - base["T"]),
        "Jumlah aktivitas kritis": (len(bc), len(nc)),
        "Jalur kritis lama": [" → ".join(p) for p in base["paths"]],
        "Jalur kritis baru": [" → ".join(p) for p in new["paths"]],
        "Menjadi kritis": sorted(nc - bc),
        "Tidak lagi kritis": sorted(bc - nc),
        "Jalur kritis berubah": sorted(map(tuple, base["paths"])) != sorted(map(tuple, new["paths"])),
        "Aktivitas berubah jadwal": [d["ID"] for d in detail if d["Δ Start"] or d["Δ Finish"]],
    }
    return summary, detail


def narrative(summary, changed):
    """Narasi analisis otomatis dari hasil perbandingan."""
    d = summary["Selisih durasi"]
    lines = []
    ids = ", ".join(changed)
    if d > 0:
        lines.append(f"Perubahan pada {ids} memperpanjang proyek {d} satuan waktu "
                     f"({summary['Durasi proyek'][0]} → {summary['Durasi proyek'][1]}).")
    elif d < 0:
        lines.append(f"Perubahan pada {ids} mempercepat proyek {abs(d)} satuan waktu "
                     f"({summary['Durasi proyek'][0]} → {summary['Durasi proyek'][1]}).")
    else:
        lines.append(f"Perubahan pada {ids} tidak mengubah durasi proyek "
                     f"({summary['Durasi proyek'][0]}).")
    if summary["Menjadi kritis"]:
        lines.append("Aktivitas yang menjadi kritis: " + ", ".join(summary["Menjadi kritis"]) + ".")
    if summary["Tidak lagi kritis"]:
        lines.append("Aktivitas yang tidak lagi kritis: " + ", ".join(summary["Tidak lagi kritis"]) + ".")
    if summary["Jalur kritis berubah"]:
        lines.append("Jalur kritis berubah menjadi: " + "; ".join(summary["Jalur kritis baru"]) + ".")
    else:
        lines.append("Jalur kritis tidak berubah.")
    return lines


def simulation_discussion(base, new, summary, detail, changes=None, min_start=None, unit="hari"):
    """Pembahasan analisis: apakah jadwal berubah/tetap dan mengapa demikian."""
    changes = changes or {}
    min_start = min_start or {}
    br = {r["ID"]: r for r in base["rows"]}
    nr = {r["ID"]: r for r in new["rows"]}
    d_proj = summary["Selisih durasi"]
    t_old, t_new = summary["Durasi proyek"]
    shifted = [d["ID"] for d in detail if d["Δ Start"] or d["Δ Finish"]]

    out = []
    # Jelaskan dampak pada aktivitas penerus & waktu berakhir proyek
    if d_proj > 0:
        out.append(f"Waktu berakhir proyek bergeser mundur {d_proj} {unit} ({t_old} → {t_new} {unit}), "
                   f"dan memengaruhi jadwal {len(shifted)} aktivitas ({', '.join(shifted)}).")
    elif d_proj < 0:
        out.append(f"Waktu berakhir proyek maju (lebih cepat) {abs(d_proj)} {unit} ({t_old} → {t_new} {unit}), "
                   f"dengan perubahan jadwal pada aktivitas: {', '.join(shifted)}.")
    else:
        if shifted:
            out.append(f"Meskipun waktu mulai/selesai aktivitas {', '.join(shifted)} bergeser, "
                       f"waktu berakhir proyek TETAP pada {t_old} {unit}.")
        else:
            out.append(f"Waktu berakhir proyek TETAP pada {t_old} {unit}.")

    # Jelaskan penyebabnya per aktivitas yang diubah/diundur
    touched = sorted(set(changes) | set(min_start))
    for i in touched:
        b, n = br[i], nr[i]
        was_crit = b["Kritis"] == "Ya"
        sl_old = b["Slack"]
        sl_new = n["Slack"]
        delay_start = _num(n["ES"] - b["ES"]) if i in min_start else 0
        ddur = _num(n["Durasi"] - b["Durasi"])

        bagian = []
        if i in min_start and delay_start > 0:
            bagian.append(f"waktu mulai diundur {delay_start} {unit} (ES {b['ES']} → {n['ES']}, durasi tetap {n['Durasi']} {unit})")
        if i in changes and ddur != 0:
            arah = f"diperpanjang {ddur}" if ddur > 0 else f"dipercepat {abs(ddur)}"
            bagian.append(f"durasi {arah} {unit} ({b['Durasi']} → {n['Durasi']} {unit})")
        aksi = " dan ".join(bagian) if bagian else "diubah"

        if was_crit:
            if d_proj > 0:
                out.append(f"Aktivitas {i} merupakan jalur kritis awal (Slack = 0). Karena {aksi} tanpa adanya kelonggaran waktu, "
                           f"keterlambatan pada {i} langsung mendorong aktivitas penerusnya dan menggeser waktu selesai proyek menjadi {t_new} {unit}.")
            elif d_proj < 0:
                note_cap = ""
                if summary["Menjadi kritis"]:
                    note_cap = (f" Penurunan proyek lebih kecil dari pengurangan durasi karena jalur paralel "
                                f"({', '.join(summary['Menjadi kritis'])}) ikut menjadi kritis dan menahan percepatan lebih lanjut.")
                out.append(f"Aktivitas {i} merupakan jalur kritis awal (Slack = 0). Saat {aksi}, durasi total proyek berkurang "
                           f"menjadi {t_new} {unit}.{note_cap}")
            else:
                out.append(f"Aktivitas {i} merupakan jalur kritis awal (Slack = 0), namun karena masih terdapat jalur kritis paralel "
                           f"lain berdurasi {t_old} {unit}, perubahan pada {i} ({aksi}) tidak menurunkan durasi total proyek.")
        else:
            total_push = delay_start + max(0, ddur)
            if d_proj > 0:
                out.append(f"Aktivitas {i} awalnya bukan jalur kritis (Slack awal = {sl_old} {unit}). Karena {aksi} "
                           f"melebihi batas slack-nya ({total_push} > {sl_old} {unit}), EF baru ({n['EF']}) melampaui LF awal ({b['LF']}) "
                           f"sehingga mendorong penerus mundur dan menambah durasi proyek sebesar {d_proj} {unit}.")
            elif ddur < 0:
                out.append(f"Aktivitas {i} bukan jalur kritis (Slack awal = {sl_old} {unit}). Percepatan pada aktivitas non-kritis "
                           f"tidak mengubah durasi proyek (tetap {t_old} {unit}) karena waktu penyelesaian ditentukan oleh jalur kritis lain; "
                           f"slack {i} hanya bertambah menjadi {sl_new} {unit}.")
            else:
                out.append(f"Aktivitas {i} bukan jalur kritis dan memiliki kelonggaran waktu (Slack awal = {sl_old} {unit}). "
                           f"Karena {aksi} masih berada dalam batas slack ({total_push} ≤ {sl_old} {unit}), EF baru ({n['EF']}) tidak melampaui "
                           f"LF awal ({b['LF']}). Akibatnya waktu selesai penerus dan durasi proyek TETAP {t_old} {unit}, "
                           f"sementara sisa slack {i} berkurang menjadi {sl_new} {unit}.")
    return out


def conclusions_and_recommendations(proj, cpm_r, pert_r, scenarios=None):
    """Hasilkan kesimpulan dan rekomendasi langsung dari hasil analisis aktif."""
    unit = proj["unit"]
    paths = "; ".join(p["Jalur"] for p in cpm_r["path_info"])
    prob_pct = pert_r["prob"] * 100
    status_target = "tinggi" if prob_pct >= 85 else "sedang" if prob_pct >= 50 else "rendah"

    kesimpulan = [
        f"Durasi total proyek '{proj['name']}' berdasarkan metode CPM adalah {cpm_r['project_duration']} {unit} "
        f"dengan {len(cpm_r['crit'])} aktivitas kritis pada jalur: {paths}.",
        f"Berdasarkan PERT, expected duration proyek (TEp) = {pert_r['TEp']:.2f} {unit} "
        f"(varians = {pert_r['project_var']:.4f}, SD = {pert_r['project_sd']:.4f}) dengan peluang selesai "
        f"<= target {pert_r['target']} {unit} sebesar {prob_pct:.2f}% (kategori {status_target}).",
    ]
    if sorted(map(tuple, pert_r["paths"])) != sorted(map(tuple, cpm_r["paths"])):
        pert_paths = "; ".join(p["Jalur"] for p in pert_r["path_info"])
        kesimpulan.append(f"Jalur kritis PERT ({pert_paths}) berbeda dengan jalur kritis CPM karena PERT "
                          f"menggunakan nilai harapan (TE), bukan durasi tetap.")
    if scenarios:
        for s in scenarios:
            d = s["summary"]["Selisih durasi"]
            efek = f"bertambah {d}" if d > 0 else f"berkurang {abs(d)}" if d < 0 else "tetap"
            kesimpulan.append(f"Simulasi '{s['name']}' ({s['desc']}): durasi proyek {efek} {unit} "
                              f"({s['summary']['Durasi proyek'][0]} -> {s['summary']['Durasi proyek'][1]} {unit}).")

    rekomendasi = [
        f"Prioritaskan pengawasan ketat pada aktivitas kritis ({', '.join(sorted(cpm_r['crit']))}) karena "
        f"keterlambatan sekecil apa pun akan langsung menunda penyelesaian proyek.",
    ]
    near_crit = [r for r in cpm_r["rows"] if r["Kritis"] == "Tidak" and 0 < r["Slack"] <= 2]
    if near_crit:
        nm = ", ".join(f"{r['ID']} (slack {r['Slack']} {unit})" for r in near_crit)
        rekomendasi.append(f"Pantau aktivitas non-kritis dengan slack kecil ({nm}) agar tidak bergeser menjadi jalur kritis baru.")
    if prob_pct < 85:
        rekomendasi.append(f"Karena peluang memenuhi target {pert_r['target']} {unit} masih {prob_pct:.1f}% (< 85%), "
                           f"pertimbangkan percepatan (crashing) pada aktivitas kritis yang memiliki varians besar atau "
                           f"peninjauan ulang target waktu.")
    else:
        rekomendasi.append(f"Target waktu {pert_r['target']} {unit} memiliki peluang ketercapaian tinggi ({prob_pct:.1f}%); "
                           f"pertahankan alokasi sumber daya sesuai jadwal awal.")
    if scenarios:
        best = min(scenarios, key=lambda s: s["summary"]["Durasi proyek"][1])
        if best["summary"]["Selisih durasi"] < 0:
            rekomendasi.append(f"Skenario '{best['name']}' efektif mempercepat proyek menjadi "
                               f"{best['summary']['Durasi proyek'][1]} {unit} dan dapat dijadikan opsi mitigasi keterlambatan.")
    return kesimpulan, rekomendasi
