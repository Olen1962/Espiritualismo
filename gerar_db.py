#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gerar_db.py — Constrói a base de dados local (SQLite) a partir do YAML.

Fonte de verdade:  indice-obras.yml  (versionado no Git)
Cache derivada:    obras.db          (NÃO versionar — reconstrói-se a qualquer momento)

Uso:
    python3 gerar_db.py            # cria/actualiza obras.db
    python3 gerar_db.py --quiet    # sem mensagens

Esquema:
    obras     (id PK, titulo, numero_cronologico, autor_material,
               entidade_espiritual, ano, idioma_original, corrente, estado)
    ficheiros (obra_id FK, tipo, caminho)
"""
import argparse
import os
import sqlite3
import sys

import yaml

YAML_PATH = "indice-obras.yml"
DB_PATH = "obras.db"


def criar_esquema(cur):
    cur.executescript(
        """
        DROP TABLE IF EXISTS ficheiros;
        DROP TABLE IF EXISTS obras;

        CREATE TABLE obras (
            id                  TEXT PRIMARY KEY,
            titulo              TEXT NOT NULL,
            numero_cronologico  INTEGER,
            autor_material      TEXT,
            entidade_espiritual TEXT,
            ano                 TEXT,
            idioma_original     TEXT,
            corrente            TEXT,
            estado              TEXT
        );

        CREATE TABLE ficheiros (
            obra_id  TEXT NOT NULL,
            tipo     TEXT NOT NULL,
            caminho  TEXT,
            FOREIGN KEY (obra_id) REFERENCES obras(id) ON DELETE CASCADE
        );

        CREATE INDEX idx_obras_entidade ON obras(entidade_espiritual);
        CREATE INDEX idx_obras_ano      ON obras(ano);
        CREATE INDEX idx_obras_estado   ON obras(estado);
        CREATE INDEX idx_ficheiros_obra ON ficheiros(obra_id);
        """
    )


def main():
    ap = argparse.ArgumentParser(description="Gera obras.db a partir de indice-obras.yml")
    ap.add_argument("--quiet", action="store_true", help="sem mensagens")
    args = ap.parse_args()

    if not os.path.exists(YAML_PATH):
        sys.exit(f"ERRO: {YAML_PATH} não encontrado.")

    with open(YAML_PATH, encoding="utf-8") as f:
        dados = yaml.safe_load(f)

    obras = dados.get("obras", [])

    # Ligar (ou recriar) a base
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    criar_esquema(cur)

    n_obras = 0
    n_fich = 0
    for o in obras:
        cur.execute(
            """
            INSERT INTO obras (id, titulo, numero_cronologico, autor_material,
                               entidade_espiritual, ano, idioma_original, corrente, estado)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                o.get("id"),
                o.get("titulo"),
                o.get("numero_cronologico"),
                o.get("autor_material"),
                o.get("entidade_espiritual"),
                o.get("ano"),
                o.get("idioma_original"),
                o.get("corrente"),
                o.get("estado"),
            ),
        )
        n_obras += 1

        fich = o.get("ficheiros") or {}
        for tipo, caminho in fich.items():
            cur.execute(
                "INSERT INTO ficheiros (obra_id, tipo, caminho) VALUES (?, ?, ?)",
                (o.get("id"), tipo, caminho),
            )
            n_fich += 1

    conn.commit()

    # Estatísticas rápidas
    cur.execute("SELECT COUNT(*) FROM obras")
    total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(DISTINCT entidade_espiritual) FROM obras")
    n_ent = cur.fetchone()[0]
    conn.close()

    if not args.quiet:
        print(f"obras.db gerado: {n_obras} obras, {n_fich} ficheiros, {n_ent} entidades.")
        print(f"Base: {os.path.abspath(DB_PATH)}")


if __name__ == "__main__":
    main()