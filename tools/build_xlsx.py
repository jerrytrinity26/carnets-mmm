"""Build a church's Membresía Database.xlsx (Miembros table + Iglesia + Cómo usar).

usage: python -I build_xlsx.py OUT.xlsx church.json
church.json: {"name","prefix","address","cityline","tel","web","email","pastor","sample_city","sample_zip"}
"""
import sys, json, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.formula import ArrayFormula

OUT = sys.argv[1]
C = json.load(open(sys.argv[2], encoding='utf-8-sig'))
P = C['prefix']
COLS = ['Nº Miembro', 'Estatus', 'Fecha solicitud', 'Nombre', 'Apellido', 'Fecha de nacimiento',
        'Teléfono', 'Correo', 'Dirección', 'Ciudad', 'Estado', 'Código postal', 'Miembro desde',
        'Foto', 'Emitido', 'Vence', 'Notas',
        'P1 Nacido de nuevo', 'P2 Bautizado en agua', 'P3 Bautismo Espíritu Santo', 'P4 Dispuesto a buscarlo',
        'P5 Cooperar con dirigentes', 'P6 Asistir regularmente', 'P7 Iglesia limpia (no chisme)', 'P8 Matrimonio']
WIDTH = [12, 16, 14, 16, 18, 16, 15, 24, 30, 14, 8, 12, 13, 18, 12, 12, 30] + [14] * 8
ESTATUS = ['Pendiente', 'Aprobado', 'Carnet impreso', 'Entregado', 'Rechazado', 'Inactivo']
N = 2000
LAST = 'Y'

wb = Workbook()
ws = wb.active
ws.title = 'Miembros'
ws.append(COLS)
ws.append([f'{P}-0000', 'Aprobado', dt.date.today(), 'Juan', 'Ejemplo Pérez', dt.date(1990, 5, 15),
           '555-555-0100', '', '123 Main St, Apt 1', C.get('sample_city', ''), 'NY', C.get('sample_zip', ''), 2015,
           'EJEMPLO.png', None, None, 'FILA DE PRUEBA — borrar después'] + [None] * 8)
for i, w in enumerate(WIDTH, 1):
    ws.column_dimensions[ws.cell(1, i).column_letter].width = w
for cell in ws[1]:
    cell.font = Font(bold=True, color='FFFFFF')
    cell.fill = PatternFill('solid', fgColor='0B1640')
    cell.alignment = Alignment(vertical='center', wrap_text=True)
ws.row_dimensions[1].height = 30
ws.freeze_panes = 'C2'
for col in ('C', 'F', 'O', 'P'):
    for r in range(2, N + 1):
        ws[f'{col}{r}'].number_format = 'mm/dd/yyyy'
for col in ('G', 'L'):
    for r in range(2, N + 1):
        ws[f'{col}{r}'].number_format = '@'
tab = Table(displayName='Miembros', ref=f'A1:{LAST}2')
tab.tableStyleInfo = TableStyleInfo(name='TableStyleLight9', showRowStripes=True)
ws.add_table(tab)
dv = DataValidation(type='list', formula1='"' + ','.join(ESTATUS) + '"', allow_blank=True,
                    showErrorMessage=True, errorTitle='Estatus', error='Elija un estatus de la lista.')
dv.add(f'B2:B{N}')
ws.add_data_validation(dv)
colors = {'Pendiente': 'FFF4CC', 'Aprobado': 'DDEFFF', 'Carnet impreso': 'DDF5E3',
          'Entregado': 'EEEEEE', 'Rechazado': 'FADBD8', 'Inactivo': 'EEEEEE'}
for k, c in colors.items():
    ws.conditional_formatting.add(f'A2:{LAST}{N}', FormulaRule(formula=[f'$B2="{k}"'], fill=PatternFill('solid', bgColor=c)))

# Church details read by Hacer Carnets.html (label in A, value in B)
g = wb.create_sheet('Iglesia')
g.column_dimensions['A'].width = 24
g.column_dimensions['B'].width = 60
rows = [('Iglesia', C['name']), ('Dirección', C['address']), ('Ciudad, estado y ZIP', C['cityline']),
        ('Teléfono', C['tel']), ('Página web', C['web']), ('Correo', C['email']), ('Pastor', C['pastor'])]
for i, (k, v) in enumerate(rows, 1):
    g.cell(i, 1, k).font = Font(bold=True)
    g.cell(i, 2, v)
g.cell(len(rows) + 2, 1, 'Estos datos salen impresos en el carnet. Cámbielos aquí si cambian.').font = Font(italic=True, color='5B6275')
g.cell(len(rows) + 3, 1, 'Firma del pastor: ponga FIRMA.png en la carpeta Fotos.').font = Font(italic=True, color='5B6275')

h = wb.create_sheet('Cómo usar')
h.column_dimensions['A'].width = 120
lines = [
    (f'CÓMO USAR — Membresía y Carnets (MMM {C["name"]})', 'title'),
    ('', None),
    ('Próximo Nº de miembro disponible:', 'bold'),
    ('', 'next'),
    ('', None),
    ('1. Cada persona que llena el formulario (código QR) aparece sola en la pestaña "Miembros" con Estatus "Pendiente".', None),
    ('2. Revise los datos, escriba el próximo Nº de miembro (arriba) y cambie el Estatus a "Aprobado".', None),
    (f'3. Foto: guárdela (JPG o PNG) en la carpeta "Fotos" con el Nº de miembro como nombre, ej. {P}-0001.jpg.', None),
    ('4. Abra "Hacer Carnets.html" (en esta carpeta) con Chrome o Edge, elija este archivo y la carpeta Fotos,', None),
    ('    marque los miembros y presione Imprimir. Imprime frente y dorso tamaño tarjeta (3.375 x 2.125 pulg.).', None),
    ('5. Después de imprimir, cambie el Estatus a "Carnet impreso" y llene Emitido / Vence si están vacíos.', None),
    ('6. Cuando entregue el carnet, cambie el Estatus a "Entregado".', None),
    ('', None),
    ('No cambie el nombre de este archivo, de la tabla "Miembros" ni de las columnas: el formulario escribe aquí.', 'warn'),
    ('PRIVACIDAD: son datos personales de los miembros. Comparta esta carpeta solo con personas específicas del equipo', 'warn'),
    ('(OneDrive > Compartir > Personas específicas). Nunca con "Cualquier persona con el vínculo".', 'warn'),
]
for i, (t, kind) in enumerate(lines, 1):
    cell = h.cell(i, 1)
    if kind == 'next':
        cell.value = ArrayFormula(f'A{i}', f'="{P}-"&TEXT(MAX(IFERROR(VALUE(RIGHT(Miembros!$A$2:$A$5000,4)),0))+1,"0000")')
        cell.font = Font(bold=True, size=14, color='E63946')
        continue
    cell.value = t
    cell.font = {'title': Font(bold=True, size=14, color='0B1640'), 'bold': Font(bold=True),
                 'warn': Font(bold=True, color='E63946')}.get(kind, Font())
wb.save(OUT)
print('saved', OUT)
