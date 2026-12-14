tools = {"read_sample": lambda: "离线样本：给示例口播配字幕"}


def list_tools(allowed):
    return [name for name in tools if name in allowed]


def call(name, allowed):
    if name not in list_tools(allowed):
        raise PermissionError("工具未被允许")
    return tools[name]()


assert list_tools(set()) == []
try:
    call("read_sample", set())
except PermissionError:
    pass
else:
    raise AssertionError("不应调用未授权工具")
print(call("read_sample", {"read_sample"}))
