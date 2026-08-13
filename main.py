"""Entrypoint — lista as técnicas e executa a escolhida.

Cada exemplo também roda sozinho:  python -m examples.example_03_json_output
"""

import importlib
import logging
import sys

from config.settings import Settings
from services.claude_cli import ClaudeCLI
from services.gemini_cli import GeminiCLI

logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)


class ExampleRunner:
    """Descobre os exemplos disponíveis e executa um deles."""

    _CATALOG = {
        "01": ("example_01_simple_prompt", "SimplePromptExample",
               "A chamada mínima: claude -p"),
        "02": ("example_02_stdin_input", "StdinInputExample",
               "Conteúdo grande pela entrada padrão"),
        "03": ("example_03_json_output", "JsonOutputExample",
               "--output-format json: custo, tokens e sessão"),
        "04": ("example_04_streaming", "StreamingExample",
               "Streaming token a token com stream-json"),
        "05": ("example_05_session_continuity", "SessionContinuityExample",
               "Memória entre chamadas com --session-id e --resume"),
        "06": ("example_06_cost_control", "CostControlExample",
               "Cortar custo e desligar as ferramentas"),
        "07": ("example_07_structured_schema", "StructuredSchemaExample",
               "Saída estruturada garantida por --json-schema"),
        "08": ("example_08_http_route", "HttpRouteExample",
               "Expor o Claude local como rota HTTP"),
        "09": ("example_09_agent_sdk", "AgentSdkExample",
               "Agent SDK — o Claude como biblioteca"),
        "10": ("example_10_gemini_simple_prompt", "GeminiSimplePromptExample",
               "A chamada mínima do Antigravity: agy --print"),
        "11": ("example_11_gemini_json_output", "GeminiJsonOutputExample",
               "--output-format json do lado do Gemini"),
    }

    def list_examples(self) -> None:
        """Imprime o catálogo numerado."""
        print("Técnicas disponíveis:\n")
        for key, (_, _, description) in self._CATALOG.items():
            print(f"  {key}  {description}")
        print("\nUso:  python main.py <numero>")

    def run(self, key: str) -> None:
        """Importa e executa o exemplo correspondente.

        Args:
            key: Número da técnica, com zero à esquerda (ex.: "03").
        """
        if key not in self._CATALOG:
            print(f"Técnica '{key}' não existe.\n")
            return self.list_examples()

        module_name, class_name, description = self._CATALOG[key]
        print(f"--- {key}: {description} ---\n")

        module = importlib.import_module(f"examples.{module_name}")
        getattr(module, class_name)().run()


def main() -> None:
    """Valida o ambiente e despacha para o exemplo pedido."""
    Settings.force_utf8_console()
    runner = ExampleRunner()

    try:
        print(f"Claude Code encontrado em: {ClaudeCLI.resolve_executable()}")
    except RuntimeError as error:
        logger.error("%s", error)
        sys.exit(1)

    try:
        print(f"Antigravity encontrado em: {GeminiCLI.resolve_executable()}\n")
    except RuntimeError as error:
        # Antigravity é opcional para as técnicas 01-09 (só as 10-11 dependem
        # dele) — aviso, não aborta o catálogo inteiro por falta dele.
        logger.warning("%s", error)
        print()

    if len(sys.argv) < 2:
        return runner.list_examples()

    runner.run(sys.argv[1].zfill(2))


if __name__ == "__main__":
    main()
