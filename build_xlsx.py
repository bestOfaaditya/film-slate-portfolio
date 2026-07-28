"""Build the Excel view of the content-capital-allocation model."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from model import TITLES, BUDGET, MAX_RELEASES, LOSS_CAP, solve_enumerate

BLUE = Font(name="Arial", color="0000FF")
BLACK = Font(name="Arial")
BOLD = Font(name="Arial", bold=True)
H1 = Font(name="Arial", bold=True, size=14)
GREEN = Font(name="Arial", color="008000")
YELLOW = PatternFill("solid", fgColor="FFFF00")
GREY = PatternFill("solid", fgColor="F2F2F2")
THIN = Border(bottom=Side(style="thin", color="BFBFBF"))
M = "$#,##0.0;($#,##0.0);-"
PCT = "0%"

wb = Workbook()

# ---------------- Assumptions ----------------
ws = wb.active
ws.title = "Assumptions"
ws["A1"] = "Assumptions"
ws["A1"].font = H1
ws["A2"] = ("I do not work in film. Every number not marked public is my own "
            "estimate from reading the trades. Public anchors: The Substance "
            "$12.5M MG and $77M WW (Variety, BOM); Die My Love $24M MG and "
            "about $12.2M WW (Deadline, BOM).")
ws["A2"].font = Font(name="Arial", italic=True, size=9)

params = [("Upfront capital budget ($mm)", BUDGET,
           "my pick. MUBI raised $100M from Sequoia in 2023"),
          ("Worst case portfolio loss cap ($mm)", LOSS_CAP,
           "the risk tolerance lever, this is what reshapes the slate"),
          ("Max releases (team bandwidth)", MAX_RELEASES,
           "programming, marketing and editorial capacity"),
          ("My share of value under an MG deal", 0.75,
           "own the release, keep most of the value. crude stand in for the waterfall"),
          ("My share of value under revenue share", 0.35,
           "no capital at risk so the seller keeps most upside")]
for i, (label, val, note) in enumerate(params, start=4):
    ws[f"A{i}"] = label; ws[f"A{i}"].font = BOLD
    c = ws[f"B{i}"]; c.value = val; c.font = BLUE; c.fill = YELLOW
    c.number_format = M if i < 6 else ("0" if i == 6 else PCT)
    ws[f"C{i}"] = note; ws[f"C{i}"].font = Font(name="Arial", size=9, italic=True)

ws["A10"] = "The six films (4 real from MUBI's 2025/26 slate, 2 stand ins I made up)"; ws["A10"].font = BOLD
hdr = ["Title", "Archetype", "MG ask ($mm)", "P&A MG ($mm)", "P&A RS ($mm)",
       "V down ($mm)", "V base ($mm)", "V breakout ($mm)",
       "p down", "p base", "p breakout", "Deals available", "Note"]
for j, h in enumerate(hdr, 1):
    c = ws.cell(row=11, column=j, value=h); c.font = BOLD; c.fill = GREY; c.border = THIN
notes = ["the $24M is public (Deadline). scenario values are my guess, they include subscriber value not just tickets",
         "made up stand in, priced like The Substance was ($12.5M MG public, grossed 6x that ww)",
         "MG ask is my guess. awards upside",
         "MG ask is my guess. it grossed about $11.2M ww",
         "US rights, bought before the festival, so both deal types felt plausible",
         "library package. low variance, this is the boring steady one"]
for i, t in enumerate(TITLES):
    r = 12 + i
    row = [t.name, t.archetype, t.mg_ask, t.pa_mg, t.pa_rs, *t.v, *t.p,
           "/".join(t.deals_available), notes[i]]
    for j, v in enumerate(row, 1):
        c = ws.cell(row=r, column=j, value=v); c.border = THIN
        if j in (3, 4, 5, 6, 7, 8):
            c.font = BLUE; c.number_format = M
        elif j in (9, 10, 11):
            c.font = BLUE; c.number_format = PCT
        else:
            c.font = BLACK
ws["A19"] = "legend: blue = number you can change, yellow = the main levers, black = formula"
ws["A19"].font = Font(name="Arial", size=9, italic=True)
for col, w in zip("ABCDEFGHIJKLM", (26, 40, 12, 12, 12, 12, 12, 14, 8, 8, 10, 15, 60)):
    ws.column_dimensions[col].width = w

# ---------------- Deal Economics ----------------
de = wb.create_sheet("Deal Economics")
de["A1"] = "Deal economics per film"; de["A1"].font = H1
de["A2"] = ("MG deal: I keep 75% of value but pay the guarantee plus marketing. "
            "Revenue share: marketing only, keep 35%. Worst means the flop "
            "scenario. Breakeven is the hit probability where an MG stops "
            "losing money on average, ie what the asking price implies.")
de["A2"].font = Font(name="Arial", italic=True, size=9)
hdr2 = ["Title", "E[V] ($mm)", "MG upfront", "MG EV", "MG worst",
        "RS upfront", "RS EV", "RS worst", "Breakeven p(breakout)"]
for j, h in enumerate(hdr2, 1):
    c = de.cell(row=4, column=j, value=h); c.font = BOLD; c.fill = GREY; c.border = THIN
for i in range(6):
    r, ar = 5 + i, 12 + i
    A = f"Assumptions!"
    de[f"A{r}"] = f"={A}A{ar}"; de[f"A{r}"].font = GREEN
    de[f"B{r}"] = f"=SUMPRODUCT({A}F{ar}:H{ar},{A}I{ar}:K{ar})"
    de[f"C{r}"] = f"={A}C{ar}+{A}D{ar}"
    de[f"D{r}"] = f"={A}$B$7*B{r}-{A}C{ar}-{A}D{ar}"
    de[f"E{r}"] = f"={A}$B$7*{A}F{ar}-{A}C{ar}-{A}D{ar}"
    de[f"F{r}"] = f"={A}E{ar}"
    de[f"G{r}"] = f"={A}$B$8*B{r}-{A}E{ar}"
    de[f"H{r}"] = f"={A}$B$8*{A}F{ar}-{A}E{ar}"
    de[f"I{r}"] = (f"=MAX(0,MIN(1,(({A}C{ar}+{A}D{ar})/{A}$B$7"
                   f"-{A}F{ar}*(1-{A}J{ar})-{A}G{ar}*{A}J{ar})"
                   f"/({A}H{ar}-{A}F{ar})))")
    for col in "BCDEFGH":
        de[f"{col}{r}"].number_format = M; de[f"{col}{r}"].font = BLACK
        de[f"{col}{r}"].border = THIN
    de[f"I{r}"].number_format = PCT; de[f"I{r}"].border = THIN
for col, w in zip("ABCDEFGHI", (26, 12, 12, 10, 10, 12, 10, 10, 20)):
    de.column_dimensions[col].width = w

# ---------------- Optimal Slate ----------------
combo, _ = solve_enumerate()
sl = wb.create_sheet("Optimal Slate")
sl["A1"] = "The slate my solver picked (editable)"; sl["A1"].font = H1
sl["A2"] = ("the deal choices below came out of my optimizer (model.py). the "
            "blue cells are editable: change any choice to test a different "
            "slate and the totals and checks recalculate.")
sl["A2"].font = Font(name="Arial", italic=True, size=9)
hdr3 = ["Title", "Deal (SKIP/RS/MG)", "Upfront ($mm)", "EV ($mm)", "Worst ($mm)"]
for j, h in enumerate(hdr3, 1):
    c = sl.cell(row=4, column=j, value=h); c.font = BOLD; c.fill = GREY; c.border = THIN
dv = DataValidation(type="list", formula1='"SKIP,RS,MG"', allow_blank=False)
sl.add_data_validation(dv)
for i, (t, d) in enumerate(zip(TITLES, combo)):
    r = 5 + i
    sl[f"A{r}"] = f"=Assumptions!A{12+i}"; sl[f"A{r}"].font = GREEN
    c = sl[f"B{r}"]; c.value = d; c.font = BLUE; c.fill = YELLOW
    dv.add(c)
    E = f"'Deal Economics'!"
    sl[f"C{r}"] = f'=IF(B{r}="MG",{E}C{r},IF(B{r}="RS",{E}F{r},0))'
    sl[f"D{r}"] = f'=IF(B{r}="MG",{E}D{r},IF(B{r}="RS",{E}G{r},0))'
    sl[f"E{r}"] = f'=IF(B{r}="MG",{E}E{r},IF(B{r}="RS",{E}H{r},0))'
    for col in "CDE":
        sl[f"{col}{r}"].number_format = M; sl[f"{col}{r}"].border = THIN
sl["A11"] = "PORTFOLIO"; sl["A11"].font = BOLD
for col in "CDE":
    sl[f"{col}11"] = f"=SUM({col}5:{col}10)"
    sl[f"{col}11"].font = BOLD; sl[f"{col}11"].number_format = M

checks = [("Releases used", '=COUNTIF(B5:B10,"<>SKIP")',
           f'=IF(COUNTIF(B5:B10,"<>SKIP")<=Assumptions!$B$6,"OK","OVER")'),
          ("Budget check", "=C11",
           '=IF(C11<=Assumptions!$B$4,"OK","OVER BUDGET")'),
          ("Loss-cap check", "=E11",
           '=IF(E11>=-Assumptions!$B$5,"OK","BREACH")')]
for i, (label, val, chk) in enumerate(checks):
    r = 13 + i
    sl[f"A{r}"] = label; sl[f"A{r}"].font = BOLD
    sl[f"B{r}"] = val; sl[f"B{r}"].number_format = M if i else "0"
    sl[f"C{r}"] = chk; sl[f"C{r}"].font = BOLD

sl["A18"] = "How the best slate changes with the loss cap (solver output, static)"
sl["A18"].font = BOLD
for j, h in enumerate(["Loss cap ($mm)", "Portfolio EV ($mm)", "Slate"], 1):
    c = sl.cell(row=19, column=j, value=h); c.font = BOLD; c.fill = GREY
for i, cap in enumerate((0, 5, 10, 15, 20, 30)):
    c2, e2 = solve_enumerate(loss_cap=cap)
    r = 20 + i
    sl[f"A{r}"] = cap; sl[f"B{r}"] = round(e2, 1)
    sl[f"C{r}"] = ", ".join(f"{t.name}: {d}" for t, d in zip(TITLES, c2)
                            if d != "SKIP")
    sl[f"A{r}"].number_format = M; sl[f"B{r}"].number_format = M
    for col in "ABC":
        sl[f"{col}{r}"].font = BLACK; sl[f"{col}{r}"].border = THIN
for col, w in zip("ABCDE", (26, 18, 14, 12, 12)):
    sl.column_dimensions[col].width = w
sl.column_dimensions["C"].width = 70

wb.save("content_capital_allocation.xlsx")
print("saved")
