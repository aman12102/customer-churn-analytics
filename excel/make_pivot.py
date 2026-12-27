"""Create a workbook with a real PivotTable. Needs LibreOffice and its Python (uno).
Run from the project folder:  /usr/bin/python3 excel/make_pivot.py
"""
import csv
import os
import subprocess
import time

import uno
from com.sun.star.beans import PropertyValue


def prop(name, value):
    p = PropertyValue()
    p.Name, p.Value = name, value
    return p


office = subprocess.Popen(["soffice", "--headless", "--accept=pipe,name=pivot;urp;"])
try:
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    for _ in range(60):
        try:
            ctx = resolver.resolve("uno:pipe,name=pivot;urp;StarOffice.ComponentContext")
            break
        except Exception:
            time.sleep(0.5)
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desktop.loadComponentFromURL("private:factory/scalc", "_blank", 0, (prop("Hidden", True),))
    data = doc.Sheets.getByIndex(0)
    data.Name = "Data"
    with open("powerbi/customers_scored.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    cols = ["row_id", "complaint", "activity", "plan", "churned"]
    table = [tuple(cols)] + [tuple(int(r[c]) if c in ("row_id", "churned") else r[c] for c in cols) for r in rows]
    source = data.getCellRangeByPosition(0, 0, len(cols) - 1, len(table) - 1)
    source.setDataArray(tuple(table))
    doc.Sheets.insertNewByName("Pivot", 1)
    sheet = doc.Sheets.getByName("Pivot")
    pivots = sheet.getDataPilotTables()
    d = pivots.createDataPilotDescriptor()
    d.setSourceRange(source.getRangeAddress())
    fields = d.getDataPilotFields()
    enum = lambda kind, v: uno.Enum("com.sun.star.sheet." + kind, v)
    fields.getByIndex(1).Orientation = enum("DataPilotFieldOrientation", "ROW")
    fields.getByIndex(2).Orientation = enum("DataPilotFieldOrientation", "COLUMN")
    value = fields.getByIndex(4)
    value.Orientation = enum("DataPilotFieldOrientation", "DATA")
    value.Function = enum("GeneralFunction", "AVERAGE")
    pivots.insertNewByName("ChurnPivot", sheet.getCellByPosition(0, 2).getCellAddress(), d)
    sheet.getCellByPosition(0, 0).setString("Churn rate (average of churned) by complaint and activity")
    url = uno.systemPathToFileUrl(os.path.abspath("excel/churn_pivot.xlsx"))
    doc.storeToURL(url, (prop("FilterName", "Calc MS Excel 2007 XML"),))
    doc.close(True)
finally:
    office.terminate()
