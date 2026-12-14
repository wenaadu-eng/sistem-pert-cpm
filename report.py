"""Pembuatan laporan Excel / PDF dari hasil analisis yang sedang tampil."""
import io

import pandas as pd

import engine as eng

_MAP = {"→": "->", "Δ": "d", "≤": "<=", "≥": ">=", "σ": "sigma", "Σ": "Sum", "–": "-", "×": "x", "−": "-"}


def _s(x):
    t = str(x)
    for k, v in _MAP.items():
        t = t.replace(k, v)
    return t


def _esc(x):
    return _s(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def gantt_rows(cpm_r):
    rows = sorted(cpm_r["rows"], key=lambda r: (r["ES"], r["ID"]))
    return [{"Urutan": k + 1, "ID": r["ID"], "Aktivitas": r["Aktivitas"], "Start": r["ES"], "Finish": r["EF"],
             "Durasi": r["EF"] - r["ES"], "Slack": r["Slack"], "Kritis": r["Kritis"]} for k, r in enumerate(rows)]


def build_excel(proj, acts, cpm_r, pert_r, scenarios):
    buf = io.BytesIO()
    kesimpulan, rekomendasi = eng.conclusions_and_recommendations(proj, cpm_r, pert_r, scenarios)
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        pd.DataFrame(list(proj.items()), columns=["Field", "Nilai"]).to_excel(w, sheet_name="1. Informasi Proyek", index=False)
        pd.DataFrame([{"Aktivitas": a["id"], "Deskripsi": a["name"], "Pendahulu langsung": ", ".join(a["predecessors"]) or "-",
                       "Waktu (CPM)": a["duration"], "a": a["a"], "m": a["m"], "b": a["b"]} for a in acts]
                     ).to_excel(w, sheet_name="2. Aktivitas", index=False)
        pd.DataFrame(cpm_r["rows"]).to_excel(w, sheet_name="3. Hasil CPM", index=False)
        pd.DataFrame(pert_r["rows"]).to_excel(w, sheet_name="4. Hasil PERT", index=False)
        ring = [("Expected duration proyek (TEp)", round(pert_r["TEp"], 4)),
                ("Varians proyek", round(pert_r["project_var"], 4)),
                ("Std deviasi proyek", round(pert_r["project_sd"], 4)),
                ("Target (T)", pert_r["target"]),
                ("Z", None if pert_r["z"] is None else round(pert_r["z"], 4)),
                ("Probabilitas selesai <= T", round(pert_r["prob"], 4)),
                ("Jalur kritis PERT (dipakai)", " → ".join(pert_r["main_path"]))]
        pd.DataFrame(ring, columns=["Ukuran", "Nilai"]).to_excel(w, sheet_name="4b. Ringkasan PERT", index=False)
        pd.DataFrame(cpm_r["path_info"]).to_excel(w, sheet_name="5. Jalur Kritis", index=False)
        pd.DataFrame(gantt_rows(cpm_r)).to_excel(w, sheet_name="6. Gantt Chart", index=False)
        if scenarios:
            rs = []
            for s in scenarios:
                np_r = s.get("new_pert")
                row = {"Skenario": s["name"], "Perubahan": s["desc"],
                       "Durasi awal": s["summary"]["Durasi proyek"][0], "Durasi baru": s["summary"]["Durasi proyek"][1],
                       "Selisih durasi": s["summary"]["Selisih durasi"],
                       "Aktivitas kritis awal": s["summary"]["Jumlah aktivitas kritis"][0],
                       "Aktivitas kritis baru": s["summary"]["Jumlah aktivitas kritis"][1],
                       "Jalur kritis awal": " | ".join(s["summary"]["Jalur kritis lama"]),
                       "Jalur kritis baru": " | ".join(s["summary"]["Jalur kritis baru"]),
                       "Menjadi kritis": ", ".join(s["summary"]["Menjadi kritis"]) or "-",
                       "Tidak lagi kritis": ", ".join(s["summary"]["Tidak lagi kritis"]) or "-",
                       "Analisis": " ".join(s["analysis"]),
                       "Pembahasan": " ".join(s.get("pembahasan") or s["analysis"])}
                if np_r:
                    row["TEp baru"] = round(np_r["TEp"], 4)
                    row["Peluang <= T baru (%)"] = round(np_r["prob"] * 100, 2)
                rs.append(row)
            pd.DataFrame(rs).to_excel(w, sheet_name="7. Hasil Simulasi", index=False)
            for k, s in enumerate(scenarios, 1):
                pd.DataFrame(s["detail"]).to_excel(w, sheet_name=f"8. Banding Skenario {k}"[:31], index=False)
        kr_rows = [{"Bagian": "Kesimpulan", "No": i + 1, "Uraian": t} for i, t in enumerate(kesimpulan)]
        kr_rows += [{"Bagian": "Rekomendasi", "No": i + 1, "Uraian": t} for i, t in enumerate(rekomendasi)]
        pd.DataFrame(kr_rows).to_excel(w, sheet_name="9. Kesimpulan & Rekomendasi", index=False)
    return buf.getvalue()


def build_manual_template(proj, acts, target, unit, cpm_r=None, pert_r=None, include_key=False):
    """Lembar kerja Excel untuk perhitungan manual.

    Data aktivitas sudah terisi; kolom hasil (ES, EF, LS, LF, Slack, TE, Varians, Z, peluang)
    sengaja dikosongkan agar dihitung sendiri. Kunci jawaban sistem hanya disertakan
    bila include_key=True dan hasil CPM/PERT diberikan (sheet terpisah).
    """
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    HEAD = PatternFill("solid", fgColor="1F3B63")
    FILL_IN = PatternFill("solid", fgColor="FFF4C2")     # sel untuk diisi manual
    FILL_DATA = PatternFill("solid", fgColor="E8F0FA")   # data dari sistem
    FILL_HINT = PatternFill("solid", fgColor="F3F4F6")
    thin = Side(style="thin", color="B8C4D6")
    BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
    CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

    wb = Workbook()

    def sheet_table(ws, start_row, headers, rows, hints=None, input_cols=()):
        """Tulis tabel; kolom di input_cols berisi sel kosong berwarna kuning."""
        for c, h in enumerate(headers, 1):
            cell = ws.cell(row=start_row, column=c, value=h)
            cell.fill, cell.font, cell.alignment, cell.border = HEAD, Font(bold=True, color="FFFFFF"), CENTER, BORDER
        r0 = start_row + 1
        if hints:
            for c, h in enumerate(hints, 1):
                cell = ws.cell(row=r0, column=c, value=h)
                cell.fill, cell.font, cell.alignment, cell.border = FILL_HINT, Font(italic=True, size=8, color="555555"), CENTER, BORDER
            r0 += 1
        for k, row in enumerate(rows):
            for c, v in enumerate(row, 1):
                cell = ws.cell(row=r0 + k, column=c, value=v)
                cell.border, cell.alignment = BORDER, CENTER if c != 2 else Alignment(vertical="center", wrap_text=True)
                cell.fill = FILL_IN if c in input_cols else FILL_DATA
        return r0 + len(rows)

    def widths(ws, ws_widths):
        for i, w in enumerate(ws_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    # ---- Petunjuk
    ws = wb.active
    ws.title = "Petunjuk"
    lines = [
        ("LEMBAR KERJA PERHITUNGAN MANUAL PERT-CPM", True),
        (f"Proyek : {proj['name']} ({proj['id']})", False),
        (f"Satuan waktu : {unit}    |    Target waktu proyek T = {target} {unit}", False),
        ("", False),
        ("Cara memakai", True),
        ("1. Sel berwarna biru muda = data dari sistem (jangan diubah).", False),
        ("2. Sel berwarna kuning = diisi sendiri dari hasil perhitungan manual (boleh memakai rumus Excel).", False),
        ("3. Sheet 'CPM (isi manual)' memakai durasi tetap; sheet 'PERT (isi manual)' memakai TE sebagai durasi.", False),
        ("", False),
        ("Rumus ringkas", True),
        ("Forward pass  : ES = Max(EF pendahulu), aktivitas awal ES = 0;  EF = ES + Durasi", False),
        ("Backward pass : LF = Min(LS penerus), aktivitas akhir LF = EF proyek;  LS = LF - Durasi", False),
        ("Slack = LS - ES (= LF - EF);  aktivitas kritis jika Slack = 0", False),
        ("PERT : TE = (a + 4m + b) / 6;  SD = (b - a) / 6;  Varians = SD^2", False),
        ("TE proyek = jumlah TE jalur kritis;  Varians proyek = jumlah varians jalur kritis;  SD proyek = akar varians proyek", False),
        ("Z = (T - TE proyek) / SD proyek;  peluang selesai <= T dibaca dari tabel distribusi normal baku", False),
    ]
    for r, (t, bold) in enumerate(lines, 1):
        ws.cell(row=r, column=1, value=t).font = Font(bold=bold, size=14 if r == 1 else 11)
    ws.column_dimensions["A"].width = 120

    # ---- Data
    ws = wb.create_sheet("Data")
    ws["A1"] = "Data Aktivitas"
    ws["A1"].font = Font(bold=True, size=13)
    end = sheet_table(ws, 3, ["ID", "Deskripsi", "Pendahulu langsung", "Durasi CPM", "a", "m", "b"],
                      [[a["id"], a["name"], ", ".join(a["predecessors"]) or "-", a["duration"], a["a"], a["m"], a["b"]]
                       for a in acts])
    widths(ws, [8, 42, 20, 12, 8, 8, 8])

    # ---- CPM
    ws = wb.create_sheet("CPM (isi manual)")
    ws["A1"] = "Perhitungan CPM (durasi tetap)"
    ws["A1"].font = Font(bold=True, size=13)
    hints = ["", "", "", "", "Max EF pendahulu", "ES + D", "LF - D", "Min LS penerus", "LS - ES", "Slack = 0 ?"]
    end = sheet_table(ws, 3, ["ID", "Deskripsi", "Pendahulu", "Durasi", "ES", "EF", "LS", "LF", "Slack", "Kritis?"],
                      [[a["id"], a["name"], ", ".join(a["predecessors"]) or "-", a["duration"], None, None, None, None, None, None]
                       for a in acts], hints, input_cols=range(5, 11))
    ws.cell(row=end + 2, column=2, value="Durasi proyek (EF terbesar)").font = Font(bold=True)
    ws.cell(row=end + 2, column=5).fill = FILL_IN
    ws.cell(row=end + 3, column=2, value="Jalur kritis").font = Font(bold=True)
    ws.merge_cells(start_row=end + 3, start_column=5, end_row=end + 3, end_column=10)
    ws.cell(row=end + 3, column=5).fill = FILL_IN
    widths(ws, [8, 42, 14, 10, 12, 12, 12, 14, 10, 12])

    # ---- PERT
    ws = wb.create_sheet("PERT (isi manual)")
    ws["A1"] = "Perhitungan PERT (durasi = TE)"
    ws["A1"].font = Font(bold=True, size=13)
    hints = ["", "", "", "", "", "", "(a+4m+b)/6", "(b-a)/6", "SD^2", "Max EF pendahulu", "ES + TE", "LF - TE",
             "Min LS penerus", "LS - ES", "Slack = 0 ?"]
    end = sheet_table(ws, 3, ["ID", "Deskripsi", "Pendahulu", "a", "m", "b", "TE", "SD", "Varians", "ES", "EF", "LS", "LF",
                              "Slack", "Kritis?"],
                      [[a["id"], a["name"], ", ".join(a["predecessors"]) or "-", a["a"], a["m"], a["b"]] + [None] * 9
                       for a in acts],
                      hints, input_cols=range(7, 16))
    ws.cell(row=end + 2, column=2, value="Jalur kritis (berdasarkan TE)").font = Font(bold=True)
    ws.merge_cells(start_row=end + 2, start_column=7, end_row=end + 2, end_column=11)
    ws.cell(row=end + 2, column=7).fill = FILL_IN
    summ = [("TE proyek (jumlah TE jalur kritis)", None), ("Varians proyek (jumlah varians jalur kritis)", None),
            ("SD proyek (akar varians proyek)", None), (f"Target waktu T ({unit})", target),
            ("Z = (T - TE proyek) / SD proyek", None), ("Peluang selesai <= T (dari tabel Z)", None)]
    for k, (label, val) in enumerate(summ):
        r = end + 4 + k
        ws.cell(row=r, column=2, value=label).font = Font(bold=True)
        cell = ws.cell(row=r, column=7, value=val)
        cell.border, cell.alignment = BORDER, CENTER
        cell.fill = FILL_DATA if val is not None else FILL_IN
    widths(ws, [8, 42, 14, 7, 7, 7, 12, 10, 10, 12, 12, 12, 12, 10, 12])

    # ---- kunci jawaban (opsional)
    if include_key and cpm_r is not None and pert_r is not None:
        ws = wb.create_sheet("Kunci Sistem (CPM)")
        ws["A1"] = "Hasil sistem sebagai pembanding setelah menghitung manual"
        ws["A1"].font = Font(bold=True, size=13, color="B42318")
        cols = ["ID", "Aktivitas", "Predecessor", "Durasi", "ES", "EF", "LS", "LF", "Slack", "Kritis"]
        sheet_table(ws, 3, cols, [[r[c] for c in cols] for r in cpm_r["rows"]])
        ws.cell(row=len(cpm_r["rows"]) + 6, column=2, value=f"Durasi proyek: {cpm_r['project_duration']} {unit}")
        for k, p in enumerate(cpm_r["path_info"]):
            ws.cell(row=len(cpm_r["rows"]) + 7 + k, column=2, value=f"Jalur kritis: {p['Jalur']} (durasi {p['Durasi']})")
        widths(ws, [8, 42, 14, 10, 8, 8, 8, 8, 8, 10])
        ws = wb.create_sheet("Kunci Sistem (PERT)")
        cols = ["ID", "Aktivitas", "a", "m", "b", "TE", "Varians", "Std Dev", "ES", "EF", "LS", "LF", "Slack", "Kritis PERT"]
        sheet_table(ws, 1, cols, [[r[c] for c in cols] for r in pert_r["rows"]])
        base = len(pert_r["rows"]) + 4
        z = "-" if pert_r["z"] is None else round(pert_r["z"], 4)
        for k, (label, val) in enumerate([("TE proyek", round(pert_r["TEp"], 4)), ("Varians proyek", round(pert_r["project_var"], 4)),
                                          ("SD proyek", round(pert_r["project_sd"], 4)), ("Target T", pert_r["target"]),
                                          ("Z", z), ("Peluang selesai <= T", round(pert_r["prob"], 4)),
                                          ("Jalur kritis PERT", " -> ".join(pert_r["main_path"]))]):
            ws.cell(row=base + k, column=2, value=label).font = Font(bold=True)
            ws.cell(row=base + k, column=3, value=val)
        widths(ws, [8, 42, 8, 8, 8, 10, 10, 10, 8, 8, 8, 8, 8, 12])

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def build_pdf(proj, acts, cpm_r, pert_r, scenarios, images=None):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.utils import ImageReader
    from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    images = images or {}
    st = getSampleStyleSheet()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=30, rightMargin=30, topMargin=30, bottomMargin=30)
    el = []

    def tbl(rows, font=7):
        if not rows:
            return
        cols = list(rows[0].keys())
        data = [[_s(c) for c in cols]] + [[_s(r[c]) for c in cols] for r in rows]
        t = Table(data, repeatRows=1)
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3b63")),
                               ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                               ("FONTSIZE", (0, 0), (-1, -1), font), ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                               ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5fa")])]))
        el.append(t)
        el.append(Spacer(1, 10))

    def img(png, maxw=770, maxh=450):
        w, h = ImageReader(io.BytesIO(png)).getSize()
        sc = min(maxw / w, maxh / h)
        el.append(Image(io.BytesIO(png), w * sc, h * sc))
        el.append(Spacer(1, 8))

    def para(text, style="Normal"):
        el.append(Paragraph(_esc(text), st[style]))

    para("Laporan Hasil Proyek", "Title")
    para("1. Informasi Proyek", "Heading2")
    tbl([{"Field": k, "Nilai": v} for k, v in proj.items()], 9)
    para("2. Daftar Aktivitas dan Predecessor", "Heading2")
    tbl([{"Aktivitas": a["id"], "Deskripsi": a["name"], "Pendahulu": ", ".join(a["predecessors"]) or "-",
          "Waktu CPM": a["duration"], "a": a["a"], "m": a["m"], "b": a["b"]} for a in acts])
    para("3. Hasil CPM", "Heading2")
    tbl(cpm_r["rows"])
    para(f"Durasi proyek: {cpm_r['project_duration']} {proj['unit']}")
    el.append(PageBreak())
    para("4. Hasil PERT", "Heading2")
    tbl(pert_r["rows"], 6)
    z = "-" if pert_r["z"] is None else f"{pert_r['z']:.4f}"
    para(f"TEp = {pert_r['TEp']:.2f} {proj['unit']}; varians = {pert_r['project_var']:.4f}; sigma = {pert_r['project_sd']:.4f}; "
         f"T = {pert_r['target']} {proj['unit']}; Z = {z}; P(selesai <= T) = {pert_r['prob']*100:.2f}%")
    para("Jalur kritis PERT: " + "; ".join(p["Jalur"] for p in pert_r["path_info"]))
    para("5. Jalur Kritis", "Heading2")
    tbl(cpm_r["path_info"], 8)
    if images.get("network"):
        el.append(PageBreak())
        para("Jaringan Proyek (AON)", "Heading3")
        img(images["network"])
    if images.get("gantt"):
        el.append(PageBreak())
        para("6. Gantt Chart (Jadwal Awal)", "Heading2")
        img(images["gantt"])
    else:
        para("6. Gantt Chart (Jadwal Awal)", "Heading2")
    tbl(gantt_rows(cpm_r), 7)
    if scenarios:
        el.append(PageBreak())
        para("7. Hasil Simulasi", "Heading2")
        sim_rows = []
        for s in scenarios:
            row = {"Skenario": s["name"], "Perubahan": s["desc"],
                   "Durasi awal": s["summary"]["Durasi proyek"][0],
                   "Durasi baru": s["summary"]["Durasi proyek"][1],
                   "Selisih": s["summary"]["Selisih durasi"],
                   "Kritis awal/baru": f"{s['summary']['Jumlah aktivitas kritis'][0]} -> {s['summary']['Jumlah aktivitas kritis'][1]}"}
            if s.get("new_pert"):
                row["TEp baru"] = round(s["new_pert"]["TEp"], 2)
                row["P(<=T) baru"] = f"{s['new_pert']['prob']*100:.1f}%"
            sim_rows.append(row)
        tbl(sim_rows, 7)
        para("8. Perbandingan Jadwal dan Pembahasan", "Heading2")
        for s in scenarios:
            para(f"{s['name']} - {s['desc']}", "Heading3")
            para("Jalur kritis awal: " + "; ".join(s["summary"]["Jalur kritis lama"]))
            para("Jalur kritis baru: " + "; ".join(s["summary"]["Jalur kritis baru"]))
            for line in (s.get("pembahasan") or s["analysis"]):
                para("• " + line)
            changed_rows = [d for d in s["detail"] if d["Δ Start"] or d["Δ Finish"] or d["Δ Slack"]
                            or d["Durasi lama"] != d["Durasi baru"]]
            tbl(changed_rows or s["detail"], 6)
            if s.get("gantt_png"):
                img(s["gantt_png"], maxh=360)
    else:
        para("7. Hasil Simulasi", "Heading2")
        para("Belum ada skenario simulasi yang disimpan.")
        para("8. Perbandingan Jadwal", "Heading2")
        para("Belum ada perbandingan jadwal karena simulasi belum dijalankan/disimpan.")

    kesimpulan, rekomendasi = eng.conclusions_and_recommendations(proj, cpm_r, pert_r, scenarios)
    para("9. Kesimpulan dan Rekomendasi", "Heading2")
    para("Kesimpulan:", "Heading3")
    for k, line in enumerate(kesimpulan, 1):
        para(f"{k}. {line}")
    para("Rekomendasi:", "Heading3")
    for k, line in enumerate(rekomendasi, 1):
        para(f"{k}. {line}")

    doc.build(el)
    return buf.getvalue()
