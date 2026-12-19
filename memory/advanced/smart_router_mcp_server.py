"""The advanced memory MCP server ECX registers for Claude Code and Codex. One tool,
smart_search_vault, routes each query: factual lookups go to semantic search (ChromaDB),
"how does X relate to Y" questions go to the knowledge graph (LightRAG through Ollama), and
anything in between gets both. Without Ollama, or before the graph is built, every query
falls back to semantic search. With the image packages installed it also offers search_images.

    ECX_VAULT=~/vault ~/.ecx/venv/bin/python memory/advanced/smart_router_mcp_server.py
"""
import re

import shared

GRAPH_SIGNALS = re.compile(
    r"\b(how does|relate[sd]? to|relationship|connected|impact of|compare|across|between|depend|"
    r"influence|cause|effect|why does|explain how|link between|interplay|contrast)\b", re.I)
VECTOR_SIGNALS = re.compile(
    r"\b(find|exact|where is|what is|show me|definition|syntax|example|snippet|code for|list|"
    r"give me|tell me about|what does)\b", re.I)


def classify(query):
    g, v = len(GRAPH_SIGNALS.findall(query)), len(VECTOR_SIGNALS.findall(query))
    return "graph" if g > v else "vector" if v > g else "hybrid"


SMART_SEARCH = {
    "name": "smart_search_vault",
    "description": "Search the notes vault. Routes automatically: semantic search for factual lookups, the "
                   "knowledge graph for how-things-relate questions, both when unclear. Use this as the main "
                   "vault search tool. force_mode: auto (default), vector, graph, hybrid.",
    "inputSchema": {"type": "object", "properties": {
        "query": {"type": "string"},
        "force_mode": {"type": "string", "enum": ["auto", "vector", "graph", "hybrid"], "default": "auto"}},
        "required": ["query"]},
}
SEARCH_IMAGES = {
    "name": "search_images",
    "description": "Search the vault's images, screenshots and PDF pages by describing what is in them (CLIP).",
    "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
}

_rag = None


async def graph_search(query, mode="hybrid"):
    global _rag
    from lightrag import QueryParam
    if _rag is None:
        _rag = await shared.build_rag()
    result = await _rag.aquery(query, param=QueryParam(mode=mode))
    return result if isinstance(result, str) else str(result)


async def smart_search(query, force="auto"):
    mode = classify(query) if force == "auto" else force
    note = ""
    if mode in ("graph", "hybrid") and not shared.graph_ready():
        note = " (knowledge graph not available: Ollama is not running or the graph is not built yet)"
        mode = "vector"
    parts = [f"[Router: {mode}{note}]"]
    if mode in ("vector", "hybrid"):
        try:
            parts.append("## Semantic results\n" + shared.search_text(query))
        except Exception as e:
            parts.append(f"## Semantic search error\n{e}. Has the first index finished? See ~/.ecx/advanced-index.log")
    if mode in ("graph", "hybrid"):
        try:
            parts.append("## Knowledge graph results\n" + await graph_search(query))
        except Exception as e:
            parts.append(f"## Knowledge graph error\n{e}")
    return "\n\n".join(parts)


async def handle(msg):
    method, mid = msg.get("method"), msg.get("id")
    if method == "initialize":
        return shared.initialize(mid, "ecx-vault-search")
    if method == "tools/list":
        return shared.reply(mid, {"tools": [SMART_SEARCH] + ([SEARCH_IMAGES] if shared.images_available() else [])})
    if method == "tools/call":
        params = msg.get("params", {})
        args = params.get("arguments", {})
        if params.get("name") == "smart_search_vault":
            return shared.text_result(mid, await smart_search(args.get("query", ""), args.get("force_mode", "auto")))
        if params.get("name") == "search_images":
            try:
                text = shared.search_images(args.get("query", ""))
            except Exception as e:
                text = f"Error: {e}. Has the image index been built? See ~/.ecx/advanced-index.log"
            return shared.text_result(mid, text)
        return shared.reply(mid, error="Unknown tool")
    return shared.reply(mid, error=f"Method not found: {method}")


if __name__ == "__main__":
    shared.serve(handle)
