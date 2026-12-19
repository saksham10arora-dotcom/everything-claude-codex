"""Exercise MCP framing and installer rollback without touching the live vault."""

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

import test_install_flow


class MemoryMCP(unittest.TestCase):
    def setUp(self):
        self.installation = test_install_flow.InstallFlow()
        self.installation.setUp()
        self.addCleanup(self.installation.doCleanups)

    def test_protocol_and_vault_scope(self):
        vault = self.installation.vault
        notes = vault / ".remember"
        notes.mkdir(parents=True)
        (notes / "hot.md").write_text("apple from the vault", encoding="utf-8")
        outside = self.installation.home / "outside.md"
        outside.write_text("apple outside the vault", encoding="utf-8")
        if os.name != "nt":
            (vault / "alias.md").symlink_to(outside)
        requests = [
            {"id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}},
            {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/list"},
            {"id": 3, "method": "tools/call", "params": {"name": "search_notes",
                                                        "arguments": {"query": "apple"}}},
            {"id": 4, "method": "tools/call", "params": {"name": "read_memory",
                                                        "arguments": {"note": "../outside"}}},
        ]
        result = subprocess.run(
            [sys.executable, test_install_flow.ROOT / "agent-sync/ecx_memory.py"],
            env={**self.installation.env, "ECX_VAULT": str(vault)},
            input="".join(json.dumps({"jsonrpc": "2.0", **item}) + "\n" for item in requests),
            capture_output=True, text=True, check=True, timeout=10,
        )
        init, listing, matches, denied = map(json.loads, result.stdout.splitlines())
        self.assertEqual(init["result"]["protocolVersion"], "2024-11-05")
        self.assertEqual(len(listing["result"]["tools"]), 4)
        self.assertEqual(matches["result"]["content"][0]["text"], ".remember/hot.md:1: apple from the vault")
        self.assertTrue(denied["result"]["isError"])

    def test_reads_requests_as_utf8(self):
        vault = self.installation.vault
        vault.mkdir(parents=True, exist_ok=True)
        (vault / "places.md").write_text("caf\u00e9 on the corner", encoding="utf-8")
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": "search_notes", "arguments": {"query": "caf\u00e9"}}}
        result = subprocess.run(
            [sys.executable, test_install_flow.ROOT / "agent-sync/ecx_memory.py"],
            env={**self.installation.env, "ECX_VAULT": str(vault), "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"},
            input=json.dumps(request, ensure_ascii=False).encode("utf-8") + b"\n",
            capture_output=True, check=True, timeout=10,
        )
        self.assertEqual(json.loads(result.stdout)["result"]["content"][0]["text"], "places.md:1: caf\u00e9 on the corner")

    @unittest.skipIf(os.name == "nt", "POSIX shell installer")
    def test_install_and_remove_only_owned_entries(self):
        inst = self.installation
        cursor = inst.home / ".cursor/mcp.json"
        windsurf = inst.home / ".codeium/windsurf/mcp_config.json"
        cursor.parent.mkdir()
        original = {"mcpServers": {"other": {"command": "other"}}}
        cursor.write_text(json.dumps(original), encoding="utf-8")
        inst.install("--with-mcp", "--dry-run")
        self.assertFalse(windsurf.exists())
        inst.install("--with-mcp")
        for path in (cursor, windsurf):
            entry = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]["ecx-memory"]
            self.assertTrue(Path(entry["args"][0]).is_file())
            self.assertEqual(entry["env"]["ECX_VAULT"], str(inst.vault))
        self.assertEqual(json.loads(Path(str(cursor) + ".ecx-bak").read_text(encoding="utf-8")), original)
        inst.invoke("--uninstall", "--vault", inst.vault)
        self.assertEqual(json.loads(cursor.read_text(encoding="utf-8")), original)
        self.assertFalse(windsurf.exists())
