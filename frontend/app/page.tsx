"use client";

import { useState, type FormEvent } from "react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

type Asignacion = { fecha: string; empleado: string; turno: string };
type Alerta = { fecha: string; turno: string; personas: number };

const COLORES: Record<string, string> = {
  mañana: "bg-amber-100",
  tarde: "bg-orange-100",
  noche: "bg-indigo-100",
  descanso: "bg-green-100",
  ausente: "bg-red-200",
};

// "2027-01-04" -> "04/01"
const diaMes = (fecha: string) => fecha.slice(5).split("-").reverse().join("/");

export default function Home() {
  const [nombres, setNombres] = useState("Ana\nLuis\nSara\nJuan\nMarta\nPedro");
  const [inicio, setInicio] = useState("2027-01-04");
  const [semanas, setSemanas] = useState(2);
  const [minimo, setMinimo] = useState(1);
  const [horario, setHorario] = useState<Asignacion[]>([]);
  const [alertas, setAlertas] = useState<Alerta[]>([]);
  const [error, setError] = useState("");
  const [cargando, setCargando] = useState(false);

  const empleados = [...new Set(nombres.split("\n").map((n) => n.trim()).filter(Boolean))];
  const fechas = [...new Set(horario.map((a) => a.fecha))];
  const nombresHorario = [...new Set(horario.map((a) => a.empleado))];
  const turnos = new Map(horario.map((a) => [`${a.empleado}|${a.fecha}`, a.turno]));

  async function llamarApi(ruta: string) {
    const respuesta = await fetch(`${API}${ruta}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ empleados, inicio, semanas, minimo }),
    });
    if (!respuesta.ok) throw new Error("Revisa los datos del formulario.");
    return respuesta;
  }

  async function ejecutar(accion: () => Promise<void>) {
    setError("");
    setCargando(true);
    try {
      await accion();
    } catch (e) {
      setError(e instanceof TypeError ? "No hay conexión con la API." : (e as Error).message);
    } finally {
      setCargando(false);
    }
  }

  function generar(evento: FormEvent) {
    evento.preventDefault();
    ejecutar(async () => {
      const datos = await (await llamarApi("/horario")).json();
      setHorario(datos.horario);
      setAlertas(datos.alertas);
    });
  }

  function descargar() {
    ejecutar(async () => {
      const archivo = await (await llamarApi("/horario/excel")).blob();
      const url = URL.createObjectURL(archivo);
      const enlace = document.createElement("a");
      enlace.href = url;
      enlace.download = "horario.xlsx";
      enlace.click();
      URL.revokeObjectURL(url);
    });
  }

  const campo = "mt-1 w-full rounded-lg border border-slate-300 bg-white p-2";

  return (
    <main className="min-h-screen bg-slate-50 p-6 text-slate-900">
      <div className="mx-auto max-w-6xl space-y-6">
        <header>
          <h1 className="text-3xl font-bold">Programador de turnos</h1>
          <p className="text-slate-600">Genera turnos rotativos y descárgalos en Excel.</p>
        </header>

        <form onSubmit={generar} className="grid gap-4 rounded-xl bg-white p-4 shadow md:grid-cols-2">
          <label className="md:row-span-3">
            Empleados (uno por línea): {empleados.length}
            <textarea className={`${campo} h-48`} value={nombres} onChange={(e) => setNombres(e.target.value)} required />
          </label>
          <label>
            Fecha de inicio
            <input type="date" className={campo} value={inicio} onChange={(e) => setInicio(e.target.value)} required />
          </label>
          <label>
            Semanas
            <input type="number" min={1} max={12} className={campo} value={semanas} onChange={(e) => setSemanas(Number(e.target.value))} />
          </label>
          <label>
            Mínimo de personas por turno
            <input type="number" min={0} className={campo} value={minimo} onChange={(e) => setMinimo(Number(e.target.value))} />
          </label>
          <div className="flex gap-3 md:col-span-2">
            <button disabled={cargando} className="rounded-lg bg-indigo-600 px-4 py-2 font-medium text-white disabled:opacity-50">
              {cargando ? "Procesando..." : "Generar horario"}
            </button>
            <button type="button" onClick={descargar} disabled={cargando || empleados.length === 0} className="rounded-lg border border-indigo-600 px-4 py-2 font-medium text-indigo-700 disabled:opacity-50">
              Descargar Excel
            </button>
          </div>
        </form>

        {error && <p className="rounded-lg bg-red-100 p-3 text-red-800">{error}</p>}

        {alertas.length > 0 && (
          <div className="rounded-lg bg-amber-100 p-3">
            <p className="font-medium">Turnos incompletos: {alertas.length}</p>
            <ul className="max-h-32 overflow-y-auto text-sm">
              {alertas.map((a) => (
                <li key={`${a.fecha}-${a.turno}`}>
                  {diaMes(a.fecha)}, {a.turno}: {a.personas} persona(s)
                </li>
              ))}
            </ul>
          </div>
        )}

        {horario.length > 0 && (
          <div className="overflow-x-auto rounded-xl bg-white shadow">
            <table className="w-full text-sm">
              <thead>
                <tr>
                  <th className="sticky left-0 bg-white p-2 text-left">N.º y empleado</th>
                  {fechas.map((f) => (
                    <th key={f} className="p-2">{diaMes(f)}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {nombresHorario.map((nombre, indice) => (
                  <tr key={nombre} className="border-t">
                    <td className="sticky left-0 whitespace-nowrap bg-white p-2 font-medium">
                      {indice + 1}. {nombre}
                    </td>
                    {fechas.map((f) => {
                      const turno = turnos.get(`${nombre}|${f}`) ?? "";
                      return (
                        <td key={f} className={`p-2 text-center ${COLORES[turno] ?? ""}`}>{turno}</td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </main>
  );
}
