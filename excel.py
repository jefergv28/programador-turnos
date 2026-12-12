from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

COLORES = {
    "mañana": "FFF2CC",
    "tarde": "FCE4D6",
    "noche": "D9E1F2",
    "descanso": "E2EFDA",
    "ausente": "F4CCCC",
}


def crear_excel(horario):
    """Crea un Excel con un empleado por fila y un día por columna."""
    fechas = sorted({a["fecha"] for a in horario})
    empleados = list(dict.fromkeys(a["empleado"] for a in horario))
    turnos = {(a["empleado"], a["fecha"]): a["turno"] for a in horario}

    libro = Workbook()
    hoja = libro.active
    hoja.title = "Horario"
    hoja.append(["Empleado"] + [f.strftime("%d/%m") for f in fechas])

    for celda in hoja[1]:
        celda.font = Font(bold=True)

    for fila, empleado in enumerate(empleados, start=2):
        celda_nombre = hoja.cell(row=fila, column=1, value=empleado)
        # Evita que un nombre que empiece por "=" se lea como fórmula
        celda_nombre.data_type = "s"

        for columna, fecha in enumerate(fechas, start=2):
            turno = turnos[(empleado, fecha)]
            celda = hoja.cell(row=fila, column=columna, value=turno)
            celda.fill = PatternFill("solid", fgColor=COLORES[turno])
            celda.alignment = Alignment(horizontal="center")

    hoja.column_dimensions["A"].width = 22
    for columna in range(2, len(fechas) + 2):
        hoja.column_dimensions[hoja.cell(row=1, column=columna).column_letter].width = 11
    hoja.freeze_panes = "B2"

    archivo = BytesIO()
    libro.save(archivo)
    return archivo.getvalue()
