# Publicar en GitHub

Esta carpeta es el repo completo, sin `.git`. Está limpia y lista para inicializar.

Bórrala del repo una vez publicado — es una nota de proceso, no documentación del proyecto.

---

## 1. Renombrar y verificar

```bash
mv praxis-release praxis
cd praxis

python3 -m tests.test_smoke                                    # 10 passed
python3 -m praxis lint examples/contract.summarize.praxis       # ✓ no findings
python3 -m praxis lint examples/contract.summarize.broken.praxis # ✗ 5 errores, 4 warnings
```

Si los tres corren como se indica, el repo está sano.

## 2. Inicializar

```bash
rm PUBLISH.md

git init -b main
git add -A
git commit -m "Praxis v0.1 — an opinionated framework for prompt engineering

You cannot ship a prompt you have not specified.

Prompt engineering has no standard structure, no canonical format, no rule
for what belongs in the system message, no linter and no compiler. Every
existing tool is downstream of a prompt you already wrote. This is the
authoring layer.

- .praxis source: a typed intent, not a string
- linter: 13 rules, each a published practice made enforceable
- compiler: one source, three model targets, decisions tabled with provenance
- compile refuses to emit while errors exist

The central claim — that enforced structure produces measurably better
prompts than a careful person with the documentation — is not yet
demonstrated. See MANIFESTO.md."
```

## 3. Publicar

```bash
gh repo create praxis --public --source=. --push \
  --description "An opinionated framework for prompt engineering. You cannot ship a prompt you have not specified."
```

O manual:

```bash
git remote add origin git@github.com:<org>/praxis.git
git push -u origin main
```

## 4. Ajustes en GitHub

- **Topics:** `prompt-engineering`, `llm`, `compiler`, `linter`, `framework`, `developer-tools`
- **About:** la misma descripción de arriba
- **Issues:** activados — el template de corrección de targets depende de ellos
- **Discussions:** actívalos si quieres que la discusión del manifiesto viva ahí y no en issues
- **Branch protection en `main`:** requiere que pase `ci` antes de merge

## Antes de anunciarlo

Tres decisiones que siguen abiertas:

1. **Dónde vive.** Elegiste voz de proyecto neutral en el manifiesto. Publicarlo bajo la org de WATR contradice esa postura; una org dedicada es más coherente.
2. **Nombre en PyPI.** `praxis` casi seguro está tomado. El `pyproject.toml` dice `praxis-prompt` — verifícalo antes de publicar el paquete.
3. **El experimento.** El repo sin números es un argumento bien construido. Con tres cifras en el README es una herramienta. La primera pregunta que te van a hacer es "¿funciona?", y hoy la respuesta honesta es "no lo hemos medido".

El README y el CHANGELOG ya dicen esto abiertamente. Es una fortaleza, no un hueco — pero solo mientras el experimento esté en camino.
