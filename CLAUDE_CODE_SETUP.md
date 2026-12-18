# Using this server from Claude Code

## stdio (local)
```bash
pip install -e .
claude mcp add higgsfield -e HF_API_KEY=<key-id> -e HF_API_SECRET=<key-secret> -- python -m higgsfield_mcp.server --transport stdio
```
Or in `.mcp.json`:
```json
{
  "mcpServers": {
    "higgsfield": {
      "command": "python",
      "args": ["-m", "higgsfield_mcp.server", "--transport", "stdio"],
      "env": { "HF_API_KEY": "<key-id>", "HF_API_SECRET": "<key-secret>" }
    }
  }
}
```
(Alternatively a single `"HF_KEY": "<key-id>:<key-secret>"`.)

## HTTP (remote / container)
```bash
docker build -t higgsfield-mcp .
docker run -p 8000:8000 -e HF_API_KEY=... -e HF_API_SECRET=... higgsfield-mcp
claude mcp add --transport http higgsfield http://localhost:8000/mcp
```
The endpoint has no authentication of its own: keep it on a private network or behind a proxy.

## Tools
`run_model`, `generate_image`, `get_request_status`, `wait_for_request`, `cancel_request`,
`upload_media` (see README.md).

## Troubleshooting
- `Invalid credentials`: key id/secret wrong, or created for a different Higgsfield API
  (use cloud.higgsfield.ai keys).
- `Higgsfield credentials missing`: none of `HF_KEY`, `HF_API_KEY`+`HF_API_SECRET` set in the server's environment.
- Result still running after the timeout: use `wait_for_request` or `get_request_status` with the returned `request_id`.
