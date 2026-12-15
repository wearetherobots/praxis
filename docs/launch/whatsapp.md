# WhatsApp — mensaje reenviable (español de México)

> **Antes de mandar:** reemplaza `<LINK_REPO>` por la URL real del repo una vez
> que Ed decida el owner y lo haga público (ver `hn.md` → GATE). No mandes el
> mensaje con un link muerto. El texto está pensado para reenviarse tal cual en
> chats de devs / gente de IA y prompt engineering.

---

## Principal

Oigan, saqué un proyecto open source que quiero que rompan a la mala.

Se llama **Praxis**. La tesis es simple: *el prompt engineering es ingeniería solo de nombre*. No hay estructura estándar, no hay formato canónico, nadie decidió qué va en el system message, y no existe ni un linter ni un compilador. Todo lo demás —versionado, tracing, eval, registries— está *río abajo* de un prompt que ya escribiste. Nadie te ayuda a escribirlo.

Praxis es justo ese paso que todos se saltaron. En vez de escribir la prosa que lee el modelo, declaras la **intención** en un archivo `.praxis` (rol, task, contexto con budgets, constraints con su razón, schema de salida tipado, criterios de éxito). Y Praxis compila la prosa **por modelo**: una sola fuente, y sale en XML para Claude, en Markdown para Llama, etc. Nunca elegiste tags vs headers ni qué va en el system message.

Trae dos cosas que hoy no existen para prompts:
- un **linter** que se niega a compilar un prompt sin criterios de éxito, con una constraint sin justificación, o con el budget de contexto arriba de 100%.
- una **pasada de borrado**: detecta prompting viejo que hoy hace daño (el "sé exhaustivo", los "CRITICAL", el prefill que ya da error 400). Eso nadie lo cacha a ojo en 200 prompts; un linter sí.

Sin dependencias, Python 3.10+. Lema: **no puedes shippear un prompt que no especificaste.**

Lo honesto: es un v0.1, un spike. Compila y lintea, y ya. Todavía no corre el prompt contra un modelo, no hace eval ni diff. Y la afirmación central —que la estructura forzada da prompts *medibles* mejores que una persona cuidadosa con la doc en la mano— **todavía no está demostrada**. Es justo lo siguiente que hay que medir. Si empata, lo decimos y ya.

Ese es el punto donde más me sirve su ojo. Denle: <LINK_REPO>

---

## Variante corta (un solo párrafo)

Saqué un open source: **Praxis**, un framework opinado de prompt engineering. La idea es que el prompt engineering es ingeniería solo de nombre —no hay linter ni compilador—, así que hice uno: declaras la *intención* en un archivo `.praxis` y compila la prosa por modelo (Claude/GPT/Llama), con un linter que se niega a compilar un prompt sin criterios de éxito. Sin dependencias, Python 3.10+. Es v0.1 y honestamente la tesis central aún no está medida. Si les late el ángulo, rómpanlo: <LINK_REPO>

---

## Nota honesta (para mandar aparte a quien te pregunte "¿ya sirve?")

Para que no haya malentendido: Praxis hoy **compila y lintea**, nada más. No corre el prompt, no evalúa, no hace diff — eso está en el roadmap, no en el repo. Y lo más importante: no tengo números que prueben que un prompt compilado le gane a uno escrito a mano por alguien que se leyó la doc. Esa medición es el siguiente paso y va explícito en el README y el manifiesto. Lo comparto en este punto justo porque el argumento está bien construido y quiero que lo ataquen antes de meterle métricas. Si resulta empate, se dice público.
