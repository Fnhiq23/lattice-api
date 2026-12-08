#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GEWU API · 契约演示桩（stdio MCP）

这是什么：**不是引擎**。它把 samples.json 里 9 条实测返回原样回放，用来让任何人
在 10 秒内跑通 MCP 握手、验证自己的客户端解析。命中不了样本时，它明确返回
E_NOT_DEPLOYED，而不是编一个数字。

用法：
    printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python3 stub/gewu_stub.py

或写进 MCP 客户端配置（stdio）：
    {"command":"python3","args":["/abs/path/stub/gewu_stub.py"]}

边界：只读、无状态、不联网、不代签、不做真实计算。
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROTO = "2025-11-25"
ROOT = os.path.dirname(HERE)

with open(os.path.join(ROOT, "manifest.json"), encoding="utf-8") as f:
    TOOLS = json.load(f)["data"]["tools"]
with open(os.path.join(ROOT, "samples.json"), encoding="utf-8") as f:
    CASES = json.load(f)["cases"]

INDEX = {}
for c in CASES:
    INDEX[json.dumps(c["input"], sort_keys=True)] = c["output"]

NOT_DEPLOYED = ("E_NOT_DEPLOYED: 该输入不在 9 条实测样本内。演示桩不做真实计算，"
                "要算请在你自己的机器上跑引擎（api.service），或看 samples.json 了解返回形状。")


def reply(_id, result=None, error=None):
    msg = {"jsonrpc": "2.0", "id": _id}
    if error:
        msg["error"] = error
    else:
        msg["result"] = result
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle(req):
    method = req.get("method")
    _id = req.get("id")
    params = req.get("params") or {}

    if method == "initialize":
        return reply(_id, {"protocolVersion": PROTO,
                           "capabilities": {"tools": {"listChanged": False}},
                           "serverInfo": {"name": "gewu-api-stub", "version": "1.0.0"}})
    if method in ("notifications/initialized", "initialized"):
        return None                      # 通知无返回体
    if method == "ping":
        return reply(_id, {})
    if method == "tools/list":
        return reply(_id, {"tools": TOOLS})
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name not in [t["name"] for t in TOOLS]:
            return reply(_id, error={"code": -32602, "message": "Unknown tool: %s" % name})
        if name == "quote":
            hit = INDEX.get(json.dumps(args, sort_keys=True))
            if hit is not None:
                return reply(_id, {"content": [{"type": "text",
                                                "text": json.dumps(hit, ensure_ascii=False)}],
                                   "isError": False})
            return reply(_id, {"content": [{"type": "text", "text": NOT_DEPLOYED}],
                               "isError": True})
        return reply(_id, {"content": [{"type": "text", "text": NOT_DEPLOYED}], "isError": True})
    return reply(_id, error={"code": -32601, "message": "Method not found: %s" % method})


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as e:
            reply(None, error={"code": -32700, "message": "Parse error: %s" % e})
            continue
        handle(req)


if __name__ == "__main__":
    main()