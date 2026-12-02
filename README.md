# Espiritualismo

Projeto de leitura espiritualista, com fontes diversas e adaptação contínua para português europeu.

## Objetivo

Reunir, organizar e partilhar obras, artigos, periódicos e materiais multimédia sobre Espiritualismo, construindo pontes de união entre as diferentes tradições e fontes.

## Estrutura do projeto

| Pasta | Conteúdo |
|-------|----------|
| `OBRAS/` | **Todas as obras fonte**, organizadas por autor (armazenamento centralizado) |
| `00-fontes-primarias/` | **Departamentos** com links (Markdown) para as obras em `OBRAS/` |
| `01-comentarios-e-estudos/` | Comentários, interpretações e roteiros de leitura |
| `02-artigos-e-textos/` | Artigos soltos, ensaios e pontes de união entre fontes |
| `03-periodicos/` | Revistas, boletins e edições periódicas |
| `04-multimedia/` | Áudio, vídeo e imagens |
| `05-latex-adaptacoes/` | Conversões das obras para LaTeX em português europeu (pt-PT) |
| `99-diversos/` | Ficheiros ainda por classificar, organizados por tipo |

### Ficheiros de navegação

- [`CATALOGO.md`](./CATALOGO.md) — catálogo de obras com metadados (autor, ano, idioma, estado de conversão, etc.).
- [`INDICE.md`](./INDICE.md) — índice de leitura organizado por pasta.

### Departamentos em `00-fontes-primarias/`

Cada departamento contém apenas **links (Markdown)** para as obras armazenadas em [`OBRAS/`](./OBRAS/). Não há cópias duplicadas.

- [Budismo](./00-fontes-primarias/Budismo/README.md)
- [Catolicismo](./00-fontes-primarias/Catolicismo/README.md)
- [Confucionismo](./00-fontes-primarias/Confucionismo/README.md)
- [Espiritismo](./00-fontes-primarias/Espiritismo/README.md) — inclui a coleção "A Vida no Mundo Espiritual" e obras de André Luiz, Chico Xavier, Kardec, etc. **Nota:** Francisco Cândido Xavier é o autor material; André Luiz, Emmanuel, Espíritos Diversos, Maria Dolores e Ricardo Tadeu são subautores (entidades espirituais).
- [Induísmo](./00-fontes-primarias/Induísmo/README.md)
- [Islamismo](./00-fontes-primarias/Islamismo/README.md)
- [Judaísmo](./00-fontes-primarias/Judaísmo/README.md)
- [Taoísmo](./00-fontes-primarias/Taoísmo/README.md)
- [Teosofia](./00-fontes-primarias/Teosofia/README.md) — inclui Blavatsky e a Doutrina Secreta
- [Totemismo](./00-fontes-primarias/Totemismo/README.md) — inclui Xamãs, Indígenas, Pagés
- [Matriz-africana](./00-fontes-primarias/Matriz-africana/README.md) — inclui Umbanda, Quimbanda, Candomblé e Orixás Ancestrais (Rubens Saraceni)

Dentro de `Totemismo/` podem ser discernidas correntes diversas, como Xamãs, Indígenas, Pagés e outras.

Dentro de `Matriz-africana/` estão as correntes Umbanda, Quimbanda e Candomblé — tradições de matriz africana, vivas e praticadas atualmente, com forte componente ritual e mediúnico. Aqui cabem também fontes africanas antigas, como o Livro dos Mortos do Antigo Egipto.

Outras correntes podem ser adicionadas à medida que o projeto cresça, sempre privilegiando as mais conhecidas e professadas.

## Língua

Todos os conteúdos produzidos neste repositório são redigidos e adaptados para **português europeu (pt-PT)**. Sempre que uma obra seja convertida ou transcrita (por exemplo para LaTeX), a adaptação linguística será feita para esta variante.

## Como contribuir

1. Coloque os ficheiros de obras na pasta `OBRAS/<Autor>/` (armazenamento centralizado).
2. Use nomes de ficheiro sem espaços nem caracteres especiais, seguindo o padrão:
   `AAAA-MM-DD_Autor_Titulo.ext`
3. Adicione links nos departamentos correspondentes em `00-fontes-primarias/<Corrente>/README.md`.
4. Registe novas entradas no ficheiro [`CATALOGO.md`](./CATALOGO.md).
5. Faça commit e push para o branch `main`.

## Licença

Este projeto está disponível para partilha e estudo. Respeite os direitos de autor de cada obra incluída.
