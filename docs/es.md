# Convierte una petición en un resultado que tu equipo pueda verificar y retomar

[العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

**Agent OS** ayuda a tus asistentes a definir qué entregar, comprobar el resultado y dejar constancia de lo pendiente. Usa una de las [46 habilidades](../Agent%20OS%20V2/INDEX.md) para una entrega concreta o combina varias etapas con una de las [9 guías de trabajo](../Agent%20OS%20V2/playbooks).

## ¿Cuándo merece la pena?

Pide: «Un reintento de pago parece cambiar el plan dos veces. Prepara una prueba con datos ficticios e indica qué impediría el lanzamiento. No despliegues nada».

![Del criterio de aceptación a la decisión de publicar](assets/journey.svg)

Repite dos veces el mismo evento y comprueba que solo se registre un cambio. Ver el plan correcto en pantalla no basta. Si no puedes consultar el registro, deja el resultado sin verificar y anota la próxima comprobación en el [informe de traspaso](../Agent%20OS%20V2/templates/HANDOFF.md). El siguiente asistente necesita ese archivo, no tu historial privado.

| Objetivo | Resultado que debes pedir |
| --- | --- |
| [Investigar un mercado](../Agent%20OS%20V2/playbooks/market-research.md) | Fuentes comparables y datos que refuten la hipótesis |
| [Preparar un presupuesto](../Agent%20OS%20V2/playbooks/proposal-pricing.md) | Alcance, exclusiones y criterios de aceptación |
| [Automatizar un proceso](../Agent%20OS%20V2/playbooks/reliable-automation.md) | Prueba de reintento sin efectos duplicados |

## Arquitectura y fuentes

Para elegir habilidades existentes o crear otras nuevas, nos basamos en la experiencia práctica, analizamos los métodos de trabajo de grandes empresas y profesionales de la ingeniería, y revisamos artículos científicos y estudios sobre IA y agentes de IA.

![El asistente selecciona instrucciones y emplea las herramientas del entorno](assets/architecture.svg)

El asistente identifica la entrega, consulta el índice y lee solo la habilidad pertinente. Los archivos Markdown describen los procedimientos y JSON relaciona entregas con habilidades. El entorno conserva los permisos de ejecución. MCP permite leer los archivos, pero no autoriza despliegues.

![De la fuente original al fragmento verificable](assets/sources.svg)

Los archivos JSONL contienen 2.045 registros provisionales con 2.023 huellas de texto distintas. Incluyen estándares, manuales y análisis de incidentes. Compara `quote` con `uri` y `locator`. La huella comprueba el texto, no la conclusión. El [incidente de GitHub](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/) explica un retraso concreto, pero no predice cuánto tardaría tu restauración. [Ejemplo detallado en inglés](system.md).

## Instalación rápida

En Linux necesitas Bash, Git y Python 3.11 o posterior. Cierra los clientes y usa tu cuenta normal. El comando descarga el repositorio en una carpeta nueva y ejecuta su instalador.

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os" && bash "$HOME/agent-os/install.sh"
```

Si ya tienes el proyecto, ejecuta `bash install.sh --preview` y después `bash install.sh` desde la raíz. Se configuran 11 perfiles de usuario, incluso para clientes ausentes, y cuatro enlaces. No se instalan las aplicaciones ni se inicia sesión.

## Comprobación

Reabre el cliente y autoriza el servidor local. Pide: «Llama a `agent_os_context`, cuenta las rutas y lee `software-delivery` con `agent_os_read`. Muestra su SHA-256». Espera 46 rutas y una huella. Prueba la consulta siguiente y contrasta la cita con su fuente.

```json
{"name":"agent_os_search","arguments":{"query":"GitHub MySQL backups remote storage"}}
```

Para T3 Code, ejecuta `bash install.sh --stdio` y registra el comando y sus argumentos por separado en MCP. La búsqueda semántica requiere Ollama, un índice LightRAG y copias verificadas de las fuentes. El paquete web es estático. La mayoría de las habilidades están en árabe.

## Actualizar y deshacer

Revisa los cambios antes de actualizar la copia Git. Para revertir, sustituye PATH por la carpeta `backup` indicada. No se sobrescriben archivos modificados tras la instalación. No compartas copias privadas ni credenciales.

```bash
git pull --ff-only && bash install.sh
```

```bash
bash install.sh --rollback PATH
```

[Clientes y solución de problemas](clients.md) · [Paquete web](../Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip)
