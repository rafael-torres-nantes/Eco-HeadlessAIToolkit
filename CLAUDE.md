# Project-ClaudeHeadless

Catálogo executável de nove técnicas para chamar o Claude Code fora da sessão
interativa. Cada arquivo de `examples/` roda sozinho e imprime o que aconteceu.

## Contexto fixo

* **A premissa é o OAuth local.** Nenhum exemplo usa `ANTHROPIC_API_KEY`; o consumo
  cai na cota do plano, não em conta de nuvem.
* ⚠️ **Nunca usar `--bare`.** O `--help` documenta que ele força autenticação
  estritamente por `ANTHROPIC_API_KEY` e nunca lê o OAuth — quebraria a premissa
  do repositório inteiro.
* **Shell:** PowerShell 5.1 — sem `&&`, sem ternário, sem `??`
* Commits em **inglês** — é repositório de código. Tipo semântico sem parênteses,
  corpo de 2-3 frases. Nunca creditar o Claude como coautor.

## Regras ao trabalhar aqui

* **Exemplo novo tem que rodar antes de entrar.** Todos os nove foram executados
  contra o Claude Code de verdade antes do primeiro commit; um exemplo que só
  compila não vale nada aqui.
* **Nenhum exemplo chama `subprocess` direto** — tudo passa por `ClaudeCLI`. É o que
  permitiu corrigir a resolução do `claude.CMD` em um lugar só.
* **Exemplos 01 a 08 só podem usar a biblioteca padrão.** Dependência externa é
  barreira para quem clona só para entender a ideia. O 09 é a exceção declarada.
* **Ao citar custo, cite número medido.** Os valores de `docs/planning/decisions.md`
  saíram de execução real, não de estimativa.
* Ao acrescentar um exemplo, registre-o no `_CATALOG` de `main.py` **e** na tabela de
  `docs/implementation/README.md`.

## Ponteiros

| Assunto | Onde |
|---|---|
| Como as camadas se ligam | `docs/current-state/app-architecture.md` |
| Por que cada escolha foi feita, e o custo medido | `docs/planning/decisions.md` |
| O que foi entregue e o que ficou de fora | `docs/implementation/README.md` |

## Fronteiras

O uso **em produção** desta técnica vive no `Project-ShortsFactory`, cujo
`services/llm/claude_code_provider.py` é a versão endurecida do que aqui é didático.
Melhoria que nasce lá pode descer para cá como exemplo; o contrário não.
