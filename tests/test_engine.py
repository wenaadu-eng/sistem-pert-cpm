import json, os, sys, pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import engine as e

def A(i, preds, d, a=None, m=None, b=None):
    return dict(id=i, name=i, predecessors=preds, duration=d,
                a=d if a is None else a, m=d if m is None else m, b=d if b is None else b)

# contoh dari soal UAS
SOAL = [A("A", [], 3), A("B", ["A"], 4), A("C", ["A"], 3), A("D", ["B"], 5)]

def test_contoh_soal():
    r = e.cpm(SOAL)
    t = {x["ID"]: x for x in r["rows"]}
    assert r["project_duration"] == 12
    assert (t["C"]["ES"], t["C"]["EF"], t["C"]["LS"], t["C"]["LF"], t["C"]["Slack"]) == (3, 6, 9, 12, 6)  # C aktivitas akhir -> LF = durasi proyek
    assert [x for x in t if t[x]["Kritis"] == "Ya"] == ["A", "B", "D"]
    assert r["path_info"] == [{"Jalur": "A → B → D", "Durasi": 12}]

def test_multi_start_end_dan_multi_jalur_kritis():
    acts = [A("A", [], 2), A("B", [], 2), A("C", ["A"], 3), A("D", ["B"], 3)]
    r = e.cpm(acts)
    assert r["project_duration"] == 5 and len(r["paths"]) == 2
    assert all(p["Durasi"] == r["project_duration"] for p in r["path_info"])

def test_siklus_ditolak():
    acts = [A("A", ["C"], 1), A("B", ["A"], 1), A("C", ["B"], 1)]
    assert any("siklus" in x for x in e.validate_activities(acts))

def test_validasi_input():
    assert any("negatif" in x for x in e.validate_activities([A("A", [], -1)]))
    assert any("tidak ditemukan" in x for x in e.validate_activities([A("A", ["Z"], 1)]))
    assert any("duplikat" in x for x in e.validate_activities([A("A", [], 1), A("A", [], 2)]))
    assert any("a <= m <= b" in x for x in e.validate_activities([A("A", [], 3, 5, 3, 4)]))
    assert any("dirinya" in x for x in e.validate_activities([A("A", ["A"], 1)]))

def test_pert_rumus():
    acts = [A("A", [], 5, 2, 5, 14)]  # TE = (2+20+14)/6 = 6 ; var = (12/6)^2 = 4
    p = e.pert(acts, 8)
    assert p["TEp"] == pytest.approx(6) and p["project_var"] == pytest.approx(4)
    assert p["z"] == pytest.approx(1.0) and p["prob"] == pytest.approx(0.8413, abs=1e-4)

def test_jalur_kritis_sama_dengan_durasi_proyek_sample():
    d = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "sample_project.json")))
    r = e.cpm(d["activities"])
    assert r["project_duration"] == 49
    assert all(p["Durasi"] == 49 for p in r["path_info"])

def _sample():
    d = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "sample_project.json")))
    return d["activities"]

def test_skenario_nonkritis_kecil_tidak_ubah_durasi():
    acts = _sample(); base = e.cpm(acts)
    new = e.cpm(e.apply_changes(acts, {"J": {"duration": 8}}))  # slack J = 5 -> aman
    assert new["project_duration"] == base["project_duration"]

def test_skenario_kritis_diperpanjang():
    acts = _sample(); base = e.cpm(acts)
    new = e.cpm(e.apply_changes(acts, {"G": {"duration": 13}}))
    assert new["project_duration"] == base["project_duration"] + 3

def test_skenario_percepatan_jalur_lain_jadi_kritis():
    acts = _sample(); base = e.cpm(acts)
    new = e.cpm(e.apply_changes(acts, {"I": {"duration": 4}}))  # H punya slack 1 -> H & jalur H kritis
    s, _ = e.compare(base, new)
    assert new["project_duration"] == 48 and "H" in s["Menjadi kritis"]


# ---- contoh dosen (materi Meet 6: Konstruksi Rumah Sakit)
def _rs():
    d = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "contoh_rumah_sakit.json")))
    return d["activities"]

def test_contoh_dosen_cpm_sama_dengan_slide():
    r = e.cpm(_rs())
    t = {x["ID"]: (x["ES"], x["EF"], x["LS"], x["LF"], x["Slack"], x["Kritis"]) for x in r["rows"]}
    assert t == {"A": (0, 2, 0, 2, 0, "Ya"), "B": (0, 3, 1, 4, 1, "Tidak"), "C": (2, 4, 2, 4, 0, "Ya"),
                 "D": (3, 7, 4, 8, 1, "Tidak"), "E": (4, 8, 4, 8, 0, "Ya"), "F": (4, 7, 10, 13, 6, "Tidak"),
                 "G": (8, 13, 8, 13, 0, "Ya"), "H": (13, 15, 13, 15, 0, "Ya")}
    assert r["project_duration"] == 15 and r["paths"] == [["A", "C", "E", "G", "H"]]

def test_contoh_dosen_pert_variabilitas():
    p = e.pert(_rs(), 18)
    assert p["TEp"] == pytest.approx(15)
    assert [round(p["var"][i], 2) for i in "ABCDEFGH"] == [0.11, 0.11, 0.11, 0.44, 1.0, 1.78, 1.78, 0.11]
    assert p["project_var"] == pytest.approx(3.1111, abs=1e-4)


# ---- lembar kerja manual (Excel): kolom hasil harus kosong, kunci hanya bila diminta
def test_lembar_kerja_manual_kolom_hasil_kosong():
    import io
    from openpyxl import load_workbook
    import report
    d = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "sample_project.json")))
    acts, proj = d["activities"], d["project"]
    wb = load_workbook(io.BytesIO(report.build_manual_template(proj, acts, 52, "hari")))
    assert wb.sheetnames == ["Petunjuk", "Data", "CPM (isi manual)", "PERT (isi manual)"]
    cpm_ws, pert_ws = wb["CPM (isi manual)"], wb["PERT (isi manual)"]
    n = len(acts)
    # baris 3 = header, baris 4 = petunjuk rumus, data mulai baris 5
    assert [cpm_ws.cell(row=5 + k, column=1).value for k in range(n)] == [a["id"] for a in acts]
    assert all(cpm_ws.cell(row=5 + k, column=c).value is None for k in range(n) for c in range(5, 11))
    assert all(pert_ws.cell(row=5 + k, column=c).value is None for k in range(n) for c in range(7, 16))
    # tidak ada nilai hasil CPM bocor ke sheet mana pun tanpa kunci
    assert not any(s.startswith("Kunci") for s in wb.sheetnames)


def test_lembar_kerja_manual_dengan_kunci():
    import io
    from openpyxl import load_workbook
    import report
    d = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "sample_project.json")))
    acts, proj = d["activities"], d["project"]
    c, p = e.cpm(acts), e.pert(acts, 52)
    wb = load_workbook(io.BytesIO(report.build_manual_template(proj, acts, 52, "hari", c, p, include_key=True)))
    assert "Kunci Sistem (CPM)" in wb.sheetnames and "Kunci Sistem (PERT)" in wb.sheetnames
    key = wb["Kunci Sistem (CPM)"]
    assert key.cell(row=len(acts) + 6, column=2).value == "Durasi proyek: 49 hari"


def test_engine_tidak_lagi_memuat_langkah_hitung_manual():
    for nama in ("forward_steps", "backward_steps", "z_lookup", "z_table"):
        assert not hasattr(e, nama)


def test_laporan_excel_pdf_dan_visualisasi():
    import io
    import matplotlib.pyplot as plt
    from openpyxl import load_workbook
    import report
    import viz

    d = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "sample_project.json")))
    acts, proj = d["activities"], d["project"]
    c = e.cpm(acts)
    p = e.pert(acts, 52)
    new_acts = e.apply_changes(acts, {"G": {"duration": 13, "a": 10.4, "m": 13, "b": 18.2}})
    nc, np_ = e.cpm(new_acts), e.pert(new_acts, 52)
    summary, detail = e.compare(c, nc)
    sc = [dict(
        name="Perpanjang kritis", desc="G: 10 -> 13", summary=summary, detail=detail,
        analysis=e.narrative(summary, ["G"]),
        new_pert={"TEp": np_["TEp"], "project_var": np_["project_var"],
                  "project_sd": np_["project_sd"], "z": np_["z"], "prob": np_["prob"]},
    )]

    net_fig = viz.network_fig(c, mode="full")
    net_fw = viz.network_fig(c, mode="forward")
    gantt_fig = viz.gantt_fig(c)
    imgs = {"network": viz.fig_png(net_fig, 80), "gantt": viz.fig_png(gantt_fig, 80)}
    assert viz.fig_png(net_fw, 80).startswith(b"\x89PNG")
    plt.close(net_fig)
    plt.close(net_fw)
    plt.close(gantt_fig)

    wb = load_workbook(io.BytesIO(report.build_excel(proj, acts, c, p, sc)))
    assert "9. Kesimpulan & Rekomendasi" in wb.sheetnames
    assert "7. Hasil Simulasi" in wb.sheetnames

    pdf_bytes = report.build_pdf(proj, acts, c, p, sc, imgs)
    assert pdf_bytes.startswith(b"%PDF")


def test_skenario_undur_waktu_mulai_durasi_tetap():
    acts = _sample()
    base = e.cpm(acts)

    # Non-kritis J (ES=29, D=5, Slack=5) diundur ke 32 -> durasi tetap 5, proyek tetap 49, slack jadi 2
    nc_nonk = e.cpm(acts, min_start={"J": 32})
    assert nc_nonk["project_duration"] == 49
    s1, d1 = e.compare(base, nc_nonk)
    row_j = next(r for r in d1 if r["ID"] == "J")
    assert row_j["Durasi lama"] == row_j["Durasi baru"] == 5
    assert (row_j["ES lama"], row_j["ES baru"], row_j["Slack baru"]) == (29, 32, 2)
    disc1 = " ".join(e.simulation_discussion(base, nc_nonk, s1, d1, min_start={"J": 32}))
    assert "TETAP" in disc1 and "slack" in disc1.lower()

    # Kritis D (ES=8, D=4, Slack=0) diundur ke 10 -> durasi tetap 4, proyek bergeser 49 -> 51
    nc_krit = e.cpm(acts, min_start={"D": 10})
    assert nc_krit["project_duration"] == 51
    s2, d2 = e.compare(base, nc_krit)
    row_d = next(r for r in d2 if r["ID"] == "D")
    assert row_d["Durasi lama"] == row_d["Durasi baru"] == 4
    assert nc_krit["paths"] == [["D", "F", "G", "I", "K", "N", "O", "P"]]
    disc2 = " ".join(e.simulation_discussion(base, nc_krit, s2, d2, min_start={"D": 10}))
    assert "bergeser mundur" in disc2 and "jalur kritis" in disc2.lower()
