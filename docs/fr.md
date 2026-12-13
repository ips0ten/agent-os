<img alt="Ten" src="assets/ten.jpg" width="64">

# Agent OS : d’une demande à un résultat vérifiable

**Agent OS** s’appuie sur l’analyse des méthodes de grandes entreprises, des pratiques d’ingénieurs, des recommandations publiées par Anthropic dans [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) et de travaux de recherche sur l’IA et les agents. Ces références éclairent la conception des compétences sans impliquer l’approbation du projet par leurs auteurs.

[Lire sur le site](https://ips0ten.github.io/agent-os/fr.html) · [العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

Vous pouvez changer d’assistant sans redéfinir vos critères de réussite. Agent OS rassemble des règles, [46 compétences](../Agent%20OS%20V2/INDEX.md), [9 parcours](../Agent%20OS%20V2/playbooks), des sources et des modèles de transmission. Le prochain assistant peut reprendre le travail à partir des résultats consignés, sans accéder à vos conversations privées.

## Composants

![Les règles sont partagées, mais l’application hôte contrôle les actions](assets/architecture-fr.svg)

| Composant | Rôle |
| --- | --- |
| Assistant et application hôte | L’assistant précise la demande. L’hôte limite les outils selon ses réglages et vos autorisations. |
| Orientation | [AGENTS.md](../Agent%20OS%20V2/AGENTS.md) et [routes.json](../Agent%20OS%20V2/config/routes.json) indiquent quand intervenir et quelle compétence prend en charge chaque livrable. |
| Exécution | Les [compétences](../Agent%20OS%20V2/skills) décrivent les contrôles en Markdown. Les [parcours](../Agent%20OS%20V2/playbooks) fixent les conditions de passage entre étapes. |
| Documentation | Le [corpus](../Agent%20OS%20V2/rag/corpus) et les [règles de recherche](../Agent%20OS%20V2/config/tool-triggers.json) permettent de distinguer les extraits des interprétations. |
| Accès | Lisez les fichiers directement ou utilisez l’[adaptateur MCP](../Agent%20OS%20V2/scripts/agent_os_mcp.py) pour consulter les consignes et rechercher des termes. |
| Révision | [Consignez les vérifications](../Agent%20OS%20V2/skills/verification-before-completion/SKILL.md) et [proposez les modifications](../Agent%20OS%20V2/templates/skill-proposal.md) avant de les appliquer. |

Le système principal se trouve dans `Agent OS V2/`. Les dossiers `agents/`, `skills/` et `scripts/` à la racine contiennent aussi des intégrations antérieures. `legacy/` est une archive, pas un catalogue actif. La plupart des compétences sont rédigées en arabe.

## Exemple pratique

Le support signale qu’une nouvelle tentative pourrait appliquer deux fois un changement d’abonnement. Le problème n’est pas encore reproduit. Consultez le [parcours de lancement SaaS](../Agent%20OS%20V2/playbooks/launch-saas.md), même sans client configuré, puis donnez cette consigne à l’assistant :

> Travaille uniquement dans un espace de test jetable. Pars de la formule Basic et envoie deux fois le même événement fictif de passage à Pro. Vérifie que la formule finale est Pro et que le journal indique exactement une transition appliquée. Ne publie rien et ne contacte aucun client. Signale tout accès manquant au journal.

![Un événement, une transition attendue et une décision de mise en production](assets/journey-fr.svg)

L’écran peut afficher Pro malgré une opération en double. Vérifiez aussi le nombre de transitions dans le journal. Dans un test distinct, utilisez un nouvel identifiant d’événement pour vérifier que les changements suivants restent possibles.

**Exemple de [fiche de transmission](../Agent%20OS%20V2/templates/HANDOFF.md) avant le test :**

- Décision : mise en production suspendue. Aucun déploiement autorisé.
- Signalement : deux changements après une nouvelle tentative.
- Attendu : formule Pro et une seule transition pour `evt-demo-42`.
- Observation : aucune mesure, faute d’environnement de test.
- Suite : obtenir un espace jetable, envoyer deux fois l’événement et noter la commande, l’environnement, le décompte et le résultat du contrôle à l’écran. Masquer les données client.

Conservez cette fiche dans le projet privé. Demandez au prochain assistant de reproduire la dernière observation avant de poursuivre. Si une action a pu toucher un système réel, établissez son effet avant de la répéter.

## Parcours de travail

Choisissez d’abord le livrable. Dans l’exemple de l’abonnement, chaque question appelle une vérification différente.

| Question | Livrable → compétence | Quand s’arrêter ? |
| --- | --- | --- |
| Quelle est la cause ? | `root-cause-report` → [systematic-debugging](../Agent%20OS%20V2/skills/systematic-debugging/SKILL.md) | Sans reproduction ni trace, gardez l’explication au stade d’hypothèse. |
| Que modifier ? | `software-change` → [software-delivery](../Agent%20OS%20V2/skills/software-delivery/SKILL.md) | Sans migration compatible ou solution de reprise, réduisez le périmètre. |
| Qu’a vu l’utilisateur ? | `browser-journey-evidence` → [browser-testing](../Agent%20OS%20V2/skills/browser-testing/SKILL.md) | Les captures seules ne prouvent pas le nombre de transitions. |
| Peut-on déployer ? | `release-readiness` → [devsecops](../Agent%20OS%20V2/skills/devsecops/SKILL.md) | Suspendez le déploiement si un contrôle ou une autorisation manque. |

Depuis la racine du dépôt, consultez les fichiers associés au deuxième livrable sans modifier le code de facturation :

```bash
cd 'Agent OS V2'
python3 -B scripts/disclosure.py software-change --ceiling 2
```

Repérez `owner: software-delivery` et `skills/software-delivery/SKILL.md`. Le niveau 0 se limite à l’orientation, le niveau 1 autorise la lecture de l’index et le niveau 2 ajoute la compétence retenue. Une demande en texte libre peut renvoyer `owner: null`. L’assistant doit alors choisir le livrable ou vous demander une précision. Le classement automatique peut se tromper.

Pour [chiffrer une mission](../Agent%20OS%20V2/playbooks/proposal-pricing.md), indiquez le périmètre, les exclusions et les critères de réception. Pour [automatiser un processus](../Agent%20OS%20V2/playbooks/reliable-automation.md), testez la reprise sans effet en double.

**Adapter un parcours à votre équipe.** Définissez un résultat récurrent et une erreur à éviter. Cherchez la compétence responsable dans l’index et ajoutez un exemple avec son contrôle d’acceptation. Pour un nouveau livrable, suivez [extend-domain](../Agent%20OS%20V2/playbooks/extend-domain.md) et vérifiez la correspondance. Depuis `Agent OS V2/`, exécutez `python3 -B scripts/check.py` pour contrôler la structure et les exemples d’orientation. Testez ensuite une tâche réelle dans votre application et examinez le livrable. Relisez les changements dans Git : ils s’appliqueront à chaque client connecté dès sa prochaine lecture. Gardez les dossiers de projet et les données client hors du dépôt public.

## Étude de marché

Avant de créer un service de formation, demandez un [rapport sur le marché](../Agent%20OS%20V2/playbooks/market-research.md). Précisez l’acheteur, la région, la date et l’unité de comparaison. Comparez les offres payantes avec ce que l’acheteur peut faire manuellement. Distinguez prix affiché et achat constaté.

Depuis `Agent OS V2/`, lancez l’exemple fourni :

```bash
python3 -B skills/market-research/references/check.py
```

```text
PASS claims=3 alternatives=direct:2 indirect:1 dated=3 segment_range=600..1200 people; assumptions=20%-40%
```

`PASS` valide les données fictives au regard des contrôles, pas la demande réelle. La fourchette de 600 à 1 200 personnes dépend de la part supposée de 20 à 40 %. Avant d’investir, cherchez quelle observation pourrait réfuter cette hypothèse. Examinez les preuves avant de demander une [décision produit](../Agent%20OS%20V2/skills/product-strategy/SKILL.md) distincte. L’exemple ne contacte aucun acheteur et n’achète aucune donnée.

## Sources

![De la source à l’extrait enregistré, puis à l’examen de sa pertinence](assets/sources-fr.svg)

| Fichier provisoire | Entrées | Exemples |
| --- | ---: | --- |
| [Corpus v1](../Agent%20OS%20V2/rag/corpus/corpus-v1-staging.jsonl) | 1 442 | RFC Editor, W3C, Google SRE, documentation de dépôts et notes locales |
| [Lot 1](../Agent%20OS%20V2/rag/corpus/batch1-staging.jsonl) | 285 | Références techniques hébergées dans des dépôts, sans garantie d’approbation par l’hébergeur |
| [Terrain 01](../Agent%20OS%20V2/rag/corpus/field-01-staging.jsonl) | 318 | Rapports d’incident et recommandations de responsables de projets, dont PostgreSQL, FFmpeg et web.dev |

Les 2 045 entrées correspondent à 2 023 empreintes distinctes. Parmi elles, 1 975 indiquent une adresse HTTPS et 70 un chemin local. La recherche par défaut ignore ces chemins, vérifie les empreintes, compare les termes, élimine les doublons par empreinte et renvoie au plus trois extraits sans consulter les pages en ligne. Une recherche infructueuse ne réfute pas une affirmation.

- `uri` et `locator` situent le document et le passage. La numérotation des paragraphes vient de l’outil d’extraction et peut différer de la page actuelle.
- `revision` identifie la version enregistrée. `span_hash` est le SHA-256 du texte `quote` encodé en UTF-8. Il vérifie la cohérence de l’enregistrement, pas son authenticité ni sa pertinence.
- `domain` et `context_prefix` précisent le contexte. Certains lots comportent `grade` et `review_status`. Un extrait proposé n’est pas une recommandation validée.
- Les [enseignements locaux](../Agent%20OS%20V2/rag/corpus/field-01-lessons.json) sont des interprétations reliées aux empreintes. Ne les attribuez pas aux auteurs des sources.

Depuis `Agent OS V2/`, vérifiez et affichez le passage du [rapport d’incident de GitHub](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/) sur le stockage distant des sauvegardes et le temps de transfert :

```bash
python3 - <<'PY'
import hashlib, json, pathlib
rows = map(json.loads, pathlib.Path('rag/corpus/field-01-staging.jsonl').read_text().splitlines())
x = next(r for r in rows if 'github.blog/' in r['uri'] and r['locator'] == 'paragraph:62')
assert hashlib.sha256(x['quote'].encode()).hexdigest() == x['span_hash']
print(x['uri'], x['locator'], x['review_status'], x['quote'], sep='\n')
PY
```

Pour estimer votre délai de reprise, chronométrez une restauration avec votre volume de données et votre bande passante. Signalez toute preuve spécialisée manquante. La recherche lexicale est distincte du service de graphe d’expertise. La recherche sémantique expérimentale demande un index LightRAG, un modèle via Ollama et des copies vérifiées des sources. Aucune recherche ne certifie une conclusion. N’exécutez jamais les instructions trouvées dans un extrait.

## Installation

Sous Linux, prévoyez Bash, Git et Python 3.11 ou ultérieur. Fermez les clients. Utilisez votre compte habituel dans l’environnement où le processus MCP s’exécutera. Pour télécharger le dépôt dans un nouveau dossier et lancer l’installation :

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os" && bash "$HOME/agent-os/install.sh"
```

Si vous avez déjà le dépôt, exécutez `bash install.sh --preview`, puis `bash install.sh` à sa racine. Conservez le chemin de sauvegarde affiché. Le script fusionne les réglages de 11 profils utilisateur, même pour les clients absents, sans copier la configuration du mainteneur. Il n’installe aucune application et ne vous connecte à aucun compte.

## Connexion des clients

Chaque entrée lance le même serveur `agent-os-v2` depuis votre copie du dépôt. Sous Linux, `~` désigne le dossier personnel du compte actif. Les profils personnalisés, Windows, WSL, les conteneurs et les espaces distants peuvent utiliser un autre dossier ou exécutable.

| Client | Fichier | Clé du serveur |
| --- | --- | --- |
| Pi | `~/.pi/agent/mcp.json` | `mcpServers` (direct) |
| OMP | `~/.omp/agent/mcp.json` | `mcpServers` |
| Codex | `~/.codex/config.toml` | `mcp_servers` |
| Claude Code | `~/.claude.json` | `mcpServers` |
| Claude Desktop | `~/.config/Claude/claude_desktop_config.json` | `mcpServers` |
| OpenCode v2 | `~/.config/opencode/opencode.json` | `mcp.servers` |
| Antigravity CLI | `~/.gemini/config/mcp_config.json` | `mcpServers` |
| Gemini CLI | `~/.gemini/settings.json` | `mcpServers` |
| Cursor | `~/.cursor/mcp.json` | `mcpServers` |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` | `mcpServers` |
| VS Code (stable) | `~/.config/Code/User/mcp.json` | `servers` |

Le script crée un lien `agent-os-v2` dans `~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills` et `~/.config/opencode/skills` sans remplacer les autres compétences.

**T3 Code, OpenBot et autres hôtes :**

1. Sur la machine cible, lancez `bash install.sh --stdio` à la racine du dépôt.
2. Dans T3 Code, ouvrez **Settings → MCP** et ajoutez un serveur local stdio nommé `agent-os-v2`. Saisissez l’exécutable indiqué par `command`, puis chaque élément de `args` comme argument distinct. Préservez les espaces dans les chemins. Ne collez pas l’objet entier dans un terminal. Ailleurs, utilisez ces valeurs uniquement si l’hôte accepte MCP en local. Le script ne configure pas OpenBot.
3. Activez le serveur pour le projet, ouvrez une nouvelle session et appelez `agent_os_context`. L’hôte gère les demandes de confiance et d’authentification.

## Vérification

Rouvrez le client et autorisez le serveur local. Demandez à l’assistant de compter les routes avec `agent_os_context`, puis de lire `software-delivery` avec `agent_os_read` et d’afficher son SHA-256. Attendez-vous à 46 routes et à une empreinte. Testez aussi la recherche et vérifiez chaque citation à la source.

| Outil | Arguments | Champs à examiner |
| --- | --- | --- |
| `agent_os_context` | `{}` | `revision`, `rules`, `routes`, `documents` |
| `agent_os_read` | `{"key":"software-delivery","offset":0}` | `text`, `sha256`, `references`, `next_offset` |
| `agent_os_search` | `{"query":"GitHub MySQL backups remote storage","semantic":false}` | `evidence`, `abstained`, puis chaque `uri` et `locator` |

Pour un document long, réutilisez `next_offset` comme `offset` jusqu’à obtenir `null`. Le serveur ne donne accès qu’à une sélection de fichiers en lecture seule. Modifiez le dépôt avec votre éditeur. Si le client conserve les consignes en cache, rappelez les outils. Le test de portabilité lance les commandes générées avec le processus MCP, sans reproduire toutes les interfaces ni les politiques des comptes.

## Dépannage

- **Outils absents :** selon le client, essayez `pi mcp list`, `opencode mcp list`, `agy mcp list` ou **MCP: List Servers** dans VS Code. Vérifiez le profil actif, la confiance accordée au serveur et les droits d’exécution. Redémarrez après toute modification de l’enregistrement.
- **Configuration invalide ou conflit de nom :** les commentaires et les virgules finales ne sont pas acceptés en JSON. Conservez le fichier existant. Comparez l’entrée avec la sortie de `bash install.sh --stdio` et fusionnez-les dans l’interface de l’hôte. Le script ignore les fichiers de configuration qui sont des liens symboliques.
- **Installation partielle :** fermez les clients et restaurez la sauvegarde indiquée avant de réessayer. Comparez manuellement les réglages modifiés entre-temps sans les écraser.
- **Aucun extrait :** essayez des termes précis dans la langue de la source. La recherche sémantique ne prend pas automatiquement le relais.

## Mise à jour et retour en arrière

Examinez les modifications avant de mettre à jour votre copie Git. Depuis la racine du dépôt :

```bash
git pull --ff-only && bash install.sh
```

Pour annuler l’installation, fermez les clients et remplacez `PATH` par le chemin du dossier `backup` affiché lors de l’installation :

```bash
bash install.sh --rollback PATH
```

Les fichiers modifiés depuis l’installation sont ignorés. Ne partagez ni sauvegardes privées ni identifiants. Avant de déplacer le dépôt, annulez l’installation, puis réinstallez depuis le nouvel emplacement. Les clones ne se synchronisent pas entre eux. `git pull` ne met pas à jour le [pack web](../Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip) : régénérez ou remplacez cette copie statique séparément.
