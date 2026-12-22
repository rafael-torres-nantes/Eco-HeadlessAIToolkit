"""Invocação do binário local do Antigravity (Gemini) em modo headless."""

import json
import logging
import os
import shutil
import subprocess
import threading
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

    def __init__(self, model: Optional[str] = None,
                 timeout: int = Settings.DEFAULT_TIMEOUT) -> None:
        self._model = model or Settings.DEFAULT_GEMINI_MODEL
        self._timeout = timeout

    @staticmethod
    def default_fallback_path() -> Path:
        """Retorna o caminho padrão de instalação do `agy.exe` no Windows.

        Returns:
            Caminho para `%LOCALAPPDATA%\\agy\\bin\\agy.exe`.
        """
        local_app_data = os.getenv("LOCALAPPDATA")
        base_dir = Path(local_app_data) if local_app_data else (Path.home() / "AppData" / "Local")
        return base_dir / "agy" / "bin" / "agy.exe"

    @staticmethod
    def resolve_executable() -> str:
        """Descobre o caminho completo do binário `agy`.

        Prioriza `AGY_BIN_PATH` (quando definido e existente), depois busca no
        `PATH` via `shutil.which("agy")` e por fim usa o caminho padrão do
        instalador Windows (`%LOCALAPPDATA%\\agy\\bin\\agy.exe`).

        Returns:
            Caminho absoluto do executável.

        Raises:
            RuntimeError: Se o binário `agy` não for encontrado.
        """
        env_path = os.getenv("AGY_BIN_PATH", "").strip().strip('"').strip("'")
        if env_path and Path(env_path).is_file():
            return env_path

        which_path = shutil.which("agy")
        if which_path:
            return which_path

        fallback = GeminiCLI.default_fallback_path()
        if fallback.exists():
            return str(fallback)

        raise RuntimeError(
            f"Binário 'agy' não encontrado no PATH nem em {fallback}. "
            "Instale o Antigravity: https://antigravity.google/"
        )

    @staticmethod
    def has_flag(flags: List[str], flag_name: str) -> bool:
        """Verifica se uma flag já aparece em uma lista de argumentos.

        Args:
            flags: Lista de argumentos CLI.
            flag_name: Nome da flag com prefixo (ex.: `--print-timeout`).

        Returns:
            `True` se a flag já estiver presente como item ou `flag=valor`.
        """
        prefix = f"{flag_name}="
        return any(item == flag_name or item.startswith(prefix) for item in flags)

    def build_command(self, prompt: Optional[str] = None,
                      extra_flags: Optional[List[str]] = None) -> List[str]:
        """Monta a lista de argumentos da chamada.

        Posiciona todas as flags antes de `--print`, pois o parser do `agy`
        consome o prompt como valor de `--print` e ignora flags posteriores.
        Aplica `--disable-slash-commands` e `--print-timeout` por padrão para
        evitar expansão acidental de skills e travamento indefinido.

        Args:
            prompt: Prompt já interpolado, ou `None` para envio via stdin.
            extra_flags: Flags adicionais anexadas antes de `--print`.

        Returns:
            Lista pronta para o `subprocess`.
        """
        extras = list(extra_flags or [])
        command = [self.resolve_executable(), "--model", self._model]
        if not self.has_flag(extras, "--disable-slash-commands"):
            command.append("--disable-slash-commands")
        if not self.has_flag(extras, "--print-timeout"):
            command += ["--print-timeout", f"{self._timeout}s"]
        if extras:
            command += extras
        command.append("--print")
        if prompt is not None:
            command.append(prompt)
        return command

    def run_text(self, prompt: Optional[str] = None,
                 stdin_data: Optional[str] = None,
                 extra_flags: Optional[List[str]] = None) -> str:
        """Executa e devolve a resposta como texto puro.

        Suporta `stdin_data` para prompts grandes sem estourar o limite de
        linha de comando do sistema operacional.

        Args:
            prompt: Prompt a enviar, ou `None` quando o conteúdo vai por stdin.
            stdin_data: Texto entregue pela entrada padrão.
            extra_flags: Flags adicionais da chamada.

        Returns:
            A resposta do Antigravity, sem espaços nas extremidades.

        Raises:
            RuntimeError: Se o binário faltar, o processo falhar ou estourar
                o tempo limite.
        """
        command = self.build_command(prompt, extra_flags)
        logger.info("Chamando: %s", " ".join(command[:4]))

        try:
            result = subprocess.run(
                command, input=stdin_data, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=self._timeout, check=True,
            )
        except subprocess.TimeoutExpired as error:
            raise RuntimeError(f"Antigravity excedeu {self._timeout}s") from error
        except subprocess.CalledProcessError as error:
            raise RuntimeError(f"Antigravity falhou: {error.stderr}") from error

        return result.stdout.strip()

    def run_json(self, prompt: Optional[str] = None,
                 stdin_data: Optional[str] = None,
                 extra_flags: Optional[List[str]] = None) -> Dict[str, Any]:
        """Executa com `--output-format json` e devolve o envelope completo.

        O envelope do `agy` é mais enxuto que o do Claude Code: não traz
        custo em dólares, só contagem de tokens — o Antigravity fatura por
        cota da conta Google, não por chamada.

        Args:
            prompt: Prompt a enviar, ou `None` quando o conteúdo vai por stdin.
            stdin_data: Texto entregue pela entrada padrão.
            extra_flags: Flags adicionais da chamada.

        Returns:
            O objeto JSON devolvido pelo Antigravity.

        Raises:
            RuntimeError: Se a saída não for JSON válido ou se `status` não
                for `SUCCESS`.
        """
        flags = ["--output-format", "json"] + (extra_flags or [])
        raw = self.run_text(prompt, stdin_data=stdin_data, extra_flags=flags)

        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as error:
            raise RuntimeError(f"Resposta não é JSON: {raw[:200]}") from error

        if payload.get("status") != "SUCCESS":
            raise RuntimeError(f"Antigravity falhou: {payload.get('status')}")

        logger.info("Tokens desta chamada: %s", payload.get("usage", {}).get("total_tokens", 0))
        return payload

    @staticmethod
    def drain_stream(stream: Any, chunks: List[str]) -> None:
        """Lê um stream até EOF para evitar deadlock no buffer do pipe.

        Args:
            stream: Stream de texto (`stderr`) aberto pelo `Popen`.
            chunks: Lista onde os fragmentos lidos são acumulados.
        """
        if stream is None:
            return
        try:
            for chunk in stream:
                chunks.append(chunk)
        except OSError:
            return

    @staticmethod
    def feed_stdin(stream: Any, content: str) -> None:
        """Escreve dados na entrada padrão e fecha o pipe sem bloquear stdout.

        Args:
            stream: Pipe `stdin` do subprocesso.
            content: Conteúdo textual a gravar.
        """
        if stream is None:
            return
        try:
            stream.write(content)
            stream.flush()
        except OSError:
            return
        finally:
            try:
                stream.close()
            except OSError:
                pass

    @staticmethod
    def stop_process(process: subprocess.Popen) -> None:
        """Garante encerramento limpo de um subprocesso ainda ativo.

        Args:
            process: Instância de `subprocess.Popen` a finalizar.
        """
        if process.poll() is not None:
            return
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=3)

    def stream_events(self, prompt: Optional[str] = None,
                      stdin_data: Optional[str] = None,
                      extra_flags: Optional[List[str]] = None) -> Iterator[Dict[str, Any]]:
        """Executa em streaming e entrega cada evento assim que ele chega.

        Drena `stderr` em thread paralela para evitar deadlock, impõe timeout
        no subprocesso e garante encerramento em `finally` caso o consumidor
        interrompa a iteração antes do fim.

        Args:
            prompt: Prompt a enviar, ou `None` para envio via stdin.
            stdin_data: Texto opcional enviado pela entrada padrão.
            extra_flags: Flags adicionais da chamada.

        Yields:
            Cada evento do stream, já desserializado.

        Raises:
            RuntimeError: Se o processo exceder o timeout ou terminar com erro.
        """
        flags = ["--output-format", "stream-json"] + (extra_flags or [])
        command = self.build_command(prompt, flags)

        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE if stdin_data is not None else None,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )

        if stdin_data is not None:
            stdin_thread = threading.Thread(
                target=self.feed_stdin, args=(process.stdin, stdin_data), daemon=True,
            )
            stdin_thread.start()

        stderr_chunks = []
        stderr_thread = threading.Thread(
            target=self.drain_stream, args=(process.stderr, stderr_chunks), daemon=True,
        )
        stderr_thread.start()

        timed_out = threading.Event()

        def abort_on_timeout() -> None:
            timed_out.set()
            if process.poll() is None:
                process.kill()

        timer = threading.Timer(self._timeout, abort_on_timeout)
        timer.daemon = True
        timer.start()

        try:
            if process.stdout is not None:
                for line in process.stdout:
                    cleaned = line.strip()
                    if not cleaned:
                        continue
                    try:
                        yield json.loads(cleaned)
                    except json.JSONDecodeError:
                        logger.debug("Linha ignorada, não era JSON: %s", cleaned[:80])

            process.wait()
            timer.cancel()
            stderr_thread.join(timeout=2)

            if timed_out.is_set():
                raise RuntimeError(f"Antigravity excedeu {self._timeout}s")
            if process.returncode != 0:
                stderr_text = "".join(stderr_chunks).strip()
                raise RuntimeError(f"Antigravity falhou: {stderr_text}")
        finally:
            timer.cancel()
            self.stop_process(process)
            for pipe in (process.stdin, process.stdout, process.stderr):
                if pipe is not None:
                    try:
                        pipe.close()
                    except OSError:
                        pass
            stderr_thread.join(timeout=1)
