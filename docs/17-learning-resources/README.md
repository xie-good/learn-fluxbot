# 第17章 学习路线与参考资源

> 🎯 路线围绕一条本地可复现链路建立：先能描述，再能验证，最后能解释失败和限制。教程中的 Fluxbot 观察基线为 main 的 `c84662f`；阅读新版本时先检查差异。

## 一、从这四个入口开始

| 入口 | 适合查什么 |
|---|---|
| [Fluxbot 项目概览](../02-fluxbot-overview/README.md) | 范围、术语与源码地图 |
| [架构深挖](../03-architecture-deep-dive/README.md) | Loop、Runner、渠道和状态的分工 |
| [Fluxbot 实战案例](../12-fluxbot-real-projects/README.md) | 主动简报、稿件审批与本地交接 |
| [Hello Fluxbot](../../projects/01-hello-fluxbot/README.md) | 第一次合成练习、运行边界和证据 |

有权访问源码时，优先查同一提交的 `docs/architecture.md`、`docs/webui.md` 和相关测试，不依赖版本未知的镜像解读。项目目录里的 AGENTS.md 是练习提示示例；副本不包含私人仓库实现或配置。

## 二、按产出安排学习

```mermaid
flowchart LR
  A["读 Agent 基础"] --> B["画一轮对话"]
  B --> C["本地合成验证"]
  C --> D["对比失败与成功"]
  D --> E["写项目证据"]
  E --> F["STAR 模拟追问"]
```

| 阶段 | 内容 | 完成标准 |
|---|---|---|
| 1. 入门 | [什么是 Agent](../01-what-is-agent/README.md)、项目概览 | 说清应用、模型、工具的区别 |
| 2. 追源码 | [源码导读](../04-source-code-walkthrough/README.md)、[记忆](../07-memory-system/README.md) | 画出一轮对话；能解释模型历史与展示历史分别给谁 |
| 3. 做合成验证 | [MCP](../05-mcp-protocol/README.md)、[工具与 Skills](../08-skills-and-tools/README.md) | 验证结构、权限拒绝、超时；不用真实外部服务 |
| 4. 练交接与故障 | [多渠道](../09-multi-platform/README.md)、[子代理和定时](../10-subagent-and-cron/README.md)、[安全与部署](../11-security-and-deploy/README.md) | 测一次重试或旧版本；知道哪些功能只在本地验证 |
| 5. 整理作品 | [八股题](../13-interview-bagua/README.md)、[简历](../15-resume-template/README.md)、[STAR](../16-star-interview-script/README.md) | 一页证据和一段答辩，不虚构业务成绩 |

## 三、论文与文档方向

以下用标题检索正式原文，不将论文方法混同于 Fluxbot 已实现能力。优先看问题、对照、限制，再深入公式或实现。

### 3.1 Transformer 与基础架构

| 论文 | 年份 | 核心贡献 | 优先级 |
|------|------|---------|--------|
| **Attention Is All You Need** (Vaswani et al.) | 2017 | 提出 Transformer 架构 | ★★★★★ |
| **RoFormer: Enhanced Transformer with Rotary Position Embedding** (Su et al.) | 2021 | 提出 RoPE 旋转位置编码 | ★★★★ |
| **Flash Attention** (Dao et al.) | 2022 | IO-aware 注意力计算，O(n) 内存 | ★★★★ |
| **GQA: Training Generalized Multi-Query Transformer** (Ainslie et al.) | 2023 | 提出 GQA 注意力机制 | ★★★★ |
| **GLU Variants Improve Transformer** (Shazeer) | 2020 | 提出 SwiGLU 等激活函数 | ★★★ |
| **Root Mean Square Layer Normalization** (Zhang & Sennrich) | 2019 | 提出 RMSNorm | ★★★ |
| **YaRN: Efficient Context Window Extension** (Peng et al.) | 2023 | 长度扩展方法 | ★★★ |

### 3.2 训练与对齐

| 论文 | 年份 | 核心贡献 | 优先级 |
|------|------|---------|--------|
| **Training Language Models to Follow Instructions** (Ouyang et al., InstructGPT) | 2022 | RLHF 三阶段训练框架 | ★★★★★ |
| **LoRA: Low-Rank Adaptation of Large Language Models** (Hu et al.) | 2021 | 参数高效微调方法 | ★★★★★ |
| **Direct Preference Optimization (DPO)** (Rafailov et al.) | 2023 | 不单独训练显式奖励模型的偏好对齐 | ★★★★★ |
| **QLoRA** (Dettmers et al.) | 2023 | 4-bit 量化 + LoRA | ★★★★ |
| **Scaling Laws for Neural Language Models** (Kaplan et al.) | 2020 | 模型缩放规律 | ★★★★ |
| **Training Compute-Optimal LLMs (Chinchilla)** (Hoffmann et al.) | 2022 | 最优训练配比 | ★★★★ |
| **Constitutional AI** (Bai et al.) | 2022 | RLAIF 方法 | ★★★ |
| **DeepSeek-Math: GRPO** (DeepSeek) | 2024 | 无 Critic 的 RL 方法 | ★★★ |

### 3.3 Agent 与推理

| 论文 | 年份 | 核心贡献 | 优先级 |
|------|------|---------|--------|
| **ReAct: Synergizing Reasoning and Acting** (Yao et al.) | 2022 | 推理+行动交替框架 | ★★★★★ |
| **Reflexion** (Shinn et al.) | 2023 | Agent 自我反思机制 | ★★★★ |
| **Toolformer** (Schick et al.) | 2023 | 利用自监督标注学习工具使用 | ★★★★ |
| **Chain-of-Thought Prompting** (Wei et al.) | 2022 | 思维链推理 | ★★★★ |
| **Tree of Thoughts** (Yao et al.) | 2023 | 树形推理搜索 | ★★★ |
| **Self-RAG** (Asai et al.) | 2023 | 自适应检索增强生成 | ★★★ |
| **HuggingGPT** (Shen et al.) | 2023 | LLM 作为任务规划器 | ★★★ |
| **Lost in the Middle** (Liu et al.) | 2023 | 长上下文位置偏差 | ★★★★ |

### 3.4 MCP 与协议

| 文档/规范 | 类型 | 核心内容 | 优先级 |
|-----------|------|---------|--------|
| **MCP Specification** | 协议规范 | MCP 完整协议定义 | ★★★★★ |
| **JSON-RPC 2.0 Specification** | 协议规范 | MCP 底层消息格式 | ★★★ |
| **OpenAPI Specification 3.1** | API 标准 | REST API 描述标准（对比学习） | ★★ |


## 四、练习工具与记录方式

- **本地**：编辑器画数据流图；测试用隔离工作区、合成稿件与模拟 Provider。连接和权限验证优先使用模拟返回，避免为学习访问生产连接。
- **协议**：先读 MCP Specification 和 JSON-RPC 2.0；按能力协商、列工具、调用及错误三个阶段做笔记。协议能描述调用，不代表本轮已授权执行。
- **检索**：搜索原论文题名与作者，阅读方法、实验和已知局限后再看二手讲解。产品仓库版本以提交为准，不以博客截图为准。
- **复盘**：每次写清输入、预期、实际、未覆盖、下一步。没有运行第三方服务、制作或发布，就说明没有运行，不用模拟结果冒充。

## 五、按周拆解示例

- **起步**：挑一轮对话，在图中标出谁接收、谁执行、谁保存、谁展示。写出三个“不由它负责”的边界。
- **进阶**：创建两份合成草稿和一个旧版快照。设计正常、拒绝、复试的预期，并区分源码观察与实测。
- **整合**：对照简报、审批、制作交接写一份验收表。每条注明本地测试、模拟、还是尚未验证。
- **复述**：不看教程解释一项具体失败和恢复，从同一个案例写出一条简历或 STAR。找不到证据就删掉结论。

[上一章：STAR 面试话术](../16-star-interview-script/README.md) · [回到项目概览](../02-fluxbot-overview/README.md)

[返回学习目录](../../README.md)
