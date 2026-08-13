# Project-HeadlessAIToolkit

Catálogo executável de onze técnicas para chamar assistentes de IA fora da sessão
interativa — nove para o Claude Code, duas para o Antigravity (Gemini). Cada arquivo
de `examples/` roda sozinho e imprime o que aconteceu.

## Contexto fixo

* **A premissa é a sessão local já autenticada, dos dois lados.** Nenhum exemplo usa
  `ANTHROPIC_API_KEY` nem `GEMINI_API_KEY`; o consumo cai na cota do plano/conta já
  logada nesta máquina, não em chave de API separada.
* ⚠️ **Nunca usar `--bare`** (Claude Code). O `--help` documenta que ele força
  autenticação estritamente por `ANTHROPIC_API_KEY` e nunca lê o OAuth — quebraria a
  premissa do repositório inteiro.
* **Shell:** PowerShell 5.1 — sem `&&`, sem ternário, sem `??`
* Commits em **inglês** — é repositório de código. Tipo semântico sem parênteses,
  corpo de 2-3 frases. Nunca creditar o Claude como coautor.

## Regras ao trabalhar aqui

* **Exemplo novo tem que rodar antes de entrar.** Todos os onze foram executados
  contra o binário real antes do commit; um exemplo que só compila não vale nada aqui.
* **Nenhum exemplo chama `subprocess` direto** — tudo passa por `ClaudeCLI` ou
  `GeminiCLI`, conforme o assistente. É o que permitiu corrigir a resolução do
  executável (`claude.CMD` ou `agy.exe`) em um lugar só, para cada um.
* **Exemplos 01 a 08 e 10-11 só podem usar a biblioteca padrão.** Dependência externa
  é barreira para quem clona só para entender a ideia. O 09 é a exceção declarada.
* **Ao citar custo, cite número medido.** Os valores de `docs/planning/decisions.md`
  saíram de execução real, não de estimativa. Do lado do Gemini o campo é contagem de
  tokens, não dólar — o Antigravity fatura por cota da conta Google.
* Ao acrescentar um exemplo, registre-o no `_CATALOG` de `main.py` **e** na tabela de
  `docs/implementation/README.md`.

## Ponteiros

| Assunto | Onde |
|---|---|
| Como as camadas se ligam, e as diferenças entre `ClaudeCLI`/`GeminiCLI` | `docs/current-state/app-architecture.md` |
| Por que cada escolha foi feita, e o custo/token medido | `docs/planning/decisions.md` |
| O que foi entregue e o que ficou de fora | `docs/implementation/README.md` |
| Mecanismo completo de delegação Claude → Gemini (produção, não só exemplo didático) | skill `connect_claude_to_gemini` e `Project-AIEcosystemControl/docs/implementation/gemini-delegation.md` |

## Fronteiras

O uso **em produção** da técnica Claude vive no `Project-ShortsFactory`, cujo
`services/llm/claude_code_provider.py` é a versão endurecida do que aqui é didático.
Melhoria que nasce lá pode descer para cá como exemplo; o contrário não.

O uso **em produção** da delegação para o Gemini/Antigravity vive no
`Project-AIEcosystemControl` (skill `connect_claude_to_gemini` +
`scripts/gemini/delegate-to-gemini.ps1`) — mesma relação: este repositório é o
catálogo didático, aquele é onde a técnica resolve um problema de verdade.
