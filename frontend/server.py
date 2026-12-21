"""Production standalone server for Reflex frontend on Vercel / container hosts.
Serves static compiled client assets (with immutable CDN cache headers + gzip)
and the Reflex WebSocket state engine in a single lightweight Uvicorn process.
"""
import os
from pathlib import Path

# Instruct Reflex to mount the pre-compiled frontend static bundle into the ASGI application
os.environ["__REFLEX_MOUNT_FRONTEND_COMPILED_APP"] = "True"
os.environ["ENVIRONMENT"] = os.getenv("ENVIRONMENT", "production")

from frontend.frontend import app

# Calling app() builds the top-level ASGI Starlette app WITH the full lifespan context.
# This starts the BaseStateEventProcessor, token manager, and WebSocket handlers.
api = app()

# Fallback: In case the built bundle was not auto-mounted, ensure static files are served
has_frontend_mount = any(
    getattr(route, "name", "") in ("frontend", "static_frontend")
    for route in getattr(app._api, "routes", [])
)

if not has_frontend_mount:
    from starlette.staticfiles import StaticFiles
    base_dir = Path(__file__).resolve().parent
    static_candidates = [
        base_dir / ".web" / "build" / "client",
        base_dir / ".web" / "_static",
        base_dir / ".web" / "build",
    ]
    for static_dir in static_candidates:
        if static_dir.exists() and (static_dir / "index.html").exists():
            app._api.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static_frontend")
            print(f"Fallback mounted static frontend from {static_dir}", flush=True)
            break


class StaticCacheHeadersMiddleware:
    """Pure ASGI middleware adding edge/browser Cache-Control headers for static assets.
    Content-hashed /assets/* files are cached immutably so Vercel CDN serves them at the edge
    instead of hitting the Python container on every page load.
    """

    def __init__(self, asgi_app):
        self.app = asgi_app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        if path.startswith("/assets/"):
            cache_value = b"public, max-age=31536000, immutable"
        elif path in ("/styles.css", "/glass_interactive.js", "/favicon.svg", "/bg-dark.svg", "/bg-light.svg"):
            cache_value = b"public, max-age=86400, s-maxage=604800, stale-while-revalidate=86400"
        else:
            cache_value = None

        if cache_value is None:
            await self.app(scope, receive, send)
            return

        async def send_with_cache(message):
            if message["type"] == "http.response.start" and message.get("status") == 200:
                headers = [
                    (k, v)
                    for k, v in message.get("headers", [])
                    if k.lower() != b"cache-control"
                ]
                headers.append((b"cache-control", cache_value))
                message = {**message, "headers": headers}
            await send(message)

        await self.app(scope, receive, send_with_cache)


api = StaticCacheHeadersMiddleware(api)

if __name__ == "__main__":
    port = int(os.getenv("PORT", "3000"))
    print(f"Starting production server on 0.0.0.0:{port} with CDN cache headers and WebSocket support...", flush=True)
    try:
        import uvicorn
        uvicorn.run(
            api,
            host="0.0.0.0",
            port=port,
            proxy_headers=True,
            forwarded_allow_ips="*",
            ws_ping_interval=25,
            ws_ping_timeout=30,
            access_log=False,
        )
    except ImportError:
        import granian
        from granian.constants import Interfaces
        print("Uvicorn not found, running with Granian engine...", flush=True)
        granian.Granian(api, address="0.0.0.0", port=port, interface=Interfaces.ASGI).serve()
