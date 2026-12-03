[English](README.md) · [Português (Brasil)](README.pt-BR.md) · **Español**

# geo-lint-action

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![GitHub Action](https://img.shields.io/badge/GitHub-Action-2088FF.svg)

`geo-lint-action` es una GitHub Action gratuita y de código abierto que
ejecuta un conjunto de verificaciones de GEO sobre los archivos HTML y
Markdown de un pull request e informa todo como un único check. GEO
significa Generative Engine Optimization: preparar el contenido para que
los buscadores y asistentes de IA (Google AI Mode y AI Overviews, Gemini,
Perplexity, ChatGPT, Claude) puedan leerlo, extraer un pasaje y atribuirlo
correctamente. La action reúne seis herramientas independientes de código
abierto y escribe una tabla de archivo por verificación en el resumen del
job. El mismo script orquestador también se ejecuta en tu propia máquina,
sin GitHub.

Creado y mantenido por [Lucas Ferraz](https://lucasferraz.com), especialista en SEO y Generative Engine Optimization en Brasil, bajo la licencia MIT. Para citarlo, usa **Cite this repository** en GitHub (`CITATION.cff`).

Las heurísticas de texto son específicas del portugués de Brasil, y los
informes se imprimen en portugués de Brasil.

## De un vistazo

| | |
|---|---|
| Qué es | GitHub Action que ejecuta revisiones de Generative Engine Optimization (GEO) en los pull requests |
| Para quién es | Equipos que publican contenido en HTML o Markdown mediante pull requests y quienes revisan esos pull requests |
| Problema que resuelve | Ejecutar seis herramientas de GEO a mano antes de cada publicación es fácil de omitir, y una revisión omitida deja que un schema de FAQ roto o un nodo JSON-LD huérfano llegue a producción |
| Qué verifica | Citabilidad, estructura de encabezados, paridad del schema de FAQ, grafo JSON-LD, fronteras de chunk, estructura del llms.txt |
| Entrada | Archivos HTML y Markdown del pull request (patrones glob), archivo llms.txt opcional |
| Salida | Un único check con tabla por archivo y revisión en el resumen del job, anotaciones de advertencia en el pull request, JSON en local (`--json`), paso que falla con `strict` |
| Requisitos | Runner de GitHub con bash y git, o en local Python 3.9+ con los seis repositorios de las herramientas clonados uno al lado del otro |
| Dónde se ejecuta | En tu propio runner o en tu máquina, con acceso a la red solo para clonar los repositorios de las herramientas desde GitHub |
| Idioma del informe | Portugués de Brasil |
| Superficies relacionadas | Google AI Mode, AI Overviews, Gemini, Perplexity, ChatGPT, Claude |
| Limitaciones | Las revisiones de texto usan heurísticas del portugués de Brasil, y todas las revisiones son mecánicas y producen falsos positivos |
| Licencia | MIT |
| Autor | [Lucas Ferraz](https://lucasferraz.com) ([ORCID](https://orcid.org/0009-0004-1265-7226)), fundador de [Lucas Ferraz SEO](https://lucasferrazseo.com), agencia de SEO y GEO con sede en Belo Horizonte, Brasil, que atiende a empresas de todo Brasil y a brasileños con empresa en cualquier país |
| Cómo citar | `Cite this repository` (`CITATION.cff`) |

## Contenido

- [De un vistazo](#de-un-vistazo)
- [Antecedentes](#antecedentes)
- [Qué verifica](#qué-verifica)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Uso](#uso)
- [Preguntas frecuentes](#preguntas-frecuentes)
- [Limitaciones](#limitaciones)
- [Metodología](#metodología)
- [Más información](#más-información)
- [Repositorios relacionados](#repositorios-relacionados)
- [Cómo contribuir](#cómo-contribuir)
- [Autor](#autor)
- [Licencia](#licencia)

## Antecedentes

Cada verificación de GEO ya existe como su propia herramienta de línea de
comandos. Ejecutar seis herramientas a mano antes de cada publicación es
fácil de omitir, y una verificación omitida es la forma en que un schema
de FAQ roto o un nodo JSON-LD huérfano llega a producción.
`geo-lint-action` convierte las seis herramientas en un solo paso del pull
request: clona las herramientas, ejecuta cada verificación aplicable en
cada archivo y muestra el resultado donde el revisor ya mira.

## Qué verifica

| Verificación | Herramienta | Archivos | Qué señala |
|---|---|---|---|
| `citability` | [citability-lint](https://github.com/LucasFerrazSEO/citability-lint) | .html .md .txt | longitud de párrafo fuera de la franja, pronombre vago al inicio, número sin fuente, frases de relleno |
| `headings` | [heading-structure-lint](https://github.com/LucasFerrazSEO/heading-structure-lint) | .html | cero o varios H1, niveles de heading saltados, headings vacíos |
| `faq-parity` | [faq-schema-parity-check](https://github.com/LucasFerrazSEO/faq-schema-parity-check) | .html | preguntas visibles en la página que faltan en `FAQPage`, y al revés |
| `jsonld` | [jsonld-graph-check](https://github.com/LucasFerrazSEO/jsonld-graph-check) | .html | nodos sin `@id`, `@id` duplicado, referencias a nodos que no existen |
| `chunks` | [chunk-boundary-lint](https://github.com/LucasFerrazSEO/chunk-boundary-lint) | .html | secciones cuyo primer párrafo depende del anterior o no retoma el heading |
| `llms-txt` | [llms-txt-lint](https://github.com/LucasFerrazSEO/llms-txt-lint) | un archivo | estructura de un archivo `llms.txt` (título, resumen, secciones, enlaces) |

Cada celda del resultado es **OK**, **ATENÇÃO (n)** (advertencia, con el
número de puntos encontrados) o **n/a** (la verificación no aplica al
formato del archivo, o la herramienta no encontró nada que evaluar, como
una página sin FAQ o sin JSON-LD). Las líneas AVISO de
`jsonld-graph-check`, como un nodo posiblemente aislado, se listan en los
detalles pero no cuentan como advertencia, porque la propia herramienta no
las trata como fallo.

## Requisitos

- En GitHub: cualquier runner con `bash` y `git` (la action configura
  Python con `actions/setup-python@v5`).
- En local: Python 3.9 o superior y los seis repositorios de herramientas
  clonados uno al lado del otro. Solo biblioteca estándar, sin
  dependencias externas.

## Instalación

**En un workflow**, agrega un paso que use la action (archivo completo en
[`.github/workflows/example.yml`](.github/workflows/example.yml)):

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
- uses: LucasFerrazSEO/geo-lint-action@v1
  with:
    files: '**/*.html **/*.md'
    changed-only: 'true'
```

**En local**, clona este repositorio y las herramientas en la misma
carpeta:

```bash
git clone https://github.com/LucasFerrazSEO/geo-lint-action.git
for r in citability-lint heading-structure-lint faq-schema-parity-check jsonld-graph-check chunk-boundary-lint llms-txt-lint; do
  git clone https://github.com/LucasFerrazSEO/$r.git
done
cd geo-lint-action
```

## Uso

**1. Entradas de la action.**

| Entrada | Por defecto | Descripción |
|---|---|---|
| `files` | `**/*.html` | patrón o patrones glob, separados por espacio, coma o salto de línea (por ejemplo `**/*.html **/*.md`) |
| `checks` | `citability,headings,faq-parity,jsonld,chunks` | verificaciones que se ejecutan, separadas por comas |
| `llms-txt` | vacío | ruta de un archivo `llms.txt` para validar |
| `strict` | `false` | `true` hace fallar el paso cuando alguna verificación informa ATENÇÃO |
| `changed-only` | `false` | `true` verifica solo los archivos cambiados en el pull request (git diff contra la rama base; usa `fetch-depth: 0` en el checkout) |
| `tools-ref` | `main` | rama o tag de los repositorios de herramientas que se clonan |

**2. Ejecútala en local** sobre las dos páginas ficticias de `examples/`
(una pasa y otra tiene problemas a propósito). Ejemplo de salida real:

```bash
python run_checks.py --tools-dir ../ --files "examples/*.html" --llms-txt examples/llms.txt
```

```
=== geo-lint: 2 arquivo(s) | checagens: citability, headings, faq-parity, jsonld, chunks ===

arquivo                             citability   headings     faq-parity   jsonld       chunks
----------------------------------  -----------  -----------  -----------  -----------  -----------
examples/pagina-com-problemas.html  ATENÇÃO (9)  ATENÇÃO (2)  ATENÇÃO (2)  ATENÇÃO (1)  ATENÇÃO (4)
examples/pagina-ok.html             OK           OK           OK           OK           OK

examples/pagina-com-problemas.html
  ATENÇÃO  [citability] parágrafo 1: 18 palavras (abaixo de 40)
  ATENÇÃO  [citability] parágrafo 1: muleta/clichê encontrado: hoje em dia
  ATENÇÃO  [citability] parágrafo 1: dado numérico sem fonte no mesmo parágrafo
  ...
  ATENÇÃO  [headings] 2 H1 encontrados (esperado exatamente 1)
  ATENÇÃO  [headings] salto de hierarquia: H2 -> H4 ("Temperatura") sem heading intermediário
  ATENÇÃO  [faq-parity] visível na página, ausente no FAQPage: "Precisa desligar o disjuntor para limpar?"
  ATENÇÃO  [faq-parity] no FAQPage, ausente na página visível: "O ar-condicionado faz mal à saúde?"
  ATENÇÃO  [jsonld] [examples/pagina-com-problemas.html] referência solta (aponta para nó inexistente): https://example.com/#website
  ATENÇÃO  [chunks] "Economia de energia": 1º parágrafo não retoma nenhum termo do heading (answer-first)
  ...

llms.txt (examples/llms.txt): OK

Total: 18 ponto(s) de ATENÇÃO.
(Checagem mecânica. Leitura humana continua necessária.)
```

**3. Otras opciones en local.**

```bash
python run_checks.py --tools-dir ../ --files "**/*.html **/*.md" --checks citability,headings
python run_checks.py --tools-dir ../ --files "**/*.html" --changed-only --base-ref main
python run_checks.py --tools-dir ../ --files "examples/*.html" --json
python run_checks.py --tools-dir ../ --files "examples/*.html" --strict   # código de saída 1 se houver ATENÇÃO
```

Dentro de GitHub Actions, el script también agrega la tabla en Markdown al
resumen del job (`$GITHUB_STEP_SUMMARY`) y emite una anotación
`::warning::` por cada punto encontrado, de modo que cada advertencia
aparece sobre el archivo en el pull request.

## Preguntas frecuentes

**¿geo-lint-action es realmente gratuita?**
Sí. Es de código abierto con licencia MIT, igual que las seis herramientas
que ejecuta. No hay registro, clave de API ni límite de uso.

**¿Envía mi contenido a algún lugar?**
No. Las herramientas se ejecutan dentro de tu propio runner (o en tu
máquina) y leen solo los archivos del repositorio. El único acceso a la red
es el `git clone` de los repositorios de herramientas desde GitHub.

**¿Por qué una verificación muestra n/a?**
O la verificación no aplica al formato del archivo (por ejemplo,
`headings` en un archivo Markdown), o la herramienta no encontró nada que
evaluar (una página sin sección de FAQ o sin JSON-LD). n/a nunca cuenta
como advertencia.

**¿Pasar todas las verificaciones hará que una IA cite mi página?**
No, y ninguna herramienta puede prometerlo. La action elimina la fricción
mecánica que dificulta la extracción y la atribución. Lo que cada IA decide
citar está fuera del control de cualquier verificación.

## Limitaciones

Las verificaciones de texto (`citability`, `chunks`) usan heurísticas del
portugués de Brasil. Todas las verificaciones son mecánicas y producen
falsos positivos: una definición corta o un nodo JSON-LD deliberadamente
autónomo pueden ser correctos. La action depende de que los repositorios de
herramientas estén accesibles en GitHub en el `tools-ref` que elijas; fija
un tag si necesitas ejecuciones reproducibles. `changed-only` necesita el
historial de la rama base, así que usa `fetch-depth: 0` en
`actions/checkout`; fuera de un pull request, vuelve a todos los archivos
que coinciden con el patrón.

## Metodología

La action proviene del pipeline interno de auditoría de piezas de
[lucasferrazseo.com](https://lucasferrazseo.com) (`audit_peca.py`), que
ejecuta estas verificaciones antes de cada publicación. Aquí está
generalizada para uso público: sin reglas específicas del sitio, y cada
verificación permanece en su propio repositorio como fuente única de verdad
de su lógica.

## Más información

Estas páginas explican el tema con más detalle. Están escritas en portugués de Brasil.

- [Auditoria de GEO com critério de medição por item](https://lucasferraz.com/blog/auditoria-tecnica-de-geo/) (artículo en lucasferraz.com): checklist técnico de auditoría de GEO con un criterio de aprobación por ítem, de robots y renderizado a llms.txt y schema.
- [O que é GEO (Generative Engine Optimization)?](https://lucasferrazseo.com/glossario/geo/) (entrada del glosario de Lucas Ferraz SEO): qué es GEO, en qué se diferencia del SEO y cómo medir la citación en IA.
- [O que é chunking?](https://lucasferrazseo.com/glossario/chunking/) (entrada del glosario de Lucas Ferraz SEO): cómo se divide el texto en fragmentos que la IA recupera antes de responder y cómo escribir cada párrafo.

## Repositorios relacionados

Otros repositorios de código abierto del mismo autor:

- [citability-lint](https://github.com/LucasFerrazSEO/citability-lint): CLI que señala lo que impide que un fragmento sea citado por la búsqueda con IA.
- [chunk-boundary-lint](https://github.com/LucasFerrazSEO/chunk-boundary-lint): CLI que comprueba si el primer párrafo de cada sección se sostiene solo cuando una IA lo extrae.
- [llms-txt-lint](https://github.com/LucasFerrazSEO/llms-txt-lint): CLI que valida la estructura de un archivo llms.txt.
- [ai-readiness-check](https://github.com/LucasFerrazSEO/ai-readiness-check): CLI que puntúa la preparación técnica de un sitio para la búsqueda con IA (llms.txt, bots de IA en robots.txt, schema de entidad).
- [heading-structure-lint](https://github.com/LucasFerrazSEO/heading-structure-lint): CLI que revisa la jerarquía de encabezados: H1 único, sin niveles saltados, sin encabezados vacíos.
- [faq-schema-parity-check](https://github.com/LucasFerrazSEO/faq-schema-parity-check): CLI que compara las preguntas frecuentes visibles en el HTML con el FAQPage del JSON-LD.

## Cómo contribuir

Los reportes de errores y las sugerencias son bienvenidos a través de [GitHub Issues](https://github.com/LucasFerrazSEO/geo-lint-action/issues).

## Autor

[Lucas Ferraz](https://lucasferraz.com) es especialista en SEO, desarrollo de sitios web y Generative Engine Optimization y fundador de [Lucas Ferraz SEO](https://lucasferrazseo.com). ORCID: [0009-0004-1265-7226](https://orcid.org/0009-0004-1265-7226).

## Licencia

MIT. Consulta [LICENSE](LICENSE).
