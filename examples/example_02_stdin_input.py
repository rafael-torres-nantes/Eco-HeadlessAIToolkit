"""Técnica 2 — entrega de conteúdo pela entrada padrão.

Colocar um arquivo inteiro dentro do argumento do prompt esbarra no limite de
tamanho da linha de comando (~8 KB no Windows, ~2 MB no Linux). Mandar o
conteúdo por stdin não tem esse teto, e é o que permite `cat arquivo | claude -p`.
"""

import logging
from pathlib import Path

from config.settings import Settings
from services.claude_cli import ClaudeCLI

logger = logging.getLogger(__name__)


class StdinInputExample:
    """Manda o conteúdo de um arquivo por stdin e pede um resumo."""

    _INSTRUCTION = (
        "O texto acima é um arquivo de dependências Python. "
        "Liste em bullets para que serve cada pacote. Seja breve."
    )

    def run(self) -> None:
        """Lê o `requirements.txt` do próprio projeto e o envia por stdin.

        Raises:
            RuntimeError: Se o Claude Code não estiver disponível ou falhar.
        """
        source = Settings.ROOT / "requirements.txt"
        content = source.read_text(encoding="utf-8")

        print("Equivalente no terminal:")
        print('  Get-Content requirements.txt | claude -p "resuma"\n')
        print(f"Enviando {len(content)} caracteres por stdin...\n")

        # O prompt vai como argumento e o arquivo por stdin: o Claude recebe os
        # dois concatenados, com o stdin primeiro.
        answer = ClaudeCLI().run_text(self._INSTRUCTION, stdin_data=content)

        print("Resposta:")
        print(answer)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    StdinInputExample().run()
