"""Técnica 9 — o Agent SDK, quando o subprocess já não basta.

Todas as técnicas anteriores tratam o Claude Code como um binário. O Agent SDK
o trata como biblioteca: mesma autenticação, mesma cota, mas com laço assíncrono
nativo, streaming sem parsear JSON Lines na mão e ferramentas próprias definidas
em Python.

A regra prática: subprocess resolve "pergunta e resposta"; o SDK resolve "agente
que trabalha". Uma rota HTTP com concorrência de verdade pertence ao SDK.

⚠️ Único exemplo com dependência externa:  pip install claude-agent-sdk
"""

import asyncio
import logging

from config.settings import Settings

logger = logging.getLogger(__name__)


class AgentSdkExample:
    """Faz uma pergunta pelo SDK, com o mesmo login do Claude Code."""

    _PROMPT = "Explique em duas frases a diferença entre um CLI e uma biblioteca."

    async def ask(self) -> None:
        """Percorre as mensagens devolvidas pelo SDK e imprime o texto.

        Raises:
            ImportError: Se o `claude-agent-sdk` não estiver instalado.
        """
        from claude_agent_sdk import ClaudeAgentOptions, query

        options = ClaudeAgentOptions(
            model=Settings.DEFAULT_MODEL,
            allowed_tools=[],
            system_prompt="Você responde de forma direta, sem preâmbulo.",
        )

        async for message in query(prompt=self._PROMPT, options=options):
            for block in getattr(message, "content", []):
                text = getattr(block, "text", None)
                if text:
                    print(text, end="", flush=True)
        print()

    def run(self) -> None:
        """Executa o laço assíncrono, avisando se a dependência faltar."""
        try:
            asyncio.run(self.ask())
        except ImportError:
            print("O claude-agent-sdk não está instalado neste ambiente.")
            print("Instale com:  pip install claude-agent-sdk")
            print("\nOs exemplos 01 a 08 e 10 a 11 não precisam dele — só dos CLIs instalados.")


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    AgentSdkExample().run()
