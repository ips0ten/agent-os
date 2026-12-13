# Transforme um pedido em um resultado que sua equipe possa verificar e retomar

[العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

**Agent OS** ajuda seus assistentes a definir a entrega, verificar o resultado e registrar o que falta. Escolha uma das [46 habilidades](../Agent%20OS%20V2/INDEX.md) para uma entrega específica ou um dos [9 roteiros](../Agent%20OS%20V2/playbooks) para combinar etapas.

## Quando vale a pena usar?

Peça: “Uma nova tentativa de pagamento parece alterar o plano duas vezes. Prepare um teste com dados fictícios e indique o que impediria a publicação. Não publique nada.”

![Do critério de aceitação à decisão de publicar](assets/journey.svg)

Envie o mesmo evento duas vezes. O registro deve mostrar apenas uma mudança de plano. Ver o plano correto na tela não basta. Se não houver acesso ao registro, marque o resultado como não verificado no [relatório de passagem de trabalho](../Agent%20OS%20V2/templates/HANDOFF.md). Compartilhe esse arquivo com o próximo assistente, sem transferir conversas privadas.

| Objetivo | Entrega esperada |
| --- | --- |
| [Pesquisar um mercado](../Agent%20OS%20V2/playbooks/market-research.md) | Fontes comparáveis e evidências contrárias à hipótese |
| [Preparar uma proposta](../Agent%20OS%20V2/playbooks/proposal-pricing.md) | Escopo, exclusões e critérios de aceitação |
| [Automatizar um processo](../Agent%20OS%20V2/playbooks/reliable-automation.md) | Teste de repetição sem duplicar efeitos |

## Arquitetura e fontes

Para selecionar habilidades existentes ou criar novas, recorremos à experiência prática, analisamos os métodos de trabalho de grandes empresas e de profissionais de engenharia e revisamos artigos científicos e estudos sobre IA e agentes de IA.

![O assistente escolhe as instruções e as ferramentas do ambiente executam as ações](assets/architecture.svg)

O assistente identifica a entrega, consulta o catálogo e lê a habilidade necessária. Markdown descreve procedimentos e JSON associa entregas a habilidades. As permissões continuam no ambiente de execução. O MCP permite consultar os arquivos, mas não autoriza uma publicação.

![Da fonte ao trecho verificável](assets/sources.svg)

Os arquivos JSONL contêm 2.045 registros provisórios com 2.023 hashes de texto distintos, incluindo normas, manuais e análises de incidentes. Confira `quote` em `uri` e `locator`. O hash verifica o texto, não a conclusão. O [relatório do GitHub](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/) explica um atraso específico, mas não prevê o tempo da sua restauração. [Exemplo completo em inglês](system.md).

## Instalação rápida

No Linux, use Bash, Git e Python 3.11 ou posterior. Feche os clientes e use sua conta normal. O comando baixa o repositório em uma pasta nova e executa o instalador.

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os" && bash "$HOME/agent-os/install.sh"
```

Se já baixou o projeto, execute `bash install.sh --preview` e depois `bash install.sh` na raiz. O instalador configura 11 perfis de usuário, inclusive para clientes ausentes, e cria quatro links simbólicos. Ele não instala os aplicativos nem acessa suas contas.

## Verificação

Reabra o cliente e autorize o servidor local. Peça: “Chame `agent_os_context`, conte as rotas e leia `software-delivery` com `agent_os_read`. Mostre o SHA-256.” Espere 46 rotas e um hash. Teste a consulta abaixo e confira a citação na fonte.

```json
{"name":"agent_os_search","arguments":{"query":"GitHub MySQL backups remote storage"}}
```

Para o T3 Code, execute `bash install.sh --stdio` e insira o comando e os argumentos separadamente nas configurações MCP. A busca semântica requer Ollama, índice LightRAG e cópias verificadas das fontes. O pacote para navegador é estático. A maioria das habilidades está em árabe.

## Atualização e reversão

Revise as mudanças antes de atualizar a cópia Git. Para desfazer a instalação, substitua PATH pelo diretório `backup` exibido. Arquivos alterados após a instalação são ignorados. Não compartilhe backups privados nem credenciais.

```bash
git pull --ff-only && bash install.sh
```

```bash
bash install.sh --rollback PATH
```

[Clientes e diagnóstico](clients.md) · [Pacote para navegador](../Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip)
