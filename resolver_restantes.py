#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Resolve manualmente os casos seguros dos 63 restantes.
Cada entrada: (ficheiro_antigo_relativo, numero_folha)
"""
import json
import os
import re
import unicodedata
import subprocess

with open('/tmp/opencode/obras_folha.json', encoding='utf-8') as f:
    folha = json.load(f)
idx_num = {o['numero']: o for o in folha}

# Resoluções seguras: (caminho_relativo, numero_folha)
RESOLUCOES = [
    ('Emmanuel/ha2000anos.pdf', 10),
    ('Emmanuel/Urgíência_-_Chico_Xavier.odt', 181),
    ('Emmanuel/enderecosdepaz.doc', 217),
    ('Emmanuel/gavetadaesperanca.doc', 178),
    ('Emmanuel/excrusaodepaz.pdf', 334),
    ('Emmanuel/coletaneasdoalem.pdf', 22),
    ('Emmanuel/Inspiraíçí£o_Chico_Xavier_Emmanuel.doc', 166),
    ('Emmanuel/50anosdepois.pdf', 11),
    ('Emmanuel/mentoresseareiros.doc', 354),
    ('Emmanuel/astronautadoalem.doc', 128),
    ('Emmanuel/Perante_Jesus_Chico_Xavier_Emmanuel.doc', 328),
    ('Emmanuel/Algo_Mais_Chico_Xavier_Emmanuel.doc', 179),
    ('Emmanuel/Francisco.C.Xavier.-.Palavras.de.Chico.Xavier.pdf', 380),
    ('Emmanuel/sintesedoutrinaria.doc', 386),
    ('Emmanuel/f797690792_348_P_ROLAS_DE_LUZ_Chico_Xavier_Emmanuel.doc', 348),
    ('Neio-Lucio/mensagensdopequenomorto.doc', 27),
    ('Humberto-de-Campos/cronicasdealemturmulo.pdf', 4),
    ('Espíritos-Diversos/correirofraterno.pdf', 105),
    ('Espíritos-Diversos/ESPERAN_A_E_LUZ_Chico_Xavier_Espíritos_Diversos.doc', 364),
    ('Espíritos-Diversos/f797829376_PAZ_E_LIBERTA_O_Chico_Xavier_Espíritos_Diversos.doc', 392),
    ('Espíritos-Diversos/P_GINAS_DE_F_Chico_Xavier_Espíritos_Diversos.doc', 308),
    ('Espíritos-Diversos/ESPERAN_A_E_VIDA_Chico_Xavier_Espíritos_Diversos.doc', 253),
    ('Espíritos-Diversos/Vozes_da_Outra_Margem_Chico_Xavier.doc', 281),
    ('Espíritos-Diversos/Horas_de_Luz_Chico_Xavier.doc', 246),
    ('Espíritos-Diversos/Confia_e_Serve_Chico_Xavier.doc', 317),
    ('Espíritos-Diversos/Esperaníça_e_Alegria_Chico_Xavier_Espíritos_Diversos.odt', 290),
    ('Espíritos-Diversos/Fonte_de_Paz_Chico_Xavier.doc', 291),
    ('Espíritos-Diversos/Vida_em_Vida_Chico_Xavier.doc', 177),
    ('Espíritos-Diversos/Bênçíos_de_Amor_Chico_Xavier_Espí­ritos_Diversos.doc', 357),
    ('Maria-Dolores/Caminhos_do_Amor_Chico_Xavier.doc', 229),
    ('Maria-Dolores/Maria_Dolores_Chico_Xavier.odt', 152),
    ('Manuel-M.-B.-Bocage/Volta_Bocage..._Chico_Xavier.doc', 30),
]


def norm(s):
    if not s: return ''
    s = s.lower()
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', s)


ok = 0
falhas = []
for rel, num in RESOLUCOES:
    antig = 'OBRAS/Francisco-Candido-Xavier/' + rel
    if not os.path.exists(antig):
        falhas.append((rel, 'origem não existe'))
        continue
    obra = idx_num.get(num)
    if not obra:
        falhas.append((rel, f'numero {num} não existe na folha'))
        continue
    ext = rel.rsplit('.', 1)[1] if '.' in rel else ''
    ano = obra['ano'] if obra['ano'] else '0000'
    datestr = f"{ano}-00-00" if len(ano) == 4 else '0000-00-00'
    subpasta = os.path.dirname(rel)
    novo_base = f"{datestr}_Francisco-Candido-Xavier_{norm(obra['titulo'])}.{ext}"
    novo_rel = os.path.join(subpasta, novo_base) if subpasta else novo_base
    novo = 'OBRAS/Francisco-Candido-Xavier/' + novo_rel
    if os.path.exists(novo):
        falhas.append((rel, 'destino já existe'))
        continue
    subprocess.run(['mv', antig, novo], check=True)
    ok += 1
    print(f"  {rel}  =>  {novo_rel}  (#{num} {obra['titulo']})")

print(f"\n{ok} renomeações efectuadas.")
if falhas:
    print(f"\nFalhas ({len(falhas)}):")
    for rel, motivo in falhas:
        print(f"  {rel}: {motivo}")