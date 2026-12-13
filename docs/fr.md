# Transformez une demande en un résultat vérifiable que votre équipe peut reprendre

[العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

**Agent OS** donne à vos assistants une méthode commune pour définir le livrable, en vérifier la qualité et transmettre le travail. Choisissez une des [46 compétences](../Agent%20OS%20V2/INDEX.md) pour un livrable ou un des [9 parcours](../Agent%20OS%20V2/playbooks) pour enchaîner plusieurs étapes.

## Quand l’utiliser ?

Demandez : « Une nouvelle tentative de paiement semble modifier deux fois l’abonnement. Prépare un test avec des données fictives et indique ce qui bloquerait la mise en production. Ne déploie rien. »

![Du critère d’acceptation à la décision de déploiement](assets/journey.svg)

Rejouez deux fois le même événement. Le journal ne doit contenir qu’un seul changement. L’affichage de la bonne formule ne suffit pas. Sans accès au journal, notez que le résultat reste à vérifier dans la [fiche de transmission](../Agent%20OS%20V2/templates/HANDOFF.md). Donnez cette fiche au prochain assistant, sans partager vos conversations privées.

| Besoin | Livrable attendu |
| --- | --- |
| [Étudier un marché](../Agent%20OS%20V2/playbooks/market-research.md) | Sources comparables et éléments qui contredisent l’hypothèse |
| [Chiffrer une mission](../Agent%20OS%20V2/playbooks/proposal-pricing.md) | Périmètre, exclusions et critères de réception |
| [Automatiser un processus](../Agent%20OS%20V2/playbooks/reliable-automation.md) | Essai de reprise sans effet en double |

## Architecture et sources

Pour choisir des compétences existantes ou en créer de nouvelles, nous nous appuyons sur notre expérience de terrain, analysons les méthodes de travail des grandes entreprises et des ingénieurs et examinons des articles scientifiques et des études sur l’IA et les agents d’IA.

![L’assistant choisit les consignes, les outils de l’environnement exécutent les actions](assets/architecture.svg)

L’assistant identifie le livrable, consulte le catalogue et lit la compétence concernée. Les procédures sont rédigées en Markdown et les correspondances sont définies en JSON. L’environnement conserve les droits d’exécution. MCP donne accès aux fichiers sans autoriser un déploiement.

![De la source à l’extrait vérifiable](assets/sources.svg)

Les fichiers JSONL regroupent 2 045 entrées provisoires et 2 023 empreintes de texte distinctes, issues notamment de normes, de manuels et de rapports d’incident. Comparez `quote` avec `uri` et `locator`. L’empreinte vérifie le texte, pas la conclusion. Le [rapport de GitHub](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/) explique un retard précis, sans prédire votre délai de restauration. [Exemple détaillé en anglais](system.md).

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
