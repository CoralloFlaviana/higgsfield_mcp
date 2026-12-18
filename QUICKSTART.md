# Quickstart

## 1. Get credentials
Create an API key on https://cloud.higgsfield.ai. You get a **key id** and a **key secret**
(the SDK sends them as `Authorization: Key <id>:<secret>`).

## 2. Install
```bash
pip install -e .
```

## 3. Configure
Use one of:
```bash
export HF_KEY="<key-id>:<key-secret>"
# or
export HF_API_KEY="<key-id>"; export HF_API_SECRET="<key-secret>"
```
(`HIGGSFIELD_API_KEY` / `HIGGSFIELD_SECRET` still work.)

## 4. Run
```bash
higgsfield-mcp                      # streamable HTTP, http://localhost:8000/mcp (health: /healthz)
higgsfield-mcp --transport stdio    # stdio, for local MCP clients
```

## 5. Use
Ask your client e.g. "Generate an image of a lake at sunset". It calls `generate_image`
(Seedream v4). For any other model use `run_model` with the model path and its arguments:

```json
{
  "application": "bytedance/seedream/v4/text-to-image",
  "arguments": {"prompt": "A serene lake at sunset", "resolution": "2K", "aspect_ratio": "16:9"}
}
```
Model names and their parameters come from the Higgsfield documentation.

Long jobs: pass `"wait": false` to get a `request_id`, then call `get_request_status` /
`wait_for_request`. To use a local image as input, call `upload_media` and pass the returned URL.
