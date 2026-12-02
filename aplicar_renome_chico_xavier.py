#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script único: renomeia obras de Francisco Cândido Xavier conforme
Chico_Xavier_Obras_Cronologicas_412.xlsx e atualiza links no README.
Requisitos: Python 3 (stdlib apenas). Executa a partir da raiz do repositório.
"""
import json
import os
import re
import subprocess
import sys
import zipfile
import html
from collections import Counter

XLSX = '99-diversos/Chico_Xavier_Obras_Cronologicas_412.xlsx'
OBRAS_RAIZ = 'OBRAS/Francisco-Candido-Xavier'
README = '00-fontes-primarias/Espiritismo/README.md'
MAPEAMENTO_JSON = 'propostas_rename.json'
PREFIXO = OBRAS_RAIZ + '/'  # caminhos relativos à raiz do repositório


def norm(s):
    if not s:
        return ''
    s = s.lower()
    subs = {
        'á': 'a', 'à': 'a', 'â': 'a', 'ã': 'a', 'ä': 'a',
        'é': 'e', 'ê': 'e', 'ë': 'e',
        'í': 'i', 'î': 'i', 'ï': 'i',
        'ó': 'o', 'ô': 'o', 'õ': 'o', 'ö': 'o',
        'ú': 'u', 'û': 'u', 'ü': 'u',
        'ç': 'c', 'ñ': 'n',
    }
    out = [subs.get(ch, ch) for ch in s]
    s = ''.join(out)
    s = re.sub(r'[^a-z0-9]', '', s)
    return s


def ler_xlsx(caminho):
    z = zipfile.ZipFile(caminho)
    xml = z.read('xl/worksheets/sheet1.xml').decode('utf-8')
    obras = []
    for m in re.finditer(r'<row r="(\d+)".*?</row>', xml, re.DOTALL):
        row_xml = m.group(0)
        cells = {}
        for cm in re.finditer(r'<c r="([A-D])\d+"[^>]*>(.*?)</c>', row_xml, re.DOTALL):
            col = cm.group(1)
            content = cm.group(2)
            v = None
            mi = re.search(r'<is><t[^>]*>(.*?)</t></is>', content, re.DOTALL)
            if mi:
                v = html.unescape(mi.group(1))
            else:
                mv = re.search(r'<v>(.*?)</v>', content)
                if mv:
                    v = html.unescape(mv.group(1))
            cells[col] = v
        if 'B' in cells and cells['B'] and cells.get('A') not in (None,):
            try:
                num = int(cells['A'])
            except (TypeError, ValueError):
                continue
            obras.append({
                'numero': num,
                'titulo': cells['B'].strip(),
                'autor': cells.get('C', '').strip(),
                'ano': str(cells.get('D', '')).strip(),
            })
    return obras


def listar_ficheiros(raiz):
    ficheiros = []
    for dirpath, dirnames, filenames in os.walk(raiz):
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, raiz)
            ficheiros.append((rel, full, fn))
    return ficheiros


def construir_mapeamento(obras, ficheiros):
    idx_num = {o['numero']: o for o in obras}
    idx_titulo = {}
    for o in obras:
        idx_titulo.setdefault(norm(o['titulo']), []).append(o)

    propostas = []
    sem_match = []
    usados = set()

    for rel, full, fn in ficheiros:
        base = fn.rsplit('.', 1)[0] if '.' in fn else fn
        ext = fn.rsplit('.', 1)[1] if '.' in fn else ''
        obra = None
        fonte = ''
        m = re.match(r'^(\d+)[_\-]', base)
        if m:
            num = int(m.group(1))
            if num in idx_num and num not in usados:
                obra = idx_num[num]
                fonte = 'numero'
        if obra is None:
            kn = norm(base)
            cands = [o for o in idx_titulo.get(kn, []) if o['numero'] not in usados]
            if cands:
                obra = cands[0]
                fonte = 'titulo'
        if obra is None:
            sem_match.append((rel, ext, base))
            continue
        usados.add(obra['numero'])
        propostas.append({
            'antigo': PREFIXO + rel,
            'novo': None,
            'ext': ext,
            'numero': obra['numero'],
            'ano': obra['ano'],
            'autor_folha': obra['autor'],
            'titulo': obra['titulo'],
            'fonte': fonte,
            'rel_antigo': rel,  # relativo à subpasta OBRAS/Francisco-Candido-Xavier
        })

    for p in propostas:
        ano = p['ano'] if p['ano'] else '0000'
        datestr = f"{ano}-00-00" if len(ano) == 4 else '0000-00-00'
        subpasta = os.path.dirname(p['rel_antigo'])
        titulo_norm = norm(p['titulo'])
        novo_rel = f"{datestr}_Francisco-Candido-Xavier_{titulo_norm}.{p['ext']}"
        p['novo'] = PREFIXO + (os.path.join(subpasta, novo_rel) if subpasta else novo_rel)

    return propostas, sem_match


def executar_git_mv(propostas):
    erros = []
    realizados = []
    for p in propostas:
        antig = p['antigo']
        nov = p['novo']
        if antig == nov:
            continue
        cmd = ['git', 'mv', antig, nov]
        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            realizados.append((antig, nov))
        except subprocess.CalledProcessError as e:
            erros.append((antig, nov, e.stderr.strip()))
            print(f"ERRO: {antig} => {nov}\n  {e.stderr.strip()}")
    return realizados, erros


def atualizar_readme(propostas):
    if not os.path.exists(README):
        print(f"README não encontrado: {README}")
        return 0, []

    # índice por nome de ficheiro base (links no README não têm subpasta)
    indice_base = {}
    for p in propostas:
        base = p['antigo'].split('/')[-1]
        indice_base.setdefault(base, []).append(p['novo'])

    with open(README, encoding='utf-8') as f:
        conteudo = f.read()

    padrao = re.compile(
        r'(\[abrir\]\()\.\./\.\./OBRAS/Francisco-Candido-Xavier/([^)]+)(\))'
    )

    substituicoes = []
    nao_encontrados = []

    def replacer(m):
        prefixo, caminho_readme, sufixo = m.group(1), m.group(2), m.group(3)
        base = caminho_readme.split('/')[-1]
        candidatos = indice_base.get(base, [])
        if len(candidatos) == 1:
            novo_completo = candidatos[0]  # ex: OBRAS/Francisco-Candido-Xavier/André-Luiz/...
            # tirar o prefixo para ficar só o caminho relativo dentro da pasta
            caminho_rel = novo_completo[len(PREFIXO):]
            substituicoes.append((caminho_readme, caminho_rel))
            return f"{prefixo}../../OBRAS/Francisco-Candido-Xavier/{caminho_rel}{sufixo}"
        nao_encontrados.append(caminho_readme)
        return m.group(0)

    novo_conteudo = padrao.sub(replacer, conteudo)

    if novo_conteudo != conteudo:
        with open(README, 'w', encoding='utf-8') as f:
            f.write(novo_conteudo)

    return len(substituicoes), nao_encontrados


def main():
    if not os.path.exists(XLSX):
        print(f"ERRO: não encontrei {XLSX}")
        sys.exit(1)
    if not os.path.isdir(OBRAS_RAIZ):
        print(f"ERRO: não encontrei a pasta {OBRAS_RAIZ}")
        sys.exit(1)

    print("1. Lendo folha de cálculo...")
    obras = ler_xlsx(XLSX)
    print(f"   {len(obras)} obras lidas da folha.")

    print("2. Listando ficheiros em {OBRAS_RAIZ}/...")
    ficheiros = listar_ficheiros(OBRAS_RAIZ)
    print(f"   {len(ficheiros)} ficheiros encontrados.")

    print("3. Construindo mapeamento antigo -> novo...")
    propostas, sem_match = construir_mapeamento(obras, ficheiros)
    print(f"   {len(propostas)} com proposta de renome.")
    print(f"   {len(sem_match)} sem correspondência automática (rever manualmente).")

    novos = [p['novo'] for p in propostas]
    c = Counter(novos)
    colisoes = {n: k for n, k in c.items() if k > 1}
    if colisoes:
        print(f"   AVISO: {len(colisoes)} colisões de nome destino!")
        for n, k in colisoes.items():
            print(f"     {n} ({k}x)")
        sys.exit(1)
    else:
        print("   Sem colisões de nomes destino.")

    with open(MAPEAMENTO_JSON, 'w', encoding='utf-8') as f:
        json.dump(propostas, f, ensure_ascii=False, indent=2)
    print(f"   Mapeamento guardado em {MAPEAMENTO_JSON}.")

    print("\n4. Executando renomeação (git mv)...")
    realizados, erros = executar_git_mv(propostas)
    print(f"   {len(realizados)} renomeações efectuadas.")
    if erros:
        print(f"   {len(erros)} erros (ver acima).")

    print("\n5. Atualizando links no README...")
    n_links, nao_encontrados = atualizar_readme(propostas)
    print(f"   {n_links} links actualizados em {README}.")
    if nao_encontrados:
        print(f"   {len(nao_encontrados)} links não resolvidos:")
        for x in nao_encontrados[:30]:
            print(f"     {x}")
        if len(nao_encontrados) > 30:
            print(f"     ... e mais {len(nao_encontrados)-30}")

    with open('sem_match.json', 'w', encoding='utf-8') as f:
        json.dump([{'ficheiro': r, 'ext': e, 'base': b} for r, e, b in sem_match],
                  f, ensure_ascii=False, indent=2)
    print(f"   Lista de sem-match guardada em sem_match.json ({len(sem_match)} ficheiros).")

    print("\nConcluído. Recomendo: git status, revisar e depois git commit.")


if __name__ == '__main__':
    main()
