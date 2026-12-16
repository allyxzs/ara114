"""Servidor HTTP local (só 127.0.0.1:1140), biblioteca padrão."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import CONSULTA_DEMO, DICAS_MODELAGEM, consultar, descrever_tabelas
from .web import PAGINA

PORTA = 1140


def _demo():
    return {"consulta_demo": consultar(CONSULTA_DEMO),
            "tabelas": descrever_tabelas(),
            "dicas_modelagem": DICAS_MODELAGEM}


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio: nada de log com dados do usuário
        pass

    def _json(self, status, corpo):
        dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        if self.path == "/":
            dados = PAGINA.encode("utf-8")
            self.send_response(200)
            self.send_header("content-type", "text/html; charset=utf-8")
            self.send_header("content-length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)
        elif self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara114", "porta": PORTA})
        elif self.path == "/api/demo":
            self._json(200, _demo())
        else:
            self._json(404, {"ok": False, "erro": "rota não encontrada"})

    def do_POST(self):
        if self.path != "/api/consultar":
            self._json(404, {"ok": False, "erro": "rota não encontrada"})
            return
        try:
            tamanho = min(int(self.headers.get("content-length", 0)), 100_000)
            bruto = json.loads(self.rfile.read(tamanho) or b"{}")
            self._json(200, consultar(bruto))
        except (ValueError, json.JSONDecodeError) as e:
            self._json(400, {"ok": False, "erro": str(e)})


def criar_servidor(porta=PORTA):
    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta=PORTA):
    servidor = criar_servidor(porta)
    print(f"ARA 114 · Banco de Dados Essencial em http://127.0.0.1:{porta} (só local, Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
