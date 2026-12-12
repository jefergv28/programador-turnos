from datetime import date, timedelta

# Orden de rotación: mañana -> noche -> tarde.
# Así nadie sale de noche y entra de mañana el mismo día.
ROTACION = ["mañana", "noche", "tarde"]


def generar_horario(empleados, inicio, semanas, ausencias=None):
    """Devuelve una lista de asignaciones: fecha, empleado y turno.

    ausencias: conjunto de tuplas (empleado, fecha).
    """
    ausencias = ausencias or set()
    horario = []

    for dia in range(semanas * 7):
        fecha = inicio + timedelta(days=dia)
        semana = dia // 7

        for i, empleado in enumerate(empleados):
            grupo = i % 3
            dia_descanso = i % 7

            if (empleado, fecha) in ausencias:
                turno = "ausente"
            elif dia % 7 == dia_descanso:
                turno = "descanso"
            else:
                turno = ROTACION[(grupo + semana) % 3]

            horario.append({"fecha": fecha, "empleado": empleado, "turno": turno})

    return horario


def turnos_incompletos(horario, minimo):
    """Devuelve (fecha, turno, personas) donde no se cumple el mínimo."""
    fechas = sorted({a["fecha"] for a in horario})
    alertas = []

    for fecha in fechas:
        for turno in ROTACION:
            total = sum(1 for a in horario if a["fecha"] == fecha and a["turno"] == turno)
            if total < minimo:
                alertas.append((fecha, turno, total))

    return alertas


if __name__ == "__main__":
    personas = [f"Empleado {n}" for n in range(1, 13)]
    lunes = date(2027, 1, 4)
    horario = generar_horario(personas, lunes, semanas=1)

    for a in horario[:12]:
        print(a["fecha"], a["empleado"], a["turno"])

    print("Turnos incompletos:", turnos_incompletos(horario, minimo=3))
