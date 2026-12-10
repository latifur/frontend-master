"""Bounded MCP stdio tool discovery for locally installed, reviewed recipes."""
import asyncio
import json
import os
import signal
import subprocess


async def discover(argv, cwd, seconds=12):
    kwargs = {"start_new_session": True} if os.name != "nt" else {"creationflags": subprocess.CREATE_NO_WINDOW}
    process = await asyncio.create_subprocess_exec(
        *argv, cwd=cwd, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL, limit=4 * 1024 * 1024, **kwargs)

    async def send(message):
        process.stdin.write((json.dumps({"jsonrpc": "2.0", **message}) + "\n").encode())
        await process.stdin.drain()

    async def request(number, method, params):
        await send({"id": number, "method": method, "params": params})
        while line := await process.stdout.readline():
            frame = json.loads(line)
            if not isinstance(frame, dict) or frame.get("jsonrpc") != "2.0":
                raise ValueError("Invalid MCP response")
            if "method" in frame:
                if "id" in frame:
                    await send({"id": frame["id"], "error": {"code": -32601, "message": "Unsupported client request"}})
                continue
            if frame.get("id") == number:
                if not isinstance(frame.get("result"), dict):
                    raise ValueError(f"{method} failed; inspect host MCP logs")
                return frame["result"]
        raise ValueError(f"Server closed stdout during {method}")

    try:
        async with asyncio.timeout(seconds):
            version = "2025-06-18"
            info = await request(1, "initialize", {"protocolVersion": version, "capabilities": {},
                                 "clientInfo": {"name": "frontend-master-doctor", "version": "1.0"}})
            if info.get("protocolVersion") not in (version, "2025-03-26", "2024-11-05", "2025-11-25"):
                raise ValueError("Unsupported negotiated MCP protocol")
            if "tools" not in info.get("capabilities", {}):
                raise ValueError("Server does not advertise tools")
            await send({"method": "notifications/initialized"})
            names, cursor, seen = set(), None, set()
            for number in range(2, 102):
                result = await request(number, "tools/list", {"cursor": cursor} if cursor else {})
                if not isinstance(result.get("tools"), list):
                    raise ValueError("Invalid tools/list result")
                names.update(t["name"] for t in result["tools"] if isinstance(t, dict) and isinstance(t.get("name"), str))
                cursor = result.get("nextCursor")
                if not cursor:
                    return names
                if not isinstance(cursor, str) or cursor in seen:
                    raise ValueError("Invalid tools/list cursor")
                seen.add(cursor)
            raise ValueError("MCP pagination limit reached")
    finally:
        process.stdin.close()
        try:
            await asyncio.wait_for(process.wait(), 1)
        except TimeoutError:
            if os.name == "nt":
                # Include descendants of npm .cmd launchers and language servers.
                killer = await asyncio.create_subprocess_exec(
                    os.path.join(os.environ["SystemRoot"], "System32", "taskkill.exe"),
                    "/PID", str(process.pid), "/T", "/F", stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
                await killer.wait()
            else:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            if process.returncode is None:
                try:
                    process.kill()
                except ProcessLookupError:
                    pass
            await process.wait()
