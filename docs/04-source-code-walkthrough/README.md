# 04 - 源码阅读路线

> **学习目标**：不追求记住行号。以 Fluxbot main@c84662f 的静态结构为准，理解谁持有状态、谁调用谁、失败从哪里回来。本章不包含私有实现。示例消息、JSON 和实验均为独立编写的教学材料。

## 4.1 建一份最小源码地图

~~~text
fluxbot/
  agent/         循环、上下文、记忆和工具
  bus/           消息类型及队列
  channels/      渠道适配
  config/        配置契约及路径
  creator/       运营档案、巡检和草稿
  cron/          调度与自动化
  providers/     模型提供商适配
  session/       两类历史及事务
  webui/         WebUI 服务端边界
webui/src/       React 与 TypeScript
~~~

## 4.2 一条消息的完整执行路线

这一节和下一节使用同一个例子：用户在 WebUI 输入「帮我列出两条选题」。先看请求从哪里进、结果从哪里出，再沿着中间的模型和工具往返逐步对照。

~~~mermaid
flowchart TD
    Start["网关启动：组装总线、Agent 和渠道"] --> In["WebUI 消息入站：校验会话并派发"]
    In --> Loop["AgentLoop：选模型预设、准备会话上下文"]
    Loop --> Req["AgentRunner 经 Provider 请求模型"]
    Req --> Reply{"模型返回什么？"}
    Reply -->|提出工具调用| Validate["校验工具名、JSON Schema 和权限"]
    Validate -->|允许| Execute["运行工具"]
    Validate -->|不允许| Result["用调用 ID 回传结果或错误"]
    Execute --> Result
    Result --> Req
    Reply -->|正常完成| Final["保存本轮并投回原会话"]
    Reply -->|失败或用尽预算| Stop["按失败或预算规则收束"]
~~~

### 从网关启动到消息入站

`fluxbot gateway` 进入 `fluxbot/cli/gateway_runtime.py` 的运行组装：创建消息总线，按配置创建 AgentLoop 和渠道管理器，再启动 Agent 与渠道的异步任务。浏览器负责提交和显示；网关才是运行模型和工具的进程。

接下来跟踪这条普通聊天消息：

1. **接收入站**：`webui/inbound_commands.py` 接收浏览器消息，确认会话归属和代次，再交给渠道传输层。规范化的 `InboundMessage` 进入 AgentLoop。WebUI 的接收回执只表示消息已被接纳，不表示模型答完。
2. **准备会话**：Loop 沿会话队列处理，确定工作区、模型预设和本轮上下文，读取历史，再调用 AgentRunner。命令、审批按钮和普通聊天不是同一条执行路径。
3. **执行一轮**：Runner 向 Provider 发出模型请求。模型需要工具时，应用负责校验、执行，把结果交回模型。没有工具调用时，按结束状态处理最终文字、错误或截断。
4. **回到界面**：流式文字用于即时显示；轮次结束后按原会话和代次提交并投递。持久化历史和浏览器临时接到的流式增量不能画等号。

### 按顺序找文件

| 顺序 | 路径 | 记录的问题 |
|---|---|---|
| 1 | fluxbot/webui/inbound_commands.py → fluxbot/bus/events.py → fluxbot/bus/queue.py | WebUI 接纳、入队和出站分别发生在哪一层？ |
| 2 | fluxbot/agent/loop.py → fluxbot/agent/context.py | 会话、工作区、近期上下文如何选？ |
| 3 | fluxbot/agent/runner.py | 调模型、发工具调用、做最终回复怎样分层？ |
| 4 | fluxbot/agent/tools/execution.py → fluxbot/agent/tools/registry.py → fluxbot/agent/tools/json_schema.py | 谁判断参数无效？ |
| 5 | fluxbot/session/manager.py → fluxbot/webui/outbound_delivery.py | 什么时候落盘？旧会话结果还能投递吗？ |

~~~python
# 教学伪代码：不是 Fluxbot 源码，不可直接运行
async def run_turn(inbound, sessions, runner):
    session = await sessions.resolve_authorized(inbound)
    messages = await sessions.build_context(session)
    answer = await runner.run(messages)
    await sessions.append_if_current(session.key, session.generation, answer)
    return answer
~~~

模型慢不代表 SQLite 要一直锁住。保存时重核代次，可防止旧轮写入新会话。

## 4.3 展开中间环节：模型与工具怎么往返

沿用上一节的选题请求。下面用虚构的只读工具 `list_topics` 示范，不对应真实 Fluxbot 工具，也不读取线上数据。

### A. 选哪个模型？请求里带什么？

先分清两种选择。**由应用选模型**：`AgentLoop.runtime_for_session` 从会话取模型预设及选项，没有指定就用默认运行时；每条消息携带的可用选项也可能覆盖本轮设置。Provider 根据配置适配具体模型接口。**由模型提出工具调用**：Runner 将本轮可用工具的名称、描述、参数 Schema 随请求发送，模型依据用户意图和工具描述决定直接答复还是提出工具调用，应用再作执行判断。给模型看见工具，与用户授权执行，是两回事。

在 `agent/runner.py` 跟踪 `_prepare_model_request` 到 `_invoke_model`。输入包括系统上下文、按预算准备的历史、用户本轮输入、可用工具定义、模型标识和生成选项。以 OpenAI 兼容的 Chat Completions 形状举例，以下省略了系统上下文和历史：

~~~json
{
  "model": "example-model",
  "messages": [{"role": "user", "content": "帮我列出两条选题"}],
  "tool_choice": "auto",
  "tools": [{
    "type": "function",
    "function": {
      "name": "list_topics",
      "description": "读取候选选题列表",
      "parameters": {
        "type": "object",
        "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 3}},
        "required": ["limit"],
        "additionalProperties": false
      }
    }
  }]
}
~~~

`auto` 不保证会调用工具。Responses 等接口的事件和字段形状不同，Fluxbot 在 Provider 层适配，Runner 不依赖浏览器去解释这些协议差异。

### B. 模型怎么返回？什么时候才执行？

本地工具调用不是外部平台主动打到你服务器的 webhook。应用发出模型请求后，从同一请求拿到响应；如果开了流式，Provider 先收集文字和工具参数的增量，将文字交给输出回调，把拼完的调用整理成统一的工具请求。参数的第一段可能还不是合法 JSON，因此收到半个流式片段时不会执行本地工具。

拿到完整响应后，Runner 同时检查**是否有工具调用**和**结束状态是否允许执行**。例如兼容 API 可能返回以下调用，`arguments` 在这类接口上是一个 JSON 字符串：

~~~json
{
  "id": "call_demo_1",
  "type": "function",
  "function": {"name": "list_topics", "arguments": "{\"limit\":2}"}
}
~~~

无调用而正常结束时，处理最终文字；供应商报错、拒答或内容过滤时，不能仅凭响应里还有调用字段就执行。供应商托管工具与应用本地工具也不同：前者可由 Provider 发事件告知进度，后者由应用执行。

### C. JSON Schema 怎么检验？谁真正执行？

| 顺序 | 检查 | 示例 |
|---|---|---|
| 1. 识别调用 | 调用能否解析，名称是否在当前注册表中 | `unknown_tool` 没有对应实现 |
| 2. 检验参数 | 解析出 JSON 对象，再用该工具自己的 Schema 验证 | `{"limit":"2"}` 是合法 JSON，但类型错误；`{}` 缺字段；`{"limit":4}` 超范围 |
| 3. 检查权限和业务条件 | 执行前的 Hook 与工具本身的约束分别处理 | 传参合法不等于可以写入或发布 |
| 4. 执行并记结果 | 执行器调用注册的实现，收集状态和结果 | 同一批多个调用用调用 ID 分别对账 |

阅读顺序：`execution.py` → `registry.py` 的 `prepare_call` → `base.py` 的 `validate_params` → `json_schema.py`。本案例检验的是实例数据；在线实现还会先检查 Schema 定义是否合法，默认方言为 Draft 2020-12。参数对象的兼容解包不会把字段内的字符串 `"2"` 转成整数。是否允许额外字段，要看工具自己的 Schema 是否声明 `additionalProperties: false`。

校验未过不会调用工具。校验通过后，执行层才把具名参数传给工具实现。对当前轮次来说，工具可以是本地实现，也可以是 MCP 包装器；模型只看到 Tool 定义和结果。

### D. 工具结果如何回传？为什么还要再调一次模型？

Runner 先保留模型发出的 assistant 工具调用记录，再把每个结果放进 `role: tool` 的消息，绑定原始调用 ID。下一次模型请求同时看到调用和结果，才能继续决定是用另一个工具，还是组织最终回复：

~~~json
{
  "role": "tool",
  "tool_call_id": "call_demo_1",
  "name": "list_topics",
  "content": "选题 A：离线字幕工具；选题 B：开源剪辑模板"
}
~~~

工具结果不是用户的一条新消息，也不会自行变成最终回复。调试时对照 **会话 → 本轮模型请求 → 调用 ID → 工具结果 → 下一次模型请求**，不要用显示名确认对应关系。

### E. 工具失败怎么重试？不要把四种情况混在一起

| 失败点 | Fluxbot 当前处理 | 怎么判断下一步 |
|---|---|---|
| 模型请求暂时失败，例如部分限流或连接错误 | Provider 层识别可重试故障，按策略等待再发模型请求；并非所有错误都重试，流式请求还要考虑已输出的内容 | 查模型请求是否成功、是否已有可见输出；不要因此再执行一个工具 |
| 模型响应中的调用结构全被判无效 | 在符合工具结束状态时，Runner 可要求模型重发一次；仍全无效则改发一次不带工具的请求 | 尚无对应工具执行，重发的是模型请求 |
| 参数错误、工具异常或明确失败 | 执行层返回错误结果给模型；通常由模型在后续迭代决定修正参数、调整方案还是说明失败，不是 Registry 固定把原调用重跑 | `{"limit":"2"}` 修成 `{"limit":2}` 后才允许执行；权限拒绝不能靠换工具绕过 |
| 有副作用的工具中断、结果未知 | Runner 有中断和检查点处理；对中断后无法确认的调用，错误提示要求先检查是否已生效 | 先按稳定业务标识查回执或状态；没有证据不能把「没收到结果」当成「没执行」，更不能直接重发 |

**离线验收**：用合成响应先给 `{"limit":"2"}`，再给 `{"limit":2}`，最后给普通文字。预期是 **3 次模型响应、1 次真实工具执行（仅指练习中的本地函数）、1 条最终回复**。再送出一份正常的超限 JSON，应仍返回校验错误；拿掉工具结束状态并模拟拒答，工具执行次数应为零。实际断点可依次放到 `runner.py` 的 `_request_model`、`registry.py` 的 `prepare_call`、`execution.py` 的执行边界。

### F. 动手：验证失败的调用不会执行

已装 `jsonschema` 后，把下面代码保存为 `trace_demo.py`，运行 `python trace_demo.py`。模型响应在这里用三条合成数据代替，运行过程不联网、不用 API Key；这里只验证本地函数执行边界，不仿真生产网关。

~~~python
import json
from jsonschema import Draft202012Validator

schema = {
    "type": "object",
    "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 3}},
    "required": ["limit"],
    "additionalProperties": False,
}
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)
catalog = ["离线字幕工具", "开源剪辑模板", "自动生成封面"]
executed = []

def list_topics(limit):
    executed.append(limit)
    return catalog[:limit]

def handle_reply(reply):
    call = reply.get("call")
    if reply["finish"] != "tool_calls" or not call:
        return None
    if call["name"] != "list_topics":
        payload = {"error": "未注册的工具"}
    else:
        try:
            args = json.loads(call["arguments"])
        except json.JSONDecodeError:
            payload = {"error": "参数不是合法 JSON"}
        else:
            errors = [e.message for e in validator.iter_errors(args)]
            payload = {"error": errors} if errors else {"topics": list_topics(**args)}
    return {"role": "tool", "tool_call_id": call["id"], "content": payload}

def mock_call(call_id, arguments, finish="tool_calls"):
    return {"finish": finish, "call": {
        "id": call_id, "name": "list_topics", "arguments": arguments
    }}

bad = handle_reply(mock_call("call_1", '{"limit":"2"}'))
assert bad["tool_call_id"] == "call_1" and "error" in bad["content"]
assert not executed
good = handle_reply(mock_call("call_2", '{"limit":2}'))
assert good["tool_call_id"] == "call_2" and len(good["content"]["topics"]) == 2
assert handle_reply({"finish": "stop", "text": "这是两条选题。"}) is None

for raw in ("{}", '{"limit":4}', '{"limit":2,"extra":true}', "[]", "{"):
    assert "error" in handle_reply(mock_call("edge", raw))["content"]
assert handle_reply(mock_call("blocked", '{"limit":2}', "refusal")) is None
assert executed == [2]
print("通过：只执行了一次，参数错误和拒答都没有触发执行")
~~~

练习里结果暂用 Python 对象方便断言。发给模型前，实际的 Provider 会按接入协议序列化。试着把成功那一行也改成 `{"limit":"2"}`：第二次仍不会执行，同一份错误参数不会因为「再试一次」而突然变合法。

## 4.4 再看业务分支：创作者在哪里拍板

1. fluxbot/webui/onboarding_api.py 和 fluxbot/creator/assembler.py：编辑档案不是新建，现有 profile_id 不变。
2. fluxbot/creator/radar.py、fluxbot/creator/store.py：从证据到快照，再找活跃档案和原话题。
3. fluxbot/webui/creator_api.py、fluxbot/creator/drafting.py：核对禁用词、版本和审批状态。
4. fluxbot/creator/approval_plan.py：整理已审核稿件的交付清单，不另起模型轮次。
5. webui/src/App.tsx 和组件：显示可信回执，预览和导出重新核对绑定。显示不等于写成功。

### 检查竞态的三问

- 两次提交针对相同稿件和版本，有没有重复落库？
- 半路编辑了稿件，原卡继续确认会不会被拒绝？
- 重连后，是否只从原话题、归属和版本恢复结果？

## 4.5 读代码时怎么验证自己的理解？

先在纸上写两列表：左边「规范历史」，右边「展示历史」。放进这些信息：用户原话、最终回复、工具调用记录和浏览器临时增量。再问自己：哪项要回放给模型？哪些是页面展示？断开时哪个更新会消失？不要把开发工具的一个流式帧当作完整落盘证据。

接着画两次同一会话请求：第一次运行中会话被重置，第二次是重置后的新轮。两者共享名字但代次不同。保护范围要覆盖提交历史与出站，不是在前端比较标题或消息文字。

| 检查点 | 用合成例观察什么 |
|---|---|
| 鉴权入口 | 两个账号发送同一文本，目标会话不同 |
| 工具入参 | 数字字符串不能作为 JSON Schema 数字静默转换 |
| 迭代截止 | 达到预算后不通过新的请求偷偷继续 |
| 转换结果 | UI 出现错误说明而不是用空白替代失败 |
| 数据写入 | 相同业务重试不重复，过期草稿需要重新预览 |

## 4.6 排错与练习

假设有人说「刷新后再点，制作请求发了两次」。先区分前端重渲染、业务请求和外部工具执行，再看合成事件的轨迹，无需生产日志。练习实现只接受同版本的内存状态机，测试过期版本和重试结果。

→ [05 - MCP 协议详解](../05-mcp-protocol/README.md) · [动手项目](../../projects/01-hello-fluxbot/README.md)

[返回学习目录](../../README.md)
