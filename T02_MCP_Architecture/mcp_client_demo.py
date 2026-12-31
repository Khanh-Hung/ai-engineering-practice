"""Real MCP Client over `stdio` demonstrating Host -> Client -> Server communication (T02).

Spawns `issue_mcp_server.py` as a subprocess, runs full JSON-RPC 2.0 capability negotiation,
discovers & invokes all 3 server primitives (tools, resources, prompts), and saves the real
session transcript to `evidence/mcp_client_session.log`.

Usage:
    python mcp_client_demo.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
SERVER_SCRIPT = ROOT / "issue_mcp_server.py"


class StdioMCPClient:
    def __init__(self, server_script: Path) -> None:
        self.proc = subprocess.Popen(
            [sys.executable, str(server_script)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        self._next_id = 1

    def request(self, method: str, params: dict | None = None) -> dict:
        req_id = self._next_id
        self._next_id += 1
        frame = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}}
        assert self.proc.stdin is not None and self.proc.stdout is not None
        self.proc.stdin.write(json.dumps(frame, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()
        raw = self.proc.stdout.readline()
        return json.loads(raw)

    def notify(self, method: str, params: dict | None = None) -> None:
        frame = {"jsonrpc": "2.0", "method": method, "params": params or {}}
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(frame, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()

    def close(self) -> str:
        assert self.proc.stdin is not None and self.proc.stderr is not None
        self.proc.stdin.close()
        stderr_logs = self.proc.stderr.read()
        self.proc.wait(timeout=5)
        return stderr_logs


def main() -> int:
    client = StdioMCPClient(SERVER_SCRIPT)
    log: list[str] = ["=== T02 Real MCP Client <-> Server Session (JSON-RPC 2.0 over stdio) ===", ""]

    # 1. Capability negotiation
    init_res = client.request(
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {"roots": {"listChanged": False}},
            "clientInfo": {"name": "local-demo-mcp-client", "version": "1.0.0"},
        },
    )
    client.notify("notifications/initialized")
    log.append("1. [initialize] Capability negotiation:")
    log.append(f"   serverInfo={init_res['result']['serverInfo']} | capabilities={init_res['result']['capabilities']}")

    # 2. Discover all 3 server primitives
    tools_res = client.request("tools/list")
    resources_res = client.request("resources/list")
    prompts_res = client.request("prompts/list")
    log.append(f"2. [tools/list]     {[t['name'] for t in tools_res['result']['tools']]}")
    log.append(f"3. [resources/list] {[r['uri'] for r in resources_res['result']['resources']]}")
    log.append(f"4. [prompts/list]   {[p['name'] for p in prompts_res['result']['prompts']]}")
    log.append("")

    # 3. Call tools (valid search, valid get, invalid limit -> isError=True)
    call_search = client.request("tools/call", {"name": "search_issues", "arguments": {"query": "CSV"}})
    call_get = client.request("tools/call", {"name": "get_issue", "arguments": {"issue_id": "ISS-102"}})
    call_bad = client.request("tools/call", {"name": "search_issues", "arguments": {"query": "CSV", "limit": 999}})
    log.append(f"5. [tools/call search_issues('CSV')] -> {call_search['result']}")
    log.append(f"6. [tools/call get_issue('ISS-102')] -> {call_get['result']}")
    log.append(f"7. [tools/call invalid limit=999]    -> {call_bad['result']}")
    log.append("")

    # 4. Read a resource & fetch a prompt
    res_schema = client.request("resources/read", {"uri": "issues://schema"})
    pr_triage = client.request("prompts/get", {"name": "triage_issue", "arguments": {"issue_id": "ISS-102"}})
    log.append(f"8. [resources/read issues://schema]  -> {res_schema['result']['contents'][0]['text']}")
    log.append(f"9. [prompts/get triage_issue]        -> {pr_triage['result']['messages'][0]['content']['text']}")
    log.append("")

    stderr_logs = client.close()
    log.append("=== Server stderr logs (cleanly separated from JSON-RPC stdout) ===")
    log.append(stderr_logs.strip())

    # Assertions
    search_payload = json.loads(call_search["result"]["content"][0]["text"])
    ok = (
        init_res["result"]["serverInfo"]["name"] == "issue-search-mcp-server"
        and search_payload["count"] == 2
        and call_get["result"]["isError"] is False
        and call_bad["result"]["isError"] is True
        and len(res_schema["result"]["contents"]) == 1
        and "ISS-102" in pr_triage["result"]["messages"][0]["content"]["text"]
    )
    log.append(f"\nT02 MCP Client-Server Check: {'PASS' if ok else 'FAIL'}")

    out_text = "\n".join(log) + "\n"
    ev_dir = ROOT / "evidence"
    ev_dir.mkdir(parents=True, exist_ok=True)
    (ev_dir / "mcp_client_session.log").write_text(out_text, encoding="utf-8")
    print(out_text)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
