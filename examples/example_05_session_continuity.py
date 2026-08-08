"""Técnica 5 — memória entre chamadas com `--session-id` e `--resume`.

Cada `claude -p` é um processo novo e, por padrão, uma conversa nova: a segunda
chamada não sabe nada da primeira. Fixar um `--session-id` na ida e usar
`--resume` na volta reconstrói o histórico e transforma chamadas isoladas numa
conversa de verdade.
"""

import logging
import uuid

from config.settings import Settings
from services.claude_cli import ClaudeCLI

logger = logging.getLogger(__name__)


class SessionContinuityExample:
    """Demonstra a diferença entre chamada isolada e chamada retomada."""

    _FIRST = "Guarde este número para depois: 42. Responda apenas 'guardado'."
    _SECOND = "Qual era o número que eu pedi para você guardar?"

    def run(self) -> None:
        """Faz duas perguntas sem sessão e depois as mesmas com sessão.

        Raises:
            RuntimeError: Se o Claude Code não estiver disponível ou falhar.
        """
        client = ClaudeCLI()

        print("=== Sem sessão: dois processos independentes ===")
        client.run_text(self._FIRST)
        print(f"Pergunta: {self._SECOND}")
        print(f"Resposta: {client.run_text(self._SECOND)}\n")

        # O `--session-id` exige um UUID válido; o Claude Code recusa qualquer
        # outra coisa.
        session_id = str(uuid.uuid4())

        print("=== Com sessão: o histórico é reconstruído ===")
        print(f"session_id = {session_id}")
        client.run_text(self._FIRST, extra_flags=["--session-id", session_id])
        print(f"Pergunta: {self._SECOND}")
        answer = client.run_text(self._SECOND, extra_flags=["--resume", session_id])
        print(f"Resposta: {answer}")

        print("\nEquivalente no terminal:")
        print(f'  claude -p "..." --session-id {session_id}')
        print(f'  claude -p "..." --resume {session_id}')
        print("  claude -c -p "
              '"..."      # atalho: continua a última conversa deste diretório')


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    SessionContinuityExample().run()
