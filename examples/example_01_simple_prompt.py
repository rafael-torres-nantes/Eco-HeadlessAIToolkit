"""Técnica 1 — a chamada mínima: `claude -p "pergunta"`.

É o equivalente headless de digitar na sessão interativa. O processo sobe,
responde, imprime em stdout e morre. Nenhuma TUI, nenhum estado.
"""

import logging

from config.settings import Settings
from services.claude_cli import ClaudeCLI

logger = logging.getLogger(__name__)


class SimplePromptExample:
    """Faz uma pergunta e imprime a resposta em texto puro."""

    _PROMPT = "Explique em uma frase o que é o modo headless de um CLI."

    def run(self) -> None:
        """Executa a chamada e imprime o resultado.

        Raises:
            RuntimeError: Se o Claude Code não estiver disponível ou falhar.
        """
        print("Equivalente no terminal:")
        print(f'  claude -p "{self._PROMPT}" --model {Settings.DEFAULT_MODEL}\n')

        answer = ClaudeCLI().run_text(self._PROMPT)

        print("Resposta:")
        print(answer)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    SimplePromptExample().run()
