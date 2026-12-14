# 04 - 源码阅读路线

> **学习目标**：不追求记住行号。以 Fluxbot main@c84662f 的静态结构为准，理解谁持有状态、谁调用谁、失败从哪里回来。本章不包含私有实现；代码均为教学伪代码。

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

## 4.2 第一遍：跟踪一轮聊天

| 顺序 | 路径 | 记录的问题 |
|---|---|---|
| 1 | fluxbot/bus/events.py → fluxbot/bus/queue.py | 何时产生入站和出站事件？ |
| 2 | fluxbot/agent/loop.py → fluxbot/agent/context.py | 会话、工作区、近期上下文如何选？ |
| 3 | fluxbot/agent/runner.py | 调模型、发工具调用、做最终回复怎样分层？ |
| 4 | fluxbot/agent/tools/registry.py → fluxbot/agent/tools/schema.py | 谁判断参数无效？ |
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

## 4.3 第二遍：跟踪一次工具失败

工具基类在 fluxbot/agent/tools/base.py；Loader 和 Registry 负责发现、注册、校验和执行。共享工具实例不能保存每轮用户状态，调用时用 current_request_context() 读取。可预见的失败返回 ToolResult.error(...)；让错误能指导修正，不回传秘密或服务端绝对路径。

MCP 看 fluxbot/agent/tools/mcp.py 的连接提供方与包装器。工具可连接不代表有权限，也不代表模型能直接连任意网站。

## 4.4 第三遍：追创作者真正拍板的地方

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
