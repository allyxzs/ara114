"""Núcleo puro: tabelas de exemplo, motor de consulta e SQL gerado.

A ideia didática: uma consulta é uma pergunta feita a uma tabela —
quais colunas quero ver, quais linhas me interessam (filtros), em que
ordem e quantas. O motor executa a pergunta sobre os dados locais e,
ao mesmo tempo, mostra o SQL equivalente com parâmetros (?), do jeito
seguro que se escreve em produção.
"""

# Dados fictícios fixos (demonstração determinística, referência 2026-12-16).
TABELAS = {
    "produtos": {
        "descricao": "Catálogo de uma papelaria fictícia.",
        "chave_primaria": "id",
        "colunas": [
            {"nome": "id", "tipo": "INTEGER", "papel": "chave primária — identifica cada linha, nunca repete"},
            {"nome": "nome", "tipo": "TEXT", "papel": "nome do produto"},
            {"nome": "categoria", "tipo": "TEXT", "papel": "grupo do produto (papelaria, escritório, arte)"},
            {"nome": "preco", "tipo": "REAL", "papel": "preço em reais"},
            {"nome": "estoque", "tipo": "INTEGER", "papel": "unidades na prateleira"},
        ],
        "linhas": [
            {"id": 1, "nome": "Caderno pautado 200 folhas", "categoria": "papelaria", "preco": 24.90, "estoque": 42},
            {"id": 2, "nome": "Caneta esferográfica azul", "categoria": "papelaria", "preco": 3.50, "estoque": 310},
            {"id": 3, "nome": "Lápis grafite HB (caixa c/ 12)", "categoria": "papelaria", "preco": 18.00, "estoque": 0},
            {"id": 4, "nome": "Grampeador de mesa", "categoria": "escritório", "preco": 39.90, "estoque": 15},
            {"id": 5, "nome": "Papel sulfite A4 (resma)", "categoria": "escritório", "preco": 32.50, "estoque": 88},
            {"id": 6, "nome": "Pasta suspensa kraft", "categoria": "escritório", "preco": 6.75, "estoque": 140},
            {"id": 7, "nome": "Tinta acrílica 250 ml", "categoria": "arte", "preco": 27.90, "estoque": 23},
            {"id": 8, "nome": "Pincel chato nº 12", "categoria": "arte", "preco": 12.40, "estoque": 57},
            {"id": 9, "nome": "Bloco de desenho A3", "categoria": "arte", "preco": 21.00, "estoque": 0},
            {"id": 10, "nome": "Borracha branca macia", "categoria": "papelaria", "preco": 2.90, "estoque": 205},
            {"id": 11, "nome": "Calculadora de mesa", "categoria": "escritório", "preco": 54.90, "estoque": 9},
            {"id": 12, "nome": "Aquarela em pastilha (12 cores)", "categoria": "arte", "preco": 46.00, "estoque": 31},
        ],
    },
    "clientes": {
        "descricao": "Clientes fictícios da mesma papelaria.",
        "chave_primaria": "id",
        "colunas": [
            {"nome": "id", "tipo": "INTEGER", "papel": "chave primária"},
            {"nome": "nome", "tipo": "TEXT", "papel": "nome do cliente"},
            {"nome": "cidade", "tipo": "TEXT", "papel": "cidade onde mora"},
            {"nome": "desde", "tipo": "INTEGER", "papel": "ano do primeiro cadastro"},
        ],
        "linhas": [
            {"id": 1, "nome": "Ana Ribeiro", "cidade": "Curitiba", "desde": 2021},
            {"id": 2, "nome": "Bruno Sales", "cidade": "São Paulo", "desde": 2023},
            {"id": 3, "nome": "Clara Nunes", "cidade": "Curitiba", "desde": 2019},
            {"id": 4, "nome": "Diego Prado", "cidade": "Recife", "desde": 2024},
            {"id": 5, "nome": "Elisa Moura", "cidade": "São Paulo", "desde": 2020},
        ],
    },
}

OPERADORES = {"=", "!=", ">", "<", ">=", "<=", "contem"}


def _colunas(tabela):
    return [c["nome"] for c in TABELAS[tabela]["colunas"]]


def validar_consulta(bruto):
    """Valida e normaliza o pedido de consulta; erro vira ValueError explicado."""
    if not isinstance(bruto, dict):
        raise ValueError("a consulta deve ser um objeto JSON")
    tabela = bruto.get("tabela", "produtos")
    if tabela not in TABELAS:
        raise ValueError(f"tabela desconhecida: {tabela!r} (existem: {', '.join(TABELAS)})")
    disponiveis = _colunas(tabela)
    colunas = bruto.get("colunas") or disponiveis
    if not isinstance(colunas, list) or not colunas:
        raise ValueError("colunas deve ser uma lista com pelo menos uma coluna")
    for c in colunas:
        if c not in disponiveis:
            raise ValueError(f"coluna desconhecida em {tabela}: {c!r} (existem: {', '.join(disponiveis)})")
    filtros = bruto.get("filtros") or []
    if not isinstance(filtros, list):
        raise ValueError("filtros deve ser uma lista")
    for flt in filtros:
        if not isinstance(flt, dict) or flt.get("coluna") not in disponiveis:
            raise ValueError(f"filtro com coluna inválida: {flt!r}")
        if flt.get("operador", "=") not in OPERADORES:
            raise ValueError(f"operador desconhecido: {flt.get('operador')!r} (use {', '.join(sorted(OPERADORES))})")
        if "valor" not in flt:
            raise ValueError(f"filtro sem valor: {flt!r}")
    ordenar = bruto.get("ordenar")
    if ordenar is not None:
        if not isinstance(ordenar, dict) or ordenar.get("coluna") not in disponiveis:
            raise ValueError(f"ordenar com coluna inválida: {ordenar!r}")
        if ordenar.get("direcao", "asc") not in ("asc", "desc"):
            raise ValueError("direcao deve ser asc ou desc")
    limite = bruto.get("limite")
    if limite is not None and (not isinstance(limite, int) or limite < 1):
        raise ValueError("limite deve ser um inteiro positivo")
    return {"tabela": tabela, "colunas": colunas, "filtros": filtros,
            "ordenar": ordenar, "limite": limite}


def _passa(linha, flt):
    atual, op, valor = linha[flt["coluna"]], flt.get("operador", "="), flt["valor"]
    if op == "contem":
        return str(valor).lower() in str(atual).lower()
    if op == "=":
        return atual == valor
    if op == "!=":
        return atual != valor
    if op == ">":
        return atual > valor
    if op == "<":
        return atual < valor
    if op == ">=":
        return atual >= valor
    return atual <= valor


def gerar_sql(consulta):
    """SQL equivalente, com ? no lugar dos valores (parâmetros, nunca colados)."""
    sql = f"SELECT {', '.join(consulta['colunas'])} FROM {consulta['tabela']}"
    params = []
    if consulta["filtros"]:
        partes = []
        for flt in consulta["filtros"]:
            op = flt.get("operador", "=")
            if op == "contem":
                partes.append(f"{flt['coluna']} LIKE ?")
                params.append(f"%{flt['valor']}%")
            else:
                partes.append(f"{flt['coluna']} {op} ?")
                params.append(flt["valor"])
        sql += " WHERE " + " AND ".join(partes)
    if consulta["ordenar"]:
        direcao = "DESC" if consulta["ordenar"].get("direcao") == "desc" else "ASC"
        sql += f" ORDER BY {consulta['ordenar']['coluna']} {direcao}"
    if consulta["limite"]:
        sql += " LIMIT ?"
        params.append(consulta["limite"])
    return sql + ";", params


def consultar(bruto):
    """Executa a consulta sobre a tabela local e explica cada passo."""
    consulta = validar_consulta(bruto)
    tabela = TABELAS[consulta["tabela"]]
    linhas = list(tabela["linhas"])
    passos = [f"FROM {consulta['tabela']}: começo com as {len(linhas)} linhas da tabela."]
    for flt in consulta["filtros"]:
        antes = len(linhas)
        linhas = [l for l in linhas if _passa(l, flt)]
        passos.append(
            f"WHERE {flt['coluna']} {flt.get('operador', '=')} {flt['valor']!r}: "
            f"de {antes} para {len(linhas)} linha(s).")
    if consulta["ordenar"]:
        col = consulta["ordenar"]["coluna"]
        linhas.sort(key=lambda l: l[col],
                    reverse=consulta["ordenar"].get("direcao") == "desc")
        passos.append(f"ORDER BY {col} {consulta['ordenar'].get('direcao', 'asc')}: linhas reordenadas.")
    total_filtrado = len(linhas)
    if consulta["limite"]:
        linhas = linhas[: consulta["limite"]]
        passos.append(f"LIMIT {consulta['limite']}: fico só com as primeiras {len(linhas)}.")
    passos.append(f"SELECT {', '.join(consulta['colunas'])}: mostro só essas colunas.")
    sql, params = gerar_sql(consulta)
    return {
        "tabela": consulta["tabela"],
        "colunas": consulta["colunas"],
        "linhas": [{c: l[c] for c in consulta["colunas"]} for l in linhas],
        "total_tabela": len(tabela["linhas"]),
        "total_filtrado": total_filtrado,
        "mostradas": len(linhas),
        "sql": sql,
        "parametros": params,
        "passos": passos,
    }


CONSULTA_DEMO = {
    "tabela": "produtos",
    "colunas": ["nome", "categoria", "preco", "estoque"],
    "filtros": [
        {"coluna": "categoria", "operador": "=", "valor": "papelaria"},
        {"coluna": "estoque", "operador": ">", "valor": 0},
    ],
    "ordenar": {"coluna": "preco", "direcao": "asc"},
}

DICAS_MODELAGEM = [
    "Cada tabela guarda um tipo de coisa: produtos numa, clientes noutra. Misturar tudo numa tabela só vira bagunça.",
    "Toda linha precisa de identidade: a chave primária (id) nunca repete e nunca fica vazia.",
    "Não guarde o que dá para calcular: total = preco × quantidade se calcula na consulta, não se digita.",
    "Não repita o mesmo dado em vários lugares: se o nome da categoria muda, você quer mudar num lugar só.",
    "Coluna guarda um valor só: nada de lista de telefones dentro de uma célula — isso é outra tabela.",
]


def descrever_tabelas():
    return [
        {"nome": nome, "descricao": t["descricao"],
         "chave_primaria": t["chave_primaria"], "colunas": t["colunas"],
         "total_linhas": len(t["linhas"])}
        for nome, t in TABELAS.items()
    ]


def contagem_por_categoria():
    contagem = {}
    for linha in TABELAS["produtos"]["linhas"]:
        contagem[linha["categoria"]] = contagem.get(linha["categoria"], 0) + 1
    return contagem


def texto_demo():
    r = consultar(CONSULTA_DEMO)
    linhas = [
        "ARA 114 · Banco de Dados Essencial — demonstração (dados fictícios, referência 2026-12-16)",
        "",
        "Um banco de dados é, no fundo, um conjunto de tabelas: cada linha é um",
        "registro (um produto), cada coluna é um atributo (nome, preço...).",
        "Consultar é fazer uma pergunta à tabela. A pergunta de hoje:",
        "“quais produtos de papelaria estão em estoque, do mais barato ao mais caro?”",
        "",
        "A pergunta em SQL (com ? no lugar dos valores — assim se escreve com segurança):",
        f"  {r['sql']}",
        f"  parâmetros: {r['parametros']}",
        "",
        "Passo a passo do que o banco faz:",
    ]
    linhas += [f"  {i + 1}. {p}" for i, p in enumerate(r["passos"])]
    linhas += ["", f"Resultado: {r['mostradas']} linha(s) de {r['total_tabela']} da tabela produtos."]
    cabecalho = "  " + " | ".join(c.ljust(34 if c == "nome" else 12) for c in r["colunas"])
    linhas.append(cabecalho)
    for l in r["linhas"]:
        celulas = []
        for c in r["colunas"]:
            v = l[c]
            texto = f"{v:.2f}".replace(".", ",") if isinstance(v, float) else str(v)
            celulas.append(texto.ljust(34 if c == "nome" else 12))
        linhas.append("  " + " | ".join(celulas))
    linhas += ["", "Modelagem em 5 ideias:"]
    linhas += [f"  - {d}" for d in DICAS_MODELAGEM]
    return "\n".join(linhas) + "\n"


def grafico_svg():
    contagem = contagem_por_categoria()
    itens = sorted(contagem.items())
    maior = max(contagem.values())
    barras = []
    cores = ["#38bdf8", "#818cf8", "#2dd4bf"]
    for i, (categoria, total) in enumerate(itens):
        y = 120 + i * 64
        w = round(total / maior * 430)
        barras.append(
            f'<text x="48" y="{y + 22}" fill="#cbd5e1" font-size="16" font-family="sans-serif">{categoria}</text>'
            f'<rect x="260" y="{y}" width="{w}" height="30" rx="15" fill="{cores[i % len(cores)]}"/>'
            f'<text x="{272 + w}" y="{y + 22}" fill="#f1f5f9" font-size="18" font-weight="bold" font-family="sans-serif">{total}</text>')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="360" viewBox="0 0 820 360">\n'
        '  <rect width="820" height="360" rx="24" fill="#0b1220"/>\n'
        '  <text x="48" y="58" fill="#f1f5f9" font-size="26" font-weight="bold" font-family="sans-serif">ARA 114 · Banco de Dados Essencial</text>\n'
        '  <text x="48" y="86" fill="#7dd3fc" font-size="15" font-family="sans-serif">produtos por categoria — um GROUP BY desenhado</text>\n  '
        + "\n  ".join(barras) + "\n</svg>\n")
