"""Técnica 8 — expor o Claude local como rota HTTP.

O ponto que mais confunde: o modo headless **não é um servidor**. Cada
`claude -p` sobe um processo do zero, o que custa alguns segundos por chamada.
Uma rota HTTP não elimina esse custo — ela só dá um endereço para quem não tem
terminal, como o celular ou outro serviço da rede local.

Usa apenas a biblioteca padrão, de propósito: FastAPI seria mais confortável,
mas obrigaria a instalar dependência para ver uma ideia de vinte linhas.

⚠️ Isto escuta em 127.0.0.1. Antes de expor para fora da máquina, exija um
token — uma rota aberta é a sua cota do plano com a torneira aberta.
"""

import json
import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from config.settings import Settings
from services.claude_cli import ClaudeCLI

logger = logging.getLogger(__name__)


class ClaudeRouteHandler(BaseHTTPRequestHandler):
    """Atende `POST /perguntar` repassando o prompt ao Claude Code local."""

    _TOKEN = os.environ.get("CLAUDE_ROUTE_TOKEN", "")
    _MAX_BODY = 32_000

    def do_POST(self) -> None:
        """Trata a requisição: autentica, chama o Claude e devolve JSON."""
        if self.path != "/perguntar":
            return self.reply(404, {"erro": "rota desconhecida"})

        if self._TOKEN and self.headers.get("X-Token") != self._TOKEN:
            return self.reply(401, {"erro": "token inválido"})

        length = int(self.headers.get("Content-Length", 0))
        if length > self._MAX_BODY:
            return self.reply(413, {"erro": "corpo grande demais"})

        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self.reply(400, {"erro": "corpo não é JSON"})

        prompt = (body.get("prompt") or "").strip()
        if not prompt:
            return self.reply(400, {"erro": "campo 'prompt' é obrigatório"})

        try:
            payload = ClaudeCLI().run_json(prompt, extra_flags=["--tools", ""])
        except RuntimeError as error:
            logger.error("Falha ao chamar o Claude Code: %s", error)
            return self.reply(502, {"erro": str(error)})

        self.reply(200, {
            "resposta": payload.get("result"),
            "custo_usd": payload.get("total_cost_usd"),
            "sessao": payload.get("session_id"),
        })

    def reply(self, status: int, payload: dict) -> None:
        """Serializa e envia a resposta.

        Args:
            status: Código HTTP.
            payload: Corpo da resposta, serializável em JSON.
        """
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args) -> None:
        """Redireciona o log do servidor para o `logging`, sem poluir stderr."""
        logger.info("%s - %s", self.address_string(), format % args)


class HttpRouteExample:
    """Sobe o servidor e ensina como chamá-lo."""

    def run(self) -> None:
        """Escuta até receber Ctrl+C."""
        address = (Settings.HTTP_HOST, Settings.HTTP_PORT)
        url = f"http://{Settings.HTTP_HOST}:{Settings.HTTP_PORT}/perguntar"

        print(f"Escutando em {url}\n")
        print("Teste com PowerShell:")
        print(f"  Invoke-RestMethod {url} -Method Post "
              "-ContentType 'application/json' "
              "-Body '{\"prompt\":\"diga ola\"}'\n")
        print("Ou com curl:")
        print(f"  curl -X POST {url} -H 'Content-Type: application/json' "
              '-d \'{"prompt":"diga ola"}\'\n')
        print("Ctrl+C encerra.")

        server = ThreadingHTTPServer(address, ClaudeRouteHandler)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nEncerrando.")
        finally:
            server.server_close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    HttpRouteExample().run()
