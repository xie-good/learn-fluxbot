def route(event):
    return (event["owner"], event["channel"], event["topic"])


event = {"owner": 7, "channel": "websocket", "topic": "第一次试拍"}
receipts = {route(event): {"kind": "brief_ready", "count": 1}}
assert receipts[route(event)]["count"] == 1
assert route({**event, "owner": 8}) not in receipts
print(receipts[route(event)])
