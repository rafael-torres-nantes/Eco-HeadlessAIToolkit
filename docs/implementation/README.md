# Entregáveis

> Fase única, concluída em 08 Ago 2026.

## Exemplos

Todos executados de verdade contra o Claude Code 2.1.226 antes do primeiro commit.

| # | Arquivo | Técnica | Verificado |
|---|---|---|---|
| 01 | `examples/example_01_simple_prompt.py` | `claude -p` em texto puro | ✅ |
| 02 | `examples/example_02_stdin_input.py` | Conteúdo por stdin | ✅ |
| 03 | `examples/example_03_json_output.py` | `--output-format json` | ✅ |
| 04 | `examples/example_04_streaming.py` | `stream-json` + deltas parciais | ✅ 33 eventos |
| 05 | `examples/example_05_session_continuity.py` | `--session-id` / `--resume` | ✅ lembrou o "42" |
| 06 | `examples/example_06_cost_control.py` | Corte de custo e ferramentas | ✅ −91% |
| 07 | `examples/example_07_structured_schema.py` | `--json-schema` | ✅ sem campo ausente |
| 08 | `examples/example_08_http_route.py` | Rota HTTP | ✅ POST real respondeu |
| 09 | `examples/example_09_agent_sdk.py` | Agent SDK | ⚠️ degradou como esperado — SDK não instalado |

## Infraestrutura

| Arquivo | O que é |
|---|---|
| `main.py` | Catálogo numerado e despachante |
| `services/claude_cli.py` | Invocador único: texto, JSON e streaming |
| `config/settings.py` | Modelo, timeout, teto de gasto, host/porta, UTF-8 do console |

## O que ficou de fora

- **Testes automatizados** — o valor aqui está em rodar contra o Claude de verdade;
  uma suíte com `subprocess` mockado testaria o mock. O `Project-ShortsFactory` tem
  essa suíte porque lá o provedor é peça de produção.
- **`--input-format stream-json`** — entrada em streaming, útil para conversa
  bidirecional contínua. Pertence ao Agent SDK, não ao subprocess.
- **`--agents` e `--mcp-config`** — passam do escopo "chamar o Claude para responder".
