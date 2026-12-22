"""Técnica 6 — cortar custo e desligar as ferramentas.

Por padrão o `claude -p` carrega o system prompt completo do Claude Code,
descobre CLAUDE.md, sobe MCPs e habilita todas as ferramentas. Para uma chamada
que só precisa gerar texto, isso é contexto pago e desperdiçado — e ainda dá ao
processo permissão de escrever em disco.

As quatro travas usadas aqui:
  --system-prompt      substitui o system prompt inteiro pelo mínimo necessário
  --tools ""           desliga todas as ferramentas embutidas
  --safe-mode          ignora CLAUDE.md, skills, plugins, hooks e MCPs
  --max-budget-usd     teto de gasto; a chamada aborta em vez de estourar
"""

import logging

from config.settings import Settings
from services.claude_cli import ClaudeCLI

logger = logging.getLogger(__name__)


class CostControlExample:
    """Compara a chamada padrão com a chamada enxuta, medindo as duas."""

    _PROMPT = "Diga o nome de três cidades brasileiras. Só os nomes."
    _SYSTEM = "Você responde de forma direta, sem preâmbulo."

    _LEAN_FLAGS = [
        "--system-prompt", _SYSTEM,
        "--tools", "",
        "--safe-mode",
        "--max-budget-usd", str(Settings.DEFAULT_BUDGET_USD),
    ]

    def run(self) -> None:
        """Executa a mesma pergunta nos dois modos e imprime a diferença.

        Raises:
            RuntimeError: Se o Claude Code não estiver disponível ou falhar.
        """
        client = ClaudeCLI()

        print("=== Chamada padrão ===")
        default = client.run_json(self._PROMPT)
        self.report(default)

        print("\n=== Chamada enxuta ===")
        lean = client.run_json(self._PROMPT, extra_flags=self._LEAN_FLAGS)
        self.report(lean)

        saved = default.get("total_cost_usd", 0) - lean.get("total_cost_usd", 0)
        print(f"\nDiferença: US$ {saved:.4f} por chamada")
        print("Num lote de 1000 gerações isso vira "
              f"US$ {saved * 1000:.2f}.")

    @staticmethod
    def report(payload: dict) -> None:
        """Imprime custo, duração e tokens de entrada de uma chamada.

        Args:
            payload: Envelope JSON devolvido pelo Claude Code.
        """
        usage = payload.get("usage", {})
        print(f"  custo    US$ {payload.get('total_cost_usd', 0):.4f}")
        print(f"  duração  {payload.get('duration_ms', 0)} ms")
        print(f"  entrada  {usage.get('input_tokens', 0)} tokens "
              f"(+{usage.get('cache_read_input_tokens', 0)} de cache)")
        print(f"  resposta {payload.get('result', '')[:80]}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    CostControlExample().run()
