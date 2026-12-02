#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tenta resolver os 92 sem match com matching mais agressivo.
Gera propostas_sem_match.json com o que conseguir resolver.
"""
import json
import os
import re
import unicodedata

with open('propostas_rename.json', encoding='utf-8') as f:
    propostas = json.load(f)
with open('sem_match.json', encoding='utf-8') as f:
    sem_match = json.load(f)
with open('/tmp/opencode/obras_folha.json', encoding='utf-8') as f:
    folha = json.load(f)


def norm(s):
    if not s:
        return ''
    s = s.lower()
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z0-9]', '', s)
    return s


# Índice da folha por título normalizado
idx_tit = {}
for o in folha:
    idx_tit.setdefault(norm(o['titulo']), []).append(o)
idx_num = {o['numero']: o for o in folha}

# Números já usados nas propostas
usados = set(p['numero'] for p in propostas)


def limpar_base(base):
    """Remove prefixos aleatórios e sufixos 'Chico_Xavier' para isolar o título."""
    b = base
    # remover prefixo fNNNNNNN_ ou fNNNNNNN-
    b = re.sub(r'^f\d+[_]', '', b)
    b = re.sub(r'^f\d+[-]', '', b)
    # remover prefixo numérico (ex: 281__, 203__, 115_)
    b = re.sub(r'^\d+[_]+', '', b)
    b = re.sub(r'^\d+[-]', '', b)
    # remover 'Chico_Xavier' e variantes do meio/fim
    b = re.sub(r'[_\-]*Chico[_\-]?Xavier[_\-]*', ' ', b, flags=re.IGNORECASE)
    b = re.sub(r'[_\-]*Francisco[_\-]?Candido[_\-]?Xavier[_\-]*', ' ', b, flags=re.IGNORECASE)
    # remover 'Espíritos_Diversos', 'Emmanuel', etc. do fim
    b = re.sub(r'[_\-]*Esp[íi]ritos[_\-]?Diversos[_\-]*', ' ', b, flags=re.IGNORECASE)
    b = re.sub(r'[_\-]*Emmanuel[_\-]*', ' ', b, flags=re.IGNORECASE)
    # remover extensões de codificação quebrada
    b = b.replace('íçí£', 'ç').replace('í©', 'é').replace('í£', 'ã')
    return b.strip()


resolvidos = []
nao_resolvidos = []

for item in sem_match:
    ficheiro = item['ficheiro']
    base = item['base']
    ext = item['ext']

    # 1. Tentar número inicial
    m = re.match(r'^(\d+)[_\-]', base)
    obra = None
    if m:
        num = int(m.group(1))
        if num in idx_num and num not in usados:
            obra = idx_num[num]

    # 2. Tentar título limpo
    if obra is None:
        limpo = limpar_base(base)
        kn = norm(limpo)
        cands = [o for o in idx_tit.get(kn, []) if o['numero'] not in usados]
        if cands:
            obra = cands[0]

    # 3. Tentar match parcial (título contido)
    if obra is None:
        limpo = limpar_base(base)
        kn = norm(limpo)
        for o in folha:
            if o['numero'] in usados:
                continue
            kt = norm(o['titulo'])
            if kt and (kt in kn or kn in kt) and len(kt) > 3:
                obra = o
                break

    if obra is None:
        nao_resolvidos.append(item)
        continue

    usados.add(obra['numero'])
    ano = obra['ano'] if obra['ano'] else '0000'
    datestr = f"{ano}-00-00" if len(ano) == 4 else '0000-00-00'
    subpasta = os.path.dirname(ficheiro)
    novo_base = f"{datestr}_Francisco-Candido-Xavier_{norm(obra['titulo'])}.{ext}"
    novo = os.path.join(subpasta, novo_base) if subpasta else novo_base
    resolvidos.append({
        'antigo': 'OBRAS/Francisco-Candido-Xavier/' + ficheiro,
        'novo': 'OBRAS/Francisco-Candido-Xavier/' + novo,
        'rel_antigo': ficheiro,
        'numero': obra['numero'],
        'ano': obra['ano'],
        'titulo': obra['titulo'],
        'autor_folha': obra['autor'],
        'ext': ext,
    })

print(f"Resolvidos agora: {len(resolvidos)}")
print(f"Ainda sem match: {len(nao_resolvidos)}")
print()
print("=== RESOLVIDOS ===")
for r in resolvidos:
    print(f"  {r['rel_antigo']}  =>  {r['novo'].split('Francisco-Candido-Xavier/')[1]}  (#{r['numero']} {r['titulo']})")

with open('propostas_sem_match.json', 'w', encoding='utf-8') as f:
    json.dump(resolvidos, f, ensure_ascii=False, indent=2)
with open('sem_match_restantes.json', 'w', encoding='utf-8') as f:
    json.dump(nao_resolvidos, f, ensure_ascii=False, indent=2)
print(f"\nGuardado propostas_sem_match.json e sem_match_restantes.json")