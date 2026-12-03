**English** · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md)

# geo-lint-action

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![GitHub Action](https://img.shields.io/badge/GitHub-Action-2088FF.svg)

`geo-lint-action` is a free, open source GitHub Action that runs a set of
GEO checks on the HTML and Markdown files of a pull request and reports
everything as a single check. GEO stands for Generative Engine
Optimization: preparing content so AI search engines and assistants
(Google AI Mode and AI Overviews, Gemini, Perplexity, ChatGPT, Claude) can
read it, extract a passage and attribute it correctly. The action bundles
six standalone open source tools and writes a file by check table to the
job summary. The same orchestrator script also runs on your own machine,
without GitHub.

Created and maintained by [Lucas Ferraz](https://lucasferraz.com), SEO and Generative Engine Optimization specialist in Brazil, under the MIT license. To cite it, use **Cite this repository** on GitHub (`CITATION.cff`).

The text heuristics are specific to Brazilian Portuguese, and the reports
are printed in Brazilian Portuguese.

## At a glance

| | |
|---|---|
| What it is | GitHub Action that runs Generative Engine Optimization (GEO) checks on pull requests |
| Who it is for | Teams that publish HTML or Markdown content through pull requests, and reviewers of those pull requests |
| Problem it solves | Running six GEO tools by hand before every publication is easy to skip, and a skipped check lets a broken FAQ schema or orphan JSON-LD node reach production |
| What it checks | Citability, heading structure, FAQ schema parity, JSON-LD graph, chunk boundaries, llms.txt structure |
| Input | HTML and Markdown files of the pull request (glob patterns), optional llms.txt file |
| Output | Single check with a file by check table in the job summary, warning annotations on the pull request, JSON locally (`--json`), failing step with `strict` |
| Requirements | GitHub runner with bash and git, or locally Python 3.9+ with the six tool repositories cloned side by side |
| Runs on | Your own runner or machine, with network access only to clone the tool repositories from GitHub |
| Report language | Brazilian Portuguese |
| Related surfaces | Google AI Mode, AI Overviews, Gemini, Perplexity, ChatGPT, Claude |
| Limitations | The text checks use Brazilian Portuguese heuristics, and all checks are mechanical and produce false positives |
| License | MIT |
| Author | [Lucas Ferraz](https://lucasferraz.com) ([ORCID](https://orcid.org/0009-0004-1265-7226)), founder of [Lucas Ferraz SEO](https://lucasferrazseo.com), an SEO and GEO agency based in Belo Horizonte, Brazil, that serves companies across Brazil and Brazilians with a business in any country |
| How to cite | `Cite this repository` (`CITATION.cff`) |

## Contents

- [At a glance](#at-a-glance)
- [Background](#background)
- [What it checks](#what-it-checks)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [FAQ](#faq)
- [Limitations](#limitations)
- [Methodology](#methodology)
- [Learn more](#learn-more)
- [Related repositories](#related-repositories)
- [Contributing](#contributing)
- [Author](#author)
- [License](#license)

## Background

Each GEO check already exists as its own command line tool. Running six
tools by hand before every publication is easy to skip, and a skipped
check is how a broken FAQ schema or an orphan JSON-LD node reaches
production. `geo-lint-action` turns the six tools into one step in the
pull request: it clones the tools, runs each applicable check on each
file, and shows the result where the reviewer already looks.

## What it checks

| Check | Tool | Files | What it flags |
|---|---|---|---|
| `citability` | [citability-lint](https://github.com/LucasFerrazSEO/citability-lint) | .html .md .txt | paragraph length outside the band, vague pronoun at the start, number without a source, filler phrases |
| `headings` | [heading-structure-lint](https://github.com/LucasFerrazSEO/heading-structure-lint) | .html | zero or several H1, skipped heading levels, empty headings |
| `faq-parity` | [faq-schema-parity-check](https://github.com/LucasFerrazSEO/faq-schema-parity-check) | .html | questions visible on the page but missing from `FAQPage`, and the reverse |
| `jsonld` | [jsonld-graph-check](https://github.com/LucasFerrazSEO/jsonld-graph-check) | .html | nodes without `@id`, duplicate `@id`, references to nodes that do not exist |
| `chunks` | [chunk-boundary-lint](https://github.com/LucasFerrazSEO/chunk-boundary-lint) | .html | sections whose first paragraph depends on the previous one or does not restate the heading |
| `llms-txt` | [llms-txt-lint](https://github.com/LucasFerrazSEO/llms-txt-lint) | one file | structure of an `llms.txt` file (title, summary, sections, links) |

Each cell of the result is **OK**, **ATENÇÃO (n)** (warning, with the
number of points found) or **n/a** (the check does not apply to the file
format, or the tool found nothing to evaluate, such as a page without a
FAQ or without JSON-LD). AVISO lines from `jsonld-graph-check`, such as a
possibly isolated node, are listed in the details but do not count as a
warning, because the tool itself does not treat them as a failure.

## Requirements

- In GitHub: any runner with `bash` and `git` (the action sets up Python
  with `actions/setup-python@v5`).
- Locally: Python 3.9 or newer and the six tool repositories cloned side
  by side. Standard library only, no external dependencies.

## Installation

**In a workflow**, add a step that uses the action (full file in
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

**Locally**, clone this repository and the tools into the same folder:

```bash
git clone https://github.com/LucasFerrazSEO/geo-lint-action.git
for r in citability-lint heading-structure-lint faq-schema-parity-check jsonld-graph-check chunk-boundary-lint llms-txt-lint; do
  git clone https://github.com/LucasFerrazSEO/$r.git
done
cd geo-lint-action
```

## Usage

**1. Action inputs.**

| Input | Default | Description |
|---|---|---|
| `files` | `**/*.html` | glob pattern(s), separated by space, comma or newline (for example `**/*.html **/*.md`) |
| `checks` | `citability,headings,faq-parity,jsonld,chunks` | checks to run, comma separated |
| `llms-txt` | empty | path to an `llms.txt` file to validate |
| `strict` | `false` | `true` fails the step when any check reports ATENÇÃO |
| `changed-only` | `false` | `true` checks only files changed in the pull request (git diff against the base branch; use `fetch-depth: 0` in checkout) |
| `tools-ref` | `main` | branch or tag of the tool repositories to clone |

**2. Run it locally** against the two fictitious pages in `examples/`
(one passes, one has problems on purpose). A real output example:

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

**3. Other local options.**

```bash
python run_checks.py --tools-dir ../ --files "**/*.html **/*.md" --checks citability,headings
python run_checks.py --tools-dir ../ --files "**/*.html" --changed-only --base-ref main
python run_checks.py --tools-dir ../ --files "examples/*.html" --json
python run_checks.py --tools-dir ../ --files "examples/*.html" --strict   # código de saída 1 se houver ATENÇÃO
```

Inside GitHub Actions, the script also appends the table in Markdown to
the job summary (`$GITHUB_STEP_SUMMARY`) and emits one `::warning::`
annotation per point found, so each warning shows up on the file in the
pull request.

## FAQ

**Is geo-lint-action really free?**
Yes. It is open source under the MIT license, and so are the six tools it
runs. There is no sign-up, API key or usage limit.

**Does it send my content anywhere?**
No. The tools run inside your own runner (or on your machine) and read
only the files in the repository. The only network access is the
`git clone` of the tool repositories from GitHub.

**Why does a check show n/a?**
Either the check does not apply to the file format (for example,
`headings` on a Markdown file), or the tool found nothing to evaluate
(a page without a FAQ section, or without JSON-LD). n/a never counts as a
warning.

**Will passing every check get my page cited by an AI?**
No, and no tool can promise that. The action removes mechanical friction
that gets in the way of extraction and attribution. What each AI decides
to cite is outside the control of any check.

## Limitations

The text checks (`citability`, `chunks`) use Brazilian Portuguese
heuristics. All checks are mechanical and produce false positives: a short
definition or a deliberately self-contained JSON-LD node may be correct.
The action depends on the tool repositories being reachable on GitHub at
the `tools-ref` you choose; pin a tag if you need reproducible runs.
`changed-only` needs the base branch history, so use `fetch-depth: 0` in
`actions/checkout`; outside a pull request it falls back to all files
that match the pattern.

## Methodology

The action comes from the internal piece audit pipeline of
[lucasferrazseo.com](https://lucasferrazseo.com) (`audit_peca.py`), which
runs these checks before every publication. It is generalized here for
public use: no site-specific rules, and each check stays in its own
repository as the single source of truth for its logic.

## Learn more

These pages explain the subject in more depth. They are written in Brazilian Portuguese.

- [Auditoria de GEO com critério de medição por item](https://lucasferraz.com/blog/auditoria-tecnica-de-geo/) (article on lucasferraz.com): a technical GEO audit checklist with a pass criterion for each item, from bots and rendering to llms.txt and schema.
- [O que é GEO (Generative Engine Optimization)?](https://lucasferrazseo.com/glossario/geo/) (glossary entry, Lucas Ferraz SEO): what GEO is, how it differs from SEO and how to measure AI citation.
- [O que é chunking?](https://lucasferrazseo.com/glossario/chunking/) (glossary entry, Lucas Ferraz SEO): how text is split into pieces that AI retrieves before answering, and how to write each paragraph.

## Related repositories

Other open source repositories by the same author:

- [citability-lint](https://github.com/LucasFerrazSEO/citability-lint): CLI that flags what keeps a passage from being cited by AI search.
- [chunk-boundary-lint](https://github.com/LucasFerrazSEO/chunk-boundary-lint): CLI that checks whether the first paragraph of each section stands on its own when an AI extracts it.
- [llms-txt-lint](https://github.com/LucasFerrazSEO/llms-txt-lint): CLI that validates the structure of an llms.txt file.
- [ai-readiness-check](https://github.com/LucasFerrazSEO/ai-readiness-check): CLI that scores a site's technical readiness for AI search (llms.txt, AI bots in robots.txt, entity schema).
- [heading-structure-lint](https://github.com/LucasFerrazSEO/heading-structure-lint): CLI that checks heading hierarchy: single H1, no skipped levels, empty headings.
- [faq-schema-parity-check](https://github.com/LucasFerrazSEO/faq-schema-parity-check): CLI that compares the visible FAQ in the HTML with the FAQPage in the JSON-LD.

## Contributing

Bug reports and suggestions are welcome through [GitHub Issues](https://github.com/LucasFerrazSEO/geo-lint-action/issues).

## Author

[Lucas Ferraz](https://lucasferraz.com) is an SEO, website development and Generative Engine Optimization specialist and the founder of [Lucas Ferraz SEO](https://lucasferrazseo.com). ORCID: [0009-0004-1265-7226](https://orcid.org/0009-0004-1265-7226).

## License

MIT. See [LICENSE](LICENSE).
