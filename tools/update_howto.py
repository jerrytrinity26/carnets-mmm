"""Rewrite the 'Cómo usar' tab now that the form flow fills Nº Miembro by itself."""
import sys
import openpyxl
from openpyxl.styles import Font

path, church, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
wb = openpyxl.load_workbook(path)
h = wb['Cómo usar']
for row in h.iter_rows():
    for c in row:
        c.value = None
lines = [
    (f'CÓMO USAR — Membresía y Carnets (MMM {church})', 'title'),
    ('', None),
    (f'Nº de miembro: se pone solo cuando la persona envía el formulario ({prefix}-0001, {prefix}-0002...).', 'bold'),
    ('Es solo para uso del equipo: no sale en el carnet. Sirve para nombrar la foto.', None),
    ('', None),
    ('1. Cada persona que llena el formulario (código QR) aparece sola en la pestaña "Miembros" con su Nº y Estatus "Pendiente".', None),
    ('2. Revise los datos y cambie el Estatus a "Aprobado".', None),
    (f'3. Foto: guárdela (JPG o PNG) en la carpeta "Fotos" con el Nº de miembro como nombre, ej. {prefix}-0001.jpg.', None),
    ('    Si la foto tiene otro nombre (ej. IMG_2345.jpg), escriba ese nombre en la columna "Foto" de la persona.', None),
    ('4. Abra "Hacer Carnets.html" (en esta carpeta) con Chrome o Edge, elija este archivo y la carpeta Fotos,', None),
    ('    marque los miembros y presione Imprimir. Imprime frente y dorso tamaño tarjeta (3.375 x 2.125 pulg.).', None),
    ('5. Después de imprimir, cambie el Estatus a "Carnet impreso" y llene Emitido / Vence si están vacíos.', None),
    ('6. Cuando entregue el carnet, cambie el Estatus a "Entregado".', None),
    ('', None),
    ('No cambie el nombre de este archivo, de la tabla "Miembros" ni de las columnas: el formulario escribe aquí.', 'warn'),
    ('PRIVACIDAD: son datos personales de los miembros. Comparta esta carpeta solo con personas específicas del equipo', 'warn'),
    ('(OneDrive > Compartir > Personas específicas). Nunca con "Cualquier persona con el vínculo".', 'warn'),
]
fonts = {'title': Font(bold=True, size=14, color='0B1640'), 'bold': Font(bold=True, color='E63946'),
         'warn': Font(bold=True, color='E63946')}
for i, (t, kind) in enumerate(lines, 1):
    c = h.cell(i, 1)
    c.value = t or None
    c.font = fonts.get(kind, Font())
h.column_dimensions['A'].width = 120
wb.save(path)
print('ok', path, h.max_row)
