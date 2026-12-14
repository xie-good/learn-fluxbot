bindings = {(7, "tools"): ("websocket", "我的试拍")}
briefs = {}


def tick(owner, profile, date):
    binding = bindings.get((owner, profile))
    if binding is None:
        return None
    return briefs.setdefault((owner, profile, date), {"target": binding, "topics": ["试题"]})


assert tick(7, "tools", "2026-01-01") is tick(7, "tools", "2026-01-01")
assert tick(8, "tools", "2026-01-01") is None
assert len(briefs) == 1
print(next(iter(briefs.values())))
