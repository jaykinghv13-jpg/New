#!/usr/bin/env python3
"""
Crea Excel con resultados de lotería organizados por día de semana.
Rojo = Día | Azul = Noche
Columnas: Lunes, Martes, Miércoles, Jueves, Viernes, Sábado, Domingo
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Resultados Enero"

# ─────────────────────────────────────────────────────────────────
# Datos extraídos de la imagen
# Cada tupla: (números_dia [rojo], números_noche [azul])
# Orden de columnas: L, M, M, J, V, S, D
# ─────────────────────────────────────────────────────────────────
data = [
    # Par 1
    (["522", "377", "407", "195", "862", "708", "171"],
     ["208", "870", "211", "291", "589", "611", "871"]),
    # Par 2
    (["080", "209", "434", "429", "860", "301", "522"],
     ["994", "160", "963", "596", "093", "006", "089"]),
    # Par 3
    (["460", "890", "916", "404", "273", "514", "911"],
     ["196", "443", "449", "447", "100", "406", "462"]),
    # Par 4
    (["863", "743", "350", "093", "803", "661", "384"],
     ["359", "404", "284", "116", "010", "542", "884"]),
    # Par 5
    (["460", "105", "787", "435", "564", "185", "933"],
     ["720", "122", "556", "880", "424", "450", "742"]),
    # Par 6
    (["175", "852", "340", "854", "284", "902", "908"],
     ["002", "124", "335", "677", "055", "603", "674"]),
    # Par 7
    (["190", "122", "468", "622", "784", "720", "926"],
     ["910", "897", "823", "651", "102", "185", "231"]),
    # Par 8
    (["530", "707", "716", "338", "384", "915", "669"],
     ["973", "131", "332", "207", "778", "947", "536"]),
    # Par 9
    (["007", "321", "187", "214", "420", "390", "896"],
     ["831", "762", "512", "003", "253", "301", "363"]),
    # Par 10
    (["943", "655", "253", "541", "062", "212", "211"],
     ["893", "634", "766", "755", "373", "059", "889"]),
    # Par 11
    (["383", "558", "700", "708", "450", "270", "595"],
     ["941", "863", "194", "739", "334", "273", "391"]),
    # Par 12
    (["390", "034", "978", "752", "033", "467", "985"],
     ["884", "815", "585", "801", "397", "465", "676"]),
    # Par 13
    (["196", "675", "883", "310", "656", "170", "362"],
     ["232", "295", "774", "306", "388", "897", "126"]),
    # Par 14 (parcial)
    (["065", "578", "726", "",    "",    "",    ""],
     ["506", "605", "",    "",    "",    "",    ""]),
]

days = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

# ─── Estilos ────────────────────────────────────────────────────
red_font    = Font(name='Calibri', color="CC0000", bold=True, size=12)
blue_font   = Font(name='Calibri', color="0000CC", bold=True, size=12)
header_font = Font(name='Calibri', bold=True, size=12, color="FFFFFF")
label_red   = Font(name='Calibri', color="CC0000", bold=True, size=11, italic=True)
label_blue  = Font(name='Calibri', color="0000CC", bold=True, size=11, italic=True)

red_fill    = PatternFill(start_color="FFE8E8", end_color="FFE8E8", fill_type="solid")
blue_fill   = PatternFill(start_color="E8E8FF", end_color="E8E8FF", fill_type="solid")
header_fill = PatternFill(start_color="2E4057", end_color="2E4057", fill_type="solid")
gray_fill   = PatternFill(start_color="D0D0D0", end_color="D0D0D0", fill_type="solid")

center = Alignment(horizontal="center", vertical="center")
left   = Alignment(horizontal="left",   vertical="center")

def thin_border():
    s = Side(style='thin', color="999999")
    return Border(left=s, right=s, top=s, bottom=s)

def thick_border():
    s = Side(style='medium', color="444444")
    return Border(left=s, right=s, top=s, bottom=s)

# ─── Cabecera ────────────────────────────────────────────────────
headers = ["#", "Turno"] + days
for c, h in enumerate(headers, start=1):
    cell = ws.cell(row=1, column=c, value=h)
    cell.font   = header_font
    cell.fill   = header_fill
    cell.alignment = center
    cell.border = thick_border()

ws.row_dimensions[1].height = 28

# ─── Datos ──────────────────────────────────────────────────────
for i, (dia, noche) in enumerate(data, start=1):
    r_d = 2 + (i - 1) * 2   # fila Día
    r_n = r_d + 1             # fila Noche

    # --- Fila DÍA (rojo) ---
    # Número de par
    c0 = ws.cell(row=r_d, column=1, value=i)
    c0.font = Font(name='Calibri', bold=True, size=11, color="CC0000")
    c0.fill = red_fill; c0.alignment = center; c0.border = thin_border()

    # Etiqueta turno
    c1 = ws.cell(row=r_d, column=2, value="Día")
    c1.font = label_red; c1.fill = red_fill
    c1.alignment = center; c1.border = thin_border()

    for col_i, val in enumerate(dia, start=3):
        cell = ws.cell(row=r_d, column=col_i, value=val)
        cell.font = red_font; cell.fill = red_fill
        cell.alignment = center; cell.border = thin_border()

    ws.row_dimensions[r_d].height = 22

    # --- Fila NOCHE (azul) ---
    c0 = ws.cell(row=r_n, column=1, value="")
    c0.fill = blue_fill; c0.alignment = center; c0.border = thin_border()

    c1 = ws.cell(row=r_n, column=2, value="Noche")
    c1.font = label_blue; c1.fill = blue_fill
    c1.alignment = center; c1.border = thin_border()

    for col_i, val in enumerate(noche, start=3):
        cell = ws.cell(row=r_n, column=col_i, value=val)
        cell.font = blue_font; cell.fill = blue_fill
        cell.alignment = center; cell.border = thin_border()

    ws.row_dimensions[r_n].height = 22

# ─── Anchos de columna ──────────────────────────────────────────
ws.column_dimensions['A'].width = 5
ws.column_dimensions['B'].width = 9
for col_letter in ['C', 'D', 'E', 'F', 'G', 'H', 'I']:
    ws.column_dimensions[col_letter].width = 13

# ─── Guardar ────────────────────────────────────────────────────
output_path = '/home/user/New/resultados_loteria.xlsx'
wb.save(output_path)
print(f"Archivo guardado: {output_path}")
print(f"Filas de datos: {len(data) * 2}  |  Pares: {len(data)}")
