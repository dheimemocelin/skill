<p align="center"><img src="assets/engineering-os.svg" alt="Engineering OS" width="560"></p>

<p align="center"><b>Skills de engenharia para agentes de código: investigar antes, alterar com cuidado, provar que funciona.</b></p>

<p align="center"><a href="README.md">English</a> · Português</p>

O Engineering OS é um conjunto de sete [Agent Skills](https://agentskills.io) que dão ao Claude Code, ao Codex e a outros agentes compatíveis com skills os hábitos de um engenheiro sênior cuidadoso. Peça em linguagem natural: “corrija este bug”, “revise meu diff em stage”, “por que este relatório duplica os totais?”. O agente pode selecionar a skill adequada pela descrição dela, ou você pode citá-la pelo nome (“use a git-quality para…”). Se a skill é ativada automaticamente depende do agente e de como o pedido é formulado. Cada skill segue um ciclo:

- **Construir:** ler o código e as convenções existentes, combinar o que significa "pronto" e fazer a menor alteração que resolve.
- **Revisar:** verificar comportamento, segurança e contratos. Em interfaces, verificar também hierarquia, responsividade e acessibilidade.
- **Entregar:** informar o que mudou, quais verificações realmente rodaram e o que ainda está em aberto. Nada de resultados de teste inventados.

## Instalação

```bash
npx skills add dheimemocelin/skill
```

O [CLI `skills`](https://github.com/vercel-labs/skills) pergunta quais skills instalar e quais agentes você usa, e depois as instala no seu projeto. Selecione os agentes que você realmente usa, ou informe-os com `-a`:

```bash
npx skills add dheimemocelin/skill -a claude-code   # Claude Code → .claude/skills/
npx skills add dheimemocelin/skill -a codex         # Codex e outros agentes que leem .agents/skills/
```

Para instalar uma única skill:

```bash
npx skills add dheimemocelin/skill --skill software-engineering
```

Fixe uma versão com `npx skills add https://github.com/dheimemocelin/skill/tree/v2.4.0`. Se preferir não usar npm, copie qualquer pasta de [`skills/`](skills) para `.claude/skills/` (Claude Code) ou `.agents/skills/` (Codex). Veja a [instalação](docs/installation.md) para atualização, remoção e configuração manual.

## Escolha uma skill

| Skill | Use quando você disser… |
| --- | --- |
| [software-engineering](skills/software-engineering/SKILL.md) | “Corrija este bug da API e adicione um teste de regressão.” |
| [git-quality](skills/git-quality/SKILL.md) | “Revise só o meu diff em stage e escreva o commit.” |
| [ui-ux-design](skills/ui-ux-design/SKILL.md) | “Faça este formulário de cadastro funcionar no celular e passar nas verificações de acessibilidade.” |
| [data-engineering](skills/data-engineering/SKILL.md) | “Por que este join duplica os totais das notas?” |
| [ai-engineering](skills/ai-engineering/SKILL.md) | “Avalie este agente RAG quanto a respostas fundamentadas e chamadas de ferramenta erradas.” |
| [fde-delivery](skills/fde-delivery/SKILL.md) | “Transforme este processo manual em um piloto pequeno e mensurável.” |
| [engineering-os](skills/engineering-os/SKILL.md) | “Entregue esta funcionalidade passando pelo modelo de dados, pela API e pela interface.” |

Na dúvida, comece com `software-engineering` e `git-quality`. A `engineering-os` apenas coordena trabalhos que envolvem várias das outras skills, por isso instale-a junto com elas.

## Experimente em dois minutos

```bash
mkdir try-engos && cd try-engos && git init -q
npx skills add dheimemocelin/skill --skill software-engineering -a claude-code -y   # ou -a codex
curl -fsSLO https://raw.githubusercontent.com/dheimemocelin/skill/main/examples/try-it/calculator.py
```

Depois peça ao agente (citar a skill torna a ativação confiável): *“Use a software-engineering: `add(3, 2)` retorna 1. Corrija, adicione um teste de regressão e execute-o.”* Você deve receber uma correção de um caractere, um teste novo, o comando de teste e a saída real dele. Há mais cenários nos [exemplos](docs/quickstart.md).

## Discovery empresarial (sem instalação)

Não é da área técnica? Mapeie qualquer empresa, departamento, processo ou problema de negócio com o ChatGPT, o Claude ou outro assistente de IA:

1. Abra o [DISCOVERY.md](DISCOVERY.md), clique em **Raw**, copie tudo e cole numa conversa nova.
2. Responda uma pergunta por vez. Anexe documentos, planilhas ou transcrições de reuniões, se tiver.
3. No fim você recebe um relatório estruturado para encaminhar a um engenheiro. Diga "pausar" para receber um relatório que pode ser colado depois para retomar.

Se não conseguir abrir o GitHub, cole este prompt:

```text
Atue como um analista de negócios experiente e me entreviste para entender um problema da empresa. Faça uma pergunta por vez, em português, e escolha cada próxima pergunta a partir da minha resposta anterior. Quando ajudar, ofereça de 2 a 4 respostas prováveis com a sua recomendação primeiro, mas aceite sempre respostas livres. Leia os documentos ou transcrições que eu enviar antes de perguntar. Cubra o problema e seu impacto, as pessoas e papéis, o processo atual passo a passo, os sistemas e dados, volumes e custos, restrições e uma meta de sucesso mensurável. Separe fatos de opiniões, questione premissas e aponte contradições. Nunca peça senhas e identifique as pessoas pelo cargo, não pelo nome. Quando tiver informação suficiente, ou quando eu disser "pausar", escreva um relatório com as seções: Resumo, Problema e impacto, Pessoas e papéis, Processo atual, Sistemas e dados, Restrições, Medida de sucesso, Primeiro passo recomendado, Decisões, Premissas a validar, Contradições e riscos, Questões em aberto, Evidências consultadas.
```

## Como as skills evoluem (opcional, para mantenedores)

As skills só mudam com evidência: **Build → Run → Measure → Evaluate → Improve**.

1. **Build (construir):** cada skill tem um contrato de manutenção em [workshop/specs](workshop/specs). O `scripts/validate_skills.py` confere a skill contra ele.
2. **Run (usar):** use as skills em trabalho real. Quando uma delas induzir o agente ao erro ou falhar, registre um papercut.
3. **Measure (medir):** reproduza o problema como um teste ou cenário de avaliação que falha.
4. **Evaluate (avaliar):** compare sem skills, a versão estável, a candidata e uma ablation, avaliando o resultado e as decisões do agente. As ferramentas só tratam uma diferença como evidência a partir de três execuções comparáveis por cenário e variante.
5. **Improve (melhorar):** uma pessoa aprova a mudança num pull request, ela é publicada e entra no [histórico](workshop/history.md).

Registre um papercut (arquivo local, nada é enviado):

```bash
python3 scripts/skill_workshop.py new --skill git-quality --agent "Codex" --title "git log falha em repositório vazio"
# preencha Expected, Observed e um trecho curto e sanitizado em Evidence; depois:
python3 scripts/skill_workshop.py check     # campos obrigatórios, etapas do fluxo, segredos e dados pessoais
python3 scripts/skill_workshop.py status
```

Execute uma avaliação:

```bash
python3 examples/evaluation/run_eval.py prepare se-boundary-bug C /tmp/ws-c     # A sem skills · B estável · C candidata · D --ablate skill:Seção
# rode seu agente em /tmp/ws-c com o TASK.md como prompt; depois:
python3 examples/evaluation/run_eval.py check se-boundary-bug /tmp/ws-c --variant C --record results.jsonl
python3 examples/evaluation/run_eval.py compare results.jsonl
```

Nada disso é necessário para usar as skills, e nada roda automaticamente. Veja o [Skill Workshop](workshop/README.md) para logs de trajetória e exemplos.

## Extras opcionais

Nenhum destes itens é necessário para usar as skills.

- **Orientações do projeto:** preencha o [AGENTS.md](templates/AGENTS.md) com sua stack, seus comandos e suas regras. O [CLAUDE.md](templates/CLAUDE.md) o importa para o Claude Code, então os dois agentes compartilham uma única fonte.
- **Agentes especializados:** um Software Engineer, um AI Engineer e um Quality Reviewer somente leitura, para [Claude Code](adapters/claude/README.md) e [Codex](adapters/codex/README.md).
- **Harness:** um [executor local experimental](docs/harness.md) para planos explícitos, checkpoints e gates de teste. Está congelado na versão 1.1.1.

## Saiba mais

[Instalação](docs/installation.md) · [Exemplos](docs/quickstart.md) · [Compatibilidade](docs/compatibility.md) · [Fluxo diário](docs/daily-workflow.md) · [Contribuição](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Histórico do projeto](docs/history/README.md)

[MIT](LICENSE) · As referências técnicas e os créditos estão em [SOURCES.md](SOURCES.md) · [Relate um problema ou envie feedback](https://github.com/dheimemocelin/skill/issues/new/choose)
