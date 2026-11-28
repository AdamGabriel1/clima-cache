"""API HTTP: GET /api/clima?cidade=Maués"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from cache import TTLCache
from clima import ServicoClima


def criar_handler(servico: ServicoClima):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlparse(self.path)
            if url.path != "/api/clima":
                return self._json(404, {"erro": "rota não encontrada"})
            cidade = parse_qs(url.query).get("cidade", [""])[0]
            try:
                return self._json(200, servico.clima_atual(cidade))
            except ValueError as e:
                return self._json(400, {"erro": str(e)})
            except LookupError as e:
                return self._json(404, {"erro": str(e)})
            except Exception:
                return self._json(502, {"erro": "falha ao consultar o serviço de clima"})

        def _json(self, status, corpo):
            dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def log_message(self, fmt, *args):
            sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    return Handler


def main(porta: int = 8000, ttl: float = 600):
    servico = ServicoClima(TTLCache(ttl))
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), criar_handler(servico))
    print(f"clima-cache em http://127.0.0.1:{porta}/api/clima?cidade=Maues")
    servidor.serve_forever()


if __name__ == "__main__":
    main()
