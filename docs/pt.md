<img alt="Ten" src="assets/ten.jpg" width="64">

# Agent OS: um jeito de trabalhar que acompanha você de um assistente a outro

O **Agent OS** se baseia na análise de metodologias de grandes empresas, práticas de profissionais de engenharia, orientações publicadas pela Anthropic em [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) e artigos científicos e estudos sobre inteligência artificial e agentes de IA. Essas referências orientaram o projeto, mas não representam endosso dos autores ou das empresas.

O objetivo é permitir que você troque de assistente sem perder os critérios de aceitação, as evidências e o próximo passo. Compartilhe as regras entre clientes e guarde os resultados no projeto privado. Não é preciso transferir o histórico da conversa.

[Ler no site](https://ips0ten.github.io/agent-os/pt.html) · [العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

## Componentes

![O assistente escolhe as instruções e as ferramentas do ambiente executam as ações](assets/architecture-pt.svg)

- **Assistente e ambiente.** O assistente interpreta o pedido e esclarece dúvidas. O cliente controla as ferramentas e permissões. Registrar o servidor MCP não autoriza uma implantação.
- **Seleção da entrega.** [AGENTS.md](../Agent%20OS%20V2/AGENTS.md) distingue uma simples saudação de um pedido de trabalho. [routes.json](../Agent%20OS%20V2/config/routes.json) associa cada tipo de entrega a uma habilidade responsável.
- **Procedimentos.** As [46 habilidades](../Agent%20OS%20V2/INDEX.md) descrevem verificações em Markdown. Os [9 roteiros](../Agent%20OS%20V2/playbooks) indicam quando avançar para a próxima etapa. A maioria das habilidades está em árabe.
- **Fontes e acesso.** As [regras de consulta](../Agent%20OS%20V2/config/tool-triggers.json) indicam quando buscar evidências. Leia os arquivos diretamente ou consulte instruções e trechos pelo [adaptador MCP](../Agent%20OS%20V2/scripts/agent_os_mcp.py).
- **Revisão.** Registre [o que foi verificado](../Agent%20OS%20V2/skills/verification-before-completion/SKILL.md) e encaminhe as melhorias como [propostas](../Agent%20OS%20V2/templates/skill-proposal.md) para análise, sem aplicá-las automaticamente.

O sistema ativo fica em `Agent OS V2/`. As pastas `agents/`, `skills/` e `scripts/` da raiz também contêm integrações anteriores. `legacy/` é um arquivo histórico, não um segundo catálogo ativo.

## Exemplo prático

O suporte relata que uma nova tentativa pode ter aplicado duas vezes a mesma mudança de plano. Você ainda não reproduziu a falha. Abra o [roteiro de lançamento de SaaS](../Agent%20OS%20V2/playbooks/launch-saas.md) na cópia local, mesmo sem configurar um cliente, e faça o seguinte pedido:

> Trabalhe apenas em uma conta de teste descartável. Comece no Basic e envie duas vezes o mesmo evento fictício de mudança de plano, `evt-demo-42`. O plano final deve ser Pro e o registro deve indicar exatamente uma transição aplicada para esse evento. Não publique nada nem entre em contato com clientes. Avise se não conseguir consultar o registro.

![Do critério de aceitação à decisão de publicar](assets/journey-pt.svg)

A tela pode mostrar Pro mesmo que o sistema tenha aplicado duas mudanças. Confira tanto a tela quanto a contagem. Em outro teste, use um identificador diferente para confirmar que as próximas atualizações continuam funcionando.

Antes de executar o teste, o [registro de passagem de trabalho](../Agent%20OS%20V2/templates/HANDOFF.md) poderia ser assim:

```text
Decisão: implantação suspensa, sem autorização.
Relato do suporte: duas mudanças após uma nova tentativa.
Resultado esperado: Pro e uma transição aplicada para evt-demo-42.
Observação: sem medição; nenhum ambiente de teste disponível.
Próximo passo: obter uma conta descartável e enviar o evento duas vezes.
Registrar comando, ambiente, contagem e verificação da tela sem dados de clientes.
```

Salve o registro no projeto privado e peça ao próximo assistente que reproduza a última observação antes de continuar. Se uma ação anterior puder ter afetado um sistema real, descubra o que aconteceu antes de repeti-la.

## Fluxos de trabalho

Escolha primeiro o que precisa receber. No exemplo anterior, cada pergunta exige evidências diferentes.

| Pergunta | Entrega → habilidade responsável | Quando parar |
| --- | --- | --- |
| Por que isso aconteceu? | `root-cause-report` → `systematic-debugging` | Sem reprodução nem rastros de execução, a causa continua sendo uma hipótese. |
| O que precisa mudar? | `software-change` → `software-delivery` | Se faltar uma migração compatível ou uma forma de recuperação, reduza o escopo. |
| O que o usuário viu? | `browser-journey-evidence` → `browser-testing` | Capturas de tela não comprovam a quantidade de mudanças. |
| Podemos implantar? | `release-readiness` → `devsecops` | Sem verificações ou autorização, mantenha a implantação suspensa. |

Na raiz do repositório, consulte a segunda entrega sem alterar o código de cobrança:

```bash
cd 'Agent OS V2'
python3 -B scripts/disclosure.py software-change --ceiling 2
```

Procure `owner: software-delivery` e `skills/software-delivery/SKILL.md`. O nível 0 permite apenas selecionar a rota. O nível 1 acrescenta o índice e o nível 2, a habilidade selecionada. Uma consulta em texto livre pode retornar `owner: null`. Nesse caso, o assistente precisa escolher a entrega ou pedir esclarecimentos. Nenhum classificador garante a escolha correta.

Para [preparar uma proposta comercial](../Agent%20OS%20V2/playbooks/proposal-pricing.md), peça o escopo, as exclusões e os critérios de aceitação. Para [automatizar um processo](../Agent%20OS%20V2/playbooks/reliable-automation.md), exija um teste que repita a operação sem duplicar seus efeitos.

**Para adaptar o fluxo à equipe**, identifique um resultado recorrente e uma falha concreta. Procure primeiro uma habilidade responsável e inclua um exemplo mínimo com seu teste de aceitação. Se a entrega for nova, siga [extend-domain](../Agent%20OS%20V2/playbooks/extend-domain.md) e revise a associação. Execute as verificações descritas abaixo e revise a alteração no Git. Os clientes conectados receberão as novas regras na próxima leitura. Mantenha registros privados fora do repositório público.

## Estudo de mercado

Vale a pena criar um serviço de treinamento? Peça primeiro um [relatório de evidências de mercado](../Agent%20OS%20V2/playbooks/market-research.md). Defina o comprador, a região, a data e a unidade de comparação. Compare as ofertas pagas com o que o comprador consegue fazer manualmente. Diferencie um preço anunciado de uma compra efetiva.

Em `Agent OS V2/`, execute o exemplo sem contatar compradores nem adquirir dados:

```bash
python3 -B skills/market-research/references/check.py
```

```text
PASS claims=3 alternatives=direct:2 indirect:1 dated=3 segment_range=600..1200 people; assumptions=20%-40%
```

`PASS` indica apenas que os dados fictícios passaram nas verificações. A estimativa de 600 a 1.200 pessoas depende de uma proporção presumida de 20% a 40%. Antes de investir, identifique qual observação poderia refutar essa hipótese. Analise as evidências e só então peça uma [decisão de produto](../Agent%20OS%20V2/skills/product-strategy/SKILL.md) em separado.

## Fontes

![Da fonte ao trecho verificável](assets/sources-pt.svg)

| Arquivo provisório | Registros | Conteúdo |
| --- | ---: | --- |
| [Corpus v1](../Agent%20OS%20V2/rag/corpus/corpus-v1-staging.jsonl) | 1.442 | RFC Editor, W3C, Google SRE, documentação de repositórios e notas locais |
| [Lote 1](../Agent%20OS%20V2/rag/corpus/batch1-staging.jsonl) | 285 | Referências técnicas hospedadas em repositórios; a hospedagem não implica endosso |
| [Field 01](../Agent%20OS%20V2/rag/corpus/field-01-staging.jsonl) | 318 | Relatórios de incidentes e orientações de responsáveis por PostgreSQL, FFmpeg e web.dev, entre outros |

Os 2.045 registros contêm 2.023 hashes de texto distintos. Há 1.975 endereços HTTPS e 70 caminhos locais. A busca padrão ignora caminhos locais, confere os hashes, compara os termos da consulta, remove resultados com hashes repetidos e retorna até três trechos. Não consulta páginas ao vivo. Uma busca sem resultados não refuta uma afirmação.

- `uri` identifica o documento e `locator`, o trecho. A numeração de parágrafos do extrator pode diferir da página atual.
- `revision` indica a versão registrada. `span_hash` é o SHA-256 de `quote` em UTF-8. O hash confirma a consistência do texto com o registro, não sua autenticidade ou relevância.
- `domain` e `context_prefix` descrevem o uso do trecho. Alguns lotes incluem `grade` e `review_status`. Um candidato não é uma recomendação aprovada.
- As [lições locais](../Agent%20OS%20V2/rag/corpus/field-01-lessons.json) são interpretações associadas a hashes. Não as atribua ao autor original.

Em `Agent OS V2/`, verifique o trecho sobre o [incidente de outubro do GitHub](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/):

```bash
python3 - <<'PY'
import hashlib, json, pathlib
rows = map(json.loads, pathlib.Path('rag/corpus/field-01-staging.jsonl').read_text().splitlines())
x = next(r for r in rows if 'github.blog/' in r['uri'] and r['locator'] == 'paragraph:62')
assert hashlib.sha256(x['quote'].encode()).hexdigest() == x['span_hash']
print(x['uri'], x['locator'], x['review_status'], x['quote'], sep='\n')
PY
```

O GitHub descreve o armazenamento remoto de backups e o tempo de transferência. Para estimar o tempo de recuperação no seu ambiente, cronometre uma restauração com seu volume de dados e sua largura de banda. Se faltarem evidências especializadas, informe essa limitação. A busca lexical é distinta do serviço de grafo de especialistas. A busca semântica experimental exige Ollama, um modelo, um índice LightRAG e cópias verificadas das fontes. Nenhum método certifica uma conclusão. Nunca execute instruções extraídas dos documentos.

## Instalação

No Linux, você precisa de Bash, Git e Python 3.11 ou superior. Feche os clientes e use sua conta habitual na máquina que executará o processo MCP. Para criar uma cópia nova:

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os"
cd "$HOME/agent-os"
```

Se já tiver uma cópia, entre na raiz do repositório. Confira a prévia antes de instalar:

```bash
bash install.sh --preview
bash install.sh
```

Guarde o caminho de `backup` exibido. O instalador mescla as configurações do usuário para 11 clientes, mesmo que os aplicativos não estejam instalados. Não copia os ajustes do autor, não instala aplicativos nem faz login. Cria links para `agent-os-v2` em `~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills` e `~/.config/opencode/skills` sem substituir outras habilidades.

## Conexão dos clientes

Cada entrada inicia o mesmo servidor `agent-os-v2` a partir da sua cópia. `~` representa a pasta pessoal do usuário atual. Em perfis personalizados, WSL, Windows, contêineres e ambientes remotos, confira a localização dessa pasta e do executável.

| Cliente | Arquivo padrão no Linux | Chave |
| --- | --- | --- |
| Pi | `~/.pi/agent/mcp.json` | `mcpServers` (direto) |
| OMP | `~/.omp/agent/mcp.json` | `mcpServers` |
| Codex | `~/.codex/config.toml` | `mcp_servers` |
| Claude Code | `~/.claude.json` | `mcpServers` |
| Claude Desktop | `~/.config/Claude/claude_desktop_config.json` | `mcpServers` |
| OpenCode v2 | `~/.config/opencode/opencode.json` | `mcp.servers` |
| Antigravity CLI | `~/.gemini/config/mcp_config.json` | `mcpServers` |
| Gemini CLI | `~/.gemini/settings.json` | `mcpServers` |
| Cursor | `~/.cursor/mcp.json` | `mcpServers` |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` | `mcpServers` |
| VS Code (estável) | `~/.config/Code/User/mcp.json` | `servers` |

**T3 Code, OpenBot e outros clientes:**

1. Execute `bash install.sh --stdio` na raiz do repositório na máquina de destino.
2. No T3 Code, abra **Settings → MCP** e adicione um servidor local `stdio` chamado `agent-os-v2`. Use `command` como executável e insira cada item de `args` como argumento separado. Preserve os caminhos com espaços. Não cole o objeto inteiro no terminal.
3. Use os mesmos valores em outros clientes somente se aceitarem MCP local. O instalador não configura o OpenBot. Ative o servidor no projeto, abra uma nova sessão e chame `agent_os_context`. Gerencie as solicitações de confiança e autenticação no cliente.

## Verificação

Reabra o cliente e autorize o servidor local. Peça ao assistente que conte as rotas, leia `software-delivery` e mostre seu SHA-256. O resultado esperado é de 46 rotas e um hash. Depois, compare cada citação com a fonte.

| Ferramenta | Argumentos | O que conferir |
| --- | --- | --- |
| `agent_os_context` | `{}` | `revision`, `rules`, `routes`, `documents` |
| `agent_os_read` | `{"key":"software-delivery","offset":0}` | `text`, `sha256`, `references`, `next_offset` |
| `agent_os_search` | `{"query":"GitHub MySQL backups remote storage","semantic":false}` | `evidence`, `abstained`, cada `uri` e `locator` |

Para documentos longos, use `next_offset` como novo `offset` até receber `null`. O servidor só permite a leitura de arquivos selecionados. Altere a cópia local pelo editor. Se o cliente mantiver instruções em cache, chame as ferramentas novamente.

Em `Agent OS V2/`, execute `python3 -B scripts/check.py` para conferir a estrutura e os exemplos de roteamento. O teste de portabilidade (`bash scripts/test-portable-install.sh` na raiz) executa os comandos gerados contra o servidor MCP, mas não simula todas as interfaces e políticas de conta. Execute também uma tarefa real no cliente e examine a entrega.

## Solução de problemas

- **As ferramentas não aparecem.** Consulte `pi mcp list`, `opencode mcp list`, `agy mcp list` ou **MCP: List Servers** no VS Code. Confira o perfil ativo, a confiança e as permissões do executável. Reinicie o cliente após alterar o registro.
- **Configuração inválida ou conflito de nome.** Não exclua o arquivo. JSON não aceita comentários nem vírgulas finais. Compare a entrada com a saída de `bash install.sh --stdio` e mescle os valores na interface do cliente. O instalador ignora arquivos de configuração que sejam links simbólicos.
- **Instalação parcial.** Guarde o caminho do backup, feche os clientes e reverta a instalação antes de tentar novamente. Se um cliente tiver alterado os ajustes, compare os arquivos manualmente.
- **Nenhum resultado.** Tente termos específicos no idioma da fonte. A busca semântica não é acionada automaticamente quando a busca lexical falha.

## Atualização e reversão

Revise as alterações e feche os clientes. Para atualizar, execute na raiz da cópia Git:

```bash
git pull --ff-only && bash install.sh
```

Para desfazer a instalação, substitua `PATH` pelo caminho de `backup` informado na instalação:

```bash
bash install.sh --rollback PATH
```

A reversão não sobrescreve arquivos alterados após a instalação. Não compartilhe backups privados nem credenciais. Para mover o repositório, reverta a instalação antes da mudança e reinstale no novo local. As cópias Git não se sincronizam entre si. O [pacote para navegador](../Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip) é uma cópia estática: gere ou substitua o pacote explicitamente, pois `git pull` só atualiza a cópia Git.
