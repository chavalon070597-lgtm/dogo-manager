"""Shared-memory backends for DOGO MANAGER.

Two backends implement the same tiny interface:

* ``LocalMemory``  - JSON file on disk. Zero dependencies, used for the demo
  and for offline development.
* ``MekoMemory``   - talks to a Meko MCP endpoint over HTTP (JSON-RPC).
  Requires the ``MEKO_API_KEY`` environment variable (created by the account
  owner in the Meko portal, Settings > API Keys). No key is ever hard-coded.

The Meko client discovers the server's tools with ``tools/list`` at runtime
and maps them by name, so it does not depend on one exact tool spelling.
"""
from __future__ import annotations

import json
import os
import time
import urllib.request
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Memory:
    text: str
    author: str                 # which agent learned it
    tags: list[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    created_at: float = field(default_factory=time.time)


class LocalMemory:
    """Shared memory backed by a JSON file (demo / offline mode)."""

    def __init__(self, path: str | Path = "dogo_memory.json"):
        self.path = Path(path)
        self._items: list[Memory] = []
        if self.path.exists():
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            self._items = [Memory(**row) for row in raw]

    def add(self, text: str, author: str, tags: list[str] | None = None) -> Memory:
        item = Memory(text=text, author=author, tags=tags or [])
        self._items.append(item)
        self.path.write_text(
            json.dumps([asdict(i) for i in self._items], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return item

    def search(self, query: str, limit: int = 5) -> list[Memory]:
        words = {w.lower().strip(".,¡!¿?") for w in query.split() if len(w) > 2}
        scored = []
        for item in self._items:
            haystack = (item.text + " " + " ".join(item.tags)).lower()
            score = sum(1 for w in words if w in haystack)
            if score:
                scored.append((score, item.created_at, item))
        scored.sort(reverse=True)
        return [item for _, _, item in scored[:limit]]

    def all(self) -> list[Memory]:
        return list(self._items)


class MekoMemory:
    """Shared memory backed by Meko (YugabyteDB) over its MCP endpoint.

    Configuration (environment variables only):
      MEKO_API_KEY   required, created by the owner in the Meko portal
      MEKO_MCP_URL   default https://mcp.mekodata.ai/mcp
      MEKO_DATAPACK  optional datapack name/id to scope memories
    """

    def __init__(self, api_key: str | None = None, url: str | None = None,
                 datapack: str | None = None, timeout: int = 30):
        self.api_key = api_key or os.environ.get("MEKO_API_KEY", "")
        if not self.api_key:
            raise RuntimeError(
                "MEKO_API_KEY is not set. The account owner must create a key "
                "in the Meko portal (Settings > API Keys) and export it; "
                "never commit it to the repo."
            )
        self.url = url or os.environ.get("MEKO_MCP_URL", "https://mcp.mekodata.ai/mcp")
        self.datapack = datapack or os.environ.get("MEKO_DATAPACK", "")
        self.timeout = timeout
        self._tools: dict[str, str] | None = None
        self._next_id = 1

    # -- low level JSON-RPC over HTTP -------------------------------------
    def _rpc(self, method: str, params: dict) -> dict:
        payload = {"jsonrpc": "2.0", "id": self._next_id, "method": method, "params": params}
        self._next_id += 1
        request = urllib.request.Request(
            self.url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "Authorization": f"Bearer {self.api_key}",
                "User-Agent": "dogo-manager/0.1",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            body = response.read().decode("utf-8", "replace")
        # MCP HTTP servers may answer with plain JSON or an SSE stream.
        for line in body.splitlines():
            line = line.strip()
            if line.startswith("data:"):
                line = line[5:].strip()
            if line.startswith("{"):
                parsed = json.loads(line)
                if "error" in parsed:
                    raise RuntimeError(f"Meko MCP error: {parsed['error']}")
                return parsed.get("result", {})
        raise RuntimeError(f"Unexpected Meko MCP response: {body[:200]}")

    def _tool_map(self) -> dict[str, str]:
        """Discover tools once and map our operations onto server tool names."""
        if self._tools is None:
            result = self._rpc("tools/list", {})
            names = [t.get("name", "") for t in result.get("tools", [])]
            def pick(*needles: str) -> str:
                for needle in needles:
                    for name in names:
                        if needle in name.lower():
                            return name
                return ""
            self._tools = {
                "add": pick("add_memory", "memory_add", "add"),
                "search": pick("context_search", "memory_search", "search"),
                "list_datapacks": pick("datapack_list", "list_datapack"),
            }
            missing = [k for k in ("add", "search") if not self._tools[k]]
            if missing:
                raise RuntimeError(
                    f"Meko server did not expose tools for {missing}; "
                    f"available tools: {names}"
                )
        return self._tools

    def _call(self, operation: str, arguments: dict) -> dict:
        if self.datapack:
            arguments.setdefault("datapack", self.datapack)
        return self._rpc("tools/call", {"name": self._tool_map()[operation],
                                        "arguments": arguments})

    # -- same interface as LocalMemory ------------------------------------
    def add(self, text: str, author: str, tags: list[str] | None = None) -> Memory:
        item = Memory(text=text, author=author, tags=tags or [])
        self._call("add", {"text": f"[{author}] {text}", "tags": item.tags,
                           "metadata": {"author": author, "source": "dogo-manager"}})
        return item

    def search(self, query: str, limit: int = 5) -> list[Memory]:
        result = self._call("search", {"query": query, "limit": limit})
        memories: list[Memory] = []
        for block in result.get("content", []):
            text = block.get("text", "") if isinstance(block, dict) else str(block)
            if text:
                memories.append(Memory(text=text, author="meko"))
        return memories[:limit]

    def healthcheck(self) -> dict:
        """Verify the key/endpoint by listing datapacks (read-only)."""
        tools = self._tool_map()
        if tools["list_datapacks"]:
            return self._rpc("tools/call", {"name": tools["list_datapacks"],
                                            "arguments": {}})
        return {"tools": tools}
