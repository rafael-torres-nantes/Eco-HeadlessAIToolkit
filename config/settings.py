"""Constantes de caminho e de execução. Sem lógica de negócio."""

import os
import sys
from pathlib import Path
from typing import Optional


class Settings:
    """Constantes usadas por todos os exemplos."""

    ROOT = Path(__file__).resolve().parent.parent
    EXAMPLES = ROOT / "examples"

    # Modelo barato o suficiente para rodar os exemplos sem doer na cota.
    DEFAULT_MODEL = os.getenv("CLAUDE_MODEL") or "haiku"

    # Gemini 4 Neon com esforço médio (ID confirmado via `agy models` em 2026-12-10).
    # Sobrescreva com a variável de ambiente GEMINI_MODEL.
    DEFAULT_GEMINI_MODEL = os.getenv("GEMINI_MODEL") or "gemini-4-neon-medium"

    # O Claude Code não tem limite de tempo próprio; sem isto um exemplo
    # travado seguraria o terminal para sempre.
    DEFAULT_TIMEOUT = 180

    # Teto de gasto por chamada, em dólares. Vale só com `--print`.
    DEFAULT_BUDGET_USD = 0.50

    HTTP_HOST = "127.0.0.1"
    HTTP_PORT = 8777

    @staticmethod
    def load_env(env_path: Optional[Path] = None) -> None:
        """Carrega pares `CHAVE=VALOR` de um arquivo `.env` sem dependência externa.

        Não sobrescreve variáveis já definidas no ambiente do processo.

        Args:
            env_path: Caminho opcional do `.env`. Usa `Settings.ROOT / ".env"` por padrão.
        """
        target = env_path or (Settings.ROOT / ".env")
        if not target.is_file():
            return

        for raw_line in target.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if not key:
                continue
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            os.environ.setdefault(key, value)

    @staticmethod
    def force_utf8_console() -> None:
        """Reconfigura stdout/stderr para UTF-8.

        O console do Windows abre em code page 850 ou 1252, e qualquer acento
        vindo do Claude quebraria a impressão com UnicodeEncodeError.
        """
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8", errors="replace")
