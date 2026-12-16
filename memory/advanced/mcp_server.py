"""Semantic search MCP server (ChromaDB): search_vault, plus search_images when the image
packages are installed. The smart router (smart_router_mcp_server.py) is the one ECX
registers; this server is here for clients that want plain vector search only.

    ECX_VAULT=~/vault ~/.ecx/venv/bin/python memory/advanced/mcp_server.py
"""
import shared

SEARCH_VAULT = {
    "name": "search_vault",
    "description": "Semantic search over the notes vault. Returns the most relevant note excerpts with their paths.",
    "inputSchema": {"type": "object", "properties": {"query": {"type": "string", "description": "What to search for"}},
                    "required": ["query"]},
}
SEARCH_IMAGES = {
    "name": "search_images",
    "description": "Search the vault's images, screenshots and PDF pages by describing what is in them (CLIP). "
                   "Returns file paths, PDF page numbers and the notes each image appears in.",
    "inputSchema": {"type": "object", "properties": {"query": {"type": "string", "description": "What the image shows"}},
                    "required": ["query"]},
}


def tools():
    return [SEARCH_VAULT] + ([SEARCH_IMAGES] if shared.images_available() else [])


async def handle(msg):
    method, mid = msg.get("method"), msg.get("id")
    if method == "initialize":
        return shared.initialize(mid, "vault-rag")
    if method == "tools/list":
        return shared.reply(mid, {"tools": tools()})
    if method == "tools/call":
        params = msg.get("params", {})
        name, query = params.get("name"), params.get("arguments", {}).get("query", "")
        if name not in ("search_vault", "search_images"):
            return shared.reply(mid, error=f"Unknown tool: {name}")
        try:
            text = (shared.search_text if name == "search_vault" else shared.search_images)(query)
        except Exception as e:
            text = f"Error: {e}. Has the index been built? Run: python3 scripts/ecx_advanced.py reindex --force"
        return shared.text_result(mid, text)
    return shared.reply(mid, error=f"Method not found: {method}")


if __name__ == "__main__":
    shared.serve(handle)
