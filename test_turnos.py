from datetime import date, timedelta

from turnos import generar_horario, turnos_incompletos

PERSONAS = [f"E{n}" for n in range(12)]
LUNES = date(2027, 1, 4)


def test_un_descanso_por_semana():
    horario = generar_horario(PERSONAS, LUNES, semanas=1)
    for persona in PERSONAS:
        descansos = [a for a in horario if a["empleado"] == persona and a["turno"] == "descanso"]
        assert len(descansos) == 1


def test_nunca_sale_de_noche_y_entra_de_manana():
    horario = generar_horario(PERSONAS, LUNES, semanas=6)
    turnos = {(a["empleado"], a["fecha"]): a["turno"] for a in horario}
    for (persona, fecha), turno in turnos.items():
        if turno == "noche":
            assert turnos.get((persona, fecha + timedelta(days=1))) != "mañana"


def test_doce_personas_cubren_minimo_de_tres():
    horario = generar_horario(PERSONAS, LUNES, semanas=6)
    assert turnos_incompletos(horario, minimo=3) == []


def test_una_ausencia_genera_alerta():
    horario = generar_horario(PERSONAS, LUNES, semanas=1, ausencias={("E0", LUNES + timedelta(days=1))})
    assert turnos_incompletos(horario, minimo=4) != []
    assert any(a["turno"] == "ausente" for a in horario)
