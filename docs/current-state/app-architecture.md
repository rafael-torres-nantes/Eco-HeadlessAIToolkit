# Arquitetura atual

> Levantado em 08 Ago 2026, com o Claude Code 2.1.226 e Python 3.14.5.
> Ampliado em 13 Ago 2026 com as técnicas 10-11 (Antigravity/Gemini).

## O que o projeto é

Um catálogo executável de onze técnicas para chamar assistentes de IA **fora da
sessão interativa** — nove para o Claude Code, duas para o Antigravity (Gemini). Não
é biblioteca nem serviço: cada arquivo em `examples/` é uma demonstração que roda
sozinha e imprime o que aconteceu.

## As três camadas

| Camada | Arquivo | Papel |
|---|---|---|
| Entrypoint | `main.py` | Catálogo numerado; valida o PATH/binário antes de despachar |
| Serviço (Claude) | `services/claude_cli.py` | Única classe que sabe montar e executar `claude -p` |
| Serviço (Gemini) | `services/gemini_cli.py` | Equivalente para `agy --print`, o CLI headless do Antigravity |
| Configuração | `config/settings.py` | Modelo padrão de cada assistente, timeout, teto de gasto, host/porta |

Os exemplos **não** chamam `subprocess` diretamente — todos passam por `ClaudeCLI` ou
`GeminiCLI`, conforme o assistente. Foi o que permitiu corrigir a resolução do
executável em um lugar só, para cada um.

## Os quatro modos de invocação (mesma forma nos dois serviços)

`ClaudeCLI` e `GeminiCLI` expõem a mesma interface — `run_text`, `run_json`,
`stream_events` — cada exemplo usa uma:

| Método | Formato | Usado por (Claude) | Usado por (Gemini) |
|---|---|---|---|
| `run_text` | texto puro | 01, 02, 05, 06 | 10 |
| `run_json` | `--output-format json` | 03, 06, 07, 08 | 11 |
| `stream_events` | `--output-format stream-json` | 04 | — (não demonstrado ainda) |
| — (SDK) | biblioteca Python | 09 | — (Antigravity não expõe SDK Python) |

## Autenticação — o ponto central

Nenhum exemplo usa `ANTHROPIC_API_KEY` nem `GEMINI_API_KEY`. `claude -p` herda o
**OAuth já instalado na máquina** (a mesma da sessão interativa do Claude Code);
`agy --print` herda a **sessão OAuth já logada do Antigravity**
(`~/.gemini/settings.json`, `security.auth.selectedType: oauth-personal`). Os dois
consomem cota do respectivo plano — nenhuma chave de API cai neste repositório.

A única flag capaz de quebrar a premissa do lado Claude é `--bare`, que o próprio
`--help` documenta como "Anthropic auth is strictly ANTHROPIC_API_KEY … (OAuth and
keychain are never read)". Ela nunca aparece neste repositório, de propósito. O `agy`
não tem um flag equivalente documentado — a chamada sempre usa a sessão OAuth.

## Dependências reais

Exemplos 01 a 08 e 10-11: **só a biblioteca padrão do Python** e o binário
correspondente (`claude` no PATH; `agy.exe` em `%LOCALAPPDATA%\agy\bin\`). Exemplo 09:
`claude-agent-sdk`, e degrada com mensagem clara quando ele falta.

A rota HTTP usa `http.server` em vez de FastAPI justamente para não obrigar a
instalar nada para ver uma ideia de vinte linhas.

## Diferenças confirmadas entre `ClaudeCLI` e `GeminiCLI`

- **Resolução do binário.** `claude` fica garantido no PATH (`shutil.which`); `agy.exe`
  não — o instalador do Antigravity grava em caminho fixo
  (`%LOCALAPPDATA%\agy\bin\agy.exe`), e é esse caminho fixo que `GeminiCLI` resolve,
  sem depender do PATH.
- **Envelope JSON mais enxuto.** O do `agy` não traz custo em dólares — só contagem de
  tokens (`usage.total_tokens` etc.) — porque o Antigravity fatura por cota da conta
  Google, não por chamada. Campo de status também muda de nome: `is_error` (Claude) vs
  `status != "SUCCESS"` (Gemini).
- **Workspace trust.** Só relevante quando o prompt pede para o Antigravity gravar
  arquivo — fora do escopo dos exemplos 10-11, que só leem a resposta. Documentado a
  fundo na skill `connect_claude_to_gemini` e em
  `Project-AIEcosystemControl/docs/implementation/gemini-delegation.md`, para quem for
  além do que este repositório demonstra.
