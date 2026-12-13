# Agent OS · Guía de instalación

[العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

Los asistentes consultan las reglas y 46 habilidades desde una sola copia mediante MCP local. La siguiente consulta refleja los cambios. La búsqueda por palabras no requiere un modelo residente ni un puerto de red.

![Agent OS · MCP](assets/agent-os.svg)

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
