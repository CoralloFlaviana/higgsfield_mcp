# Testing

## Offline smoke test (no credentials, no network)
```bash
pip install -e .
python test_server.py
```
Checks that the 6 tools are registered and the HTTP app builds. `./setup_test.sh` does both steps.

## Live test
```bash
HF_KEY=<key-id>:<key-secret> python test_server.py --live
```
Runs `generate_image` end to end and prints the result JSON (this consumes credits).

## Manual HTTP check
```bash
higgsfield-mcp &
curl http://localhost:8000/healthz
curl -s http://localhost:8000/mcp -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}'
```

## Interactive
`npx @modelcontextprotocol/inspector python -m higgsfield_mcp.server --transport stdio`
