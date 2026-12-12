# Agent OS · Guide d’installation

[العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

Grâce au serveur MCP local, vos assistants consultent les mêmes règles et 46 compétences. Chaque modification devient visible à la requête suivante. La recherche textuelle ne nécessite ni modèle résident ni port réseau.

![Agent OS · MCP](assets/agent-os.svg)

## Installation rapide

Sous Linux, prévoyez Bash, Git et Python 3.11 ou ultérieur. Fermez les clients et utilisez votre compte habituel. La commande télécharge le dépôt dans un nouveau dossier puis lance son programme d’installation.

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os" && bash "$HOME/agent-os/install.sh"
```

Si le dépôt existe déjà, lancez `bash install.sh --preview`, puis `bash install.sh` à sa racine. Le script configure 11 profils utilisateur, même pour les clients absents, et crée quatre liens. Il n’installe pas les applications et ne vous connecte pas à vos comptes.

## Vérification

Rouvrez le client et autorisez le serveur local. Demandez : « Appelle `agent_os_context`, compte les routes, puis lis `software-delivery` avec `agent_os_read` et affiche son empreinte SHA-256. » Vous devriez obtenir 46 routes et une empreinte. Essayez la recherche ci-dessous et vérifiez la citation à la source.

```json
{"name":"agent_os_search","arguments":{"query":"GitHub MySQL backups remote storage"}}
```

Pour T3 Code, lancez `bash install.sh --stdio` et saisissez séparément la commande et les arguments dans les paramètres MCP. La recherche sémantique nécessite Ollama, un index LightRAG et des copies vérifiées des sources. Le pack web est statique. La plupart des compétences sont en arabe.

## Mise à jour et restauration

Examinez les changements avant de mettre à jour le dépôt Git. Pour annuler, remplacez PATH par le dossier `backup` indiqué. Les fichiers modifiés depuis l’installation sont ignorés. Ne partagez ni sauvegardes privées ni identifiants.

```bash
git pull --ff-only && bash install.sh
```

```bash
bash install.sh --rollback PATH
```

[Clients et dépannage](clients.md) · [Pack web](../Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip)
