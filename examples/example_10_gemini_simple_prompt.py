"""Técnica 10 — a chamada mínima do lado do Antigravity: `agy --print`.

Mesma ideia da técnica 1, só que para o Gemini via Antigravity em vez do
Claude Code. O binário sobe, responde, imprime em stdout e morre — nenhuma
TUI, nenhum estado, e nenhuma `GEMINI_API_KEY`: usa a sessão OAuth do
Antigravity já logada nesta máquina.
"""

import logging

from config.settings import Settings
from services.gemini_cli import GeminiCLI

logger = logging.getLogger(__name__)


class GeminiSimplePromptExample:
    """Faz uma pergunta ao Antigravity e imprime a resposta em texto puro."""

    _PROMPT = "Explique em uma frase o que é o modo headless de um CLI."

    def run(self) -> None:
        """Executa a chamada e imprime o resultado.

        Raises:
            RuntimeError: Se o Antigravity não estiver disponível ou falhar.
        """
        print("Equivalente no terminal:")
        print(f'  agy --print "{self._PROMPT}" --model {Settings.DEFAULT_GEMINI_MODEL}\n')

        answer = GeminiCLI().run_text(self._PROMPT)

        print("Resposta:")
        print(answer)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    GeminiSimplePromptExample().run()
