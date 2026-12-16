"""CLI: demo, consultar, grafico, serve, --version."""
import json
import sys

from . import __version__
from .core import consultar, grafico_svg, texto_demo
from .server import PORTA, servir

AJUDA = f"""ARA 114 · Banco de Dados Essencial — tabelas, consultas e modelagem

Uso:
  ara114 demo                        pergunta de exemplo, passo a passo
  ara114 consultar <consulta.json>   executa a sua consulta e mostra o SQL
  ara114 grafico <arquivo.svg>       gráfico determinístico (produtos por categoria)
  ara114 serve                       página local em http://127.0.0.1:{PORTA}
  ara114 --version                   versão
"""


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    comando = args[0] if args else "ajuda"
    try:
        if comando == "demo":
            sys.stdout.write(texto_demo())
        elif comando == "consultar":
            if len(args) < 2:
                raise ValueError("informe o arquivo: ara114 consultar exemplo/consulta-exemplo.json")
            with open(args[1], encoding="utf-8") as fh:
                resultado = consultar(json.load(fh))
            print(resultado["sql"])
            print(f"parâmetros: {resultado['parametros']}")
            for passo in resultado["passos"]:
                print(f"  - {passo}")
            for linha in resultado["linhas"]:
                print("  " + " | ".join(str(v) for v in linha.values()))
            print(f"{resultado['mostradas']} linha(s) de {resultado['total_tabela']}.")
        elif comando == "grafico":
            destino = args[1] if len(args) > 1 else "assets/grafico.svg"
            with open(destino, "w", encoding="utf-8") as fh:
                fh.write(grafico_svg())
            print(f"gráfico escrito em {destino}")
        elif comando == "serve":
            servir()
        elif comando in ("--version", "-v"):
            print(f"ara114 {__version__}")
        else:
            sys.stdout.write(AJUDA)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 2
    return 0
