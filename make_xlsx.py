import csv, os
from openpyxl import Workbook
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font, Alignment, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
LABELS = ["CONCEIVABILITY","LEIBNIZ_LAW","PARSIMONY","COMPOSITION","COUNTEREXAMPLE","EXCLUSION"]

rows = list(csv.DictReader(open(os.path.join(HERE,'arguments.csv'))))

wb = Workbook()
ws = wb.active
ws.title = "arguments"
ws.append(["item_id","source","text","gold_label","notes"])
for c in range(1,6):
    cell = ws.cell(row=1,column=c)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="4472C4")

for r in rows:
    ws.append([int(r["item_id"]), r["source"], r["text"], "", ""])

ws.column_dimensions['A'].width = 8
ws.column_dimensions['B'].width = 26
ws.column_dimensions['C'].width = 90
ws.column_dimensions['D'].width = 22
ws.column_dimensions['E'].width = 40
for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
    ws.row_dimensions[row[0].row].height = 70
    for i in (1,2,4):
        row[i].alignment = Alignment(wrap_text=True, vertical="top")
    row[3].alignment = Alignment(vertical="center", horizontal="center")

dv = DataValidation(type="list", formula1='"%s"' % ",".join(LABELS), allow_blank=True)
dv.errorTitle = "Invalid label"
dv.error = "Pick one of the six labels from the dropdown."
dv.promptTitle = "gold_label"
dv.prompt = "Label the FORM, not the topic."
ws.add_data_validation(dv)
dv.add("D2:D%d" % ws.max_row)
ws.freeze_panes = "A2"

ws2 = wb.create_sheet("labels")
defs = [
 ("CONCEIVABILITY","From what can be coherently imagined, to what is possible, to a conclusion about what things actually are."),
 ("LEIBNIZ_LAW","Two things are distinct because one has a property the other lacks. (Identicals share every property.)"),
 ("PARSIMONY","Where two theories fit the facts equally well, prefer the simpler."),
 ("COMPOSITION","A property of a part doesn't transfer to the whole, or vice versa."),
 ("COUNTEREXAMPLE","A single case where a general claim fails."),
 ("EXCLUSION","Rules out all alternatives but one, typically by showing the others violate an accepted constraint."),
]
ws2.append(["label","definition"])
for c in range(1,3):
    cell = ws2.cell(row=1,column=c)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="4472C4")
for l,d in defs:
    ws2.append([l,d])
ws2.append([])
ws2.append(["RULES",""])
for t in [
  "Label the FORM, not the topic. 'Mary' is Jackson's knowledge argument, but its form is a COUNTEREXAMPLE.",
  "One label per item. If two fit, pick the one doing the most work and write the conflict in notes.",
  "Write down EVERY item you hesitate on. Those rows are the most valuable thing in the dataset.",
  "",
  "HARD PAIR: Chalmers is both CONCEIVABILITY (structure) and COUNTEREXAMPLE (function). Decide your convention on item 1 and hold to it: does it turn on the imagining itself, or on the case defeating a general claim?",
]:
    ws2.append(["",t])
ws2.column_dimensions['A'].width = 22
ws2.column_dimensions['B'].width = 95
for row in ws2.iter_rows(min_row=2):
    row[1].alignment = Alignment(wrap_text=True, vertical="top")
    ws2.row_dimensions[row[0].row].height = 36

out = os.path.join(HERE,'arguments.xlsx')
wb.save(out)
print("wrote", out, "with", ws.max_row-1, "rows")
