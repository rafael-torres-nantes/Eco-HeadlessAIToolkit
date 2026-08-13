# Project-HeadlessAIToolkit

## 👨‍💻 Projeto desenvolvido por:
[Rafael Torres Nantes](https://github.com/rafael-torres-nantes)

## Índice

* [📚 Contextualização do projeto](#-contextualização-do-projeto)
* [🛠️ Tecnologias/Ferramentas utilizadas](#%EF%B8%8F-tecnologiasferramentas-utilizadas)
* [🖥️ Funcionamento do sistema](#%EF%B8%8F-funcionamento-do-sistema)
   * [🧩 Parte 1 - Backend](#parte-1---backend)
* [🔀 Arquitetura da aplicação](#arquitetura-da-aplicação)
* [📁 Estrutura do projeto](#estrutura-do-projeto)
* [📌 Como executar o projeto](#como-executar-o-projeto)
* [🕵️ Dificuldades Encontradas](#%EF%B8%8F-dificuldades-encontradas)

## 📚 Contextualização do projeto

O **Claude Code** é conhecido como sessão interativa no terminal, mas ele também atende
como **processo headless**: `claude -p "pergunta"` responde, imprime em stdout e sai. Isso
transforma o assistente numa peça programável — dá para chamá-lo de dentro de um script,
de um pipeline ou de uma rota HTTP. O **Antigravity** (Google Gemini) tem o mesmo modo,
via `agy --print "pergunta"` — mesma ideia, binário e envelope diferentes.

Este repositório é um **catálogo executável de onze técnicas** de invocação, uma por
arquivo — nove para o Claude Code, duas para o Antigravity. Cada uma roda sozinha,
imprime o comando equivalente no terminal e mostra o resultado real.

O ponto que amarra todas: **nenhuma delas usa chave de API**. O `claude -p` herda o
**OAuth já instalado na máquina**, o mesmo login da sessão interativa; o `agy --print`
herda a **sessão OAuth já logada do Antigravity**. Os dois consomem cota do respectivo
plano/conta — nenhuma conta de nuvem é tocada.

> Quer ver essa mesma ideia resolvendo um problema real (não só didático)? A skill
> `connect_claude_to_gemini` e `Project-AIEcosystemControl/docs/implementation/gemini-delegation.md`
> documentam a versão de produção: delegar indexação de repositório grande e outras
> tarefas pesadas de contexto para o Antigravity, enquanto o Claude Code cuida do
> raciocínio.

## 🛠️ Tecnologias/Ferramentas utilizadas

[<img src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white">](https://www.python.org/)
[<img src="https://img.shields.io/badge/Anthropic-D97757?logo=anthropic&logoColor=white">](https://www.anthropic.com/)
[<img src="https://img.shields.io/badge/Claude_Code-D97757?logo=claude&logoColor=white">](https://claude.com/claude-code)
[<img src="https://img.shields.io/badge/Google_Gemini-8E75B2?logo=googlegemini&logoColor=white">](https://gemini.google.com/)
[<img src="https://img.shields.io/badge/Antigravity-4285F4?logo=google&logoColor=white">](https://antigravity.google/)
[<img src="https://img.shields.io/badge/PowerShell-5391FE?logo=powershell&logoColor=white">](https://learn.microsoft.com/powershell/)
[<img src="https://img.shields.io/badge/Visual_Studio_Code-007ACC?logo=visual-studio-code&logoColor=white">](https://code.visualstudio.com/)
[<img src="https://img.shields.io/badge/GitHub-181717?logo=github&logoColor=white">](https://github.com/)

## 🖥️ Funcionamento do sistema

### 🧩 Parte 1 - Backend

Python puro, sem framework. Quatro camadas:

* **Entrypoint**: `main.py` — catálogo numerado; confere `claude` (obrigatório) e
  `agy.exe` (opcional) antes de despachar.
* **Serviço (Claude)**: `services/claude_cli.py` — a única classe que monta e executa
  `claude -p`. Expõe `run_text`, `run_json` e `stream_events`.
* **Serviço (Gemini)**: `services/gemini_cli.py` — mesma interface, para `agy --print`.
* **Configuração**: `config/settings.py` — modelo padrão de cada assistente, timeout,
  teto de gasto, host/porta.

Nenhum exemplo chama `subprocess` diretamente: todos passam por `ClaudeCLI` ou
`GeminiCLI`.

#### As onze técnicas

| # | Técnica | Flags centrais | O que ela resolve |
|---|---|---|---|
| 01 | Chamada mínima | `-p` | Pergunta e resposta em texto puro |
| 02 | Entrada por stdin | `-p` + pipe | Conteúdo maior que o limite da linha de comando |
| 03 | Envelope JSON | `--output-format json` | Custo, tokens, duração e `session_id` |
| 04 | Streaming | `--output-format stream-json`<br>`--include-partial-messages` | Texto impresso enquanto é gerado |
| 05 | Sessão contínua | `--session-id` / `--resume` / `-c` | Memória entre chamadas separadas |
| 06 | Corte de custo | `--system-prompt` `--tools ""`<br>`--safe-mode` `--max-budget-usd` | **91% de economia**, medido |
| 07 | Saída estruturada | `--json-schema` | JSON validado pelo protocolo, não pelo prompt |
| 08 | Rota HTTP | — | Um endereço para quem não tem terminal |
| 09 | Agent SDK | — | O Claude como biblioteca, não como binário |
| 10 | Chamada mínima (Gemini) | `agy --print` | Mesma técnica 01, do lado do Antigravity |
| 11 | Envelope JSON (Gemini) | `agy --print --output-format json` | Mesma técnica 03 — status e contagem de tokens em vez de custo em dólar |

## 🔀 Arquitetura da aplicação

```
                                     ┌─► services/claude_cli.py ─► subprocess ─► claude -p   (OAuth local)
  main.py  ──►  examples/example_NN_*.py                                            │
                                     │                                              └─► cota do plano
                                     └─► services/gemini_cli.py  ─► subprocess ─► agy --print (OAuth Antigravity)
                                                                                        │
                                                                                        └─► cota da conta Google

  claude_agent_sdk  (só o exemplo 09, sem passar por nenhum dos dois services acima)
```

O exemplo 08 inverte a ponta de entrada: em vez de `main.py`, quem dispara é um
`POST /perguntar` atendido por `http.server`, que segue para o mesmo `ClaudeCLI`.

### O custo medido

O exemplo 06 faz a mesma pergunta nos dois modos e compara:

| Modo | Custo | Entrada |
|---|---|---|
| Padrão | US$ 0,0172 | 10 tokens + 19.858 de cache |
| Enxuto | US$ 0,0015 | 214 tokens, sem cache |

O que se paga na chamada padrão não é a pergunta: é o system prompt do Claude Code, o
`CLAUDE.md` descoberto no diretório e as definições de ferramenta — tudo enviado antes da
primeira palavra do usuário.

### O que esse custo é — e o que ele não é

O `total_cost_usd` não vem de uma fatura: o próprio Claude Code o calcula, multiplicando os
tokens da chamada pela tabela de preços da API. O campo é o mesmo para todo mundo, mas
**significa coisas diferentes conforme a autenticação**:

| Autenticação | O número é |
|---|---|
| `ANTHROPIC_API_KEY` | **Cobrança real** — é debitado |
| OAuth do claude.ai (assinatura) | **Equivalência informativa** — quanto teria custado pela API |

Para saber em qual regime você está:

```bash
claude auth status
```

```json
{ "authMethod": "claude.ai", "apiProvider": "firstParty", "subscriptionType": "pro" }
```

`authMethod: "claude.ai"` significa OAuth, não chave. `apiProvider: "firstParty"` significa
Anthropic direto — nem Bedrock, nem Vertex, nenhuma conta de nuvem envolvida. Some a isso
`ANTHROPIC_API_KEY` ausente do ambiente e o número na tela **não é dinheiro saindo**.

**Mas ele não é decorativo.** Na assinatura, o que se consome é **cota**, e as janelas de uso
do plano contam **tokens**, não dólares. Como o custo é proporcional aos tokens, o
`total_cost_usd` funciona como um **medidor de consumo de cota com unidade em dólar**: útil
como termômetro, não como conta a pagar.

É isso que reposiciona a técnica 06. Aqueles 91% não são economia de dinheiro para quem tem
assinatura — são **11x menos janela de uso queimada** por chamada, que é o que decide se um
lote termina ou bate no limite no meio.

Três coisas mudariam o regime para cobrança real: definir `ANTHROPIC_API_KEY`, usar `--bare`,
ou ligar `CLAUDE_CODE_USE_BEDROCK=1`.

### ⚠️ A flag que quebra tudo

`--bare` nunca aparece aqui, de propósito. O próprio `--help` documenta que ela força
autenticação **estritamente** por `ANTHROPIC_API_KEY` e **nunca** lê o OAuth — o que
derrubaria a premissa do repositório inteiro.

### Do lado do Gemini: cota, não dólar

O envelope JSON do `agy` (técnica 11) não tem campo de custo em dólar — só contagem de
tokens (`usage.total_tokens`, `usage.thinking_tokens` etc.) e um `status`
(`"SUCCESS"` no lugar do `is_error` do Claude Code). Faz sentido: o Antigravity fatura
por cota da conta Google já logada, não por chamada individual como a API da
Anthropic simula via `total_cost_usd`. A leitura prática é a mesma da técnica 06 —
tokens por chamada é o que decide se um lote de automação termina ou esbarra no
limite — só que aqui não existe conversão para dólar nenhuma para confundir a conta.

## 📁 Estrutura do projeto

```
.
├── config/
│   └── settings.py
├── docs/
│   ├── current-state/
│   │   └── app-architecture.md
│   ├── implementation/
│   │   └── README.md
│   └── planning/
│       └── decisions.md
├── examples/
│   ├── example_01_simple_prompt.py
│   ├── example_02_stdin_input.py
│   ├── example_03_json_output.py
│   ├── example_04_streaming.py
│   ├── example_05_session_continuity.py
│   ├── example_06_cost_control.py
│   ├── example_07_structured_schema.py
│   ├── example_08_http_route.py
│   ├── example_09_agent_sdk.py
│   ├── example_10_gemini_simple_prompt.py
│   └── example_11_gemini_json_output.py
├── services/
│   ├── claude_cli.py
│   └── gemini_cli.py
├── CLAUDE.md
├── main.py
├── requirements.txt
└── README.md
```

## 📌 Como executar o projeto

**Pré-requisitos:** Python 3.10+ e o Claude Code autenticado no PATH (obrigatório, técnicas
01-09). Antigravity instalado e logado é opcional — só as técnicas 10-11 dependem dele.
Nenhuma chave de API é necessária em nenhum dos dois casos.

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/rafael-torres-nantes/Project-HeadlessAIToolkit.git
   cd Project-HeadlessAIToolkit
   ```

2. **Confirme o Claude Code:**
   ```bash
   claude --version
   ```
   Se faltar: `npm install -g @anthropic-ai/claude-code`

3. **Confirme o Antigravity (opcional, só para as técnicas 10-11):**
   ```powershell
   & "$env:LOCALAPPDATA\agy\bin\agy.exe" --version
   ```
   Se faltar: instale o Antigravity (https://antigravity.google/) e faça login uma vez
   pelo app — o CLI reusa essa sessão.

4. **Liste as técnicas:**
   ```bash
   python main.py
   ```

5. **Rode uma delas:**
   ```bash
   python main.py 6
   python main.py 10
   ```

   Ou diretamente, a partir da raiz do projeto:
   ```bash
   python -m examples.example_06_cost_control
   python -m examples.example_10_gemini_simple_prompt
   ```

Os exemplos **01 a 08 e 10-11 usam apenas a biblioteca padrão**. Só o 09 precisa de
`pip install claude-agent-sdk` — e, sem ele, sai com um aviso claro em vez de stack trace.

### A rota HTTP

```bash
python main.py 8
```

```powershell
Invoke-RestMethod http://127.0.0.1:8777/perguntar -Method Post `
  -ContentType 'application/json' -Body '{"prompt":"diga ola"}'
```

⚠️ Escuta em `127.0.0.1`. Antes de expor para fora da máquina, defina
`CLAUDE_ROUTE_TOKEN` — uma rota aberta é a sua cota do plano com a torneira aberta.

## 🕵️ Dificuldades Encontradas

- **`FileNotFoundError` no Windows com o binário no PATH:** `subprocess.run(["claude", …])`
  falhava porque o que existe é um `claude.CMD`, e o `CreateProcess` não resolve extensão
  sozinho. A saída foi `shutil.which("claude")`, que devolve o caminho completo e funciona
  nos três sistemas. A alternativa, `shell=True`, seria injeção de comando esperando
  acontecer — o prompt é texto arbitrário.

- **Streaming que não parecia streaming:** com `--output-format stream-json` o texto só
  aparecia no fim. Faltavam duas flags: `--include-partial-messages`, que emite os deltas,
  e `--verbose`, exigido pela combinação. O texto útil está nos eventos `stream_event` com
  `delta.type == "text_delta"` — dos 58 eventos de uma execução, 33 eram esses.

- **Custo desproporcional numa pergunta trivial:** uma pergunta de 10 tokens custava
  US$ 0,017. O envelope JSON explicou: quase 20 mil tokens de contexto iam junto, vindos do
  system prompt e do `CLAUDE.md`. Foi o que originou a técnica 06 — e a lição de que sem
  `--output-format json` não há como sequer perceber o problema.

- **Acentos quebrando o console:** o terminal do Windows abre em code page 850 e qualquer
  resposta acentuada levantava `UnicodeEncodeError`. Resolvido com
  `sys.stdout.reconfigure(encoding="utf-8")` centralizado em `Settings.force_utf8_console()`.

- **Chamadas isoladas não formam conversa:** cada `claude -p` é um processo novo e uma
  conversa nova — a segunda pergunta não sabia da primeira. O par `--session-id` na ida e
  `--resume` na volta resolve, mas o `--session-id` exige um UUID válido e recusa qualquer
  outra string.

- **`agy.exe` não fica garantido no PATH:** diferente do `claude` (instalado via `npm -g`,
  sempre resolvível por `shutil.which`), o instalador do Antigravity não adiciona `agy.exe`
  ao PATH desta máquina. `GeminiCLI.resolve_executable()` usa o caminho fixo
  `%LOCALAPPDATA%\agy\bin\agy.exe` em vez de depender do PATH — mais confiável neste caso
  específico, embora menos portável entre instalações.
