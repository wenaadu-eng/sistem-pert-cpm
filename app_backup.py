"""Sistem Manajemen Proyek berbasis CPM, PERT, dan Gantt Chart (Streamlit)."""
import json
import os
from datetime import date, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import engine as eng
import report

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
RED, BLUE, GREY = "#d62728", "#1f77b4", "#c7c7c7"
MENU = ["Dashboard", "Manajemen Proyek", "Data Aktivitas", "Analisis CPM", "Analisis PERT",
        "Jaringan Proyek", "Gantt Chart", "Simulasi", "Laporan"]

st.set_page_config(page_title="Manajemen Proyek PERT-CPM", layout="wide")


# ---------------------------------------------------------------- state & util
def load_json(path_or_file):
    d = json.load(path_or_file) if hasattr(path_or_file, "read") else json.load(open(path_or_file, encoding="utf-8"))
    st.session_state.project = d["project"]
    st.session_state.activities = d["activities"]
    st.session_state.scenarios = []


if "project" not in st.session_state:
    load_json(os.path.join(DATA_DIR, "sample_project.json"))


def target_units(p):
    days = (date.fromisoformat(p["target_date"]) - date.fromisoformat(p["start_date"])).days
    return days if p["unit"] == "hari" else round(days / 7, 4)


def to_date(p, t):
    step = 1 if p["unit"] == "hari" else 7
    return (date.fromisoformat(p["start_date"]) + timedelta(days=float(t) * step)).isoformat()


@st.cache_data(show_spinner=False)
def run_cpm(acts_json):
    return eng.cpm(json.loads(acts_json))


@st.cache_data(show_spinner=False)
def run_pert(acts_json, target):
    return eng.pert(json.loads(acts_json), target)


def current():
    """Hasil analisis yang sedang berlaku (dihitung ulang otomatis dari data)."""
    acts = st.session_state.activities
    errs = eng.validate_activities(acts)
    if errs:
        return None, None, errs
    key = json.dumps(acts, sort_keys=True)
    return run_cpm(key), run_pert(key, target_units(st.session_state.project)), []


# ---------------------------------------------------------------- visualisasi
def gantt_fig(rows, unit, title):
    rows = sorted(rows, key=lambda r: (r["ES"], r["ID"]))
    labels = [f"{r['ID']} - {r['Aktivitas']}" for r in rows]
    fig = go.Figure()
    for crit, color, nm in [(True, RED, "Kritis"), (False, BLUE, "Non-kritis")]:
        sel = [(l, r) for l, r in zip(labels, rows) if (r["Kritis"] == "Ya") == crit]
        fig.add_trace(go.Bar(
            y=[l for l, _ in sel], x=[r["Durasi"] for _, r in sel], base=[r["ES"] for _, r in sel],
            orientation="h", name=nm, marker_color=color,
            text=[f"{r['Durasi']}" for _, r in sel], textposition="inside",
            hovertext=[f"{r['ID']}: mulai {r['ES']}, selesai {r['EF']}, durasi {r['Durasi']}, slack {r['Slack']}"
                       for _, r in sel], hoverinfo="text"))
    sl = [(l, r) for l, r in zip(labels, rows) if r["Slack"] > 0]
    fig.add_trace(go.Bar(y=[l for l, _ in sl], x=[r["Slack"] for _, r in sl], base=[r["EF"] for _, r in sl],
                         orientation="h", name="Slack", marker_color=GREY, opacity=0.5,
                         hovertext=[f"{r['ID']}: slack {r['Slack']}" for _, r in sl], hoverinfo="text"))
    fig.update_layout(barmode="overlay", title=title, height=max(380, 28 * len(rows) + 140),
                      xaxis_title=f"Waktu ({unit})", yaxis=dict(autorange="reversed"),
                      legend=dict(orientation="h", y=1.08))
    return fig


def network_fig(res):
    layer = {}
    for i in res["order"]:
        layer[i] = max((layer[p] + 1 for p in res["preds"][i]), default=0)
    cols = {}
    for i in res["order"]:
        cols.setdefault(layer[i], []).append(i)
    pos = {}
    for l, ids in cols.items():
        for k, i in enumerate(sorted(ids)):
            pos[i] = (l * 2, -(k - (len(ids) - 1) / 2) * 1.6)
    fig = go.Figure()
    for i in res["order"]:
        for p in res["preds"][i]:
            crit = i in res["crit"] and p in res["crit"] and abs(res["ES"][i] - res["EF"][p]) < eng.EPS
            fig.add_annotation(x=pos[i][0] - 0.18, y=pos[i][1], ax=pos[p][0] + 0.18, ay=pos[p][1],
                               xref="x", yref="y", axref="x", ayref="y", showarrow=True, arrowhead=3,
                               arrowwidth=2.2 if crit else 1, arrowcolor=RED if crit else "#888")
    for crit, color, nm in [(True, RED, "Aktivitas kritis"), (False, BLUE, "Non-kritis")]:
        ids = [i for i in res["order"] if (i in res["crit"]) == crit]
        fig.add_trace(go.Scatter(
            x=[pos[i][0] for i in ids], y=[pos[i][1] for i in ids], mode="markers+text", name=nm,
            marker=dict(size=46, color=color, line=dict(width=2, color="white")),
            text=[f"<b>{i}</b><br>{eng._num(res['dur'][i])}" for i in ids],
            textfont=dict(color="white", size=12),
            hovertext=[f"{i}: {res['names'][i]}<br>Durasi {eng._num(res['dur'][i])}, "
                       f"ES {eng._num(res['ES'][i])}, EF {eng._num(res['EF'][i])}, "
                       f"Slack {eng._num(res['slack'][i])}" for i in ids], hoverinfo="text"))
    fig.update_layout(height=520, xaxis=dict(visible=False), yaxis=dict(visible=False),
                      legend=dict(orientation="h", y=1.05), plot_bgcolor="rgba(0,0,0,0)")
    return fig


def style_crit(df, col="Kritis"):
    try:  # pewarnaan butuh jinja2; jika tidak ada, tampilkan tabel biasa
        return df.style.apply(lambda r: ["background-color:#fde0e0" if r[col] in ("Ya", "Kritis") else "" for _ in r], axis=1)
    except (AttributeError, ImportError):
        return df


def style_changed(df):
    try:
        return df.style.apply(lambda r: ["background-color:#fff3cd" if (r["Δ Start"] or r["Δ Finish"] or r["Δ Slack"]) else "" for _ in r], axis=1)
    except (AttributeError, ImportError):
        return df


# ---------------------------------------------------------------- sidebar
st.sidebar.title("PERT • CPM • Gantt")
page = st.sidebar.radio("Menu", MENU)
st.sidebar.caption(f"Proyek aktif: **{st.session_state.project['name']}**")

proj = st.session_state.project
acts = st.session_state.activities
cpm_r, pert_r, errs = current()
unit = proj["unit"]

# ---------------------------------------------------------------- halaman
if page == "Dashboard":
    st.title("Dashboard")
    st.subheader(proj["name"])
    st.write(proj["description"])
    st.caption(f"ID {proj['id']} | Mulai {proj['start_date']} | Target {proj['target_date']} | Satuan: {unit}")
    if errs:
        st.error("Data aktivitas tidak valid: " + "; ".join(errs))
    else:
        c = st.columns(4)
        c[0].metric("Jumlah aktivitas", len(acts))
        c[1].metric(f"Durasi proyek (CPM, {unit})", cpm_r["project_duration"])
        c[2].metric("Aktivitas kritis", len(cpm_r["crit"]))
        c[3].metric("Probabilitas selesai ≤ target", f"{pert_r['prob']*100:.1f}%")
        st.markdown("**Jalur kritis (CPM)**")
        st.dataframe(pd.DataFrame(cpm_r["path_info"]), hide_index=True, use_container_width=True)
        st.markdown("**Ringkasan PERT**")
        z = "-" if pert_r["z"] is None else f"{pert_r['z']:.3f}"
        st.write(f"TEp = {pert_r['TEp']:.2f} {unit}, σ proyek = {pert_r['project_sd']:.3f}, "
                 f"target T = {pert_r['target']} {unit}, Z = {z}, P = {pert_r['prob']*100:.2f}%")
        st.plotly_chart(gantt_fig(cpm_r["rows"], unit, "Gantt Chart (jadwal awal)"), use_container_width=True)

elif page == "Manajemen Proyek":
    st.title("Manajemen Proyek")
    with st.form("form_proyek"):
        c1, c2 = st.columns(2)
        pid = c1.text_input("ID proyek", proj["id"])
        name = c2.text_input("Nama proyek", proj["name"])
        desc = st.text_area("Deskripsi", proj["description"])
        c3, c4, c5 = st.columns(3)
        sd = c3.date_input("Tanggal mulai", date.fromisoformat(proj["start_date"]))
        td = c4.date_input("Target penyelesaian", date.fromisoformat(proj["target_date"]))
        un = c5.selectbox("Satuan waktu", ["hari", "minggu"], index=["hari", "minggu"].index(unit))
        if st.form_submit_button("Simpan proyek"):
            e = []
            if not pid.strip() or not name.strip():
                e.append("ID dan nama proyek wajib diisi.")
            if td <= sd:
                e.append("Target penyelesaian harus setelah tanggal mulai.")
            if e:
                st.error(" ".join(e))
            else:
                st.session_state.project = dict(id=pid.strip(), name=name.strip(), description=desc,
                                                start_date=sd.isoformat(), target_date=td.isoformat(), unit=un)
                st.success("Proyek disimpan.")
                st.rerun()
    st.divider()
    st.subheader("Simpan / muat data")
    payload = json.dumps(dict(project=proj, activities=acts), indent=2, ensure_ascii=False)
    c1, c2 = st.columns(2)
    if c1.button("Simpan ke folder data/"):
        os.makedirs(DATA_DIR, exist_ok=True)
        fn = os.path.join(DATA_DIR, f"{proj['id']}.json")
        open(fn, "w", encoding="utf-8").write(payload)
        st.success(f"Tersimpan: {fn}")
    c1.download_button("Unduh JSON", payload, f"{proj['id']}.json", "application/json")
    files = sorted(f for f in os.listdir(DATA_DIR) if f.endswith(".json")) if os.path.isdir(DATA_DIR) else []
    pick = c2.selectbox("Muat dari folder data/", files)
    if c2.button("Muat proyek terpilih") and pick:
        load_json(os.path.join(DATA_DIR, pick))
        st.rerun()
    up = c2.file_uploader("…atau unggah JSON", type="json")
    if up is not None and c2.button("Muat file unggahan"):
        load_json(up)
        st.rerun()

elif page == "Data Aktivitas":
    st.title("Data Aktivitas")
    ids = [a["id"] for a in acts]
    mode = st.radio("Mode", ["Tambah baru", "Ubah"], horizontal=True)
    cur = next((a for a in acts if a["id"] == st.selectbox("Pilih aktivitas", ids)), None) if mode == "Ubah" and ids else None
    with st.form("form_act", clear_on_submit=(mode == "Tambah baru")):
        c1, c2 = st.columns([1, 3])
        aid = c1.text_input("ID unik", cur["id"] if cur else "", disabled=bool(cur))
        nm = c2.text_input("Nama aktivitas", cur["name"] if cur else "")
        opts = [i for i in ids if not cur or i != cur["id"]]
        pr = st.multiselect("Predecessor", opts, default=cur["predecessors"] if cur else [])
        c3, c4, c5, c6 = st.columns(4)
        d = c3.number_input("Durasi CPM", value=float(cur["duration"]) if cur else 1.0, step=1.0)
        a_ = c4.number_input("a (optimistis)", value=float(cur["a"]) if cur else 1.0, step=1.0)
        m_ = c5.number_input("m (paling mungkin)", value=float(cur["m"]) if cur else 1.0, step=1.0)
        b_ = c6.number_input("b (pesimistis)", value=float(cur["b"]) if cur else 1.0, step=1.0)
        if st.form_submit_button("Simpan aktivitas"):
            new = dict(id=(cur["id"] if cur else aid.strip()), name=nm.strip(), predecessors=pr,
                       duration=eng._num(d), a=eng._num(a_), m=eng._num(m_), b=eng._num(b_))
            trial = [new if x["id"] == new["id"] else x for x in acts] if cur else acts + [new]
            e = eng.validate_activities(trial)
            if not new["name"]:
                e.insert(0, "Nama aktivitas wajib diisi.")
            if e:
                st.error("; ".join(e))
            else:
                st.session_state.activities = trial
                st.session_state.scenarios = []
                st.rerun()
    if ids:
        st.subheader("Hapus aktivitas")
        dc1, dc2 = st.columns([2, 1])
        dele = dc1.selectbox("Aktivitas yang dihapus", ids, key="del")
        if dc2.button("Hapus"):
            users = [a["id"] for a in acts if dele in a["predecessors"]]
            if users:
                st.error(f"Tidak bisa dihapus: dipakai sebagai predecessor oleh {', '.join(users)}.")
            else:
                st.session_state.activities = [a for a in acts if a["id"] != dele]
                st.session_state.scenarios = []
                st.rerun()
    st.subheader("Tabel aktivitas")
    succ = eng.successors(acts)
    st.dataframe(pd.DataFrame([{"ID": a["id"], "Aktivitas": a["name"],
                                "Predecessor": ", ".join(a["predecessors"]) or "-",
                                "Successor": ", ".join(sorted(succ[a["id"]])) or "-",
                                "Durasi CPM": a["duration"], "a": a["a"], "m": a["m"], "b": a["b"],
                                "Tipe": ("Awal" if not a["predecessors"] else "Akhir" if not succ[a["id"]] else "")}
                               for a in acts]), hide_index=True, use_container_width=True)
    if errs:
        st.warning("; ".join(errs))

elif page in ("Analisis CPM", "Analisis PERT", "Jaringan Proyek", "Gantt Chart", "Laporan") and errs:
    st.title(page)
    st.error("Data aktivitas belum valid: " + "; ".join(errs))

elif page == "Analisis CPM":
    st.title("Analisis CPM")
    df = pd.DataFrame(cpm_r["rows"])
    df.insert(4, "Mulai (tanggal)", [to_date(proj, r["ES"]) for r in cpm_r["rows"]])
    df.insert(5, "Selesai (tanggal)", [to_date(proj, r["EF"]) for r in cpm_r["rows"]])
    st.dataframe(style_crit(df), hide_index=True, use_container_width=True)
    st.metric(f"Durasi proyek ({unit})", cpm_r["project_duration"])
    st.markdown("**Semua jalur kritis** (durasi tiap jalur harus sama dengan durasi proyek)")
    st.dataframe(pd.DataFrame(cpm_r["path_info"]), hide_index=True, use_container_width=True)
    ok = all(p["Durasi"] == cpm_r["project_duration"] for p in cpm_r["path_info"])
    (st.success if ok else st.error)("Validasi: durasi jalur kritis = durasi proyek" if ok else "Durasi jalur kritis ≠ durasi proyek!")
    st.download_button("Unduh tabel CPM (CSV)", df.to_csv(index=False), "cpm.csv", "text/csv")

elif page == "Analisis PERT":
    st.title("Analisis PERT")
    st.dataframe(style_crit(pd.DataFrame(pert_r["rows"]), "Kritis PERT"), hide_index=True, use_container_width=True)
    c = st.columns(4)
    c[0].metric("TEp", f"{pert_r['TEp']:.2f}")
    c[1].metric("Varians proyek", f"{pert_r['project_var']:.3f}")
    c[2].metric("Std deviasi proyek", f"{pert_r['project_sd']:.3f}")
    c[3].metric("Target T", pert_r["target"])
    z = pert_r["z"]
    c = st.columns(2)
    c[0].metric("Z = (T − TEp)/σp", "-" if z is None else f"{z:.3f}")
    c[1].metric("Probabilitas selesai ≤ T", f"{pert_r['prob']*100:.2f}%")
    st.markdown("**Jalur kritis PERT (berdasarkan expected time)**")
    st.dataframe(pd.DataFrame(pert_r["path_info"]), hide_index=True, use_container_width=True)
    st.caption("Varians proyek = jumlah varians aktivitas pada jalur kritis PERT: " + " → ".join(pert_r["main_path"]))
    same = sorted(map(tuple, pert_r["paths"])) == sorted(map(tuple, cpm_r["paths"]))
    if same:
        st.success("Jalur kritis PERT sama dengan jalur kritis CPM.")
    else:
        st.warning("Jalur kritis PERT **berbeda** dari CPM karena PERT memakai expected time (TE), "
                   "sedangkan CPM memakai durasi tetap. CPM: " + "; ".join(p["Jalur"] for p in cpm_r["path_info"]) +
                   ". PERT: " + "; ".join(p["Jalur"] for p in pert_r["path_info"]) + ".")
    p = pert_r["prob"] * 100
    level = "tinggi" if p >= 85 else "sedang" if p >= 50 else "rendah"
    st.markdown(f"**Interpretasi:** peluang proyek selesai dalam {pert_r['target']} {unit} adalah {p:.1f}% ({level}).")
    with st.expander("Asumsi dan keterbatasan"):
        st.markdown("- Durasi total proyek dianggap berdistribusi normal (teorema limit pusat), dengan rata-rata TEp dan simpangan baku σp.\n"
                    "- Aktivitas dianggap saling independen; hanya jalur kritis yang dihitung variansnya.\n"
                    "- Jalur non-kritis dengan slack kecil bisa menjadi kritis, sehingga probabilitas cenderung terlalu optimis.\n"
                    "- Estimasi a, m, b diasumsikan mengikuti distribusi beta; TE dan varians adalah pendekatan.\n"
                    "- Jika jalur kritis hanya sedikit aktivitas, aproksimasi normal kurang akurat.")

elif page == "Jaringan Proyek":
    st.title("Jaringan Proyek (AON)")
    st.plotly_chart(network_fig(cpm_r), use_container_width=True)
    st.caption("Simpul = aktivitas (ID dan durasi). Merah = aktivitas/panah kritis. Panah = ketergantungan.")

elif page == "Gantt Chart":
    st.title("Gantt Chart")
    fig = gantt_fig(cpm_r["rows"], unit, "Gantt Chart berdasarkan hasil CPM")
    st.plotly_chart(fig, use_container_width=True)
    gdf = pd.DataFrame([{"Urutan": k + 1, "ID": r["ID"], "Aktivitas": r["Aktivitas"], "Start": r["ES"],
                         "Finish": r["EF"], "Durasi": r["Durasi"], "Slack": r["Slack"], "Kritis": r["Kritis"]}
                        for k, r in enumerate(sorted(cpm_r["rows"], key=lambda r: (r["ES"], r["ID"])))])
    st.dataframe(style_crit(gdf), hide_index=True, use_container_width=True)
    c1, c2 = st.columns(2)
    c1.download_button("Ekspor Gantt (HTML interaktif)", fig.to_html(), "gantt.html", "text/html")
    c2.download_button("Ekspor jadwal (CSV)", gdf.to_csv(index=False), "gantt.csv", "text/csv")

elif page == "Simulasi":
    st.title("Simulasi Perubahan Durasi")
    if errs:
        st.error("; ".join(errs))
        st.stop()
    by = {a["id"]: a for a in acts}
    srow = {r["ID"]: r for r in cpm_r["rows"]}
    kind = st.selectbox("Skenario", ["1 - Perpanjang aktivitas non-kritis", "2 - Perpanjang aktivitas kritis",
                                      "3 - Percepat aktivitas kritis", "Kustom (beberapa aktivitas)"])
    nonk = [i for i in cpm_r["order"] if i not in cpm_r["crit"]]
    krit = [i for i in cpm_r["order"] if i in cpm_r["crit"]]
    changes, desc = {}, ""
    prop = st.checkbox("Skalakan a, m, b secara proporsional agar PERT ikut diperbarui", value=True)

    def mk(i, newd):
        ch = {"duration": eng._num(newd)}
        if prop and by[i]["duration"] > 0:
            r = newd / by[i]["duration"]
            ch.update(a=eng._num(by[i]["a"] * r), m=eng._num(by[i]["m"] * r), b=eng._num(by[i]["b"] * r))
        return ch

    if kind.startswith("Kustom"):
        edit = st.data_editor(pd.DataFrame({"ID": cpm_r["order"], "Durasi lama": [by[i]["duration"] for i in cpm_r["order"]],
                                            "Durasi baru": [by[i]["duration"] for i in cpm_r["order"]]}),
                              disabled=["ID", "Durasi lama"], hide_index=True, use_container_width=True)
        for _, r in edit.iterrows():
            if r["Durasi baru"] != r["Durasi lama"] and r["Durasi baru"] >= 0:
                changes[r["ID"]] = mk(r["ID"], float(r["Durasi baru"]))
        desc = "Kustom: " + ", ".join(f"{i} {by[i]['duration']}→{c['duration']}" for i, c in changes.items())
    else:
        pool = nonk if kind.startswith("1") else krit
        if not pool:
            st.warning("Tidak ada aktivitas pada kategori ini.")
            st.stop()
        i = st.selectbox("Aktivitas", pool, format_func=lambda x: f"{x} - {by[x]['name']} (durasi {by[x]['duration']}, slack {srow[x]['Slack']})")
        base_d = float(by[i]["duration"])
        default = base_d + float(srow[i]["Slack"]) + 2 if kind.startswith("1") else base_d + 3 if kind.startswith("2") else max(1.0, base_d - 2)
        newd = st.number_input("Durasi baru", min_value=0.0, value=default, step=1.0)
        if newd != base_d:
            changes[i] = mk(i, newd)
        desc = f"{i} ({by[i]['name']}): durasi {eng._num(base_d)} → {eng._num(newd)}"

    if not changes:
        st.info("Ubah durasi untuk menjalankan simulasi.")
        st.stop()
    new_acts = eng.apply_changes(acts, changes)
    ne = eng.validate_activities(new_acts)
    if ne:
        st.error("; ".join(ne))
        st.stop()
    new_cpm = eng.cpm(new_acts)
    new_pert = eng.pert(new_acts, target_units(proj))
    summary, detail = eng.compare(cpm_r, new_cpm)
    analysis = eng.narrative(summary, list(changes))
    st.subheader("Hasil simulasi")
    c = st.columns(4)
    c[0].metric("Durasi awal", summary["Durasi proyek"][0])
    c[1].metric("Durasi baru", summary["Durasi proyek"][1], delta=summary["Selisih durasi"], delta_color="inverse")
    c[2].metric("Aktivitas kritis", summary["Jumlah aktivitas kritis"][1],
                delta=summary["Jumlah aktivitas kritis"][1] - summary["Jumlah aktivitas kritis"][0], delta_color="off")
    c[3].metric("P(selesai ≤ T)", f"{new_pert['prob']*100:.1f}%", delta=f"{(new_pert['prob']-pert_r['prob'])*100:+.1f}%")
    for line in analysis:
        st.write("• " + line)
    st.markdown("**Perbandingan per aktivitas**")
    ddf = pd.DataFrame(detail)
    st.dataframe(style_changed(ddf), hide_index=True, use_container_width=True)
    g1, g2 = st.columns(2)
    g1.plotly_chart(gantt_fig(cpm_r["rows"], unit, "Gantt awal"), use_container_width=True)
    g2.plotly_chart(gantt_fig(new_cpm["rows"], unit, "Gantt setelah simulasi"), use_container_width=True)
    with st.expander("Jalur kritis baru dan tabel CPM baru"):
        st.dataframe(pd.DataFrame(new_cpm["path_info"]), hide_index=True)
        st.dataframe(style_crit(pd.DataFrame(new_cpm["rows"])), hide_index=True, use_container_width=True)
    nm = st.text_input("Nama skenario untuk laporan", kind.split(" - ")[-1])
    if st.button("Simpan skenario ke laporan"):
        st.session_state.scenarios.append(dict(name=nm, desc=desc, summary=summary, detail=detail, analysis=analysis))
        st.success(f"Skenario '{nm}' disimpan ({len(st.session_state.scenarios)} skenario).")
    st.caption(f"Skenario tersimpan: {len(st.session_state.scenarios)} (minimal 3 diwajibkan: non-kritis, kritis diperpanjang, kritis dipercepat).")

elif page == "Laporan":
    st.title("Laporan Hasil Proyek")
    sc = st.session_state.scenarios
    st.write(f"Laporan dibuat dari hasil analisis yang sedang tampil, dengan {len(sc)} skenario simulasi tersimpan.")
    if len(sc) < 3:
        st.warning("Simpan minimal 3 skenario di menu Simulasi sebelum membuat laporan akhir.")
    p = dict(proj)
    c1, c2, c3 = st.columns(3)
    c1.download_button("Unduh Excel", report.build_excel(p, acts, cpm_r, pert_r, sc), "laporan_proyek.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    c2.download_button("Unduh PDF", report.build_pdf(p, acts, cpm_r, pert_r, sc), "laporan_proyek.pdf", "application/pdf")
    c3.download_button("Unduh CSV (CPM)", pd.DataFrame(cpm_r["rows"]).to_csv(index=False), "laporan_cpm.csv", "text/csv")
    for s in sc:
        with st.expander(f"{s['name']} — {s['desc']}"):
            for line in s["analysis"]:
                st.write("• " + line)