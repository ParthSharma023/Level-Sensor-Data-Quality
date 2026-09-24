from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# Title
doc.add_heading("Data Quality Tracker- ADS — Data Sources", 0)

def shade_cell(cell, fill_hex):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)

def add_source_table(doc, rows):
    """rows: list of (table_name, detail) tuples"""
    tbl = doc.add_table(rows=1, cols=2)
    tbl.style = "Table Grid"

    # Header
    hdr = tbl.rows[0].cells
    hdr[0].text = "Table"
    hdr[1].text = "File / Path / Detail"
    for i, cell in enumerate(hdr):
        shade_cell(cell, "1C1C2E")
        run = cell.paragraphs[0].runs[0]
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    alt_colors = ["FFFFFF", "F3F2F1"]
    for idx, (name, detail) in enumerate(rows):
        row = tbl.add_row().cells
        row[0].text = name
        row[1].text = detail
        fill = alt_colors[idx % 2]
        shade_cell(row[0], fill)
        shade_cell(row[1], fill)

    # Column widths
    for row in tbl.rows:
        row.cells[0].width = Inches(2.5)
        row.cells[1].width = Inches(4.0)

    doc.add_paragraph()  # spacer

# ── Local / E: Drive ──────────────────────────────────────────────────────────
doc.add_heading("Local / E: Drive", 1)
add_source_table(doc, [
    (
        "wwip_api_ads",
        r"E:\processed\api_vendors\ads\wwip_api_ads"
        "\n(Parquet folder; loaded via Folder.Files)"
    ),
    (
        "wwip_api_ads_site_metadata",
        r"E:\processed\api_vendors\ads\wwip_api_ads_site_metadata"
        "\n(Parquet folder; loaded via Folder.Files)"
    ),
    (
        "Manholes",
        r"E:\landing\GIS Database\01_Infrastructure\Sewer_Network\Manholes.csv"
        "\n(CSV; 74 columns; loaded via Csv.Document / File.Contents)"
    ),
])

# ── Local / C: Drive (OneDrive – another user) ───────────────────────────────
doc.add_heading("Local / C: Drive (OneDrive)", 1)
add_source_table(doc, [
    (
        "Detail_DQS_Components_AllSCsites",
        r"C:\Users\C22428\OneDrive - City of Houston\General - HWP-AIAP-TEAM"
        r"\Working\Sateesh\000_Sateesh_Deliverables\79_ADS_Data_Quality_Tracker"
        r"\Detail_DQS_Components_AllADSsites.csv"
        "\n(CSV; 17 columns; hardcoded path on user C22428's machine)"
    ),
    (
        "A_LONG_YRyyW_AllSCsites",
        r"C:\Users\C22428\OneDrive - City of Houston\General - HWP-AIAP-TEAM"
        r"\Working\Sateesh\000_Sateesh_Deliverables\79_ADS_Data_Quality_Tracker"
        r"\A_LONG_YRyyW_AllADSsites.csv"
        "\n(CSV; 11 columns; hardcoded path on user C22428's machine)"
    ),
])

# ── Dynamic ───────────────────────────────────────────────────────────────────
doc.add_heading("Dynamic", 1)
add_source_table(doc, [
    (
        "Last Refresh Date/Time",
        "Computed at refresh time using DateTime.LocalNow() — no external source"
    ),
])

# ── Notes ─────────────────────────────────────────────────────────────────────
doc.add_heading("Notes", 1)
notes = [
    "The two CSV tables (Detail_DQS_Components_AllSCsites and A_LONG_YRyyW_AllSCsites) "
    "are hardcoded to C:\\Users\\C22428\\... — a path on a different user's machine (C22428, "
    "identified as Sateesh). These files will NOT load on any other machine unless the path "
    "is updated or the files are published to a shared location.",

    "The Manholes CSV maps to the known E: drive location: "
    "E:\\landing\\GIS Database (corresponds to houtx.sharepoint.com/sites/Ready-to-ConsumeDataWarehouse/"
    "Shared Documents/General/GIS Database/).",

    "The wwip_api_ads and wwip_api_ads_site_metadata parquet folders are part of the "
    "standard Smart Cover Sensor E:\\processed\\api_vendors\\ads\\ pipeline.",

    "Auto-generated Power BI date tables (LocalDateTable_*, DateTableTemplate_*) "
    "were excluded — they have no external source.",
]
for note in notes:
    p = doc.add_paragraph(style="List Bullet")
    p.text = note

out_path = r"C:\Users\C24384\Documents\projects\Smart Cover Sensor\ADS\Data Quality Tracker- ADS-Data-Sources.docx"
doc.save(out_path)
print(f"Saved: {out_path}")
