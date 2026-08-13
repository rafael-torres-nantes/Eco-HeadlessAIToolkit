"""Invocação do binário local do Antigravity (Gemini) em modo headless."""

import json
import logging
import subprocess
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

from config.settings import Settings

logger = logging.getLogger(__name__)


class GeminiCLI:
    """Monta e executa chamadas ao `agy --print`, sem chave de API.

    Usa a sessão OAuth já logada do Antigravity (`~/.gemini/settings.json`,
    `security.auth.selectedType: oauth-personal`) — a mesma lógica de
    `ClaudeCLI`, só que para o binário do Antigravity em vez do Claude Code.
    O consumo cai na conta Google já autenticada nesta máquina, nunca numa
    `GEMINI_API_KEY` separada.
    """

    _DEFAULT_EXECUTABLE = Path.home() / "AppData" / "Local" / "agy" / "bin" / "agy.exe"

    def __init__(self, model: Optional[str] = None,
                 timeout: int = Settings.DEFAULT_TIMEOUT) -> None:
        self._model = model or Settings.DEFAULT_GEMINI_MODEL
        self._timeout = timeout

    @staticmethod
    def resolve_executable() -> str:
        """Descobre o caminho completo do binário `agy.exe`.

        Diferente do `claude`, o `agy` não fica garantido no PATH — o
        instalador do Antigravity grava em `%LOCALAPPDATA%\\agy\\bin\\agy.exe`
        de forma consistente, então resolver por caminho fixo é mais
        confiável aqui do que `shutil.which`.

        Returns:
            Caminho absoluto do executável.

        Raises:
            RuntimeError: Se o `agy.exe` não existir no caminho esperado.
        """
        path = GeminiCLI._DEFAULT_EXECUTABLE
        if not path.exists():
            raise RuntimeError(
                f"Binário 'agy.exe' não encontrado em {path}. "
                "Instale o Antigravity: https://antigravity.google/"
            )
        return str(path)

    def build_command(self, prompt: Optional[str] = None,
                      extra_flags: Optional[List[str]] = None) -> List[str]:
        """Monta a lista de argumentos da chamada.

        Args:
            prompt: Prompt já interpolado, passado via `--print`.
            extra_flags: Flags adicionais anexadas ao fim do comando.

        Returns:
            Lista pronta para o `subprocess`.
        """
        command = [self.resolve_executable(), "--print", prompt or "",
                   "--model", self._model]
        if extra_flags:
            command += extra_flags
        return command

    def run_text(self, prompt: str,
                 extra_flags: Optional[List[str]] = None) -> str:
        """Executa e devolve a resposta como texto puro.

        Chamado via lista de argumentos (nunca `shell=True`), então não sofre
        a tradução automática de caminho que o Git Bash aplica a argumentos
        começando com `/` — esse problema só existe invocando `agy.exe` de
        dentro de um shell MSYS, não a partir do `subprocess` do Python.

        Args:
            prompt: Prompt a enviar.
            extra_flags: Flags adicionais da chamada.

        Returns:
            A resposta do Antigravity, sem espaços nas extremidades.

        Raises:
            RuntimeError: Se o binário faltar, o processo falhar ou estourar
                o tempo limite. Uma causa comum de falha é o diretório de
                trabalho atual não estar em `trustedWorkspaces`
                (`~/.gemini/antigravity-cli/settings.json`) — nesse caso o
                Antigravity escreve num sandbox interno em vez de falhar
                visivelmente, então prompts que dependem de escrever em disco
                merecem `--add-dir <caminho>` em `extra_flags`.
        """
        command = self.build_command(prompt, extra_flags)
        logger.info("Chamando: %s", " ".join(command[:3]))

        try:
            result = subprocess.run(
                command, capture_output=True, text=True,
                encoding="utf-8", timeout=self._timeout, check=True,
            )
        except subprocess.TimeoutExpired as error:
            raise RuntimeError(f"Antigravity excedeu {self._timeout}s") from error
        except subprocess.CalledProcessError as error:
            raise RuntimeError(f"Antigravity falhou: {error.stderr}") from error

        return result.stdout.strip()

    def run_json(self, prompt: str,
                extra_flags: Optional[List[str]] = None) -> Dict[str, Any]:
        """Executa com `--output-format json` e devolve o envelope completo.

        O envelope do `agy` é mais enxuto que o do Claude Code: não traz
        custo em dólares, só contagem de tokens — o Antigravity fatura por
        cota da conta Google, não por chamada.

        Args:
            prompt: Prompt a enviar.
            extra_flags: Flags adicionais da chamada.

        Returns:
            O objeto JSON devolvido pelo Antigravity. Chaves confirmadas:
            `conversation_id`, `status`, `response`, `duration_seconds`,
            `num_turns`, `usage` (com `input_tokens`, `output_tokens`,
            `thinking_tokens`, `cache_read_tokens`, `total_tokens`).

        Raises:
            RuntimeError: Se a saída não for JSON válido ou se `status` não
                for `SUCCESS`.
        """
        flags = ["--output-format", "json"] + (extra_flags or [])
        raw = self.run_text(prompt, flags)

        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as error:
            raise RuntimeError(f"Resposta não é JSON: {raw[:200]}") from error

        if payload.get("status") != "SUCCESS":
            raise RuntimeError(f"Antigravity falhou: {payload.get('status')}")

        logger.info("Tokens desta chamada: %s", payload.get("usage", {}).get("total_tokens", 0))
        return payload

    def stream_events(self, prompt: str,
                      extra_flags: Optional[List[str]] = None) -> Iterator[Dict[str, Any]]:
        """Executa em streaming e entrega cada evento assim que ele chega.

        Mesmo formato JSON Lines do `ClaudeCLI.stream_events` — uma linha por
        evento, cada uma um JSON independente.

        Args:
            prompt: Prompt a enviar.
            extra_flags: Flags adicionais da chamada.

        Yields:
            Cada evento do stream, já desserializado.

        Raises:
            RuntimeError: Se o processo terminar com código diferente de zero.
        """
        flags = ["--output-format", "stream-json"] + (extra_flags or [])
        command = self.build_command(prompt, flags)

        process = subprocess.Popen(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", bufsize=1,
        )

        for line in process.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                logger.debug("Linha ignorada, não era JSON: %s", line[:80])

        process.wait()
        if process.returncode != 0:
            raise RuntimeError(f"Antigravity falhou: {process.stderr.read()}")
