#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Regenera indice-obras.yml a partir dos ficheiros que já seguem o padrão
AAAA-MM-DD_Francisco-Candido-Xavier_titulo.ext no repositório.
"""
import os
import re
import unicodedata
import yaml

OBRAS = 'OBRAS/Francisco-Candido-Xavier'

# Carregar folha para obter metadados (título, ano, autor)
import json
with open('/tmp/opencode/obras_folha.json', encoding='utf-8') as f:
    folha = json.load(f)


def norm(s):
    if not s: return ''
    s = s.lower()
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', s)


def slug(s):
    s = s.lower()
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s


# Índice da folha por título normalizado (para recuperar metadados)
idx_tit = {}
for o in folha:
    idx_tit.setdefault(norm(o['titulo']), []).append(o)

MAPA_ENTIDADE = {
    'espíritos diversos': 'Espíritos Diversos', 'diversos': 'Espíritos Diversos',
    'emmanuel': 'Emmanuel', 'andré luiz': 'André Luiz',
    'humberto de campos': 'Humberto de Campos', 'casimiro cunha': 'Casimiro Cunha',
    'cornélio pires': 'Cornélio Pires', 'maria dolores': 'Maria Dolores',
    'meimei': 'Meimei', 'irmão x': 'Irmão X', 'jair presente': 'Jair Presente',
    'augusto cezar netto': 'Augusto Cezar Netto', 'laurinho': 'Laurinho',
    'manuel m. b. bocage': 'Manuel M. B. Bocage', 'neio lúcio': 'Neio Lúcio',
    'ricardo tadeu': 'Ricardo Tadeu', 'tiaminho': 'Tiaminho',
    'veneranda': 'Veneranda', 'maria joão de deus': 'Maria João de Deus',
    'cláudia p. galasse': 'Cláudia P. Galasse', 'autа de souza': 'Auta de Souza',
    'bezerra de menezes': 'Bezerra de Menezes', 'carlos augusto': 'Carlos Augusto',
    'irmã candoca': 'Irmã Candoca', 'francisca clotilde': 'Francisca Clotilde',
    'hilário silva': 'Hilário Silva', 'batuíra': 'Batuíra', 'marcos': 'Marcos',
    'gabriel': 'Gabriel', 'carmelo grisi': 'Carmelo Grisi',
    'walter perrone': 'Walter Perrone', 'vera cruz': 'Vera Cruz',
    'irmão jacob': 'Irmão Jacob', 'maurício g. henrique': 'Maurício G. Henrique',
    'margarida soares': 'Margarida Soares', 'roberto muszkat': 'Roberto Muszkat',
    'cristiane': 'Cristiane', 'francisco v. p. lorenz': 'Francisco V. P. Lorenz',
    'lineu de paula leão jr.': 'Lineu de Paula Leão Jr.',
    'espírito william': 'Espírito William', 'joão de deus': 'João de Deus',
}

# Percorrer ficheiros que seguem o padrão
obras = []
ids_usados = {}
padrao = re.compile(r'^(\d{4})-(\d{2})-(\d{2})_Francisco-Candido-Xavier_(.+)\.([a-zA-Z0-9]+)$')

for dirpath, _, fnames in os.walk(OBRAS):
    for fn in fnames:
        m = padrao.match(fn)
        if not m:
            continue
        ano, mes, dia, titulo_slug, ext = m.groups()
        # recuperar título original a partir do slug (aproximado)
        # procurar na folha pelo slug normalizado
        titulo_original = titulo_slug.replace('-', ' ').title()
        # tentar encontrar na folha
        cands = idx_tit.get(norm(titulo_slug), [])
        if cands:
            obra_folha = cands[0]
            titulo_original = obra_folha['titulo']
            entidade = MAPA_ENTIDADE.get(obra_folha['autor'].strip().lower(), obra_folha['autor'].strip())
            num_cron = obra_folha['numero']
            ano_folha = obra_folha['ano']
        else:
            entidade = None
            num_cron = None
            ano_folha = ano if ano != '0000' else None

        base_id = slug(titulo_original)
        if base_id in ids_usados:
            ids_usados[base_id] += 1
            oid = f"{base_id}-{ids_usados[base_id]}"
        else:
            ids_usados[base_id] = 0
            oid = base_id

        obras.append({
            'id': oid,
            'titulo': titulo_original,
            'numero_cronologico': num_cron,
            'autor_material': 'Francisco Cândido Xavier',
            'entidade_espiritual': entidade,
            'ano': ano_folha,
            'idioma_original': 'pt',
            'corrente': 'Espiritismo',
            'estado': 'fonte-disponivel',
            'ficheiros': {
                'fonte': os.path.join(dirpath, fn),
            },
        })

obras.sort(key=lambda o: (o['numero_cronologico'] is None, o['numero_cronologico'] or 0))

cabecalho = (
    "# Índice central de obras — Espiritualismo\n"
    "# Fonte de verdade versionada. Cada obra tem um 'id' estável que nunca muda,\n"
    "# mesmo que o ficheiro seja renomeado. Referenciar obras por 'id' nos artigos.\n\n"
)

with open('indice-obras.yml', 'w', encoding='utf-8') as f:
    f.write(cabecalho)
    yaml.dump({'obras': obras}, f, allow_unicode=True, sort_keys=False, default_flow_style=False, width=1000)

print(f"indice-obras.yml regenerado com {len(obras)} obras.")
with open('indice-obras.yml', encoding='utf-8') as f:
    dados = yaml.safe_load(f)
print(f"Validação OK: {len(dados['obras'])} obras.")