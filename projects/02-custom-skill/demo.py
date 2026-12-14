from pathlib import Path


def review(body, blocked):
    hits = [word for word in blocked if word in body]
    return {"status": "blocked" if hits else "pending_review", "hits": hits}


skill = Path(__file__).parent / "skills" / "code-reviewer" / "SKILL.md"
assert skill.is_file()
assert review("夸张保证全部有效", ["保证"])["status"] == "blocked"
result = review("列出可实际复查的步骤", ["保证"])
assert result == {"status": "pending_review", "hits": []}
print(result)
