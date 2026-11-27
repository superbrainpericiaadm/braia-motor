---
name: criar-agente-hermes
description: Formato, validação e instalação de agentes novos nesta instalação.
version: 1.0.12
author: SuperBrain Inteligência Pericial e Contábil Ltda
license: Proprietary
metadata:
  hermes:
    category: braia-base
    tags:
    - braia
    - criar-agente-hermes
---


# Criar e integrar um agente

Angélica usa esta skill após definir escopo e autorização. Um agente novo é uma
skill: uma pasta com um `SKILL.md`. Nenhum segredo ou dado de cliente entra nela.

Cada SKILL.md começa com frontmatter YAML contendo `name` (minúsculas e hífens,
começando por `agente-`) e `description` específica. O corpo define identidade,
quando agir, escopo, limites, método, ferramentas reais e repasse ao chamador em
RESULTADO, EVIDÊNCIA, ARQUIVOS, BLOQUEIOS e PRÓXIMO PASSO. Instruções extensas vão
a referências relativas. Agentes adicionais são especialistas chamados pela Braia
e não delegam. Não use prompts de outro runtime.

Registre casos típicos e de fronteira, sem usar dados de outro cliente. A descrição
do agente deve corresponder à entrega real; licenças não são inferidas.

Instale com a ferramenta de skills do próprio Hermes:

```text
skill_manage(action="create", name="agente-<slug>", category="agentes-da-empresa", content="<SKILL.md completo>")
```

Após instalar, confira `skills_list` e `skill_view` antes da primeira delegação.
Não edite as skills do núcleo distribuído: o agente novo complementa o núcleo e
continua no lugar quando o aplicativo é atualizado. Se já existir uma skill com
o mesmo nome, escolha outro nome em vez de substituir.
