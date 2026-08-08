# Arquitetura atual

> Levantado em 08 Ago 2026, com o Claude Code 2.1.226 e Python 3.14.5.

## O que o projeto é

Um catálogo executável de nove técnicas para chamar o Claude Code **fora da sessão
interativa**. Não é biblioteca nem serviço: cada arquivo em `examples/` é uma
demonstração que roda sozinha e imprime o que aconteceu.

## As três camadas

| Camada | Arquivo | Papel |
|---|---|---|
| Entrypoint | `main.py` | Catálogo numerado; valida o PATH antes de despachar |
| Serviço | `services/claude_cli.py` | Única classe que sabe montar e executar `claude -p` |
| Configuração | `config/settings.py` | Modelo padrão, timeout, teto de gasto, host/porta |

Os exemplos **não** chamam `subprocess` diretamente — todos passam por `ClaudeCLI`.
Foi o que permitiu corrigir a resolução do executável em um lugar só.

## Os quatro modos de invocação

`ClaudeCLI` expõe quatro caminhos, e cada exemplo usa um deles:

| Método | Formato | Usado por |
|---|---|---|
| `run_text` | texto puro | 01, 02, 05, 06 |
| `run_json` | `--output-format json` | 03, 06, 07, 08 |
| `stream_events` | `--output-format stream-json` | 04 |
| — (SDK) | biblioteca Python | 09 |

## Autenticação — o ponto central

Nenhum exemplo usa `ANTHROPIC_API_KEY`. O `claude -p` herda o **OAuth já instalado
na máquina**, o mesmo da sessão interativa, e por isso o consumo cai na cota do
plano. Nenhuma conta de nuvem é tocada.

A única flag capaz de quebrar isso é `--bare`, que o próprio `--help` documenta como
"Anthropic auth is strictly ANTHROPIC_API_KEY … (OAuth and keychain are never read)".
Ela nunca aparece neste repositório, de propósito.

## Dependências reais

Exemplos 01 a 08: **só a biblioteca padrão do Python** e o `claude` no PATH.
Exemplo 09: `claude-agent-sdk`, e degrada com mensagem clara quando ele falta.

A rota HTTP usa `http.server` em vez de FastAPI justamente para não obrigar a
instalar nada para ver uma ideia de vinte linhas.
