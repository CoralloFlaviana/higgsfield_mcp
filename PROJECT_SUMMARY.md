# Project summary: higgsfield-mcp

MCP server for Higgsfield, built on the official `higgsfield-client` SDK (`https://api.higgsfield.ai`).

- `src/higgsfield_mcp/server.py`: tools, stdio and streamable-HTTP transports (`/mcp`, `/healthz`).
- Credentials: `HF_KEY` or `HF_API_KEY` + `HF_API_SECRET` (legacy `HIGGSFIELD_*` accepted).
- Tools: `run_model`, `generate_image`, `get_request_status`, `wait_for_request`, `cancel_request`, `upload_media`.
- The SDK is generic: models are addressed by path (e.g. `bytedance/seedream/v4/text-to-image`), not by dedicated endpoints.
- `mcp` is pinned `<2` because 2.x removed the decorator API used here.
- Can be registered as an external MCP in Mediaflow's catalog (streamable-http, port 8000, `/mcp`, `/healthz`).
