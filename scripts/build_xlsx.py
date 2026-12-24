#!/usr/bin/env python3
"""Write adani_database_sourced.xlsx from adani_database.csv. No dependencies.

The workbook is the same table for people who open it in a spreadsheet. The
header row is frozen and filterable, and the year and the coordinates are
numbers so they sort.

Run:  python3 scripts/build_xlsx.py          # write the workbook
      python3 scripts/build_xlsx.py --check  # fail if it differs from the CSV
"""
import csv
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "adani_database.csv"
XLSX = ROOT / "adani_database_sourced.xlsx"
NUMERIC = {"Year", "Latitude", "Longitude"}
WIDTH = {"Project/Location": 38, "Support_Note": 50, "Details": 60, "Source_URLs": 60, "Source_Note": 45}
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006"
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'


def table():
    with CSV.open(newline="", encoding="utf-8") as fh:
        return list(csv.reader(fh))


def col(n):
    """1 -> A, 27 -> AA."""
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def sheet(rows):
    header = rows[0]
    out = []
    for i, row in enumerate(rows, 1):
        cells = []
        for j, v in enumerate(row, 1):
            ref = f"{col(j)}{i}"
            if i > 1 and header[j - 1] in NUMERIC and v:
                float(v)
                cells.append(f'<c r="{ref}"><v>{v}</v></c>')
            else:
                style = ' s="1"' if i == 1 else ""
                cells.append(f'<c r="{ref}"{style} t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>')
        out.append(f'<row r="{i}">{"".join(cells)}</row>')
    cols = "".join(f'<col min="{j}" max="{j}" width="{WIDTH.get(h, 20)}" customWidth="1"/>' for j, h in enumerate(header, 1))
    dims = f"A1:{col(len(header))}{len(rows)}"
    return (f'{HEAD}<worksheet xmlns="{MAIN}"><dimension ref="{dims}"/>'
            '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
            f'<cols>{cols}</cols><sheetData>{"".join(out)}</sheetData><autoFilter ref="{dims}"/></worksheet>')


def build(rows):
    parts = {
        "[Content_Types].xml": f'{HEAD}<Types xmlns="{PKG}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>',
        "_rels/.rels": f'{HEAD}<Relationships xmlns="{PKG}/relationships"><Relationship Id="rId1" Type="{REL}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": f'{HEAD}<workbook xmlns="{MAIN}" xmlns:r="{REL}"><sheets><sheet name="Projects" sheetId="1" r:id="rId1"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": f'{HEAD}<Relationships xmlns="{PKG}/relationships"><Relationship Id="rId1" Type="{REL}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="{REL}/styles" Target="styles.xml"/></Relationships>',
        "xl/styles.xml": f'{HEAD}<styleSheet xmlns="{MAIN}"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>',
        "xl/worksheets/sheet1.xml": sheet(rows),
    }
    with zipfile.ZipFile(XLSX, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in parts.items():
            info = zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, text)


def read():
    """The rows in the workbook as this script writes them."""
    ns = {"m": MAIN}
    with zipfile.ZipFile(XLSX) as z:
        root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    width = None
    out = []
    for row in root.iterfind("m:sheetData/m:row", ns):
        cells = {}
        for c in row.iterfind("m:c", ns):
            letters = re.match(r"[A-Z]+", c.get("r")).group()
            n = 0
            for ch in letters:
                n = n * 26 + ord(ch) - 64
            t = c.find("m:is/m:t", ns)
            v = c.find("m:v", ns)
            cells[n] = (t.text if t is not None else v.text if v is not None else "") or ""
        width = width or max(cells)
        out.append([cells.get(j, "") for j in range(1, max(width, max(cells, default=0)) + 1)])
    return out


def main():
    rows = table()
    if "--check" not in sys.argv[1:]:
        build(rows)
        print(f"wrote {XLSX.name} ({len(rows) - 1} rows)")
        return
    have = read()
    bad = [i for i in range(max(len(rows), len(have)))
           if i >= len(rows) or i >= len(have) or rows[i] != have[i]]
    if bad:
        print(f"FAIL - {XLSX.name} differs from adani_database.csv in {len(bad)} rows, first at line {bad[0] + 1}")
        print("Run: python3 scripts/build_xlsx.py")
        sys.exit(1)
    print(f"PASS - {XLSX.name} matches adani_database.csv ({len(rows) - 1} rows)")


if __name__ == "__main__":
    main()
