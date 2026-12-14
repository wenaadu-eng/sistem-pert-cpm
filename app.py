"""Sistem Manajemen Proyek berbasis CPM, PERT, dan Gantt Chart (Streamlit).
Tampilan dan urutan penjelasan mengikuti materi kuliah (Meet 6)."""
import base64
import importlib
import json
import math
import os
from datetime import date, timedelta

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import engine as eng
import report
import viz

if not hasattr(eng, "simulation_discussion"):
    importlib.reload(eng)
    importlib.reload(report)
    importlib.reload(viz)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MENU = ["Dashboard", "Manajemen Proyek", "Data Aktivitas", "Jaringan Proyek", "Analisis CPM",
        "Analisis PERT", "Gantt Chart", "Simulasi", "Laporan"]
ICON = {"Dashboard": "🏠", "Manajemen Proyek": "🗂️", "Data Aktivitas": "📝", "Analisis CPM": "🧭",
        "Analisis PERT": "🎲", "Jaringan Proyek": "🕸️", "Gantt Chart": "📅", "Simulasi": "🧪",
        "Laporan": "📄"}


st.set_page_config(page_title="Manajemen Proyek PERT-CPM", page_icon="📊", layout="wide")

# ---------------------------------------------------------------- tampilan modern
st.markdown("""
<style>
:root {
  --ink:#10233f; --muted:#5b6b82; --line:#dfe7f2; --card:#ffffff;
  --indigo:#4f46e5; --teal:#0d9488; --rose:#e11d48; --amber:#d97706;
}
.stApp { background: linear-gradient(160deg,#f4f7ff 0%,#f8fbff 45%,#eefaf8 100%); color:var(--ink); }
[data-testid="stHeader"] { background: rgba(244,247,255,.85); backdrop-filter: blur(6px); }
.block-container { padding-top: 4rem; padding-bottom: 3rem; max-width: 1450px; }

/* judul */
h1, h2, h3 { color: var(--ink) !important; letter-spacing:-.02em; }
h1 { font-weight:800 !important; }
h2, h3 { font-weight:750 !important; }
p, label, .stCaption { color: var(--muted); }

/* sidebar */
[data-testid="stSidebar"] {
  background: linear-gradient(185deg,#0f1f3d 0%,#1b2f66 52%,#0f5c6b 100%);
  border-right: 1px solid rgba(255,255,255,.10);
}
[data-testid="stSidebar"] * { color:#eef4ff !important; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  background: rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.08);
  padding:.5rem .75rem; border-radius:11px; margin:.16rem 0; transition: all .18s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
  background: rgba(255,255,255,.15); border-color: rgba(125,235,225,.6); transform: translateX(3px);
}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {
  background: linear-gradient(90deg,rgba(45,212,191,.35),rgba(99,102,241,.30));
  border-color: rgba(125,235,225,.75); font-weight:700;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child { display:none; }

/* banner halaman */
.hero {
  background: linear-gradient(115deg,#312e81 0%,#4f46e5 45%,#0d9488 100%);
  border-radius: 20px; padding: 1.5rem 1.8rem; margin-bottom: 1.2rem;
  box-shadow: 0 14px 34px rgba(79,70,229,.22); position: relative; overflow: hidden;
}
.hero::after {
  content:""; position:absolute; right:-60px; top:-70px; width:240px; height:240px;
  border-radius:50%; background: rgba(255,255,255,.10);
}
.hero h1 { color:#fff !important; margin:0; font-size:1.95rem; }
.hero p  { color:rgba(255,255,255,.88) !important; margin:.35rem 0 0; font-size:1rem; }
.hero .chips { margin-top:.85rem; display:flex; gap:.5rem; flex-wrap:wrap; }
.chip {
  background: rgba(255,255,255,.18); color:#fff; border:1px solid rgba(255,255,255,.28);
  padding:.2rem .7rem; border-radius:999px; font-size:.78rem; font-weight:600;
}

/* kartu metrik */
[data-testid="stMetric"] {
  background: var(--card); border:1px solid var(--line); border-radius:16px;
  padding:16px 18px; box-shadow:0 8px 22px rgba(30,50,100,.07); border-top:4px solid var(--indigo);
}
[data-testid="stMetricLabel"] { color:var(--muted) !important; font-weight:650; }
[data-testid="stMetricValue"] { color:var(--ink) !important; font-weight:800; }

/* kartu info */
.card {
  background: var(--card); border:1px solid var(--line); border-radius:16px;
  padding:1rem 1.2rem; box-shadow:0 8px 22px rgba(30,50,100,.06); margin-bottom:.9rem;
}
.card h4 { margin:0 0 .35rem; color:var(--ink); }
.card p, .card li { color:var(--muted); font-size:.93rem; }
.badge { display:inline-block; padding:.12rem .6rem; border-radius:999px; font-size:.76rem; font-weight:700; }
.badge.crit { background:#ffe4e9; color:#be123c; }
.badge.ok   { background:#d1fae5; color:#047857; }
.badge.warn { background:#fef3c7; color:#b45309; }
.bar { height:14px; background:#e6ecf5; border-radius:999px; overflow:hidden; }
.bar > span { display:block; height:100%; border-radius:999px; }

/* tombol */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] button,
[data-testid="stFileUploaderDropzone"] button {
  border:0; border-radius:11px; font-weight:700; color:#fff !important;
  background: linear-gradient(110deg,#4f46e5,#0d9488) !important;
  box-shadow: 0 6px 14px rgba(79,70,229,.22); transition: transform .15s, filter .15s;
}
.stButton > button *, .stDownloadButton > button *, [data-testid="stFormSubmitButton"] button * { color:#fff !important; }
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
  filter:brightness(1.08); transform:translateY(-1px);
}

/* kontainer */
div[data-testid="stForm"], div[data-testid="stExpander"] {
  border:1px solid var(--line); border-radius:16px; background:rgba(255,255,255,.9);
}
div[data-testid="stForm"] { padding:1rem 1.1rem; }
[data-testid="stTabs"] [role="tab"] { font-weight:700; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
[data-testid="stAlert"] { border-radius:12px; }
hr { border-color: var(--line); }
[data-testid="stImage"] img { border-radius:14px; box-shadow:0 8px 22px rgba(30,50,100,.10); }
div[data-testid="stMarkdownContainer"] code { background:#eef2ff; color:#3730a3; border-radius:5px; }
@media (max-width: 800px) { .block-container { padding-left:1rem; padding-right:1rem; } .hero h1 { font-size:1.5rem; } }
</style>
""", unsafe_allow_html=True)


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
    acts = st.session_state.activities
    errs = eng.validate_activities(acts)
    if errs:
        return None, None, errs
    key = json.dumps(acts, sort_keys=True)
    return run_cpm(key), run_pert(key, target_units(st.session_state.project)), []


@st.cache_data(show_spinner=False)
def network_png(acts_json, kind, show_slack=True, mode="full", min_start_json="{}"):
    acts = json.loads(acts_json)
    ms = json.loads(min_start_json) or None
    res = eng.cpm(acts, min_start=ms) if kind == "cpm" else eng.pert(acts, 0, min_start=ms)["core"]
    base_ttl = "durasi CPM" if kind == "cpm" else "durasi = TE PERT"
    ttl = (f"Jaringan AON Forward Pass — Paling Awal ({base_ttl})" if mode == "forward"
           else f"Jaringan AON Backward Pass — Paling Lambat & Jalur Kritis ({base_ttl})")
    fig = viz.network_fig(res, ttl, show_slack, mode=mode)
    png = viz.fig_png(fig, 110)
    plt.close(fig)
    return png


@st.cache_data(show_spinner=False)
def gantt_png(acts_json, mode, unit, title=None, min_start_json="{}"):
    ms = json.loads(min_start_json) or None
    res = eng.cpm(json.loads(acts_json), min_start=ms)
    fig = viz.gantt_fig(res, mode, unit, title)
    png = viz.fig_png(fig, 130)
    plt.close(fig)
    return png


def show_scroll(png):
    b64 = base64.b64encode(png).decode()
    st.markdown(
        f'<div style="overflow-x:auto;overflow-y:hidden;border:1px solid #d7e3ef;'
        f'border-radius:16px;background:#404040;padding:10px 12px;'
        f'box-shadow:0 8px 22px rgba(24,48,80,.10)">'
        f'<img src="data:image/png;base64,{b64}" '
        f'style="display:block;width:auto;max-width:none;min-width:100%;height:auto;margin:0 auto">'
        f'</div>', unsafe_allow_html=True)


def yn(v):
    return "Yes" if v == "Ya" else "No"


def _trim(v):
    """Angka desimal ditampilkan tanpa nol berlebih (3.1667, bukan 3.166700)."""
    if isinstance(v, float):
        return f"{v:.4f}".rstrip("0").rstrip(".")
    return v


def style_crit(df, col="Dalam Jalur Kritis"):
    try:
        return (df.style.apply(lambda r: ["background-color:#fde0e0" if r[col] in ("Yes", "Ya", "Kritis") else "" for _ in r], axis=1)
                .format(_trim))
    except (AttributeError, ImportError):
        return df


def style_changed(df):
    try:
        return df.style.apply(lambda r: ["background-color:#fff3cd" if (r["Δ Start"] or r["Δ Finish"] or r["Δ Slack"]) else "" for _ in r], axis=1)
    except (AttributeError, ImportError):
        return df


def slack_table(res):
    """Tabel 'Perhitungan Slack Time' seperti materi."""
    return pd.DataFrame([{"Aktivitas": r["ID"], "Earliest Start (ES)": r["ES"], "Earliest Finish (EF)": r["EF"],
                          "Latest Start (LS)": r["LS"], "Latest Finish (LF)": r["LF"],
                          "Slack (LS – ES)": r["Slack"], "Dalam Jalur Kritis": yn(r["Kritis"])}
                         for r in res["rows"]])


def fnum(x, nd=3):
    s = f"{x:.{nd}f}".rstrip("0").rstrip(".")
    return s if s else "0"


def hero(title, subtitle="", chips=()):
    """Banner judul halaman."""
    ch = "".join(f'<span class="chip">{c}</span>' for c in chips)
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p>'
                f'<div class="chips">{ch}</div></div>', unsafe_allow_html=True)


def prob_bar(p):
    """Batang peluang selesai tepat waktu (hasil, bukan langkah hitung)."""
    col = "#059669" if p >= 85 else "#d97706" if p >= 50 else "#e11d48"
    st.markdown(f'<div class="bar"><span style="width:{max(2, min(p, 100)):.1f}%;background:{col}"></span></div>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------- sidebar
st.sidebar.markdown("## 📊 PERT • CPM • Gantt")
page = st.sidebar.radio("Menu", MENU, format_func=lambda m: f"{ICON[m]}  {m}")
st.sidebar.caption(f"Proyek aktif: **{st.session_state.project['name']}**")

proj = st.session_state.project
acts = st.session_state.activities
cpm_r, pert_r, errs = current()
unit = proj["unit"]
akey = json.dumps(acts, sort_keys=True)

# ---------------------------------------------------------------- halaman
if page == "Dashboard":
    hero("Dashboard Proyek", proj["name"],
         [f"ID {proj['id']}", f"Mulai {proj['start_date']}", f"Target {proj['target_date']}", f"Satuan: {unit}"])
    st.write(proj["description"])
    if errs:
        st.error("Data aktivitas tidak valid: " + "; ".join(errs))
    else:
        c = st.columns(4)
        c[0].metric("Jumlah aktivitas", len(acts))
        c[1].metric(f"Durasi proyek (CPM, {unit})", cpm_r["project_duration"])
        c[2].metric("Aktivitas kritis", len(cpm_r["crit"]))
        c[3].metric("Peluang selesai ≤ target", f"{pert_r['prob']*100:.1f}%")
        left, right = st.columns([3, 2])
        with left:
            st.markdown("**Jalur kritis (CPM)**")
            for r in cpm_r["path_info"]:
                st.markdown(f'<div class="card"><span class="badge crit">KRITIS</span> &nbsp;{r["Jalur"]}'
                            f'<br><span style="color:#5b6b82;font-size:.85rem">Durasi {r["Durasi"]} {unit}</span></div>',
                            unsafe_allow_html=True)
        with right:
            p = pert_r["prob"] * 100
            level, cls = ("tinggi", "ok") if p >= 85 else ("sedang", "warn") if p >= 50 else ("rendah", "crit")
            st.markdown("**Peluang tepat waktu (PERT)**")
            st.markdown(f'<div class="card"><h4>{p:.1f}% <span class="badge {cls}">{level}</span></h4>'
                        f'<p>Selesai dalam {pert_r["target"]} {unit} (TEp {pert_r["TEp"]:.2f}, '
                        f'σ {pert_r["project_sd"]:.2f})</p></div>', unsafe_allow_html=True)
            prob_bar(p)
        st.markdown("**Gantt Chart (jadwal paling awal)**")
        st.image(gantt_png(akey, "early", unit), width="stretch")

elif page == "Manajemen Proyek":
    hero("Manajemen Proyek", "Kelola identitas proyek, target waktu, serta simpan dan muat data.")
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
    pick = c2.selectbox("Muat dari folder data/ (termasuk contoh dosen: contoh_rumah_sakit.json)", files)
    if c2.button("Muat proyek terpilih") and pick:
        load_json(os.path.join(DATA_DIR, pick))
        st.rerun()
    up = c2.file_uploader("…atau unggah JSON", type="json")
    if up is not None and c2.button("Muat file unggahan"):
        load_json(up)
        st.rerun()

elif page == "Data Aktivitas":
    hero("Data Aktivitas", "Tambah, ubah, atau hapus aktivitas beserta pendahulu dan estimasi waktunya.", [f"{len(acts)} aktivitas"])
    ids = [a["id"] for a in acts]
    mode = st.radio("Mode", ["Tambah baru", "Ubah"], horizontal=True)
    cur = next((a for a in acts if a["id"] == st.selectbox("Pilih aktivitas", ids)), None) if mode == "Ubah" and ids else None
    with st.form("form_act", clear_on_submit=(mode == "Tambah baru")):
        c1, c2 = st.columns([1, 3])
        aid = c1.text_input("Aktivitas (ID unik)", cur["id"] if cur else "", disabled=bool(cur))
        nm = c2.text_input("Deskripsi", cur["name"] if cur else "")
        opts = [i for i in ids if not cur or i != cur["id"]]
        pr = st.multiselect("Pendahulu langsung", opts, default=cur["predecessors"] if cur else [])
        c3, c4, c5, c6 = st.columns(4)
        d = c3.number_input("Waktu (durasi CPM)", value=float(cur["duration"]) if cur else 1.0, step=1.0)
        a_ = c4.number_input("a (optimistis)", value=float(cur["a"]) if cur else 1.0, step=1.0)
        m_ = c5.number_input("m (paling mungkin)", value=float(cur["m"]) if cur else 1.0, step=1.0)
        b_ = c6.number_input("b (pesimistis)", value=float(cur["b"]) if cur else 1.0, step=1.0)
        if st.form_submit_button("Simpan aktivitas"):
            new = dict(id=(cur["id"] if cur else aid.strip()), name=nm.strip(), predecessors=pr,
                       duration=eng._num(d), a=eng._num(a_), m=eng._num(m_), b=eng._num(b_))
            trial = [new if x["id"] == new["id"] else x for x in acts] if cur else acts + [new]
            e = eng.validate_activities(trial)
            if not new["name"]:
                e.insert(0, "Deskripsi aktivitas wajib diisi.")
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
                st.error(f"Tidak bisa dihapus: dipakai sebagai pendahulu oleh {', '.join(users)}.")
            else:
                st.session_state.activities = [a for a in acts if a["id"] != dele]
                st.session_state.scenarios = []
                st.rerun()
    st.subheader("Tabel aktivitas")
    succ = eng.successors(acts)
    st.dataframe(pd.DataFrame([{"Aktivitas": a["id"], "Deskripsi": a["name"],
                                "Pendahulu langsung": ", ".join(a["predecessors"]) or "—",
                                "Successor": ", ".join(sorted(succ[a["id"]])) or "—",
                                "Waktu": a["duration"], "a": a["a"], "m": a["m"], "b": a["b"],
                                "Tipe": ("Awal" if not a["predecessors"] else "Akhir" if not succ[a["id"]] else "")}
                               for a in acts]), hide_index=True, width="stretch")
    if errs:
        st.warning("; ".join(errs))

elif page in ("Analisis CPM", "Analisis PERT", "Jaringan Proyek", "Gantt Chart", "Simulasi", "Laporan") and errs:
    hero(page, "Perbaiki data aktivitas terlebih dahulu.")
    st.error("Data aktivitas belum valid: " + "; ".join(errs))

elif page == "Analisis CPM":
    hero("Analisis CPM", "Hasil jadwal dengan durasi tetap: ES, EF, LS, LF, slack, dan jalur kritis.",
         [f"Durasi proyek {cpm_r['project_duration']} {unit}", f"{len(cpm_r['crit'])} aktivitas kritis",
          f"{len(cpm_r['paths'])} jalur kritis"])
    st.markdown("**Data aktivitas**")
    st.dataframe(pd.DataFrame([{"Aktivitas": a["id"], "Deskripsi": a["name"],
                                "Pendahulu langsung": ", ".join(a["predecessors"]) or "—", "Waktu": a["duration"]}
                               for a in acts]), hide_index=True, width="stretch")
    st.subheader("Jaringan aktivitas — 1. Forward Pass (Jadwal Paling Awal: ES & EF)")
    show_scroll(network_png(akey, "cpm", False, "forward"))
    st.caption("Tahap Forward Pass: kiri-atas = ES (mulai paling awal), kanan-atas = EF (selesai paling awal). "
               "Bagian bawah (LS & LF) belum diisi.")
    st.subheader("Jaringan aktivitas — 2. Backward Pass (Jadwal Paling Lambat: LS, LF & Jalur Kritis)")
    show_scroll(network_png(akey, "cpm", True, "full"))
    st.caption("Tahap Backward Pass lengkap: kiri-atas ES, kanan-atas EF, kiri-bawah LS (mulai paling lambat), "
               "kanan-bawah LF (selesai paling lambat), bawah lingkaran = Slack. Lingkaran merah & panah tebal = jalur kritis.")
    st.subheader("Hasil CPM dan slack")
    st.caption("Baris merah muda = aktivitas pada jalur kritis (slack nol).")
    sdf = slack_table(cpm_r)
    sdf.insert(5, "Tanggal mulai", [to_date(proj, r["ES"]) for r in cpm_r["rows"]])
    sdf.insert(6, "Tanggal selesai", [to_date(proj, r["EF"]) for r in cpm_r["rows"]])
    st.dataframe(style_crit(sdf), hide_index=True, width="stretch")
    st.metric(f"Durasi proyek ({unit})", cpm_r["project_duration"])
    st.markdown("**Semua jalur kritis**")
    st.dataframe(pd.DataFrame(cpm_r["path_info"]), hide_index=True, width="stretch")
    ok = all(p["Durasi"] == cpm_r["project_duration"] for p in cpm_r["path_info"])
    (st.success if ok else st.error)("Validasi: durasi jalur kritis = durasi proyek" if ok else "Durasi jalur kritis ≠ durasi proyek!")
    st.download_button("Unduh tabel CPM (CSV)", sdf.to_csv(index=False), "cpm.csv", "text/csv")

elif page == "Analisis PERT":
    P = pert_r
    hero("Analisis PERT", "Hasil estimasi tiga waktu (a, m, b) dan peluang selesai tepat waktu.",
         [f"TEp {P['TEp']:.2f} {unit}", f"Target {P['target']} {unit}", f"Peluang {P['prob']*100:.1f}%"])
    z = "-" if P["z"] is None else f"{P['z']:.3f}"
    c = st.columns(5)
    c[0].metric(f"TE proyek ({unit})", f"{P['TEp']:.2f}")
    c[1].metric("Varians proyek", f"{P['project_var']:.3f}")
    c[2].metric("SD proyek", f"{P['project_sd']:.3f}")
    c[3].metric("Z", z)
    c[4].metric("Peluang ≤ T", f"{P['prob']*100:.1f}%")
    prob_bar(P["prob"] * 100)
    p = P["prob"] * 100
    level = "tinggi" if p >= 85 else "sedang" if p >= 50 else "rendah"
    st.markdown(f"**Interpretasi:** peluang proyek selesai dalam {P['target']} {unit} adalah {p:.1f}% ({level}).")

    st.subheader("Hasil PERT per aktivitas")
    by = {a["id"]: a for a in acts}
    pdf = pd.DataFrame([{"Aktivitas": r["ID"], "Deskripsi": by[r["ID"]]["name"], "a": r["a"], "m": r["m"], "b": r["b"],
                         "TE": r["TE"], "Varians": r["Varians"], "SD": r["Std Dev"], "Slack": r["Slack"],
                         "Dalam Jalur Kritis": yn(r["Kritis PERT"])} for r in P["rows"]])
    st.dataframe(style_crit(pdf), hide_index=True, width="stretch")
    st.markdown("**Jalur kritis berdasarkan TE**")
    st.dataframe(pd.DataFrame(P["path_info"]), hide_index=True, width="stretch")
    st.write("Jalur yang dipakai untuk varians proyek: **" + " → ".join(P["main_path"]) + "**")
    st.subheader("Jaringan PERT — 1. Forward Pass (Jadwal Paling Awal: ES & EF dari TE)")
    show_scroll(network_png(akey, "pert", False, "forward"))
    st.caption("Tahap Forward Pass (durasi = TE): kiri-atas = ES, kanan-atas = EF. Bagian bawah (LS & LF) belum diisi.")
    st.subheader("Jaringan PERT — 2. Backward Pass (Jadwal Paling Lambat: LS, LF & Jalur Kritis PERT)")
    show_scroll(network_png(akey, "pert", True, "full"))
    st.caption("Tahap Backward Pass lengkap (durasi = TE): kiri-atas ES, kanan-atas EF, kiri-bawah LS, kanan-bawah LF, "
               "bawah lingkaran = Slack. Lingkaran merah & panah tebal = jalur kritis PERT.")

    same = sorted(map(tuple, P["paths"])) == sorted(map(tuple, cpm_r["paths"]))
    if same:
        st.success("Jalur kritis PERT sama dengan jalur kritis CPM.")
    else:
        st.warning("Jalur kritis PERT **berbeda** dari CPM karena PERT memakai expected time (TE), "
                   "sedangkan CPM memakai durasi tetap. CPM: " + "; ".join(x["Jalur"] for x in cpm_r["path_info"]) +
                   ". PERT: " + "; ".join(x["Jalur"] for x in P["path_info"]) + ".")
    with st.expander("Perbedaan CPM vs PERT"):
        st.markdown("| | CPM | PERT |\n|---|---|---|\n"
                    "| Penggunaan | Menjadwalkan dan mengendalikan aktivitas yang sudah pernah dikerjakan (data waktu dan biaya diketahui) | Perencanaan dan pengendalian proyek yang belum pernah dikerjakan |\n"
                    "| Waktu yang digunakan | Satu jenis informasi waktu (waktu yang paling tepat dan layak) | Tiga jenis waktu: tercepat (a), terlayak (m), terlama (b) |\n"
                    "| Penekanan | Waktu dan biaya | Tepat waktu |")
    with st.expander("Asumsi dan keterbatasan probabilitas PERT"):
        st.markdown("- Durasi total proyek dianggap berdistribusi normal (teorema limit pusat), dengan rata-rata TEp dan simpangan baku SD proyek.\n"
                    "- Aktivitas dianggap saling independen; hanya jalur kritis yang dihitung variansnya.\n"
                    "- Jalur non-kritis dengan slack kecil bisa menjadi kritis, sehingga probabilitas cenderung terlalu optimis.\n"
                    "- Estimasi a, m, b diasumsikan mengikuti distribusi beta; TE dan varians adalah pendekatan.\n"
                    "- Jika jalur kritis hanya terdiri dari sedikit aktivitas, aproksimasi normal kurang akurat.")
    st.download_button("Unduh tabel PERT (CSV)", pd.DataFrame(P["rows"]).to_csv(index=False), "pert.csv", "text/csv")

elif page == "Jaringan Proyek":
    hero("Jaringan Proyek (AON)", "Diagram simpul aktivitas Forward Pass (ES–EF) dan Backward Pass lengkap (ES, EF, LS, LF).")
    t1, t2 = st.tabs(["Backward Pass Lengkap (ES, EF, LS, LF)", "Forward Pass Paling Awal (ES, EF)"])
    with t1:
        sl = st.checkbox("Tampilkan label slack", value=True)
        png = network_png(akey, "cpm", sl, "full")
        show_scroll(png)
        st.caption("Simpul = aktivitas: kiri-atas ES, kanan-atas EF, kiri-bawah LS, kanan-bawah LF; "
                   "tengah = ID aktivitas dan durasi. Lingkaran merah dan panah abu tebal = jalur kritis.")
        st.download_button("Unduh diagram lengkap (PNG)", png, "jaringan_aon_lengkap.png", "image/png")
    with t2:
        png_fw = network_png(akey, "cpm", False, "forward")
        show_scroll(png_fw)
        st.caption("Tahap Forward Pass: menampilkan ES (kiri-atas) dan EF (kanan-atas); bagian bawah (LS & LF) belum diisi.")
        st.download_button("Unduh diagram paling awal (PNG)", png_fw, "jaringan_aon_awal.png", "image/png")

elif page == "Gantt Chart":
    hero("Gantt Chart", "Jadwal paling awal (ES–EF) dan paling lambat (LS–LF).")
    t1, t2 = st.tabs(["ES – EF (jadwal paling awal)", "LS – LF (jadwal paling lambat)"])
    with t1:
        p1 = gantt_png(akey, "early", unit)
        st.image(p1, width="stretch")
        st.download_button("Ekspor Gantt ES-EF (PNG)", p1, "gantt_es_ef.png", "image/png")
    with t2:
        p2 = gantt_png(akey, "late", unit)
        st.image(p2, width="stretch")
        st.download_button("Ekspor Gantt LS-LF (PNG)", p2, "gantt_ls_lf.png", "image/png")
    gdf = pd.DataFrame(report.gantt_rows(cpm_r)).rename(columns={"Kritis": "Dalam Jalur Kritis"})
    gdf["Dalam Jalur Kritis"] = gdf["Dalam Jalur Kritis"].map({"Ya": "Yes", "Tidak": "No"})
    st.dataframe(style_crit(gdf), hide_index=True, width="stretch")
    st.download_button("Ekspor jadwal (CSV)", gdf.to_csv(index=False), "gantt.csv", "text/csv")
    st.caption("Gantt Chart dibentuk otomatis dari hasil CPM (Start = ES, Finish = EF, Durasi = EF − ES) dan "
               "diperbarui saat data atau durasi berubah.")

elif page == "Simulasi":
    hero("Simulasi Perubahan Jadwal", "Uji dampak perubahan durasi maupun penundaan waktu mulai aktivitas terhadap jadwal dan jalur kritis.")
    by = {a["id"]: a for a in acts}
    srow = {r["ID"]: r for r in cpm_r["rows"]}
    kind = st.selectbox("Skenario", [
        "1 - Perpanjang durasi aktivitas non-kritis",
        "2 - Perpanjang durasi aktivitas kritis",
        "3 - Percepat durasi aktivitas kritis",
        "4 - Undur waktu mulai aktivitas (durasi tetap)",
        "Kustom (ubah durasi & waktu mulai)",
    ])
    nonk = [i for i in cpm_r["order"] if i not in cpm_r["crit"]]
    krit = [i for i in cpm_r["order"] if i in cpm_r["crit"]]
    changes, min_start, desc = {}, {}, ""
    prop = st.checkbox("Skalakan a, m, b secara proporsional bila durasi berubah agar PERT ikut diperbarui", value=True)

    def mk(i, newd):
        ch = {"duration": eng._num(newd)}
        if prop and by[i]["duration"] > 0:
            r = newd / by[i]["duration"]
            ch.update(a=eng._num(by[i]["a"] * r), m=eng._num(by[i]["m"] * r), b=eng._num(by[i]["b"] * r))
        return ch

    if kind.startswith("Kustom"):
        edit = st.data_editor(pd.DataFrame({
            "ID": cpm_r["order"],
            "Durasi lama": [by[i]["duration"] for i in cpm_r["order"]],
            "Durasi baru": [by[i]["duration"] for i in cpm_r["order"]],
            "ES lama": [srow[i]["ES"] for i in cpm_r["order"]],
            "Waktu mulai baru": [srow[i]["ES"] for i in cpm_r["order"]],
        }), disabled=["ID", "Durasi lama", "ES lama"], hide_index=True, width="stretch")
        parts = []
        for _, r in edit.iterrows():
            aid = r["ID"]
            if r["Durasi baru"] != r["Durasi lama"] and r["Durasi baru"] >= 0:
                changes[aid] = mk(aid, float(r["Durasi baru"]))
                parts.append(f"{aid} durasi {r['Durasi lama']}→{changes[aid]['duration']}")
            if r["Waktu mulai baru"] > r["ES lama"]:
                min_start[aid] = eng._num(float(r["Waktu mulai baru"]))
                parts.append(f"{aid} mulai {r['ES lama']}→{min_start[aid]}")
        desc = "Kustom: " + ", ".join(parts)
    elif kind.startswith("4"):
        kat = st.radio("Kelompok aktivitas", ["Semua aktivitas", "Non-kritis (punya slack)", "Jalur kritis (slack = 0)"], horizontal=True)
        pool = nonk if kat.startswith("Non") else krit if kat.startswith("Jalur") else list(cpm_r["order"])
        if not pool:
            st.warning("Tidak ada aktivitas pada kategori ini.")
            st.stop()
        i = st.selectbox("Aktivitas", pool,
                         format_func=lambda x: f"{x} - {by[x]['name']} (ES {srow[x]['ES']}, durasi {by[x]['duration']}, slack {srow[x]['Slack']})")
        base_es = float(srow[i]["ES"])
        base_ls = float(srow[i]["LS"])
        sl_i = float(srow[i]["Slack"])
        st.caption(f"Durasi aktivitas **{i}** tetap **{by[i]['duration']} {unit}**. "
                   f"ES awal = **{eng._num(base_es)}**, batas aman mulai tanpa memundurkan proyek (LS awal) = **{eng._num(base_ls)}** "
                   f"(slack awal = **{eng._num(sl_i)} {unit}**).")
        default_es = base_es + (min(2.0, sl_i) if sl_i > 0 else 2.0)
        new_es = st.number_input(f"Waktu mulai baru ({unit} ke-)", min_value=base_es, value=default_es, step=1.0)
        if new_es > base_es:
            min_start[i] = eng._num(new_es)
        desc = f"{i} ({by[i]['name']}): mulai diundur {eng._num(base_es)} → {eng._num(new_es)} (durasi tetap {by[i]['duration']})"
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

    if not changes and not min_start:
        st.info("Ubah durasi atau waktu mulai aktivitas untuk menjalankan simulasi.")
        st.stop()
    new_acts = eng.apply_changes(acts, changes)
    ne = eng.validate_activities(new_acts)
    if ne:
        st.error("; ".join(ne))
        st.stop()
    nkey = json.dumps(new_acts, sort_keys=True)
    mskey = json.dumps(min_start, sort_keys=True)
    new_cpm = eng.cpm(new_acts, min_start=min_start)
    new_pert = eng.pert(new_acts, target_units(proj), min_start=min_start)
    summary, detail = eng.compare(cpm_r, new_cpm)
    touched = sorted(set(changes) | set(min_start))
    analysis = eng.narrative(summary, touched)
    pembahasan = eng.simulation_discussion(cpm_r, new_cpm, summary, detail, changes=changes, min_start=min_start, unit=unit)
    st.subheader("Hasil simulasi")
    c = st.columns(4)
    c[0].metric("Durasi awal", summary["Durasi proyek"][0])
    c[1].metric("Durasi baru", summary["Durasi proyek"][1], delta=summary["Selisih durasi"], delta_color="inverse")
    c[2].metric("Aktivitas kritis", summary["Jumlah aktivitas kritis"][1],
                delta=summary["Jumlah aktivitas kritis"][1] - summary["Jumlah aktivitas kritis"][0], delta_color="off")
    c[3].metric("P(selesai ≤ T)", f"{new_pert['prob']*100:.1f}%", delta=f"{(new_pert['prob']-pert_r['prob'])*100:+.1f}%")
    for line in analysis:
        st.write("• " + line)
    st.markdown("**Pembahasan Analisis (Mengapa Berubah / Tidak Berubah)**")
    for line in pembahasan:
        st.info(line)
    j1, j2 = st.columns(2)
    j1.info("**Jalur kritis awal:** " + "; ".join(summary["Jalur kritis lama"]))
    j2.info("**Jalur kritis setelah simulasi:** " + "; ".join(summary["Jalur kritis baru"]))
    st.markdown("**Perbandingan per aktivitas**")
    st.dataframe(style_changed(pd.DataFrame(detail)), hide_index=True, width="stretch")
    st.markdown("**Gantt Chart (ES–EF): awal vs setelah simulasi**")
    st.image(gantt_png(akey, "early", unit, "Gantt awal"), width="stretch")
    st.image(gantt_png(nkey, "early", unit, "Gantt setelah simulasi", mskey), width="stretch")
    with st.expander("Jaringan AON dan tabel CPM setelah simulasi"):
        show_scroll(network_png(nkey, "cpm", True, "full", mskey))
        st.dataframe(style_crit(slack_table(new_cpm)), hide_index=True, width="stretch")
        st.dataframe(pd.DataFrame(new_cpm["path_info"]), hide_index=True)
    nm = st.text_input("Nama skenario untuk laporan", kind.split(" - ")[-1])
    if st.button("Simpan skenario ke laporan"):
        st.session_state.scenarios.append(dict(
            name=nm, desc=desc, summary=summary, detail=detail, analysis=analysis, pembahasan=pembahasan,
            new_pert={"TEp": new_pert["TEp"], "project_var": new_pert["project_var"],
                      "project_sd": new_pert["project_sd"], "z": new_pert["z"], "prob": new_pert["prob"]},
            gantt_png=gantt_png(nkey, "early", unit, f"Gantt setelah simulasi: {nm}", mskey),
        ))
        st.success(f"Skenario '{nm}' disimpan ({len(st.session_state.scenarios)} skenario).")
    st.caption(f"Skenario tersimpan: {len(st.session_state.scenarios)} (simpan skenario perubahan durasi dan penundaan waktu mulai untuk pembahasan laporan).")

elif page == "Laporan":
    hero("Laporan Hasil Proyek", "Laporan otomatis dari hasil analisis aktif beserta ekspor PDF, Excel, dan CSV.")
    sc = st.session_state.scenarios
    if len(sc) < 3:
        st.warning(f"Baru {len(sc)} skenario simulasi tersimpan (minimal 3 diwajibkan: non-kritis, kritis diperpanjang, kritis dipercepat).")
    p = dict(proj)
    imgs = {"network": network_png(akey, "cpm"), "gantt": gantt_png(akey, "early", unit)}
    c1, c2, c3 = st.columns(3)
    c1.download_button("Unduh PDF", report.build_pdf(p, acts, cpm_r, pert_r, sc, imgs), "laporan_proyek.pdf", "application/pdf")
    c2.download_button("Unduh Excel", report.build_excel(p, acts, cpm_r, pert_r, sc), "laporan_proyek.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    c3.download_button("Unduh CSV (CPM)", pd.DataFrame(cpm_r["rows"]).to_csv(index=False), "laporan_cpm.csv", "text/csv")

    kesimpulan, rekomendasi = eng.conclusions_and_recommendations(p, cpm_r, pert_r, sc)
    st.subheader("1. Informasi Proyek")
    st.dataframe(pd.DataFrame(list(p.items()), columns=["Field", "Nilai"]), hide_index=True, width="stretch")

    st.subheader("2. Daftar Aktivitas dan Predecessor")
    st.dataframe(pd.DataFrame([{"ID": a["id"], "Aktivitas": a["name"],
                                "Predecessor": ", ".join(a["predecessors"]) or "-",
                                "Durasi CPM": a["duration"], "a": a["a"], "m": a["m"], "b": a["b"]}
                               for a in acts]), hide_index=True, width="stretch")

    st.subheader("3. Hasil CPM")
    st.dataframe(style_crit(slack_table(cpm_r)), hide_index=True, width="stretch")
    st.write(f"**Durasi total proyek:** {cpm_r['project_duration']} {unit}")

    st.subheader("4. Hasil PERT")
    z_txt = "-" if pert_r["z"] is None else f"{pert_r['z']:.4f}"
    st.write(f"**TEp:** {pert_r['TEp']:.2f} {unit} | **Varians:** {pert_r['project_var']:.4f} | "
             f"**SD:** {pert_r['project_sd']:.4f} | **Target (T):** {pert_r['target']} {unit} | "
             f"**Z:** {z_txt} | **P(selesai ≤ T):** {pert_r['prob']*100:.2f}%")
    st.dataframe(pd.DataFrame(pert_r["rows"]), hide_index=True, width="stretch")

    st.subheader("5. Jalur Kritis")
    st.dataframe(pd.DataFrame(cpm_r["path_info"]), hide_index=True, width="stretch")

    st.subheader("6. Gantt Chart (Jadwal Awal)")
    st.image(imgs["gantt"], width="stretch")

    st.subheader("7. Hasil Simulasi & 8. Perbandingan Jadwal (Pembahasan)")
    if sc:
        for s in sc:
            with st.expander(f"{s['name']} — {s['desc']}"):
                for line in (s.get("pembahasan") or s["analysis"]):
                    st.write("• " + line)
                st.dataframe(style_changed(pd.DataFrame(s["detail"])), hide_index=True, width="stretch")
    else:
        st.info("Belum ada skenario simulasi yang disimpan.")

    st.subheader("9. Kesimpulan dan Rekomendasi")
    st.markdown("**Kesimpulan**")
    for k, line in enumerate(kesimpulan, 1):
        st.write(f"{k}. {line}")
    st.markdown("**Rekomendasi**")
    for k, line in enumerate(rekomendasi, 1):
        st.write(f"{k}. {line}")
