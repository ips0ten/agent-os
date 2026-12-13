# 把需求变成可验证、可交接的工作成果

[العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

**Agent OS** 让不同的 AI 助手按照同一套方法明确交付物、验证结果并记录待办事项。单项任务可从 [46 项技能](../Agent%20OS%20V2/INDEX.md)中选择；多阶段任务可参考 [9 套工作流程](../Agent%20OS%20V2/playbooks)。

## 什么时候值得使用？

试着对助手说：“用户反馈付款重试后套餐变更了两次。请用模拟数据设计测试，列出阻止上线的条件。不要实际部署。”

![从验收标准到上线决策](assets/journey.svg)

重复发送同一事件两次，日志中应只有一次套餐变更。界面显示正确的套餐并不足以证明这一点。如果无法查看日志，在[交接记录](../Agent%20OS%20V2/templates/HANDOFF.md)中注明“尚未验证”及下一步操作。把文件交给下一位助手即可，无须共享私人聊天记录。

| 目标 | 应要求的交付物 |
| --- | --- |
| [市场调研](../Agent%20OS%20V2/playbooks/market-research.md) | 可比较的来源以及可能推翻假设的证据 |
| [制定报价](../Agent%20OS%20V2/playbooks/proposal-pricing.md) | 工作范围、排除项和验收条件 |
| [流程自动化](../Agent%20OS%20V2/playbooks/reliable-automation.md) | 证明重试不会重复产生影响的测试记录 |

## 架构与数据来源

在选用现有技能或开发新技能时，我们结合实践经验，分析大型企业和工程师的工作方法，并查阅人工智能及智能体领域的论文和研究报告。

![助手选择指引，宿主工具执行操作](assets/architecture.svg)

助手先确定交付物，再查阅目录，按需读取相应技能。Markdown 文件描述工作步骤，JSON 文件定义交付物与技能的映射。执行权限由宿主应用管理。MCP 提供读取接口，不会自动批准部署。

![从原始资料到可核查的摘录](assets/sources.svg)

JSONL 暂存文件包含 2,045 条记录，对应 2,023 个不同的文本哈希值。资料包括标准、技术手册和事故报告。请根据 `uri` 和 `locator` 核对 `quote`。哈希只能验证文本一致性，不能证明结论正确。例如，[GitHub 事故报告](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/)能解释该次恢复延迟，但不能预测你的系统需要多久才能恢复。[英文详细示例](system.md)。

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
