"""Técnica 11 — `agy --print --output-format json`: o envelope do Antigravity.

Mesma ideia da técnica 3, do lado do Gemini. O envelope é mais enxuto que o
do Claude Code — sem custo em dólares, porque o Antigravity fatura por cota
da conta Google, não por chamada — mas ainda traz o essencial para
automação: status, duração e contagem de tokens.
"""

import logging

from config.settings import Settings
from services.gemini_cli import GeminiCLI

logger = logging.getLogger(__name__)


class GeminiJsonOutputExample:
    """Executa em modo JSON e destrincha o envelope devolvido pelo Antigravity."""

    _PROMPT = "Cite três linguagens compiladas. Só os nomes, separados por vírgula."

    def run(self) -> None:
        """Chama o Antigravity e imprime os campos úteis do envelope.

        Raises:
            RuntimeError: Se a saída não for JSON ou o status não for SUCCESS.
        """
        print("Equivalente no terminal:")
        print(f'  agy --print "{self._PROMPT}" --output-format json\n')

        payload = GeminiCLI().run_json(self._PROMPT)

        print("Campos do envelope:")
        for field in ("response", "status", "duration_seconds", "num_turns",
                      "conversation_id"):
            print(f"  {field:>18} = {payload.get(field)}")

        usage = payload.get("usage", {})
        if usage:
            print("\nTokens:")
            for field, value in usage.items():
                print(f"  {field:>18} = {value}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    GeminiJsonOutputExample().run()
