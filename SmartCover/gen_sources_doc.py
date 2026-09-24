from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTPUT = r"C:\Users\C24384\Documents\projects\Smart Cover Sensor\SmartCover\Data Quality Tracker- SmartCover-Data-Sources.docx"

HEADER_BG = "1C1C2E"
ROW_GRAY   = "F3F2F1"
WHITE      = "FFFFFF"

LOCAL_TABLES = [
    ("wwip_api_smartcover",
     r"E:\processed\api_vendors\smartcover\wwip_api_smartcover\  (Folder.Files — parquet; filtered to files starting with 'wwip_api')"),
    ("wwip_api_smartcover_site_metadata",
     r"E:\processed\api_vendors\smartcover\wwip_api_smartcover_site_metadata\  (Folder.Files — parquet; filtered to rows where description starts with 'MH_' or 'LM_')"),
    ("wwip_api_smartcover_site_metadata (2)",
     r"E:\processed\api_vendors\smartcover\wwip_api_smartcover_site_metadata\  (Folder.Files — parquet; duplicate of site_metadata without the MH_/LM_ row filter — used for unfiltered site lookups)"),
    ("Manholes",
     r"E:\landing\GIS Database\01_Infrastructure\Sewer_Network\Manholes.csv  (Csv.Document / File.Contents — 74-column GIS manhole inventory)"),
    ("A_LONG_YRyyW_AllSCsites",
     r"E:\processed\data_quaility_checker\dqs_smartcover_output\A_LONG_YRyyW_AllSCsites.csv  (Csv.Document — weekly DQS scores per site, 11 columns)"),
    ("Detail_DQS_Components_AllSCsites",
     r"E:\processed\data_quaility_checker\dqs_smartcover_output\Detail_DQS_Components_AllSCsites.csv  (Csv.Document — per-week DQS component breakdown: flatline, spike, uptime, 17 columns)"),
]

DYNAMIC_TABLES = [
    ("Last Refresh Date/Time",
     "Computed at refresh time via DateTime.LocalNow() — no external source"),
]

def set_cell_bg(cell, hex_color: str):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  hex_color)
    tcPr.append(shd)

def add_table(doc, rows, col_widths=(2.5, 4.0)):
    tbl = doc.add_table(rows=1 + len(rows), cols=2)
    tbl.style = "Table Grid"

    # Header
    hdr = tbl.rows[0]
    for i, text in enumerate(("Table", "File / Path / Detail")):
        c = hdr.cells[i]
        c.width = Inches(col_widths[i])
        set_cell_bg(c, HEADER_BG)
        run = c.paragraphs[0].add_run(text)
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(10)

    # Data rows
    for idx, (name, detail) in enumerate(rows):
        row = tbl.rows[idx + 1]
        bg  = ROW_GRAY if idx % 2 == 1 else WHITE
        for i, text in enumerate((name, detail)):
            c = row.cells[i]
            c.width = Inches(col_widths[i])
            set_cell_bg(c, bg)
            run = c.paragraphs[0].add_run(text)
            run.font.size = Pt(9)

doc = Document()

# Title
doc.add_heading("Data Quality Tracker- SmartCover — Data Sources", 0)

# Local / E: Drive
doc.add_heading("Local / E: Drive", 1)
add_table(doc, LOCAL_TABLES)

# Dynamic
doc.add_heading("Dynamic", 1)
add_table(doc, DYNAMIC_TABLES)

# Notes
doc.add_heading("Notes", 1)
notes = [
    "All Local/E: Drive parquet folders are read via Folder.Files() — Power BI loads all files in the folder and merges them. Ensure the E: drive is mounted before refreshing.",
    "wwip_api_smartcover_site_metadata (2) is a second query against the same folder as wwip_api_smartcover_site_metadata but without the MH_/LM_ description filter. It appears to be used for broader site-level joins.",
    "The DQS CSV outputs (A_LONG_YRyyW_AllSCsites and Detail_DQS_Components_AllSCsites) live under E:\\processed\\data_quaility_checker\\dqs_smartcover_output\\ — note the intentional misspelling 'quaility' in the folder name matches the actual path.",
    "Manholes.csv comes from the GIS Database landing zone (E:\\landing\\GIS Database\\...) — confirm with GIS team if the file is refreshed on a schedule.",
    "No SharePoint, Dataflow, Network Share, SQL, or Web sources were found in this semantic model.",
]
for note in notes:
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(note).font.size = Pt(10)

doc.save(OUTPUT)
print(f"Saved: {OUTPUT}")
