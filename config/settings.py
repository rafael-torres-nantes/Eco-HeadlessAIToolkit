"""Constantes de caminho e de execução. Sem lógica de negócio."""

import sys
from pathlib import Path


class Settings:
    """Constantes usadas por todos os exemplos."""

    ROOT = Path(__file__).resolve().parent.parent
    EXAMPLES = ROOT / "examples"

    # Modelo barato o suficiente para rodar os exemplos sem doer na cota.
    DEFAULT_MODEL = "haiku"

    # Equivalente barato do lado do Antigravity — ver services/gemini_cli.py.
    DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-high"

    # O Claude Code não tem limite de tempo próprio; sem isto um exemplo
    # travado seguraria o terminal para sempre.
    DEFAULT_TIMEOUT = 180

    # Teto de gasto por chamada, em dólares. Vale só com `--print`.
    DEFAULT_BUDGET_USD = 0.50

    HTTP_HOST = "127.0.0.1"
    HTTP_PORT = 8777

    @staticmethod
    def force_utf8_console() -> None:
        """Reconfigura stdout/stderr para UTF-8.

        O console do Windows abre em code page 850 ou 1252, e qualquer acento
        vindo do Claude quebraria a impressão com UnicodeEncodeError.
        """
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8", errors="replace")
