# Agent OS · 安装与使用指南

[العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

本地 MCP 服务器让多个编程助手共用同一份规则和 46 项技能。修改技能后，下次调用即可读取新内容。关键词搜索不需要常驻模型，也不开放网络端口。

![Agent OS · MCP](assets/agent-os.svg)

## 快速安装

适用于 Linux，需要 Bash、Git 和 Python 3.11 或更高版本。请先关闭客户端，用普通用户运行以下命令。命令会将仓库下载到新目录并运行安装脚本。

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os" && bash "$HOME/agent-os/install.sh"
```

如果已下载项目，请在根目录先运行 `bash install.sh --preview`，再运行 `bash install.sh`。脚本会写入 11 个用户级配置文件（包括尚未安装的客户端），并创建四个符号链接。它不会安装客户端或登录账号。

## 验证连接

重新打开客户端并允许本地服务器运行。向助手发送：“调用 `agent_os_context` 统计路由数量，然后使用 `agent_os_read` 读取 `software-delivery` 并显示 SHA-256。”预期结果为 46 条路由和一个哈希值。试用下方搜索，并对照原文核实引文。

```json
{"name":"agent_os_search","arguments":{"query":"GitHub MySQL backups remote storage"}}
```

使用 T3 Code 时，请运行 `bash install.sh --stdio`，在 MCP 设置中分别填写命令和各个参数。语义搜索需另行配置 Ollama、LightRAG 索引和已验证的来源快照。浏览器包是静态副本。大多数技能说明为阿拉伯语。

## 更新与回滚

更新 Git 仓库之前请先审查改动。如需回滚，请将 PATH 替换为安装时输出的 `backup` 目录。安装后被修改的配置文件将被跳过。请勿分享备份或凭据。

```bash
git pull --ff-only && bash install.sh
```

```bash
bash install.sh --rollback PATH
```

[客户端配置与故障排查](clients.md) · [浏览器包](../Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip)
