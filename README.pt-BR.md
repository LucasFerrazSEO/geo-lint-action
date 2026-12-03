[English](README.md) · **Português (Brasil)** · [Español](README.es.md)

# geo-lint-action

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![GitHub Action](https://img.shields.io/badge/GitHub-Action-2088FF.svg)

O `geo-lint-action` é uma GitHub Action gratuita e de código aberto que
roda um conjunto de checagens de GEO nos arquivos HTML e Markdown de um
pull request e reporta tudo como uma checagem só. GEO é a sigla de
Generative Engine Optimization: preparar o conteúdo para que buscadores e
assistentes com IA (Google AI Mode e AI Overviews, Gemini, Perplexity,
ChatGPT, Claude) consigam ler, recortar uma passagem e atribuí-la
corretamente. A Action reúne seis ferramentas abertas independentes e
grava no resumo do job uma tabela arquivo por checagem. O mesmo script
orquestrador também roda na sua máquina, sem GitHub.

Criado e mantido por [Lucas Ferraz](https://lucasferraz.com), especialista em SEO e Generative Engine Optimization no Brasil, sob a licença MIT. Para citar, use **Cite this repository** no GitHub (`CITATION.cff`).

As heurísticas de texto são específicas do português do Brasil, e os
relatórios saem em português.

## Resumo rápido

| | |
|---|---|
| O que é | GitHub Action que roda checagens de Generative Engine Optimization (GEO) nos pull requests |
| Para quem é | Equipes que publicam conteúdo em HTML ou Markdown por pull request e quem revisa esses pull requests |
| Problema que resolve | Rodar seis ferramentas de GEO à mão antes de cada publicação é fácil de pular, e a checagem pulada deixa um schema de FAQ quebrado ou um nó JSON-LD órfão chegar à produção |
| O que verifica | Citabilidade, estrutura de headings, paridade do schema de FAQ, grafo JSON-LD, fronteiras de chunk, estrutura do llms.txt |
| Entrada | Arquivos HTML e Markdown do pull request (padrões glob), arquivo llms.txt opcional |
| Saída | Um único check com tabela por arquivo e checagem no resumo do job, anotações de aviso no pull request, JSON localmente (`--json`), passo que falha com `strict` |
| Requisitos | Runner do GitHub com bash e git, ou localmente Python 3.9+ com os seis repositórios das ferramentas clonados lado a lado |
| Onde roda | No seu próprio runner ou na sua máquina, com acesso à rede só para clonar os repositórios das ferramentas no GitHub |
| Idioma do relatório | Português do Brasil |
| Superfícies relacionadas | Google AI Mode, AI Overviews, Gemini, Perplexity, ChatGPT, Claude |
| Limitações | As checagens de texto usam heurísticas do português do Brasil, e todas as checagens são mecânicas e geram falsos positivos |
| Licença | MIT |
| Autor | [Lucas Ferraz](https://lucasferraz.com) ([ORCID](https://orcid.org/0009-0004-1265-7226)), fundador da [Lucas Ferraz SEO](https://lucasferrazseo.com), agência de SEO e GEO de Belo Horizonte que atende empresas de todo o Brasil e brasileiros com empresa em qualquer país |
| Como citar | `Cite this repository` (`CITATION.cff`) |

## Sumário

- [Resumo rápido](#resumo-rápido)
- [Contexto](#contexto)
- [O que a ferramenta verifica](#o-que-a-ferramenta-verifica)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Uso](#uso)
- [Perguntas frequentes](#perguntas-frequentes)
- [Limitações](#limitações)
- [Método e origem](#método-e-origem)
- [Saiba mais](#saiba-mais)
- [Repositórios relacionados](#repositórios-relacionados)
- [Como contribuir](#como-contribuir)
- [Autor](#autor)
- [Licença](#licença)

## Contexto

Cada checagem de GEO já existe como ferramenta de linha de comando
própria. Rodar seis ferramentas à mão antes de cada publicação é fácil de
esquecer, e checagem esquecida é o caminho pelo qual um schema de FAQ
quebrado ou um nó órfão de JSON-LD chega ao ar. O `geo-lint-action`
transforma as seis ferramentas em um passo do pull request: clona as
ferramentas, roda cada checagem aplicável em cada arquivo e mostra o
resultado onde quem revisa já está olhando.

## O que a ferramenta verifica

| Checagem | Ferramenta | Arquivos | O que aponta |
|---|---|---|---|
| `citability` | [citability-lint](https://github.com/LucasFerrazSEO/citability-lint) | .html .md .txt | parágrafo fora da banda de tamanho, pronome vago na abertura, número sem fonte, frases-muleta |
| `headings` | [heading-structure-lint](https://github.com/LucasFerrazSEO/heading-structure-lint) | .html | nenhum ou vários H1, salto de nível de heading, heading vazio |
| `faq-parity` | [faq-schema-parity-check](https://github.com/LucasFerrazSEO/faq-schema-parity-check) | .html | pergunta visível na página e ausente no `FAQPage`, e o contrário |
| `jsonld` | [jsonld-graph-check](https://github.com/LucasFerrazSEO/jsonld-graph-check) | .html | nó sem `@id`, `@id` repetido, referência a nó que não existe |
| `chunks` | [chunk-boundary-lint](https://github.com/LucasFerrazSEO/chunk-boundary-lint) | .html | seção cujo 1º parágrafo depende do anterior ou não retoma o heading |
| `llms-txt` | [llms-txt-lint](https://github.com/LucasFerrazSEO/llms-txt-lint) | um arquivo | estrutura de um `llms.txt` (título, resumo, seções, links) |

Cada célula do resultado é **OK**, **ATENÇÃO (n)** (com o número de
pontos encontrados) ou **n/a** (a checagem não se aplica ao formato do
arquivo, ou a ferramenta não encontrou o que avaliar, como página sem FAQ
ou sem JSON-LD). As linhas AVISO do `jsonld-graph-check`, como nó
possivelmente isolado, aparecem no detalhe, mas não contam como ATENÇÃO,
porque a própria ferramenta não as trata como falha.

## Requisitos

- No GitHub: qualquer runner com `bash` e `git` (a Action instala o Python
  com `actions/setup-python@v5`).
- Localmente: Python 3.9 ou mais novo e os seis repositórios das
  ferramentas clonados lado a lado. Só biblioteca padrão, sem dependência
  externa.

## Instalação

**Em um workflow**, adicione um passo que usa a Action (arquivo completo
em [`.github/workflows/example.yml`](.github/workflows/example.yml)):

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
- uses: LucasFerrazSEO/geo-lint-action@v1
  with:
    files: '**/*.html **/*.md'
    changed-only: 'true'
```

**Localmente**, clone este repositório e as ferramentas na mesma pasta:

```bash
git clone https://github.com/LucasFerrazSEO/geo-lint-action.git
for r in citability-lint heading-structure-lint faq-schema-parity-check jsonld-graph-check chunk-boundary-lint llms-txt-lint; do
  git clone https://github.com/LucasFerrazSEO/$r.git
done
cd geo-lint-action
```

## Uso

**1. Entradas da Action.**

| Entrada | Padrão | Descrição |
|---|---|---|
| `files` | `**/*.html` | padrão(ões) glob, separados por espaço, vírgula ou quebra de linha (ex.: `**/*.html **/*.md`) |
| `checks` | `citability,headings,faq-parity,jsonld,chunks` | checagens a rodar, separadas por vírgula |
| `llms-txt` | vazio | caminho de um `llms.txt` para validar |
| `strict` | `false` | `true` faz o passo falhar se alguma checagem apontar ATENÇÃO |
| `changed-only` | `false` | `true` checa só os arquivos alterados no pull request (git diff contra a branch base; use `fetch-depth: 0` no checkout) |
| `tools-ref` | `main` | branch ou tag dos repositórios das ferramentas a clonar |

**2. Rode localmente** contra as duas páginas fictícias de `examples/`
(uma passa, a outra tem problemas de propósito). Exemplo de saída real:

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

**3. Outras opções locais.**

```bash
python run_checks.py --tools-dir ../ --files "**/*.html **/*.md" --checks citability,headings
python run_checks.py --tools-dir ../ --files "**/*.html" --changed-only --base-ref main
python run_checks.py --tools-dir ../ --files "examples/*.html" --json
python run_checks.py --tools-dir ../ --files "examples/*.html" --strict   # código de saída 1 se houver ATENÇÃO
```

Dentro do GitHub Actions, o script também anexa a tabela em Markdown ao
resumo do job (`$GITHUB_STEP_SUMMARY`) e emite uma anotação `::warning::`
por ponto encontrado, para cada aviso aparecer no arquivo dentro do pull
request.

## Perguntas frequentes

**O geo-lint-action é gratuito mesmo?**
Sim. É código aberto sob a licença MIT, assim como as seis ferramentas
que ele roda. Não tem cadastro, chave de API nem limite de uso.

**Ele envia meu conteúdo para algum lugar?**
Não. As ferramentas rodam dentro do seu próprio runner (ou na sua
máquina) e leem só os arquivos do repositório. O único acesso à rede é o
`git clone` dos repositórios das ferramentas no GitHub.

**Por que uma checagem aparece como n/a?**
Ou a checagem não se aplica ao formato do arquivo (por exemplo,
`headings` em um arquivo Markdown), ou a ferramenta não encontrou o que
avaliar (página sem seção de FAQ ou sem JSON-LD). n/a nunca conta como
ATENÇÃO.

**Passar em todas as checagens faz minha página ser citada por uma IA?**
Não, e nenhuma ferramenta consegue prometer isso. A Action remove o
atrito mecânico que atrapalha o recorte e a atribuição. O que cada IA
decide citar está fora do controle de qualquer checagem.

## Limitações

As checagens de texto (`citability`, `chunks`) usam heurísticas do
português do Brasil. Todas as checagens são mecânicas e têm falso
positivo: uma definição curta ou um nó de JSON-LD autocontido de
propósito podem estar corretos. A Action depende de os repositórios das
ferramentas estarem acessíveis no GitHub no `tools-ref` escolhido; fixe
uma tag se precisar de execuções reproduzíveis. O `changed-only` precisa
do histórico da branch base, então use `fetch-depth: 0` no
`actions/checkout`; fora de um pull request, ele volta a checar todos os
arquivos que batem com o padrão.

## Método e origem

A Action nasceu do pipeline interno de auditoria de peça do
[lucasferrazseo.com](https://lucasferrazseo.com) (`audit_peca.py`), que
roda estas checagens antes de toda publicação. Aqui ela foi generalizada
para uso público: sem regra específica de um site, e cada checagem
continua no próprio repositório como fonte única da sua lógica.

## Saiba mais

Estas páginas explicam o assunto com mais profundidade.

- [Auditoria de GEO com critério de medição por item](https://lucasferraz.com/blog/auditoria-tecnica-de-geo/) (artigo no lucasferraz.com): checklist técnico de auditoria de GEO com critério de aprovação por item, de robôs e render a llms.txt e schema.
- [O que é GEO (Generative Engine Optimization)?](https://lucasferrazseo.com/glossario/geo/) (verbete do glossário da Lucas Ferraz SEO): o que é GEO, a diferença para o SEO e como medir a citação em IA.
- [O que é chunking?](https://lucasferrazseo.com/glossario/chunking/) (verbete do glossário da Lucas Ferraz SEO): como o texto é dividido em pedaços que a IA busca antes de responder e como escrever cada parágrafo.

## Repositórios relacionados

Outros repositórios de código aberto do mesmo autor:

- [citability-lint](https://github.com/LucasFerrazSEO/citability-lint): CLI que aponta o que impede um trecho de ser citado pela busca com IA.
- [chunk-boundary-lint](https://github.com/LucasFerrazSEO/chunk-boundary-lint): CLI que confere se o primeiro parágrafo de cada seção se sustenta sozinho quando uma IA o extrai.
- [llms-txt-lint](https://github.com/LucasFerrazSEO/llms-txt-lint): CLI que valida a estrutura de um arquivo llms.txt.
- [ai-readiness-check](https://github.com/LucasFerrazSEO/ai-readiness-check): CLI que pontua a prontidão técnica de um site para a busca com IA (llms.txt, bots de IA no robots.txt, schema de entidade).
- [heading-structure-lint](https://github.com/LucasFerrazSEO/heading-structure-lint): CLI que confere a hierarquia de headings: H1 único, sem nível pulado, sem heading vazio.
- [faq-schema-parity-check](https://github.com/LucasFerrazSEO/faq-schema-parity-check): CLI que compara o FAQ visível no HTML com o FAQPage do JSON-LD.

## Como contribuir

Relatos de erro e sugestões são bem-vindos pelas [Issues do GitHub](https://github.com/LucasFerrazSEO/geo-lint-action/issues).

## Autor

[Lucas Ferraz](https://lucasferraz.com) é especialista em SEO, criação de sites e Generative Engine Optimization e fundador da [Lucas Ferraz SEO](https://lucasferrazseo.com). ORCID: [0009-0004-1265-7226](https://orcid.org/0009-0004-1265-7226).

## Licença

MIT. Veja o arquivo [LICENSE](LICENSE).
