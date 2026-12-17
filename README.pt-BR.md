<div align="center">

<img src="assets/engineering-os.svg" alt="Engineering OS" width="520">

<h3>Expert knowledge. Better agents. Continuous improvement.</h3>

<p>Sete skills especializadas de engenharia para agentes de IA, do discovery de negócio à entrega em produção.</p>

<p>
<a href="https://github.com/dheimemocelin/skill/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/dheimemocelin/skill?style=flat-square&color=0284c7&label=release"></a>
<a href="LICENSE"><img alt="Licença" src="https://img.shields.io/github/license/dheimemocelin/skill?style=flat-square&color=6e7681"></a>
<a href="https://github.com/dheimemocelin/skill/actions/workflows/validate-skills.yml"><img alt="CI e testes" src="https://img.shields.io/github/actions/workflow/status/dheimemocelin/skill/validate-skills.yml?branch=main&style=flat-square&label=CI%20%2B%20tests"></a>
<a href="#as-sete-skills"><img alt="7 skills" src="https://img.shields.io/badge/skills-7-7c3aed?style=flat-square"></a>
<a href="docs/compatibility.md"><img alt="Verificado com Claude Code e Codex" src="https://img.shields.io/badge/verified-Claude%20Code%20%C2%B7%20Codex-059669?style=flat-square"></a>
</p>

<p>
<a href="README.md">English</a> · <b>Português</b> · <a href="DISCOVERY.md">Discovery</a> · <a href="docs/quickstart.md">Documentação</a> · <a href="CHANGELOG.md">Changelog</a>
</p>

</div>

<br>

O Engineering OS dá ao Claude Code, ao Codex e a outros hosts de [Agent Skills](https://agentskills.io) os hábitos de um engenheiro sênior cuidadoso: **investigar antes, alterar com cuidado, provar que funciona.** Peça em linguagem natural. O agente escolhe a skill adequada, ou você a cita pelo nome.

## Início rápido

```bash
npx skills add dheimemocelin/skill
```

O [CLI `skills`](https://github.com/vercel-labs/skills) pergunta quais skills e agentes usar. Para escolher diretamente:

```bash
npx skills add dheimemocelin/skill -a claude-code                            # → .claude/skills/
npx skills add dheimemocelin/skill -a codex                                  # → .agents/skills/
npx skills add dheimemocelin/skill --skill software-engineering              # uma skill
npx skills add https://github.com/dheimemocelin/skill/tree/v2.6.1            # versão fixada
```

Sem npm? Copie qualquer pasta de [`skills/`](skills) para `.claude/skills/` ou `.agents/skills/`. Atualização, remoção e instalação manual estão na [instalação](docs/installation.md).

<details>
<summary><b>Experimente em dois minutos</b></summary>

```bash
mkdir try-engos && cd try-engos && git init -q
npx skills add dheimemocelin/skill --skill software-engineering -a claude-code -y   # ou -a codex
curl -fsSLO https://raw.githubusercontent.com/dheimemocelin/skill/main/examples/try-it/calculator.py
```

Depois peça: *“Use a software-engineering: `add(3, 2)` retorna 1. Corrija, adicione um teste de regressão e execute-o.”* Espere uma correção de um caractere, um teste novo e a saída real do teste. Mais nos [exemplos](docs/quickstart.md).

</details>

## As sete skills

Cada skill é instalada e funciona sozinha. Comece com `software-engineering` e `git-quality`. Adicione a `engineering-os` quando o trabalho envolver várias áreas.

| Skill | Use quando você disser… |
| --- | --- |
| [**software-engineering**](skills/software-engineering/SKILL.md) | “Corrija este bug da API e adicione um teste de regressão.” |
| [**git-quality**](skills/git-quality/SKILL.md) | “Revise só o meu diff em stage e escreva o commit.” |
| [**ui-ux-design**](skills/ui-ux-design/SKILL.md) | “Faça este formulário de cadastro funcionar no celular e passar nas verificações de acessibilidade.” |
| [**data-engineering**](skills/data-engineering/SKILL.md) | “Por que este join duplica os totais das notas?” |
| [**ai-engineering**](skills/ai-engineering/SKILL.md) | “Avalie este agente RAG quanto a respostas fundamentadas e chamadas de ferramenta erradas.” |
| [**fde-delivery**](skills/fde-delivery/SKILL.md) | “Transforme este processo manual em um piloto pequeno e mensurável.” |
| [**engineering-os**](skills/engineering-os/SKILL.md) | “Entregue esta funcionalidade passando pelo modelo de dados, pela API e pela interface.” |

## Discovery empresarial

Mapeie qualquer empresa, departamento, processo ou problema de negócio, sem instalar nada.

1. Abra o [DISCOVERY.md](DISCOVERY.md), clique em **Raw**, copie tudo e cole no ChatGPT, no Claude ou em outro assistente.
2. Responda uma pergunta por vez e anexe documentos ou transcrições de reuniões, se tiver.
3. Receba um relatório estruturado para entregar a um engenheiro. Diga "pausar" para receber um relatório que pode ser colado depois para retomar.

<details>
<summary><b>Não consegue abrir o GitHub? Copie este prompt</b></summary>

```text
Atue como um analista de negócios experiente e me entreviste para entender um problema da empresa. Faça uma pergunta por vez, em português, e escolha cada próxima pergunta a partir da minha resposta anterior. Quando ajudar, ofereça de 2 a 4 respostas prováveis com a sua recomendação primeiro, mas aceite sempre respostas livres. Leia os documentos ou transcrições que eu enviar antes de perguntar. Cubra o problema e seu impacto, as pessoas e papéis, o processo atual passo a passo, os sistemas e dados, volumes e custos, restrições e uma meta de sucesso mensurável. Separe fatos de opiniões, questione premissas e aponte contradições. Nunca peça senhas e identifique as pessoas pelo cargo, não pelo nome. Quando tiver informação suficiente, ou quando eu disser "pausar", escreva um relatório com as seções: Resumo, Problema e impacto, Pessoas e papéis, Processo atual, Sistemas e dados, Restrições, Medida de sucesso, Primeiro passo recomendado, Decisões, Premissas a validar, Contradições e riscos, Questões em aberto, Evidências consultadas.
```

</details>

## Como funciona

**Arquitetura: como o sistema é organizado.** As skills carregam em camadas, então o agente só lê o que a etapa atual precisa.

<p align="center"><img src="assets/architecture.svg" alt="Arquitetura: as solicitações chegam ao runtime do agente; sete skills independentes, com a engineering-os como coordenadora opcional de seis especialidades; carregamento progressivo; entregáveis; Skill Workshop opcional" width="100%"></p>

**Fluxo de execução: como o agente trabalha.** As etapas são usadas conforme a necessidade. Tarefas simples vão direto para a skill adequada e uma verificação focada.

<p align="center"><img src="assets/workflow.svg" alt="Fluxo de execução: Understand, Decide, Execute, Verify, Deliver, com retornos e feedback opcional" width="100%"></p>

Peça à engineering-os para “compreender este projeto”, “propor um diff de AGENTS.md com base na arquitetura” ou “auditar instruções desatualizadas e riscos de segurança”. Consulte [Project Context Engineering](skills/engineering-os/references/project-context.md) e a [verificação local opcional](docs/installation.md#optional-local-context-audit).

Extras opcionais: um template compartilhado de [AGENTS.md](templates/AGENTS.md), três agentes especializados para [Claude Code](adapters/claude/README.md) e [Codex](adapters/codex/README.md), e um [Harness](docs/harness.md) experimental, congelado na versão 1.1.1.

## Ciclo de vida das skills

**Como as skills evoluem.** Uma skill só muda com evidência, e só depois da aprovação de uma pessoa.

<p align="center"><img src="assets/lifecycle.svg" alt="Ciclo de vida das skills: Build, Run, Measure, Evaluate, Improve" width="100%"></p>

## Skill Workshop

Um kit de manutenção opcional para quem contribui. Ele nunca é instalado com as skills, nada nele roda automaticamente e nenhum dado é enviado para fora.

```bash
python3 scripts/skill_workshop.py new --skill git-quality --agent "Codex" --title "git log falha em repositório vazio"
python3 scripts/skill_workshop.py check                                                 # campos, etapas do fluxo, dados sensíveis
python3 examples/evaluation/run_eval.py prepare se-boundary-bug C /tmp/ws-c             # A · B · C · D (ablation)
python3 examples/evaluation/run_eval.py check se-boundary-bug /tmp/ws-c --variant C --record results.jsonl
python3 examples/evaluation/run_eval.py compare results.jsonl
```

Contratos, papercuts, avaliações de trajetória e exemplos completos estão no [guia do Skill Workshop](workshop/README.md).

## Compatibilidade

| Host | Situação |
| --- | --- |
| Claude Code | Instalação e descoberta das skills verificadas; agentes do projeto verificados em execuções reais |
| Codex CLI | Instalação e descoberta das skills verificadas; papéis dos agentes testados estruturalmente |
| Outros hosts de Agent Skills | Devem funcionar (pastas `SKILL.md` simples), mas não foram verificados |

A instalação pelo CLI `skills` foi testada no Linux. A CI roda os testes no Linux, no Windows e no macOS. Detalhes e limites estão em [compatibilidade](docs/compatibility.md). Nenhuma melhora de comportamento é afirmada sem uma avaliação comparável.

## Contribuição

Melhorias pequenas e baseadas em evidência são bem-vindas. Leia o [CONTRIBUTING](CONTRIBUTING.md), comece por um papercut e inclua uma reprodução. [Relate um problema ou envie feedback.](https://github.com/dheimemocelin/skill/issues/new/choose)

<br>

<div align="center"><sub><a href="LICENSE">Licença MIT</a> · As referências técnicas e os créditos estão em <a href="SOURCES.md">SOURCES.md</a> · <a href="docs/history/README.md">Histórico do projeto</a></sub></div>
