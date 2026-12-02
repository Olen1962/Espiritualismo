# Adaptações LaTeX — pt-PT

Nesta pasta são preparadas as conversões das obras de `00-fontes-primarias/` para LaTeX, com adaptação linguística para português europeu (pt-PT).

## Objetivo

Produzir ficheiros `.tex` que, uma vez compilados, gerem PDFs com:

- hiperligações internas (índice, notas de rodapé, referências cruzadas);
- ortografia e vocabulário de pt-PT;
- metadados bibliográficos completos.

## Estrutura sugerida

As subpastas espelham as correntes de `00-fontes-primarias/`:

```
05-latex-adaptacoes/
├── Espiritismo/
├── Budismo/
├── Catolicismo/
└── ...
```

## Convenção de nomes

`AAAA-MM-DD_Autor_Titulo.tex`

Exemplo: `1857_Allan-Kardec_O-Livro-dos-Esperitos.tex`

Os ficheiros auxiliares de compilação (`.aux`, `.log`, `.toc`, etc.) são ignorados pelo `.gitignore`.
