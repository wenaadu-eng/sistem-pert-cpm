import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from streamlit.testing.v1 import AppTest

APP = os.path.join(os.path.dirname(__file__), "..", "app.py")
MENU = ["Dashboard", "Manajemen Proyek", "Data Aktivitas", "Jaringan Proyek", "Analisis CPM",
        "Analisis PERT", "Gantt Chart", "Simulasi", "Laporan"]


def _teks(at):
    """Semua teks yang tampil di halaman (markdown, kode, subheader, caption)."""
    out = [m.value for m in at.markdown] + [c.value for c in at.code]
    out += [s.value for s in at.subheader] + [c.value for c in at.caption]
    return "\n".join(map(str, out))


def test_semua_halaman_tanpa_error():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    for m in MENU:
        at.sidebar.radio[0].set_value(m).run()
        assert not at.exception, (m, at.exception)


def test_tidak_ada_langkah_hitung_manual_di_layar():
    at = AppTest.from_file(APP, default_timeout=60).run()
    for m in ("Analisis CPM", "Analisis PERT"):
        at.sidebar.radio[0].set_value(m).run()
        t = _teks(at)
        for terlarang in ("Perhitungan Forward", "Perhitungan Backward", "Tahap 1", "Tahap 11",
                          "Cara membaca Tabel Z", "ES A = 0 (aktivitas awal)"):
            assert terlarang not in t, (m, terlarang)


def test_data_tidak_valid_tidak_crash():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.session_state["activities"] = [dict(id="A", name="x", predecessors=["Z"], duration=1, a=1, m=1, b=1)]
    for m in MENU:
        at.sidebar.radio[0].set_value(m).run()
        assert not at.exception, (m, at.exception)
