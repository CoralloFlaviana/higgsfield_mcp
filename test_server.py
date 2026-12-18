"""Offline smoke test: checks tools are registered and credentials resolve.

Run: python test_server.py   (no network, no real credentials needed)
For a live call, set HF_KEY (or HF_API_KEY + HF_API_SECRET) and use --live.
"""

import asyncio
import os
import sys

EXPECTED = {
    "run_model", "generate_image", "get_request_status",
    "wait_for_request", "cancel_request", "upload_media",
}


async def main(live: bool) -> int:
    if not live:
        os.environ.setdefault("HF_API_KEY", "dummy")
        os.environ.setdefault("HF_API_SECRET", "dummy")
    from higgsfield_mcp import server

    names = {t.name for t in await server.list_tools()}
    assert names == EXPECTED, f"unexpected tools: {names ^ EXPECTED}"
    print("OK tools:", ", ".join(sorted(names)))

    server.create_http_app()
    print("OK http app")

    if live:
        out = await server.call_tool("generate_image", {
            "prompt": "A serene lake at sunset with mountains",
            "timeout_seconds": 180,
        })
        print(out[0].text)
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main("--live" in sys.argv)))
