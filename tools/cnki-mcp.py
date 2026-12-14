#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""CNKI MCP 客户端（MCP over HTTP，JSON-RPC）

用法：
  python cnki-mcp.py --url https://mcp.cnki.net/mcp/<serviceCode> --key <KEY> --list
  python cnki-mcp.py --url ... --key ... --call <toolName> --args '{"query":"多汗 中医","limit":20}'

流程：initialize → notifications/initialized → tools/list → tools/call
兼容 application/json 与 text/event-stream 两种响应。
"""
import argparse
import io
import json
import sys
import urllib.request
import urllib.error

UA = "cnki-mcp-client/1.0"
PROTO = "2024-11-05"


def post(url, key, payload, session_id=None):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": UA,
        "X-MCP-Key": key,
        "Authorization": "Bearer " + key,
    }
    if session_id:
        headers["Mcp-Session-Id"] = session_id
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            sid = resp.headers.get("Mcp-Session-Id") or resp.headers.get("mcp-session-id")
            return resp.status, raw, sid
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        return e.code, body, None
    except Exception as e:
        return -1, str(e), None


def parse_body(raw):
    """解析 JSON 或 SSE data: 行"""
    raw = raw.strip()
    if not raw:
        return None
    if raw.startswith("{"):
        try:
            return json.loads(raw)
        except Exception:
            return {"_raw": raw[:2000]}
    out = []
    for line in raw.split("\n"):
        line = line.strip()
        if line.startswith("data:"):
            chunk = line[5:].strip()
            if chunk and chunk != "[DONE]":
                try:
                    out.append(json.loads(chunk))
                except Exception:
                    pass
    if not out:
        return {"_raw": raw[:2000]}
    return out[-1]


def rpc(url, key, method, params=None, rid=1, session_id=None, notify=False):
    payload = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        payload["params"] = params
    if not notify:
        payload["id"] = rid
    status, raw, sid = post(url, key, payload, session_id)
    if notify:
        return status, None, sid
    return status, parse_body(raw), sid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True, help="https://mcp.cnki.net/mcp/<serviceCode>")
    ap.add_argument("--key", required=True, help="X-MCP-Key 的值")
    ap.add_argument("--list", action="store_true", help="只列工具")
    ap.add_argument("--call", help="工具名")
    ap.add_argument("--args", default="{}", help="工具参数 JSON")
    ap.add_argument("--args-file", help="从文件读参数 JSON（避免 shell 引号问题）")
    ap.add_argument("--raw", action="store_true", help="打印原始响应")
    a = ap.parse_args()

    print("① initialize ...", file=sys.stderr)
    st, body, sid = rpc(a.url, a.key, "initialize", {
        "protocolVersion": PROTO,
        "capabilities": {},
        "clientInfo": {"name": "dsh-cnki", "version": "1.0"},
    })
    print(f"   status={st} session={sid}", file=sys.stderr)
    if a.raw or st != 200:
        print(json.dumps(body, ensure_ascii=False, indent=2)[:3000])
    if st != 200:
        print(f"\n初始化失败（HTTP {st}）：密钥/服务代码可能有误，或服务未开通。", file=sys.stderr)
        return 1

    rpc(a.url, a.key, "notifications/initialized", {}, session_id=sid, notify=True)

    print("② tools/list ...", file=sys.stderr)
    st2, body2, _ = rpc(a.url, a.key, "tools/list", {}, rid=2, session_id=sid)
    tools = []
    if isinstance(body2, dict):
        tools = (body2.get("result") or {}).get("tools") or []
    print(f"   工具数={len(tools)}", file=sys.stderr)
    for t in tools:
        print(f"   - {t.get('name')}: {str(t.get('description'))[:90]}")

    if a.list or not a.call:
        if a.raw:
            print(json.dumps(body2, ensure_ascii=False, indent=2)[:30000])
        return 0

    raw_args = a.args
    if a.args_file:
        raw_args = io.open(a.args_file, encoding="utf-8").read()
    try:
        args = json.loads(raw_args)
    except Exception as e:
        print(f"--args 不是合法 JSON: {e}", file=sys.stderr)
        return 2

    print(f"③ tools/call {a.call} ...", file=sys.stderr)
    st3, body3, _ = rpc(a.url, a.key, "tools/call",
                        {"name": a.call, "arguments": args}, rid=3, session_id=sid)
    print(json.dumps(body3, ensure_ascii=False, indent=2)[:8000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
