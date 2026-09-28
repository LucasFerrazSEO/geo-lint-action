#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
geo-lint-action (run_checks.py) — orquestrador que roda, arquivo por arquivo,
as ferramentas abertas de checagem de GEO (Generative Engine Optimization) do
LucasFerrazSEO e consolida tudo numa única tabela arquivo x checagem.

O QUE FAZ
    Recebe um ou mais padrões glob de arquivos (.html, .md, .txt), a lista de
    checagens desejadas e a pasta onde as ferramentas estão clonadas. Para
    cada arquivo e cada checagem aplicável ao formato, chama o script da
    ferramenta como subprocesso, lê a saída e classifica o resultado:

    - OK       a ferramenta rodou e não apontou nenhuma ATENÇÃO/ERRO;
    - ATENÇÃO  a ferramenta apontou pelo menos uma linha ATENÇÃO ou ERRO;
    - n/a      a checagem não se aplica ao formato do arquivo, ou a
               ferramenta não encontrou o que avaliar (ex.: página sem FAQ,
               página sem JSON-LD).

    Checagens disponíveis (nome -> repositório):
        citability  -> citability-lint           (.html .md .txt)
        headings    -> heading-structure-lint    (.html)
        faq-parity  -> faq-schema-parity-check   (.html)
        jsonld      -> jsonld-graph-check        (.html)
        chunks      -> chunk-boundary-lint       (.html)
        llms-txt    -> llms-txt-lint             (um arquivo, via --llms-txt)

    Imprime a tabela e as linhas de ATENÇÃO no terminal. Dentro do GitHub
    Actions, grava a mesma tabela em Markdown em $GITHUB_STEP_SUMMARY e emite
    anotações ::warning:: por arquivo.

MÉTODO
    Nasceu do pipeline interno de auditoria de peça do lucasferrazseo.com
    (audit_peca.py), que roda estas checagens antes de toda publicação,
    generalizado para uso público. Não reimplementa nenhuma regra: delega a
    cada ferramenta, que continua sendo a fonte da verdade da própria
    checagem. Linhas AVISO (ex.: nó de JSON-LD possivelmente isolado) são
    mostradas no detalhe, mas não viram ATENÇÃO, porque a própria ferramenta
    não as trata como falha.

USO
    python run_checks.py --tools-dir ../ --files "examples/*.html"
    python run_checks.py --tools-dir ../ --files "**/*.html **/*.md" --checks citability,headings
    python run_checks.py --tools-dir ../ --files "examples/*.html" --llms-txt examples/llms.txt
    python run_checks.py --tools-dir ../ --files "**/*.html" --changed-only --base-ref main
    python run_checks.py --tools-dir ../ --files "examples/*.html" --strict   # código de saída 1 se houver ATENÇÃO
    python run_checks.py --tools-dir ../ --files "examples/*.html" --json

LIMITAÇÕES
    Depende das ferramentas estarem clonadas em --tools-dir, cada uma na
    pasta com o nome do repositório. As heurísticas de texto (citability,
    chunks) são específicas do pt-BR. Checagem mecânica: não substitui
    leitura humana e não prevê citação por nenhuma IA.

Autor: Lucas Ferraz (lucasferraz.com) — dependência zero, só biblioteca padrão.
Licença: MIT.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field

# nome da checagem -> (pasta do repositório, script, extensões aceitas)
FERRAMENTAS = {
    "citability": ("citability-lint", "citability_lint.py", (".html", ".htm", ".md", ".txt")),
    "headings": ("heading-structure-lint", "heading_structure_lint.py", (".html", ".htm")),
    "faq-parity": ("faq-schema-parity-check", "faq_schema_parity_check.py", (".html", ".htm")),
    "jsonld": ("jsonld-graph-check", "jsonld_graph_check.py", (".html", ".htm")),
    "chunks": ("chunk-boundary-lint", "chunk_boundary_lint.py", (".html", ".htm")),
    "llms-txt": ("llms-txt-lint", "llms_txt_lint.py", (".txt", ".md")),
}
CHECAGENS_PADRAO = "citability,headings,faq-parity,jsonld,chunks"
PASTAS_IGNORADAS = {".git", "node_modules", "vendor", ".venv", "venv", "__pycache__"}

LINHA_ATENCAO = re.compile(r"^\s*(ATENÇÃO|ERRO)\s+(.*)$")
LINHA_AVISO = re.compile(r"^\s*AVISO\s+(.*)$")


@dataclass
class Resultado:
    arquivo: str
    checagem: str
    estado: str  # OK | ATENÇÃO | n/a
    atencoes: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)
    nota: str = ""


def posix(caminho: str) -> str:
    return os.path.normpath(caminho).replace(os.sep, "/")


def expande_padroes(padroes: str) -> list[str]:
    """Aceita padrões separados por espaço, vírgula ou quebra de linha."""
    arquivos: set[str] = set()
    for padrao in re.split(r"[\s,]+", padroes.strip()):
        if not padrao:
            continue
        for caminho in glob.glob(padrao, recursive=True):
            partes = set(os.path.normpath(caminho).split(os.sep))
            if partes & PASTAS_IGNORADAS or not os.path.isfile(caminho):
                continue
            arquivos.add(posix(caminho))
    return sorted(arquivos)


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def arquivos_alterados(base_ref: str) -> set[str] | None:
    """Arquivos alterados contra a base do PR. None se não der para calcular."""
    if not base_ref:
        return None
    git("fetch", "--no-tags", "--depth=100", "origin", base_ref)
    for intervalo in (f"origin/{base_ref}...HEAD", f"origin/{base_ref}", base_ref):
        proc = git("diff", "--name-only", "--diff-filter=ACMR", intervalo)
        if proc.returncode == 0:
            return {posix(l.strip()) for l in proc.stdout.splitlines() if l.strip()}
    return None


def roda_ferramenta(tools_dir: str, checagem: str, arquivo: str) -> Resultado:
    pasta, script, extensoes = FERRAMENTAS[checagem]
    if not arquivo.lower().endswith(extensoes):
        return Resultado(arquivo, checagem, "n/a", nota="formato não se aplica")

    caminho_script = os.path.join(tools_dir, pasta, script)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run([sys.executable, caminho_script, arquivo], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", env=env)
    saida = proc.stdout + "\n" + proc.stderr

    if proc.returncode == 2:
        motivo = (proc.stderr.strip() or proc.stdout.strip() or "nada a avaliar").splitlines()[-1]
        return Resultado(arquivo, checagem, "n/a", nota=motivo[:120])

    atencoes, avisos = [], []
    for linha in saida.splitlines():
        m = LINHA_ATENCAO.match(linha)
        if m:
            atencoes.append(m.group(2).strip())
            continue
        m = LINHA_AVISO.match(linha)
        if m:
            avisos.append(m.group(1).strip())

    if checagem == "jsonld" and re.search(r"===\s*jsonld-graph-check:\s*0 grafo", saida):
        return Resultado(arquivo, checagem, "n/a", nota="nenhum bloco JSON-LD encontrado")

    if proc.returncode not in (0, 1):
        return Resultado(arquivo, checagem, "ATENÇÃO",
                         [f"a ferramenta terminou com código {proc.returncode}"], avisos)

    return Resultado(arquivo, checagem, "ATENÇÃO" if atencoes else "OK", atencoes, avisos)


def celula(r: Resultado) -> str:
    if r.estado == "ATENÇÃO":
        return f"ATENÇÃO ({len(r.atencoes)})"
    return r.estado


def tabela_texto(arquivos: list[str], checagens: list[str], idx: dict) -> str:
    cab = ["arquivo"] + checagens
    linhas = [[a] + [celula(idx[(a, c)]) for c in checagens] for a in arquivos]
    larg = [max(len(str(l[i])) for l in [cab] + linhas) for i in range(len(cab))]
    fmt = lambda l: "  ".join(str(v).ljust(larg[i]) for i, v in enumerate(l))
    return "\n".join([fmt(cab), fmt(["-" * w for w in larg])] + [fmt(l) for l in linhas])


def resumo_markdown(arquivos: list[str], checagens: list[str], idx: dict,
                    total_atencao: int, strict: bool) -> str:
    out = ["## GEO Lint", ""]
    if not arquivos:
        out.append("Nenhum arquivo para checar.")
        return "\n".join(out) + "\n"
    out.append("| arquivo | " + " | ".join(checagens) + " |")
    out.append("|---|" + "---|" * len(checagens))
    for a in arquivos:
        out.append(f"| `{a}` | " + " | ".join(celula(idx[(a, c)]) for c in checagens) + " |")
    out.append("")
    out.append(f"**{total_atencao}** ponto(s) de ATENÇÃO em {len(arquivos)} arquivo(s)."
               + (" Modo estrito ligado." if strict else ""))
    for a in arquivos:
        itens = [(c, idx[(a, c)]) for c in checagens if idx[(a, c)].atencoes or idx[(a, c)].avisos]
        if not itens:
            continue
        out.append("")
        out.append(f"<details><summary><code>{a}</code></summary>")
        out.append("")
        for c, r in itens:
            for msg in r.atencoes:
                out.append(f"- **{c}** ATENÇÃO: {msg}")
            for msg in r.avisos:
                out.append(f"- **{c}** aviso: {msg}")
        out.append("")
        out.append("</details>")
    out.append("")
    out.append("_Checagem mecânica. Leitura humana continua necessária._")
    return "\n".join(out) + "\n"


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    ap = argparse.ArgumentParser(
        description="Roda as checagens de GEO do LucasFerrazSEO e consolida arquivo x checagem.")
    ap.add_argument("--tools-dir", required=True,
                    help="pasta que contém os repositórios das ferramentas (citability-lint/, ...)")
    ap.add_argument("--files", default="**/*.html",
                    help="padrão(ões) glob separados por espaço ou vírgula (padrão: **/*.html)")
    ap.add_argument("--checks", default=CHECAGENS_PADRAO,
                    help=f"checagens separadas por vírgula (padrão: {CHECAGENS_PADRAO})")
    ap.add_argument("--llms-txt", default="", help="caminho de um llms.txt para validar (opcional)")
    ap.add_argument("--changed-only", action="store_true",
                    help="só arquivos alterados contra --base-ref (git diff)")
    ap.add_argument("--base-ref", default=os.environ.get("GITHUB_BASE_REF", ""),
                    help="branch base para --changed-only (padrão: $GITHUB_BASE_REF)")
    ap.add_argument("--summary", default=os.environ.get("GITHUB_STEP_SUMMARY", ""),
                    help="arquivo onde anexar o resumo em Markdown (padrão: $GITHUB_STEP_SUMMARY)")
    ap.add_argument("--json", action="store_true", help="imprime o resultado em JSON")
    ap.add_argument("--strict", action="store_true", help="código de saída 1 se houver qualquer ATENÇÃO")
    args = ap.parse_args()

    checagens = [c.strip() for c in args.checks.split(",") if c.strip()]
    desconhecidas = [c for c in checagens if c not in FERRAMENTAS or c == "llms-txt"]
    if desconhecidas:
        print(f"Checagem desconhecida: {', '.join(desconhecidas)}. "
              f"Use: {', '.join(k for k in FERRAMENTAS if k != 'llms-txt')} "
              "(o llms.txt vai por --llms-txt).", file=sys.stderr)
        sys.exit(2)

    necessarias = set(checagens) | ({"llms-txt"} if args.llms_txt else set())
    faltando = [FERRAMENTAS[c][0] for c in sorted(necessarias)
                if not os.path.isfile(os.path.join(args.tools_dir, FERRAMENTAS[c][0], FERRAMENTAS[c][1]))]
    if faltando:
        print(f"Ferramenta(s) não encontrada(s) em {args.tools_dir}: {', '.join(faltando)}", file=sys.stderr)
        sys.exit(2)

    arquivos = expande_padroes(args.files)
    if args.changed_only:
        alterados = arquivos_alterados(args.base_ref)
        if alterados is None:
            print("Aviso: --changed-only sem base de comparação (fora de pull request?). "
                  "Checando todos os arquivos do padrão.", file=sys.stderr)
        else:
            arquivos = [a for a in arquivos if a in alterados]

    idx: dict = {}
    for a in arquivos:
        for c in checagens:
            idx[(a, c)] = roda_ferramenta(args.tools_dir, c, a)

    llms_res = None
    if args.llms_txt:
        if os.path.isfile(args.llms_txt):
            llms_res = roda_ferramenta(args.tools_dir, "llms-txt", posix(args.llms_txt))
        else:
            llms_res = Resultado(args.llms_txt, "llms-txt", "ATENÇÃO", ["arquivo llms.txt não encontrado"])

    todos = list(idx.values()) + ([llms_res] if llms_res else [])
    total_atencao = sum(len(r.atencoes) for r in todos if r.estado == "ATENÇÃO")

    if args.json:
        print(json.dumps({
            "arquivos": arquivos,
            "checagens": checagens,
            "resultados": [r.__dict__ for r in todos],
            "total_atencao": total_atencao,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"\n=== geo-lint: {len(arquivos)} arquivo(s) | checagens: {', '.join(checagens)} ===\n")
        if arquivos:
            print(tabela_texto(arquivos, checagens, idx))
        else:
            print("Nenhum arquivo para checar.")
        for a in arquivos:
            linhas = [(c, m) for c in checagens for m in idx[(a, c)].atencoes]
            linhas_av = [(c, m) for c in checagens for m in idx[(a, c)].avisos]
            if linhas or linhas_av:
                print(f"\n{a}")
                for c, m in linhas:
                    print(f"  ATENÇÃO  [{c}] {m}")
                for c, m in linhas_av:
                    print(f"  aviso    [{c}] {m}")
        if llms_res:
            print(f"\nllms.txt ({llms_res.arquivo}): {celula(llms_res)}")
            for m in llms_res.atencoes:
                print(f"  ATENÇÃO  [llms-txt] {m}")
        print(f"\nTotal: {total_atencao} ponto(s) de ATENÇÃO.")
        print("(Checagem mecânica. Leitura humana continua necessária.)")

    if os.environ.get("GITHUB_ACTIONS") == "true":
        for r in todos:
            for m in r.atencoes:
                msg = m.replace("%", "%25").replace("\r", "").replace("\n", " ")
                print(f"::warning file={r.arquivo},title=geo-lint {r.checagem}::{msg}")

    if args.summary:
        md = resumo_markdown(arquivos, checagens, idx, total_atencao, args.strict)
        if llms_res:
            md += f"\n**llms.txt** (`{llms_res.arquivo}`): {celula(llms_res)}\n"
            for m in llms_res.atencoes:
                md += f"- ATENÇÃO: {m}\n"
        with open(args.summary, "a", encoding="utf-8") as fh:
            fh.write(md)

    sys.exit(1 if (args.strict and total_atencao) else 0)


if __name__ == "__main__":
    main()
