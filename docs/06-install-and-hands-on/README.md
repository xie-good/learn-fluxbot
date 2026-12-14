# 06 - 安装准备与动手练习

> **本章目标**：先离线走通概念与脚本，再理解 Fluxbot 的配置和网关。学习仓库不附带私有源码、模型密钥或生产服务地址。

## 6.1 两条学习路径

| 情况 | 可做的事 | 不需要 |
|---|---|---|
| 只有教程 | 运行标准库练习，模拟一条创作消息 | 外网、账号、密钥 |
| 已有授权的本地源码或安装包 | 查看当前版本帮助与自带文档 | 访问他人服务或粘贴凭据 |

真实 Fluxbot 基线要求 Python 3.11 或以上。学习与应用实例目录分开，不共享真实配置、工作区或会话库。

## 6.2 第一站：离线练习

打开 [01 - Hello Fluxbot](../../projects/01-hello-fluxbot/README.md)，按说明运行教学脚本，观察「消息、工具、结果」的顺序。下面是可复制的最小教学例子，只有标准库、没有外部调用：

~~~python
# 教学示例：不是 Fluxbot 的接口或源码
def recommend(topic: str) -> dict[str, str]:
    if not topic.strip():
        return {"status": "error", "message": "请填写一个选题"}
    return {"status": "draft", "message": f"请核对选题：{topic.strip()}"}


assert recommend("")["status"] == "error"
assert recommend(" 小实验 ")["status"] == "draft"
print(recommend("小实验")["message"])
~~~

## 6.3 第二站：在授权的本地安装中查看帮助

以下只查看版本与帮助，不需要运行服务；没有可执行文件就只做离线练习。

~~~powershell
python --version
fluxbot --help
fluxbot gateway --help
fluxbot webui --help
~~~

在已授权源码里可查看 pyproject.toml 的 requires-python 与命令入口。不要从来源不明的镜像安装，也不要照搬旧命令；以手头实际版本帮助为准。

## 6.4 WebUI 从哪里配置？

模型连接和预设在设置侧；工具连接在应用管理；运营建档采集方向、平台形态、热点筛选与表达风格。首次配置、新建按步骤走；已有档案按组编辑，保存回原档案。浏览器是界面，网关是服务：关闭浏览器不等于关闭网关。

| 默认用途 | 常见位置 |
|---|---|
| 应用配置 | ~/.fluxbot/config.json |
| 智能体工作区 | ~/.fluxbot/workspace/ |
| 会话状态 | 配置目录下相应工作区的 sessions.sqlite3 |
| 运营档案文件 | 工作区的 profiles/ 下按档案编号分目录 |

可用合成输入检查界面，不把真实用户资料拷到学习环境。没有模型仍能验证离线流程，不把模拟响应当作真实验收。

## 6.5 故障自查表

1. 命令不识别：确认安装环境和 PATH，不复制网上的密钥。
2. WebUI 不开：区分服务未起、实例不对、未授权，不通过放宽公网暴露修复。
3. 模型无响应：供应商设置、网络、模型权限分别核对，不把凭据粘到聊天或日志。
4. 新旧会话错配：不要直接改 SQLite，先在合成话题复现。

> **面试话术**：“我把离线模拟和联网验收拆开。先验证状态与权限，再确认真实服务，而不是把两者的测试结果混说。”

→ [07 - 记忆系统实战](../07-memory-system/README.md)

[返回学习目录](../../README.md)
