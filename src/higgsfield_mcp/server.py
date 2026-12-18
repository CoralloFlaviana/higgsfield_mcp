"""MCP server for Higgsfield AI, built on the official ``higgsfield-client`` SDK."""

import argparse
import asyncio
import base64
import contextlib
import json
import os
from typing import Any, Optional

import httpx
from dotenv import load_dotenv
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.types import TextContent, Tool
from starlette.responses import JSONResponse, PlainTextResponse

import higgsfield_client
from higgsfield_client import AsyncClient

load_dotenv()

app = Server("higgsfield-mcp")

DEFAULT_IMAGE_MODEL = "higgsfield-ai/soul/v2/standard"
DEFAULT_WAIT_SECONDS = 300

_client: Optional[AsyncClient] = None


def resolve_credentials() -> str:
    """Return the "key-id:key-secret" string.

    Accepted env vars, in order: HF_KEY, HF_API_KEY + HF_API_SECRET,
    HIGGSFIELD_API_KEY + HIGGSFIELD_SECRET (legacy names of this server).
    HIGGSFIELD_API_KEY alone is accepted if it already has the "id:secret" form.
    """
    if os.getenv("HF_KEY"):
        return os.environ["HF_KEY"]
    key = os.getenv("HF_API_KEY") or os.getenv("HIGGSFIELD_API_KEY")
    secret = os.getenv("HF_API_SECRET") or os.getenv("HIGGSFIELD_SECRET")
    if key and secret:
        return f"{key}:{secret}"
    if key and ":" in key:
        return key
    raise ValueError(
        "Higgsfield credentials missing: set HF_KEY=<id>:<secret>, or HF_API_KEY and HF_API_SECRET."
    )


def get_client() -> AsyncClient:
    global _client
    if _client is None:
        _client = AsyncClient(api_key=resolve_credentials())
    return _client


def _text(data: Any) -> list[TextContent]:
    if not isinstance(data, str):
        data = json.dumps(data, indent=2, ensure_ascii=False, default=str)
    return [TextContent(type="text", text=data)]


async def _raw_status(request_id: str) -> dict:
    """Fetch the raw status/result JSON of a request without waiting."""
    ctrl = get_client().get_request_controller(request_id)
    response = await ctrl._transport.request("GET", ctrl.status_url)
    return response.json()


async def _run(application: str, arguments: dict, wait: bool, timeout: float,
               webhook_url: Optional[str]) -> dict:
    ctrl = await get_client().submit(application, arguments, webhook_url=webhook_url)
    if not wait:
        return {"request_id": ctrl.request_id, "status": "submitted"}
    try:
        return await asyncio.wait_for(ctrl.get(), timeout=timeout)
    except asyncio.TimeoutError:
        return {
            "request_id": ctrl.request_id,
            "status": "still_running",
            "note": f"Not finished after {timeout}s. Use get_request_status with this request_id.",
        }


@app.list_tools()
async def list_tools() -> list[Tool]:
    wait_props = {
        "wait": {"type": "boolean", "default": True,
                 "description": "Wait for completion (true) or return the request_id immediately (false)."},
        "timeout_seconds": {"type": "number", "default": DEFAULT_WAIT_SECONDS,
                            "description": "Max seconds to wait when wait=true."},
        "webhook_url": {"type": "string", "description": "Optional webhook called on completion."},
    }
    return [
        Tool(
            name="run_model",
            description=(
                "Run any Higgsfield model/application (image, video, speech, ...). "
                "'application' is the model path, e.g. 'higgsfield-ai/soul/v2/standard'; "
                "'arguments' is the JSON body that model expects. Returns the final result "
                "(with output URLs) or a request_id if wait=false / timed out."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "application": {"type": "string", "description": "Model path"},
                    "arguments": {"type": "object", "description": "Model-specific parameters"},
                    **wait_props,
                },
                "required": ["application", "arguments"],
            },
        ),
        Tool(
            name="generate_image",
            description=(
                f"Text-to-image shortcut (default model {DEFAULT_IMAGE_MODEL}). "
                "Extra model parameters can be passed in 'extra'."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "prompt": {"type": "string"},
                    "model": {"type": "string", "default": DEFAULT_IMAGE_MODEL},
                    "resolution": {"type": "string", "description": "Optional; only sent if set (valid values depend on the model)"},
                    "aspect_ratio": {"type": "string", "default": "1:1"},
                    "extra": {"type": "object", "description": "Additional model arguments"},
                    **wait_props,
                },
                "required": ["prompt"],
            },
        ),
        Tool(
            name="get_request_status",
            description="Get the current status (and result when completed) of a request, without waiting.",
            inputSchema={
                "type": "object",
                "properties": {"request_id": {"type": "string"}},
                "required": ["request_id"],
            },
        ),
        Tool(
            name="wait_for_request",
            description="Wait until a request finishes and return its result.",
            inputSchema={
                "type": "object",
                "properties": {
                    "request_id": {"type": "string"},
                    "timeout_seconds": {"type": "number", "default": DEFAULT_WAIT_SECONDS},
                },
                "required": ["request_id"],
            },
        ),
        Tool(
            name="cancel_request",
            description="Cancel a queued request (fails if processing already started).",
            inputSchema={
                "type": "object",
                "properties": {"request_id": {"type": "string"}},
                "required": ["request_id"],
            },
        ),
        Tool(
            name="upload_media",
            description=(
                "Upload an input file to Higgsfield and get a public URL usable as an image/audio/video "
                "argument. Provide either 'source_url' (downloaded then re-uploaded) or 'data_base64'."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "source_url": {"type": "string"},
                    "data_base64": {"type": "string"},
                    "content_type": {"type": "string",
                                     "description": "MIME type, e.g. image/png (required with data_base64)"},
                },
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    arguments = arguments or {}
    try:
        if name == "run_model":
            return _text(await _run(
                arguments["application"], arguments["arguments"],
                arguments.get("wait", True),
                float(arguments.get("timeout_seconds", DEFAULT_WAIT_SECONDS)),
                arguments.get("webhook_url"),
            ))

        if name == "generate_image":
            args = {
                "prompt": arguments["prompt"],
                "aspect_ratio": arguments.get("aspect_ratio", "1:1"),
                **({"resolution": arguments["resolution"]} if arguments.get("resolution") else {}),
                **(arguments.get("extra") or {}),
            }
            return _text(await _run(
                arguments.get("model", DEFAULT_IMAGE_MODEL), args,
                arguments.get("wait", True),
                float(arguments.get("timeout_seconds", DEFAULT_WAIT_SECONDS)),
                arguments.get("webhook_url"),
            ))

        if name == "get_request_status":
            return _text(await _raw_status(arguments["request_id"]))

        if name == "wait_for_request":
            ctrl = get_client().get_request_controller(arguments["request_id"])
            timeout = float(arguments.get("timeout_seconds", DEFAULT_WAIT_SECONDS))
            try:
                return _text(await asyncio.wait_for(ctrl.get(), timeout=timeout))
            except asyncio.TimeoutError:
                return _text({"request_id": arguments["request_id"], "status": "still_running"})

        if name == "cancel_request":
            await get_client().cancel(arguments["request_id"])
            return _text({"request_id": arguments["request_id"], "status": "cancel_requested"})

        if name == "upload_media":
            if arguments.get("source_url"):
                async with httpx.AsyncClient(follow_redirects=True, timeout=60) as http:
                    resp = await http.get(arguments["source_url"])
                    resp.raise_for_status()
                data = resp.content
                content_type = arguments.get("content_type") or resp.headers.get(
                    "content-type", "application/octet-stream").split(";")[0]
            elif arguments.get("data_base64"):
                if not arguments.get("content_type"):
                    raise ValueError("content_type is required with data_base64")
                data = base64.b64decode(arguments["data_base64"])
                content_type = arguments["content_type"]
            else:
                raise ValueError("Provide source_url or data_base64")
            url = await get_client().upload(data, content_type)
            return _text({"url": url})

        raise ValueError(f"Unknown tool: {name}")

    except higgsfield_client.HiggsfieldClientError as e:
        return _text(f"Higgsfield API Error: {e}")
    except Exception as e:  # noqa: BLE001
        return _text(f"Error: {e}")


async def run_stdio_server():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


def create_http_app():
    """ASGI app exposing MCP over streamable HTTP at /mcp, health at /healthz."""
    session_manager = StreamableHTTPSessionManager(app=app, json_response=True, stateless=True)

    class HiggsfieldHTTPApp:
        async def __call__(self, scope, receive, send):
            if scope["type"] == "lifespan":
                await self.handle_lifespan(receive, send)
                return
            if scope["type"] != "http":
                await PlainTextResponse("Not Found", status_code=404)(scope, receive, send)
                return
            path = scope.get("path", "")
            if path == "/healthz":
                await JSONResponse({"status": "ok", "server": "higgsfield-mcp"})(scope, receive, send)
            elif path in {"/mcp", "/mcp/"}:
                await session_manager.handle_request(scope, receive, send)
            else:
                await PlainTextResponse("Not Found", status_code=404)(scope, receive, send)

        async def handle_lifespan(self, receive, send):
            async with contextlib.AsyncExitStack() as stack:
                while True:
                    message = await receive()
                    if message["type"] == "lifespan.startup":
                        await stack.enter_async_context(session_manager.run())
                        await send({"type": "lifespan.startup.complete"})
                    elif message["type"] == "lifespan.shutdown":
                        await stack.aclose()
                        await send({"type": "lifespan.shutdown.complete"})
                        return

    return HiggsfieldHTTPApp()


def run_http_server(host: str, port: int):
    import uvicorn

    uvicorn.run(create_http_app(), host=host, port=port)


def main():
    parser = argparse.ArgumentParser(description="Higgsfield MCP server")
    parser.add_argument("--transport", choices=["http", "stdio"],
                        default=os.getenv("MCP_TRANSPORT", "http"))
    parser.add_argument("--host", default=os.getenv("HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", "8000")))
    args = parser.parse_args()
    if args.transport == "stdio":
        asyncio.run(run_stdio_server())
    else:
        run_http_server(args.host, args.port)


if __name__ == "__main__":
    main()
