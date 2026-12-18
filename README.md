# Higgsfield MCP

MCP server for Higgsfield, built on the official [`higgsfield-client`](https://github.com/higgsfield-ai/higgsfield-client) SDK.

## Credentials
Higgsfield keys are a pair `key-id:key-secret`. Set either:
- `HF_KEY=<key-id>:<key-secret>`, or
- `HF_API_KEY` + `HF_API_SECRET` (legacy `HIGGSFIELD_API_KEY` + `HIGGSFIELD_SECRET` also work).

## Run
```bash
pip install -e .
higgsfield-mcp                      # streamable HTTP on :8000  (/mcp, /healthz)
higgsfield-mcp --transport stdio    # stdio
```

## Tools
| Tool | Purpose |
|---|---|
| `run_model(application, arguments, wait, timeout_seconds, webhook_url)` | Run any model, e.g. `bytedance/seedream/v4/text-to-image` |
| `generate_image(prompt, ...)` | Text-to-image shortcut (Seedream v4 by default) |
| `get_request_status(request_id)` | Status/result without waiting |
| `wait_for_request(request_id)` | Wait for completion |
| `cancel_request(request_id)` | Cancel a queued request |
| `upload_media(source_url \| data_base64)` | Upload an input file, returns a public URL |
