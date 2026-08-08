"""Técnica 3 — `--output-format json`: a resposta com metadados.

Em texto puro só volta a resposta. Em JSON volta o envelope inteiro: custo real
em dólares, duração, número de turnos e o `session_id`. É o formato que qualquer
automação séria deve consumir — sem ele não há como medir gasto.
"""

import logging

from config.settings import Settings
from services.claude_cli import ClaudeCLI

logger = logging.getLogger(__name__)


class JsonOutputExample:
    """Executa em modo JSON e destrincha o envelope devolvido."""

    _PROMPT = "Cite três linguagens compiladas. Só os nomes, separados por vírgula."

    def run(self) -> None:
        """Chama o Claude e imprime os campos úteis do envelope.

        Raises:
            RuntimeError: Se a saída não for JSON ou o Claude sinalizar erro.
        """
        print("Equivalente no terminal:")
        print(f'  claude -p "{self._PROMPT}" --output-format json\n')

        payload = ClaudeCLI().run_json(self._PROMPT)

        print("Campos do envelope:")
        for field in ("result", "total_cost_usd", "duration_ms", "num_turns",
                      "session_id", "is_error"):
            print(f"  {field:>16} = {payload.get(field)}")

        usage = payload.get("usage", {})
        if usage:
            print("\nTokens:")
            for field, value in usage.items():
                print(f"  {field:>26} = {value}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    JsonOutputExample().run()
