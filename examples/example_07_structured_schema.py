"""Técnica 7 — saída estruturada garantida com `--json-schema`.

Pedir "responda em JSON" dentro do prompt funciona na maior parte das vezes — e
é exatamente esse "na maior parte" que quebra automação em produção, com uma
crase de bloco markdown a mais ou um campo faltando. O `--json-schema` move a
garantia do prompt para o protocolo: a resposta é validada contra o schema.
"""

import json
import logging

from config.settings import Settings
from services.claude_cli import ClaudeCLI

logger = logging.getLogger(__name__)


class StructuredSchemaExample:
    """Extrai campos de um texto livre respeitando um schema declarado."""

    _SCHEMA = {
        "type": "object",
        "properties": {
            "titulo": {"type": "string"},
            "duracao_segundos": {"type": "integer"},
            "temas": {"type": "array", "items": {"type": "string"}},
            "tom": {"type": "string", "enum": ["didatico", "provocativo", "neutro"]},
        },
        "required": ["titulo", "duracao_segundos", "temas", "tom"],
    }

    _PROMPT = (
        "Proponha um vídeo curto de 45 segundos explicando por que o AWS Lambda "
        "cobra por milissegundo. Devolva os metadados do vídeo."
    )

    def run(self) -> None:
        """Chama o Claude com o schema e valida o que voltou.

        Raises:
            RuntimeError: Se o Claude Code não estiver disponível ou falhar.
        """
        print("Equivalente no terminal:")
        print("  claude -p \"...\" --output-format json --json-schema '<schema>'\n")

        flags = ["--json-schema", json.dumps(self._SCHEMA)]
        payload = ClaudeCLI().run_json(self._PROMPT, extra_flags=flags)

        # Com schema, `result` continua sendo string — mas string que sempre
        # desserializa, e sempre com os campos obrigatórios presentes.
        data = json.loads(payload["result"])

        print("Objeto recebido:")
        print(json.dumps(data, indent=2, ensure_ascii=False))

        missing = [field for field in self._SCHEMA["required"] if field not in data]
        print(f"\nCampos obrigatórios ausentes: {missing or 'nenhum'}")
        print(f"Custo: US$ {payload.get('total_cost_usd', 0):.4f}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
    Settings.force_utf8_console()
    StructuredSchemaExample().run()
