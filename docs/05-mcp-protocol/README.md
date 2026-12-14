# 05 - MCP 协议详解

![MCP 让多个应用与工具共用协议，减少重复适配。](../../comics/05-mcp-protocol.png)

> 🎯 **本章目标**：深入理解 MCP（Model Context Protocol）协议的设计思想、三大核心原语、通信机制，以及它在 Fluxbot 中的实现。

---

## 目录

- [5.1 MCP 协议概述](#51-mcp-协议概述)
- [5.2 核心问题：M×N 困境](#52-核心问题mn-困境)
- [5.3 三角架构](#53-三角架构)
- [5.4 三大核心原语](#54-三大核心原语)
- [5.5 通信协议与传输层](#55-通信协议与传输层)
- [5.6 MCP、Function Calling 和 Skill 有何区别？](#56-mcpfunction-calling-和-skill-有何区别)
- [5.7 MCP 在 Fluxbot 中的实现](#57-mcp-在-fluxbot-中的实现)
- [5.8 离线练习：理解一次工具请求与响应](#58-离线练习理解一次工具请求与响应)
- [5.9 面试自查](#59-面试自查)

---

## 5.1 MCP 协议概述

### 基本信息

| 项目 | 内容 |
|------|------|
| **全称** | Model Context Protocol（模型上下文协议） |
| **发布方** | Anthropic（Claude 的开发公司） |
| **发布时间** | 2024 年 11 月 |
| **协议类型** | 开放标准协议 |
| **通信协议** | JSON-RPC 2.0 |
| **传输方式** | stdio / Streamable HTTP |
| **目标** | 标准化 AI 模型与外部工具/数据的交互方式 |

### 一句话定义

> **MCP 是 AI 应用连接外部工具和数据源的标准化协议，就像 USB-C 是设备连接的标准化接口一样。**

### 为什么 MCP 重要？

在 MCP 出现之前，每个 AI 应用（如 Claude Desktop、ChatGPT、各种 Agent 框架）都需要为每个工具和数据源编写专门的集成代码。这导致了大量的重复工作和碎片化的生态。

MCP 的出现就像当年 USB 接口统一了各种外设接口一样——它为 AI 应用提供了一个标准化的"接口协议"，让工具只需要实现一次 MCP 接口，可以被支持相应能力和传输的客户端复用。

```
┌──────────────────────────────────────────────────────────┐
│                    类比：AI 界的 USB-C                     │
│                                                          │
│  USB-C 之前：                    MCP 之前：                │
│  ┌──────┐                       ┌──────────┐             │
│  │ 设备 │ → 专用线缆 → 电脑      │ AI 应用  │ → 专用代码    │
│  │ 设备 │ → 另一种线缆 → 电脑    │ AI 应用  │ → 另一套代码  │
│  │ 设备 │ → 又一种线缆 → 电脑    │ AI 应用  │ → 又一套代码  │
│  └──────┘                       └──────────┘             │
│                                                          │
│  USB-C 之后：                    MCP 之后：                │
│  ┌──────┐                       ┌──────────┐             │
│  │ 设备 │ ─┐                    │ AI 应用  │ ─┐           │
│  │ 设备 │ ─┤ USB-C ─ 电脑       │ AI 应用  │ ─┤ MCP ─ 工具│
│  │ 设备 │ ─┘                    │ AI 应用  │ ─┘           │
│  └──────┘                       └──────────┘             │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---


## 5.2 核心问题：M×N 困境

### 问题描述

在 MCP 出现之前，AI 生态面临一个经典的 **M×N 连接问题**：

- **M 个 AI 应用**：Claude Desktop、ChatGPT、Cursor、Fluxbot、LangChain 等
- **N 个工具/数据源**：GitHub、Slack、数据库、文件系统、搜索引擎等

如果每个应用都要为每个工具编写专门的集成代码，总共需要 **M × N** 个集成。

### M×N vs M+N

```
没有 MCP（M×N 连接）：
每个 AI 应用需要为每个工具单独写集成代码

AI 应用              工具/数据源
┌──────────┐        ┌──────────┐
│  Claude  │───────→│  GitHub  │
│  Desktop │──┐ ┌──→│          │
└──────────┘  │ │   └──────────┘
              │ │
┌──────────┐  │ │   ┌──────────┐
│  ChatGPT │──┼─┼──→│  Slack   │
│          │──┤ ├──→│          │
└──────────┘  │ │   └──────────┘
              │ │
┌──────────┐  │ │   ┌──────────┐
│ Fluxbot  │──┘ └──→│  数据库  │
│          │───────→│          │
└──────────┘        └──────────┘

3 个应用 × 3 个工具 = 9 个集成

─────────────────────────────────────────

有 MCP（M+N 连接）：
每个应用实现 MCP Client，每个工具实现 MCP Server

AI 应用           MCP 协议        MCP Server
┌──────────┐                    ┌──────────┐
│  Claude  │──┐                 │  GitHub  │
│  Desktop │  │   ┌────────┐   │  Server  │──┐
└──────────┘  ├──→│  MCP   │←──┤          │  │
              │   │ Protocol│   └──────────┘  │
┌──────────┐  │   │        │   ┌──────────┐  │
│  ChatGPT │──┤   │标准化   │   │  Slack   │  │
│          │  │   │交互协议 │   │  Server  │──┤
└──────────┘  │   │        │   │          │  │
              │   └────────┘   └──────────┘  │
┌──────────┐  │                ┌──────────┐  │
│ Fluxbot  │──┘                │  数据库  │   │
│          │                   │  Server  │──┘
└──────────┘                   └──────────┘

3 个应用 + 3 个工具 = 6 个实现（而不是 9 个）
```

**当规模增大时优势更明显**：

| 应用数(M) | 工具数(N) | 无 MCP (M×N) | 有 MCP (M+N) | 节省 |
|-----------|-----------|-------------|-------------|------|
| 3 | 3 | 9 | 6 | 33% |
| 5 | 10 | 50 | 15 | 70% |
| 10 | 20 | 200 | 30 | 85% |
| 20 | 50 | 1000 | 70 | 93% |
| 50 | 100 | 5000 | 150 | 97% |

---

## 5.3 三角架构

MCP 定义了三种角色，构成了一个清晰的三角架构：

```
┌───────────────────────────────────────────────────────────┐
│                    MCP 三角架构                             │
│                                                           │
│  ┌─────────────────────────────────────────────────────┐  │
│  │                   MCP Host                          │  │
│  │          (AI 应用 / Agent 框架)                      │  │
│  │                                                     │  │
│  │  ┌───────────────┐                                  │  │
│  │  │               │  例如：                           │  │
│  │  │   MCP Client  │  · Claude Desktop                │  │
│  │  │   (协议客户端) │  · Cursor IDE                    │  │
│  │  │               │  · Fluxbot                       │  │
│  │  └───────┬───────┘  · ChatGPT                       │  │
│  │          │                                          │  │
│  └──────────┼──────────────────────────────────────────┘  │
│             │                                             │
│             │  JSON-RPC 2.0                               │
│             │  (stdio / Streamable HTTP)       │
│             │                                             │
│  ┌──────────▼──────────────────────────────────────────┐  │
│  │                  MCP Server                         │  │
│  │             (工具/数据提供者)                         │  │
│  │                                                     │  │
│  │  例如：                                              │  │
│  │  · @anthropic/mcp-server-filesystem (文件系统)       │  │
│  │  · @anthropic/mcp-server-github (GitHub)            │  │
│  │  · @anthropic/mcp-server-postgres (数据库)          │  │
│  │  · 任何人编写的自定义 MCP Server                     │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                           │
└───────────────────────────────────────────────────────────┘
```

### 三种角色详解

| 角色 | 职责 | 类比 | Fluxbot 中的对应 |
|------|------|------|-----------------|
| **MCP Host** | 运行 AI 模型的宿主应用 | 电脑主机 | Fluxbot 应用运行时 |
| **MCP Client** | Host 内部的协议客户端 | USB 控制器 | MCP SDK 的客户端会话 |
| **MCP Server** | 提供工具/数据的服务 | USB 外设 | 外部 MCP Server 进程 |

### 重要概念澄清

**MCP Client 不是独立的应用**——它是嵌入在 MCP Host 内部的协议处理模块。一个 Host 可以有多个 Client，每个 Client 连接一个 Server。

```
Fluxbot (Host)
├── MCP Client 1 ──→ filesystem MCP Server
├── MCP Client 2 ──→ github MCP Server
└── MCP Client 3 ──→ database MCP Server
```

---

## 5.4 三大核心原语

MCP 定义了三种核心原语（Primitive），代表了三种不同类型的交互：

```
┌──────────────────────────────────────────────────────────┐
│                  MCP 三大核心原语                          │
│                                                          │
│  ┌─────────────────────────────────────────────────────┐ │
│  │                                                     │ │
│  │  1. Tools (工具)                                    │ │
│  │     "可执行的操作"                                   │ │
│  │     控制方: 模型决定调用                              │ │
│  │     例如: read_file, search, create_issue           │ │
│  │                                                     │ │
│  ├─────────────────────────────────────────────────────┤ │
│  │                                                     │ │
│  │  2. Resources (资源)                                │ │
│  │     "可读取的数据"                                   │ │
│  │     控制方: 应用决定读取                              │ │
│  │     例如: file://readme.md, db://users/123          │ │
│  │                                                     │ │
│  ├─────────────────────────────────────────────────────┤ │
│  │                                                     │ │
│  │  3. Prompts (提示模板)                               │ │
│  │     "可复用的提示词模板"                              │ │
│  │     控制方: 用户选择使用                              │ │
│  │     例如: code_review, summarize, translate          │ │
│  │                                                     │ │
│  └─────────────────────────────────────────────────────┘ │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### 5.4.1 Tools（工具）

**定义**：MCP Server 暴露的可执行操作，由 AI 模型（LLM）自主决定是否调用。

**特征**：
- 模型控制：LLM 根据用户意图自主决定调用
- 有副作用：可能修改外部状态（写文件、发消息、创建 issue）
- 需要审慎执行：某些操作需要人类确认

**示例**：

```json
{
  "name": "read_file",
  "description": "Read the contents of a file from the filesystem",
  "inputSchema": {
    "type": "object",
    "properties": {
      "path": {
        "type": "string",
        "description": "The path of the file to read"
      }
    },
    "required": ["path"]
  }
}
```

**调用流程**：

```
1. MCP Client 通过 tools/list 获取可用工具列表
2. 工具描述被注入到 LLM 的 system prompt
3. LLM 根据用户意图决定调用某个工具
4. MCP Client 向 MCP Server 发送 tools/call 请求
5. MCP Server 执行工具并返回结果
6. 结果返回给 LLM 继续推理
```

### 5.4.2 Resources（资源）

**定义**：MCP Server 暴露的可读取数据，由应用程序（Host）决定何时读取。

**特征**：
- 应用控制：由 Host 应用决定读取，不是 LLM 决定
- 只读：不修改外部状态
- 类似 RESTful API 的 GET 请求

**示例**：

```json
{
  "uri": "file:///workspace/README.md",
  "name": "README.md",
  "description": "Project README file",
  "mimeType": "text/markdown"
}
```

**与 Tools 的区别**：

| 维度 | Tools | Resources |
|------|-------|-----------|
| 谁决定调用 | LLM 自主决定 | 应用程序决定 |
| 是否有副作用 | 可能有（写操作） | 没有（只读） |
| 类比 | API 的 POST/PUT | API 的 GET |
| 用途 | 执行操作 | 提供上下文数据 |

### 5.4.3 Prompts（提示模板）

**定义**：MCP Server 提供的可复用提示词模板，由用户选择使用。

**特征**：
- 用户控制：由用户在 UI 中选择使用
- 参数化：可以接受参数来定制提示
- 复用性：一次定义，多次使用

**示例**：

```json
{
  "name": "code_review",
  "description": "Review code for bugs and improvements",
  "arguments": [
    {
      "name": "code",
      "description": "The code to review",
      "required": true
    },
    {
      "name": "language",
      "description": "Programming language",
      "required": false
    }
  ]
}
```

### 三者对比表

| 维度 | Tools | Resources | Prompts |
|------|-------|-----------|---------|
| **控制方** | 模型 (LLM) | 应用 (Host) | 用户 |
| **主要用途** | 执行操作 | 提供数据 | 提示模板 |
| **有无副作用** | 可能有 | 无 | 无 |
| **调用方式** | LLM 生成 tool_call | 应用代码调用 | 用户 UI 选择 |
| **列举 API** | `tools/list` | `resources/list` | `prompts/list` |
| **执行 API** | `tools/call` | `resources/read` | `prompts/get` |
| **类比** | 动词（做事） | 名词（数据） | 模板（套路） |

---

## 5.5 通信协议与传输层

### JSON-RPC 2.0

MCP 使用 **JSON-RPC 2.0** 作为消息格式。每条消息都是一个 JSON 对象：

**请求格式**：
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "read_file",
    "arguments": {
      "path": "/workspace/README.md"
    }
  }
}
```

**响应格式**：
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "# My Project\n\nThis is the README..."
      }
    ]
  }
}
```

**错误格式**：
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32600,
    "message": "File not found: /workspace/nonexistent.md"
  }
}
```

### 传输层选项

常用传输是本地 stdio 与远程 Streamable HTTP。stdio 通过进程标准输入/输出交换消息；Streamable HTTP 通过受控的 HTTP 端点交换消息并可流式返回。看到 HTTPS 并不能说明服务授权或工具权限已经正确。

### 传输方式对比

| 维度 | stdio | Streamable HTTP |
|---|---|---|
| 部署 | 本地进程 | 可连接已授权远程服务 |
| 主要检查 | 进程来源、执行权限、工作目录 | URL、鉴权、网络边界及跨域 |
| 排错 | 启动失败、输出混入日志 | 超时、身份过期、拒绝访问 |

## 5.6 MCP、Function Calling 和 Skill 有何区别？

| 概念 | 一句话 | 类比 |
|---|---|---|
| Skill | 给 Agent 的工作指引和示例 | 操作手册 |
| Function Calling | 模型生成结构化工具调用请求 | 填好工作单 |
| MCP | 宿主和外部服务器交换能力及结果 | 通用接口标准 |

模型提出调用只是请求，不意味着工具已经执行。只有运行时校验、授权并选择真正去做，外部系统才会变化。

## 5.7 MCP 在 Fluxbot 中的实现

~~~mermaid
flowchart LR
    App["应用启动与退出"] --> Provider["MCPProvider：连接生命周期"]
    Provider --> Registry["共享 ToolRegistry"]
    Runner["AgentRunner"] --> Registry
    Provider <--> S["MCP Server"]
~~~

应用层管理 MCPProvider 的连接与关闭，与 Loop 共享 ToolRegistry；Runner 不持有一套独立连接。外部工具包装器把 MCP 提供的能力映射到工具定义，真正执行时仍要核对服务端原始输入 Schema。WebUI 的应用目录、连接状态、工具列表分别说明可配置、可连接、可选择，不证明某项制作已执行。运营定稿卡可选择用途与具体工具，但不会因选择而传稿或发布。

## 5.8 离线练习：理解一次工具请求与响应

下面仅为教学 JSON，**不执行，不是 Fluxbot 配置**：

~~~json
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"lookup_fixture","arguments":{"key":"sample"}}}
~~~

用纸画 Host → Client → Server → Client → Host。标出哪一步是能力发现、哪一步是权限确认，再写两个错误：缺字段，以及权限不足。前者提示修参数，后者不建议绕过。把「连接成功但尚未派发」与「真正调用成功」区分开。

## 5.9 面试自查

- 为什么 MCP 不是新的 LLM API？
- 同一 MCP Server 的 Tool、Resource、Prompt 为什么不可混为一谈？
- 为什么本地 stdio 不自动表示安全？进程仍继承运行权限，必须信任代码和控制访问范围。

→ [06 - 安装准备与动手练习](../06-install-and-hands-on/README.md)

[返回学习目录](../../README.md)
