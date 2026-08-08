# Decisões

> Todas tomadas em 08 Ago 2026, na sessão que criou o repositório.

| Decisão | Valor | Por quê |
|---|---|---|
| Modelo padrão dos exemplos | `haiku` | O repositório existe para ensinar a técnica, não para exibir qualidade de resposta. Rodar os nove custa centavos |
| Rota HTTP | `http.server` da stdlib | FastAPI obrigaria `pip install` para ver vinte linhas de ideia. O README aponta o caminho FastAPI para quem for além |
| Um invocador compartilhado | `services/claude_cli.py` | Nove exemplos com `subprocess.run` copiado seriam nove lugares para corrigir a resolução do `.CMD` no Windows |
| Exemplo do Agent SDK | Mantido, com dependência opcional | Era uma das técnicas prometidas. Sai do ar com mensagem clara em vez de stack trace |
| Teto de gasto | `--max-budget-usd 0.50` | Exemplo didático que entra em laço não deve conseguir queimar cota |
| Visibilidade | Privado | Padrão do Rafael para repositório novo |

## O `.CMD` do Windows

`subprocess.run(["claude", ...])` levanta `FileNotFoundError` no Windows: o que existe
no PATH é `claude.CMD`, e o `CreateProcess` não resolve extensão sozinho.

A saída é `shutil.which("claude")`, que devolve o caminho completo com extensão e
funciona nos três sistemas. A alternativa — `shell=True` — seria injeção de comando
esperando acontecer, já que o prompt é texto arbitrário.

Mesma lição já aprendida no `Project-ShortsFactory`; aqui ela está isolada em
`ClaudeCLI.resolve_executable()`.

## Custo medido

Comparação real do exemplo 06, mesma pergunta nos dois modos:

| Modo | Custo | Entrada |
|---|---|---|
| Padrão | US$ 0,0172 | 10 tokens + 19.858 de cache |
| Enxuto (`--system-prompt` + `--tools ""` + `--safe-mode`) | US$ 0,0015 | 214 tokens, sem cache |

**Queda de 91%.** O que se paga na chamada padrão não é a pergunta — é o system prompt
do Claude Code, o CLAUDE.md descoberto e as definições de ferramenta, todos enviados
antes da primeira palavra do usuário.
