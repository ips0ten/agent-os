# Agent OS · Guia de instalação

[العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

O servidor MCP local permite que seus assistentes leiam as mesmas regras e 46 habilidades. As alterações aparecem na próxima consulta. A busca textual não requer um modelo residente nem uma porta de rede.

![Agent OS · MCP](assets/agent-os.svg)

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
