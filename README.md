# salonclases

Repositorio base para simular un salón de clases y la forma de aprender de los alumnos.
Incluye una estrategia heurística y una integración opcional con OpenRouter.

## Requisitos

- Python 3.10+

Instala dependencias:

```bash
pip install -r requirements.txt
```

## Uso rápido

Ejecuta la simulación con la estrategia heurística:

```bash
python -m salonclases.cli
```

### Juego de tiros al arco

Lanza un mini juego para practicar ecuaciones cuadráticas y simular tiros al arco:

```bash
python -m salonclases.cli --soccer --rounds 3
```

Puedes fijar una semilla para repetir los mismos tiros:

```bash
python -m salonclases.cli --soccer --rounds 3 --seed 42
```

Usa OpenRouter (requiere una API key):

```bash
export OPENROUTER_API_KEY="tu_api_key"
export OPENROUTER_MODEL="openrouter/auto"
python -m salonclases.cli --strategy openrouter
```

Puedes editar las lecciones en `data/sample_lessons.json`.
