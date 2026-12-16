# ARA 114 · Banco de Dados Essencial

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="84" alt="logo do ARA 114 — um cilindro de banco de dados">

**Tabelas, consultas e modelagem para iniciantes — monte a pergunta com pílulas, a tabela responde.**

Um banco de dados é, no fundo, um conjunto de tabelas: cada linha é um
registro (um produto), cada coluna é um atributo (nome, preço, estoque).
Consultar é fazer uma pergunta à tabela. O ARA 114 deixa você montar essa
pergunta clicando em pílulas — categoria, preço máximo, só em estoque, ordem —
e mostra três coisas ao mesmo tempo: as linhas que respondem, o **SQL** que
você acabou de escrever sem perceber (com `?` no lugar dos valores, do jeito
seguro) e o passo a passo do que o banco fez com cada cláusula.

Tudo roda local e privado, só em `127.0.0.1:1140`, com dados fictícios de uma
papelaria, sem rede externa e sem nenhuma dependência — só a biblioteca padrão
do Python.

## O que ele faz

- **Consulta por pílulas**: filtros `WHERE` (categoria, preço, estoque),
  `ORDER BY` e a tabela como herói da tela, com o número de linhas em destaque
  e estoque zerado em vermelho.
- **SQL gerado com parâmetros**: os valores nunca são colados no texto da
  consulta — viram `?` com a lista de parâmetros ao lado. É assim que se
  escreve consulta de verdade, sem abrir porta para injeção de SQL.
- **Passo a passo**: `FROM` → cada `WHERE` → `ORDER BY` → `LIMIT` → `SELECT`,
  com a contagem de linhas depois de cada etapa.
- **Tabelas & modelagem**: as duas tabelas de exemplo (`produtos` e
  `clientes`) coluna a coluna, com tipo e papel de cada uma, e a modelagem
  resumida em 5 ideias (um tipo de coisa por tabela, chave primária, não
  guarde o que dá para calcular, não repita dado, um valor por célula).
- **Sua própria consulta** em JSON pela CLI ou pela API: tabela, colunas,
  filtros (`=`, `!=`, `>`, `<`, `>=`, `<=`, `contem`), ordenação e limite,
  com erros explicados em português.

## Demonstração (saída real de `./bin/ara114 demo`)

```text
A pergunta de hoje:
“quais produtos de papelaria estão em estoque, do mais barato ao mais caro?”

A pergunta em SQL (com ? no lugar dos valores — assim se escreve com segurança):
  SELECT nome, categoria, preco, estoque FROM produtos WHERE categoria = ? AND estoque > ? ORDER BY preco ASC;
  parâmetros: ['papelaria', 0]

Passo a passo do que o banco faz:
  1. FROM produtos: começo com as 12 linhas da tabela.
  2. WHERE categoria = 'papelaria': de 12 para 4 linha(s).
  3. WHERE estoque > 0: de 4 para 3 linha(s).
  4. ORDER BY preco asc: linhas reordenadas.
  5. SELECT nome, categoria, preco, estoque: mostro só essas colunas.

Resultado: 3 linha(s) de 12 da tabela produtos.
  Borracha branca macia              | papelaria    | 2,90         | 205
  Caneta esferográfica azul          | papelaria    | 3,50         | 310
  Caderno pautado 200 folhas         | papelaria    | 24,90        | 42
```

![print da interface](assets/print.png)

![gráfico: produtos por categoria](assets/grafico.svg)

## Como rodar

Requer Python 3.10 ou mais novo. Nada para instalar.

```sh
./bin/ara114 demo                                  # pergunta de exemplo, passo a passo
./bin/ara114 consultar exemplo/consulta-exemplo.json
./bin/ara114 grafico assets/grafico.svg            # gráfico determinístico
./bin/ara114 serve                                 # página em http://127.0.0.1:1140
make check                                         # testes + gráfico + demo + exemplo
```

Uma consulta sua é um JSON simples:

```json
{
  "tabela": "produtos",
  "colunas": ["nome", "preco"],
  "filtros": [{ "coluna": "categoria", "operador": "=", "valor": "arte" }],
  "ordenar": { "coluna": "preco", "direcao": "desc" },
  "limite": 5
}
```

## API local (127.0.0.1:1140)

| Rota | O que devolve |
|---|---|
| `GET /` | a página interativa |
| `GET /api/health` | `{"ok":true,"agente":"ara114","porta":1140}` |
| `GET /api/demo` | consulta demo executada, descrição das tabelas e dicas de modelagem |
| `POST /api/consultar` | executa a consulta enviada; 400 explicado se inválida |

## Testes

```sh
python3 -m unittest discover -s tests -v   # ou: make test
```

18 testes cobrindo o motor de consulta (filtros, `contem` → `LIKE`,
ordenação, limite, seleção de colunas), a geração de SQL parametrizado, a
validação com erros explicados, demo e gráfico determinísticos e o servidor
(health/demo/POST/página).

## Privacidade

Nada sai da sua máquina: o servidor escuta só em `127.0.0.1`, a página não
carrega nada de fora e nenhum dado é gravado. As tabelas são fictícias e
embutidas — este agente ensina o conceito de consultar, não é um banco de
dados para guardar os seus dados.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
