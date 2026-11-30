# Engineering OS

[English](README.md) | Português

Sete skills modulares para engenharia de software, IA/MCP, dados, UI/UX, entrega em campo e Git. Descreva o problema naturalmente; o agente deve investigar, implementar e apresentar evidências. Os três agentes especializados e o Harness local são opcionais.

## Instalação individual

Clone a versão estável com `git clone --branch v2.0.1 --depth 1 https://github.com/dheimemocelin/skill.git engineering-os` e execute `cd engineering-os`. A partir desse checkout, copie uma skill para seu projeto com um comando:

```bash
python3 -c "from shutil import copytree; copytree('skills/software-engineering', '../my-project/.agents/skills/software-engineering')"
```

Substitua `../my-project` pelo caminho do projeto. O comando recusa sobrescrever um destino existente. Codex usa `.agents/skills/`; Claude Code usa `.claude/skills/`. No Windows, use `python` se esse for seu executável Python 3.11+. Isso é uma cópia local segura, não um instalador de download/bootstrap em um comando.

Copie a pasta inteira, incluindo referências. Comece com `software-engineering` e, se necessário, `git-quality`. Mescle as orientações de [AGENTS.md](templates/AGENTS.md) ou [CLAUDE.md](templates/CLAUDE.md), preservando personalizações. Não substitua arquivos existentes nem instale em pastas globais automaticamente. Reabra a sessão quando o ambiente exigir nova descoberta.

[Instalação completa, agentes opcionais, atualização por staging e rollback](docs/installation.md).

## Escolha pelo problema

| Skill | Exemplo de pedido |
| --- | --- |
| [Software Engineering](skills/software-engineering/SKILL.md) | “Investigue esse bug da API e crie um teste de regressão.” |
| [AI Engineering](skills/ai-engineering/SKILL.md) | “Avalie este agente com entradas adversariais e respostas sem fundamento.” |
| [Data Engineering](skills/data-engineering/SKILL.md) | “Descubra por que o join duplica o faturamento e reconcilie o total.” |
| [FDE Delivery](skills/fde-delivery/SKILL.md) | “Transforme este processo manual em um piloto seguro e mensurável.” |
| [UI/UX Design](skills/ui-ux-design/SKILL.md) | “Melhore tipografia, layout móvel e recuperação de erros deste formulário.” |
| [Git Quality](skills/git-quality/SKILL.md) | “Revise apenas o diff staged, preservando minhas alterações locais.” |
| [Engineering OS](skills/engineering-os/SKILL.md) | “Planeje esta funcionalidade entre dados, API e interface.” |

Não é necessário memorizar nomes de skills. O ambiente faz a seleção; a qualidade dessa seleção precisa de avaliação comportamental.

## Práticas de trabalho

**BUILD:** entender domínio e código existente, definir critérios observáveis e implementar a menor mudança compatível.

**REVIEW:** verificar comportamento, segurança e contratos; quando houver interface, validar identidade visual, tipografia, responsividade, acessibilidade e interação com renderização real disponível.

**DELIVER:** informar resultado, verificações executadas e limitações. Nunca inventar testes, economia de tokens ou aprovação visual.

A disciplina de engenharia inspirada em Matt Pocock e a qualidade visual inspirada no Impeccable são preservadas. Use a stack do projeto; TypeScript não é imposto a Python ou outras linguagens.

## Compatibilidade comprovada e limites

- **Codex CLI:** há execuções reais e evidências de descoberta para versões e commits registrados. Os adaptadores também têm testes estruturais. Evidências históricas não validam automaticamente instruções posteriores.
- **Claude Code:** há descoberta/ativação real e revisão somente leitura. A implementação foi bloqueada por permissões no ambiente registrado; não há paridade completa comprovada.
- **T3 Code:** integração ponta a ponta experimental. Trabalhar neste repositório por esse ambiente não equivale a um benchmark independente de instalação, despacho e execução. Use o adaptador do provedor real e respeite as diferenças de ferramentas e permissões.

A falta de navegador ou de permissão em um ambiente não é uma limitação geral do Engineering OS. Registre a verificação pendente. Não há economia geral de tokens demonstrada.

## Testar e contribuir

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
```

Os testes básicos não fazem chamadas pagas. Localmente, as verificações JSON Schema usam `jsonschema` quando disponível e são puladas sem ele. A CI instala o pacote e falha se qualquer teste for pulado. Avaliações reais exigem CLI autenticado, autorização de consumo e limites apropriados.

- [Como contribuir](CONTRIBUTING.md) e [reportar segurança](SECURITY.md).
- [Benchmarks reproduzíveis](docs/benchmarks.md) e [mapa de capacidades](docs/behavioral-capability-map.md).
- [Auditoria de adoção open source](docs/open-source-readiness.md).
- [Política de versões e releases](docs/releases.md), [CHANGELOG](CHANGELOG.md), [licença MIT](LICENSE) e [fontes](SOURCES.md).
- [Harness opcional](docs/harness.md) e [evidências da avaliação](docs/harness-evolution-evaluation.md).

Não há merge, deploy ou publicação automática. Instale a tag publicada v2.0.1.

[Quickstart examples](docs/quickstart.md) · [Release 2.0.1](docs/release-2.0.1.md) · [User feedback](https://github.com/dheimemocelin/skill/issues/new/choose)
