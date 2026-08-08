"""Técnica 4 — streaming com `--output-format stream-json`.

Sem streaming, um prompt de 30 segundos deixa o terminal mudo por 30 segundos.
Com `stream-json` cada linha de stdout é um evento JSON independente, e o texto
pode ser impresso enquanto ainda está sendo gerado. É o que uma rota HTTP
precisa para devolver Server-Sent Events.
"""

import logging

from config.settings import Settings
from services.claude_cli import ClaudeCLI

logger = logging.getLogger(__name__)


class StreamingExample:
    """Consome o stream de eventos e imprime o texto conforme ele chega."""

    _PROMPT = "Escreva um parágrafo curto sobre por que pipelines falham em sexta-feira."

    def run(self) -> None:
        """Percorre os eventos do stream e monta a resposta em tempo real.

        Raises:
            RuntimeError: Se o processo terminar com código diferente de zero.
        """
        print("Equivalente no terminal:")
        print('  claude -p "..." --output-format stream-json '
              '--include-partial-messages --verbose\n')

        seen_types = {}

        for event in ClaudeCLI().stream_events(self._PROMPT):
            kind = event.get("type", "?")
            seen_types[kind] = seen_types.get(kind, 0) + 1

            # `stream_event` carrega os deltas parciais; é onde o texto nasce.
            if kind == "stream_event":
                delta = event.get("event", {}).get("delta", {})
                if delta.get("type") == "text_delta":
                    print(delta.get("text", ""), end="", flush=True)

            elif kind == "result":
                print(f"\n\nCusto: US$ {event.get('total_cost_usd', 0):.4f}")

        print("\nEventos recebidos por tipo:")
        for kind, count in sorted(seen_types.items()):
            print(f"  {kind:>16} = {count}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    StreamingExample().run()
