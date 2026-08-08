"""Invocação do binário local do Claude Code em modo headless."""

import json
import logging
import shutil
import subprocess
from typing import Any, Dict, Iterator, List, Optional

from config.settings import Settings

logger = logging.getLogger(__name__)


class ClaudeCLI:
    """Monta e executa chamadas ao `claude -p`, sem chave de API.

    Usa a autenticação OAuth já instalada na máquina — a mesma da sessão
    interativa, e por isso o consumo cai na cota do plano, não em nenhuma
    conta de nuvem. Nunca passa `--bare`, que forçaria autenticação por
    `ANTHROPIC_API_KEY` e nunca leria o OAuth.
    """

    def __init__(self, model: Optional[str] = None,
                 timeout: int = Settings.DEFAULT_TIMEOUT) -> None:
        self._model = model or Settings.DEFAULT_MODEL
        self._timeout = timeout

    @staticmethod
    def resolve_executable() -> str:
        """Descobre o caminho completo do binário do Claude Code.

        No Windows o comando instalado é um `claude.CMD` ou `claude.ps1`, e
        passar apenas `"claude"` para o `subprocess` levanta
        `FileNotFoundError`. Resolver pelo PATH funciona nos três sistemas e
        dispensa `shell=True`, que seria arriscado com prompt arbitrário.

        Returns:
            Caminho absoluto do executável.

        Raises:
            RuntimeError: Se o `claude` não estiver no PATH.
        """
        path = shutil.which("claude")
        if not path:
            raise RuntimeError(
                "Binário 'claude' não encontrado no PATH. "
                "Instale o Claude Code: npm install -g @anthropic-ai/claude-code"
            )
        return path

    def build_command(self, prompt: Optional[str] = None,
                      extra_flags: Optional[List[str]] = None) -> List[str]:
        """Monta a lista de argumentos da chamada.

        O prompt é omitido quando o texto vai chegar por stdin — nesse caso o
        `-p` fica sozinho e o Claude lê a entrada padrão.

        Args:
            prompt: Prompt já interpolado, ou `None` para ler de stdin.
            extra_flags: Flags adicionais anexadas ao fim do comando.

        Returns:
            Lista pronta para o `subprocess`.
        """
        command = [self.resolve_executable(), "-p"]
        if prompt is not None:
            command.append(prompt)
        command += ["--model", self._model]
        if extra_flags:
            command += extra_flags
        return command

    def run_text(self, prompt: Optional[str] = None,
                 stdin_data: Optional[str] = None,
                 extra_flags: Optional[List[str]] = None) -> str:
        """Executa e devolve a resposta como texto puro.

        Args:
            prompt: Prompt a enviar, ou `None` se o conteúdo vem por stdin.
            stdin_data: Texto entregue pela entrada padrão.
            extra_flags: Flags adicionais da chamada.

        Returns:
            A resposta do Claude, sem espaços nas extremidades.

        Raises:
            RuntimeError: Se o binário faltar, o processo falhar ou estourar
                o tempo limite.
        """
        command = self.build_command(prompt, extra_flags)
        logger.info("Chamando: %s", " ".join(command[:4]))

        try:
            result = subprocess.run(
                command, input=stdin_data, capture_output=True, text=True,
                encoding="utf-8", timeout=self._timeout, check=True,
            )
        except subprocess.TimeoutExpired as error:
            raise RuntimeError(f"Claude Code excedeu {self._timeout}s") from error
        except subprocess.CalledProcessError as error:
            raise RuntimeError(f"Claude Code falhou: {error.stderr}") from error

        return result.stdout.strip()

    def run_json(self, prompt: Optional[str] = None,
                 stdin_data: Optional[str] = None,
                 extra_flags: Optional[List[str]] = None) -> Dict[str, Any]:
        """Executa com `--output-format json` e devolve o envelope completo.

        O envelope traz muito mais que o texto: custo em dólares, duração,
        contagem de turnos e o `session_id` que permite retomar a conversa.

        Args:
            prompt: Prompt a enviar, ou `None` se o conteúdo vem por stdin.
            stdin_data: Texto entregue pela entrada padrão.
            extra_flags: Flags adicionais da chamada.

        Returns:
            O objeto JSON devolvido pelo Claude Code.

        Raises:
            RuntimeError: Se a saída não for JSON válido ou se o próprio
                Claude sinalizar `is_error`.
        """
        flags = ["--output-format", "json"] + (extra_flags or [])
        raw = self.run_text(prompt, stdin_data, flags)

        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as error:
            raise RuntimeError(f"Resposta não é JSON: {raw[:200]}") from error

        if payload.get("is_error"):
            raise RuntimeError(f"Claude Code falhou: {payload.get('result')}")

        logger.info("Custo desta chamada: US$ %.4f", payload.get("total_cost_usd", 0))
        return payload

    def stream_events(self, prompt: str,
                      extra_flags: Optional[List[str]] = None) -> Iterator[Dict[str, Any]]:
        """Executa em streaming e entrega cada evento assim que ele chega.

        Cada linha de stdout é um JSON independente (JSON Lines). Ler linha a
        linha em vez de esperar o processo terminar é o que dá a sensação de
        resposta em tempo real.

        Args:
            prompt: Prompt já interpolado.
            extra_flags: Flags adicionais da chamada.

        Yields:
            Cada evento do stream, já desserializado.

        Raises:
            RuntimeError: Se o processo terminar com código diferente de zero.
        """
        flags = ["--output-format", "stream-json", "--include-partial-messages",
                 "--verbose"] + (extra_flags or [])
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
            raise RuntimeError(f"Claude Code falhou: {process.stderr.read()}")
