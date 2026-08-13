# Entregáveis

> Fase 1, concluída em 08 Ago 2026 (técnicas 01-09, Claude Code).
> Fase 2, concluída em 13 Ago 2026 (técnicas 10-11, Antigravity/Gemini).

## Exemplos

Todos executados de verdade contra o binário real antes do primeiro commit — nunca só
compilados.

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
| 10 | `examples/example_10_gemini_simple_prompt.py` | `agy --print` em texto puro | ✅ |
| 11 | `examples/example_11_gemini_json_output.py` | `agy --print --output-format json` | ✅ 20.931 tokens totais na chamada de teste |

## Infraestrutura

| Arquivo | O que é |
|---|---|
| `main.py` | Catálogo numerado e despachante; valida os dois binários (Claude obrigatório, Antigravity opcional) |
| `services/claude_cli.py` | Invocador do Claude Code: texto, JSON e streaming |
| `services/gemini_cli.py` | Invocador do Antigravity: mesma interface, binário e envelope diferentes |
| `config/settings.py` | Modelo padrão de cada assistente, timeout, teto de gasto, host/porta, UTF-8 do console |

## O que ficou de fora

- **Testes automatizados** — o valor aqui está em rodar contra o assistente de
  verdade; uma suíte com `subprocess` mockado testaria o mock. O `Project-ShortsFactory`
  tem essa suíte porque lá o provedor é peça de produção.
- **`--input-format stream-json`** — entrada em streaming, útil para conversa
  bidirecional contínua. Pertence ao Agent SDK, não ao subprocess.
- **`--agents` e `--mcp-config`** — passam do escopo "chamar o assistente para
  responder".
- **Streaming e sessão contínua do lado do Gemini** (equivalentes às técnicas 04 e 05,
  mas via `agy`) — o `agy --output-format stream-json` existe e `GeminiCLI.stream_events`
  já suporta, mas ainda não tem exemplo dedicado. `agy --continue`/`--conversation`
  também existem para continuidade de sessão. Ambos ficaram de fora desta fase por
  escopo, não por limitação técnica — próxima extensão natural do catálogo.
