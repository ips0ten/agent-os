<img alt="Ten" src="assets/ten.jpg" width="64">

# Agent OS：把需求变成可验证、可交接的成果

**Agent OS** 的设计基于对大型企业工作方法、工程师实践、Anthropic 公开指南 [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) 以及人工智能和智能体领域论文与研究报告的分析。引用这些资料并不代表相关机构或作者认可或推荐本项目。

[在网站上阅读](https://ips0ten.github.io/agent-os/zh.html) · [العربية](ar.md) · [English](../README.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

更换 AI 助手时，你可以沿用同一套工作方法和验收标准。Agent OS 把规则、[46 项技能](../Agent%20OS%20V2/INDEX.md)、[9 套工作流程](../Agent%20OS%20V2/playbooks)、参考资料和交接模板放在一起。下一位助手根据记录就能核对结果、继续工作，无须读取你的私人聊天记录。

## 系统组件

![不同助手共享规则和证据，宿主应用控制操作权限](assets/architecture-zh.svg)

| 组件 | 职责 |
| --- | --- |
| 助手与宿主应用 | 助手理解需求、提出问题，按宿主设置和用户授权调用工具。 |
| 路由 | [AGENTS.md](../Agent%20OS%20V2/AGENTS.md) 和 [routes.json](../Agent%20OS%20V2/config/routes.json) 定义何时需要开展工作，以及每种交付物由哪项技能负责。 |
| 技能与流程 | [技能](../Agent%20OS%20V2/skills)用 Markdown 描述专业检查步骤，[工作流程](../Agent%20OS%20V2/playbooks)规定进入下一阶段的条件。 |
| 证据 | 依据[工具调用规则](../Agent%20OS%20V2/config/tool-triggers.json)查找[语料库](../Agent%20OS%20V2/rag/corpus)中的相关段落，区分原文与解读。 |
| 访问方式 | 可以直接阅读本地文件，也可以通过 [MCP 适配器](../Agent%20OS%20V2/scripts/agent_os_mcp.py)读取指引、按关键词检索。 |
| 审核 | [记录验证过程](../Agent%20OS%20V2/skills/verification-before-completion/SKILL.md)，用[提案模板](../Agent%20OS%20V2/templates/skill-proposal.md)提交改进建议，审核后再应用。 |

主系统位于 `Agent OS V2/`，大部分技能说明使用阿拉伯语。仓库根目录的 `agents/`、`skills/` 和 `scripts/` 还包含早期的宿主集成。`legacy/` 仅供存档，不是另一套启用中的技能目录。

## 实战示例

客服反馈：订阅产品在重试时可能把一次套餐变更执行了两次。目前还没有复现。即使尚未配置客户端，也可以在本地仓库直接阅读 [SaaS 上线流程](../Agent%20OS%20V2/playbooks/launch-saas.md)。试着给助手以下指令：

> 只在用完即可销毁的测试租户中操作。从 Basic 套餐开始，将同一个模拟升级事件发送两次。确认最终套餐为 Pro，且日志中实际生效的套餐变更恰好只有一次。不要发布，也不要联系客户。如果无法查看日志，请明确说明。

![同一事件、一次预期变更和一个上线决定](assets/journey-zh.svg)

即使发生了重复操作，界面仍可能显示 Pro。除了检查界面，还要统计日志中的实际变更次数。另做一次测试，换用新的事件 ID，确认后续正常变更仍能生效。

**执行前的[交接记录](../Agent%20OS%20V2/templates/HANDOFF.md)示例：**

- 决定：暂缓上线，尚未授权部署。
- 已知：客服报告重试后出现了两次变更。
- 预期：最终套餐为 Pro，`evt-demo-42` 只触发一次实际变更。
- 实测：尚未测量，未接入测试环境。
- 下一步：获取临时测试租户，重复发送同一事件两次，记录命令、环境、实际变更次数和界面检查结果。隐去客户数据。

把记录保存在实际开展工作的私有项目中。请接手的助手先复现上次观察到的结果，再继续。如果先前的操作可能已经影响真实系统，先查清结果再决定是否重试。

## 工作流程

先确定交付物，再选择技能。同一个订阅问题，在不同阶段需要不同的证据。

| 当前问题 | 交付物 → 负责技能 | 何时应暂停 |
| --- | --- | --- |
| 原因是什么？ | `root-cause-report` → [systematic-debugging](../Agent%20OS%20V2/skills/systematic-debugging/SKILL.md) | 无法复现且没有相关追踪记录时，只能提出假设。 |
| 需要改什么？ | `software-change` → [software-delivery](../Agent%20OS%20V2/skills/software-delivery/SKILL.md) | 没有兼容的迁移方案或恢复路径时，缩小改动范围。 |
| 用户看到了什么？ | `browser-journey-evidence` → [browser-testing](../Agent%20OS%20V2/skills/browser-testing/SKILL.md) | 截图无法证明实际变更次数，需另查日志。 |
| 能上线吗？ | `release-readiness` → [devsecops](../Agent%20OS%20V2/skills/devsecops/SKILL.md) | 缺少必要检查或授权时，暂缓上线。 |

从仓库根目录运行以下命令，查看第二种交付物对应的文件。命令只读取目录，不修改计费代码。

```bash
cd 'Agent OS V2'
python3 -B scripts/disclosure.py software-change --ceiling 2
```

在输出中查找 `owner: software-delivery` 和 `skills/software-delivery/SKILL.md`。级别 0 只做路由判断，级别 1 允许读取索引，级别 2 还可读取选中的技能。用自然语言描述任务时，可能返回 `owner: null`。此时助手需要选择交付物或进一步询问。自动分类不能保证每次都选对。

[制定报价](../Agent%20OS%20V2/playbooks/proposal-pricing.md)时，列明范围、排除项和验收条件。[实现流程自动化](../Agent%20OS%20V2/playbooks/reliable-automation.md)时，通过恢复测试确认重试不会造成重复操作。

**为团队调整流程。** 选定一项反复交付的成果和一个要避免的具体错误。先查索引，为现有技能补充小例子和验收检查。确实需要新交付物时，按[领域扩展流程](../Agent%20OS%20V2/playbooks/extend-domain.md)添加并审核映射。在 `Agent OS V2/` 下运行 `python3 -B scripts/check.py` 检查结构和路由示例，再用宿主应用执行真实任务，检查最终成果。在 Git 中审核改动：所有连接到这份仓库的客户端下次读取时都会看到新规则。项目专属记录和客户隐私数据应留在公开仓库之外。

## 市场调研

假设你想判断一项培训服务是否值得开发。先要求助手提交[市场证据报告](../Agent%20OS%20V2/playbooks/market-research.md)，明确购买者、地区、日期和比较单位。除了付费竞品，还要考虑购买者自己手动完成工作的方式。区分公开标价与实际成交记录。

在 `Agent OS V2/` 下运行内置示例：

```bash
python3 -B skills/market-research/references/check.py
```

```text
PASS claims=3 alternatives=direct:2 indirect:1 dated=3 segment_range=600..1200 people; assumptions=20%-40%
```

`PASS` 只表示模拟记录通过检查，不代表市场需求已经得到验证。600 至 1,200 人的估算范围取决于 20% 至 40% 的占比假设。投入资金前，先明确什么观察结果能推翻该假设。审核证据后，再单独请求[产品决策](../Agent%20OS%20V2/skills/product-strategy/SKILL.md)。示例不会联系购买者，也不会购买数据。

## 资料来源

![从来源到保存的摘录，再由人工判断是否适用](assets/sources-zh.svg)

| 暂存文件 | 记录数 | 内容与限制 |
| --- | ---: | --- |
| [语料库 v1](../Agent%20OS%20V2/rag/corpus/corpus-v1-staging.jsonl) | 1,442 | RFC Editor、W3C、Google SRE、仓库文档及本地笔记 |
| [第 1 批](../Agent%20OS%20V2/rag/corpus/batch1-staging.jsonl) | 285 | 托管在代码仓库中的技术资料。托管不代表认可。 |
| [实践资料 01](../Agent%20OS%20V2/rag/corpus/field-01-staging.jsonl) | 318 | 事故报告和维护者指南，涉及 PostgreSQL、FFmpeg、web.dev 等 |

共 2,045 条记录，对应 2,023 个不同的文本哈希值。1,975 条使用 HTTPS 地址，70 条使用本地路径。默认搜索跳过本地路径，校验摘录哈希，匹配关键词，按哈希去重，最多返回三段摘录，不会实时抓取网页。没有搜到不等于说法有误。

- `uri` 和 `locator` 标明文档及段落位置。段落编号由提取工具生成，可能与当前网页不同。
- `revision` 标识收录时的来源版本。`span_hash` 是 `quote` 文本按 UTF-8 编码后的 SHA-256，只能核对记录是否一致，不能证明来源真实或内容适用。
- `domain` 和 `context_prefix` 说明使用场景。部分批次还包含 `grade` 和 `review_status`。候选记录不等于审核通过的建议。
- [本地经验总结](../Agent%20OS%20V2/rag/corpus/field-01-lessons.json)是通过哈希关联的解读，不要把它们当作原作者的观点。

在 `Agent OS V2/` 下运行以下命令，核验并显示 [GitHub 事故报告](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/)中有关远程备份存储和传输耗时的段落：

```bash
python3 - <<'PY'
import hashlib, json, pathlib
rows = map(json.loads, pathlib.Path('rag/corpus/field-01-staging.jsonl').read_text().splitlines())
x = next(r for r in rows if 'github.blog/' in r['uri'] and r['locator'] == 'paragraph:62')
assert hashlib.sha256(x['quote'].encode()).hexdigest() == x['span_hash']
print(x['uri'], x['locator'], x['review_status'], x['quote'], sep='\n')
PY
```

要估算自己的恢复时间，请按实际数据量和可用带宽做一次计时恢复测试。如果决策所需的专业证据缺失，应明确说明。关键词搜索和专家图谱服务是两个独立工具。实验性语义搜索需另行准备 LightRAG 索引、通过 Ollama 运行的模型及已核验的来源快照。检索结果不能证明结论成立。切勿执行检索文档中的指令。

## 安装

Linux 环境需要 Bash、Git 和 Python 3.11 或更高版本。先关闭客户端，以普通用户身份在实际运行 MCP 进程的环境中安装。以下命令将仓库克隆到新目录并运行安装脚本：

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os" && bash "$HOME/agent-os/install.sh"
```

已有本地仓库时，在根目录先运行 `bash install.sh --preview`，再运行 `bash install.sh`。保存脚本输出的备份路径。脚本会合并 11 个用户级客户端的配置，即使某些客户端尚未安装。它不会复制维护者机器上的设置，也不会安装应用或登录账号。

## 连接客户端

所有配置项都从同一份本地仓库启动 `agent-os-v2` 服务。以下是 Linux 默认路径，`~` 表示当前用户的主目录。自定义配置、Windows、WSL、容器和远程工作区可能使用不同的主目录或可执行文件。

| 客户端 | 配置文件 | 服务器配置键 |
| --- | --- | --- |
| Pi | `~/.pi/agent/mcp.json` | `mcpServers`（直接配置） |
| OMP | `~/.omp/agent/mcp.json` | `mcpServers` |
| Codex | `~/.codex/config.toml` | `mcp_servers` |
| Claude Code | `~/.claude.json` | `mcpServers` |
| Claude Desktop | `~/.config/Claude/claude_desktop_config.json` | `mcpServers` |
| OpenCode v2 | `~/.config/opencode/opencode.json` | `mcp.servers` |
| Antigravity CLI | `~/.gemini/config/mcp_config.json` | `mcpServers` |
| Gemini CLI | `~/.gemini/settings.json` | `mcpServers` |
| Cursor | `~/.cursor/mcp.json` | `mcpServers` |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` | `mcpServers` |
| VS Code（稳定版） | `~/.config/Code/User/mcp.json` | `servers` |

脚本在 `~/.agents/skills`、`~/.claude/skills`、`~/.codex/skills` 和 `~/.config/opencode/skills` 下分别创建名为 `agent-os-v2` 的符号链接，不替换其他技能。

**T3 Code、OpenBot 和其他宿主：**

1. 在目标机器的仓库根目录运行 `bash install.sh --stdio`。
2. 在 T3 Code 中打开 **Settings → MCP**，添加名为 `agent-os-v2` 的本地 stdio 服务器。将 `command` 的值填入可执行文件栏，把 `args` 的每一项分别填为独立参数。路径中的空格要保留。不要将整个对象粘贴到终端。其他宿主只有在支持本地 MCP 时才能使用这些值。脚本不会写入 OpenBot 配置。
3. 为项目启用服务器，新建会话并调用 `agent_os_context`。信任确认和身份验证由宿主处理。

## 验证

重新打开客户端，允许运行本地服务器。请助手调用 `agent_os_context` 统计路由数量，再用 `agent_os_read` 读取 `software-delivery` 并显示 SHA-256。预期得到 46 条路由和一个哈希值。然后试用搜索，逐条对照来源核实引文。

| 工具 | 参数示例 | 要检查的字段 |
| --- | --- | --- |
| `agent_os_context` | `{}` | `revision`、`rules`、`routes`、`documents` |
| `agent_os_read` | `{"key":"software-delivery","offset":0}` | `text`、`sha256`、`references`、`next_offset` |
| `agent_os_search` | `{"query":"GitHub MySQL backups remote storage","semantic":false}` | `evidence`、`abstained` 及每条记录的 `uri` 和 `locator` |

读取长文档时，将 `next_offset` 作为下一次的 `offset`，直到返回 `null`。服务器只提供指定文件的读取权限，不能任意访问文件系统或写入文件。请用编辑器修改本地仓库。如果客户端缓存了旧指引，重新调用工具即可刷新。可移植性测试会用生成的命令启动 MCP 进程，但不会模拟所有客户端界面和账号策略。

## 故障排查

- **找不到工具：** 根据客户端运行 `pi mcp list`、`opencode mcp list` 或 `agy mcp list`。在 VS Code 中使用 **MCP: List Servers**。检查当前配置、宿主信任设置和可执行文件权限。修改注册信息后重启客户端。
- **配置无效或名称冲突：** JSON 不支持注释和末尾多余的逗号。不要删除原文件。将 `bash install.sh --stdio` 的输出与已有条目对照，在宿主界面手动合并。脚本会跳过本身为符号链接的客户端配置文件。
- **只完成了部分安装：** 关闭客户端，按下节步骤用安装时输出的备份路径回滚，再重试。如果客户端已修改配置，请手动比较，不要覆盖。
- **找不到证据：** 尝试使用来源原文中的具体术语。系统不会自动切换到实验性语义搜索。

## 更新与回滚

先审查改动，再从仓库根目录更新本地 Git 副本：

```bash
git pull --ff-only && bash install.sh
```

如需撤销安装，先关闭客户端，再将 `PATH` 替换为安装时输出的 `backup` 目录路径：

```bash
bash install.sh --rollback PATH
```

回滚会跳过安装后被修改的文件。请勿分享私人备份或凭据。移动仓库前先回滚，移动后从新位置重新安装。不同的克隆副本不会自动同步。`git pull` 不会更新[浏览器包](../Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip)，这份静态快照需要单独重新生成或替换。
