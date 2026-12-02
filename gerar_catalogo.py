#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gerar_catalogo.py — Gera CATALOGO.md e INDICE.md a partir da base local.

Fonte de dados:  obras.db  (gerada por gerar_db.py)
Saídas:          CATALOGO.md  (tabela completa de obras)
                 INDICE.md    (índice agrupado por entidade espiritual)

Uso:
    python3 gerar_db.py          # primeiro garantir que a base está actualizada
    python3 gerar_catalogo.py
"""
import os
import sqlite3
import sys

DB_PATH = "obras.db"
CATALOGO_PATH = "CATALOGO.md"
INDICE_PATH = "INDICE.md"


def fmt_ano(ano):
    return ano if ano else "—"


def fmt_num(n):
    return str(n) if n is not None else "—"


def escapar(s):
    """Escapa pipes para não partir a tabela Markdown."""
    if s is None:
        return ""
    return str(s).replace("|", "\\|")


def gerar_catalogo(cur):
    cur.execute(
        """
        SELECT id, titulo, numero_cronologico, autor_material,
               entidade_espiritual, ano, idioma_original, estado
        FROM obras
        ORDER BY
            CASE WHEN numero_cronologico IS NULL THEN 1 ELSE 0 END,
            numero_cronologico,
            titulo
        """
    )
    linhas = cur.fetchall()

    out = []
    out.append("# Catálogo de Obras — Espiritualismo\n")
    out.append(
        "Catálogo gerado automaticamente a partir de `indice-obras.yml` "
        "(via `obras.db`). Para alterar dados, edite o YAML e volte a correr "
        "`gerar_db.py` e `gerar_catalogo.py`.\n"
    )
    out.append(f"**Total: {len(linhas)} obras.**\n")
    out.append("## Obras registadas\n")
    out.append("| Nº | Título | Autor material | Entidade espiritual | Ano | Idioma | Estado |")
    out.append("|----|--------|----------------|---------------------|-----|--------|--------|")

    for (oid, titulo, num, autor, ent, ano, idioma, estado) in linhas:
        out.append(
            f"| {fmt_num(num)} | {escapar(titulo)} | {escapar(autor)} | "
            f"{escapar(ent)} | {fmt_ano(ano)} | {escapar(idioma)} | {escapar(estado)} |"
        )

    out.append("")
    with open(CATALOGO_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return len(linhas)


def gerar_indice(cur):
    # Agrupar por entidade
    cur.execute(
        """
        SELECT entidade_espiritual, id, titulo, ano, numero_cronologico
        FROM obras
        ORDER BY
            CASE WHEN entidade_espiritual IS NULL THEN 1 ELSE 0 END,
            entidade_espiritual,
            CASE WHEN numero_cronologico IS NULL THEN 1 ELSE 0 END,
            numero_cronologico
        """
    )
    linhas = cur.fetchall()

    # Agrupar preservando ordem
    grupos = {}
    ordem = []
    for ent, oid, titulo, ano, num in linhas:
        chave = ent if ent else "(sem entidade)"
        if chave not in grupos:
            grupos[chave] = []
            ordem.append(chave)
        grupos[chave].append((oid, titulo, ano, num))

    out = []
    out.append("# Índice de Leitura — Espiritualismo\n")
    out.append(
        "Índice gerado automaticamente a partir de `indice-obras.yml` (via `obras.db`).\n"
    )
    out.append("> As obras estão centralizadas em [`OBRAS/`](./OBRAS/), organizadas por autor.\n")

    for chave in ordem:
        itens = grupos[chave]
        out.append(f"## {chave} ({len(itens)})\n")
        for oid, titulo, ano, num in itens:
            ano_s = f" ({ano})" if ano else ""
            num_s = f"#{num} " if num is not None else ""
            out.append(f"- {num_s}[{titulo}](./OBRAS/) — {oid}{ano_s}")
        out.append("")

    with open(INDICE_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return len(linhas), len(ordem)


def main():
    if not os.path.exists(DB_PATH):
        sys.exit(f"ERRO: {DB_PATH} não encontrado. Corra primeiro `python3 gerar_db.py`.")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    n_cat = gerar_catalogo(cur)
    n_ind, n_grupos = gerar_indice(cur)
    conn.close()

    print(f"CATALOGO.md gerado: {n_cat} obras.")
    print(f"INDICE.md gerado: {n_ind} obras em {n_grupos} grupos (entidades).")


if __name__ == "__main__":
    main()