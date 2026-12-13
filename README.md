# Programador de turnos
**Demo:** [https://programador-turnos.vercel.app](https://programador-turnos.vercel.app)

Aplicación web que genera horarios de turnos rotativos (mañana, tarde y noche) y los exporta a Excel.

![Pantalla principal](capturas/pantalla.png)

## Qué hace

- Rota los turnos cada semana.
- Asigna un descanso semanal a cada empleado.
- Avisa cuando un turno no tiene el mínimo de personas.
- Descarga el horario en Excel con un color por turno.

## Tecnologías

- **API:** Python, FastAPI, openpyxl
- **Interfaz:** Next.js, TypeScript, Tailwind CSS
- **Pruebas:** pytest

## Cómo ejecutarlo (Windows)

API:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Interfaz, en otra terminal:

```powershell
cd frontend
npm install
npm run dev
```

Abre http://localhost:3000. La documentación de la API está en http://127.0.0.1:8000/docs.

## Pruebas

```powershell
python -m pytest -q
```

## Limitaciones y próximos pasos

- Al cambiar de semana, algunos empleados tienen solo 8 horas entre turnos.
- No valida normas laborales de horas máximas ni festivos.
- No guarda los horarios; falta base de datos e inicio de sesión.

## Autor

Jeferson Galvis - [GitHub](https://github.com/jefergv28)
