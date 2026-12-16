"""Servidor HTTP local do ARA 122, só em 127.0.0.1:1220."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import pagina_html

LIMITE_CORPO = 1024 * 1024


def fazer_handler():
    demo = core.demo()
    pagina = pagina_html(demo)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, dados):
            self._enviar(codigo, json.dumps(dados, ensure_ascii=False))

        def do_GET(self):
            if self.path == "/":
                self._enviar(200, pagina, "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._json(200, {"ok": True, "agente": "ara122",
                                 "nome": "Probabilidade Intuitiva",
                                 "versao": core.VERSAO, "porta": core.PORTA_PADRAO})
            elif self.path == "/api/demo":
                self._json(200, {"ok": True, **demo})
            elif self.path.startswith("/api/"):
                self._json(404, {"ok": False, "erro": "rota não encontrada"})
            else:
                self._json(404, {"ok": False, "erro": "rota não encontrada"})

        def do_POST(self):
            if self.path != "/api/simular":
                self._json(404, {"ok": False, "erro": "rota não encontrada"})
                return
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > LIMITE_CORPO:
                    raise core.ErroProbabilidade("corpo da requisição grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if not isinstance(corpo, dict):
                    raise core.ErroProbabilidade("corpo precisa ser um objeto JSON")
                experimento = corpo.get("experimento", "moeda")
                lancamentos = corpo.get("lancamentos", 10000)
                semente = corpo.get("semente", core.SEMENTE_PADRAO)
                if experimento == "moeda":
                    resultado = core.simular_moeda(lancamentos, semente)
                elif experimento == "dado":
                    resultado = core.simular_dado(
                        lancamentos, corpo.get("lados", 6), semente)
                elif experimento == "soma":
                    resultado = core.probabilidade_soma_dados(
                        corpo.get("soma", 7), corpo.get("dados", 2),
                        corpo.get("lados", 6))
                elif experimento == "risco":
                    resultado = core.traduzir_risco(corpo.get("probabilidade", 0.5))
                else:
                    raise core.ErroProbabilidade(
                        "experimento precisa ser moeda, dado, soma ou risco")
                self._json(200, {"ok": True, "resultado": resultado})
            except core.ErroProbabilidade as erro:
                self._json(400, {"ok": False, "erro": str(erro)})
            except (ValueError, TypeError):
                self._json(400, {"ok": False, "erro": "corpo não é JSON válido"})

    return Handler


def servir(porta=core.PORTA_PADRAO):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 122 Probabilidade Intuitiva em http://127.0.0.1:{porta}/ (só local)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    return servidor
