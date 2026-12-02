#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
adiciona_em_falta.py — Acrescenta ao indice-obras.yml as obras da folha
cronológica que ainda não têm ficheiro no repositório (estado: em-falta).

Fonte da folha: /tmp/opencode/obras_folha.json  (412 registos extraídos do XLSX)
"""
import json
import re
import unicodedata

import yaml

YAML_PATH = "indice-obras.yml"
FOLHA_PATH = "/tmp/opencode/obras_folha.json"

MAPA_ENTIDADE = {
    "andrè luiz": "André Luiz", "andré luiz": "André Luiz",
    "andrè luiz – lucius": "André Luiz / Lucius",
    "andré luiz – lucius": "André Luiz / Lucius",
    "augusto cezar netto": "Augusto Cezar Netto",
    "autа de souza": "Auta de Souza", "batuíra": "Batuíra",
    "bezerra de menezes": "Bezerra de Menezes",
    "carlos augusto": "Carlos Augusto", "carmelo grisi": "Carmelo Grisi",
    "casimiro cunha": "Casimiro Cunha",
    "cláudia p. galasse": "Cláudia P. Galasse",
    "cornélio pires": "Cornélio Pires", "cristiane": "Cristiane",
    "diversos": "Espíritos Diversos", "emmanuel": "Emmanuel",
    "emmanuel / andré luiz": "Emmanuel / André Luiz",
    "emmanuel / espíritos diversos": "Emmanuel / Espíritos Diversos",
    "emmanuel / irmão josé": "Emmanuel / Irmão José",
    "espírito william": "Espírito William",
    "espíritos diversos": "Espíritos Diversos",
    "francisca clotilde": "Francisca Clotilde",
    "francisco v. p. lorenz": "Francisco V. P. Lorenz",
    "gabriel": "Gabriel", "hilário silva": "Hilário Silva",
    "humberto de campos": "Humberto de Campos",
    "irmã candoca": "Irmã Candoca", "irmão jacob": "Irmão Jacob",
    "irmão x": "Irmão X", "jair presente": "Jair Presente",
    "joão de deus": "João de Deus", "laurinho": "Laurinho",
    "lineu de paula leão jr.": "Lineu de Paula Leão Jr.",
    "manuel m. b. bocage": "Manuel M. B. Bocage",
    "marcos": "Marcos", "margarida soares": "Margarida Soares",
    "maria dolores": "Maria Dolores",
    "maria dolores / meimei": "Maria Dolores / Meimei",
    "maria joão de deus": "Maria João de Deus",
    "maurício g. henrique": "Maurício G. Henrique",
    "meimei": "Meimei", "neio lúcio": "Neio Lúcio",
    "ricardo tadeu": "Ricardo Tadeu", "roberto muszkat": "Roberto Muszkat",
    "tiaminho": "Tiaminho", "veneranda": "Veneranda",
    "vera cruz": "Vera Cruz", "walter perrone": "Walter Perrone",
}


def slug(s):
    s = s.lower()
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def entidade(autor):
    if not autor:
        return None
    return MAPA_ENTIDADE.get(autor.strip().lower(), autor.strip())


def main():
    folha = json.load(open(FOLHA_PATH, encoding="utf-8"))
    dados = yaml.safe_load(open(YAML_PATH, encoding="utf-8"))
    obras = dados["obras"]

    nums_presentes = set(
        o["numero_cronologico"] for o in obras if o.get("numero_cronologico") is not None
    )
    ids_usados = set(o["id"] for o in obras)

    em_falta = [o for o in folha if o["numero"] not in nums_presentes]
    em_falta.sort(key=lambda o: o["numero"])

    novos = 0
    for o in em_falta:
        base_id = slug(o["titulo"])
        oid = base_id
        i = 1
        while oid in ids_usados:
            i += 1
            oid = f"{base_id}-{i}"
        ids_usados.add(oid)

        obras.append({
            "id": oid,
            "titulo": o["titulo"],
            "numero_cronologico": o["numero"],
            "autor_material": "Francisco Cândido Xavier",
            "entidade_espiritual": entidade(o.get("autor")),
            "ano": o["ano"] if o["ano"] else None,
            "idioma_original": "pt",
            "corrente": "Espiritismo",
            "estado": "em-falta",
            "ficheiros": None,
        })
        novos += 1

    # Ordenar: em-falta para o fim, depois por numero
    obras.sort(key=lambda x: (
        x.get("estado") == "em-falta",
        x["numero_cronologico"] is None,
        x["numero_cronologico"] or 0,
    ))

    cabecalho = (
        "# Índice central de obras — Espiritualismo\n"
        "# Fonte de verdade versionada. Cada obra tem um 'id' estável que nunca muda,\n"
        "# mesmo que o ficheiro seja renomeado. Referenciar obras por 'id' nos artigos.\n"
        "# estado: fonte-disponivel | em-falta (sem ficheiro no repo)\n\n"
    )
    with open(YAML_PATH, "w", encoding="utf-8") as f:
        f.write(cabecalho)
        yaml.dump({"obras": obras}, f, allow_unicode=True, sort_keys=False,
                  default_flow_style=False, width=1000)

    print(f"Acrescentadas {novos} obras em-falta. Total agora: {len(obras)}.")


if __name__ == "__main__":
    main()