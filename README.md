# Learn Fluxbot

**面向零基础求职者的 AI Agent 学习指南｜4 个阶段 · 17 章 · 4 个离线实验**

> 如果你昨晚关了网页，为什么今天早上打开同一个话题，就能看见三条选题？你点了第二条，榜单却已经变了，Agent 到底应该写哪一条？

## 项目简介

这一次，我们跟着一名做「AI 与效率工具」的创作者，从订阅简报一路追到交接定稿。学完之后，你应该能画出消息的来回路径，解释为什么同一份稿不能重复生成，并亲手验证一次过期审批。

**先分清两个仓库。** 这里是学习资料和独立编写的实验，不是 Fluxbot 安装包。产品行为以 2026-12-14 核对的 `main@c84662f` 为讲解基线。正文中的源文件位置方便有对应代码的读者查找；没有源码，也可完成全部离线练习。

## 学习路线图

![Agent 如何拆任务、用工具](comics/01-agent-concept.png)

```text
Phase 1 基础概念        Phase 2 动手实践       Phase 3 项目实战       Phase 4 面试冲刺
01–05                   06–10                  11–12                  13–17
把一次对话画明白   →    找到状态保存在哪   →   让旧审批失效      →    用证据讲清设计取舍

普通对话：发消息 → 网关 → 消息总线 → 会话调度 → 模型与工具 → 原话题
主动简报：先订阅 → 网关检查到期 → 冻结证据 → 作者选题 → 出稿复检 → 作者定稿 → 交接清单
```

**有一个容易答错的地方：** 网页关了，网关仍然可以工作；网关停了，浏览器里的定时器救不了它。作者确认的是刚看过的稿件，不是授权把内容发到外部平台。

---

## 目录

### Phase 1：基础概念（必读）

| 章节 | 内容 | 预计时间 |
|------|------|----------|
| [01 - 什么是 AI Agent](docs/01-what-is-agent/README.md) | Agent 定义、核心三要素、ReAct 框架、主流框架对比 | 2 小时 |
| [02 - Fluxbot 项目概览](docs/02-fluxbot-overview/README.md) | 从个人创作者的选题需求认识工作台 | 1.5 小时 |
| [03 - 架构深入解析](docs/03-architecture-deep-dive/README.md) | 网关、消息总线、会话与模型执行的分工 | 3 小时 |
| [04 - 源码走读](docs/04-source-code-walkthrough/README.md) | 核心文件解读、关键状态、执行流程 | 4 小时 |
| [05 - MCP 协议详解](docs/05-mcp-protocol/README.md) | MCP 架构、三大原语、与 Function Calling 对比 | 2 小时 |

### Phase 2：动手实践

| 章节 | 内容 | 预计时间 |
|------|------|----------|
| [06 - 安装与上手](docs/06-install-and-hands-on/README.md) | 环境搭建、第一个 Agent、配置详解 | 2 小时 |
| [07 - 记忆系统实战](docs/07-memory-system/README.md) | 档案、会话历史与记忆边界 | 2 小时 |
| [08 - 技能与工具](docs/08-skills-and-tools/README.md) | Skill 系统、MCP 工具、自定义工具 | 2 小时 |
| [09 - 多平台接入](docs/09-multi-platform/README.md) | WebUI 与消息渠道的能力边界 | 2 小时 |
| [10 - 子Agent与定时任务](docs/10-subagent-and-cron/README.md) | 任务委派、定时任务与主动简报 | 1.5 小时 |

### Phase 3：项目实战

| 章节 | 内容 | 预计时间 |
|------|------|----------|
| [11 - 安全与部署](docs/11-security-and-deploy/README.md) | 身份隔离、部署边界和上线检查 | 2 小时 |
| [12 - Fluxbot 实战项目](docs/12-fluxbot-real-projects/README.md) | 从回执到交接，处理重复选择与过期审批 | 4 小时 |

### Phase 4：面试冲刺

| 章节 | 内容 | 预计时间 |
|------|------|----------|
| [13 - 面试八股文](docs/13-interview-bagua/README.md) | 从通用问题追问到具体实现 | 3 小时 |
| [14 - 就业市场分析](docs/14-job-market-analysis/README.md) | 拆职位描述，用样本检验技能需求 | 1 小时 |
| [15 - 简历模板](docs/15-resume-template/README.md) | 项目经验写法、简历优化技巧 | 1 小时 |
| [16 - STAR 面试话术](docs/16-star-interview-script/README.md) | 行为面试、项目阐述话术 | 1 小时 |
| [17 - 学习资源](docs/17-learning-resources/README.md) | 论文、博客、视频、社区资源 | 0.5 小时 |

---

## 快速开始

### 1. 五分钟，先跑出一个结果

已经拿到这份目录？在根目录打开终端，使用 Python 3.11 或更高版本，先执行：

```bash
python projects/01-hello-fluxbot/demo.py
```

看见 `{'kind': 'brief_ready', 'count': 1}` 后，打开脚本，试着解释：为什么换一个账号，就算话题同名也不能读到同一张卡？

### 2. 四个实验，一条主线

| 实验 | 动手任务 | 怎样算通过 |
|---|---|---|
| [01 原话题回执](projects/01-hello-fluxbot/README.md) | 从一条消息找回执 | 换账号读不到 |
| [02 审稿规则](projects/02-custom-skill/README.md) | 给口播加禁用词 | 去掉禁用词也只到待审 |
| [03 工具目录](projects/03-mcp-server/README.md) | 列出允许的工具，再明确调用模拟函数 | 没有允许项就拒绝，不联网 |
| [04 主动简报](projects/04-multi-platform-bot/README.md) | 同一日期模拟两次检查 | 只保留一份简报 |
| [综合挑战](docs/12-fluxbot-real-projects/README.md) | 在两个窗口修改、确认同一稿件 | 旧稿不能通过，新稿重试不重复 |

四个 `demo.py` 只用标准库，无需 API Key、模型、账号或真实渠道。目录里的角色提示及可选的独立服务样例不是启动必需项，不要覆盖自己的工作区。

### 3. 想离线翻页？

```bash
python -m pip install Markdown
python scripts/generate_html.py
```

打开 `output/html/index.html`。第一次安装依赖需要网络；已装好 Markdown 后可以离线生成。构建只写入生成目录，不启动网关。

## 目录结构

```text
learn-fluxbot/
├── README.md                    学习入口
├── docs/                        按 01–17 阅读
├── projects/                    四组独立练习
├── scripts/generate_html.py     离线阅读版生成器
├── comics/                      概念、工具调用、协议与面试插图
└── LICENSE                      学习仓库的许可
```

## 版本与资料说明

漫画用于解释概念，不是运行截图。文中示例数字均需按场景理解；练习输出不能当成实际线上业绩。学习材料的 [MIT 许可](LICENSE) 不授予其他仓库的源码访问权。

读完先别急着背答案。试试合上文档，给同学讲清楚「已连接、已选择、已登记、已完成」有什么区别。
