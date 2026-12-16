"""Knowledge graph MCP server (LightRAG through Ollama): graph_search_vault. The smart router
(smart_router_mcp_server.py) is the one ECX registers; this one is for graph search alone.

    ECX_VAULT=~/vault ~/.ecx/venv/bin/python memory/advanced/lightrag_mcp_server.py
"""
import shared

TOOLS = [{
    "name": "graph_search_vault",
    "description": "Knowledge graph search over the notes vault (LightRAG). Better than keyword search for "
                   "multi-hop questions such as 'how does X relate to Y'. mode: hybrid (default), local, global, naive.",
    "inputSchema": {"type": "object", "properties": {
        "query": {"type": "string"},
        "mode": {"type": "string", "enum": ["hybrid", "local", "global", "naive"], "default": "hybrid"}},
        "required": ["query"]},
}]

_rag = None


async def graph_search(query, mode="hybrid"):
    global _rag
    from lightrag import QueryParam
    if _rag is None:
        _rag = await shared.build_rag()
    result = await _rag.aquery(query, param=QueryParam(mode=mode))
    return result if isinstance(result, str) else str(result)


async def handle(msg):
    method, mid = msg.get("method"), msg.get("id")
    if method == "initialize":
        return shared.initialize(mid, "vault-graph")
    if method == "tools/list":
        return shared.reply(mid, {"tools": TOOLS})
    if method == "tools/call":
        params = msg.get("params", {})
        if params.get("name") != "graph_search_vault":
            return shared.reply(mid, error="Unknown tool")
        args = params.get("arguments", {})
        try:
            text = await graph_search(args.get("query", ""), args.get("mode", "hybrid"))
        except Exception as e:
            text = f"Error: {e}. Is Ollama running?"
        return shared.text_result(mid, text)
    return shared.reply(mid, error=f"Method not found: {method}")


if __name__ == "__main__":
    shared.serve(handle)
