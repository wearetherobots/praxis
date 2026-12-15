# X y LinkedIn: Praxis

Día 12, 18-dic-2026 según el calendario. Show HN ya está escrito en `hn.md`. El repo `wearetherobots/praxis` es público desde el 13-dic-2026; `praxis-prompt` sigue sin publicarse en PyPI, así que el copy no menciona `pip install`. El hilo va en inglés y LinkedIn en español.

## X: hilo (4 posts)

```
Prompt engineering is engineering in name only. There is no standard structure, no linter and no compiler, and every tool we have for versioning, tracing and evals starts from a prompt someone already wrote by hand. Praxis is a framework for the step before that.
```

```
You write intent in a .praxis file: role, task, context with token budgets, constraints that each carry a "because", a typed output, a policy for uncertainty and refusal, and success criteria. Praxis writes the prose from it, per model.
```

```
praxis lint reads like a compiler. Context budget at 100.1%, a constraint with no rationale, three examples where the schema needs five, no success criteria. praxis compile refuses to emit until they are fixed, then produces a Claude, a GPT and a Llama prompt from one source.
```

```
It is opinionated on purpose, and the manifesto argues for each opinion. The one that started it: you cannot ship a prompt you have not specified. MIT, no dependencies, Python 3.10+. Tell me where it is wrong.

github.com/wearetherobots/praxis
```

## LinkedIn (español)

```
Le decimos ingeniería de prompts y no tiene nada de ingeniería.

No hay una estructura estándar, no hay linter, no hay compilador, y todas las herramientas que usamos para versionar, trazar y evaluar empiezan con un prompt que alguien ya escribió a mano.

Praxis es un framework para el paso anterior. Escribes la intención en un archivo: el rol, la tarea, el contexto con su presupuesto de tokens, las restricciones con el porqué de cada una, la salida tipada, la política ante la duda y los criterios de éxito. La prosa la escribe Praxis, una versión para cada modelo.

Lo que mejor lo explica es lo que se niega a compilar. Un presupuesto de contexto en 100.1%, una restricción sin razón, tres ejemplos donde el esquema pide cinco, ningún criterio de éxito. Cada error sale de una guía de buenas prácticas ya publicada, convertida en algo que una máquina te puede exigir.

Es opinado a propósito, y el manifiesto defiende cada opinión. La que lo empezó todo: no puedes publicar un prompt que no has especificado.

Es código abierto bajo MIT, sin dependencias. Si trabajas con prompts en producción, dime dónde está equivocado.

Link en comentarios.
```

Primer comentario:

```
github.com/wearetherobots/praxis

El manifiesto está en MANIFESTO.md y el README se lee en un minuto.
```
