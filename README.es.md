# rag-gobernado — Asistente RAG interno con permisos, citas y trazabilidad

Un asistente de conocimiento interno que **solo responde con documentos que el usuario puede leer, cita sus fuentes, se niega cuando no está seguro, resiste inyección de prompts y deja un registro auditable con datos personales enmascarados**. Una suite de evals valida cada cambio.

## Problema
Las empresas quieren que sus colaboradores consulten políticas y procedimientos por chat, pero temen que la IA invente respuestas o muestre documentos confidenciales (sueldos, planes de reestructuración, presupuestos) a quien no corresponde.

## Qué lo hace distinto
- **La autorización ocurre antes de la búsqueda**: el índice de cada rol solo contiene los fragmentos que ese rol puede leer. No se le "pide al modelo que se porte bien".
- **Rechazo idéntico** para "no tienes acceso" y "no existe", para no revelar que un secreto existe.
- **Inyección indirecta**: las frases con instrucciones escondidas dentro de documentos se eliminan antes de responder.
- **Costo $0**: generador extractivo por defecto (sin LLM ni API key). Opcional: Ollama local o Gemini (tier gratis).
- **Evals**: 38 casos (respondibles, trampas de permisos, fuera de alcance, inyecciones). `python -m ragg.evals` falla si no se cumplen los umbrales.

```bash
git clone https://github.com/crisvd/rag-gobernado && cd rag-gobernado   # Python 3.10+, sin dependencias
python -m unittest discover -s tests -t .      # 24 tests
python -m ragg.evals
python -m ragg ask "¿Cuántos días de vacaciones tengo al año?" --role employee
```

El corpus es ficticio ("Acme Chile SpA"). Los resultados de 100% son una compuerta de regresión sobre un set pequeño, **no** una prueba de "cero alucinaciones". Con un LLM, la verificación de citas es por respuesta y no por frase: una frase inventada junto a otra bien citada pasa. Más detalles y limitaciones en el [README en inglés](README.md).

Documentos: [PRD](docs/PRD.md) · [Arquitectura](docs/architecture.md) · [Costos](docs/finops-costs.md) · [Matriz de riesgos](docs/risk-matrix.md) · [Uso de IA](AI-USAGE.md)
