<img alt="Ten" src="assets/ten.jpg" width="64">

# Agent OS: una forma de trabajar que puedes llevar de un asistente a otro

**Agent OS** se basa en el análisis de metodologías de grandes empresas, prácticas de profesionales de la ingeniería, orientaciones publicadas por Anthropic en [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) y artículos científicos y estudios sobre inteligencia artificial y agentes de IA. Son referencias de diseño, no avales del proyecto.

El objetivo es que puedas cambiar de asistente sin perder los criterios de aceptación, las pruebas ni el siguiente paso. Comparte las reglas entre clientes y guarda los resultados en el proyecto privado. No necesitas transferir el historial de conversación.

[Leer en el sitio web](https://ips0ten.github.io/agent-os/es.html) · [العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

## Componentes

![El asistente selecciona instrucciones y emplea las herramientas del entorno](assets/architecture-es.svg)

- **Asistente y entorno.** El asistente interpreta la petición y aclara dudas. El cliente controla las herramientas y los permisos; registrar MCP no autoriza un despliegue.
- **Selección de la entrega.** [AGENTS.md](../Agent%20OS%20V2/AGENTS.md) distingue el saludo del trabajo. [routes.json](../Agent%20OS%20V2/config/routes.json) asigna una habilidad responsable a cada tipo de entrega.
- **Procedimientos.** Las [46 habilidades](../Agent%20OS%20V2/INDEX.md) describen comprobaciones en Markdown. Las [9 guías de trabajo](../Agent%20OS%20V2/playbooks) indican cuándo pasar de una etapa a otra. La mayoría de las habilidades están en árabe.
- **Fuentes y acceso.** Las [reglas de consulta](../Agent%20OS%20V2/config/tool-triggers.json) indican cuándo buscar pruebas. Puedes leer los archivos directamente o consultar instrucciones y fragmentos con el [adaptador MCP](../Agent%20OS%20V2/scripts/agent_os_mcp.py).
- **Revisión.** Registra [qué comprobaste](../Agent%20OS%20V2/skills/verification-before-completion/SKILL.md) y presenta las mejoras como [propuestas](../Agent%20OS%20V2/templates/skill-proposal.md) para revisión, sin aplicarlas automáticamente.

El sistema activo está en `Agent OS V2/`. Las carpetas `agents/`, `skills/` y `scripts/` de la raíz también contienen integraciones anteriores. `legacy/` es un archivo histórico, no otro catálogo activo.

## Ejemplo práctico

Soporte informa de un posible cambio de plan duplicado tras un reintento. Aún no has reproducido el fallo. Abre la [guía de lanzamiento de SaaS](../Agent%20OS%20V2/playbooks/launch-saas.md) en tu copia local, incluso sin configurar un cliente, y pide lo siguiente:

> Trabaja solo en una cuenta de prueba desechable. Empieza en Basic y entrega dos veces el mismo evento ficticio de mejora, `evt-demo-42`. El plan final debe ser Pro y el registro debe mostrar exactamente una transición aplicada para ese evento. No publiques nada ni contactes con clientes. Si no puedes consultar el registro, indícalo.

![Del criterio de aceptación a la decisión de publicar](assets/journey-es.svg)

La pantalla puede mostrar Pro aunque el sistema haya aplicado dos cambios. Comprueba tanto la pantalla como el recuento. En otra prueba, usa un identificador distinto para confirmar que las actualizaciones posteriores siguen funcionando.

Antes de ejecutar la prueba, el [informe de traspaso](../Agent%20OS%20V2/templates/HANDOFF.md) podría decir:

```text
Decisión: despliegue en pausa, sin autorización.
Informe de soporte: dos cambios tras un reintento.
Resultado esperado: Pro y una transición aplicada para evt-demo-42.
Observación: sin medir; no hay entorno de prueba disponible.
Siguiente paso: obtener una cuenta desechable y enviar el evento dos veces.
Registrar comando, entorno, recuento y comprobación visual sin datos de clientes.
```

Guárdalo en el proyecto privado. Pide al siguiente asistente que reproduzca la última observación antes de continuar. Si una acción anterior pudo afectar a un sistema real, averigua qué ocurrió antes de repetirla.

## Flujos de trabajo

Elige primero qué necesitas recibir. En el ejemplo anterior, cada pregunta exige pruebas distintas.

| Pregunta | Entrega → habilidad responsable | Cuándo detenerse |
| --- | --- | --- |
| ¿Por qué ocurrió? | `root-cause-report` → `systematic-debugging` | Sin reproducción ni trazas, la causa sigue siendo una hipótesis. |
| ¿Qué hay que cambiar? | `software-change` → `software-delivery` | Si falta una migración compatible o una vía de recuperación, reduce el alcance. |
| ¿Qué vio el usuario? | `browser-journey-evidence` → `browser-testing` | Las capturas no demuestran el número de cambios. |
| ¿Podemos desplegar? | `release-readiness` → `devsecops` | Sin comprobaciones o autorización, mantén la pausa. |

Desde la raíz, consulta la segunda entrega sin cambiar el código de facturación:

```bash
cd 'Agent OS V2'
python3 -B scripts/disclosure.py software-change --ceiling 2
```

Busca `owner: software-delivery` y `skills/software-delivery/SKILL.md`. El nivel 0 solo permite elegir la ruta; el 1 añade el índice y el 2, la habilidad seleccionada. Una consulta en texto libre puede devolver `owner: null`. El asistente debe elegir la entrega o pedir una aclaración. Ningún clasificador garantiza la elección correcta.

Para [preparar un presupuesto](../Agent%20OS%20V2/playbooks/proposal-pricing.md), pide alcance, exclusiones y criterios de aceptación. Para [automatizar un proceso](../Agent%20OS%20V2/playbooks/reliable-automation.md), exige una prueba de reintento sin efectos duplicados.

**Para adaptar el flujo a tu equipo**, identifica un resultado recurrente y un fallo concreto. Busca primero una habilidad responsable y añade un ejemplo mínimo con su prueba de aceptación. Si la entrega es nueva, sigue [extend-domain](../Agent%20OS%20V2/playbooks/extend-domain.md) y revisa la asignación. Ejecuta las comprobaciones descritas más abajo y revisa el cambio en Git. Los clientes conectados leerán las nuevas reglas en la siguiente consulta. Mantén los registros privados fuera del repositorio público.

## Estudio de mercado

¿Merece la pena crear un servicio de formación? Pide primero un [informe de mercado](../Agent%20OS%20V2/playbooks/market-research.md). Define comprador, región, fecha y unidad de comparación. Compara las ofertas de pago con la alternativa manual. Distingue entre un precio anunciado y una compra real.

Desde `Agent OS V2/`, ejecuta el ejemplo sin contactar con compradores ni adquirir datos:

```bash
python3 -B skills/market-research/references/check.py
```

```text
PASS claims=3 alternatives=direct:2 indirect:1 dated=3 segment_range=600..1200 people; assumptions=20%-40%
```

`PASS` solo confirma que los datos ficticios superan las comprobaciones. El intervalo de 600 a 1200 personas depende de una proporción supuesta del 20 % al 40 %. Antes de invertir, identifica qué observación refutaría ese supuesto. Revisa las pruebas y pide por separado una [decisión de producto](../Agent%20OS%20V2/skills/product-strategy/SKILL.md).

## Fuentes

![De la fuente original al fragmento verificable](assets/sources-es.svg)

| Archivo provisional | Registros | Contenido |
| --- | ---: | --- |
| [Corpus v1](../Agent%20OS%20V2/rag/corpus/corpus-v1-staging.jsonl) | 1442 | RFC Editor, W3C, Google SRE, documentación de repositorios y notas locales |
| [Lote 1](../Agent%20OS%20V2/rag/corpus/batch1-staging.jsonl) | 285 | Referencias técnicas alojadas en repositorios; el alojamiento no implica respaldo |
| [Field 01](../Agent%20OS%20V2/rag/corpus/field-01-staging.jsonl) | 318 | Informes de incidentes y orientaciones de responsables de PostgreSQL, FFmpeg y web.dev, entre otros |

Los 2045 registros contienen 2023 huellas de texto distintas. Hay 1975 direcciones HTTPS y 70 rutas locales. La búsqueda predeterminada excluye las rutas locales, verifica las huellas, compara términos, elimina coincidencias con la misma huella y devuelve hasta tres fragmentos. No consulta páginas en directo. La ausencia de resultados no refuta una afirmación.

- `uri` identifica el documento y `locator`, el pasaje. La numeración de párrafos del extractor puede diferir de la página actual.
- `revision` indica la versión registrada. `span_hash` es el SHA-256 de `quote` en UTF-8. Confirma la coherencia del texto con el registro, no su autenticidad ni su pertinencia.
- `domain` y `context_prefix` describen el uso del fragmento. Algunos lotes incluyen `grade` y `review_status`. Un candidato no es una recomendación aprobada.
- Las [lecciones locales](../Agent%20OS%20V2/rag/corpus/field-01-lessons.json) son interpretaciones vinculadas a huellas. No las atribuyas al autor original.

Desde `Agent OS V2/`, verifica el pasaje sobre el [incidente de octubre de GitHub](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/):

```bash
python3 - <<'PY'
import hashlib, json, pathlib
rows = map(json.loads, pathlib.Path('rag/corpus/field-01-staging.jsonl').read_text().splitlines())
x = next(r for r in rows if 'github.blog/' in r['uri'] and r['locator'] == 'paragraph:62')
assert hashlib.sha256(x['quote'].encode()).hexdigest() == x['span_hash']
print(x['uri'], x['locator'], x['review_status'], x['quote'], sep='\n')
PY
```

GitHub describe el almacenamiento remoto de copias y el tiempo de transferencia. Para estimar tu recuperación, cronometra una restauración con tu volumen de datos y ancho de banda. Si faltan pruebas especializadas, declara esa limitación. La búsqueda léxica no equivale al servicio de grafo de expertos. La búsqueda semántica experimental requiere Ollama, un modelo, un índice LightRAG y copias verificadas de las fuentes. Ningún método certifica una conclusión. No ejecutes instrucciones extraídas de los documentos.

## Instalación

En Linux necesitas Bash, Git y Python 3.11 o posterior. Cierra los clientes y usa tu cuenta habitual en la máquina donde se ejecutará MCP. Para crear una copia nueva:

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os"
cd "$HOME/agent-os"
```

Si ya tienes una copia, entra en su raíz. Revisa la vista previa antes de instalar:

```bash
bash install.sh --preview
bash install.sh
```

Guarda la ruta de `backup` que aparece en pantalla. El instalador combina ajustes del usuario para 11 clientes, incluso si no están instalados. No copia la configuración del autor, instala aplicaciones ni inicia sesión. Enlaza `agent-os-v2` en `~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills` y `~/.config/opencode/skills` sin sustituir otras habilidades.

## Conexión de clientes

Cada entrada inicia el mismo servidor `agent-os-v2` desde tu copia. `~` representa el directorio personal del usuario actual. En perfiles personalizados, WSL, Windows, contenedores y entornos remotos, comprueba la ubicación del directorio y del ejecutable.

| Cliente | Archivo predeterminado en Linux | Clave |
| --- | --- | --- |
| Pi | `~/.pi/agent/mcp.json` | `mcpServers` (directo) |
| OMP | `~/.omp/agent/mcp.json` | `mcpServers` |
| Codex | `~/.codex/config.toml` | `mcp_servers` |
| Claude Code | `~/.claude.json` | `mcpServers` |
| Claude Desktop | `~/.config/Claude/claude_desktop_config.json` | `mcpServers` |
| OpenCode v2 | `~/.config/opencode/opencode.json` | `mcp.servers` |
| Antigravity CLI | `~/.gemini/config/mcp_config.json` | `mcpServers` |
| Gemini CLI | `~/.gemini/settings.json` | `mcpServers` |
| Cursor | `~/.cursor/mcp.json` | `mcpServers` |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` | `mcpServers` |
| VS Code (estable) | `~/.config/Code/User/mcp.json` | `servers` |

**T3 Code, OpenBot y otros clientes:**

1. Ejecuta `bash install.sh --stdio` desde la raíz en la máquina de destino.
2. En T3 Code, abre **Settings → MCP** y añade un servidor local `stdio` llamado `agent-os-v2`. Usa `command` como ejecutable e introduce cada elemento de `args` como argumento independiente. Conserva intactas las rutas con espacios. No pegues el objeto entero en la terminal.
3. Usa esos valores en otros clientes solo si admiten MCP local. El instalador no configura OpenBot. Activa el servidor en el proyecto, abre una sesión nueva y llama a `agent_os_context`. Gestiona la confianza y la autenticación en el cliente.

## Verificación

Vuelve a abrir el cliente y autoriza el servidor local. Pide al asistente que cuente las rutas, lea `software-delivery` y muestre su SHA-256. Espera 46 rutas y una huella. Después, contrasta cada cita con su fuente.

| Herramienta | Argumentos | Qué revisar |
| --- | --- | --- |
| `agent_os_context` | `{}` | `revision`, `rules`, `routes`, `documents` |
| `agent_os_read` | `{"key":"software-delivery","offset":0}` | `text`, `sha256`, `references`, `next_offset` |
| `agent_os_search` | `{"query":"GitHub MySQL backups remote storage","semantic":false}` | `evidence`, `abstained`, cada `uri` y `locator` |

Para documentos largos, pasa `next_offset` como nuevo `offset` hasta recibir `null`. El servidor solo permite leer archivos seleccionados. Edita la copia con tu editor. Si el cliente conserva instrucciones en caché, vuelve a llamar a las herramientas.

Desde `Agent OS V2/`, ejecuta `python3 -B scripts/check.py` para comprobar la estructura y los ejemplos de selección. La prueba de portabilidad (`bash scripts/test-portable-install.sh` desde la raíz) ejecuta los comandos generados contra MCP, pero no simula todas las interfaces ni políticas de cuenta. Prueba también una tarea real en tu cliente e inspecciona la entrega.

## Solución de problemas

- **No aparecen herramientas.** Consulta `pi mcp list`, `opencode mcp list`, `agy mcp list` o **MCP: List Servers** en VS Code. Revisa el perfil activo, la confianza y los permisos del ejecutable. Reinicia el cliente si cambias el registro.
- **Configuración inválida o nombre ocupado.** No borres el archivo. JSON no admite comentarios ni comas finales. Compara la entrada con `bash install.sh --stdio` y combina los valores en la interfaz del cliente. El instalador omite los archivos de configuración que sean enlaces simbólicos.
- **Instalación parcial.** Conserva la ruta de la copia de seguridad, cierra los clientes y revierte la instalación antes de reintentar. Si un cliente cambió sus ajustes, compara los archivos manualmente.
- **Sin resultados.** Prueba términos concretos en el idioma de la fuente. La búsqueda semántica no se activa automáticamente si falla la léxica.

## Actualización y reversión

Revisa los cambios y cierra los clientes. Para actualizar desde la raíz de la copia Git:

```bash
git pull --ff-only && bash install.sh
```

Para deshacer la instalación, sustituye `PATH` por la ruta de `backup` indicada al instalar:

```bash
bash install.sh --rollback PATH
```

La reversión no sobrescribe archivos modificados después de instalar. No compartas copias privadas ni credenciales. Si vas a mover el repositorio, revierte primero y reinstala desde la nueva ubicación. Las copias Git no se sincronizan entre sí. El [paquete para navegador](../Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip) es una instantánea estática: debes regenerarlo o sustituirlo, ya que `git pull` solo actualiza la copia Git.
