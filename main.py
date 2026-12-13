import os
from datetime import date

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from excel import crear_excel
from turnos import generar_horario, turnos_incompletos

app = FastAPI(title="Programador de turnos")

# Permite que la interfaz en Next.js llame a la API
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ORIGENES", "http://localhost:3000").split(","),
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)


class Ausencia(BaseModel):
    empleado: str
    fecha: date


class SolicitudHorario(BaseModel):
    empleados: list[str] = Field(min_length=1, max_length=200)
    inicio: date
    semanas: int = Field(default=1, ge=1, le=12)
    minimo: int = Field(default=1, ge=0)
    ausencias: list[Ausencia] = []


@app.post("/horario")
def crear_horario(datos: SolicitudHorario):
    ausencias = {(a.empleado, a.fecha) for a in datos.ausencias}
    horario = generar_horario(datos.empleados, datos.inicio, datos.semanas, ausencias)
    alertas = turnos_incompletos(horario, datos.minimo)

    return {
        "horario": horario,
        "alertas": [
            {"fecha": fecha, "turno": turno, "personas": total}
            for fecha, turno, total in alertas
        ],
    }


@app.post("/horario/excel")
def descargar_excel(datos: SolicitudHorario):
    ausencias = {(a.empleado, a.fecha) for a in datos.ausencias}
    horario = generar_horario(datos.empleados, datos.inicio, datos.semanas, ausencias)

    return Response(
        content=crear_excel(horario),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="horario.xlsx"'},
    )
